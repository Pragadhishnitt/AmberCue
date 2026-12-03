from dataclasses import dataclass
from datetime import datetime, timezone
import hmac

from fastapi import Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.errors import ApiException
from app.models import Project, User, UserSession

SESSION_COOKIE_NAME = "amber_session"
CSRF_HEADER_NAME = "X-CSRF-Token"


@dataclass(frozen=True)
class AuthContext:
    user: User
    session: UserSession


def get_current_auth(request: Request, db: Session = Depends(get_db)) -> AuthContext:
    """Validate the amber_session cookie and return the authenticated user + session."""
    session_id = request.cookies.get(SESSION_COOKIE_NAME)
    if not session_id:
        raise ApiException(
            status_code=401,
            code="session_expired",
            message="Session is missing or expired.",
        )

    session = db.get(UserSession, session_id)
    now = datetime.now(timezone.utc)
    if session is None or session.revoked_at is not None or session.expires_at <= now:
        raise ApiException(
            status_code=401,
            code="session_expired",
            message="Session is missing or expired.",
        )

    user = db.get(User, session.user_id)
    if user is None:
        raise ApiException(
            status_code=401,
            code="session_expired",
            message="Session is missing or expired.",
        )

    return AuthContext(user=user, session=session)


def require_csrf(
    request: Request,
    auth: AuthContext = Depends(get_current_auth),
) -> AuthContext:
    """Validate the session-bound X-CSRF-Token header on authenticated writes."""
    csrf_token = request.headers.get(CSRF_HEADER_NAME)
    if not csrf_token or not hmac.compare_digest(csrf_token, auth.session.csrf_token):
        raise ApiException(
            status_code=403,
            code="csrf_invalid",
            message="Invalid or missing CSRF token.",
        )
    return auth


def get_project_or_404(db: Session, project_id: str, workspace_id: str) -> Project:
    """Fetch a project scoped to the authenticated workspace or raise 404."""
    project = db.scalar(
        select(Project).where(Project.id == project_id, Project.workspace_id == workspace_id)
    )
    if project is None:
        raise ApiException(status_code=404, code="not_found", message="Project not found.")
    return project
