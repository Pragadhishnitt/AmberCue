"""The four import endpoints, end to end, on the sample files."""

from __future__ import annotations

import copy

from sqlalchemy import select

from _helpers import ALPHA_CSV, ALPHA_PDF, BETA_CSV, BETA_EXPECTED, BETA_PDF, CUE_BETA, canon, canon_mappings, load_json, make_csv, make_pdf
from app.models import Document, Equipment, EvidenceSource, ImportJob, Order, Project, ProjectEvent, Supplier
from app.routers import imports as imports_router

BETA_FILES = [(BETA_PDF.name, BETA_PDF.read_bytes()), (BETA_CSV.name, BETA_CSV.read_bytes())]
CLAIM_KEYS = {"id", "project_id", "equipment_id", "subject", "value", "qualifier", "condition", "source_ids", "confidence", "review_reason"}


def gate_of(draft: dict) -> dict:
    return next(r for r in draft["records"] if "Gate (IST)" in [s["locator"].get("column") for s in draft["sources"] if s["id"] in r["source_ids"]])


def with_gate_explained(draft: dict) -> dict:
    """What the browser sends when the manager names the Gate column and rewrites the flagged row."""
    edited = copy.deepcopy(draft)
    gate_of(edited)["relation"] = "latest_crane_rebooking_time"
    for mapping in edited["mappings"]:
        if mapping["column"] == "Gate (IST)":
            mapping["field"] = "decision_deadline"
    return edited


def published(ctx) -> dict:
    with ctx.db() as db:
        project = db.get(Project, ctx.project_id)
        return {
            "project": project,
            "equipment": {e.id: e for e in db.scalars(select(Equipment).where(Equipment.project_id == ctx.project_id))},
            "orders": {o.id: o for o in db.scalars(select(Order).where(Order.project_id == ctx.project_id))},
            "suppliers": list(db.scalars(select(Supplier).where(Supplier.project_id == ctx.project_id))),
            "sources": {s.id: s.locator for s in db.scalars(select(EvidenceSource).where(EvidenceSource.project_id == ctx.project_id))},
            "events": [e.type for e in db.scalars(select(ProjectEvent).where(ProjectEvent.project_id == ctx.project_id).order_by(ProjectEvent.cursor))],
        }


# ---- upload ----------------------------------------------------------------------


def test_upload_prepares_a_draft_and_publishes_nothing(ctx):
    accepted = ctx.upload(BETA_FILES)
    assert accepted.status_code == 202
    body = accepted.json()
    assert set(body) == {"import_id", "run_id", "status_url"}
    assert body["status_url"] == f"/api/v1/projects/{ctx.project_id}/runs/{body['run_id']}"

    run = ctx.run(body["run_id"])
    assert (run["trigger"], run["status"], run["result_ids"], run["error"]) == ("import", "succeeded", [body["import_id"]], None)

    draft = ctx.draft(body["import_id"])
    expected = load_json(BETA_EXPECTED / "01-draft-ready.json")
    assert set(draft) == set(expected)
    assert (draft["status"], draft["version"], draft["run_id"]) == ("draft_ready", 1, body["run_id"])
    assert canon(draft) == canon(expected)
    assert canon_mappings(draft) == canon_mappings(expected)
    assert draft["open_questions"] == expected["open_questions"]

    state = published(ctx)
    assert state["project"].status == "draft" and state["project"].evidence_revision == 0
    assert not state["equipment"] and not state["orders"] and not state["suppliers"] and not state["sources"]
    assert state["events"] == ["run.queued", "run.started", "import.ready", "run.succeeded"]

    # The originals are stored unchanged and served to the evidence viewer.
    for document, (_, original) in zip(draft["documents"], BETA_FILES):
        served = ctx.client.get(ctx.url(f"/documents/{document['id']}/content"))
        assert served.status_code == 200 and served.content == original


def test_upload_is_idempotent_on_key_and_content(ctx):
    first = ctx.upload(BETA_FILES, key="k1")
    again = ctx.upload(BETA_FILES, key="k1")
    assert again.status_code == 202 and again.json() == first.json()
    different = ctx.upload([BETA_FILES[0]], key="k1")
    assert different.status_code == 409 and different.json()["code"] == "idempotency_conflict"
    with ctx.db() as db:
        assert len(db.scalars(select(ImportJob)).all()) == 1
        assert len(db.scalars(select(Document)).all()) == 2


