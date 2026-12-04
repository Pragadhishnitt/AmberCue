from datetime import datetime, timezone
import hashlib
import secrets

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import AuthContext, get_current_auth, get_project_or_404, require_csrf
from app.errors import ApiException
from app.models import IntegrationToken
from app.schemas.tokens import TokenInfo, TokenOut, TokenRequest

router = APIRouter(
    prefix="/api/v1/projects/{project_id}/integration-tokens",
    tags=["projects"],
)


def _hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


@router.get("", response_model=list[TokenInfo], status_code=status.HTTP_200_OK)
def list_tokens(
    project_id: str,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> list[TokenInfo]:
    get_project_or_404(db, project_id, auth.user.workspace_id)
    rows = db.scalars(
        select(IntegrationToken)
        .where(IntegrationToken.project_id == project_id)
        .order_by(IntegrationToken.created_at.desc())
    ).all()
    return [
        TokenInfo(
            id=t.id,
            project_id=t.project_id,
            label=t.label,
            created_at=t.created_at,
            revoked_at=t.revoked_at,
        )
        for t in rows
    ]


@router.post("", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
def issue_token(
    project_id: str,
    payload: TokenRequest,
    auth: AuthContext = Depends(require_csrf),
    db: Session = Depends(get_db),
) -> TokenOut:
    get_project_or_404(db, project_id, auth.user.workspace_id)
    raw_token = f"ac_{secrets.token_urlsafe(32)}"
    token = IntegrationToken(
        project_id=project_id,
        label=payload.label,
        token_hash=_hash_token(raw_token),
    )
    db.add(token)
    db.commit()
    db.refresh(token)

    return TokenOut(
        id=token.id,
        project_id=token.project_id,
        label=token.label,
        bearer_token=raw_token,
    )


@router.delete("/{token_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_token(
    project_id: str,
    token_id: str,
    auth: AuthContext = Depends(require_csrf),
    db: Session = Depends(get_db),
) -> None:
    get_project_or_404(db, project_id, auth.user.workspace_id)
    token = db.scalar(
        select(IntegrationToken).where(
            IntegrationToken.id == token_id,
            IntegrationToken.project_id == project_id,
        )
    )
    if token is None:
        raise ApiException(status_code=404, code="not_found", message="Integration token not found.")

    if token.revoked_at is None:
        token.revoked_at = datetime.now(timezone.utc)
        db.commit()
