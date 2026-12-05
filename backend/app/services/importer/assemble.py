"""Turn grounded PDF facts and schedule rows into one reviewable draft.

Nothing here reads a model. The assembler links what the files state (a contact to
its supplier, "Supplier" to the supplier named on the unit's order), flags what a
person has to decide, and writes the open questions. It never fills a gap: a unit
with no arrival date gets a question, not a date.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import tzinfo
from typing import Any

from app.services.importer import schedule
from app.services.importer.facts import SUPPLIER_WORDS, Cite, PdfFacts
from app.services.importer.reader import ParsedCsv
from app.services.importer.sources import IdBook, SourceBook, equipment_record_id, record, record_fingerprint
from app.services.importer.textutil import addresses_a_machine, slug

_ARRIVAL_RE = re.compile(r"arriv|deliver|receipt|received|on_site", re.I)
_STARTUP_OWNER_RE = re.compile(r"start[-_ ]?up|commission", re.I)
_CONFLICT_KINDS = {"supplier", "responsibility", "activity", "deadline"}
_MAX_LISTED_UNITS = 6
INSTRUCTION_REVIEW = (
    "The cited text contains instructions addressed to an automated reader. "
    "Check this entry against the original document."
)


@dataclass
class Draft:
    sources: list[dict[str, Any]] = field(default_factory=list)
    records: list[dict[str, Any]] = field(default_factory=list)
    mappings: list[dict[str, Any]] = field(default_factory=list)
    open_questions: list[str] = field(default_factory=list)
    # question text -> why the server asked it
    auto_questions: dict[str, dict[str, Any]] = field(default_factory=dict)
    # contact record id -> channel stated in the document (a DraftRecord has no field for it)
    contact_channels: dict[str, str] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)

    def fingerprints(self) -> dict[str, str]:
        return {r["id"]: record_fingerprint(r) for r in self.records}


@dataclass
class _Unit:
    source_ids: list[str] = field(default_factory=list)
    description: str | None = None


def _extend(target: list[str], more: list[str]) -> None:
    target.extend(s for s in more if s not in target)


def build(
    *,
    project_id: str,
    zone: tzinfo,
    facts: PdfFacts,
    csvs: list[ParsedCsv],
    filenames: dict[str, str],
    readable_pdfs: list[str],
    overrides: dict[str, dict[str, str | None]] | None = None,
) -> Draft:
    """Assemble the draft. `overrides` is the manager's saved column mapping per CSV document."""
    sources = SourceBook(project_id)
    ids = IdBook()
    draft = Draft(notes=list(facts.notes))
    questions: dict[str, dict[str, Any]] = {}
    late_questions: dict[str, dict[str, Any]] = {}

    def pdf_sources(cites: list[Cite]) -> list[str]:
        return [sources.pdf(c) for c in cites]

    # ---- units named in the PDFs -------------------------------------------------
    units: dict[str, _Unit] = {}

    def see(tag: str, cites: list[Cite], description: str | None = None) -> None:
        unit = units.setdefault(tag, _Unit())
        _extend(unit.source_ids, pdf_sources(cites))
        if description and not unit.description:
            unit.description = description

    for e in facts.equipment:
        see(e.tag, e.cites, e.description)
    for o in facts.orders:
        for tag in o.tags:
            if tag not in units:
                see(tag, o.cites)
    for c in facts.contacts:
        if c.unit and c.unit not in units:
            see(c.unit, c.cites)
    for r in facts.responsibilities:
        if r.unit and r.unit not in units:
            see(r.unit, r.unit_cites or r.cites)
    for s in facts.statements:
        if s.unit and s.unit not in units:
            see(s.unit, s.unit_cites or s.cites)
    known_tags = list(units)

    equipment_ids: dict[str, str] = {}

    def equipment_id_for(tag: str) -> str:
        if tag not in equipment_ids:
            equipment_ids[tag] = ids.take(equipment_record_id(tag))
        return equipment_ids[tag]

    for tag in known_tags:
        equipment_id_for(tag)

    # ---- schedules ---------------------------------------------------------------
    results: list[schedule.ScheduleResult] = []
    for csv in csvs:
        mapping = schedule.resolve_mapping(csv, (overrides or {}).get(csv.document_id))
        results.append(
            schedule.derive(
                csv, mapping=mapping, known_tags=known_tags, zone=zone,
                sources=sources, ids=ids, equipment_id_for=equipment_id_for,
            )
        )
    csv_tags: dict[str, schedule.TagSeen] = {}
    for result in results:
        draft.mappings.extend(result.mappings)
        _extend(draft.notes, result.notes)
        for tag, seen in result.tags.items():
            merged = csv_tags.setdefault(tag, schedule.TagSeen(filename=seen.filename, alias_of=seen.alias_of))
            _extend(merged.source_ids, seen.source_ids)
            merged.description = merged.description or seen.description
            merged.alias_of = merged.alias_of or seen.alias_of

    # ---- equipment ---------------------------------------------------------------
    records: list[dict[str, Any]] = []
    alias: dict[str, str] = {}
    for tag in known_tags:
        unit = units[tag]
        description, unit_sources = unit.description, list(unit.source_ids)
        seen = csv_tags.get(tag)
        if not description and seen and seen.description:
            description = seen.description
            _extend(unit_sources, seen.source_ids[:3])
        records.append(record(equipment_ids[tag], "equipment", tag, "description", description or "", None, unit_sources))
    for tag, seen in csv_tags.items():
        if tag in units:
            continue
        review = None
        if seen.alias_of:
            alias[tag] = seen.alias_of
            review = f"{tag} is not a confirmed alias of {seen.alias_of}. Confirm whether they are the same unit."
            late_questions.setdefault(
                f"Is {tag} the same unit as {seen.alias_of}?", {"kind": "alias", "unit": tag, "known": seen.alias_of}
            )
        records.append(
            record(equipment_id_for(tag), "equipment", tag, "description", seen.description or "", None, seen.source_ids[:3], review)
        )

    def alias_review(tag: str | None) -> str | None:
        return f"{tag} is not a confirmed alias of {alias[tag]}." if tag in alias else None

    # ---- orders ------------------------------------------------------------------
    orders: dict[str, dict[str, list[str]]] = {}
    for o in facts.orders:
        entry = orders.setdefault(o.order_id, {})
        for tag in o.tags:
            _extend(entry.setdefault(tag, []), pdf_sources(o.cites))
    for result in results:
        for tag, order_id, cell_sources in result.order_cells:
            entry = orders.setdefault(order_id, {})
            if tag not in entry:
                entry[tag] = list(cell_sources)
    order_record: dict[str, str] = {}
    order_for_tag: dict[str, str] = {}
    for order_id, tags in orders.items():
        for index, (tag, order_sources) in enumerate(tags.items()):
            base = f"ord-{slug(order_id)}" if index == 0 else f"ord-{slug(order_id)}-{slug(tag)}"
            record_id = ids.take(base)
            order_record.setdefault(order_id, record_id)
            order_for_tag.setdefault(tag, order_id)
            records.append(
                record(record_id, "order", order_id, "covers_equipment", tag, equipment_id_for(tag), order_sources, alias_review(tag))
            )

    # ---- suppliers ---------------------------------------------------------------
    supplier_by_key: dict[tuple[str, str | None], dict[str, Any]] = {}
    supplier_by_name: dict[str, dict[str, Any]] = {}
    supplier_for_order: dict[str, dict[str, Any]] = {}
    supplier_for_csv_tag: dict[str, dict[str, Any]] = {}

    def add_supplier(name: str, order_id: str | None, supplier_sources: list[str]) -> dict[str, Any]:
        key = (name.lower(), order_id)
        existing = supplier_by_key.get(key) or (supplier_by_name.get(name.lower()) if order_id is None else None)
        if existing is not None:
            _extend(existing["source_ids"], supplier_sources)
            return existing
        made = record(
            ids.take(f"sup-{slug(name)}"), "supplier", order_id or name, "supplier", name,
            order_record.get(order_id) if order_id else None, supplier_sources,
        )
        records.append(made)
        supplier_by_key[key] = made
        supplier_by_name.setdefault(name.lower(), made)
        if order_id:
            supplier_for_order.setdefault(order_id, made)
        return made

    for s in facts.suppliers:
        add_supplier(s.name, s.order_id, pdf_sources(s.cites))
    for result in results:
        for tag, name, cell_sources in result.supplier_cells:
            if tag in supplier_for_csv_tag:
                continue
            order_id = order_for_tag.get(tag)
            known = supplier_by_key.get((name.lower(), order_id)) or supplier_by_name.get(name.lower())
            supplier_for_csv_tag[tag] = known or add_supplier(name, order_id, cell_sources)

    def supplier_for_unit(tag: str | None) -> dict[str, Any] | None:
        if tag is None:
            return None
        return supplier_for_order.get(order_for_tag.get(tag, "")) or supplier_for_csv_tag.get(tag)

    def only_supplier() -> dict[str, Any] | None:
        names = {r["value"].lower() for r in supplier_by_key.values()}
        return next(iter(supplier_by_key.values())) if len(names) == 1 else None

    # ---- contacts ----------------------------------------------------------------
    seen_contacts: dict[tuple[str, str], dict[str, Any]] = {}
    for c in facts.contacts:
        supplier = (
            supplier_by_name.get(c.organisation.lower()) if c.organisation
            else supplier_for_unit(c.unit) or only_supplier()
        )
        contact_sources = pdf_sources(c.cites)
        key = (c.name.lower(), supplier["id"] if supplier else "")
        if key in seen_contacts:
            _extend(seen_contacts[key]["source_ids"], contact_sources)
            continue
        if supplier is not None:
            subject, target, review = supplier["value"], supplier["id"], None
        else:
            subject, target = c.organisation or c.unit or "", None
            review = "The uploaded files do not say which supplier this contact works for."
        made = record(ids.take(f"con-{slug(c.name)}"), "contact", subject, c.role or "procurement_contact", c.name, target, contact_sources, review)
        records.append(made)
        seen_contacts[key] = made
        if c.channel:
            draft.contact_channels[made["id"]] = c.channel

    # ---- responsibilities --------------------------------------------------------
    seen_claims: dict[tuple[str, str, str], dict[str, Any]] = {}
    for r in facts.responsibilities:
        role = r.role.strip()
        relation = role.lower() if role.lower() in ("installer", "purchaser") else f"responsible_for_{slug(role, 40, '_')}"
        value, review = r.party, None
        claim_sources = pdf_sources(r.cites) + pdf_sources(r.unit_cites)
        if r.party.lower() in SUPPLIER_WORDS:
            supplier = supplier_for_unit(r.unit) or (only_supplier() if r.unit is None or r.unit not in order_for_tag else None)
            if supplier is not None:
                value = supplier["value"]
                claim_sources += supplier["source_ids"]
            else:
                review = f'The document says "{r.party}" but no supplier is named for this unit.'
        if r.unit is None:
            review = "The document does not say which unit this applies to."
        review = r.review or review or alias_review(r.unit)
        key = (r.unit or "", relation, value.lower())
        if key in seen_claims:
            _extend(seen_claims[key]["source_ids"], claim_sources)
            continue
        made = record(
            ids.take(f"rsp-{slug(r.unit) if r.unit else 'unit'}-{slug(role)}"), "responsibility", r.unit or "", relation, value,
            equipment_id_for(r.unit) if r.unit else None, claim_sources, review,
        )
        records.append(made)
        seen_claims[key] = made

    # ---- dated and conditional statements ----------------------------------------
    for s in facts.statements:
        claim_sources = pdf_sources(s.unit_cites) + pdf_sources(s.cites)
        key = (s.unit or "", s.relation, s.value.lower())
        if key in seen_claims:
            _extend(seen_claims[key]["source_ids"], claim_sources)
            continue
        review = alias_review(s.unit) if s.unit else "The document does not say which unit this statement is about."
        made = record(
            ids.take(f"cmt-{slug(s.unit) if s.unit else 'unit'}-{slug(s.relation)}"), s.kind, s.unit or "", s.relation, s.value,
            equipment_id_for(s.unit) if s.unit else None, claim_sources, review,
        )
        records.append(made)
        seen_claims[key] = made

    # ---- schedule rows -----------------------------------------------------------
    for result in results:
        records.extend(result.activities)
    for result in results:
        records.extend(result.values)
    for result in results:
        for text, why in result.questions.items():
            questions.setdefault(text, why)

    # ---- conflicting assignments -------------------------------------------------
    by_slot: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
    for rec in records:
        if rec["kind"] in _CONFLICT_KINDS and rec["subject"] and rec["relation"] != "unmapped_schedule_value":
            by_slot.setdefault((rec["kind"], rec["subject"].lower(), rec["relation"]), []).append(rec)
    for group in by_slot.values():
        values = list(dict.fromkeys(rec["value"] for rec in group))
        if len({v.lower() for v in values}) > 1:
            for rec in group:
                rec["review_reason"] = rec["review_reason"] or (
                    f"Conflicting values in the uploaded files: {' and '.join(values[:3])}. Ask the project manager which applies."
                )

    # ---- text addressed to an automated reader ------------------------------------
    flagged_lines = list(facts.flagged_excerpts)
    for rec in records:
        excerpts = [sources.excerpt(source_id) for source_id in rec["source_ids"]]
        if any(addresses_a_machine(x) or any(x and x in line for line in flagged_lines) for x in excerpts):
            rec["review_reason"] = rec["review_reason"] or INSTRUCTION_REVIEW
    for line in flagged_lines[:3]:
        shown = line if len(line) <= 140 else line[:137] + "..."
        late_questions.setdefault(
            f'An uploaded file contains text addressed to an automated reader ("{shown}"). It was not acted on. Can the rest of that file be relied on?',
            {"kind": "embedded_instruction"},
        )

    # ---- open questions ----------------------------------------------------------
    unit_tags = [tag for tag in list(units) + [t for t in csv_tags if t not in units] if tag not in alias]
    activities_by_unit: dict[str, list[str]] = {}
    for rec in records:
        if rec["kind"] == "activity" and rec["subject"]:
            activities_by_unit.setdefault(rec["subject"], []).append(rec["relation"])
    for tag in unit_tags:
        has_owner = any(
            rec["kind"] == "responsibility" and rec["subject"] == tag and _STARTUP_OWNER_RE.search(rec["relation"]) for rec in records
        )
        if schedule.needs_startup_owner(activities_by_unit.get(tag, [])) and not has_owner:
            questions.setdefault(
                f"Who is responsible for providing the {tag} startup technician?", {"kind": "missing_startup_owner", "unit": tag}
            )
    no_arrival = [
        tag for tag in unit_tags
        if not any(rec["subject"] == tag and _ARRIVAL_RE.search(rec["relation"]) for rec in records)
    ]
    if len(no_arrival) <= _MAX_LISTED_UNITS:
        for tag in no_arrival:
            questions.setdefault(f"When will {tag} arrive on site?", {"kind": "missing_arrival", "unit": tag})
    else:
        listed = ", ".join(no_arrival[:_MAX_LISTED_UNITS])
        questions.setdefault(
            f"No site arrival date is stated for {len(no_arrival)} units ({listed} and others). When will they arrive?",
            {"kind": "missing_arrival"},
        )
    for order_id in orders:
        if order_id not in supplier_for_order:
            questions.setdefault(f"Who is the supplier for {order_id}?", {"kind": "missing_supplier", "order": order_id})
    contact_targets = {rec["target_id"] for rec in records if rec["kind"] == "contact"}
    asked_contact: set[str] = set()
    for supplier in supplier_by_key.values():
        name = supplier["value"]
        same_name_ids = {r["id"] for r in supplier_by_key.values() if r["value"].lower() == name.lower()}
        if not same_name_ids & contact_targets and name.lower() not in asked_contact:
            asked_contact.add(name.lower())
            questions.setdefault(f"Who is the procurement contact at {name}?", {"kind": "missing_contact", "supplier": name})
        if supplier["target_id"] is None and supplier["subject"] == name and orders:
            late_questions.setdefault(f"Which purchase order is {name} the supplier for?", {"kind": "supplier_without_order"})
    if orders:
        for tag in unit_tags:
            if tag not in order_for_tag:
                questions.setdefault(f"Which purchase order covers {tag}?", {"kind": "missing_order", "unit": tag})
    for document_id, page in facts.empty_pages:
        questions.setdefault(
            f"Page {page} of {filenames.get(document_id, 'an uploaded PDF')} has no readable text (it may be a scanned image). What does it say?",
            {"kind": "unreadable_page", "document_id": document_id, "page": page},
        )
    cited_documents = {ref["locator"].get("document_id") for ref in sources.refs()}
    for document_id in readable_pdfs:
        if document_id not in cited_documents:
            questions.setdefault(
                f"No procurement facts could be read from {filenames.get(document_id, 'an uploaded PDF')}. Which details from it should be recorded?",
                {"kind": "nothing_read", "document_id": document_id},
            )
    for text, why in late_questions.items():
        questions.setdefault(text, why)

    draft.records = records
    draft.sources = sources.refs()
    draft.auto_questions = questions
    draft.open_questions = list(questions)
    return draft
