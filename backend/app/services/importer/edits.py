"""Apply a manager's saved edit to a draft.

The request replaces the draft's records, mappings and open questions in full. The
server then does three things the browser cannot:

1. If a column mapping changed, it re-derives that schedule's records from the stored
   CSV. Records the manager has not touched follow the new mapping; records the
   manager edited or added are kept exactly as saved.
2. It attributes every change: each edited or added record gains a manual source
   naming the user, the time and what changed.
3. It clears a review flag when the manager edits the flagged record, because the
   edit is the manager's answer to it.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.errors import ApiException
from app.models import EvidenceSource, ImportJob, Project
from app.services.importer import pipeline
from app.services.importer.sources import record_fingerprint
from app.services.importer.textutil import short_hash

MAX_RECORDS = 2000
MAX_QUESTIONS = 200
MAX_TEXT = 2000
MAX_ID = 128
_CONTENT_FIELDS = ("kind", "subject", "relation", "value")
_RECORD_KEYS = ("id", "kind", "subject", "relation", "value", "target_id", "source_ids", "review_reason")
_EDIT_LOG_LIMIT = 50


def _invalid(field_errors: list[dict[str, str]]) -> ApiException:
    return ApiException(
        status_code=422, code="invalid_input", message="The draft edit is not valid.", field_errors=field_errors[:50]
    )


def _clean_records(records: list[dict[str, Any]], errors: list[dict[str, str]]) -> list[dict[str, Any]]:
    cleaned: list[dict[str, Any]] = []
    seen: set[str] = set()
    if len(records) > MAX_RECORDS:
        errors.append({"path": "records", "message": f"A draft can hold at most {MAX_RECORDS} entries."})
    for index, raw in enumerate(records[:MAX_RECORDS]):
        rec = {
            "id": raw["id"].strip(),
            "kind": raw["kind"],
            "subject": raw["subject"].strip(),
            "relation": raw["relation"].strip(),
            "value": raw["value"].strip(),
            "target_id": (raw.get("target_id") or "").strip() or None,
            "source_ids": list(dict.fromkeys(s.strip() for s in raw.get("source_ids") or [] if s.strip())),
            "review_reason": (raw.get("review_reason") or "").strip() or None,
        }
        path = f"records.{index}"
        if not rec["id"] or len(rec["id"]) > MAX_ID:
            errors.append({"path": f"{path}.id", "message": "An entry id must be 1 to 128 characters."})
        elif rec["id"] in seen:
            errors.append({"path": f"{path}.id", "message": f'The id "{rec["id"]}" is used by more than one entry.'})
        seen.add(rec["id"])
        for name in ("subject", "relation", "value", "review_reason"):
            if rec[name] and len(rec[name]) > MAX_TEXT:
                errors.append({"path": f"{path}.{name}", "message": f"Keep this under {MAX_TEXT} characters."})
        if not (rec["subject"] or rec["relation"] or rec["value"]):
            errors.append({"path": path, "message": "This row is empty. Fill it in or remove it."})
        cleaned.append(rec)
    return cleaned


def _clean_mappings(job: ImportJob, mappings: list[dict[str, Any]], errors: list[dict[str, str]]) -> dict[tuple[str, str], str | None]:
    current = {(m["document_id"], m["column"]) for m in job.mappings}
    submitted: dict[tuple[str, str], str | None] = {}
    for index, raw in enumerate(mappings):
        key = (raw["document_id"], raw["column"])
        if key not in current:
            errors.append({"path": f"mappings.{index}", "message": "This column is not part of this import."})
        elif key in submitted:
            errors.append({"path": f"mappings.{index}", "message": "This column is listed more than once."})
        field = (raw.get("field") or "").strip() or None
        if field and len(field) > 64:
            errors.append({"path": f"mappings.{index}.field", "message": "Keep the field name under 64 characters."})
        submitted[key] = field
    if not errors and set(submitted) != current:
        errors.append({"path": "mappings", "message": "Send every column mapping of this import, including the ones left unmapped."})
    return submitted


def _clean_questions(questions: list[str], errors: list[dict[str, str]]) -> list[str]:
    cleaned = list(dict.fromkeys(q.strip() for q in questions if q.strip()))
    if len(cleaned) > MAX_QUESTIONS:
        errors.append({"path": "open_questions", "message": f"A draft can hold at most {MAX_QUESTIONS} open questions."})
    for index, question in enumerate(cleaned[:MAX_QUESTIONS]):
        if len(question) > MAX_TEXT:
            errors.append({"path": f"open_questions.{index}", "message": f"Keep this under {MAX_TEXT} characters."})
    return cleaned


def check_sources(db: Session, job: ImportJob, records: list[dict[str, Any]], errors: list[dict[str, str]]) -> None:
    """A record may cite this draft's sources or evidence already published in this project, nothing else."""
    own = {s["id"] for s in job.sources}
    foreign = {s for rec in records for s in rec["source_ids"] if s not in own}
    if not foreign:
        return
    published = set(
        db.scalars(
            select(EvidenceSource.id).where(EvidenceSource.project_id == job.project_id, EvidenceSource.id.in_(sorted(foreign)))
        )
    )
    for index, rec in enumerate(records):
        for source_id in rec["source_ids"]:
            if source_id not in own and source_id not in published:
                errors.append(
                    {"path": f"records.{index}.source_ids", "message": f'"{source_id}" is not evidence in this project or this import.'}
                )


