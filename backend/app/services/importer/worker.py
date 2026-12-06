"""Background work for imports: preparing a draft after upload, and refreshing Cue's
assessment after a confirmed import has been published."""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.db import get_session_factory
from app.models import ImportJob, Project, Run
from app.services.event_writer import append_event
from app.services.importer import pdf_model, pipeline
from app.services.importer.reader import UnreadableFile

log = logging.getLogger("amber.importer")


def _fail(db: Session, project_id: str, import_id: str, run_id: str, *, code: str, message: str, retryable: bool) -> None:
    db.rollback()
    run = db.get(Run, (project_id, run_id))
    job = db.get(ImportJob, (project_id, import_id))
    now = datetime.now(timezone.utc)
    if job is not None:
        job.status = "failed"
        job.updated_at = now
    if run is not None:
        run.status = "failed"
        run.updated_at = now
        run.error = {"code": code, "message": message, "field_errors": [], "retryable": retryable, "request_id": run.trace_id}
        append_event(
            db, project_id=project_id, run_id=run_id, type="run.failed",
            resource_type="run", resource_id=run_id, summary=message,
        )
    db.commit()


def run_import(project_id: str, import_id: str, run_id: str) -> None:
    """Parse the stored files, extract and ground the facts, and store the draft."""
    with get_session_factory()() as db:
        run = db.get(Run, (project_id, run_id))
        job = db.get(ImportJob, (project_id, import_id))
        project = db.get(Project, project_id)
        if run is None or job is None or project is None or run.status != "queued" or job.status != "processing":
            return

        run.status = "running"
        run.updated_at = datetime.now(timezone.utc)
        append_event(
            db, project_id=project_id, run_id=run_id, type="run.started",
            resource_type="run", resource_id=run_id, summary="Reading the uploaded files.",
        )
        db.commit()

        try:
            draft, extra = pipeline.prepare(db, job, project, trace_id=run.trace_id)
            now = datetime.now(timezone.utc)
            job.sources = draft.sources
            job.records = draft.records
            job.mappings = draft.mappings
            job.open_questions = draft.open_questions
            job.meta = pipeline.stored_meta(draft, extra)
            job.status = "draft_ready"
            job.updated_at = now
            flagged = sum(1 for r in draft.records if r["review_reason"])
            append_event(
                db, project_id=project_id, run_id=run_id, type="import.ready",
                resource_type="import", resource_id=import_id,
                summary=f"Draft ready for review: {len(draft.records)} entries, {flagged} flagged, {len(draft.open_questions)} open questions.",
                payload={
                    "import_id": import_id, "version": job.version, "records": len(draft.records), "flagged": flagged,
                    "open_questions": len(draft.open_questions), "extractor": extra["extractor"], "notes": draft.notes,
                },
            )
            run.status = "succeeded"
            run.updated_at = now
            run.result_ids = [import_id]
            append_event(
                db, project_id=project_id, run_id=run_id, type="run.succeeded",
                resource_type="run", resource_id=run_id, summary="Import draft prepared.",
            )
            db.commit()
        except UnreadableFile as exc:
            _fail(db, project_id, import_id, run_id, code="unsupported_file", message=f"{exc.filename}: {exc.reason}", retryable=False)
        except pdf_model.ModelUnavailable as exc:
            _fail(db, project_id, import_id, run_id, code="temporarily_unavailable", message=exc.message, retryable=exc.retryable)
        except Exception:  # noqa: BLE001 - a background run must always end in a recorded state
            log.exception("import run %s failed", run_id)
            _fail(
                db, project_id, import_id, run_id, code="temporarily_unavailable",
                message="The uploaded files could not be processed. Try the upload again.", retryable=True,
            )


def assess_after_confirm(project_id: str, run_id: str) -> None:
    """Ask Cue to re-rank the project now that new evidence is published.

    Best effort: the import is already published and its run has succeeded. If Cue is
    unreachable the project keeps its previous findings until the next run refreshes them.
    """
    from app.services.assessment import sync_project_assessment
    from app.services.cue_client import McpClientError

    with get_session_factory()() as db:
        project = db.get(Project, project_id)
        if project is None or project.status != "active":
            return
        try:
            sync_project_assessment(db, project, run_id=run_id, emit_events=True)
            db.commit()
        except McpClientError as exc:
            db.rollback()
            log.warning("assessment after import skipped: %s", exc.message)
        except Exception:  # noqa: BLE001
            db.rollback()
            log.exception("assessment after import failed")
