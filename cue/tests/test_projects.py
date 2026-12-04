"""Whole-project behaviour: three projects with different units, wording, suppliers and timezones."""

import json

from conftest import CUE_DIR, replay
from scripts import READINGS


def ids(result):
    return [f["id"] for f in result["findings"]]


def check_sourced(amber, result):
    """Every forecast, finding and recommendation cites sources that exist in the project."""
    known = {s["id"] for s in amber.state()["sources"]}
    items = list(result["forecasts"].values()) + result["findings"] + list(result["plans"].values())
    for item in items:
        assert item["source_ids"], item
        assert set(item["source_ids"]) <= known, item
        assert 0.0 <= item["confidence"] <= 1.0


def step(amber, model, name):
    result = replay(amber, model, name, READINGS[name])
    check_sourced(amber, result)
    return result


def plan_for(amber, finding_id):
    revision = amber.state()["project"]["evidence_revision"]
    return amber.call("plan_next_ask", finding_id=finding_id, evidence_revision=revision)


# -- Alpha: the supplied sample project -------------------------------------

def test_alpha_opening_asks_what_friday_means(amber):
    a = amber("alpha")
    result = a.assess()
    check_sourced(a, result)
    assert ids(result) == ["ch-01-crane-lift-arrival", "ch-01-startup-test-startup-technician", "p-02-installation-arrival"]
    assert [f["rank"] for f in result["findings"]] == [1, 2, 3]

    forecast = result["forecasts"]["CH-01"]
    assert forecast["status"] == "insufficient_evidence"
    assert forecast["earliest"] is None and forecast["latest"] is None
    assert any("Friday" in item for item in forecast["missing_inputs"])

    top = result["plans"]["ch-01-crane-lift-arrival"]
    assert top["action"] == "ask" and top["recipient_id"] == "supplier-4"
    assert "CH-01" in top["draft"] and "Friday" in top["draft"]
    assert top["decision_deadline"] == "2026-12-02T12:00:00+05:30"
    assert "mail-friday" in top["source_ids"]

    # The pump has a dated target well before its activity: nothing to ask yet.
    assert result["plans"]["p-02-installation-arrival"]["action"] == "wait"


def test_alpha_dispatch_reply_turns_the_question_into_an_alert(amber, model):
    a = amber("alpha")
    result = step(a, model, "alpha-dispatch")
    arrival = [c for c in result["read"]["claims"] if c["subject"] == "Site arrival"][0]
    assert arrival["value"] == "2026-12-07" and arrival["qualifier"] == "targeted"

    forecast = result["forecasts"]["CH-01"]
    assert forecast["status"] == "estimated"
    assert forecast["earliest"] == "2026-12-07T00:00:00+05:30" and forecast["latest"] == "2026-12-07T23:59:59+05:30"

    plan = result["plans"]["ch-01-crane-lift-arrival"]
    assert plan["action"] == "alert_internal" and plan["recipient_id"] is None
    assert "7 Dec 2026" in plan["draft"] and "4 Dec 2026" in plan["draft"]


def test_alpha_receipt_closes_only_the_arrival_blocker(amber, model):
    a = amber("alpha")
    step(a, model, "alpha-dispatch")
    result = step(a, model, "alpha-receipt")
    assert "ch-01-crane-lift-arrival" not in ids(result)
    assert "ch-01-startup-test-startup-technician" in ids(result)

    forecast = result["forecasts"]["CH-01"]
    assert forecast["status"] == "delivered"
    assert forecast["earliest"] == forecast["latest"] == "2026-12-07T13:40:00+05:30"

    closed = plan_for(a, "ch-01-crane-lift-arrival")
    assert closed["action"] == "close"
    assert "src-alpha-receipt" in closed["source_ids"]


def test_alpha_booking_for_another_unit_goes_to_review(amber, model):
    a = amber("alpha")
    for name in ("alpha-dispatch", "alpha-receipt"):
        step(a, model, name)
    result = step(a, model, "alpha-wrong")
    claim = result["read"]["claims"][0]
    assert claim["equipment_id"] is None and "CH-02" in claim["review_reason"]

    plan = result["plans"]["ch-01-startup-test-startup-technician"]
    assert plan["action"] == "request_review"
    assert "CH-02" in plan["review_reason"]
    assert "src-alpha-wrong" in plan["source_ids"]


def test_alpha_matching_booking_closes_the_technician_blocker(amber, model):
    a = amber("alpha")
    for name in ("alpha-dispatch", "alpha-receipt", "alpha-wrong"):
        step(a, model, name)
    result = step(a, model, "alpha-match")
    assert "ch-01-startup-test-startup-technician" not in ids(result)
    closed = plan_for(a, "ch-01-startup-test-startup-technician")
    assert closed["action"] == "close" and "src-alpha-match" in closed["source_ids"]


# -- Beta: different vocabulary ("leave our factory", "roof lift") -----------

