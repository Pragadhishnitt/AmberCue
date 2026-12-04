"""Read-only access to a project's confirmed records.

Two interchangeable backends return the same `Snapshot`:

* `FileStore` reads one JSON file per project (the sample-data snapshot format),
  so the specialists run with no database.
* `PostgresStore` reads mock Amber's tables in one read-only transaction.

Cue never writes project state. Amber owns approvals, sends and publication.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Protocol
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from cue.config import Settings
from cue.errors import CueError, not_found

SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")


def hash_token(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Scope:
    """What a bearer token may read. `project_id` None means every project (service credential)."""

    project_id: str | None

    def allows(self, project_id: str) -> bool:
        return self.project_id is None or hmac.compare_digest(self.project_id, project_id)


@dataclass
class Snapshot:
    project_id: str
    name: str
    timezone: str
    status: str
    evidence_revision: int
    as_of: datetime
    sources: dict[str, dict[str, Any]]
    suppliers: list[dict[str, Any]]
    orders: list[dict[str, Any]]
    equipment: list[dict[str, Any]]
    messages: dict[str, dict[str, Any]]
    unassigned_claims: list[dict[str, Any]] = field(default_factory=list)
    follow_ups: list[dict[str, Any]] = field(default_factory=list)

    @property
    def tz(self) -> ZoneInfo:
        try:
            return ZoneInfo(self.timezone)
        except (ZoneInfoNotFoundError, ValueError):
            return ZoneInfo("UTC")

    def source_ref(self, source_id: str) -> dict[str, Any]:
        return {"id": source_id, "project_id": self.project_id, "locator": self.sources[source_id]}

    def equipment_by_id(self, equipment_id: str) -> dict[str, Any] | None:
        return next((e for e in self.equipment if e["id"] == equipment_id), None)


class Store(Protocol):
    def get(self, project_id: str) -> Snapshot: ...

    def resolve_token(self, token: str) -> Scope | None: ...


def _as_datetime(value: Any) -> datetime:
    return value if isinstance(value, datetime) else datetime.fromisoformat(str(value).replace("Z", "+00:00"))


def _messages(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {
        m["id"]: {"id": m["id"], "role": m.get("role"), "text": m.get("text", ""), "created_at": _as_datetime(m["created_at"])}
        for m in rows
    }


class FileStore:
    """One `<project_id>.json` per project, re-read on every call so edits are seen at once."""

    def __init__(self, settings: Settings) -> None:
        self.dir = settings.data_dir
        self.service_token = settings.service_token

    def get(self, project_id: str) -> Snapshot:
        if not SAFE_ID.match(project_id):
            raise not_found()
        path = self.dir / f"{project_id}.json"
        if not path.is_file():
            raise not_found()
        raw = json.loads(path.read_text(encoding="utf-8"))
        project = raw["project"]
        if project.get("status") == "draft":
            # An unconfirmed draft contributes no facts.
            raw = {**raw, "sources": [], "suppliers": [], "orders": [], "equipment": [], "messages": [], "claims": []}
        return Snapshot(
            project_id=project_id,
            name=project.get("name", project_id),
            timezone=project.get("timezone", "UTC"),
            status=project.get("status", "active"),
            evidence_revision=int(project.get("evidence_revision", 0)),
            as_of=_as_datetime(project["as_of"]),
            sources={s["id"]: s["locator"] for s in raw.get("sources", [])},
            suppliers=raw.get("suppliers", []),
            orders=raw.get("orders", []),
            equipment=raw.get("equipment", []),
            messages=_messages(raw.get("messages", [])),
            unassigned_claims=raw.get("claims", []),
            follow_ups=raw.get("follow_ups", []),
        )

    def resolve_token(self, token: str) -> Scope | None:
        if self.service_token and hmac.compare_digest(token, self.service_token):
            return Scope(None)
        tokens_path = self.dir / "tokens.json"
        if tokens_path.is_file():
            # {"<sha256 of token>": {"project_id": "...", "revoked": false}}
            entry = json.loads(tokens_path.read_text(encoding="utf-8")).get(hash_token(token))
            if entry and not entry.get("revoked"):
                return Scope(entry["project_id"])
        return None


class PostgresStore:
    """Reads mock Amber's tables. Token verifiers are Amber's `integration_tokens` rows."""

    def __init__(self, settings: Settings) -> None:
        if not settings.database_url:
            raise RuntimeError("CUE_STORE=postgres needs DATABASE_URL (or CUE_DATABASE_URL).")
        # SQLAlchemy-style URLs name a driver; psycopg wants the plain scheme.
        self.url = re.sub(r"^postgresql\+\w+://", "postgresql://", settings.database_url)
        self.service_token = settings.service_token

    def _connect(self):
        import psycopg
        from psycopg.rows import dict_row

        try:
            # prepare_threshold=None keeps this safe behind a transaction-mode pooler.
            return psycopg.connect(self.url, row_factory=dict_row, prepare_threshold=None, connect_timeout=10)
        except psycopg.Error as exc:
            raise CueError("temporarily_unavailable", "Project records are temporarily unavailable.", retryable=True) from exc

    def get(self, project_id: str) -> Snapshot:
        import psycopg

        try:
            with self._connect() as conn:
                conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                one = lambda sql: conn.execute(sql, (project_id,)).fetchall()  # noqa: E731
                project = conn.execute(
                    "SELECT id, name, timezone, status, evidence_revision, as_of FROM projects WHERE id = %s",
                    (project_id,),
                ).fetchone()
                if project is None:
                    raise not_found()
                if project["status"] == "draft":
                    sources, suppliers, orders, equipment, messages, follow_ups = [], [], [], [], [], []
                else:
                    sources = one("SELECT id, locator FROM evidence_sources WHERE project_id = %s")
                    suppliers = one("SELECT id, name, contacts, source_ids FROM suppliers WHERE project_id = %s ORDER BY id")
                    orders = one("SELECT id, supplier_id, equipment_ids, source_ids FROM orders WHERE project_id = %s ORDER BY id")
                    equipment = one("SELECT id, label, order_ids, claims FROM equipment WHERE project_id = %s ORDER BY id")
                    messages = one("SELECT id, role, text, created_at FROM messages WHERE project_id = %s")
                    follow_ups = one(
                        "SELECT f.id, f.status, f.evidence_revision, r.finding_id "
                        "FROM follow_ups f JOIN recommendations r "
                        "ON r.project_id = f.project_id AND r.id = f.recommendation_id "
                        "WHERE f.project_id = %s"
                    )
        except psycopg.Error as exc:
            raise CueError("temporarily_unavailable", "Project records are temporarily unavailable.", retryable=True) from exc

        # Amber keeps claims inside each equipment row. A claim stored there with a
        # null or foreign equipment_id is an unresolved candidate for that unit.
        return Snapshot(
            project_id=project["id"],
            name=project["name"],
            timezone=project["timezone"],
            status=project["status"],
            evidence_revision=int(project["evidence_revision"]),
            as_of=project["as_of"],
            sources={s["id"]: s["locator"] for s in sources},
            suppliers=suppliers,
            orders=orders,
            equipment=equipment,
            messages=_messages(messages),
            follow_ups=follow_ups,
        )

    def resolve_token(self, token: str) -> Scope | None:
        import psycopg

        if self.service_token and hmac.compare_digest(token, self.service_token):
            return Scope(None)
        try:
            with self._connect() as conn:
                row = conn.execute(
                    "SELECT project_id FROM integration_tokens WHERE token_hash = %s AND revoked_at IS NULL",
                    (hash_token(token),),
                ).fetchone()
        except psycopg.Error as exc:
            raise CueError("temporarily_unavailable", "Token verification is temporarily unavailable.", retryable=True) from exc
        return Scope(row["project_id"]) if row else None


def make_store(settings: Settings) -> Store:
    if settings.store == "postgres":
        return PostgresStore(settings)
    if settings.store == "file":
        return FileStore(settings)
    raise RuntimeError(f"Unknown CUE_STORE {settings.store!r}; use 'file' or 'postgres'.")
