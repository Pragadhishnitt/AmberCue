from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import AuthContext, get_current_auth, require_csrf
from app.errors import ApiException
from app.idempotency import (
    canonical_hash,
    lookup_idempotent_replay,
    require_idempotency_key,
    save_idempotent_response,
)
from app.models import Project
from app.schemas.projects import NewProject, ProjectChange, ProjectOut, ProjectSettingsOut
from app.services.assessment import propagate_automation_change, sync_project_assessment
from app.services.cue_client import McpClientError
from app.services.project_mapper import (
    compute_project_settings,
    get_workspace_auto_follow_up,
    to_project_out,
)
from app.services.sample_loader import populate_alpha_records

router = APIRouter(prefix="/api/v1/projects", tags=["projects"])


@router.get("", response_model=list[ProjectOut], status_code=status.HTTP_200_OK)
def list_projects(
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> list[ProjectOut]:
    workspace_id = auth.user.workspace_id
    ws_auto = get_workspace_auto_follow_up(db, workspace_id)
    rows = db.scalars(
        select(Project)
        .where(Project.workspace_id == workspace_id)
        .order_by(Project.created_at.desc())
    ).all()
    return [to_project_out(p, ws_auto) for p in rows]


@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: NewProject,
    auth: AuthContext = Depends(require_csrf),
    idempotency_key: str = Depends(require_idempotency_key),
    db: Session = Depends(get_db),
) -> ProjectOut | JSONResponse:
    workspace_id = auth.user.workspace_id
    req_hash = canonical_hash(payload.model_dump())

    replay = lookup_idempotent_replay(
        db,
        workspace_id=workspace_id,
        project_scope="",
        operation="createProject",
        idempotency_key=idempotency_key,
        request_hash=req_hash,
    )
    if replay is not None:
        return JSONResponse(status_code=replay.status_code, content=replay.response_body)

    ws_auto = get_workspace_auto_follow_up(db, workspace_id)
    project = Project(
        workspace_id=workspace_id,
        name=payload.name,
        timezone=payload.timezone,
        kind="uploaded",
        status="draft",
        attention_count=0,
        evidence_revision=0,
        as_of=datetime.now(timezone.utc),
        auto_follow_ups_mode="inherit",
        settings_version=1,
    )
    db.add(project)
    db.flush()

    out = to_project_out(project, ws_auto)
    save_idempotent_response(
        db,
        workspace_id=workspace_id,
        project_scope="",
        operation="createProject",
        idempotency_key=idempotency_key,
        request_hash=req_hash,
        status_code=status.HTTP_201_CREATED,
        response_body=out.model_dump(mode="json"),
    )

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        replay = lookup_idempotent_replay(
            db,
            workspace_id=workspace_id,
            project_scope="",
            operation="createProject",
            idempotency_key=idempotency_key,
            request_hash=req_hash,
        )
        if replay is not None:
            return JSONResponse(status_code=replay.status_code, content=replay.response_body)
        raise ApiException(status_code=409, code="idempotency_conflict", message="Conflicting request.") from exc

    return out


