"""Turn a schedule CSV into column mappings and cell-cited records. Rules only, no model.

A column is mapped only when its header is a recognised name for a field. Any other
header (the Beta file's "Gate (IST)", for instance) is left unmapped: its values are
kept as written, flagged for review, and the manager is asked what the column means.
A blank cell produces no record, because a blank is not evidence of anything.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import tzinfo
from typing import Any, Callable

from app.services.importer.reader import CsvRow, ParsedCsv
from app.services.importer.sources import IdBook, SourceBook, record
from app.services.importer.textutil import looks_like_alias, read_schedule_time, slug, zone_hint

# Field -> header names that mean it, after lower-casing and dropping "(...)" and punctuation.
FIELD_SYNONYMS: dict[str, set[str]] = {
    "equipment_id": {"equipment id", "equipment", "equipment tag", "plant tag", "tag", "unit", "unit tag", "asset", "asset tag", "item", "item tag"},
    "activity": {"activity", "site activity", "site task", "task", "event", "work", "work item"},
    "starts_at": {"starts at", "starts", "start", "start time", "start date", "scheduled start", "planned start", "scheduled", "date", "when"},
    "decision_deadline": {
        "decision deadline", "decision by", "decide by", "change by", "last change", "latest change",
        "cut off", "cutoff", "rebook by", "rebooking deadline", "last free change",
    },
    "responsible_party": {
        "responsible", "responsible party", "responsibility", "owner", "activity owner", "task owner",
        "startup owner", "start up owner", "commissioning owner", "assigned to", "lead",
    },
    "installer": {"installer", "installed by", "install contractor", "installation contractor"},
    "supplier": {"supplier", "vendor", "manufacturer"},
    "order_id": {"po", "po number", "po no", "purchase order", "order", "order number", "order id"},
    "description": {"description", "equipment description", "item description", "equipment type", "type"},
    "quantity": {"quantity", "qty"},
    "notes": {"notes", "note", "remarks", "comments", "comment", "status"},
}
KNOWN_FIELDS = set(FIELD_SYNONYMS)
# Only one column can supply each of these; a second column mapped to the same field is not used for structure.
STRUCTURAL_FIELDS = ("equipment_id", "activity", "starts_at")
_STARTUP_RE = re.compile(r"start[-_ ]?up|commission|\btest|acceptance|energi[sz]", re.I)


def normalise_header(header: str) -> str:
    text = re.sub(r"\([^)]*\)", " ", header.lower())
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", text)).strip()


def guess_field(header: str) -> str | None:
    name = normalise_header(header)
    return next((f for f, names in FIELD_SYNONYMS.items() if name in names), None)


def unmapped_question(column: str, activity: str | None) -> str:
    return f"What does the {column} column mean for the {activity.lower()}?" if activity else f"What does the {column} column mean?"


@dataclass
class TagSeen:
    source_ids: list[str] = field(default_factory=list)
    description: str | None = None
    alias_of: str | None = None
    filename: str = ""


@dataclass
class ScheduleResult:
    mappings: list[dict[str, Any]] = field(default_factory=list)
    activities: list[dict[str, Any]] = field(default_factory=list)
    values: list[dict[str, Any]] = field(default_factory=list)
    tags: dict[str, TagSeen] = field(default_factory=dict)
    # (tag, supplier name, source ids) and (tag, order id, source ids) from supplier / PO columns
    supplier_cells: list[tuple[str, str, list[str]]] = field(default_factory=list)
    order_cells: list[tuple[str, str, list[str]]] = field(default_factory=list)
    # question text -> why it was generated, so a later mapping edit can retire it
    questions: dict[str, dict[str, Any]] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)


def resolve_mapping(csv: ParsedCsv, overrides: dict[str, str | None] | None) -> dict[str, str | None]:
    """Column -> field. A manager's saved mapping always wins over the header guess."""
    mapping: dict[str, str | None] = {}
    taken: set[str] = set()
    for column in csv.header:
        if overrides is not None and column in overrides:
            chosen = (overrides[column] or "").strip() or None
        else:
            chosen = guess_field(column)
            if chosen in STRUCTURAL_FIELDS and chosen in taken:
                chosen = None
        if chosen:
            taken.add(chosen)
        mapping[column] = chosen
    return mapping


