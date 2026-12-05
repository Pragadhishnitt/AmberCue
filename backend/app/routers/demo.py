from datetime import datetime, timezone
import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy import delete, update
from sqlalchemy.exc import IntegrityError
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
from app.models import (
    Document,
    Equipment,
    EvidenceSource,
    Finding,
    FollowUp,
    Message,
    Order,
    Project,
    Recommendation,
    Review,
    Run,
    Supplier,
)
from app.schemas.actions import AcceptedOut, ClockInput, ReplyInput
from app.schemas.runs import MessageAcceptedOut
from app.services.assessment import sync_project_assessment
from app.services.cue_client import McpClientError
from app.services.event_writer import append_event
from app.services.run_worker import execute_chat_run
from app.services.sample_loader import populate_alpha_records

router = APIRouter(prefix="/api/v1/projects/{project_id}/demo", tags=["demo"])


def _require_sample_project(db: Session, project_id: str, workspace_id: str) -> Project:
    project = get_project_or_404(db, project_id, workspace_id)
    if project.kind != "sample":
        raise ApiException(
            status_code=409,
            code="invalid_state",
            message="Demo controls are only available on sample projects.",
        )
    return project


@router.post(
    "/replies",
    response_model=MessageAcceptedOut,
    status_code=status.HTTP_202_ACCEPTED,
)
def simulate_reply(
    project_id: str,
    payload: ReplyInput,
    background_tasks: BackgroundTasks,
    auth: AuthContext = Depends(require_csrf),
    db: Session = Depends(get_db),
) -> MessageAcceptedOut | JSONResponse:
    project = _require_sample_project(db, project_id, auth.user.workspace_id)
    workspace_id = auth.user.workspace_id
    req_hash = canonical_hash(
        {
            "text": payload.text,
            "supplier_id": payload.supplier_id,
            "follow_up_id": payload.follow_up_id,
        }
    )

    replay = lookup_idempotent_replay(
        db,
        workspace_id=workspace_id,
        project_scope=project_id,
        operation="simulateReply",
        idempotency_key=payload.client_message_id,
        request_hash=req_hash,
    )
    if replay is not None:
        return JSONResponse(status_code=replay.status_code, content=replay.response_body)

    supplier = db.get(Supplier, (project_id, payload.supplier_id))
    if supplier is None:
        raise ApiException(status_code=404, code="not_found", message="Supplier not found.")

    now = datetime.now(timezone.utc)
    msg_time = project.as_of
    msg_id = f"msg-{uuid.uuid4().hex[:16]}"
    src_id = f"src-{uuid.uuid4().hex[:12]}"
    run_id = f"run-{uuid.uuid4().hex[:16]}"

    evidence_src = EvidenceSource(
        project_id=project_id,
        id=src_id,
        locator={
            "kind": "message",
            "message_id": msg_id,
            "excerpt": payload.text,
        },
    )
    reply_msg = Message(
        project_id=project_id,
        id=msg_id,
        role="supplier",
        text=payload.text,
        created_at=msg_time,
        run_id=run_id,
        source_ids=[src_id],
        client_message_id=payload.client_message_id,
    )
    run = Run(
        project_id=project_id,
        id=run_id,
        trace_id=f"trace-{uuid.uuid4().hex[:16]}",
        trigger="reply",
        status="queued",
        created_at=now,
        updated_at=now,
        result_ids=[],
        error=None,
    )
    db.add(evidence_src)
    db.add(reply_msg)
    db.add(run)
    project.evidence_revision += 1

    if payload.follow_up_id:
        fu = db.get(FollowUp, (project_id, payload.follow_up_id))
        if fu is not None and fu.status == "sent":
            fu.status = "answered"
            fu.version += 1

    db.flush()

    append_event(
        db,
        project_id=project_id,
        run_id=run_id,
        type="message.created",
        resource_type="message",
        resource_id=msg_id,
        summary="Simulated supplier reply received.",
        payload={
            "message": {
                "id": msg_id,
                "project_id": project_id,
                "role": "supplier",
                "text": payload.text,
                "created_at": msg_time.isoformat(),
                "run_id": run_id,
                "source_ids": [src_id],
            }
        },
    )
    append_event(
        db,
        project_id=project_id,
        run_id=run_id,
        type="run.queued",
        resource_type="run",
        resource_id=run_id,
        summary="Reply analysis queued.",
    )

    out = MessageAcceptedOut(
        message_id=msg_id,
        run_id=run_id,
        status_url=f"/api/v1/projects/{project_id}/runs/{run_id}",
    )
    save_idempotent_response(
        db,
        workspace_id=workspace_id,
        project_scope=project_id,
        operation="simulateReply",
        idempotency_key=payload.client_message_id,
        request_hash=req_hash,
        status_code=status.HTTP_202_ACCEPTED,
        response_body=out.model_dump(mode="json"),
    )

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        replay = lookup_idempotent_replay(
            db,
            workspace_id=workspace_id,
            project_scope=project_id,
            operation="simulateReply",
            idempotency_key=payload.client_message_id,
            request_hash=req_hash,
        )
        if replay is not None:
            return JSONResponse(status_code=replay.status_code, content=replay.response_body)
        raise ApiException(status_code=409, code="idempotency_conflict", message="Conflicting message ID.") from exc

    background_tasks.add_task(
        execute_chat_run,
        project_id,
        run_id,
        payload.text,
        source_id=src_id,
        follow_up_id=payload.follow_up_id,
    )
    return out