def test_upload_rejects_bad_requests(ctx, monkeypatch):
    wrong_type = ctx.upload([("notes.docx", b"PK\x03\x04 word file")])
    assert wrong_type.status_code == 422 and wrong_type.json()["code"] == "unsupported_file"
    assert wrong_type.json()["field_errors"][0]["path"] == "files.0"

    too_many = ctx.upload([(f"s{i}.csv", f"Tag,Task\nA-{i},Lift\n".encode()) for i in range(11)])
    assert too_many.status_code == 422 and too_many.json()["code"] == "invalid_input"

    no_key = ctx.client.post(ctx.url("/imports"), files=[("files", ("a.csv", b"a,b\n1,2\n", "text/csv"))])
    assert no_key.status_code == 422 and no_key.json()["field_errors"][0]["path"] == "Idempotency-Key"

    no_files = ctx.client.post(ctx.url("/imports"), headers={"Idempotency-Key": "x"})
    assert no_files.status_code == 422 and no_files.json()["code"] == "invalid_input"

    monkeypatch.setattr(imports_router, "MAX_TOTAL_BYTES", 64)
    too_large = ctx.upload([("big.csv", b"Tag,Task\n" + b"A-1,Lift\n" * 20)])
    assert too_large.status_code == 413 and too_large.json()["code"] == "upload_too_large"

    other_workspace = ctx.upload(BETA_FILES, project_id="proj-other")
    assert other_workspace.status_code == 404
    with ctx.db() as db:
        assert db.scalars(select(ImportJob)).all() == []


def test_unreadable_file_fails_the_run_visibly(ctx):
    accepted = ctx.upload([("broken.pdf", b"%PDF-1.4\nnot really a pdf at all")])
    assert accepted.status_code == 202
    run = ctx.run(accepted.json()["run_id"])
    assert run["status"] == "failed" and run["error"]["code"] == "unsupported_file"
    assert "broken.pdf" in run["error"]["message"] and run["error"]["retryable"] is False
    draft = ctx.draft(accepted.json()["import_id"])
    assert draft["status"] == "failed" and draft["records"] == []
    assert ctx.save(draft).status_code == 409
    assert ctx.confirm(draft["id"], 1).json()["code"] == "invalid_state"


def test_hostile_filename_cannot_choose_the_storage_path(ctx):
    draft = ctx.ready_draft([("..\\..\\evil/../../schedule.csv", b"Tag,Task,Start\nAHU-1,Lift,2026-12-12T09:00:00+05:30\n")])
    assert draft["documents"][0]["filename"] == "schedule.csv"
    with ctx.db() as db:
        (document,) = db.scalars(select(Document)).all()
    assert document.storage_key.endswith(f"{document.id}.csv") and ".." not in document.storage_key


# ---- edit ------------------------------------------------------------------------


def test_edit_follows_the_beta_script(ctx):
    draft = ctx.ready_draft(BETA_FILES)
    saved = ctx.save(with_gate_explained(draft))
    assert saved.status_code == 200, saved.text
    v2 = saved.json()
    # 02-manager-edit.json is the request the script sends; laid over the first draft it is the expected result.
    request = load_json(BETA_EXPECTED / "02-manager-edit.json")
    expected = {**load_json(BETA_EXPECTED / "01-draft-ready.json"), **{k: request[k] for k in ("records", "mappings", "open_questions")}}

    assert v2["version"] == 2 and v2["status"] == "draft_ready"
    assert canon(v2, manual=False) == canon(expected, manual=False)
    assert canon_mappings(v2) == canon_mappings(expected)
    assert v2["open_questions"] == expected["open_questions"]

    gate = gate_of(v2)
    assert (gate["kind"], gate["relation"], gate["review_reason"]) == ("deadline", "latest_crane_rebooking_time", None)
    manual = [s for s in v2["sources"] if s["locator"]["kind"] == "manual"]
    assert len(manual) == 1 and manual[0]["id"] in gate["source_ids"]
    assert manual[0]["locator"]["user_id"] == ctx.user_id and "latest_crane_rebooking_time" in manual[0]["locator"]["note"]
    assert len(v2["records"]) == len(draft["records"])  # no duplicate deadline for the same cell

    stale = ctx.save(with_gate_explained(draft))
    assert stale.status_code == 409
    assert (stale.json()["code"], stale.json()["current_version"]) == ("stale_version", 2)

    unchanged = ctx.save(v2)
    assert unchanged.status_code == 200 and unchanged.json()["version"] == 3
    assert unchanged.json()["records"] == v2["records"] and unchanged.json()["sources"] == v2["sources"]


