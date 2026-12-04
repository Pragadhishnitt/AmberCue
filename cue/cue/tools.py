"""The four specialists as callable tools, bound to the published contract schemas."""

from __future__ import annotations

import json
from datetime import datetime
from functools import lru_cache
from typing import Any

from jsonschema import Draft202012Validator

from cue.analysis import analyse, finding_output, forecast_output
from cue.config import PKG_DIR, Settings, get_settings
from cue.errors import CueError, not_found
from cue.evidence import read_evidence
from cue.planner import plan_next_ask
from cue.store import Scope, Snapshot, Store, make_store


@lru_cache
def contract() -> dict[str, dict[str, Any]]:
    bundle = json.loads((PKG_DIR / "contract" / "mcp-tools.v1.json").read_text(encoding="utf-8"))
    return {tool["name"]: tool for tool in bundle["tools"]}


@lru_cache
def _store() -> Store:
    return make_store(get_settings())


def _instant(value: str) -> datetime:
    try:
        moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        moment = None
    if moment is None or moment.tzinfo is None:
        raise CueError(
            "invalid_input",
            "as_of must be an RFC 3339 date-time with an offset.",
            field_errors=[{"field": "as_of", "message": "Expected a date-time with an offset."}],
        )
    return moment


def _forecast(snap: Snapshot, args: dict[str, Any], settings: Settings, _trace: str) -> dict[str, Any]:
    if snap.equipment_by_id(args["equipment_id"]) is None:
        raise not_found()
    as_of = _instant(args["as_of"])
    _, forecasts = analyse(snap, as_of, settings)
    return forecast_output(forecasts[args["equipment_id"]], snap, as_of)


def _rank(snap: Snapshot, args: dict[str, Any], settings: Settings, _trace: str) -> dict[str, Any]:
    equipment_id = args.get("equipment_id")
    if equipment_id is not None and snap.equipment_by_id(equipment_id) is None:
        raise not_found()
    findings, _ = analyse(snap, _instant(args["as_of"]), settings)
    ranked = sorted((f for f in findings if f.open), key=lambda f: f.rank)
    if equipment_id is not None:
        ranked = [f for f in ranked if f.equipment_id == equipment_id]
    return {"findings": [finding_output(f, snap) for f in ranked], "evidence_revision": snap.evidence_revision}


HANDLERS = {
    "read_evidence": read_evidence,
    "forecast_delivery": _forecast,
    "rank_risks": _rank,
    "plan_next_ask": plan_next_ask,
}


def run_tool(name: str, arguments: dict[str, Any], scope: Scope, request_id: str, store: Store | None = None) -> dict[str, Any]:
    """Validate, authorise, run and re-validate one tool call. Raises CueError on a domain failure."""
    tool = contract().get(name)
    if tool is None:
        raise CueError("invalid_input", f"Unknown tool {name!r}.")
    errors = sorted(Draft202012Validator(tool["inputSchema"]).iter_errors(arguments), key=lambda e: list(e.path))
    if errors:
        raise CueError(
            "invalid_input",
            "The tool arguments do not match the input schema.",
            field_errors=[{"field": ".".join(str(p) for p in e.path) or "(arguments)", "message": e.message} for e in errors[:8]],
        )
    if not scope.allows(arguments["project_id"]):
        raise not_found()
    settings = get_settings()
    snapshot = (store or _store()).get(arguments["project_id"])
    output = HANDLERS[name](snapshot, arguments, settings, request_id)
    problem = next(iter(Draft202012Validator(tool["outputSchema"]).iter_errors(output)), None)
    if problem is not None:
        # Never hand a caller a result that breaks the contract.
        raise CueError("internal_error", f"The {name} result failed its output schema: {problem.message}", retryable=False)
    return output