def derive(
    csv: ParsedCsv,
    *,
    mapping: dict[str, str | None],
    known_tags: list[str],
    zone: tzinfo,
    sources: SourceBook,
    ids: IdBook,
    equipment_id_for: Callable[[str], str],
) -> ScheduleResult:
    result = ScheduleResult(notes=list(csv.notes))
    doc = csv.document_id
    result.mappings = [{"document_id": doc, "column": column, "field": mapping.get(column)} for column in csv.header]

    def first(field_name: str) -> str | None:
        return next((c for c in csv.header if mapping.get(c) == field_name), None)

    tag_col, task_col, start_col = first("equipment_id"), first("activity"), first("starts_at")
    structural = {tag_col, task_col, start_col} - {None}
    unmapped_hits: dict[str, list[str | None]] = {}

    def cite(row: CsvRow, column: str | None) -> list[str]:
        if column is None:
            return []
        value = csv.cell(row, column)
        return [sources.csv(doc, row.number, column, value)] if value else []

    for row in csv.rows:
        tag = csv.cell(row, tag_col) if tag_col else ""
        task = csv.cell(row, task_col) if task_col else ""
        tag_src, task_src = cite(row, tag_col), cite(row, task_col)
        base_review: str | None = None
        equipment_id: str | None = None

        if tag:
            seen = result.tags.setdefault(tag, TagSeen(filename=csv.filename))
            seen.source_ids.extend(s for s in tag_src if s not in seen.source_ids)
            if tag not in known_tags and seen.alias_of is None:
                seen.alias_of = next((k for k in known_tags if looks_like_alias(tag, k)), None)
            if seen.alias_of:
                base_review = f"{tag} is not a confirmed alias of {seen.alias_of}."
            equipment_id = equipment_id_for(tag)
        elif any(csv.cell(row, c) for c in csv.header if c not in structural or c == task_col):
            base_review = "This row does not name a unit."

        subject = " ".join(part for part in (tag, task.lower() if task else "") if part)
        unit_slug = slug(tag) if tag else f"row-{row.number}"
        anchor_id = equipment_id

        # The activity itself: a task with a start time.
        if task and start_col:
            start_raw = csv.cell(row, start_col)
            if start_raw:
                value, problem = read_schedule_time(start_raw, zone_hint(start_col), zone)
                anchor_id = ids.take(f"act-{unit_slug}-{slug(task)}")
                result.activities.append(
                    record(
                        anchor_id, "activity", tag, f"{slug(task, 40, '_')}_starts_at", value, equipment_id,
                        tag_src + task_src + cite(row, start_col), base_review or problem,
                    )
                )
            elif tag:
                result.questions.setdefault(
                    f"When does the {task.lower()} for {tag} start?",
                    {"kind": "missing_start", "document_id": doc, "row": row.number},
                )

        for column in csv.header:
            if column in structural:
                continue
            raw = csv.cell(row, column)
            if not raw:
                continue  # blank means no evidence
            field_name = mapping.get(column)
            cell_src = tag_src + task_src + cite(row, column)
            column_slug = slug(normalise_header(column) or column, 20)
            task_rel = slug(task, 40, "_") if task else ""

            if field_name is None:
                unmapped_hits.setdefault(column, []).append(task or None)
                value, _ = read_schedule_time(raw, zone_hint(column), zone)
                result.values.append(
                    record(
                        ids.take(f"val-{unit_slug}-{slug(task, 16) if task else 'row'}-{column_slug}"),
                        "milestone", subject, "unmapped_schedule_value",
                        value if _is_instant(value) else raw, anchor_id, cell_src,
                        base_review or f'The "{column}" column is not defined in the uploaded files. Ask the project manager what it means.',
                    )
                )
            elif field_name == "decision_deadline":
                value, problem = read_schedule_time(raw, zone_hint(column), zone)
                result.values.append(
                    record(
                        ids.take(f"ddl-{unit_slug}-{slug(task) if task else 'row'}"), "deadline", subject,
                        f"{task_rel}_decision_deadline" if task_rel else "decision_deadline",
                        value, anchor_id, cell_src, base_review or problem,
                    )
                )
            elif field_name == "responsible_party":
                role = re.sub(r"\b(owner|responsible|responsibility|party|assigned|to|lead|activity|task)\b", " ", normalise_header(column)).strip()
                role = role or task.lower() or "activity"
                result.values.append(
                    record(
                        ids.take(f"rsp-{unit_slug}-{slug(role)}"), "responsibility", tag,
                        f"responsible_for_{slug(role, 40, '_')}", raw, equipment_id, tag_src + cite(row, column), base_review,
                    )
                )
            elif field_name == "installer":
                result.values.append(
                    record(ids.take(f"rsp-{unit_slug}-installer"), "responsibility", tag, "installer", raw, equipment_id,
                           tag_src + cite(row, column), base_review)
                )
            elif field_name == "supplier":
                if tag:
                    result.supplier_cells.append((tag, raw, tag_src + cite(row, column)))
            elif field_name == "order_id":
                if tag:
                    result.order_cells.append((tag, raw, tag_src + cite(row, column)))
            elif field_name == "description":
                if tag and not result.tags[tag].description:
                    result.tags[tag].description = raw
                    result.tags[tag].source_ids.extend(cite(row, column))
            elif field_name in STRUCTURAL_FIELDS:
                # A second column mapped to a structural field: keep the value visible, do not build structure from it.
                result.values.append(
                    record(
                        ids.take(f"val-{unit_slug}-{slug(task, 16) if task else 'row'}-{column_slug}"), "milestone", subject,
                        f"{column_slug.replace('-', '_')}_{field_name}", raw, anchor_id, cell_src,
                        base_review or f'Another column is already mapped to {field_name}; check which one applies.',
                    )
                )
            else:
                # quantity, notes, or a field name the manager typed: keep the value under that name.
                relation = slug(field_name, 40, "_")
                value, _ = read_schedule_time(raw, zone_hint(column), zone)
                result.values.append(
                    record(
                        ids.take(f"val-{unit_slug}-{slug(task, 16) if task else 'row'}-{column_slug}"), "milestone", subject,
                        f"{task_rel}_{relation}" if task_rel and field_name not in KNOWN_FIELDS else relation,
                        value if _is_instant(value) else raw, anchor_id, cell_src, base_review,
                    )
                )

    for column, tasks in unmapped_hits.items():
        named = [t for t in tasks if t]
        text = unmapped_question(column, named[0] if len(tasks) == 1 and named else None)
        result.questions.setdefault(text, {"kind": "unmapped_column", "document_id": doc, "column": column})
    if tag_col is None and csv.rows:
        result.questions.setdefault(
            f"Which column in {csv.filename} identifies the equipment?",
            {"kind": "no_equipment_column", "document_id": doc},
        )
    return result


def _is_instant(value: str) -> bool:
    return bool(re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", value))


def needs_startup_owner(activity_names: list[str]) -> bool:
    return any(_STARTUP_RE.search(name) for name in activity_names)
