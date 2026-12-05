"""Synchronise Amber's persisted procurement state with Cue's MCP specialists.

Cue never writes project state. Amber owns persistence, approval gates,
simulated sending, and event emission. This module calls Cue's four tools over
MCP and projects the results onto PostgreSQL tables cleanly.
"""

from __future__ import annotations

from datetime import datetime, timezone
import uuid
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import (
    Equipment,
    Finding,
    FollowUp,
    Order,
    Project,
    Recommendation,
    Review,
)
from app.services.cue_client import McpClientError, call_cue_tool
from app.services.event_writer import append_event
from app.services.project_mapper import compute_project_settings, get_workspace_auto_follow_up


def _emit(
    db: Session,
    *,
    emit_events: bool,
    project_id: str,
    run_id: str | None,
    type: str,
    resource_type: str,
    resource_id: str,
    summary: str,
    payload: dict[str, Any] | None = None,
) -> None:
    if emit_events:
        append_event(
            db,
            project_id=project_id,
            run_id=run_id,
            type=type,
            resource_type=resource_type,
            resource_id=resource_id,
            summary=summary,
            payload=payload,
        )


def _target_equipment_for_unassigned(
    db: Session,
    project_id: str,
    follow_up_id: str | None,
) -> Equipment | None:
    """Resolve which equipment row should hold an unresolved/foreign claim."""
    if follow_up_id:
        fu = db.get(FollowUp, (project_id, follow_up_id))
        if fu is not None:
            rec = db.get(Recommendation, (project_id, fu.recommendation_id))
            if rec is not None and rec.equipment_id:
                eq = db.get(Equipment, (project_id, rec.equipment_id))
                if eq is not None:
                    return eq

    open_finding = db.scalar(
        select(Finding)
        .where(Finding.project_id == project_id, Finding.equipment_id.is_not(None))
        .order_by(Finding.rank.asc(), Finding.id.asc())
    )
    if open_finding is not None and open_finding.equipment_id:
        eq = db.get(Equipment, (project_id, open_finding.equipment_id))
        if eq is not None:
            return eq

    return db.scalar(select(Equipment).where(Equipment.project_id == project_id).order_by(Equipment.id.asc()))


def ingest_reply_evidence(
    db: Session,
    project: Project,
    *,
    source_id: str,
    run_id: str | None = None,
    follow_up_id: str | None = None,
    emit_events: bool = True,
) -> dict[str, Any]:
    """Call read_evidence on a new source, store claims, bump revision, and commit."""
    read_result = call_cue_tool(
        "read_evidence",
        {
            "project_id": project.id,
            "source_ids": [source_id],
        },
    )
    _emit(
        db,
        emit_events=emit_events,
        project_id=project.id,
        run_id=run_id,
        type="tool.completed",
        resource_type="tool",
        resource_id="read_evidence",
        summary="Extracted attributed claims from reply.",
    )

    claims = read_result.get("claims") or []
    if claims:
        fallback_eq = _target_equipment_for_unassigned(db, project.id, follow_up_id)
        for claim in claims:
            target_id = claim.get("equipment_id")
            eq = db.get(Equipment, (project.id, target_id)) if target_id else fallback_eq
            if eq is None:
                eq = fallback_eq
            if eq is None:
                continue
            existing = list(eq.claims or [])
            if not any(c.get("id") == claim.get("id") for c in existing):
                eq.claims = [*existing, claim]

        project.evidence_revision += 1
        _emit(
            db,
            emit_events=emit_events,
            project_id=project.id,
            run_id=run_id,
            type="project.updated",
            resource_type="project",
            resource_id=project.id,
            summary="New reply claims added to project evidence.",
        )

    # Commit before subsequent Cue reads so PostgresStore sees the new claims/revision.
    db.commit()
    return read_result


def _approval_reason_for(project_mode: str, effective_source: str) -> str:
    if effective_source == "workspace":
        return "workspace_auto_follow_ups_off"
    return "project_auto_follow_ups_off"


def _effective_settings(db: Session, project: Project):
    ws_auto = get_workspace_auto_follow_up(db, project.workspace_id)
    return compute_project_settings(project.auto_follow_ups_mode, project.settings_version, ws_auto)


