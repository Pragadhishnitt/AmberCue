from datetime import datetime, timezone
import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, status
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
    save_idempotent_response,
)
from app.models import Message, Run
from app.schemas.runs import MessageAcceptedOut, MessageInput, RunOut
from app.services.event_writer import append_event
from app.services.run_worker import execute_chat_run

router = APIRouter(prefix="/api/v1/projects/{project_id}", tags=["runs"])


@router.post(
    "/messages",
    response_model=MessageAcceptedOut,
    status_code=status.HTTP_202_ACCEPTED,
)
def send_message(
    project_id: str,
    payload: MessageInput,
    background_tasks: BackgroundTasks,
    auth: AuthContext = Depends(require_csrf),
    db: Session = Depends(get_db),
) -> MessageAcceptedOut | JSONResponse:
    get_project_or_404(db, project_id, auth.user.workspace_id)
    workspace_id = auth.user.workspace_id
    req_hash = canonical_hash({"text": payload.text})

    replay = lookup_idempotent_replay(
        db,
        workspace_id=workspace_id,
        project_scope=project_id,
        operation="sendMessage",
        idempotency_key=payload.client_message_id,
        request_hash=req_hash,
    )
    if replay is not None:
        return JSONResponse(status_code=replay.status_code, content=replay.response_body)

    now = datetime.now(timezone.utc)
    msg_id = f"msg-{uuid.uuid4().hex[:16]}"
    run_id = f"run-{uuid.uuid4().hex[:16]}"
    trace_id = f"trace-{uuid.uuid4().hex[:16]}"

    user_msg = Message(
        project_id=project_id,
        id=msg_id,
        role="user",
        text=payload.text,
        created_at=now,
        run_id=run_id,
        source_ids=[],
        client_message_id=payload.client_message_id,
    )
    run = Run(
        project_id=project_id,
        id=run_id,
        trace_id=trace_id,
        trigger="chat",
        status="queued",
        created_at=now,
        updated_at=now,
        result_ids=[],
        error=None,
    )
    db.add(user_msg)
    db.add(run)
    db.flush()

    append_event(
        db,
        project_id=project_id,
        run_id=run_id,
        type="message.created",
        resource_type="message",
        resource_id=msg_id,
        summary="User sent a message to Amber.",
        payload={
            "message": {
                "id": msg_id,
                "project_id": project_id,
                "role": "user",
                "text": payload.text,
                "created_at": now.isoformat(),
                "run_id": run_id,
                "source_ids": [],
            }
        },
    )
    append_event(
        db,
        project_id=project_id,
        run_id=run_id,
        type="run.queued",
        resource_type="run",
        resource_id=run_id,
        summary="Analysis run queued.",
    )

    out = MessageAcceptedOut(
        message_id=msg_id,
        run_id=run_id,
        status_url=f"/api/v1/projects/{project_id}/runs/{run_id}",
    )
    save_idempotent_response(
        db,
        workspace_id=workspace_id,
        project_scope=project_id,
        operation="sendMessage",
        idempotency_key=payload.client_message_id,
        request_hash=req_hash,
        status_code=status.HTTP_202_ACCEPTED,
        response_body=out.model_dump(mode="json"),
    )

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        replay = lookup_idempotent_replay(
            db,
            workspace_id=workspace_id,
            project_scope=project_id,
            operation="sendMessage",
            idempotency_key=payload.client_message_id,
            request_hash=req_hash,
        )
        if replay is not None:
            return JSONResponse(status_code=replay.status_code, content=replay.response_body)
        raise ApiException(status_code=409, code="idempotency_conflict", message="Conflicting message ID.") from exc

    background_tasks.add_task(execute_chat_run, project_id, run_id, payload.text)
    return out


@router.get("/runs/{run_id}", response_model=RunOut, status_code=status.HTTP_200_OK)
def get_run(
    project_id: str,
    run_id: str,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> RunOut:
    get_project_or_404(db, project_id, auth.user.workspace_id)
    run = db.scalar(select(Run).where(Run.project_id == project_id, Run.id == run_id))
    if run is None:
        raise ApiException(status_code=404, code="not_found", message="Run not found.")
    return RunOut(
        id=run.id,
        project_id=run.project_id,
        trace_id=run.trace_id,
        trigger=run.trigger,  # type: ignore[arg-type]
        status=run.status,  # type: ignore[arg-type]
        created_at=run.created_at,
        updated_at=run.updated_at,
        result_ids=run.result_ids,
        error=run.error,
    )