def test_beta_missing_transit_then_slip(amber, model):
    b = amber("beta")
    opening = b.assess()
    check_sourced(b, opening)
    assert ids(opening) == ["ahu-07-roof-lift-arrival"]
    assert opening["forecasts"]["AHU-07"]["status"] == "insufficient_evidence"
    assert opening["plans"]["ahu-07-roof-lift-arrival"]["action"] == "ask"

    transit = step(b, model, "beta-transit")
    forecast = transit["forecasts"]["AHU-07"]
    assert (forecast["earliest"], forecast["latest"]) == ("2026-12-11T00:00:00+05:30", "2026-12-11T23:59:59+05:30")
    # One day of margin on an unconfirmed date: ask for confirmation, do not relax.
    assert transit["plans"]["ahu-07-roof-lift-arrival"]["action"] == "ask"

    slip = step(b, model, "beta-slip")
    forecast = slip["forecasts"]["AHU-07"]
    assert forecast["earliest"] == "2026-12-13T00:00:00+05:30"
    # The date has already moved by two days once, so the range allows for it moving again.
    assert forecast["latest"] == "2026-12-15T23:59:59+05:30"
    assert slip["plans"]["ahu-07-roof-lift-arrival"]["action"] == "alert_internal"


# -- Gamma: held-out project, never used while writing the rules --------------

def test_gamma_full_replay(amber, model):
    g = amber("gamma")
    opening = g.assess()
    check_sourced(g, opening)
    assert opening["plans"]["swg-3a-rigging-into-electrical-arrival"]["action"] == "ask"
    no_contact = opening["plans"]["gen-02-pad-set-and-crane-pick-arrival"]
    assert no_contact["action"] == "request_review" and no_contact["recipient_id"] is None and no_contact["draft"] is None
    assert "no contact" in no_contact["review_reason"]
    assert opening["forecasts"]["UPS-B1"]["status"] == "estimated"
    assert all(f["equipment_id"] != "UPS-B1" for f in opening["findings"])

    slip = step(g, model, "gamma-slip")
    assert slip["plans"]["swg-3a-rigging-into-electrical-arrival"]["action"] == "alert_internal"
    assert slip["forecasts"]["SWG-3A"]["earliest"] == "2027-01-25T00:00:00+04:00"

    receipt = step(g, model, "gamma-receipt")
    assert "swg-3a-rigging-into-electrical-arrival" not in ids(receipt)
    assert receipt["forecasts"]["SWG-3A"]["earliest"] == "2027-01-25T16:10:00+04:00"
    assert plan_for(g, "swg-3a-rigging-into-electrical-arrival")["action"] == "close"

    other = step(g, model, "gamma-other-unit")
    # A booking for UPS-B1 says nothing about SWG-3A.
    assert other["plans"]["swg-3a-switchgear-commissioning-commissioning-engineer"]["action"] == "ask"

    wrong = step(g, model, "gamma-wrong-time")
    plan = wrong["plans"]["swg-3a-switchgear-commissioning-commissioning-engineer"]
    assert plan["action"] == "request_review" and "10:00" in plan["review_reason"] and "09:00" in plan["review_reason"]

    match = step(g, model, "gamma-match")
    assert "swg-3a-switchgear-commissioning-commissioning-engineer" not in ids(match)
    assert plan_for(g, "swg-3a-switchgear-commissioning-commissioning-engineer")["action"] == "close"


# -- No built-in answers -----------------------------------------------------

RENAMES = [
    ("CH-01", "ZK-77"), ("P-02", "QQ-5"), ("Priya Shah", "Tomas Okoro"), ("North Plant", "Vega Works"),
    ("supplier-4", "contact-9"), ("north-plant", "vega-works"), ("Crane lift", "Gantry hoist"),
    ("Crane rebooking", "Hoist change"), ("Startup test", "Energisation test"),
    ("startup technician", "energisation technician"), ("Chiller", "Transformer"),
    ("Asia/Kolkata", "Europe/Lisbon"), ("+05:30", "+00:00"),
]


def test_renamed_project_gives_the_same_reasoning(amber, tmp_path):
    """Rename every unit, person, supplier and activity and move the timezone: the answers follow the data."""
    text = (CUE_DIR / "data" / "projects" / "alpha.json").read_text(encoding="utf-8")
    for old, new in RENAMES:
        text = text.replace(old, new)
    data = json.loads(text)
    data["project"]["id"] = "delta"
    for key in ("sources", "messages"):
        for row in data[key]:
            row["project_id"] = "delta"
    (tmp_path / "delta.json").write_text(json.dumps(data), encoding="utf-8")
    d = amber("alpha")
    d.project_id, d.path = "delta", tmp_path / "delta.json"

    result = d.assess()
    check_sourced(d, result)
    assert ids(result) == ["zk-77-gantry-hoist-arrival", "zk-77-energisation-test-energisation-technician", "qq-5-installation-arrival"]
    top = result["plans"]["zk-77-gantry-hoist-arrival"]
    assert top["action"] == "ask" and top["recipient_id"] == "contact-9"
    assert top["draft"].startswith("Hello Tomas") and "ZK-77" in top["draft"]
    assert top["decision_deadline"] == "2026-12-02T12:00:00+00:00"


def test_no_sample_names_in_the_code():
    """The specialists carry no project, unit, supplier or person names."""
    banned = ["CH-01", "CH-02", "P-02", "AHU", "SWG", "GEN-02", "UPS-B1", "Priya", "Leena", "Omar", "North Plant", "Helix", "Kestrel"]
    for path in (CUE_DIR / "cue").glob("*.py"):
        source = path.read_text(encoding="utf-8")
        assert not [name for name in banned if name in source], path.name
