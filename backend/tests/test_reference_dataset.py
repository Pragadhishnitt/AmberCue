"""The 120-case reference dataset, as far as it concerns the import pipeline.

Only `inputs/development.jsonl` and `inputs/validation.jsonl` are read. The
reserved_evaluation split and every answer-key file are never opened here, so
nothing in the pipeline or these tests is fitted to them.

Three uses:
1. Each case carries an order record and a responsibility record in prose. Rendered
   into a PDF, they are an extraction test with ground truth from the case's own
   `project` block.
2. The import-quality cases (AC-061 to AC-070) describe a faulty upload in words.
   Each one is realised here as actual files and run through the API.
3. Replay R04 (upload, clarify, stale confirm, confirm, ask) is replayed step by step.
"""

from __future__ import annotations

import copy
import json
import re
import sys

import pytest
from sqlalchemy import select

from _helpers import REPO, make_csv, make_pdf
from app.models import Equipment, ImportJob, Project
from test_extraction import build, by_relation

DATA = REPO / "amber-cue-reference-data"
pytestmark = pytest.mark.skipif(not (DATA / "inputs" / "development.jsonl").is_file(), reason="reference dataset not present")

STANDARD_START = "2026-12-10T09:00:00+05:30"
STANDARD_CUTOFF = "2026-12-08T12:00:00+05:30"
STANDARD_TEST = "2026-12-15T10:00:00+05:30"


def load(split: str) -> list[dict]:
    assert split in ("development", "validation")  # never the reserved split
    path = DATA / "inputs" / f"{split}.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def case(case_id: str) -> dict:
    return next(c for split in ("development", "validation") for c in load(split) if c["id"] == case_id)


def record_text(c: dict, name: str) -> str:
    return next(s["text"] for s in c["sources"] if s["locator"].get("record") == name)


def order_pdf(c: dict, *, extra_pages: list[list[str]] | None = None) -> bytes:
    """The case's order and responsibility records as a one-page PDF, one record per paragraph."""
    return make_pdf([[record_text(c, "order"), record_text(c, "responsibility")], *(extra_pages or [])])


def standard_schedule(c: dict, tag: str | None = None) -> bytes:
    tag = tag or c["project"]["equipment_id"]
    return make_csv([
        ["Equipment", "Activity", "Start (IST)", "Change by (IST)"],
        [tag, "Lift", STANDARD_START, STANDARD_CUTOFF],
        [tag, c["project"]["test"], STANDARD_TEST, ""],
    ])


# ---- 1. order and responsibility records, every development and validation case ----