def test_explicit_api_edit_gives_the_same_result_as_the_browser(ctx):
    """The fixture request sets kind, review flag and questions itself; the browser can only edit text."""
    draft = ctx.ready_draft(BETA_FILES)
    explicit = with_gate_explained(draft)
    gate_of(explicit).update(kind="deadline", review_reason=None)
    explicit["open_questions"] = explicit["open_questions"][1:]
    from_api = ctx.save(explicit).json()

    other = ctx.ready_draft([(BETA_PDF.name, BETA_PDF.read_bytes()), ("copy-" + BETA_CSV.name, BETA_CSV.read_bytes() + b"\n")])
    from_browser = ctx.save(with_gate_explained(other)).json()
    assert {r[0] for r in canon(from_api)} == {r[0] for r in canon(from_browser)}
    assert [r[3] for r in sorted(canon(from_api), key=str)] == [r[3] for r in sorted(canon(from_browser), key=str)]
    assert from_api["open_questions"] == from_browser["open_questions"]
    assert gate_of(from_api)["kind"] == gate_of(from_browser)["kind"] == "deadline"


def test_mapping_alone_rederives_untouched_rows(ctx):
    draft = ctx.ready_draft(BETA_FILES)
    edited = copy.deepcopy(draft)
    next(m for m in edited["mappings"] if m["column"] == "Gate (IST)")["field"] = "decision_deadline"
    v2 = ctx.save(edited).json()

    assert not [r for r in v2["records"] if r["relation"] == "unmapped_schedule_value"]
    (deadline,) = [r for r in v2["records"] if r["kind"] == "deadline"]
    assert deadline["relation"] == "roof_lift_decision_deadline" and deadline["review_reason"] is None
    assert deadline["value"] == "2026-12-10T12:00:00+05:30"
    notes = [s["locator"]["note"] for s in v2["sources"] if s["id"] in deadline["source_ids"] and s["locator"]["kind"] == "manual"]
    assert len(notes) == 1 and '"Gate (IST)"' in notes[0] and "decision_deadline" in notes[0]
    assert "What does the Gate (IST) column mean for the roof lift?" not in v2["open_questions"]
    assert len(v2["open_questions"]) == 2

    # Mapping it back restores the flagged value and its question; nothing else moves.
    back = copy.deepcopy(v2)
    next(m for m in back["mappings"] if m["column"] == "Gate (IST)")["field"] = None
    v3 = ctx.save(back).json()
    assert [r["review_reason"] is not None for r in v3["records"] if r["relation"] == "unmapped_schedule_value"] == [True]
    assert not [r for r in v3["records"] if r["kind"] == "deadline"]
    assert "What does the Gate (IST) column mean for the roof lift?" in v3["open_questions"]
    assert canon(v3, manual=False) == canon(draft, manual=False)


def test_edit_keeps_manager_rows_and_attributes_them(ctx):
    draft = ctx.ready_draft(BETA_FILES)
    edited = copy.deepcopy(draft)
    edited["records"].append({
        "id": "draft-rec-1", "kind": "responsibility", "subject": "AHU-07", "relation": "responsible for startup technician",
        "value": "Ventra Air Systems", "target_id": None, "source_ids": [], "review_reason": None,
    })
    edited["records"] = [r for r in edited["records"] if r["relation"] != "installer"]
    edited["open_questions"] = [q for q in edited["open_questions"] if "startup technician" not in q] + ["Is the crane booked?"]
    v2 = ctx.save(edited).json()

    added = next(r for r in v2["records"] if r["id"] == "draft-rec-1")
    (source,) = [s for s in v2["sources"] if s["id"] in added["source_ids"]]
    assert source["locator"]["kind"] == "manual" and source["locator"]["note"] == "Entered by the project manager."
    assert not [r for r in v2["records"] if r["relation"] == "installer"]
    assert v2["open_questions"][-1] == "Is the crane booked?" and len(v2["open_questions"]) == 3

    # A later mapping change must not bring back the removed row or disturb the added one.
    remapped = copy.deepcopy(v2)
    next(m for m in remapped["mappings"] if m["column"] == "Gate (IST)")["field"] = "decision_deadline"
    v3 = ctx.save(remapped).json()
    assert not [r for r in v3["records"] if r["relation"] == "installer"]
    assert next(r for r in v3["records"] if r["id"] == "draft-rec-1") == added


