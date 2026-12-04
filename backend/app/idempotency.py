import hashlib
import json
from typing import Any

from fastapi import Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.errors import ApiException
from app.models import IdempotencyRecord


def require_idempotency_key(request: Request) -> str:
    key = request.headers.get("Idempotency-Key")
    if not key or not key.strip():
        raise ApiException(
            status_code=422,
            code="invalid_input",
            message="Idempotency-Key header is required.",
            field_errors=[{"path": "Idempotency-Key", "message": "Header is required."}],
        )
    return key.strip()


def canonical_hash(payload: Any) -> str:
    serialized = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def lookup_idempotent_replay(
    db: Session,
    *,
    workspace_id: str,
    project_scope: str,
    operation: str,
    idempotency_key: str,
    request_hash: str,
) -> IdempotencyRecord | None:
    record = db.scalar(
        select(IdempotencyRecord).where(
            IdempotencyRecord.workspace_id == workspace_id,
            IdempotencyRecord.project_scope == project_scope,
            IdempotencyRecord.operation == operation,
            IdempotencyRecord.idempotency_key == idempotency_key,
        )
    )
    if record is None:
        return None
    if record.request_hash != request_hash:
        raise ApiException(
            status_code=409,
            code="idempotency_conflict",
            message="Idempotency-Key was already used with a different request payload.",
        )
    return record


def save_idempotent_response(
    db: Session,
    *,
    workspace_id: str,
    project_scope: str,
    operation: str,
    idempotency_key: str,
    request_hash: str,
    status_code: int,
    response_body: dict,
) -> None:
    db.add(
        IdempotencyRecord(
            workspace_id=workspace_id,
            project_scope=project_scope,
            operation=operation,
            idempotency_key=idempotency_key,
            request_hash=request_hash,
            status_code=status_code,
            response_body=response_body,
        )
    )
