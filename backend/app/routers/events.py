import asyncio
import json

from fastapi import APIRouter, Depends, Header, Query, Request, status
from fastapi.responses import JSONResponse, StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db, get_session_factory
from app.deps import AuthContext, get_current_auth, get_project_or_404
from app.models import Message, ProjectEvent
from app.schemas.events import EventOut, EventPageOut, MessageOut

router = APIRouter(prefix="/api/v1/projects/{project_id}", tags=["events"])


def _to_message_out(m: Message) -> MessageOut:
    return MessageOut(
        id=m.id,
        project_id=m.project_id,
        role=m.role,  # type: ignore[arg-type]
        text=m.text,
        created_at=m.created_at,
        run_id=m.run_id,
        source_ids=m.source_ids,
    )


def _to_event_out(ev: ProjectEvent) -> EventOut:
    msg = None
    if ev.type == "message.created" and ev.payload and "message" in ev.payload:
        msg = MessageOut(**ev.payload["message"])
    return EventOut(
        cursor=ev.cursor,
        project_id=ev.project_id,
        run_id=ev.run_id,
        at=ev.at,
        type=ev.type,  # type: ignore[arg-type]
        resource_type=ev.resource_type,  # type: ignore[arg-type]
        resource_id=ev.resource_id,
        summary=ev.summary,
        message=msg,
    )


@router.get("/messages", response_model=list[MessageOut], status_code=status.HTTP_200_OK)
def list_messages(
    project_id: str,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> list[MessageOut]:
    get_project_or_404(db, project_id, auth.user.workspace_id)
    rows = db.scalars(
        select(Message)
        .where(Message.project_id == project_id)
        .order_by(Message.created_at.asc(), Message.id.asc())
    ).all()
    return [_to_message_out(m) for m in rows]


@router.get("/events", response_model=EventPageOut, status_code=status.HTTP_200_OK)
def list_events(
    project_id: str,
    after: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> JSONResponse:
    get_project_or_404(db, project_id, auth.user.workspace_id)
    rows = db.scalars(
        select(ProjectEvent)
        .where(ProjectEvent.project_id == project_id, ProjectEvent.cursor > after)
        .order_by(ProjectEvent.cursor.asc())
        .limit(limit)
    ).all()

    items = [_to_event_out(ev).model_dump(mode="json", exclude_none=True) for ev in rows]
    # Keep explicit null for run_id when None; only omit message when not message.created
    for item, ev in zip(items, rows):
        if "run_id" not in item:
            item["run_id"] = ev.run_id
    next_cursor = rows[-1].cursor if rows else after
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"items": items, "next_cursor": next_cursor},
    )


def _format_sse(ev: ProjectEvent) -> str:
    ev_out = _to_event_out(ev)
    data = ev_out.model_dump(mode="json", exclude_none=True)
    if "run_id" not in data:
        data["run_id"] = ev.run_id
    return f"id: {ev.cursor}\nevent: {ev.type}\ndata: {json.dumps(data)}\n\n"


@router.get("/events/stream", status_code=status.HTTP_200_OK)
async def stream_events(
    project_id: str,
    request: Request,
    after: int = Query(default=0, ge=0),
    last_event_id: str | None = Header(default=None, alias="Last-Event-ID"),
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    get_project_or_404(db, project_id, auth.user.workspace_id)

    cursor = after
    if last_event_id is not None and last_event_id.isdigit():
        cursor = int(last_event_id)

    session_factory = get_session_factory()

    async def event_generator():
        nonlocal cursor
        idle_ticks = 0
        while True:
            if await request.is_disconnected():
                break

            with session_factory() as poll_db:
                rows = poll_db.scalars(
                    select(ProjectEvent)
                    .where(
                        ProjectEvent.project_id == project_id,
                        ProjectEvent.cursor > cursor,
                    )
                    .order_by(ProjectEvent.cursor.asc())
                    .limit(100)
                ).all()

            if rows:
                idle_ticks = 0
                for ev in rows:
                    yield _format_sse(ev)
                    cursor = ev.cursor
            else:
                idle_ticks += 1
                if idle_ticks >= 30:  # ~15s heartbeat
                    idle_ticks = 0
                    yield ": heartbeat\n\n"

            await asyncio.sleep(0.5)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
