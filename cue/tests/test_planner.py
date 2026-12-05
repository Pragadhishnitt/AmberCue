"""plan_next_ask and the forecast/ranking edges around it."""

import pytest

from cue.demo import ToolError

TOP = "ch-01-crane-lift-arrival"


def plan(amber, finding_id=TOP):
    revision = amber.state()["project"]["evidence_revision"]
    return amber.call("plan_next_ask", finding_id=finding_id, evidence_revision=revision)


def test_grounded_model_wording_is_used(amber, model):
    a = amber("alpha")
    model.wording = {"draft": 'Hello Priya, could you tell us whether "Friday" for CH-01 means factory dispatch or site arrival?'}
    result = plan(a)
    assert result["draft"] == model.wording["draft"]
    assert "template" not in result["confidence_reason"]


def test_wording_that_adds_a_date_is_replaced_by_the_template(amber, model):
    a = amber("alpha")
    model.wording = {"draft": "Hello Priya, can you confirm CH-01 will arrive on 3 December?"}
    result = plan(a)
    assert "3 December" not in result["draft"]
    assert "rejected" in result["confidence_reason"]


def test_wording_that_names_another_unit_is_replaced(amber, model):
    a = amber("alpha")
    model.wording = {"draft": "Hello Priya, when does CH-09 leave the factory?"}
    result = plan(a)
    assert "CH-09" not in result["draft"] and "CH-01" in result["draft"]


def test_template_is_used_when_the_model_is_down(amber):
    result = plan(amber("alpha"))  # the stand-in model is offline for wording by default
    assert result["action"] == "ask" and result["draft"].startswith("Hello Priya")
    assert "unavailable" in result["confidence_reason"]


def test_action_and_ids_do_not_depend_on_the_model(amber, model):
    a = amber("alpha")
    offline = plan(a)
    model.wording = {"draft": 'Hello Priya, does "Friday" for CH-01 mean dispatch or arrival?'}
    online = plan(a)
    for key in ("id", "action", "recipient_id", "decision_deadline", "source_ids"):
        assert offline[key] == online[key]


def test_stale_revision_is_refused_with_the_current_one(amber):
    a = amber("alpha")
    with pytest.raises(ToolError) as caught:
        a.call("plan_next_ask", finding_id=TOP, evidence_revision=1)
    error = caught.value.error
    assert error["code"] == "evidence_changed" and error["current_evidence_revision"] == 7


def test_unknown_finding_is_not_found(amber):
    with pytest.raises(ToolError) as caught:
        plan(amber("alpha"), "no-such-finding")
    assert caught.value.error["code"] == "not_found"


def test_question_already_sent_at_this_revision_waits(amber):
    a = amber("alpha")
    a.edit(lambda s: s.update(follow_ups=[{"id": "f1", "finding_id": TOP, "status": "sent", "evidence_revision": 7}]))
    assert plan(a)["action"] == "wait"


def test_repeated_asks_without_an_answer_escalate(amber):
    a = amber("alpha")
    history = [{"id": f"f{n}", "finding_id": TOP, "status": "sent", "evidence_revision": n} for n in (5, 6)]
    a.edit(lambda s: s.update(follow_ups=history))
    result = plan(a)
    assert result["action"] == "alert_internal" and result["recipient_id"] is None


def test_no_contact_on_record_goes_to_a_person(amber):
    a = amber("alpha")
    a.edit(lambda s: s["suppliers"][0].update(contacts=[]))
    result = plan(a)
    assert result["action"] == "request_review" and result["recipient_id"] is None and result["draft"] is None
    assert result["review_reason"]


def test_weak_evidence_goes_to_a_person(amber):
    a = amber("alpha")

    def weaken(state):
        state["equipment"][0]["claims"][0]["confidence"] = 0.4

    a.edit(weaken)
    result = plan(a)
    assert result["action"] == "request_review" and "0.40" in result["review_reason"]


def test_claims_made_after_as_of_are_not_used(amber, model):
    from conftest import replay
    from scripts import READINGS

    a = amber("alpha")
    replay(a, model, "alpha-dispatch", READINGS["alpha-dispatch"])  # the reply arrives at 11:00
    before = a.call("forecast_delivery", equipment_id="CH-01", as_of="2026-12-01T09:00:00+05:30")
    after = a.call("forecast_delivery", equipment_id="CH-01", as_of="2026-12-01T12:00:00+05:30")
    assert before["status"] == "insufficient_evidence" and after["status"] == "estimated"
    assert "src-alpha-dispatch" not in before["source_ids"]


def test_passed_target_date_without_receipt_stops_being_a_forecast(amber):
    a = amber("alpha")
    result = a.call("forecast_delivery", equipment_id="P-02", as_of="2026-12-05T09:00:00+05:30")
    assert result["status"] == "insufficient_evidence" and result["earliest"] is None
    assert "has passed" in result["missing_inputs"][0]