def test_edit_validation(ctx):
    draft = ctx.ready_draft(BETA_FILES)

    foreign = copy.deepcopy(draft)
    foreign["records"][0]["source_ids"] = ["alpha-secret-source"]
    rejected = ctx.save(foreign)
    assert rejected.status_code == 422 and rejected.json()["field_errors"][0]["path"] == "records.0.source_ids"

    duplicate = copy.deepcopy(draft)
    duplicate["records"].append(copy.deepcopy(duplicate["records"][0]))
    assert ctx.save(duplicate).status_code == 422

    empty_row = copy.deepcopy(draft)
    empty_row["records"].append({"id": "draft-rec-2", "kind": "equipment", "subject": " ", "relation": "", "value": "", "target_id": None, "source_ids": [], "review_reason": None})
    assert "empty" in ctx.save(empty_row).json()["field_errors"][0]["message"]

    missing_mapping = ctx.save(draft, mappings=draft["mappings"][:-1])
    assert missing_mapping.status_code == 422
    unknown_mapping = ctx.save(draft, mappings=draft["mappings"] + [{"document_id": "doc-x", "column": "Other", "field": None}])
    assert unknown_mapping.status_code == 422

    bad_kind = copy.deepcopy(draft)
    bad_kind["records"][0]["kind"] = "rumour"
    assert ctx.save(bad_kind).status_code == 422
    extra_key = ctx.client.patch(ctx.url(f"/imports/{draft['id']}/draft"), json={"expected_version": 1, "records": [], "mappings": [], "open_questions": [], "status": "confirmed"})
    assert extra_key.status_code == 422

    assert ctx.draft(draft["id"]) == draft  # nothing above changed the stored draft
    assert ctx.client.get(ctx.url("/imports/imp-missing")).status_code == 404
    assert ctx.client.get(ctx.url(f"/imports/{draft['id']}", "proj-other")).status_code == 404


# ---- confirm ---------------------------------------------------------------------


def test_confirm_publishes_what_cue_expects(ctx):
    draft = ctx.ready_draft(BETA_FILES)
    v2 = ctx.save(with_gate_explained(draft)).json()

    stale = ctx.confirm(draft["id"], 1)
    assert stale.status_code == 409 and stale.json()["current_version"] == 2
    assert published(ctx)["project"].status == "draft"

    accepted = ctx.confirm(draft["id"], 2, key="c1")
    assert accepted.status_code == 202 and set(accepted.json()) == {"run_id", "status_url"}
    run = ctx.run(accepted.json()["run_id"])
    assert (run["trigger"], run["status"], run["result_ids"]) == ("confirm", "succeeded", [draft["id"]])

    confirmed = ctx.draft(draft["id"])
    expected = load_json(BETA_EXPECTED / "03-confirmed.json")
    assert (confirmed["status"], confirmed["version"], confirmed["run_id"]) == ("confirmed", 3, run["id"])
    assert canon(confirmed) == canon(expected)
    assert confirmed["open_questions"] == expected["open_questions"]

    state = published(ctx)
    reference = load_json(CUE_BETA)
    assert (state["project"].status, state["project"].evidence_revision) == ("active", 1)

    (supplier,) = state["suppliers"]
    ref_supplier = reference["suppliers"][0]
    assert supplier.name == ref_supplier["name"]
    assert [{k: c[k] for k in ("name", "role", "channel")} for c in supplier.contacts] == [
        {k: c[k] for k in ("name", "role", "channel")} for c in ref_supplier["contacts"]
    ]
    assert set(state["orders"]) == {"PO-B204"}
    order = state["orders"]["PO-B204"]
    assert (order.supplier_id, order.equipment_ids) == (supplier.id, ["AHU-07"])

    unit = state["equipment"]["AHU-07"]
    ref_unit = reference["equipment"][0]
    assert (unit.label, unit.order_ids, unit.finding_ids, unit.forecast) == (ref_unit["label"], ["PO-B204"], [], None)
    assert all(set(claim) == CLAIM_KEYS for claim in unit.claims)
    shape = lambda c: (c["subject"], c["value"], c["qualifier"], c["condition"], c["confidence"], c["equipment_id"], len(c["source_ids"]))  # noqa: E731
    assert sorted(map(shape, unit.claims)) == sorted(map(shape, ref_unit["claims"]))

    # Every cited source is now project evidence, including the manager's note.
    cited = {s for claim in unit.claims for s in claim["source_ids"]} | set(order.source_ids) | set(supplier.source_ids)
    assert cited <= set(state["sources"])
    assert sum(1 for locator in state["sources"].values() if locator["kind"] == "manual") == 1
    assert state["events"][-4:] == ["run.started", "import.confirmed", "project.updated", "run.succeeded"]
    assert ctx.assessed == [(ctx.project_id, run["id"])]

    # Replaying the same confirmation changes nothing; a confirmed import is closed.
    replay = ctx.confirm(draft["id"], 2, key="c1")
    assert replay.status_code == 202 and replay.json() == accepted.json()
    assert published(ctx)["project"].evidence_revision == 1 and len(ctx.assessed) == 1
    assert ctx.confirm(draft["id"], 3).json()["code"] == "invalid_state"
    assert ctx.save(confirmed).json()["code"] == "invalid_state"
    assert v2["version"] == 2


