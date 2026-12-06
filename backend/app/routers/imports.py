"""Imports: upload PDFs/CSVs, review the draft, save edits, confirm and publish.

An unconfirmed draft lives only in the `imports` table, so it contributes no facts
to Amber or Cue. Confirming publishes the reviewed entries, the corrections and a
new evidence revision in one transaction.
"""

from datetime import datetime, timezone
import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, File, Request, UploadFile, status
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import AuthContext, get_current_auth, get_project_or_404, require_csrf
from app.errors import ApiException
from app.idempotency import (
    canonical_hash,
    lookup_idempotent_replay,
    require_idempotency_key,
    save_idempotent_response,
)
from app.models import Document, ImportJob, Run
from app.schemas.actions import AcceptedOut, VersionCheck
from app.schemas.imports import DraftChange, ImportAcceptedOut, ImportDraftOut
from app.services.event_writer import append_event
from app.services.importer import edits, publish, storage, worker
from app.services.importer.reader import MAX_FILES, MAX_TOTAL_BYTES, UnreadableFile, sniff_media_type

router = APIRouter(prefix="/api/v1/projects/{project_id}", tags=["imports"])

_MAX_FILENAME = 200


def _status_url(project_id: str, run_id: str) -> str:
    return f"/api/v1/projects/{project_id}/runs/{run_id}"


def _draft_out(job: ImportJob) -> ImportDraftOut:
    return ImportDraftOut(
        id=job.id,
        project_id=job.project_id,
        status=job.status,  # type: ignore[arg-type]
        version=job.version,
        documents=job.documents,
        sources=job.sources,
        records=job.records,
        mappings=job.mappings,
        open_questions=job.open_questions,
        run_id=job.run_id,
    )


def _get_job(db: Session, project_id: str, import_id: str, *, lock: bool = False) -> ImportJob:
    query = select(ImportJob).where(ImportJob.project_id == project_id, ImportJob.id == import_id)
    if lock:
        query = query.with_for_update()
    job = db.scalar(query)
    if job is None:
        raise ApiException(status_code=404, code="not_found", message="Import not found.")
    return job


def _require_editable(job: ImportJob) -> None:
    if job.status == "draft_ready":
        return
    messages = {
        "processing": "The draft is still being prepared.",
        "confirmed": "This import is already confirmed. Upload the files again to make further changes.",
        "failed": "This import failed. Upload the files again.",
    }
    raise ApiException(status_code=409, code="invalid_state", message=messages.get(job.status, "The import cannot be changed."))


def _display_name(raw: str | None, index: int) -> str:
    """The uploaded name, for display only. Storage paths never use it."""
    name = (raw or "").replace("\\", "/").rsplit("/", 1)[-1]
    name = "".join(ch for ch in name if ch.isprintable()).strip()
    return name[:_MAX_FILENAME] or f"file-{index}"


