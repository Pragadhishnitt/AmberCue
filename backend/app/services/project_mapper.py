from sqlalchemy.orm import Session

from app.models import Project, WorkspaceSetting
from app.schemas.projects import ProjectOut, ProjectSettingsOut


def compute_project_settings(
    mode: str,
    version: int,
    workspace_auto_follow_up: bool,
) -> ProjectSettingsOut:
    if mode == "inherit":
        effective = workspace_auto_follow_up
        source = "workspace"
    else:
        effective = mode == "on"
        source = "project"

    return ProjectSettingsOut(
        auto_follow_ups_mode=mode,  # type: ignore[arg-type]
        effective_auto_follow_ups=effective,
        effective_source=source,  # type: ignore[arg-type]
        version=version,
    )


def get_workspace_auto_follow_up(db: Session, workspace_id: str) -> bool:
    ws_setting = db.get(WorkspaceSetting, workspace_id)
    return ws_setting.auto_follow_up if ws_setting is not None else False


def to_project_out(project: Project, workspace_auto_follow_up: bool) -> ProjectOut:
    return ProjectOut(
        id=project.id,
        name=project.name,
        timezone=project.timezone,
        kind=project.kind,  # type: ignore[arg-type]
        status=project.status,  # type: ignore[arg-type]
        attention_count=project.attention_count,
        evidence_revision=project.evidence_revision,
        settings=compute_project_settings(
            project.auto_follow_ups_mode,
            project.settings_version,
            workspace_auto_follow_up,
        ),
        as_of=project.as_of,
    )