def sync_project_assessment(
    db: Session,
    project: Project,
    *,
    run_id: str | None = None,
    emit_events: bool = True,
) -> dict[str, Any]:
    """Run forecast_delivery, rank_risks, and plan_next_ask; persist Amber state."""
    project_id = project.id
    as_of_iso = project.as_of.isoformat()
    equipment_rows = db.scalars(
        select(Equipment).where(Equipment.project_id == project_id).order_by(Equipment.id.asc())
    ).all()

    forecasts: dict[str, dict[str, Any]] = {}
    for eq in equipment_rows:
        fc = call_cue_tool(
            "forecast_delivery",
            {
                "project_id": project_id,
                "equipment_id": eq.id,
                "as_of": as_of_iso,
            },
        )
        eq.forecast = fc
        forecasts[eq.id] = fc
        _emit(
            db,
            emit_events=emit_events,
            project_id=project_id,
            run_id=run_id,
            type="tool.completed",
            resource_type="tool",
            resource_id="forecast_delivery",
            summary=f"Updated delivery forecast for {eq.id}.",
        )

    rank_result = call_cue_tool(
        "rank_risks",
        {
            "project_id": project_id,
            "as_of": as_of_iso,
        },
    )
    _emit(
        db,
        emit_events=emit_events,
        project_id=project_id,
        run_id=run_id,
        type="tool.completed",
        resource_type="tool",
        resource_id="rank_risks",
        summary="Ranked open procurement risks.",
    )

    findings_list: list[dict[str, Any]] = rank_result.get("findings") or []
    evidence_revision = int(rank_result.get("evidence_revision", project.evidence_revision))
    open_finding_ids = {f["id"] for f in findings_list}

    # Refresh open Finding rows to match rank_risks exactly.
    db.execute(delete(Finding).where(Finding.project_id == project_id))
    findings_by_eq: dict[str, list[str]] = {eq.id: [] for eq in equipment_rows}
    for f_data in findings_list:
        deadline_raw = f_data.get("decision_deadline")
        db.add(
            Finding(
                project_id=project_id,
                id=f_data["id"],
                equipment_id=f_data.get("equipment_id"),
                activity=f_data.get("activity", ""),
                decision_deadline=datetime.fromisoformat(deadline_raw) if deadline_raw else None,
                facts=f_data.get("facts") or [],
                missing=f_data.get("missing") or [],
                reason=f_data.get("reason", ""),
                rank=int(f_data["rank"]),
                source_ids=f_data.get("source_ids") or [],
                evidence_revision=int(f_data.get("evidence_revision", evidence_revision)),
                confidence=float(f_data.get("confidence", 0.5)),
                review_reason=f_data.get("review_reason"),
            )
        )
        eq_id = f_data.get("equipment_id")
        if eq_id in findings_by_eq:
            findings_by_eq[eq_id].append(f_data["id"])

    for eq in equipment_rows:
        eq.finding_ids = findings_by_eq.get(eq.id, [])

    project.attention_count = len(findings_list)

    # Supersede stale open reviews and close obsolete queued/awaiting follow-ups.
    open_reviews = db.scalars(
        select(Review).where(Review.project_id == project_id, Review.status == "open")
    ).all()
    for rev in open_reviews:
        if rev.evidence_revision != evidence_revision or rev.finding_id not in open_finding_ids:
            rev.status = "superseded"
            rev.version += 1

    pending_follow_ups = db.scalars(
        select(FollowUp).where(
            FollowUp.project_id == project_id,
            FollowUp.status.in_(("awaiting_approval", "queued")),
        )
    ).all()
    for fu in pending_follow_ups:
        rec = db.get(Recommendation, (project_id, fu.recommendation_id))
        if fu.evidence_revision != evidence_revision or (rec is not None and rec.finding_id not in open_finding_ids):
            fu.status = "closed"
            fu.version += 1

    proj_settings = _effective_settings(db, project)
    recommendations: list[dict[str, Any]] = []

    for f_data in findings_list:
        finding_id = f_data["id"]
        try:
            rec_data = call_cue_tool(
                "plan_next_ask",
                {
                    "project_id": project_id,
                    "finding_id": finding_id,
                    "evidence_revision": evidence_revision,
                },
            )
        except McpClientError as exc:
            if exc.code == "evidence_changed" and exc.current_evidence_revision is not None:
                evidence_revision = exc.current_evidence_revision
                rec_data = call_cue_tool(
                    "plan_next_ask",
                    {
                        "project_id": project_id,
                        "finding_id": finding_id,
                        "evidence_revision": evidence_revision,
                    },
                )
            else:
                raise

        recommendations.append(rec_data)
        _emit(
            db,
            emit_events=emit_events,
            project_id=project_id,
            run_id=run_id,
            type="tool.completed",
            resource_type="tool",
            resource_id="plan_next_ask",
            summary=f"Prepared recommendation ({rec_data.get('action')}) for {finding_id}.",
        )

        rec_id = rec_data["id"]
        deadline_raw = rec_data.get("decision_deadline")
        rec_row = db.get(Recommendation, (project_id, rec_id))
        if rec_row is None:
            rec_row = Recommendation(
                project_id=project_id,
                id=rec_id,
                finding_id=finding_id,
                equipment_id=rec_data.get("equipment_id"),
                action=rec_data["action"],
                recipient_id=rec_data.get("recipient_id"),
                draft=rec_data.get("draft"),
                decision_supported=rec_data.get("decision_supported", ""),
                decision_deadline=datetime.fromisoformat(deadline_raw) if deadline_raw else None,
                source_ids=rec_data.get("source_ids") or [],
                confidence=float(rec_data.get("confidence", 0.5)),
                confidence_reason=rec_data.get("confidence_reason", ""),
                evidence_revision=int(rec_data.get("evidence_revision", evidence_revision)),
                review_reason=rec_data.get("review_reason"),
            )
            db.add(rec_row)
            db.flush()

        _apply_recommendation_policy(
            db,
            project=project,
            finding=f_data,
            rec=rec_data,
            proj_settings=proj_settings,
            run_id=run_id,
            emit_events=emit_events,
        )

    db.flush()
    return {
        "evidence_revision": evidence_revision,
        "findings": findings_list,
        "forecasts": forecasts,
        "recommendations": recommendations,
    }


