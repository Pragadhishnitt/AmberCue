"""Test setup: an in-memory SQLite database, a signed-in manager, and upload helpers.

The environment is set before the app is imported so that tests never read a real
database URL or Portkey key from the repo's .env, and never call a model gateway.
"""

from __future__ import annotations

import os
import tempfile
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["IMPORT_EXTRACTOR"] = "rules"
os.environ["IMPORT_STORAGE_DIR"] = tempfile.mkdtemp(prefix="amber-import-tests-")
for _name in ("PORTKEY_API_KEY", "PORTKEY_INGESTION_CONFIG_ID", "PORTKEY_DOCUMENTS_CONFIG_ID", "PORTKEY_BASE_URL"):
    os.environ[_name] = ""

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.dialects.postgresql import JSONB  # noqa: E402
from sqlalchemy.ext.compiler import compiles  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

import app.db as app_db  # noqa: E402
from app.db import Base  # noqa: E402
from app.deps import AuthContext, get_current_auth, require_csrf  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Project, User, Workspace  # noqa: E402
from app.services.importer import worker  # noqa: E402


@compiles(JSONB, "sqlite")
def _jsonb_on_sqlite(type_, compiler, **kw):  # noqa: ANN001, ARG001
    return "JSON"


@dataclass
class Ctx:
    client: TestClient
    sessions: sessionmaker
    user_id: str
    workspace_id: str
    project_id: str
    assessed: list[tuple[str, str]]

    def db(self):
        return self.sessions()

    def url(self, path: str = "", project_id: str | None = None) -> str:
        return f"/api/v1/projects/{project_id or self.project_id}{path}"

    def upload(self, files: list[tuple[str, bytes]], *, key: str | None = None, project_id: str | None = None):
        return self.client.post(
            self.url("/imports", project_id),
            files=[("files", (name, data, "application/octet-stream")) for name, data in files],
            headers={"Idempotency-Key": key or f"upload-{uuid.uuid4()}"},
        )

    def draft(self, import_id: str) -> dict:
        response = self.client.get(self.url(f"/imports/{import_id}"))
        assert response.status_code == 200, response.text
        return response.json()

    def run(self, run_id: str) -> dict:
        response = self.client.get(self.url(f"/runs/{run_id}"))
        assert response.status_code == 200, response.text
        return response.json()

    def ready_draft(self, files: list[tuple[str, bytes]]) -> dict:
        accepted = self.upload(files)
        assert accepted.status_code == 202, accepted.text
        body = accepted.json()
        run = self.run(body["run_id"])
        assert run["status"] == "succeeded", run
        return self.draft(body["import_id"])

    def save(self, draft: dict, **overrides):
        body = {
            "expected_version": draft["version"],
            "records": draft["records"],
            "mappings": draft["mappings"],
            "open_questions": draft["open_questions"],
            **overrides,
        }
        return self.client.patch(self.url(f"/imports/{draft['id']}/draft"), json=body)

    def confirm(self, import_id: str, version: int, *, key: str | None = None):
        return self.client.post(
            self.url(f"/imports/{import_id}/confirm"),
            json={"expected_version": version},
            headers={"Idempotency-Key": key or f"confirm-{uuid.uuid4()}"},
        )


@pytest.fixture()
def ctx(monkeypatch) -> Ctx:
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    monkeypatch.setattr(app_db, "_engine", engine)
    monkeypatch.setattr(app_db, "_SessionLocal", sessions)

    with sessions() as db:
        workspace = Workspace(id="ws-test", name="Test workspace")
        user = User(id="usr-manager", username="manager", password_hash="x", workspace_id="ws-test")
        project = Project(
            id="proj-test", workspace_id="ws-test", name="Project Beta", timezone="Asia/Kolkata", kind="uploaded",
            status="draft", attention_count=0, evidence_revision=0, as_of=datetime(2026, 12, 4, 6, 0, tzinfo=timezone.utc),
            auto_follow_ups_mode="inherit", settings_version=1,
        )
        other_workspace = Workspace(id="ws-other", name="Someone else")
        other_project = Project(
            id="proj-other", workspace_id="ws-other", name="Not yours", timezone="UTC", kind="uploaded",
            status="draft", attention_count=0, evidence_revision=0, as_of=datetime(2026, 12, 4, tzinfo=timezone.utc),
            auto_follow_ups_mode="inherit", settings_version=1,
        )
        db.add_all([workspace, other_workspace])
        db.flush()
        db.add_all([user, project, other_project])
        db.commit()
        auth = AuthContext(user=user, session=None)  # type: ignore[arg-type]

    app.dependency_overrides[get_current_auth] = lambda: auth
    app.dependency_overrides[require_csrf] = lambda: auth
    assessed: list[tuple[str, str]] = []
    monkeypatch.setattr(worker, "assess_after_confirm", lambda project_id, run_id: assessed.append((project_id, run_id)))

    with TestClient(app) as client:
        yield Ctx(client, sessions, "usr-manager", "ws-test", "proj-test", assessed)
    app.dependency_overrides.clear()
    engine.dispose()