@router.post("/imports", response_model=ImportAcceptedOut, status_code=status.HTTP_202_ACCEPTED)
def upload_import(
    project_id: str,
    request: Request,
    background_tasks: BackgroundTasks,
    files: list[UploadFile] = File(...),
    auth: AuthContext = Depends(require_csrf),
    db: Session = Depends(get_db),
) -> ImportAcceptedOut | JSONResponse:
    project = get_project_or_404(db, project_id, auth.user.workspace_id)
    workspace_id = auth.user.workspace_id
    idempotency_key = require_idempotency_key(request)

    if not 1 <= len(files) <= MAX_FILES:
        raise ApiException(
            status_code=422, code="invalid_input", message=f"Upload between 1 and {MAX_FILES} files.",
            field_errors=[{"path": "files", "message": f"Between 1 and {MAX_FILES} files are allowed."}],
        )

    # Read within the size limit, then decide each file's type from its bytes.
    uploads: list[dict] = []
    remaining = MAX_TOTAL_BYTES
    for index, upload in enumerate(files, start=1):
        data = upload.file.read(remaining + 1)
        remaining -= len(data)
        if remaining < 0:
            raise ApiException(
                status_code=413, code="upload_too_large",
                message=f"The files are larger than {MAX_TOTAL_BYTES // (1024 * 1024)} MiB in total.",
            )
        filename = _display_name(upload.filename, index)
        try:
            media_type = sniff_media_type(filename, data)
        except UnreadableFile as exc:
            raise ApiException(
                status_code=422, code="unsupported_file", message=f"{filename}: {exc.reason}",
                field_errors=[{"path": f"files.{index - 1}", "message": exc.reason}],
            ) from exc
        sha256 = storage.digest(data)
        if any(item["sha256"] == sha256 for item in uploads):
            continue  # the same file selected twice
        uploads.append({"filename": filename, "media_type": media_type, "sha256": sha256, "size": len(data), "data": data})

    req_hash = canonical_hash([{k: item[k] for k in ("filename", "sha256", "size")} for item in uploads])
    replay = lookup_idempotent_replay(
        db, workspace_id=workspace_id, project_scope=project_id, operation="uploadImport",
        idempotency_key=idempotency_key, request_hash=req_hash,
    )
    if replay is not None:
        return JSONResponse(status_code=replay.status_code, content=replay.response_body)

    now = datetime.now(timezone.utc)
    import_id = f"imp-{uuid.uuid4().hex[:16]}"
    run_id = f"run-{uuid.uuid4().hex[:16]}"

    documents: list[dict] = []
    for item in uploads:
        document_id = storage.document_id_for(item["sha256"])
        storage_key = storage.save_original(project.id, document_id, item["media_type"], item["data"])
        existing = db.get(Document, (project_id, document_id))
        if existing is None:
            db.add(
                Document(
                    project_id=project_id, id=document_id, filename=item["filename"],
                    media_type=item["media_type"], storage_key=storage_key,
                )
            )
        else:
            existing.storage_key = storage_key
        documents.append({"id": document_id, "filename": item["filename"], "media_type": item["media_type"]})

    db.add(
        ImportJob(
            project_id=project_id, id=import_id, status="processing", version=1, run_id=run_id,
            created_by=auth.user.id, created_at=now, updated_at=now, documents=documents,
            sources=[], records=[], mappings=[], open_questions=[],
            meta={"files": [{k: item[k] for k in ("filename", "sha256", "size")} for item in uploads]},
        )
    )
    db.add(
        Run(
            project_id=project_id, id=run_id, trace_id=f"trace-{uuid.uuid4().hex[:16]}", trigger="import",
            status="queued", created_at=now, updated_at=now, result_ids=[], error=None,
        )
    )
    db.flush()
    append_event(
        db, project_id=project_id, run_id=run_id, type="run.queued", resource_type="run", resource_id=run_id,
        summary=f"Import queued: {', '.join(d['filename'] for d in documents)}.",
    )

    out = ImportAcceptedOut(import_id=import_id, run_id=run_id, status_url=_status_url(project_id, run_id))
    save_idempotent_response(
        db, workspace_id=workspace_id, project_scope=project_id, operation="uploadImport",
        idempotency_key=idempotency_key, request_hash=req_hash,
        status_code=status.HTTP_202_ACCEPTED, response_body=out.model_dump(mode="json"),
    )
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        replay = lookup_idempotent_replay(
            db, workspace_id=workspace_id, project_scope=project_id, operation="uploadImport",
            idempotency_key=idempotency_key, request_hash=req_hash,
        )
        if replay is not None:
            return JSONResponse(status_code=replay.status_code, content=replay.response_body)
        raise ApiException(status_code=409, code="idempotency_conflict", message="Conflicting request.") from exc

    background_tasks.add_task(worker.run_import, project_id, import_id, run_id)
    return out


