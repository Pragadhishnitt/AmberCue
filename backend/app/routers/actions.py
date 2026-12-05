from datetime import datetime, timezone
import uuid

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import AuthContext, get_project_or_404, require_csrf
from app.errors import ApiException
from app.idempotency import (
    canonical_hash,
    lookup_idempotent_replay,
    require_idempotency_key,
    save_idempotent_response,
)
from app.models import EvidenceSource, FollowUp, Recommendation, Review, Run
from app.schemas.actions import AcceptedOut, Resolution, VersionCheck
from app.schemas.issues import FollowUpOut
from app.services.assessment import dispatch_if_eligible
from app.services.event_writer import append_event
from app.services.project_mapper import compute_project_settings, get_workspace_auto_follow_up

router = APIRouter(prefix="/api/v1/projects/{project_id}", tags=["actions"])


def _to_follow_up_out(fu: FollowUp) -> FollowUpOut:
    return FollowUpOut(
        id=fu.id,
        recommendation_id=fu.recommendation_id,
        project_id=fu.project_id,
        status=fu.status,  # type: ignore[arg-type]
        approval_reason=fu.approval_reason,  # type: ignore[arg-type]
        version=fu.version,
        evidence_revision=fu.evidence_revision,
    )


@router.post(
    "/reviews/{review_id}/resolve",
    response_model=AcceptedOut,
    status_code=status.HTTP_202_ACCEPTED,
)
def resolve_review(
    project_id: str,
    review_id: str,
    payload: Resolution,
    auth: AuthContext = Depends(require_csrf),
    idempotency_key: str = Depends(require_idempotency_key),
    db: Session = Depends(get_db),
) -> AcceptedOut | JSONResponse:
    project = get_project_or_404(db, project_id, auth.user.workspace_id)
    workspace_id = auth.user.workspace_id
    req_hash = canonical_hash({"review_id": review_id, **payload.model_dump()})

    replay = lookup_idempotent_replay(
        db,
        workspace_id=workspace_id,
        project_scope=project_id,
        operation="resolveReview",
        idempotency_key=idempotency_key,
        request_hash=req_hash,
    )
    if replay is not None:
        return JSONResponse(status_code=replay.status_code, content=replay.response_body)

    review = db.scalar(
        select(Review).where(Review.project_id == project_id, Review.id == review_id)
    )
    if review is None:
        raise ApiException(status_code=404, code="not_found", message="Review not found.")

    if review.status != "open":
        raise ApiException(
            status_code=409,
            code="invalid_state",
            message=f"Review is already {review.status}.",
        )

    if payload.decision not in review.allowed_decisions:
        raise ApiException(
            status_code=409,
            code="invalid_state",
            message=f"Decision '{payload.decision}' is not allowed for this review.",
        )

    if review.evidence_revision != payload.evidence_revision:
        raise ApiException(
            status_code=409,
            code="evidence_changed",
            message="Project evidence has changed since this review was loaded.",
            current_evidence_revision=review.evidence_revision,
        )

    if review.version != payload.expected_version:
        raise ApiException(
            status_code=409,
            code="stale_version",
            message="Review has been modified since you loaded it.",
            current_version=review.version,
        )

    now = datetime.now(timezone.utc)
    review.status = "resolved"
    review.resolution = payload.decision
    review.version += 1

    run_id = f"run-{uuid.uuid4().hex[:16]}"
    run = Run(
        project_id=project_id,
        id=run_id,
        trace_id=f"trace-{uuid.uuid4().hex[:16]}",
        trigger="review",
        status="succeeded",
        created_at=now,
        updated_at=now,
        result_ids=[review.id],
        error=None,
    )
    db.add(run)

    if review.follow_up_id:
        follow_up = db.get(FollowUp, (project_id, review.follow_up_id))
        if follow_up is not None:
            if payload.decision in ("approve", "edit_and_approve"):
                follow_up.status = "queued"
                follow_up.approval_reason = None
                follow_up.version += 1
                rec = db.get(Recommendation, (project_id, follow_up.recommendation_id))
                if payload.decision == "edit_and_approve" and rec is not None:
                    rec.draft = payload.draft
                append_event(
                    db,
                    project_id=project_id,
                    run_id=run_id,
                    type="followup.queued",
                    resource_type="follow_up",
                    resource_id=follow_up.id,
                    summary="Follow-up approved and queued.",
                )
                dispatch_if_eligible(
                    db,
                    project,
                    follow_up,
                    rec_row=rec,
                    run_id=run_id,
                    explicitly_approved=True,
                    emit_events=True,
                )
            elif payload.decision == "decline":
                follow_up.status = "declined"
                follow_up.version += 1

    if payload.decision == "correct":
        manual_src = EvidenceSource(
            project_id=project_id,
            id=f"manual-{uuid.uuid4().hex[:12]}",
            locator={
                "kind": "manual",
                "user_id": auth.user.id,
                "at": now.isoformat(),
                "note": f"{payload.record_id}.{payload.field} = {payload.value} ({payload.reason})",
            },
        )
        db.add(manual_src)
        project.evidence_revision += 1
        append_event(
            db,
            project_id=project_id,
            run_id=run_id,
            type="project.updated",
            resource_type="project",
            resource_id=project_id,
            summary="Manual correction recorded.",
        )

    append_event(
        db,
        project_id=project_id,
        run_id=run_id,
        type="review.resolved",
        resource_type="review",
        resource_id=review.id,
        summary=f"Review resolved with '{payload.decision}'.",
    )
    append_event(
        db,
        project_id=project_id,
        run_id=run_id,
        type="run.succeeded",
        resource_type="run",
        resource_id=run_id,
        summary="Review resolution completed.",
    )

    out = AcceptedOut(
        run_id=run_id,
        status_url=f"/api/v1/projects/{project_id}/runs/{run_id}",
    )
    save_idempotent_response(
        db,
        workspace_id=workspace_id,
        project_scope=project_id,
        operation="resolveReview",
        idempotency_key=idempotency_key,
        request_hash=req_hash,
        status_code=status.HTTP_202_ACCEPTED,
        response_body=out.model_dump(mode="json"),
    )
    db.commit()
    return out