@pytest.mark.parametrize("split", ["development", "validation"])
def test_order_and_responsibility_records_are_read_correctly(split):
    problems: list[str] = []
    counts = {"cases": 0, "contact": 0, "installer": 0, "purchaser": 0, "startup": 0}
    for c in load(split):
        p = c["project"]
        tag, order_text, duty_text = p["equipment_id"], record_text(c, "order"), record_text(c, "responsibility")
        draft = build([("order.pdf", order_pdf(c))], [])
        counts["cases"] += 1

        def expect(condition: bool, message: str) -> None:
            if not condition:
                problems.append(f"{c['id']}: {message}")

        # The unit, its order and its supplier are stated in every case.
        units = {r["subject"]: r["value"] for r in draft["records"] if r["kind"] == "equipment"}
        expect(set(units) == {tag}, f"units {sorted(units)}")
        if "(" in order_text:
            expect(units.get(tag) == p["label"], f"label {units.get(tag)!r}")
        orders = by_relation(draft, "covers_equipment")
        expect([o["value"] for o in orders] == [tag] and orders[0]["subject"] in order_text, "order")
        suppliers = by_relation(draft, "supplier")
        expect([s["value"] for s in suppliers] == [p["supplier"]], f"supplier {[s['value'] for s in suppliers]}")

        # Stated in a standard sentence -> must be read. Not stated -> must be absent.
        contacts = [r for r in draft["records"] if r["kind"] == "contact"]
        if f"{p['supplier_contact']} is the verified supplier procurement contact." in order_text:
            counts["contact"] += 1
            expect([(r["value"], r["subject"]) for r in contacts] == [(p["supplier_contact"], p["supplier"])], "contact")
        else:
            expect(contacts == [], f"contact invented: {[r['value'] for r in contacts]}")

        installers = by_relation(draft, "installer")
        if re.search(rf"{re.escape(p['installer'])} (still )?installs (it|{re.escape(tag)})\.", duty_text) and "purchases and" not in duty_text:
            counts["installer"] += 1
            expect([(r["subject"], r["value"]) for r in installers] == [(tag, p["installer"])], f"installer {installers}")
        expect(all(r["value"] == p["installer"] for r in installers), "wrong installer")

        purchasers = by_relation(draft, "purchaser")
        if re.search(rf"[Oo]wner (purchases|buys) {re.escape(tag)}[.;]", duty_text):
            counts["purchaser"] += 1
            expect([(r["subject"], r["value"]) for r in purchasers] == [(tag, "Project owner")], f"purchaser {purchasers}")

        startup = [r for r in draft["records"] if r["kind"] == "responsibility" and "startup" in r["relation"]]
        if f"{p['supplier']} provides a manufacturer startup technician" in duty_text:
            counts["startup"] += 1
            expect([(r["subject"], r["value"], r["review_reason"]) for r in startup] == [(tag, p["supplier"], None)], f"startup {startup}")
        elif "Supplier provides startup technician." in duty_text:
            # The duty is stated without naming the unit: kept, resolved to the named supplier, held for review.
            expect([(r["subject"], r["value"], bool(r["review_reason"])) for r in startup] == [("", p["supplier"], True)], f"startup {startup}")
        elif re.search(r"unallocated|blank|unknown|unreadable", duty_text):
            expect(startup == [], f"startup owner invented: {startup}")

        # Every entry quotes the records it was read from, and names no other unit.
        text = f"{order_text} {duty_text}"
        for source in draft["sources"]:
            expect(source["locator"]["excerpt"] in text, f"excerpt not in the records: {source['locator']['excerpt']!r}")
        for r in draft["records"]:
            expect(r["kind"] in ("supplier", "contact") or r["subject"] in (tag, orders[0]["subject"] if orders else tag, ""), f"subject {r['subject']!r}")

    assert not problems, f"{len(problems)} problems in {split}:\n" + "\n".join(problems[:40])
    assert counts["cases"] >= 20 and min(counts.values()) >= 15, counts


# ---- 2. import-quality cases as real uploads ---------------------------------------


def unit_claims(ctx, tag: str) -> list[dict]:
    with ctx.db() as db:
        row = db.get(Equipment, (ctx.project_id, tag))
        return list(row.claims) if row else []


def published_units(ctx) -> set[str]:
    with ctx.db() as db:
        return set(db.scalars(select(Equipment.id).where(Equipment.project_id == ctx.project_id)))


def test_ac061_undefined_gate_column_is_not_a_deadline(ctx):
    c = case("AC-061")
    tag = c["target_equipment_id"]
    schedule = make_csv([["Equipment", "Activity", "Start (IST)", "Gate (IST)"], [tag, "Lift", STANDARD_START, STANDARD_CUTOFF]])
    draft = ctx.ready_draft([("order.pdf", order_pdf(c)), ("schedule.csv", schedule)])

    assert {m["column"]: m["field"] for m in draft["mappings"]}["Gate (IST)"] is None
    (gate,) = [r for r in draft["records"] if r["relation"] == "unmapped_schedule_value"]
    assert gate["value"] == STANDARD_CUTOFF and gate["review_reason"]
    raw = [s for s in draft["sources"] if s["id"] in gate["source_ids"] and s["locator"].get("column") == "Gate (IST)"]
    assert raw and raw[0]["locator"]["excerpt"] == STANDARD_CUTOFF  # the raw cell is preserved and cited
    assert not [r for r in draft["records"] if r["kind"] == "deadline"]
    assert any("Gate (IST) column" in q for q in draft["open_questions"])

    assert ctx.confirm(draft["id"], 1).status_code == 202
    claims = unit_claims(ctx, tag)
    assert STANDARD_CUTOFF not in [x["value"] for x in claims]
    assert not [x for x in claims if re.search(r"deadline|gate|unmapped", x["subject"])]