@router.post("/sample", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_sample(
    auth: AuthContext = Depends(require_csrf),
    idempotency_key: str = Depends(require_idempotency_key),
    db: Session = Depends(get_db),
) -> ProjectOut | JSONResponse:
    workspace_id = auth.user.workspace_id
    req_hash = canonical_hash({"operation": "createSample"})

    replay = lookup_idempotent_replay(
        db,
        workspace_id=workspace_id,
        project_scope="",
        operation="createSample",
        idempotency_key=idempotency_key,
        request_hash=req_hash,
    )
    if replay is not None:
        return JSONResponse(status_code=replay.status_code, content=replay.response_body)

    ws_auto = get_workspace_auto_follow_up(db, workspace_id)
    project = Project(
        workspace_id=workspace_id,
        name="Project Alpha",
        timezone="Asia/Kolkata",
        kind="sample",
        status="active",
        attention_count=0,
        evidence_revision=0,
        as_of=datetime.now(timezone.utc),
        auto_follow_ups_mode="inherit",
        settings_version=1,
    )
    db.add(project)
    db.flush()

    populate_alpha_records(db, project, event_summary="Sample Project Alpha created.")

    out = to_project_out(project, ws_auto)
    save_idempotent_response(
        db,
        workspace_id=workspace_id,
        project_scope="",
        operation="createSample",
        idempotency_key=idempotency_key,
        request_hash=req_hash,
        status_code=status.HTTP_201_CREATED,
        response_body=out.model_dump(mode="json"),
    )

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        replay = lookup_idempotent_replay(
            db,
            workspace_id=workspace_id,
            project_scope="",
            operation="createSample",
            idempotency_key=idempotency_key,
            request_hash=req_hash,
        )
        if replay is not None:
            return JSONResponse(status_code=replay.status_code, content=replay.response_body)
        raise ApiException(status_code=409, code="idempotency_conflict", message="Conflicting request.") from exc

    try:
        sync_project_assessment(db, project, emit_events=False)
        db.commit()
    except McpClientError:
        db.rollback()

    return to_project_out(project, ws_auto)


@router.get("/{project_id}", response_model=ProjectOut, status_code=status.HTTP_200_OK)
def get_project(
    project_id: str,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> ProjectOut:
    workspace_id = auth.user.workspace_id
    project = db.scalar(
        select(Project).where(Project.id == project_id, Project.workspace_id == workspace_id)
    )
    if project is None:
        raise ApiException(
            status_code=404,
            code="not_found",
            message="Project not found.",
        )
    ws_auto = get_workspace_auto_follow_up(db, workspace_id)
    return to_project_out(project, ws_auto)


@router.get("/{project_id}/settings", response_model=ProjectSettingsOut, status_code=status.HTTP_200_OK)
def get_project_settings(
    project_id: str,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> ProjectSettingsOut:
    workspace_id = auth.user.workspace_id
    project = db.scalar(
        select(Project).where(Project.id == project_id, Project.workspace_id == workspace_id)
    )
    if project is None:
        raise ApiException(status_code=404, code="not_found", message="Project not found.")

    ws_auto = get_workspace_auto_follow_up(db, workspace_id)
    return compute_project_settings(
        project.auto_follow_ups_mode,
        project.settings_version,
        ws_auto,
    )


@router.patch("/{project_id}/settings", response_model=ProjectSettingsOut, status_code=status.HTTP_200_OK)
def set_project_settings(
    project_id: str,
    payload: ProjectChange,
    auth: AuthContext = Depends(require_csrf),
    db: Session = Depends(get_db),
) -> ProjectSettingsOut:
    workspace_id = auth.user.workspace_id
    stmt = (
        update(Project)
        .where(
            Project.id == project_id,
            Project.workspace_id == workspace_id,
            Project.settings_version == payload.expected_version,
        )
        .values(
            auto_follow_ups_mode=payload.auto_follow_ups_mode,
            settings_version=Project.settings_version + 1,
        )
        .returning(Project.auto_follow_ups_mode, Project.settings_version)
    )
    updated = db.execute(stmt).first()
    if updated is None:
        db.rollback()
        current = db.scalar(
            select(Project).where(Project.id == project_id, Project.workspace_id == workspace_id)
        )
        if current is None:
            raise ApiException(status_code=404, code="not_found", message="Project not found.")
        raise ApiException(
            status_code=409,
            code="stale_version",
            message="Project settings have been modified since you loaded them.",
            current_version=current.settings_version,
        )

    project = db.scalar(
        select(Project).where(Project.id == project_id, Project.workspace_id == workspace_id)
    )
    if project is not None:
        propagate_automation_change(db, project)
    db.commit()

    ws_auto = get_workspace_auto_follow_up(db, workspace_id)
    return compute_project_settings(
        updated.auto_follow_ups_mode,
        updated.settings_version,
        ws_auto,
    )
