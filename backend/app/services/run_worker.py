from datetime import datetime, timezone
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session_factory
from app.models import (
    Equipment,
    Finding,
    FollowUp,
    Message,
    Project,
    Recommendation,
    Review,
    Run,
)
from app.services.cue_client import McpClientError, call_cue_tool
from app.services.event_writer import append_event
from app.services.project_mapper import compute_project_settings, get_workspace_auto_follow_up


def publish_claims(
    db: Session,
    project: Project,
    claims: list[dict],
    *,
    fallback_equipment_id: str | None = None,
) -> None:
    """Append extracted claims to their unit (or fallback unit when equipment_id is null) and bump revision."""
    if not claims:
        return
    equipment_rows = db.scalars(
        select(Equipment).where(Equipment.project_id == project.id).order_by(Equipment.id)
    ).all()
    by_id = {eq.id: eq for eq in equipment_rows}
    fallback_eq = (
        by_id.get(fallback_equipment_id)
        if fallback_equipment_id
        else (equipment_rows[0] if equipment_rows else None)
    )

    for claim in claims:
        target = by_id.get(claim.get("equipment_id") or "") or fallback_eq
        if target is not None:
            target.claims = [*(target.claims or []), claim]

    project.evidence_revision += 1
    db.flush()


def _parse_dt(value: str | None) -> datetime | None:
    if not value:
        return None
    return datetime.fromisoformat(value)


def _upsert_finding(db: Session, project_id: str, item: dict) -> Finding:
    existing = db.get(Finding, (project_id, item["id"]))
    if existing is None:
        existing = Finding(
            project_id=project_id,
            id=item["id"],
            equipment_id=item.get("equipment_id"),
            activity=item["activity"],
            decision_deadline=_parse_dt(item.get("decision_deadline")),
            facts=item.get("facts") or [],
            missing=item.get("missing") or [],
            reason=item["reason"],
            rank=item["rank"],
            source_ids=item.get("source_ids") or [],
            evidence_revision=item["evidence_revision"],
            confidence=item["confidence"],
            review_reason=item.get("review_reason"),
        )
        db.add(existing)
    else:
        existing.equipment_id = item.get("equipment_id")
        existing.activity = item["activity"]
        existing.decision_deadline = _parse_dt(item.get("decision_deadline"))
        existing.facts = item.get("facts") or []
        existing.missing = item.get("missing") or []
        existing.reason = item["reason"]
        existing.rank = item["rank"]
        existing.source_ids = item.get("source_ids") or []
        existing.evidence_revision = item["evidence_revision"]
        existing.confidence = item["confidence"]
        existing.review_reason = item.get("review_reason")
    return existing


def _upsert_recommendation(db: Session, project_id: str, rec: dict) -> Recommendation:
    existing = db.get(Recommendation, (project_id, rec["id"]))
    if existing is None:
        existing = Recommendation(
            project_id=project_id,
            id=rec["id"],
            finding_id=rec["finding_id"],
            equipment_id=rec.get("equipment_id"),
            action=rec["action"],
            recipient_id=rec.get("recipient_id"),
            draft=rec.get("draft"),
            decision_supported=rec["decision_supported"],
            decision_deadline=_parse_dt(rec.get("decision_deadline")),
            source_ids=rec.get("source_ids") or [],
            confidence=rec["confidence"],
            confidence_reason=rec["confidence_reason"],
            evidence_revision=rec["evidence_revision"],
            review_reason=rec.get("review_reason"),
        )
        db.add(existing)
    else:
        existing.finding_id = rec["finding_id"]
        existing.equipment_id = rec.get("equipment_id")
        existing.action = rec["action"]
        existing.recipient_id = rec.get("recipient_id")
        existing.draft = rec.get("draft")
        existing.decision_supported = rec["decision_supported"]
        existing.decision_deadline = _parse_dt(rec.get("decision_deadline"))
        existing.source_ids = rec.get("source_ids") or []
        existing.confidence = rec["confidence"]
        existing.confidence_reason = rec["confidence_reason"]
        existing.evidence_revision = rec["evidence_revision"]
        existing.review_reason = rec.get("review_reason")
    return existing