def _manual_source(project_id: str, import_id: str, version: int, key: str, user_id: str, at: datetime, note: str) -> dict[str, Any]:
    return {
        "id": f"man-{short_hash(import_id, version, key, note)}",
        "project_id": project_id,
        "locator": {"kind": "manual", "user_id": user_id, "at": at.isoformat(), "note": note},
    }


def _without_manual(rec: dict[str, Any]) -> dict[str, Any]:
    return {**rec, "source_ids": [s for s in rec["source_ids"] if not s.startswith("man-")]}


def _change_note(old: dict[str, Any] | None, new: dict[str, Any]) -> str | None:
    if old is None:
        return "Entered by the project manager."
    parts = [
        f'{name} from "{old[name]}" to "{new[name]}"' for name in _CONTENT_FIELDS if old[name] != new[name]
    ]
    if old["target_id"] != new["target_id"]:
        parts.append("the linked entry")
    if set(old["source_ids"]) != set(new["source_ids"]):
        parts.append("the cited sources")
    if parts:
        return "Project manager changed " + "; ".join(parts) + "."
    if old["review_reason"] != new["review_reason"]:
        if new["review_reason"] is None:
            return f"Project manager cleared the review flag: {old['review_reason']}"
        return "Project manager flagged this entry for review."
    return None


