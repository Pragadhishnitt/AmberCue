from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import get_settings


class Base(DeclarativeBase):
    pass


def _make_engine():
    settings = get_settings()
    if not settings.database_url:
        raise RuntimeError("DATABASE_URL is not configured in .env")
    # pool_pre_ping avoids stale connections through Supabase's pooler;
    # prepare_threshold=None is required for Supavisor transaction mode (:6543).
    kwargs: dict = {"pool_pre_ping": True}
    if settings.database_url.startswith("postgresql"):
        kwargs.update(
            pool_size=4,
            max_overflow=4,
            pool_timeout=15,
            connect_args={"prepare_threshold": None},
        )
    return create_engine(settings.database_url, **kwargs)


_engine = None
_SessionLocal = None


def get_session_factory():
    global _engine, _SessionLocal
    if _SessionLocal is None:
        _engine = _make_engine()
        _SessionLocal = sessionmaker(bind=_engine, autoflush=False, expire_on_commit=False)
    return _SessionLocal


def get_db() -> Generator[Session, None, None]:
    session_factory = get_session_factory()
    db = session_factory()
    try:
        yield db
    finally:
        db.close()