def test_rank_can_be_limited_to_one_unit(amber):
    a = amber("alpha")
    result = a.call("rank_risks", as_of="2026-12-01T09:00:00+05:30", equipment_id="P-02")
    assert [f["equipment_id"] for f in result["findings"]] == ["P-02"]


def test_ranking_is_repeatable(amber):
    a = amber("gamma")
    first = a.call("rank_risks", as_of="2027-01-11T08:00:00+04:00")
    assert first == a.call("rank_risks", as_of="2027-01-11T08:00:00+04:00")


@pytest.mark.parametrize("tool, arguments, field", [
    ("forecast_delivery", {"equipment_id": "CH-01", "as_of": "2026-12-01 09:00"}, "as_of"),
    ("rank_risks", {"as_of": "2026-12-01T09:00:00"}, "as_of"),
    ("rank_risks", {}, "(arguments)"),
    ("plan_next_ask", {"finding_id": TOP, "evidence_revision": "7"}, "evidence_revision"),
    ("read_evidence", {"source_ids": []}, "source_ids"),
    ("rank_risks", {"as_of": "2026-12-01T09:00:00+05:30", "extra": 1}, "(arguments)"),
])
def test_bad_arguments_are_refused_with_the_field_named(amber, tool, arguments, field):
    with pytest.raises(ToolError) as caught:
        amber("alpha").call(tool, **arguments)
    error = caught.value.error
    assert error["code"] == "invalid_input"
    assert field in [e["field"] for e in error["field_errors"]]


def test_unknown_unit_and_project_are_not_found(amber):
    a = amber("alpha")
    with pytest.raises(ToolError) as caught:
        a.call("forecast_delivery", equipment_id="CH-99", as_of="2026-12-01T09:00:00+05:30")
    assert caught.value.error["code"] == "not_found"
    a.project_id = "../alpha"
    with pytest.raises(ToolError) as caught:
        a.call("rank_risks", as_of="2026-12-01T09:00:00+05:30")
    assert caught.value.error["code"] == "not_found"


def test_draft_project_contributes_no_facts(amber):
    a = amber("alpha")
    a.edit(lambda s: s["project"].update(status="draft"))
    assert a.call("rank_risks", as_of="2026-12-01T09:00:00+05:30")["findings"] == []


def test_port_arrival_is_not_treated_as_site_arrival(amber):
    a = amber("alpha")
    a.edit(lambda s: s["equipment"][0]["claims"].append({
        "id": "cl-port", "project_id": "alpha", "equipment_id": "CH-01",
        "subject": "Arrival at Port Chennai", "value": "2026-12-03", "qualifier": "targeted",
        "condition": None, "source_ids": ["mail-friday"], "confidence": 0.9, "review_reason": None,
    }))
    fc = a.call("forecast_delivery", equipment_id="CH-01", as_of="2026-12-01T09:00:00+05:30")
    assert fc["status"] == "insufficient_evidence"


def test_conflicting_responsibility_assignments_trigger_review(amber):
    a = amber("alpha")
    a.edit(lambda s: s["equipment"][0]["claims"].append({
        "id": "cl-tech-conflict", "project_id": "alpha", "equipment_id": "CH-01",
        "subject": "Responsible for startup technician", "value": "West MEP", "qualifier": "confirmed",
        "condition": None, "source_ids": ["ofci"], "confidence": 1.0, "review_reason": None,
    }))
    result = plan(a, "ch-01-startup-test-startup-technician")
    assert result["action"] == "request_review"
    assert "Conflicting responsibility" in result["review_reason"]


def test_a_fact_quotes_the_source_that_states_the_value_not_the_unit_heading():
    from types import SimpleNamespace

    from cue.analysis import quote
    from cue.facts import ClaimView

    snap = SimpleNamespace(messages={}, sources={
        "unit": {"kind": "pdf", "page": 2, "excerpt": "AHU-07 / dispatch update"},
        "update": {"kind": "pdf", "page": 2, "excerpt": "Targeting factory dispatch on 9 December, pending the fan test."},
    })

    def claim(value, source_ids):
        return ClaimView({"id": "c1", "subject": "targeted factory dispatch", "value": value, "source_ids": source_ids}, "AHU-07", 0)

    sentence = 'Document page 2: "Targeting factory dispatch on 9 December, pending the fan test."'
    assert quote(claim("9 December, pending the fan test", ["unit", "update"]), snap) == sentence
    # When no source repeats the value word for word, the first source on record is kept.
    assert quote(claim("2026-12-09", ["unit", "update"]), snap) == 'Document page 2: "AHU-07 / dispatch update"'
