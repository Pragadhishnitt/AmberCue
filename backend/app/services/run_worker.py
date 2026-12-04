from datetime import datetime, timezone
import uuid

from sqlalchemy.orm import Session

from app.db import get_session_factory
from app.models import Message, Project, Run
from app.services.cue_client import McpClientError, call_cue_tool
from app.services.event_writer import append_event


def execute_chat_run(project_id: str, run_id: str, user_text: str) -> None:
    """Background worker for a chat run: calls Cue MCP and records Amber's reply or failure."""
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
            rank_result = call_cue_tool(
                "rank_risks",
                {
                    "project_id": project_id,
                    "as_of": project.as_of.isoformat(),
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
            if findings:
                top_finding = findings[0]
                reply_text = (
                    f"Top risk: {top_finding.get('activity', 'Open item')} — "
                    f"{top_finding.get('reason', 'Needs attention.')}"
                )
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