@router.get("/imports/{import_id}", response_model=ImportDraftOut, status_code=status.HTTP_200_OK)
def get_import(
    project_id: str,
    import_id: str,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> ImportDraftOut:
    get_project_or_404(db, project_id, auth.user.workspace_id)
    return _draft_out(_get_job(db, project_id, import_id))


@router.patch("/imports/{import_id}/draft", response_model=ImportDraftOut, status_code=status.HTTP_200_OK)
def edit_draft(
    project_id: str,
    import_id: str,
    payload: DraftChange,
    auth: AuthContext = Depends(require_csrf),
    db: Session = Depends(get_db),
) -> ImportDraftOut:
    project = get_project_or_404(db, project_id, auth.user.workspace_id)
    job = _get_job(db, project_id, import_id, lock=True)
    _require_editable(job)
    if job.version != payload.expected_version:
        raise ApiException(
            status_code=409, code="stale_version",
            message="The draft changed before this edit. Reload it and review the changes.",
            current_version=job.version,
        )
    try:
        edits.apply_edit(
            db, job, project,
            records=[r.model_dump() for r in payload.records],
            mappings=[m.model_dump() for m in payload.mappings],
            open_questions=payload.open_questions,
            user_id=auth.user.id,
            now=datetime.now(timezone.utc),
        )
    except (UnreadableFile, OSError) as exc:
        db.rollback()
        raise ApiException(
            status_code=409, code="invalid_state",
            message="A stored file of this import can no longer be read. Upload the files again.",
        ) from exc
    db.commit()
    return _draft_out(job)


@router.post("/imports/{import_id}/confirm", response_model=AcceptedOut, status_code=status.HTTP_202_ACCEPTED)
def confirm_import(
    project_id: str,
    import_id: str,
    payload: VersionCheck,
    request: Request,
    background_tasks: BackgroundTasks,
    auth: AuthContext = Depends(require_csrf),
    db: Session = Depends(get_db),
) -> AcceptedOut | JSONResponse:
    project = get_project_or_404(db, project_id, auth.user.workspace_id)
    workspace_id = auth.user.workspace_id
    idempotency_key = require_idempotency_key(request)
    req_hash = canonical_hash({"import_id": import_id, "expected_version": payload.expected_version})

    # A replayed confirmation returns the first answer even though the version has moved on since.
    replay = lookup_idempotent_replay(
        db, workspace_id=workspace_id, project_scope=project_id, operation="confirmImport",
        idempotency_key=idempotency_key, request_hash=req_hash,
    )
    if replay is not None:
        return JSONResponse(status_code=replay.status_code, content=replay.response_body)

    job = _get_job(db, project_id, import_id, lock=True)
    # A concurrent duplicate of this request may have finished while this one waited for the row lock.
    replay = lookup_idempotent_replay(
        db, workspace_id=workspace_id, project_scope=project_id, operation="confirmImport",
        idempotency_key=idempotency_key, request_hash=req_hash,
    )
    if replay is not None:
        return JSONResponse(status_code=replay.status_code, content=replay.response_body)
    _require_editable(job)
    if job.version != payload.expected_version:
        raise ApiException(
            status_code=409, code="stale_version",
            message="Save or reload the latest draft version before confirming.",
            current_version=job.version,
        )
    errors: list[dict[str, str]] = []
    edits.check_sources(db, job, job.records, errors)
    if errors:
        raise ApiException(
            status_code=422, code="invalid_input", field_errors=errors[:50],
            message="The draft cites evidence that is not part of this project.",
        )

    now = datetime.now(timezone.utc)
    run_id = f"run-{uuid.uuid4().hex[:16]}"
    run = Run(
        project_id=project_id, id=run_id, trace_id=f"trace-{uuid.uuid4().hex[:16]}", trigger="confirm",
        status="succeeded", created_at=now, updated_at=now, result_ids=[import_id], error=None,
    )
    db.add(run)
    db.flush()
    append_event(
        db, project_id=project_id, run_id=run_id, type="run.started", resource_type="run", resource_id=run_id,
        summary="Publishing the confirmed import.",
    )

    outcome = publish.publish(db, project, job)
    activated = project.status != "active"
    project.status = "active"
    project.evidence_revision += 1
    if project.kind != "sample":
        project.as_of = now  # a sample project keeps its scripted clock
    job.status = "confirmed"
    job.version += 1
    job.run_id = run_id
    job.updated_at = now
    job.meta = {
        **(job.meta or {}),
        "confirmed": {"by": auth.user.id, "at": now.isoformat(), "evidence_revision": project.evidence_revision},
        "published": outcome.published,
        "withheld": outcome.withheld,
        "publish_notes": outcome.notes,
    }
    db.flush()

    append_event(
        db, project_id=project_id, run_id=run_id, type="import.confirmed", resource_type="import", resource_id=import_id,
        summary=outcome.summary(),
        payload={
            "import_id": import_id, "version": job.version, "evidence_revision": project.evidence_revision,
            "published": len(outcome.published), "withheld": len(outcome.withheld),
            "equipment_ids": outcome.equipment_ids, "order_ids": outcome.order_ids, "supplier_ids": outcome.supplier_ids,
            "open_questions": job.open_questions, "notes": outcome.notes,
        },
    )
    append_event(
        db, project_id=project_id, run_id=run_id, type="project.updated", resource_type="project", resource_id=project_id,
        summary="Project activated by its first confirmed import." if activated else "Project evidence updated by a confirmed import.",
        payload={"status": project.status, "evidence_revision": project.evidence_revision},
    )
    append_event(
        db, project_id=project_id, run_id=run_id, type="run.succeeded", resource_type="run", resource_id=run_id,
        summary="Import published.",
    )

    out = AcceptedOut(run_id=run_id, status_url=_status_url(project_id, run_id))
    save_idempotent_response(
        db, workspace_id=workspace_id, project_scope=project_id, operation="confirmImport",
        idempotency_key=idempotency_key, request_hash=req_hash,
        status_code=status.HTTP_202_ACCEPTED, response_body=out.model_dump(mode="json"),
    )
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        replay = lookup_idempotent_replay(
            db, workspace_id=workspace_id, project_scope=project_id, operation="confirmImport",
            idempotency_key=idempotency_key, request_hash=req_hash,
        )
        if replay is not None:
            return JSONResponse(status_code=replay.status_code, content=replay.response_body)
        raise ApiException(status_code=409, code="idempotency_conflict", message="Conflicting request.") from exc

    background_tasks.add_task(worker.assess_after_confirm, project_id, run_id)
    return out
