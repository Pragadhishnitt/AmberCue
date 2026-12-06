"""Read uploaded bytes into page text and CSV cells, keeping where each piece came from.

PDF pages are numbered from 1. CSV records are numbered from 1 with the header as
row 1, counting only records that have at least one non-empty cell, which is the
same numbering the evidence viewer in the browser uses to highlight a cited cell.
"""

from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass, field

from app.services.importer.textutil import norm_ws

MAX_FILES = 10
MAX_TOTAL_BYTES = 20 * 1024 * 1024
MAX_PDF_PAGES = 200
MAX_CSV_ROWS = 5000
PDF_MEDIA_TYPE = "application/pdf"
CSV_MEDIA_TYPE = "text/csv"


class UnreadableFile(Exception):
    """The bytes are not a PDF or CSV this pipeline can read. `reason` is safe to show."""

    def __init__(self, filename: str, reason: str) -> None:
        super().__init__(f"{filename}: {reason}")
        self.filename = filename
        self.reason = reason


@dataclass
class PdfPage:
    number: int
    lines: list[str]

    @property
    def text(self) -> str:
        return norm_ws(" ".join(self.lines))


@dataclass
class ParsedPdf:
    document_id: str
    filename: str
    pages: list[PdfPage]

    @property
    def empty_pages(self) -> list[int]:
        return [p.number for p in self.pages if not p.lines]

    def page(self, number: int) -> PdfPage | None:
        return self.pages[number - 1] if 1 <= number <= len(self.pages) else None


@dataclass
class CsvRow:
    number: int  # one-based record number; the header is 1
    cells: list[str]


@dataclass
class ParsedCsv:
    document_id: str
    filename: str
    header: list[str]
    rows: list[CsvRow]
    repeated_header_rows: list[int] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def cell(self, row: CsvRow, column: str) -> str:
        try:
            index = self.header.index(column)
        except ValueError:
            return ""
        return row.cells[index].strip() if index < len(row.cells) else ""


def sniff_media_type(filename: str, data: bytes) -> str:
    """Decide PDF or CSV from the bytes themselves; the browser's content type is not trusted."""
    name = (filename or "").lower()
    if data[:1024].lstrip().startswith(b"%PDF-"):
        return PDF_MEDIA_TYPE
    if name.endswith(".pdf"):
        raise UnreadableFile(filename, "The file is named .pdf but does not contain a PDF.")
    if not name.endswith((".csv", ".txt")):
        raise UnreadableFile(filename, "Only PDF and CSV files can be imported.")
    if not data.strip():
        raise UnreadableFile(filename, "The file is empty.")
    if b"\x00" in data:
        raise UnreadableFile(filename, "The file is not plain-text CSV (it may be a spreadsheet saved under a .csv name).")
    try:
        data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise UnreadableFile(filename, "The CSV is not UTF-8 text. Re-save it as CSV UTF-8 and upload it again.") from None
    return CSV_MEDIA_TYPE


def read_pdf(document_id: str, filename: str, data: bytes) -> ParsedPdf:
    from pypdf import PdfReader
    from pypdf.errors import PyPdfError

    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted and not reader.decrypt(""):
            raise UnreadableFile(filename, "The PDF is password-protected. Upload an unprotected copy.")
        if len(reader.pages) > MAX_PDF_PAGES:
            raise UnreadableFile(filename, f"The PDF has more than {MAX_PDF_PAGES} pages. Split it and upload the relevant part.")
        pages = []
        for number, page in enumerate(reader.pages, start=1):
            try:
                raw = page.extract_text() or ""
            except Exception:  # noqa: BLE001 - one bad page must not lose the others
                raw = ""
            lines = [norm_ws(line) for line in raw.replace("\r", "\n").split("\n")]
            pages.append(PdfPage(number=number, lines=[line for line in lines if line]))
    except UnreadableFile:
        raise
    except (PyPdfError, ValueError, KeyError, TypeError, OSError, RecursionError) as exc:
        raise UnreadableFile(filename, "The PDF could not be opened; it may be damaged.") from exc
    return ParsedPdf(document_id=document_id, filename=filename, pages=pages)


def _delimiter(sample: str) -> str:
    first = next((line for line in sample.splitlines() if line.strip()), "")
    counts = {d: first.count(d) for d in (",", ";", "\t", "|")}
    best = max(counts, key=lambda d: counts[d])
    return best if counts[best] > 0 else ","


def read_csv(document_id: str, filename: str, data: bytes) -> ParsedCsv:
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise UnreadableFile(filename, "The CSV is not UTF-8 text. Re-save it as CSV UTF-8 and upload it again.") from None
    try:
        records = [
            [cell.strip() for cell in record]
            for record in csv.reader(io.StringIO(text, newline=""), delimiter=_delimiter(text))
        ]
    except csv.Error as exc:
        raise UnreadableFile(filename, "The CSV could not be parsed; check for an unclosed quote.") from exc
    records = [r for r in records if any(cell for cell in r)]
    if not records:
        raise UnreadableFile(filename, "The CSV has no rows.")
    if len(records) > MAX_CSV_ROWS:
        raise UnreadableFile(filename, f"The CSV has more than {MAX_CSV_ROWS} rows. Upload the relevant part.")

    notes: list[str] = []
    header: list[str] = []
    for index, name in enumerate(records[0], start=1):
        name = norm_ws(name) or f"Column {index}"
        if name in header:
            notes.append(f'{filename}: the column name "{name}" appears more than once.')
            name = f"{name} ({index})"
        header.append(name)

    normalised_header = [re.sub(r"\s+", " ", h).lower() for h in records[0]]
    rows: list[CsvRow] = []
    repeated: list[int] = []
    for number, cells in enumerate(records[1:], start=2):
        if [re.sub(r"\s+", " ", c).lower() for c in cells] == normalised_header:
            repeated.append(number)  # a header printed again mid-file is not a data row
            continue
        rows.append(CsvRow(number=number, cells=cells))
    if repeated:
        notes.append(f"{filename}: row(s) {', '.join(map(str, repeated))} repeat the header and were not read as data.")
    return ParsedCsv(document_id=document_id, filename=filename, header=header, rows=rows, repeated_header_rows=repeated, notes=notes)
