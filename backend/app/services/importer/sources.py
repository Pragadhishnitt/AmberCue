"""Source and record id bookkeeping for one draft build.

Ids are derived from content, so rebuilding a draft from the same files yields the
same ids. That is what lets a saved edit be compared with what the server generated.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any

from app.services.importer.facts import Cite
from app.services.importer.textutil import SAFE_ID_RE, short_hash, slug


def equipment_record_id(tag: str) -> str:
    """An equipment record is identified by its tag, as the Beta fixtures do (AHU-07)."""
    return tag if SAFE_ID_RE.match(tag) else f"eq-{slug(tag, 40)}"


def record_fingerprint(record: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(record, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()[:16]


class SourceBook:
    """Collects the SourceRefs a draft cites, in first-use order, without duplicates."""

    def __init__(self, project_id: str) -> None:
        self.project_id = project_id
        self._items: dict[str, dict[str, Any]] = {}

    def _add(self, source_id: str, locator: dict[str, Any]) -> str:
        self._items.setdefault(source_id, {"id": source_id, "project_id": self.project_id, "locator": locator})
        return source_id

    def pdf(self, cite: Cite) -> str:
        source_id = f"src-{short_hash('pdf', cite.document_id, cite.page, cite.excerpt)}"
        return self._add(source_id, {"kind": "pdf", "document_id": cite.document_id, "page": cite.page, "excerpt": cite.excerpt})

    def csv(self, document_id: str, row: int, column: str, excerpt: str) -> str:
        source_id = f"src-{short_hash('csv', document_id, row, column, excerpt)}"
        return self._add(
            source_id, {"kind": "csv", "document_id": document_id, "row": row, "column": column, "excerpt": excerpt}
        )

    def excerpt(self, source_id: str) -> str:
        locator = self._items.get(source_id, {}).get("locator", {})
        return locator.get("excerpt") or locator.get("note") or ""

    def refs(self) -> list[dict[str, Any]]:
        return list(self._items.values())


class IdBook:
    """Hands out readable record ids and keeps them unique within a draft."""

    def __init__(self) -> None:
        self._used: set[str] = set()

    def take(self, base: str) -> str:
        base = base[:56]
        candidate, n = base, 1
        while candidate in self._used:
            n += 1
            candidate = f"{base}-{n}"
        self._used.add(candidate)
        return candidate


def record(
    record_id: str, kind: str, subject: str, relation: str, value: str,
    target_id: str | None, source_ids: list[str], review_reason: str | None = None,
) -> dict[str, Any]:
    return {
        "id": record_id, "kind": kind, "subject": subject, "relation": relation, "value": value,
        "target_id": target_id, "source_ids": list(dict.fromkeys(source_ids)), "review_reason": review_reason,
    }