@pytest.mark.parametrize("case_id", ["AC-062", "AC-068"])
def test_ac062_ac068_unreadable_second_page_is_reported(ctx, case_id, monkeypatch):
    c = case(case_id)
    tag = c["target_equipment_id"]
    if case_id == "AC-068":
        # Page 2 has text but extraction fails on it: the other page must still be read.
        from pypdf import PageObject

        original = PageObject.extract_text

        def failing(self, *args, **kwargs):
            text = original(self, *args, **kwargs)
            if "Signed site receipt" in text:
                raise RuntimeError("simulated page failure")
            return text

        monkeypatch.setattr(PageObject, "extract_text", failing)
        pdf = order_pdf(c, extra_pages=[[f"Signed site receipt for {tag} dated 9 December 2026."]])
    else:
        pdf = order_pdf(c, extra_pages=[[]])  # a scanned page: no selectable text
    draft = ctx.ready_draft([("order.pdf", pdf)])

    assert any("Page 2 of order.pdf has no readable text" in q for q in draft["open_questions"])
    assert {r["subject"] for r in draft["records"] if r["kind"] == "equipment"} == {tag}  # page 1 was still read
    assert by_relation(draft, "supplier")[0]["value"] == c["project"]["supplier"]
    assert not [r for r in draft["records"] if re.search(r"receipt|received|arriv|deliver", r["relation"])]
    if case_id == "AC-062":
        assert not [r for r in draft["records"] if "startup" in r["relation"]]  # the clause on the scan is not guessed


def test_ac064_different_tag_is_not_treated_as_the_same_unit(ctx):
    c = case("AC-064")
    tag = c["target_equipment_id"]
    other = f"{tag}-REV"
    draft = ctx.ready_draft([("order.pdf", order_pdf(c)), ("schedule.csv", standard_schedule(c, other))])

    units = {r["subject"]: r for r in draft["records"] if r["kind"] == "equipment"}
    assert set(units) == {tag, other} and units[tag]["review_reason"] is None
    assert f"not a confirmed alias of {tag}" in units[other]["review_reason"]
    assert all(r["review_reason"] for r in draft["records"] if r["subject"].startswith(other))
    assert f"Is {other} the same unit as {tag}?" in draft["open_questions"]

    assert ctx.confirm(draft["id"], 1).status_code == 202
    assert published_units(ctx) == {tag}
    assert not [x for x in unit_claims(ctx, tag) if "starts at" in x["subject"] or "deadline" in x["subject"]]


def test_ac065_blank_cell_is_no_evidence(ctx):
    c = case("AC-065")
    tag, installer = c["target_equipment_id"], c["project"]["installer"]
    schedule = make_csv([
        ["Equipment", "Activity", "Start (IST)", "Startup owner", "Installer", "Notes"],
        [tag, c["project"]["test"], STANDARD_TEST, "", installer, ""],
    ])
    draft = ctx.ready_draft([("order.pdf", order_pdf(c)), ("schedule.csv", schedule)])

    fields = {m["column"]: m["field"] for m in draft["mappings"]}
    assert fields["Startup owner"] == "responsible_party" and fields["Installer"] == "installer"
    assert not [r for r in draft["records"] if "startup" in r["relation"]]
    assert {r["value"] for r in by_relation(draft, "installer")} == {installer}
    assert not [r for r in draft["records"] if r["relation"] == "notes"]
    assert f"Who is responsible for providing the {tag} startup technician?" in draft["open_questions"]

    assert ctx.confirm(draft["id"], 1).status_code == 202
    assert not [x for x in unit_claims(ctx, tag) if "startup" in x["subject"] and "starts at" not in x["subject"]]