@router.post(
    "/follow-ups/{follow_up_id}/pause",
    response_model=FollowUpOut,
    status_code=status.HTTP_200_OK,
)
def pause_follow_up(
    project_id: str,
    follow_up_id: str,
    payload: VersionCheck,
    auth: AuthContext = Depends(require_csrf),
    idempotency_key: str = Depends(require_idempotency_key),
    db: Session = Depends(get_db),
) -> FollowUpOut | JSONResponse:
    get_project_or_404(db, project_id, auth.user.workspace_id)
    workspace_id = auth.user.workspace_id
    req_hash = canonical_hash({"follow_up_id": follow_up_id, **payload.model_dump()})

    replay = lookup_idempotent_replay(
        db,
        workspace_id=workspace_id,
        project_scope=project_id,
        operation="pauseFollowUp",
        idempotency_key=idempotency_key,
        request_hash=req_hash,
    )
    if replay is not None:
        return JSONResponse(status_code=replay.status_code, content=replay.response_body)

    fu = db.get(FollowUp, (project_id, follow_up_id))
    if fu is None:
        raise ApiException(status_code=404, code="not_found", message="Follow-up not found.")

    if fu.version != payload.expected_version:
        raise ApiException(
            status_code=409,
            code="stale_version",
            message="Follow-up has been modified since you loaded it.",
            current_version=fu.version,
        )

    if fu.status in ("declined", "closed", "answered"):
        raise ApiException(
            status_code=409,
            code="invalid_state",
            message=f"Cannot pause follow-up in '{fu.status}' state.",
        )

    fu.status = "paused"
    fu.approval_reason = "paused"
    fu.version += 1

    append_event(
        db,
        project_id=project_id,
        run_id=None,
        type="followup.paused",
        resource_type="follow_up",
        resource_id=fu.id,
        summary="Follow-up paused.",
    )

    out = _to_follow_up_out(fu)
    save_idempotent_response(
        db,
        workspace_id=workspace_id,
        project_scope=project_id,
        operation="pauseFollowUp",
        idempotency_key=idempotency_key,
        request_hash=req_hash,
        status_code=status.HTTP_200_OK,
        response_body=out.model_dump(mode="json"),
    )
    db.commit()
    return out


@router.post(
    "/follow-ups/{follow_up_id}/resume",
    response_model=FollowUpOut,
    status_code=status.HTTP_200_OK,
)
def resume_follow_up(
    project_id: str,
    follow_up_id: str,
    payload: VersionCheck,
    auth: AuthContext = Depends(require_csrf),
    idempotency_key: str = Depends(require_idempotency_key),
    db: Session = Depends(get_db),
) -> FollowUpOut | JSONResponse:
    project = get_project_or_404(db, project_id, auth.user.workspace_id)
    workspace_id = auth.user.workspace_id
    req_hash = canonical_hash({"follow_up_id": follow_up_id, **payload.model_dump()})

    replay = lookup_idempotent_replay(
        db,
        workspace_id=workspace_id,
        project_scope=project_id,
        operation="resumeFollowUp",
        idempotency_key=idempotency_key,
        request_hash=req_hash,
    )
    if replay is not None:
        return JSONResponse(status_code=replay.status_code, content=replay.response_body)

    fu = db.get(FollowUp, (project_id, follow_up_id))
    if fu is None:
        raise ApiException(status_code=404, code="not_found", message="Follow-up not found.")

    if fu.version != payload.expected_version:
        raise ApiException(
            status_code=409,
            code="stale_version",
            message="Follow-up has been modified since you loaded it.",
            current_version=fu.version,
        )

    if fu.status != "paused":
        raise ApiException(
            status_code=409,
            code="invalid_state",
            message="Only a paused follow-up can be resumed.",
        )

    ws_auto = get_workspace_auto_follow_up(db, workspace_id)
    proj_settings = compute_project_settings(
        project.auto_follow_ups_mode,
        project.settings_version,
        ws_auto,
    )
    if proj_settings.effective_auto_follow_ups:
        fu.status = "queued"
        fu.approval_reason = None
    else:
        fu.status = "awaiting_approval"
        fu.approval_reason = (
            "workspace_auto_follow_ups_off"
            if proj_settings.effective_source == "workspace"
            else "project_auto_follow_ups_off"
        )
    fu.version += 1

    append_event(
        db,
        project_id=project_id,
        run_id=None,
        type="followup.resumed",
        resource_type="follow_up",
        resource_id=fu.id,
        summary="Follow-up resumed.",
    )
    if fu.status == "queued":
        dispatch_if_eligible(db, project, fu, emit_events=True)

    out = _to_follow_up_out(fu)
    save_idempotent_response(
        db,
        workspace_id=workspace_id,
        project_scope=project_id,
        operation="resumeFollowUp",
        idempotency_key=idempotency_key,
        request_hash=req_hash,
        status_code=status.HTTP_200_OK,
        response_body=out.model_dump(mode="json"),
    )
    db.commit()
    return out
