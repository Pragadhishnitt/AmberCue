from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import ProjectEvent


def next_event_cursor(db: Session, project_id: str) -> int:
    current_max = db.scalar(
        select(func.coalesce(func.max(ProjectEvent.cursor), 0)).where(
            ProjectEvent.project_id == project_id
        )
    )
    return int(current_max or 0) + 1


def append_event(
    db: Session,
    *,
    project_id: str,
    run_id: str | None,
    type: str,
    resource_type: str,
    resource_id: str,
    summary: str,
    payload: dict | None = None,
) -> ProjectEvent:
    cursor = next_event_cursor(db, project_id)
    ev = ProjectEvent(
        project_id=project_id,
        cursor=cursor,
        run_id=run_id,
        at=datetime.now(timezone.utc),
        type=type,
        resource_type=resource_type,
        resource_id=resource_id,
        summary=summary,
        payload=payload,
    )
    db.add(ev)
    db.flush()
    return ev