def _apply_recommendation_policy(
    db: Session,
    *,
    project: Project,
    finding: dict[str, Any],
    rec: dict[str, Any],
    proj_settings: Any,
    run_id: str | None,
    emit_events: bool,
) -> None:
    """Enforce Amber's approval and dispatch policy for one recommendation."""
    project_id = project.id
    finding_id = finding["id"]
    rec_id = rec["id"]
    rev_num = int(rec.get("evidence_revision", project.evidence_revision))
    action = rec["action"]

    if action == "ask":
        existing_fu = db.scalar(
            select(FollowUp).where(
                FollowUp.project_id == project_id,
                FollowUp.recommendation_id == rec_id,
            )
        )
        if existing_fu is not None:
            return

        if proj_settings.effective_auto_follow_ups and not rec.get("review_reason") and rec.get("recipient_id"):
            fu = FollowUp(
                project_id=project_id,
                id=f"fu-{uuid.uuid4().hex[:12]}",
                recommendation_id=rec_id,
                status="queued",
                approval_reason=None,
                version=1,
                evidence_revision=rev_num,
            )
            db.add(fu)
            db.flush()
            _emit(
                db,
                emit_events=emit_events,
                project_id=project_id,
                run_id=run_id,
                type="followup.queued",
                resource_type="follow_up",
                resource_id=fu.id,
                summary=f"Follow-up queued for {finding.get('equipment_id') or finding_id}.",
            )
            dispatch_if_eligible(db, project, fu, rec_row=db.get(Recommendation, (project_id, rec_id)), run_id=run_id, emit_events=emit_events)
        else:
            reason = _approval_reason_for(proj_settings.auto_follow_ups_mode, proj_settings.effective_source)
            fu = FollowUp(
                project_id=project_id,
                id=f"fu-{uuid.uuid4().hex[:12]}",
                recommendation_id=rec_id,
                status="awaiting_approval",
                approval_reason=reason,
                version=1,
                evidence_revision=rev_num,
            )
            db.add(fu)
            db.flush()

            review = Review(
                project_id=project_id,
                id=f"rev-{uuid.uuid4().hex[:12]}",
                finding_id=finding_id,
                follow_up_id=fu.id,
                prompt=rec.get("draft") or finding.get("reason") or "Approve proposed follow-up.",
                source_ids=rec.get("source_ids") or [],
                status="open",
                allowed_decisions=["approve", "edit_and_approve", "decline", "correct", "keep_open"],
                version=1,
                evidence_revision=rev_num,
                resolution=None,
            )
            db.add(review)
            db.flush()
            _emit(
                db,
                emit_events=emit_events,
                project_id=project_id,
                run_id=run_id,
                type="review.opened",
                resource_type="review",
                resource_id=review.id,
                summary=f"Approval requested for {finding.get('equipment_id') or finding_id}.",
            )
    elif action == "request_review":
        existing_rev = db.scalar(
            select(Review).where(
                Review.project_id == project_id,
                Review.finding_id == finding_id,
                Review.evidence_revision == rev_num,
                Review.status == "open",
            )
        )
        if existing_rev is not None:
            return
        review = Review(
            project_id=project_id,
            id=f"rev-{uuid.uuid4().hex[:12]}",
            finding_id=finding_id,
            follow_up_id=None,
            prompt=rec.get("review_reason") or finding.get("reason") or "Human review required.",
            source_ids=rec.get("source_ids") or [],
            status="open",
            allowed_decisions=["correct", "keep_open"],
            version=1,
            evidence_revision=rev_num,
            resolution=None,
        )
        db.add(review)
        db.flush()
        _emit(
            db,
            emit_events=emit_events,
            project_id=project_id,
            run_id=run_id,
            type="review.opened",
            resource_type="review",
            resource_id=review.id,
            summary=f"Review opened: {review.prompt[:120]}",
        )


