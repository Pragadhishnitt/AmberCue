"""Stored files -> parsed pages and rows -> grounded facts -> draft.

`prepare` is the whole first pass, run by the background import run. `rebuild`
re-derives the draft after the manager changes a column mapping: it re-reads the
CSVs but reuses the PDF facts stored with the import, so a saved edit never causes
a second model call.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import Document, ImportJob, Project
from app.services.importer import assemble, pdf_model, pdf_rules
from app.services.importer.facts import PdfFacts, ground
from app.services.importer.reader import PDF_MEDIA_TYPE, ParsedCsv, ParsedPdf, read_csv, read_pdf
from app.services.importer.storage import read_original
from app.services.importer.textutil import project_zone

log = logging.getLogger("amber.importer")


@dataclass
class Parsed:
    pdfs: list[ParsedPdf] = field(default_factory=list)
    csvs: list[ParsedCsv] = field(default_factory=list)
    filenames: dict[str, str] = field(default_factory=dict)

    @property
    def readable_pdfs(self) -> list[str]:
        return [pdf.document_id for pdf in self.pdfs if any(page.lines for page in pdf.pages)]


def load_documents(db: Session, job: ImportJob, *, csv_only: bool = False) -> Parsed:
    """Read this import's originals back from storage. Raises UnreadableFile for a broken file."""
    parsed = Parsed()
    for entry in job.documents:
        parsed.filenames[entry["id"]] = entry["filename"]
        is_pdf = entry["media_type"] == PDF_MEDIA_TYPE
        if is_pdf and csv_only:
            continue
        document = db.get(Document, (job.project_id, entry["id"]))
        if document is None:
            raise FileNotFoundError(entry["filename"])
        data = read_original(document.storage_key)
        if is_pdf:
            parsed.pdfs.append(read_pdf(entry["id"], entry["filename"], data))
        else:
            parsed.csvs.append(read_csv(entry["id"], entry["filename"], data))
    return parsed


def extract_facts(pdfs: list[ParsedPdf], *, trace_id: str, calls: list[dict[str, Any]]) -> PdfFacts:
    """Read every PDF with the configured extractor, then keep only what the pages support.

    `auto` uses the model when a Portkey ingestion Config is set and falls back to the
    pattern rules (with a note) if the call fails. `model` lets ModelUnavailable
    propagate so the run fails visibly. `rules` never calls a model.
    """
    mode = (get_settings().import_extractor or "auto").strip().lower()
    combined = PdfFacts()
    used: set[str] = set()
    for pdf in pdfs:
        if not any(page.lines for page in pdf.pages):
            combined.empty_pages.extend([pdf.document_id, number] for number in pdf.empty_pages)
            continue
        part: PdfFacts | None = None
        if mode == "model" or (mode == "auto" and pdf_model.configured()):
            try:
                part = ground(pdf_model.extract(pdf, trace_id=trace_id, calls=calls), [pdf])
                if not _has_facts(part):
                    by_rules = ground(pdf_rules.extract(pdf), [pdf])
                    if _has_facts(by_rules):
                        by_rules.notes.append(f"{pdf.filename}: the model returned nothing usable; read with pattern rules instead.")
                        part = by_rules
            except pdf_model.ModelUnavailable as exc:
                if mode == "model":
                    raise
                log.warning("model extraction unavailable for one document, using rules: %s", exc.message)
                part = None
                combined.notes.append(f"{pdf.filename}: the model was unavailable ({exc.message}); read with pattern rules instead.")
        if part is None:
            part = ground(pdf_rules.extract(pdf), [pdf])
        used.add(part.extractor)
        combined.extend(part)
    combined.extractor = "mixed" if len(used) > 1 else next(iter(used), "rules")
    # De-duplicate the lines flagged across documents while keeping order.
    combined.flagged_excerpts = list(dict.fromkeys(combined.flagged_excerpts))
    return combined


def _has_facts(facts: PdfFacts) -> bool:
    return bool(facts.equipment or facts.orders or facts.suppliers or facts.contacts or facts.responsibilities or facts.statements)


def prepare(db: Session, job: ImportJob, project: Project, *, trace_id: str) -> tuple[assemble.Draft, dict[str, Any]]:
    """First pass for an upload. Returns the draft and the bookkeeping kept in ImportJob.meta."""
    parsed = load_documents(db, job)
    calls: list[dict[str, Any]] = []
    facts = extract_facts(parsed.pdfs, trace_id=trace_id, calls=calls)
    draft = assemble.build(
        project_id=project.id, zone=project_zone(project.timezone), facts=facts, csvs=parsed.csvs,
        filenames=parsed.filenames, readable_pdfs=parsed.readable_pdfs,
    )
    meta = {
        "facts": facts.to_json(),
        "readable_pdfs": parsed.readable_pdfs,
        "extractor": facts.extractor,
        "dropped_ungrounded": facts.dropped,
        "model_calls": calls,
    }
    return draft, meta


def rebuild(db: Session, job: ImportJob, project: Project, overrides: dict[str, dict[str, str | None]]) -> assemble.Draft:
    """Re-derive the draft with the manager's column mapping, without re-reading the PDFs."""
    parsed = load_documents(db, job, csv_only=True)
    meta = job.meta or {}
    return assemble.build(
        project_id=project.id, zone=project_zone(project.timezone), facts=PdfFacts.from_json(meta.get("facts")),
        csvs=parsed.csvs, filenames=parsed.filenames, readable_pdfs=list(meta.get("readable_pdfs") or []),
        overrides=overrides,
    )


def stored_meta(draft: assemble.Draft, extra: dict[str, Any]) -> dict[str, Any]:
    return {
        **extra,
        "generated": draft.fingerprints(),
        "auto_questions": draft.auto_questions,
        "contact_channels": draft.contact_channels,
        "notes": draft.notes,
    }
