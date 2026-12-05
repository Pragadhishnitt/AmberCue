"""Publish a confirmed draft into the project tables that Amber and Cue read.

Only entries with no open review flag are published. A flagged entry is a question
the manager has not answered yet, and Cue reads any timestamped claim as a site
activity or a deadline, so publishing an unresolved value would turn a guess into a
fact. Flagged entries stay on the confirmed import, with their sources, together
with the open questions.

Publishing adds to what the project already holds: an existing supplier, order or
unit is updated in place, and a claim replaces an earlier claim with the same id.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Equipment, EvidenceSource, ImportJob, Order, Project, Supplier
from app.services.importer.textutil import SAFE_ID_RE, find_tags, short_hash, slug

CLAIM_CONFIDENCE = 0.9
_CHANNELS = {"email", "sms", "phone", "internal"}
_STRUCTURAL = {"equipment", "order", "supplier", "contact"}

# A Claim has no "kind" field, so Cue decides what a claim is from its subject wording
# (cue/cue/facts.py, _classify), testing these in order. They are mirrored here so that
# an entry the manager reviewed as a deadline is not read as something else.
_CUE_BOOKING_RE = re.compile(r"\b(booking|booked|appointment|reservation)\b")
_CUE_RESPONSIBILITY_RE = re.compile(
    r"^(?:responsible|responsibility|obligation|obliged)\s+(?:for|to provide)\s+.+$|^.+?\s+(?:provider|responsibility|owed by)$"
)
_CUE_RECEIPT_RE = re.compile(r"\b(receipt|received|delivered)\b")
_CUE_DEADLINE_RE = re.compile(r"\b(deadline|cut-?off|change by|decide by|latest|last|rebook\w*|decision)\b")
_CUE_DELIVERY_RE = re.compile(r"\b(dispatch\w*|ship\w*|ex-?works|arriv\w*|deliver\w*|eta|transit|factory)\b")
_ISO_INSTANT_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}")


def _cue_reads_as(subject: str, value: str) -> str:
    subject = re.sub(r"\s+", " ", subject.lower())
    instant = bool(_ISO_INSTANT_RE.match(value))
    if _CUE_BOOKING_RE.search(subject):
        return "booking"
    if _CUE_RESPONSIBILITY_RE.match(subject):
        return "responsibility"
    if _CUE_RECEIPT_RE.search(subject):
        return "receipt"
    if instant and _CUE_DEADLINE_RE.search(subject):
        return "deadline"
    if _CUE_DELIVERY_RE.search(subject):
        return "delivery"
    return "activity" if instant else "other"


@dataclass
class Outcome:
    published: list[str] = field(default_factory=list)
    withheld: dict[str, str] = field(default_factory=dict)
    equipment_ids: list[str] = field(default_factory=list)
    order_ids: list[str] = field(default_factory=list)
    supplier_ids: list[str] = field(default_factory=list)
    source_ids: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def summary(self) -> str:
        text = f"Published {len(self.published)} entries"
        if self.withheld:
            text += f"; {len(self.withheld)} held back for review"
        return text + "."


def _safe_id(text: str, fallback: str) -> str:
    text = text.strip()
    if SAFE_ID_RE.match(text):
        return text
    return fallback if SAFE_ID_RE.match(fallback) else f"id-{short_hash(text or fallback)}"


def _union(existing: list[Any] | None, more: list[Any]) -> list[Any]:
    return list(dict.fromkeys([*(existing or []), *more]))


def publish(db: Session, project: Project, job: ImportJob) -> Outcome:
    """Write the reviewable entries of `job` into the project. The caller owns the transaction."""
    outcome = Outcome()
    project_id = project.id
    by_id = {r["id"]: r for r in job.records}
    channels: dict[str, str] = (job.meta or {}).get("contact_channels") or {}
    draft_sources = {s["id"]: s for s in job.sources}

    live: list[dict[str, Any]] = []
    for rec in job.records:
        if rec["review_reason"]:
            outcome.withheld[rec["id"]] = f"Flagged for review: {rec['review_reason']}"
        else:
            live.append(rec)

    equipment = {row.id: row for row in db.scalars(select(Equipment).where(Equipment.project_id == project_id))}
    orders = {row.id: row for row in db.scalars(select(Order).where(Order.project_id == project_id))}
    suppliers = {row.id: row for row in db.scalars(select(Supplier).where(Supplier.project_id == project_id))}
    used_sources: list[str] = []

    def cite(rec: dict[str, Any]) -> list[str]:
        used_sources.extend(s for s in rec["source_ids"] if s not in used_sources)
        return list(rec["source_ids"])

    # ---- units -------------------------------------------------------------------
    unit_of_record: dict[str, str] = {}
    for rec in live:
        if rec["kind"] != "equipment":
            continue
        tag = rec["subject"]
        if not tag:
            outcome.withheld[rec["id"]] = "The unit has no tag."
            continue
        unit_id = _safe_id(tag, rec["id"])
        label = rec["value"] if rec["value"] and rec["relation"] in ("description", "label", "") else ""
        row = equipment.get(unit_id)
        if row is None:
            row = Equipment(
                project_id=project_id, id=unit_id, label=label or tag, order_ids=[], finding_ids=[], claims=[], forecast=None
            )
            db.add(row)
            equipment[unit_id] = row
        elif label:
            row.label = label
        cite(rec)
        unit_of_record[rec["id"]] = unit_id
        outcome.published.append(rec["id"])
        outcome.equipment_ids.append(unit_id)
    units_by_name = {unit_id.lower(): unit_id for unit_id in equipment}

    def unit_named(text: str) -> str | None:
        text = text.strip()
        if text.lower() in units_by_name:
            return units_by_name[text.lower()]
        return next((units_by_name[tag.lower()] for tag in find_tags(text) if tag.lower() in units_by_name), None)

    def unit_for(rec: dict[str, Any]) -> str | None:
        """The unit an entry is about: the one its subject names, else the one it is linked to."""
        named = unit_named(rec["subject"])
        if named:
            return named
        hop: dict[str, Any] | None = rec
        for _ in range(6):
            target = hop.get("target_id") if hop else None
            if not target:
                return None
            if target in unit_of_record:
                return unit_of_record[target]
            if target in equipment:
                return target
            hop = by_id.get(target)
        return None

    # ---- orders ------------------------------------------------------------------
    order_of_record: dict[str, str] = {}
    for rec in live:
        if rec["kind"] != "order":
            continue
        if not rec["subject"]:
            outcome.withheld[rec["id"]] = "The order has no number."
            continue
        unit_id = unit_named(rec["value"]) or (unit_of_record.get(rec["target_id"] or "") if rec["target_id"] else None)
        if rec["value"] and unit_id is None:
            outcome.withheld[rec["id"]] = f'"{rec["value"]}" is not a unit in this project.'
            continue
        order_id = _safe_id(rec["subject"], f"ord-{slug(rec['subject'], 40)}")
        row = orders.get(order_id)
        if row is None:
            row = Order(project_id=project_id, id=order_id, supplier_id=None, equipment_ids=[], source_ids=[])
            db.add(row)
            orders[order_id] = row
        row.source_ids = _union(row.source_ids, cite(rec))
        if unit_id:
            row.equipment_ids = _union(row.equipment_ids, [unit_id])
            equipment[unit_id].order_ids = _union(equipment[unit_id].order_ids, [order_id])
        order_of_record[rec["id"]] = order_id
        outcome.published.append(rec["id"])
        outcome.order_ids.append(order_id)

    # ---- suppliers ---------------------------------------------------------------
    supplier_by_name = {row.name.lower(): row for row in suppliers.values()}
    supplier_of_record: dict[str, str] = {}
    for rec in live:
        if rec["kind"] != "supplier":
            continue
        name = rec["value"]
        if not name:
            outcome.withheld[rec["id"]] = "The supplier has no name."
            continue
        row = supplier_by_name.get(name.lower())
        if row is None:
            supplier_id = _safe_id(rec["id"], f"sup-{slug(name, 40)}")
            if supplier_id in suppliers:
                supplier_id = f"sup-{short_hash(project_id, name)}"
            row = Supplier(project_id=project_id, id=supplier_id, name=name, contacts=[], source_ids=[])
            db.add(row)
            suppliers[supplier_id] = row
            supplier_by_name[name.lower()] = row
        row.source_ids = _union(row.source_ids, cite(rec))
        order_id = order_of_record.get(rec["target_id"] or "")
        if order_id is None and rec["subject"] and rec["subject"].lower() != name.lower():
            order_id = _safe_id(rec["subject"], f"ord-{slug(rec['subject'], 40)}")
            if order_id not in orders:
                # The files name the order and its supplier without listing what it covers.
                made = Order(project_id=project_id, id=order_id, supplier_id=None, equipment_ids=[], source_ids=list(rec["source_ids"]))
                db.add(made)
                orders[order_id] = made
                outcome.order_ids.append(order_id)
        if order_id is not None:
            orders[order_id].supplier_id = row.id
        supplier_of_record[rec["id"]] = row.id
        outcome.published.append(rec["id"])
        outcome.supplier_ids.append(row.id)

    # ---- contacts ----------------------------------------------------------------
    for rec in live:
        if rec["kind"] != "contact":
            continue
        row = suppliers.get(supplier_of_record.get(rec["target_id"] or "", "")) or supplier_by_name.get(rec["subject"].lower())
        if not rec["value"]:
            outcome.withheld[rec["id"]] = "The contact has no name."
            continue
        if row is None:
            outcome.withheld[rec["id"]] = "The contact is not linked to a supplier in this project."
            continue
        channel = channels.get(rec["id"])
        contact = {
            "id": rec["id"],
            "name": rec["value"],
            "role": (rec["relation"].replace("_", " ").strip() or "contact").capitalize(),
            # The contract requires a channel. Email is assumed when the files do not state one.
            "channel": channel if channel in _CHANNELS else "email",
        }
        others = [
            c for c in row.contacts or []
            if c.get("id") != contact["id"] and str(c.get("name", "")).lower() != contact["name"].lower()
        ]
        row.contacts = [*others, contact]
        row.source_ids = _union(row.source_ids, cite(rec))
        outcome.published.append(rec["id"])

    # ---- claims ------------------------------------------------------------------
    new_claims: dict[str, list[dict[str, Any]]] = {}
    for rec in live:
        if rec["kind"] in _STRUCTURAL:
            continue
        unit_id = unit_for(rec)
        subject = rec["relation"].replace("_", " ").strip()
        if unit_id is None:
            outcome.withheld[rec["id"]] = "The unit is not stated, or is not part of this project."
            continue
        if not subject or not rec["value"]:
            outcome.withheld[rec["id"]] = "The entry needs both a relation and a value."
            continue
        reads_as = _cue_reads_as(subject, rec["value"])
        if rec["kind"] == "deadline" and reads_as != "deadline" and _ISO_INSTANT_RE.match(rec["value"]):
            # The manager's wording would be read as something else (for example "crane
            # booking change" as a technician booking). Publish it under a plain deadline
            # subject; the manager's own words stay in the draft entry and its manual source.
            activity = (by_id.get(rec["target_id"] or "") or {}).get("relation", "")
            activity = re.sub(r"_starts_at$", "", activity).replace("_", " ").strip()
            plain = f"{activity} decision deadline".strip()
            if _cue_reads_as(plain, rec["value"]) != "deadline":
                plain = "decision deadline"
            outcome.notes.append(f'{rec["id"]}: published as "{plain}" because "{subject}" would be read as a {reads_as}.')
            subject = plain
        elif rec["kind"] == "activity" and reads_as != "activity":
            outcome.notes.append(f'{rec["id"]}: the activity "{subject}" may be read by Cue as a {reads_as} because of its wording.')
        new_claims.setdefault(unit_id, []).append(
            {
                "id": rec["id"], "project_id": project_id, "equipment_id": unit_id,
                "subject": subject, "value": rec["value"], "qualifier": "reported", "condition": None,
                "source_ids": cite(rec), "confidence": CLAIM_CONFIDENCE, "review_reason": None,
            }
        )
        outcome.published.append(rec["id"])
    for unit_id, claims in new_claims.items():
        replaced = {claim["id"] for claim in claims}
        row = equipment[unit_id]
        row.claims = [c for c in row.claims or [] if c.get("id") not in replaced] + claims

    # ---- evidence ----------------------------------------------------------------
    already = set(
        db.scalars(select(EvidenceSource.id).where(EvidenceSource.project_id == project_id, EvidenceSource.id.in_(used_sources)))
    ) if used_sources else set()
    for source_id in used_sources:
        if source_id in already or source_id not in draft_sources:
            continue
        db.add(EvidenceSource(project_id=project_id, id=source_id, locator=draft_sources[source_id]["locator"]))
        outcome.source_ids.append(source_id)

    outcome.equipment_ids = list(dict.fromkeys(outcome.equipment_ids + list(new_claims)))
    outcome.order_ids = list(dict.fromkeys(outcome.order_ids))
    outcome.supplier_ids = list(dict.fromkeys(outcome.supplier_ids))
    return outcome