def dispatch_if_eligible(
    db: Session,
    project: Project,
    fu: FollowUp,
    *,
    rec_row: Recommendation | None = None,
    run_id: str | None = None,
    explicitly_approved: bool = False,
    emit_events: bool = True,
) -> bool:
    """Recheck pause, evidence currency and automation before recording a simulated send."""
    if fu.status != "queued":
        return False
    if fu.evidence_revision != project.evidence_revision:
        fu.status = "closed"
        fu.version += 1
        return False

    if not explicitly_approved:
        proj_settings = _effective_settings(db, project)
        if not proj_settings.effective_auto_follow_ups:
            fu.status = "awaiting_approval"
            fu.approval_reason = _approval_reason_for(
                proj_settings.auto_follow_ups_mode, proj_settings.effective_source
            )
            fu.version += 1
            return False

    rec = rec_row or db.get(Recommendation, (project.id, fu.recommendation_id))
    if rec is None or not rec.recipient_id or not rec.draft or rec.review_reason:
        return False

    # Already sent at this finding + revision? Do not duplicate.
    already_sent = db.scalar(
        select(FollowUp)
        .join(
            Recommendation,
            (Recommendation.project_id == FollowUp.project_id)
            & (Recommendation.id == FollowUp.recommendation_id),
        )
        .where(
            FollowUp.project_id == project.id,
            Recommendation.finding_id == rec.finding_id,
            FollowUp.evidence_revision == fu.evidence_revision,
            FollowUp.status == "sent",
        )
    )
    if already_sent is not None:
        fu.status = "closed"
        fu.version += 1
        return False

    fu.status = "sent"
    fu.approval_reason = None
    fu.version += 1
    _emit(
        db,
        emit_events=emit_events,
        project_id=project.id,
        run_id=run_id,
        type="followup.sent",
        resource_type="follow_up",
        resource_id=fu.id,
        summary=f"Simulated question sent to {rec.recipient_id}.",
    )
    return True


def propagate_automation_change(
    db: Session,
    project: Project,
    *,
    run_id: str | None = None,
) -> None:
    """Apply updated effective automation settings to queued/awaiting follow-ups."""
    proj_settings = _effective_settings(db, project)
    if not proj_settings.effective_auto_follow_ups:
        queued = db.scalars(
            select(FollowUp).where(
                FollowUp.project_id == project.id,
                FollowUp.status == "queued",
            )
        ).all()
        reason = _approval_reason_for(proj_settings.auto_follow_ups_mode, proj_settings.effective_source)
        for fu in queued:
            fu.status = "awaiting_approval"
            fu.approval_reason = reason
            fu.version += 1
            rec = db.get(Recommendation, (project.id, fu.recommendation_id))
            if rec is None:
                continue
            existing_open = db.scalar(
                select(Review).where(
                    Review.project_id == project.id,
                    Review.follow_up_id == fu.id,
                    Review.status == "open",
                )
            )
            if existing_open is None:
                rev = Review(
                    project_id=project.id,
                    id=f"rev-{uuid.uuid4().hex[:12]}",
                    finding_id=rec.finding_id,
                    follow_up_id=fu.id,
                    prompt=rec.draft or "Approve proposed follow-up.",
                    source_ids=rec.source_ids or [],
                    status="open",
                    allowed_decisions=["approve", "edit_and_approve", "decline", "correct", "keep_open"],
                    version=1,
                    evidence_revision=fu.evidence_revision,
                    resolution=None,
                )
                db.add(rev)
                db.flush()
                append_event(
                    db,
                    project_id=project.id,
                    run_id=run_id,
                    type="review.opened",
                    resource_type="review",
                    resource_id=rev.id,
                    summary="Pending follow-up moved to approval after automation was turned off.",
                )

    append_event(
        db,
        project_id=project.id,
        run_id=run_id,
        type="project.updated",
        resource_type="project",
        resource_id=project.id,
        summary="Project effective automation settings updated.",
    )