def apply_edit(
    db: Session,
    job: ImportJob,
    project: Project,
    *,
    records: list[dict[str, Any]],
    mappings: list[dict[str, Any]],
    open_questions: list[str],
    user_id: str,
    now: datetime,
) -> None:
    """Validate and apply one full-replacement edit to `job`, bumping its version. Raises ApiException(422)."""
    errors: list[dict[str, str]] = []
    submitted = _clean_records(records, errors)
    new_mapping = _clean_mappings(job, mappings, errors)
    questions = _clean_questions(open_questions, errors)
    if errors:
        raise _invalid(errors)
    check_sources(db, job, submitted, errors)
    if errors:
        raise _invalid(errors)

    meta = dict(job.meta or {})
    generated: dict[str, str] = dict(meta.get("generated") or {})
    old_auto: dict[str, dict[str, Any]] = dict(meta.get("auto_questions") or {})
    stored = {r["id"]: r for r in job.records}
    old_mapping = {(m["document_id"], m["column"]): m["field"] for m in job.mappings}
    changed_columns = [key for key in old_mapping if old_mapping[key] != new_mapping[key]]
    next_version = job.version + 1
    sources: dict[str, dict[str, Any]] = {s["id"]: s for s in job.sources}
    filenames = {d["id"]: d["filename"] for d in job.documents}

    def touched(rec: dict[str, Any]) -> bool:
        return generated.get(rec["id"]) != record_fingerprint(rec)

    result: list[dict[str, Any]] = submitted
    server_made: set[str] = set()
    auto_now = old_auto

    if changed_columns:
        overrides: dict[str, dict[str, str | None]] = {}
        for (document_id, column), field in new_mapping.items():
            overrides.setdefault(document_id, {})[column] = field
        rebuilt = pipeline.rebuild(db, job, project, overrides)
        for source in rebuilt.sources:
            sources.setdefault(source["id"], source)

        mapping_notes: dict[tuple[str, str], dict[str, Any]] = {}
        for document_id, column in changed_columns:
            field = new_mapping[(document_id, column)]
            said = f"means {field}" if field else "is not mapped"
            note = f'Project manager set: the "{column}" column in {filenames.get(document_id, "the schedule")} {said}.'
            mapping_notes[(document_id, column)] = _manual_source(
                project.id, job.id, next_version, f"{document_id}|{column}", user_id, now, note
            )

        def attribute_mapping(rec: dict[str, Any]) -> None:
            cited = {
                (sources[s]["locator"].get("document_id"), sources[s]["locator"].get("column"))
                for s in rec["source_ids"] if s in sources and sources[s]["locator"].get("kind") == "csv"
            }
            documents = {document_id for document_id, _ in cited}
            wanted = [key for key in mapping_notes if key in cited] or [key for key in mapping_notes if key[0] in documents]
            for key in wanted:
                manual = mapping_notes[key]
                sources.setdefault(manual["id"], manual)
                if manual["id"] not in rec["source_ids"]:
                    rec["source_ids"].append(manual["id"])

        regenerated = {r["id"]: r for r in rebuilt.records}
        kept = [rec for rec in submitted if touched(rec)]
        submitted_ids = {rec["id"] for rec in submitted}
        result = []
        for rec in submitted:
            if touched(rec):
                result.append(rec)
                continue
            fresh = regenerated.get(rec["id"])
            if fresh is None:
                continue  # the new mapping no longer produces this entry
            if _without_manual(fresh) == _without_manual(rec):
                fresh = rec  # unchanged by the new mapping; keep it with any earlier attribution
            else:
                attribute_mapping(fresh)
            server_made.add(fresh["id"])
            result.append(fresh)
        for fresh in rebuilt.records:
            if fresh["id"] in submitted_ids or fresh["id"] in generated:
                continue  # already handled, or an entry the manager removed earlier
            cells = {s for s in fresh["source_ids"] if sources.get(s, {}).get("locator", {}).get("kind") == "csv"}
            twin = next((rec for rec in kept if cells and cells <= set(rec["source_ids"])), None)
            if twin is not None:
                # The manager already rewrote the entry for this cell; keep their wording, adopt the mapped kind.
                if twin["kind"] == stored.get(twin["id"], twin)["kind"]:
                    twin["kind"] = fresh["kind"]
                continue
            attribute_mapping(fresh)
            server_made.add(fresh["id"])
            result.append(fresh)

        # Fingerprints of what the server now stands behind: the stored form of each
        # generated entry (including its attribution), so the next save can tell
        # which entries the manager has changed since.
        generated = {r["id"]: record_fingerprint(r) for r in rebuilt.records}
        generated.update({rec["id"]: record_fingerprint(rec) for rec in result if rec["id"] in server_made})
        auto_now = rebuilt.auto_questions
        retired = set(old_auto) - set(auto_now)
        questions = [q for q in questions if q not in retired] + [
            q for q in auto_now if q not in old_auto and q not in questions
        ]
        meta["contact_channels"] = rebuilt.contact_channels
        meta["notes"] = rebuilt.notes

    # Attribute what the manager changed in this save, and let an edit answer a review flag.
    changed_ids: list[str] = []
    added_ids: list[str] = []
    for rec in result:
        if rec["id"] in server_made:
            continue
        old = stored.get(rec["id"])
        if old is not None and old["review_reason"] and rec["review_reason"] == old["review_reason"]:
            if any(old[name] != rec[name] for name in _CONTENT_FIELDS):
                rec["review_reason"] = None
        note = _change_note(old, rec)
        if note is None:
            continue
        (added_ids if old is None else changed_ids).append(rec["id"])
        manual = _manual_source(project.id, job.id, next_version, rec["id"], user_id, now, note)
        sources.setdefault(manual["id"], manual)
        if manual["id"] not in rec["source_ids"]:
            rec["source_ids"].append(manual["id"])

    # An "unmapped column" question is answered once no flagged value from that column is left.
    def still_open(question: str) -> bool:
        why = auto_now.get(question) or {}
        if why.get("kind") != "unmapped_column":
            return True
        for rec in result:
            if rec["relation"] != "unmapped_schedule_value" or not rec["review_reason"]:
                continue
            for source_id in rec["source_ids"]:
                locator = sources.get(source_id, {}).get("locator", {})
                if locator.get("document_id") == why.get("document_id") and locator.get("column") == why.get("column"):
                    return True
        return False

    questions = [q for q in questions if still_open(q)]

    result_ids = {rec["id"] for rec in result}
    edit_log = list(meta.get("edits") or [])
    edit_log.append(
        {
            "version": next_version, "at": now.isoformat(), "user_id": user_id,
            "changed": changed_ids, "added": added_ids,
            "removed": [record_id for record_id in stored if record_id not in result_ids],
            "mappings": [{"document_id": d, "column": c, "field": new_mapping[(d, c)]} for d, c in changed_columns],
        }
    )
    meta["edits"] = edit_log[-_EDIT_LOG_LIMIT:]
    meta["generated"] = generated
    meta["auto_questions"] = auto_now

    job.records = [{key: rec[key] for key in _RECORD_KEYS} for rec in result]
    job.mappings = [{"document_id": m["document_id"], "column": m["column"], "field": new_mapping[(m["document_id"], m["column"])]} for m in job.mappings]
    job.open_questions = questions
    job.sources = list(sources.values())
    job.meta = meta
    job.version = next_version
    job.updated_at = now