def _apply_approval_gate(
    db: Session,
    *,
    project: Project,
    workspace_id: str,
    run_id: str,
    rec: Recommendation,
) -> None:
    """Create or reuse FollowUp and Review records based on deterministic approval rules."""
    action = rec.action
    if action not in ("ask", "alert_internal", "request_review"):
        return

    ws_auto = get_workspace_auto_follow_up(db, workspace_id)
    proj_settings = compute_project_settings(
        project.auto_follow_ups_mode,
        project.settings_version,
        ws_auto,
    )

    needs_review = False
    approval_reason: str | None = None

    if action == "request_review" or rec.review_reason:
        needs_review = True
        approval_reason = "uncertain_match"
    elif not rec.recipient_id:
        needs_review = True
        approval_reason = "responsibility_unknown"
    elif rec.confidence < 0.6:
        needs_review = True
        approval_reason = "low_confidence"
    elif not proj_settings.effective_auto_follow_ups:
        needs_review = True
        approval_reason = (
            "workspace_auto_follow_ups_off"
            if proj_settings.effective_source == "workspace"
            else "project_auto_follow_ups_off"
        )

    follow_up_id: str | None = None
    if action in ("ask", "alert_internal"):
        existing_fu = db.scalar(
            select(FollowUp).where(
                FollowUp.project_id == project.id,
                FollowUp.recommendation_id == rec.id,
            )
        )
        if existing_fu is None:
            follow_up_id = f"fu-{uuid.uuid4().hex[:12]}"
            fu = FollowUp(
                project_id=project.id,
                id=follow_up_id,
                recommendation_id=rec.id,
                status="awaiting_approval" if needs_review else "queued",
                approval_reason=approval_reason if needs_review else None,
                version=1,
                evidence_revision=rec.evidence_revision,
            )
            db.add(fu)
            if not needs_review:
                append_event(
                    db,
                    project_id=project.id,
                    run_id=run_id,
                    type="followup.queued",
                    resource_type="follow_up",
                    resource_id=follow_up_id,
                    summary="Follow-up queued for dispatch.",
                )
        else:
            follow_up_id = existing_fu.id

    if needs_review:
        open_review = db.scalar(
            select(Review).where(
                Review.project_id == project.id,
                Review.finding_id == rec.finding_id,
                Review.evidence_revision == rec.evidence_revision,
                Review.status == "open",
            )
        )
        if open_review is None:
            can_approve = bool(
                action in ("ask", "alert_internal")
                and rec.recipient_id
                and rec.draft
                and not rec.review_reason
            )
            allowed = (
                ["approve", "edit_and_approve", "decline", "correct", "keep_open"]
                if can_approve
                else ["correct", "keep_open"]
            )
            rev_id = f"rev-{uuid.uuid4().hex[:12]}"
            db.add(
                Review(
                    project_id=project.id,
                    id=rev_id,
                    finding_id=rec.finding_id,
                    follow_up_id=follow_up_id,
                    prompt=rec.draft or rec.confidence_reason,
                    source_ids=rec.source_ids,
                    status="open",
                    allowed_decisions=allowed,
                    version=1,
                    evidence_revision=rec.evidence_revision,
                    resolution=None,
                )
            )
            append_event(
                db,
                project_id=project.id,
                run_id=run_id,
                type="review.opened",
                resource_type="review",
                resource_id=rev_id,
                summary="Review opened for procurement decision.",
            )