@router.post(
    "/advance",
    response_model=AcceptedOut,
    status_code=status.HTTP_202_ACCEPTED,
)
def advance_clock(
    project_id: str,
    payload: ClockInput,
    auth: AuthContext = Depends(require_csrf),
    idempotency_key: str = Depends(require_idempotency_key),
    db: Session = Depends(get_db),
) -> AcceptedOut | JSONResponse:
    project = _require_sample_project(db, project_id, auth.user.workspace_id)
    workspace_id = auth.user.workspace_id
    req_hash = canonical_hash({"as_of": payload.as_of.isoformat()})

    replay = lookup_idempotent_replay(
        db,
        workspace_id=workspace_id,
        project_scope=project_id,
        operation="advanceClock",
        idempotency_key=idempotency_key,
        request_hash=req_hash,
    )
    if replay is not None:
        return JSONResponse(status_code=replay.status_code, content=replay.response_body)

    if payload.as_of < project.as_of:
        raise ApiException(
            status_code=409,
            code="invalid_state",
            message="Simulated clock can only move forward.",
        )

    now = datetime.now(timezone.utc)
    project.as_of = payload.as_of
    run_id = f"run-{uuid.uuid4().hex[:16]}"
    db.add(
        Run(
            project_id=project_id,
            id=run_id,
            trace_id=f"trace-{uuid.uuid4().hex[:16]}",
            trigger="clock",
            status="succeeded",
            created_at=now,
            updated_at=now,
            result_ids=[project_id],
            error=None,
        )
    )
    append_event(
        db,
        project_id=project_id,
        run_id=run_id,
        type="project.updated",
        resource_type="project",
        resource_id=project_id,
        summary=f"Simulated clock advanced to {payload.as_of.isoformat()}.",
    )
    append_event(
        db,
        project_id=project_id,
        run_id=run_id,
        type="run.succeeded",
        resource_type="run",
        resource_id=run_id,
        summary="Clock update completed.",
    )

    out = AcceptedOut(
        run_id=run_id,
        status_url=f"/api/v1/projects/{project_id}/runs/{run_id}",
    )
    save_idempotent_response(
        db,
        workspace_id=workspace_id,
        project_scope=project_id,
        operation="advanceClock",
        idempotency_key=idempotency_key,
        request_hash=req_hash,
        status_code=status.HTTP_202_ACCEPTED,
        response_body=out.model_dump(mode="json"),
    )
    db.commit()
    try:
        sync_project_assessment(db, project, run_id=run_id, emit_events=True)
        db.commit()
    except McpClientError:
        db.rollback()
    return out


@router.post(
    "/reset",
    response_model=AcceptedOut,
    status_code=status.HTTP_202_ACCEPTED,
)
def reset_sample(
    project_id: str,
    auth: AuthContext = Depends(require_csrf),
    idempotency_key: str = Depends(require_idempotency_key),
    db: Session = Depends(get_db),
) -> AcceptedOut | JSONResponse:
    project = _require_sample_project(db, project_id, auth.user.workspace_id)
    workspace_id = auth.user.workspace_id
    req_hash = canonical_hash({"operation": "resetSample"})

    replay = lookup_idempotent_replay(
        db,
        workspace_id=workspace_id,
        project_scope=project_id,
        operation="resetSample",
        idempotency_key=idempotency_key,
        request_hash=req_hash,
    )
    if replay is not None:
        return JSONResponse(status_code=replay.status_code, content=replay.response_body)

    now = datetime.now(timezone.utc)
    # Mark any unfinished runs as failed/cancelled before resetting records
    db.execute(
        update(Run)
        .where(Run.project_id == project_id, Run.status.in_(["queued", "running"]))
        .values(
            status="failed",
            updated_at=now,
            error={
                "code": "invalid_state",
                "message": "Cancelled by sample reset.",
                "field_errors": [],
                "retryable": False,
                "request_id": "reset",
            },
        )
    )

    # Clear project records while preserving project_events for monotonic cursors
    for model in (Review, FollowUp, Recommendation, Finding, Message, Equipment, Order, Supplier, EvidenceSource, Document):
        db.execute(delete(model).where(model.project_id == project_id))

    populate_alpha_records(
        db,
        project,
        event_summary="Sample Project Alpha reset to initial snapshot.",
    )

    run_id = f"run-{uuid.uuid4().hex[:16]}"
    db.add(
        Run(
            project_id=project_id,
            id=run_id,
            trace_id=f"trace-{uuid.uuid4().hex[:16]}",
            trigger="reset",
            status="succeeded",
            created_at=now,
            updated_at=now,
            result_ids=[project_id],
            error=None,
        )
    )
    append_event(
        db,
        project_id=project_id,
        run_id=run_id,
        type="run.succeeded",
        resource_type="run",
        resource_id=run_id,
        summary="Sample reset completed.",
    )

    out = AcceptedOut(
        run_id=run_id,
        status_url=f"/api/v1/projects/{project_id}/runs/{run_id}",
    )
    save_idempotent_response(
        db,
        workspace_id=workspace_id,
        project_scope=project_id,
        operation="resetSample",
        idempotency_key=idempotency_key,
        request_hash=req_hash,
        status_code=status.HTTP_202_ACCEPTED,
        response_body=out.model_dump(mode="json"),
    )
    db.commit()
    try:
        sync_project_assessment(db, project, run_id=run_id, emit_events=False)
        db.commit()
    except McpClientError:
        db.rollback()
    return out
