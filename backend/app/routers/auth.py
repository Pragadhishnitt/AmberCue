from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.deps import AuthContext, SESSION_COOKIE_NAME, get_current_auth, require_csrf
from app.errors import ApiException
from app.models import User, UserSession, Workspace, WorkspaceSetting
from app.schemas.auth import Credentials, Registration, SessionOut
from app.security import (
    hash_password,
    new_csrf_token,
    new_session_id,
    verify_origin,
    verify_password,
)

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

SESSION_TTL = timedelta(days=7)


def _set_session_cookie(response: Response, session_id: str) -> None:
    settings = get_settings()
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=session_id,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        max_age=int(SESSION_TTL.total_seconds()),
        path="/",
    )


@router.post("/register", response_model=SessionOut, status_code=status.HTTP_201_CREATED)
def register(
    payload: Registration,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> SessionOut:
    verify_origin(request)
    username = payload.username.strip()
    if not username:
        raise ApiException(
            status_code=422,
            code="invalid_input",
            message="Username cannot be blank.",
            field_errors=[{"path": "username", "message": "Username cannot be blank."}],
        )

    existing = db.scalar(select(User.id).where(User.username == username))
    if existing is not None:
        raise ApiException(
            status_code=409,
            code="invalid_state",
            message="That username is already taken.",
        )

    workspace = Workspace(name=f"{username}'s Workspace")
    db.add(workspace)
    db.flush()

    user = User(
        username=username,
        password_hash=hash_password(payload.password),
        workspace_id=workspace.id,
    )
    ws_setting = WorkspaceSetting(workspace_id=workspace.id, auto_follow_up=False, version=1)
    session = UserSession(
        id=new_session_id(),
        user_id="",  # populated after user flush
        workspace_id=workspace.id,
        csrf_token=new_csrf_token(),
        expires_at=datetime.now(timezone.utc) + SESSION_TTL,
    )

    db.add(user)
    db.flush()
    session.user_id = user.id
    db.add(ws_setting)
    db.add(session)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ApiException(
            status_code=409,
            code="invalid_state",
            message="That username is already taken.",
        ) from exc

    _set_session_cookie(response, session.id)

    return SessionOut(
        user_id=user.id,
        username=user.username,
        workspace_id=workspace.id,
        csrf_token=session.csrf_token,
    )


@router.post("/login", response_model=SessionOut, status_code=status.HTTP_200_OK)
def login(
    payload: Credentials,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> SessionOut:
    verify_origin(request)
    username = payload.username.strip()
    user = db.scalar(select(User).where(User.username == username)) if username else None
    if user is None or not verify_password(payload.password, user.password_hash):
        raise ApiException(
            status_code=401,
            code="invalid_credentials",
            message="Invalid username or password.",
        )

    now = datetime.now(timezone.utc)
    # Rotate: revoke any prior session presented by this browser cookie
    old_session_id = request.cookies.get(SESSION_COOKIE_NAME)
    if old_session_id:
        old_session = db.get(UserSession, old_session_id)
        if old_session is not None and old_session.revoked_at is None:
            old_session.revoked_at = now

    session = UserSession(
        id=new_session_id(),
        user_id=user.id,
        workspace_id=user.workspace_id,
        csrf_token=new_csrf_token(),
        expires_at=now + SESSION_TTL,
    )
    db.add(session)
    db.commit()

    _set_session_cookie(response, session.id)

    return SessionOut(
        user_id=user.id,
        username=user.username,
        workspace_id=user.workspace_id,
        csrf_token=session.csrf_token,
    )


@router.get("/me", response_model=SessionOut, status_code=status.HTTP_200_OK)
def get_session(auth: AuthContext = Depends(get_current_auth)) -> SessionOut:
    return SessionOut(
        user_id=auth.user.id,
        username=auth.user.username,
        workspace_id=auth.user.workspace_id,
        csrf_token=auth.session.csrf_token,
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    response: Response,
    auth: AuthContext = Depends(require_csrf),
    db: Session = Depends(get_db),
) -> None:
    auth.session.revoked_at = datetime.now(timezone.utc)
    db.commit()

    settings = get_settings()
    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        path="/",
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
    )
