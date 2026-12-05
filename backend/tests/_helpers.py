"""Test helpers: sample-file paths, a tiny text-PDF writer, and draft comparison."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
SAMPLES = REPO / "amber-cue-sample-data"
BETA_PDF = SAMPLES / "option-b-beta" / "upload" / "beta-order-and-update.pdf"
BETA_CSV = SAMPLES / "option-b-beta" / "upload" / "beta-site-schedule.csv"
BETA_EXPECTED = SAMPLES / "option-b-beta" / "expected"
ALPHA_PDF = SAMPLES / "option-a-alpha" / "evidence" / "alpha-order.pdf"
ALPHA_CSV = SAMPLES / "option-a-alpha" / "evidence" / "alpha-site-schedule.csv"
CUE_BETA = REPO / "cue" / "data" / "projects" / "beta.json"


def make_pdf(pages: list[list[str]]) -> bytes:
    """A minimal text PDF: one list of lines per page. An empty list makes a page with no text, like a scan."""
    objects: list[bytes] = [b"", b"", b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    kids: list[int] = []
    for lines in pages:
        ops = ["BT", "/F1 11 Tf", "72 760 Td"]
        for line in lines:
            escaped = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            ops += [f"({escaped}) Tj", "0 -18 Td"]
        ops.append("ET")
        stream = "\n".join(ops).encode("latin-1") if lines else b""
        objects.append(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream")
        content = len(objects)
        objects.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 3 0 R >> >> /Contents {content} 0 R >>".encode()
        )
        kids.append(len(objects))
    objects[0] = b"<< /Type /Catalog /Pages 2 0 R >>"
    objects[1] = f"<< /Type /Pages /Kids [{' '.join(f'{k} 0 R' for k in kids)}] /Count {len(kids)} >>".encode()
    out = bytearray(b"%PDF-1.4\n")
    offsets: list[int] = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n".encode() + b"0000000000 65535 f \n"
    for offset in offsets:
        out += f"{offset:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


def make_csv(rows: list[list[str]]) -> bytes:
    return ("\n".join(",".join(row) for row in rows) + "\n").encode("utf-8")


def canon(draft: dict[str, Any], *, manual: bool = True) -> set[tuple]:
    """Records as id-free tuples, so a generated draft can be compared with a fixture.

    Each record becomes (its content, the content of the record it targets, its cited
    locators in order, whether it is free of a review flag). Document ids are replaced
    by filenames; a manual locator is reduced to its kind.
    """
    names = {d["id"]: d["filename"] for d in draft["documents"]}
    locators: dict[str, str | None] = {}
    for source in draft["sources"]:
        locator = dict(source["locator"])
        if locator["kind"] == "manual":
            locators[source["id"]] = "manual" if manual else None
            continue
        locator["document_id"] = names[locator["document_id"]]
        locators[source["id"]] = json.dumps(locator, sort_keys=True)
    by_id = {r["id"]: r for r in draft["records"]}

    def content(record: dict[str, Any] | None) -> tuple | None:
        return (record["kind"], record["subject"], record["relation"], record["value"]) if record else None

    return {
        (
            content(r),
            content(by_id.get(r["target_id"])),
            tuple(x for x in (locators[s] for s in r["source_ids"]) if x is not None),
            r["review_reason"] is None,
        )
        for r in draft["records"]
    }


def canon_sources(draft: dict[str, Any]) -> set[str]:
    names = {d["id"]: d["filename"] for d in draft["documents"]}
    out = set()
    for source in draft["sources"]:
        locator = dict(source["locator"])
        if locator["kind"] == "manual":
            continue
        locator["document_id"] = names[locator["document_id"]]
        out.add(json.dumps(locator, sort_keys=True))
    return out


def canon_mappings(draft: dict[str, Any]) -> list[tuple]:
    names = {d["id"]: d["filename"] for d in draft["documents"]}
    return [(names[m["document_id"]], m["column"], m["field"]) for m in draft["mappings"]]


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))