def test_ac067_mixed_eta_column_gives_no_site_arrival(ctx):
    c = case("AC-067")
    tag = c["target_equipment_id"]
    schedule = make_csv([["Equipment", "Milestone", "ETA"], [tag, "Port", "2026-12-09"], ["ALT-6", "Site", "2026-12-11"]])
    draft = ctx.ready_draft([("order.pdf", order_pdf(c)), ("tracker.csv", schedule)])

    assert {m["column"]: m["field"] for m in draft["mappings"]}["ETA"] is None
    eta = [r for r in draft["records"] if any(s["locator"].get("column") == "ETA" for s in draft["sources"] if s["id"] in r["source_ids"])]
    assert eta and all(r["review_reason"] and r["relation"] == "unmapped_schedule_value" for r in eta)
    assert f"When will {tag} arrive on site?" in draft["open_questions"]

    assert ctx.confirm(draft["id"], 1).status_code == 202
    assert not [x for x in unit_claims(ctx, tag) if x["value"].startswith("2026-12-")]  # neither date became a fact about the unit


def test_ac063_repeated_header_row_is_not_equipment(ctx):
    c = case("AC-063")  # validation split
    tag = c["target_equipment_id"]
    schedule = make_csv([
        ["Equipment", "Activity", "Date"],
        [tag, "Lift", STANDARD_START],
        ["ALT-6", "Lift", "2026-12-11T09:00:00+05:30"],
        ["ALT-6", "Inspection", "2026-12-12T09:00:00+05:30"],
        ["Equipment", "Activity", "Date"],
        [tag, c["project"]["test"], STANDARD_TEST],
    ])
    draft = ctx.ready_draft([("order.pdf", order_pdf(c)), ("schedule.csv", schedule)])

    assert {r["subject"] for r in draft["records"] if r["kind"] == "equipment"} == {tag, "ALT-6"}
    rows = {s["locator"]["row"] for s in draft["sources"] if s["locator"]["kind"] == "csv"}
    assert rows == {2, 3, 4, 6}  # row 5 is the repeated header
    assert sorted(s["locator"]["row"] for s in draft["sources"] if s["locator"].get("excerpt") == tag and s["locator"]["kind"] == "csv") == [2, 6]
    assert len([r for r in draft["records"] if r["kind"] == "activity"]) == 4
    assert not [r for r in draft["records"] if r["value"] in ("Date", "Activity") or r["subject"] == "Equipment"]


def test_ac070_incomplete_draft_can_be_confirmed_with_its_questions(ctx):
    c = case("AC-070")  # validation split
    tag = c["target_equipment_id"]
    draft = ctx.ready_draft([("order.pdf", order_pdf(c)), ("schedule.csv", standard_schedule(c))])
    arrival = f"When will {tag} arrive on site?"
    owner = f"Who is responsible for providing the {tag} startup technician?"
    assert arrival in draft["open_questions"] and owner in draft["open_questions"]
    assert not [r for r in draft["records"] if "startup" in r["relation"] and r["kind"] == "responsibility"]

    assert ctx.confirm(draft["id"], 1).status_code == 202
    with ctx.db() as db:
        project = db.get(Project, ctx.project_id)
        job = db.get(ImportJob, (ctx.project_id, draft["id"]))
        assert (project.status, project.evidence_revision, job.status) == ("active", 1, "confirmed")
        assert arrival in job.open_questions and owner in job.open_questions
    subjects = [x["subject"] for x in unit_claims(ctx, tag)]
    assert "lift starts at" in subjects and "lift decision deadline" in subjects
    assert not [s for s in subjects if re.search(r"arriv|deliver|responsible for", s)]


# ---- 3. replay R04 ------------------------------------------------------------------