def test_unresolved_rows_are_held_back(ctx):
    draft = ctx.ready_draft(BETA_FILES)
    assert ctx.confirm(draft["id"], 1).status_code == 202

    state = published(ctx)
    claims = state["equipment"]["AHU-07"].claims
    assert sorted(c["subject"] for c in claims) == ["installer", "roof lift starts at", "startup test starts at", "targeted factory dispatch"]
    assert "2026-12-10T12:00:00+05:30" not in [c["value"] for c in claims]  # the Gate time is not a fact yet
    assert not [locator for locator in state["sources"].values() if locator.get("column") == "Gate (IST)"]

    confirmed = ctx.draft(draft["id"])
    assert gate_of(confirmed)["review_reason"]  # still there, still flagged, for whoever picks it up
    assert "What does the Gate (IST) column mean for the roof lift?" in confirmed["open_questions"]
    with ctx.db() as db:
        job = db.get(ImportJob, (ctx.project_id, draft["id"]))
        assert list(job.meta["withheld"]) == [gate_of(confirmed)["id"]]


def test_second_import_adds_to_the_project(ctx):
    first = ctx.ready_draft(BETA_FILES)
    ctx.confirm(first["id"], 1)

    update = make_pdf([[
        "Supplier correspondence", "Subject", "AHU-07 / delivery update", "Message",
        "Confirmed site delivery on 11 December 2026.",
    ]])
    schedule = make_csv([["Plant tag", "Site task", "Starts (IST)"], ["AHU-09", "Roof lift", "2026-12-19T09:00:00+05:30"]])
    second = ctx.ready_draft([("update.pdf", update), ("more.csv", schedule)])
    delivery = next(r for r in second["records"] if "delivery" in r["relation"])
    assert (delivery["subject"], delivery["value"]) == ("AHU-07", "11 December 2026")
    assert "When will AHU-07 arrive on site?" not in second["open_questions"]
    assert ctx.confirm(second["id"], 1).status_code == 202

    state = published(ctx)
    assert state["project"].evidence_revision == 2
    assert set(state["equipment"]) == {"AHU-07", "AHU-09"}
    subjects = [c["subject"] for c in state["equipment"]["AHU-07"].claims]
    assert "confirmed site delivery" in subjects and "installer" in subjects and len(subjects) == len(set(subjects))
    assert state["equipment"]["AHU-07"].label == "Air handling unit"  # not overwritten by a mention without a description
    assert state["equipment"]["AHU-07"].order_ids == ["PO-B204"] and len(state["suppliers"]) == 1


def test_alpha_files_publish_cleanly(ctx):
    draft = ctx.ready_draft([(ALPHA_PDF.name, ALPHA_PDF.read_bytes()), (ALPHA_CSV.name, ALPHA_CSV.read_bytes())])
    assert ctx.confirm(draft["id"], 1).status_code == 202
    state = published(ctx)
    assert set(state["equipment"]) == {"CH-01", "P-02"}
    assert state["orders"]["PO-A17"].equipment_ids == ["CH-01", "P-02"]
    claims = {c["subject"]: c["value"] for c in state["equipment"]["CH-01"].claims}
    assert claims["responsible for startup technician"] == "North Plant"
    assert claims["crane lift decision deadline"] == "2026-12-02T12:00:00+05:30"
    assert claims["installer"] == "West MEP" and claims["purchaser"] == "Project owner"
    assert state["suppliers"][0].contacts[0]["name"] == "Priya Shah"
