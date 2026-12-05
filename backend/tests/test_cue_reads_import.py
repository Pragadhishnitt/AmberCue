"""Contract check with the Cue package next door: what a confirmed import publishes
must lead Cue to the same conclusions as its own reference snapshot of Project Beta.

Cue is called in-process through `run_tool`, which validates every result against
the published MCP output schemas, with a store that reads the same columns Cue's
PostgresStore selects. Skipped when the Cue package or its dependencies are absent.
"""

from __future__ import annotations

import sys
from datetime import timezone

import pytest
from sqlalchemy import select

from _helpers import BETA_CSV, BETA_PDF, CUE_BETA, REPO, load_json
from app.models import Equipment, EvidenceSource, Order, Project, Supplier
from test_import_api import with_gate_explained

sys.path.insert(0, str(REPO / "cue"))
cue_tools = pytest.importorskip("cue.tools")
from cue.config import get_settings as cue_settings  # noqa: E402
from cue.store import FileStore, Scope, Snapshot  # noqa: E402

BETA_FILES = [(BETA_PDF.name, BETA_PDF.read_bytes()), (BETA_CSV.name, BETA_CSV.read_bytes())]


class PublishedStore:
    """Amber's published tables, read the way Cue's PostgresStore reads them."""

    def __init__(self, ctx) -> None:
        self.ctx = ctx

    def get(self, project_id: str) -> Snapshot:
        with self.ctx.db() as db:
            project = db.get(Project, project_id)
            draft = project.status == "draft"
            rows = lambda model: [] if draft else list(db.scalars(select(model).where(model.project_id == project_id).order_by(model.id)))  # noqa: E731
            return Snapshot(
                project_id=project.id, name=project.name, timezone=project.timezone, status=project.status,
                evidence_revision=project.evidence_revision, as_of=project.as_of.replace(tzinfo=timezone.utc),
                sources={s.id: s.locator for s in rows(EvidenceSource)},
                suppliers=[{"id": s.id, "name": s.name, "contacts": s.contacts, "source_ids": s.source_ids} for s in rows(Supplier)],
                orders=[{"id": o.id, "supplier_id": o.supplier_id, "equipment_ids": o.equipment_ids, "source_ids": o.source_ids} for o in rows(Order)],
                equipment=[{"id": e.id, "label": e.label, "order_ids": e.order_ids, "claims": e.claims} for e in rows(Equipment)],
                messages={},
            )

    def resolve_token(self, token: str):  # pragma: no cover - not used in-process
        return None


def call(store, tool: str, project_id: str, **arguments) -> dict:
    return cue_tools.run_tool(tool, {"project_id": project_id, **arguments}, Scope(None), "req-test", store=store)


def shape(finding: dict) -> tuple:
    return (
        finding["equipment_id"], finding["activity"], finding["decision_deadline"], finding["rank"],
        tuple(sorted(finding["missing"])), len(finding["facts"]), finding["review_reason"] is None,
    )


@pytest.fixture()
def reference():
    as_of = load_json(CUE_BETA)["project"]["as_of"]
    return FileStore(cue_settings()), as_of


def test_cue_reaches_the_reference_conclusions_from_a_confirmed_import(ctx, reference):
    reference_store, as_of = reference
    draft = ctx.ready_draft(BETA_FILES)
    v2 = ctx.save(with_gate_explained(draft)).json()
    assert ctx.confirm(draft["id"], v2["version"]).status_code == 202
    mine = PublishedStore(ctx)

    ours = call(mine, "rank_risks", ctx.project_id, as_of=as_of)
    theirs = call(reference_store, "rank_risks", "beta", as_of=as_of)
    assert ours["findings"], "Cue should find the AHU-07 roof-lift risk"
    assert [shape(f) for f in ours["findings"]] == [shape(f) for f in theirs["findings"]]
    assert [f["reason"] for f in ours["findings"]] == [f["reason"] for f in theirs["findings"]]

    forecast = call(mine, "forecast_delivery", ctx.project_id, equipment_id="AHU-07", as_of=as_of)
    ref_forecast = call(reference_store, "forecast_delivery", "beta", equipment_id="AHU-07", as_of=as_of)
    for key in ("status", "earliest", "latest", "assumptions", "missing_inputs", "confidence", "review_reason"):
        assert forecast[key] == ref_forecast[key], key
    assert len(forecast["source_ids"]) == len(ref_forecast["source_ids"])

    plan = call(mine, "plan_next_ask", ctx.project_id, finding_id=ours["findings"][0]["id"], evidence_revision=ours["evidence_revision"])
    ref_plan = call(reference_store, "plan_next_ask", "beta", finding_id=theirs["findings"][0]["id"], evidence_revision=theirs["evidence_revision"])
    assert plan["action"] == ref_plan["action"]
    assert (plan["recipient_id"] is None) == (ref_plan["recipient_id"] is None)


def test_cue_sees_nothing_before_confirmation(ctx, reference):
    _, as_of = reference
    ctx.ready_draft(BETA_FILES)
    assert call(PublishedStore(ctx), "rank_risks", ctx.project_id, as_of=as_of)["findings"] == []


def test_unresolved_gate_never_becomes_a_deadline_or_activity_in_cue(ctx, reference):
    _, as_of = reference
    draft = ctx.ready_draft(BETA_FILES)
    assert ctx.confirm(draft["id"], 1).status_code == 202  # confirmed with the Gate question still open
    findings = call(PublishedStore(ctx), "rank_risks", ctx.project_id, as_of=as_of)["findings"]
    assert all(f["decision_deadline"] != "2026-12-10T12:00:00+05:30" for f in findings)
    assert all("gate" not in f["activity"].lower() and "unmapped" not in f["activity"].lower() for f in findings)