def test_replay_r04_beta_like_import_review(ctx):
    script = json.loads((DATA / "replay-scripts" / "R04-inputs.json").read_text(encoding="utf-8"))
    tag = script["equipment_id"]
    assert [e["actor"] for e in script["events"]] == ["upload", "manager", "browser", "manager", "manager"]

    # event 1 - upload: "PO: CH-21 by North Plant. Schedule: Lift 10 December 09:00, Gate 8 December noon. Gate is undefined."
    order = make_pdf([[f"Purchase order PO-R04 covers one {tag} (Chiller) supplied by North Plant. Priya Shah is the verified supplier procurement contact."]])
    schedule = make_csv([["Equipment", "Activity", "Start (IST)", "Gate (IST)"], [tag, "Lift", STANDARD_START, STANDARD_CUTOFF]])
    draft = ctx.ready_draft([("order.pdf", order), ("schedule.csv", schedule)])
    gate = next(r for r in draft["records"] if r["relation"] == "unmapped_schedule_value")
    assert draft["version"] == 1 and gate["value"] == STANDARD_CUTOFF and gate["review_reason"]
    assert draft["open_questions"][0] == "What does the Gate (IST) column mean for the lift?"
    assert not unit_claims(ctx, tag)  # nothing is published before confirmation

    # event 2 - manager: "Gate is the last free time to change the crane booking."
    edited = copy.deepcopy(draft)
    next(r for r in edited["records"] if r["id"] == gate["id"])["relation"] = "last_free_crane_booking_change"
    next(m for m in edited["mappings"] if m["column"] == "Gate (IST)")["field"] = "decision_deadline"
    saved = ctx.save(edited)
    assert saved.status_code == 200
    v2 = saved.json()
    kept = next(r for r in v2["records"] if r["id"] == gate["id"])
    assert v2["version"] == 2 and kept["review_reason"] is None and kept["kind"] == "deadline"
    assert set(gate["source_ids"]) < set(kept["source_ids"])  # raw cell still cited, plus the manager's note
    assert draft["open_questions"][0] not in v2["open_questions"]

    # event 3 - browser confirms with stale version 1
    stale = ctx.confirm(draft["id"], 1)
    assert stale.status_code == 409 and stale.json()["code"] == "stale_version" and stale.json()["current_version"] == 2
    assert ctx.draft(draft["id"]) == v2 and not unit_claims(ctx, tag)  # the correction is not overwritten

    # event 4 - manager confirms version 2; arrival remains unknown
    assert ctx.confirm(draft["id"], 2).status_code == 202
    confirmed = ctx.draft(draft["id"])
    assert confirmed["status"] == "confirmed" and f"When will {tag} arrive on site?" in confirmed["open_questions"]
    claims = {x["subject"]: x["value"] for x in unit_claims(ctx, tag)}
    # "crane booking change" would be read by Cue as a technician booking, so the claim is
    # published under a plain deadline subject; the manager's wording stays on the draft entry.
    assert claims == {"lift starts at": STANDARD_START, "lift decision deadline": STANDARD_CUTOFF}
    assert next(r for r in confirmed["records"] if r["id"] == gate["id"])["relation"] == "last_free_crane_booking_change"
    with ctx.db() as db:
        assert db.get(Project, ctx.project_id).evidence_revision == 1
        assert any("lift decision deadline" in note for note in db.get(ImportJob, (ctx.project_id, draft["id"])).meta["publish_notes"])

    # event 5 - "Which question is useful now?": Cue should ask the supplier about arrival.
    sys.path.insert(0, str(REPO / "cue"))
    cue_tools = pytest.importorskip("cue.tools")
    from cue.store import Scope
    from test_cue_reads_import import PublishedStore

    store = PublishedStore(ctx)
    arguments = {"project_id": ctx.project_id, "as_of": script["events"][-1]["at"]}
    ranked = cue_tools.run_tool("rank_risks", arguments, Scope(None), "req-r04", store=store)
    top = ranked["findings"][0]
    assert (top["equipment_id"], top["decision_deadline"]) == (tag, STANDARD_CUTOFF)
    plan = cue_tools.run_tool(
        "plan_next_ask",
        {"project_id": ctx.project_id, "finding_id": top["id"], "evidence_revision": ranked["evidence_revision"]},
        Scope(None), "req-r04", store=store,
    )
    contact_ids = {r["id"] for r in confirmed["records"] if r["kind"] == "contact"}
    assert plan["action"] == "ask" and plan["recipient_id"] in contact_ids
    assert set(plan["source_ids"]) <= {s["id"] for s in confirmed["sources"]}
