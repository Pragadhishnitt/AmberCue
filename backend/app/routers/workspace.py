from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import AuthContext, get_current_auth, require_csrf
from app.errors import ApiException
from app.models import Project, WorkspaceSetting
from app.schemas.workspace import WorkspaceChange, WorkspaceSettingsOut
from app.services.assessment import propagate_automation_change

router = APIRouter(prefix="/api/v1/workspace", tags=["workspace"])


@router.get("/settings", response_model=WorkspaceSettingsOut, status_code=status.HTTP_200_OK)
def get_workspace_settings(
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> WorkspaceSettingsOut:
    setting = db.get(WorkspaceSetting, auth.user.workspace_id)
    if setting is None:
        raise ApiException(
            status_code=404,
            code="not_found",
            message="Workspace settings not found.",
        )
    return WorkspaceSettingsOut(
        auto_follow_ups=setting.auto_follow_up,
        version=setting.version,
    )


@router.patch("/settings", response_model=WorkspaceSettingsOut, status_code=status.HTTP_200_OK)
def set_workspace_settings(
    payload: WorkspaceChange,
    auth: AuthContext = Depends(require_csrf),
    db: Session = Depends(get_db),
) -> WorkspaceSettingsOut:
    workspace_id = auth.user.workspace_id
    now = datetime.now(timezone.utc)

    # Atomic optimistic-locking update: succeeds only if version matches expected_version
    stmt = (
        update(WorkspaceSetting)
        .where(
            WorkspaceSetting.workspace_id == workspace_id,
            WorkspaceSetting.version == payload.expected_version,
        )
        .values(
            auto_follow_up=payload.auto_follow_ups,
            version=WorkspaceSetting.version + 1,
            updated_at=now,
        )
        .returning(WorkspaceSetting.auto_follow_up, WorkspaceSetting.version)
    )
    updated = db.execute(stmt).first()
    if updated is None:
        db.rollback()
        current = db.get(WorkspaceSetting, workspace_id)
        if current is None:
            raise ApiException(
                status_code=404,
                code="not_found",
                message="Workspace settings not found.",
            )
        raise ApiException(
            status_code=409,
            code="stale_version",
            message="Workspace settings have been modified since you loaded them.",
            current_version=current.version,
        )

    inheriting_projects = db.scalars(
        select(Project).where(
            Project.workspace_id == workspace_id,
            Project.auto_follow_ups_mode == "inherit",
        )
    ).all()
    for proj in inheriting_projects:
        propagate_automation_change(db, proj)
    db.commit()

    return WorkspaceSettingsOut(
        auto_follow_ups=updated.auto_follow_up,
        version=updated.version,
    )