def execute_chat_run(
    project_id: str,
    run_id: str,
    user_text: str,
    *,
    source_ids: list[str] | None = None,
    fallback_equipment_id: str | None = None,
) -> None:
    """Background worker for a run: calls Cue MCP tools, persists results, and posts Amber's reply."""
    session_factory = get_session_factory()
    with session_factory() as db:
        run = db.get(Run, (project_id, run_id))
        project = db.get(Project, project_id)
        if run is None or project is None or run.status in ("succeeded", "failed"):
            return

        now = datetime.now(timezone.utc)
        run.status = "running"
        run.updated_at = now
        append_event(
            db,
            project_id=project_id,
            run_id=run_id,
            type="run.started",
            resource_type="run",
            resource_id=run_id,
            summary="Amber started analyzing your question.",
        )
        db.commit()

        try:
            as_of_iso = project.as_of.isoformat()

            # 0. Extract claims from new supplier reply sources when present
            if source_ids:
                read_result = call_cue_tool(
                    "read_evidence",
                    {
                        "project_id": project_id,
                        "source_ids": source_ids,
                    },
                )
                publish_claims(
                    db,
                    project,
                    read_result.get("claims") or [],
                    fallback_equipment_id=fallback_equipment_id,
                )
                append_event(
                    db,
                    project_id=project_id,
                    run_id=run_id,
                    type="tool.completed",
                    resource_type="tool",
                    resource_id="read_evidence",
                    summary="Extracted claims from incoming evidence.",
                )

            # 1. Forecast delivery for each equipment unit
            equipment_rows = db.scalars(
                select(Equipment).where(Equipment.project_id == project_id).order_by(Equipment.id)
            ).all()
            for eq in equipment_rows:
                forecast = call_cue_tool(
                    "forecast_delivery",
                    {
                        "project_id": project_id,
                        "equipment_id": eq.id,
                        "as_of": as_of_iso,
                    },
                )
                eq.forecast = forecast
            if equipment_rows:
                append_event(
                    db,
                    project_id=project_id,
                    run_id=run_id,
                    type="tool.completed",
                    resource_type="tool",
                    resource_id="forecast_delivery",
                    summary="Updated equipment delivery forecasts.",
                )

            # 2. Rank risks
            rank_result = call_cue_tool(
                "rank_risks",
                {
                    "project_id": project_id,
                    "as_of": as_of_iso,
                },
            )
            append_event(
                db,
                project_id=project_id,
                run_id=run_id,
                type="tool.completed",
                resource_type="tool",
                resource_id="rank_risks",
                summary="Ranked open procurement risks.",
            )

            findings = rank_result.get("findings") or []
            revision = rank_result.get("evidence_revision", project.evidence_revision)
            eq_findings: dict[str, list[str]] = {eq.id: [] for eq in equipment_rows}
            for item in findings:
                _upsert_finding(db, project_id, item)
                eq_id = item.get("equipment_id")
                if eq_id and eq_id in eq_findings:
                    eq_findings[eq_id].append(item["id"])
            for eq in equipment_rows:
                eq.finding_ids = eq_findings[eq.id]
            db.flush()

            # 3. Plan next ask for each ranked finding and apply approval rules
            top_rec: Recommendation | None = None
            for item in findings:
                plan = call_cue_tool(
                    "plan_next_ask",
                    {
                        "project_id": project_id,
                        "finding_id": item["id"],
                        "evidence_revision": revision,
                    },
                )
                rec_row = _upsert_recommendation(db, project_id, plan)
                if top_rec is None:
                    top_rec = rec_row
                _apply_approval_gate(
                    db,
                    project=project,
                    workspace_id=project.workspace_id,
                    run_id=run_id,
                    rec=rec_row,
                )
            if findings:
                append_event(
                    db,
                    project_id=project_id,
                    run_id=run_id,
                    type="tool.completed",
                    resource_type="tool",
                    resource_id="plan_next_ask",
                    summary="Prepared recommended next actions.",
                )

            project.attention_count = len(findings)
            append_event(
                db,
                project_id=project_id,
                run_id=run_id,
                type="project.updated",
                resource_type="project",
                resource_id=project_id,
                summary="Project findings and recommendations updated.",
            )

            # 4. Post Amber's response message
            if findings:
                top_finding = findings[0]
                reply_text = (
                    f"Top risk: {top_finding.get('activity', 'Open item')} — "
                    f"{top_finding.get('reason', 'Needs attention.')}"
                )
                if top_rec is not None and top_rec.draft:
                    reply_text += f"\n\nProposed question:\n{top_rec.draft}"
                source_ids = top_finding.get("source_ids") or []
            else:
                reply_text = (
                    f"Reviewed project evidence at revision {project.evidence_revision} "
                    f"for: {user_text}"
                )
                source_ids = []

            amber_msg = Message(
                project_id=project_id,
                id=f"msg-{uuid.uuid4().hex[:16]}",
                role="amber",
                text=reply_text,
                created_at=datetime.now(timezone.utc),
                run_id=run_id,
                source_ids=source_ids,
            )
            db.add(amber_msg)
            db.flush()

            msg_payload = {
                "id": amber_msg.id,
                "project_id": amber_msg.project_id,
                "role": amber_msg.role,
                "text": amber_msg.text,
                "created_at": amber_msg.created_at.isoformat(),
                "run_id": amber_msg.run_id,
                "source_ids": amber_msg.source_ids,
            }
            append_event(
                db,
                project_id=project_id,
                run_id=run_id,
                type="message.created",
                resource_type="message",
                resource_id=amber_msg.id,
                summary="Amber posted a response.",
                payload={"message": msg_payload},
            )

            run.status = "succeeded"
            run.updated_at = datetime.now(timezone.utc)
            run.result_ids = [amber_msg.id]
            append_event(
                db,
                project_id=project_id,
                run_id=run_id,
                type="run.succeeded",
                resource_type="run",
                resource_id=run_id,
                summary="Analysis completed.",
            )
            db.commit()

        except McpClientError as exc:
            _fail_run(
                db,
                run,
                code=exc.code,
                message=exc.message,
                retryable=exc.retryable,
                current_evidence_revision=exc.current_evidence_revision,
            )
        except Exception as exc:
            _fail_run(
                db,
                run,
                code="temporarily_unavailable",
                message=f"Unexpected error during run: {exc}",
                retryable=True,
            )


def _fail_run(
    db: Session,
    run: Run,
    *,
    code: str,
    message: str,
    retryable: bool,
    current_evidence_revision: int | None = None,
) -> None:
    err_obj: dict = {
        "code": code,
        "message": message,
        "field_errors": [],
        "retryable": retryable,
        "request_id": run.trace_id,
    }
    if current_evidence_revision is not None:
        err_obj["current_evidence_revision"] = current_evidence_revision
    run.status = "failed"
    run.updated_at = datetime.now(timezone.utc)
    run.error = err_obj
    append_event(
        db,
        project_id=run.project_id,
        run_id=run.id,
        type="run.failed",
        resource_type="run",
        resource_id=run.id,
        summary=message,
    )
    db.commit()
