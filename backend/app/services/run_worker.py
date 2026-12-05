from datetime import datetime, timezone
import uuid

from sqlalchemy.orm import Session

from app.db import get_session_factory
from app.models import Message, Project, Run
from app.services.assessment import ingest_reply_evidence, sync_project_assessment
from app.services.cue_client import McpClientError
from app.services.event_writer import append_event


def _format_amber_reply(
    project: Project,
    assessment: dict,
    user_text: str,
    *,
    is_reply: bool,
    read_result: dict | None = None,
) -> tuple[str, list[str]]:
    findings = assessment.get("findings") or []
    recommendations = {r["finding_id"]: r for r in assessment.get("recommendations") or []}
    if findings:
        top = findings[0]
        rec = recommendations.get(top["id"])
        prefix = "Processed supplier reply." if is_reply else f"Top risk (#{top['rank']}): {top.get('activity') or 'Open item'}."
        parts = [f"{prefix} {top.get('reason', 'Needs attention.')}"]
        if rec:
            action = rec.get("action")
            if action == "ask" and rec.get("draft"):
                parts.append(f"Next action: ask {rec.get('recipient_id') or 'contact'} — \"{rec['draft']}\"")
            elif action == "request_review" and rec.get("review_reason"):
                parts.append(f"Next action: human review required — {rec['review_reason']}")
            elif action == "alert_internal":
                parts.append(f"Next action: alert internal team ({rec.get('decision_supported', 'decision needed')}).")
            elif action == "wait":
                parts.append("Next action: wait (no outreach needed right now).")
        source_ids = list(dict.fromkeys((rec or {}).get("source_ids") or top.get("source_ids") or []))
        return " ".join(parts), source_ids

    if is_reply and read_result:
        claims = read_result.get("claims") or []
        source_ids = [s["id"] for s in read_result.get("sources") or [] if s.get("id")]
        return (
            f"Processed supplier reply ({len(claims)} claim(s) recorded); no open procurement blockers remain.",
            source_ids,
        )

    return (
        f"Reviewed project evidence at revision {assessment.get('evidence_revision', project.evidence_revision)} "
        f"for: {user_text}",
        [],
    )


def execute_chat_run(
    project_id: str,
    run_id: str,
    user_text: str,
    *,
    source_id: str | None = None,
    follow_up_id: str | None = None,
) -> None:
    """Background worker for chat/reply runs: calls Cue MCP tools and persists Amber state."""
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
            summary="Amber started analyzing the latest evidence.",
        )
        db.commit()

        try:
            read_result = None
            if source_id is not None:
                read_result = ingest_reply_evidence(
                    db,
                    project,
                    source_id=source_id,
                    run_id=run_id,
                    follow_up_id=follow_up_id,
                    emit_events=True,
                )

            assessment = sync_project_assessment(db, project, run_id=run_id, emit_events=True)
            reply_text, source_ids = _format_amber_reply(
                project,
                assessment,
                user_text,
                is_reply=source_id is not None,
                read_result=read_result,
            )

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
            _fail_run(db, run, code=exc.code, message=exc.message, retryable=exc.retryable)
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
) -> None:
    err_obj = {
        "code": code,
        "message": message,
        "field_errors": [],
        "retryable": retryable,
        "request_id": run.trace_id,
    }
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
