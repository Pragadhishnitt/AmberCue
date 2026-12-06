"""Deterministic forecasting and risk ranking.

Every number, comparison and deadline here is computed in code from cited
claims. A model never decides whether something is late, which deadline binds,
or whether a blocker is cleared.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

from cue.config import Settings
from cue.facts import Activity, Booking, ClaimView, Delivery, EquipmentFacts, Responsibility, build_facts, slug, stems
from cue.guards import contains
from cue.store import Snapshot
from cue.timeutil import fmt, fmt_day, fmt_when, iso

CANCEL_BOOKING_RE = re.compile(r"\b(cancell?\w*|revoked|voided|withdrawn|unbooked)\b", re.I)

# How much a qualifier supports a statement. These are stated heuristics, not
# calibrated probabilities.
QUALIFIER_WEIGHT = {"completed": 1.0, "confirmed": 0.97, "reported": 0.85, "targeted": 0.75, "unknown": 0.5}
FIRM = ("confirmed", "completed")


def _unique(items) -> list[str]:
    seen, out = set(), []
    for item in items:
        if item and item not in seen:
            seen.add(item)
            out.append(item)
    return out


def _round(value: float) -> float:
    return round(max(0.0, min(1.0, value)), 2)


def quote(view: ClaimView, snap: Snapshot) -> str:
    """One line that shows a claim the way its source states it."""
    # A claim can also cite the heading that names its unit. Quote the source that
    # states the value, and fall back to the first source on record.
    locators = [snap.sources.get(source_id) or {} for source_id in view.source_ids]
    locators.sort(key=lambda loc: not contains(loc.get("excerpt") or loc.get("note"), view.value))
    for locator in locators:
        kind = locator.get("kind")
        if kind == "message":
            message = snap.messages.get(locator.get("message_id", "")) or {}
            who = {"supplier": "Supplier wrote", "user": "Project team wrote"}.get(message.get("role"), "Message says")
            return f'{who}: "{locator.get("excerpt", "")}"'
        if kind == "pdf":
            return f'Document page {locator.get("page")}: "{locator.get("excerpt", "")}"'
        if kind == "manual":
            return f'Manual correction: "{locator.get("note", "")}"'
    return f"{view.subject}: {view.value}"


@dataclass
class Recipient:
    contact: dict[str, Any] | None
    supplier: dict[str, Any] | None
    problem: str | None = None
    note: str | None = None

    @property
    def source_ids(self) -> list[str]:
        return list((self.supplier or {}).get("source_ids") or [])


def _pick_contact(supplier: dict[str, Any]) -> Recipient:
    contacts = supplier.get("contacts") or []
    if not contacts:
        return Recipient(None, supplier, f"{supplier.get('name', 'The supplier')} has no contact on record.")
    note = None if len(contacts) == 1 else f"{supplier.get('name')} has {len(contacts)} contacts; the first on record was used."
    return Recipient(contacts[0], supplier, note=note)


def recipient_for_equipment(snap: Snapshot, equipment_id: str) -> Recipient:
    supplier_ids = _unique(o.get("supplier_id") for o in snap.orders if equipment_id in (o.get("equipment_ids") or []))
    suppliers = [s for s in snap.suppliers if s["id"] in supplier_ids]
    if not suppliers:
        return Recipient(None, None, f"No order links {equipment_id} to a supplier.")
    if len(suppliers) > 1:
        return Recipient(None, None, f"{equipment_id} appears on orders from more than one supplier.")
    return _pick_contact(suppliers[0])


def recipient_for_party(snap: Snapshot, party: str) -> Recipient:
    wanted = party.strip().lower()
    suppliers = [s for s in snap.suppliers if s.get("name", "").strip().lower() == wanted or s["id"].lower() == wanted]
    if len(suppliers) != 1:
        return Recipient(None, None, f'"{party}" is not a supplier with a contact on record.')
    return _pick_contact(suppliers[0])


# ---------------------------------------------------------------- forecast


@dataclass
class ForecastState:
    equipment_id: str
    status: str
    earliest: datetime | None = None
    latest: datetime | None = None
    lower_bound: datetime | None = None  # arrival cannot be earlier than this
    basis: Delivery | None = None
    assumptions: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    views: list[ClaimView] = field(default_factory=list)
    confidence: float = 0.9
    review_reason: str | None = None
    overdue: bool = False  # a stated arrival date has passed with no receipt

    @property
    def firm(self) -> bool:
        return self.basis is not None and self.basis.qualifier in FIRM and not self.basis.condition


def forecast_equipment(ef: EquipmentFacts, snap: Snapshot, as_of: datetime) -> ForecastState:
    state = _forecast_from_usable(ef, snap, as_of)
    held = [d.view for d in ef.deliveries if d.view.review_reason] + list(ef.held_views)
    held.sort(key=lambda v: v.sort_key)
    if held and (state.basis is None or held[-1].sort_key > state.basis.view.sort_key):
        # A newer statement exists but is held for review. It is not used for the
        # dates; it is cited and the forecast says a person has to look.
        latest = held[-1]
        state.review_reason = state.review_reason or (
            f"A newer statement about {ef.id} was not used because it needs review: {latest.review_reason}"
        )
        if latest not in state.views:
            state.views.append(latest)
    return state


def _forecast_from_usable(ef: EquipmentFacts, snap: Snapshot, as_of: datetime) -> ForecastState:
    tz = snap.tz
    mine = [d for d in ef.deliveries if not d.view.review_reason]
    state = ForecastState(equipment_id=ef.id, status="insufficient_evidence")

    receipts = [d for d in mine if d.milestone == "receipt" and d.qualifier in FIRM + ("reported",) and not d.condition]
    if receipts:
        receipt = receipts[-1]
        state.status, state.basis, state.views = "delivered", receipt, [receipt.view]
        if receipt.when.kind == "instant":
            state.earliest = state.latest = receipt.when.start
        state.assumptions = [quote(receipt.view, snap)]
        state.confidence = _round(receipt.view.confidence * QUALIFIER_WEIGHT.get(receipt.qualifier, 0.85))
        return state

    partial_receipts = [d for d in mine if d.milestone == "receipt" and d.condition]
    if partial_receipts:
        latest_partial = partial_receipts[-1]
        state.views.append(latest_partial.view)
        state.assumptions.append(quote(latest_partial.view, snap))
        state.missing.append(f"Complete delivery confirmation resolving: {latest_partial.condition}")
        state.confidence = _round(latest_partial.view.confidence * 0.75)

    arrival = next((d for d in reversed(mine) if d.milestone == "arrival"), None)
    dispatch = next((d for d in reversed(mine) if d.milestone == "dispatch"), None)
    vague = next((d for d in reversed(mine) if d.milestone == "unspecified"), None)
    # A vague statement stops mattering once a later one says which milestone it meant.
    specific = [d for d in (arrival, dispatch) if d is not None]
    if vague is not None and any(d.view.sort_key > vague.view.sort_key for d in specific):
        vague = None

    if state.missing and not arrival and not dispatch and not vague:
        return state
    if dispatch is not None:
        state.views.append(dispatch.view)
        if dispatch.when.resolved:
            state.lower_bound = dispatch.when.start
            state.assumptions.append(
                f"Arrival cannot be earlier than factory dispatch, {dispatch.qualifier} for {fmt_when(dispatch.when, tz)}."
            )
        if dispatch.condition:
            state.assumptions.append(f"Dispatch is conditional: {dispatch.condition}.")

    if arrival is not None:
        state.views.insert(0, arrival.view)
        state.basis = arrival
        if not arrival.when.resolved:
            state.missing = [f'A calendar date for the arrival stated as "{arrival.when.text}"']
            state.confidence = _round(arrival.view.confidence)
            return state
        if arrival.when.end < as_of:
            state.overdue = True
            state.missing = [f"A site receipt or a new arrival date, because the {arrival.qualifier} arrival of {fmt_when(arrival.when, tz)} has passed"]
            state.confidence = _round(arrival.view.confidence)
            return state
        state.status = "estimated"
        state.earliest, state.latest = arrival.when.start, arrival.when.end
        state.lower_bound = max(filter(None, [state.lower_bound, state.earliest]))
        state.assumptions.insert(0, f"Supplier states site arrival as {arrival.qualifier} for {fmt_when(arrival.when, tz)}.")
        if arrival.when.note:
            state.assumptions.append(f"Date reading: {arrival.when.note}.")
        confidence = arrival.view.confidence * QUALIFIER_WEIGHT.get(arrival.qualifier, 0.5)
        if arrival.qualifier not in FIRM:
            # Honest upper bound: if this supplier date has already moved, allow for
            # one more slip of the largest size seen. Both statements are cited.
            history = [d for d in mine if d.milestone == "arrival" and d.when.resolved]
            slips = [(b.when.start - a.when.start, a) for a, b in zip(history, history[1:]) if b.when.start > a.when.start]
            if slips:
                slip = max(s for s, _ in slips)
                state.latest = arrival.when.end + slip
                state.views += [a.view for _, a in slips if a.view not in state.views]
                state.assumptions.append(
                    f"The arrival date has already moved {len(slips)} time(s), by up to {_span(slip)}. "
                    "The upper bound allows for one more slip of that size."
                )
            else:
                state.assumptions.append("The window is the supplier's stated target. No evidence bounds a later arrival.")
            state.missing.append("Confirmed arrival time")
        conditions = _unique(d.condition for d in (arrival, dispatch) if d is not None)
        if conditions:
            confidence *= 0.85
            state.missing.append(f"Confirmation that the condition is cleared: {'; '.join(conditions)}")
        if arrival.when.kind == "weekday":
            confidence *= 0.9
        if dispatch is not None and dispatch.when.resolved and dispatch.when.start > arrival.when.end:
            state.review_reason = "The stated arrival is earlier than the stated factory dispatch."
            confidence *= 0.5
        state.confidence = _round(confidence)
        return state

    if state.missing and not arrival and not dispatch and not vague:
        return state
    if dispatch is not None:
        state.basis = dispatch
        state.missing = ["Transit time from factory dispatch to site, or a site arrival date"]
        state.confidence = _round(dispatch.view.confidence)
        return state
    if vague is not None:
        state.basis, state.views = vague, [vague.view]
        state.missing = [f'Whether "{vague.when.text}" means factory dispatch or site arrival']
        state.confidence = _round(vague.view.confidence)
        return state
    state.missing = ["Any supplier statement of dispatch or arrival"]
    state.assumptions = ["No dispatch or arrival statement is on record for this unit; the cited records are what was checked."]
    return state


def forecast_output(state: ForecastState, snap: Snapshot, as_of: datetime) -> dict[str, Any]:
    tz = snap.tz
    source_ids = _unique(s for v in state.views for s in v.source_ids)
    if not source_ids:
        # No delivery statement exists. Cite the records that were checked: the
        # order lines that put this unit in the project, else the unit's own claims.
        unit = snap.equipment_by_id(state.equipment_id) or {}
        source_ids = _unique(
            s for o in snap.orders if state.equipment_id in (o.get("equipment_ids") or []) for s in o.get("source_ids") or []
        ) or _unique(s for c in unit.get("claims") or [] for s in c.get("source_ids") or [])
    return {
        "project_id": snap.project_id,
        "equipment_id": state.equipment_id,
        "as_of": iso(as_of, tz),
        "evidence_revision": snap.evidence_revision,
        "status": state.status,
        "earliest": iso(state.earliest, tz) if state.earliest else None,
        "latest": iso(state.latest, tz) if state.latest else None,
        "assumptions": state.assumptions,
        "missing_inputs": state.missing,
        "source_ids": source_ids,
        "confidence": state.confidence,
        "review_reason": state.review_reason,
    }


# ---------------------------------------------------------------- findings


@dataclass
class FindingState:
    id: str
    kind: str  # arrival | obligation
    state: str
    equipment_id: str
    equipment_label: str
    activity: Activity | None
    open: bool
    tier: int  # 0 needs a decision or an answer, 1 watch only
    deadline: datetime | None
    decision_open: bool
    facts: list[str]
    missing: list[str]
    reason: str
    views: list[ClaimView]
    recipient: Recipient
    confidence: float
    review_reason: str | None = None
    need: str | None = None  # the one fact a question should ask for
    evidence_views: list[ClaimView] = field(default_factory=list)  # what satisfies a cleared blocker
    responsibility: Responsibility | None = None
    forecast: ForecastState | None = None
    rank: int | None = None

    @property
    def source_ids(self) -> list[str]:
        return _unique([s for v in self.views for s in v.source_ids] + self.recipient.source_ids)


def _finding_id(*parts: str) -> str:
    joined = "-".join(slug(p) for p in parts if p)
    if len(joined) <= 60:
        return joined
    return joined[:51].rstrip("-") + "-" + hashlib.sha1(joined.encode()).hexdigest()[:8]


def _activity_lines(activity: Activity, tz) -> tuple[list[str], list[ClaimView]]:
    lines = [f"{activity.name} is scheduled for {fmt(activity.start, tz)}."]
    views = [activity.view]
    if activity.deadline is not None:
        lines.append(f"The plan for {activity.name.lower()} can be changed until {fmt(activity.deadline, tz)}.")
        views.append(activity.deadline_view)
    else:
        lines.append(f"No change-by time is recorded for {activity.name.lower()}; the activity start is used as the deadline.")
    return lines, views


def _arrival_finding(ef, activity, binding, fc, snap, as_of, settings) -> FindingState:
    tz = snap.tz
    start = activity.start
    lines, views = _activity_lines(activity, tz)
    facts = [quote(v, snap) for v in fc.views] + lines
    deadline = activity.deadline or start
    decision_open = as_of <= deadline
    recipient = recipient_for_equipment(snap, ef.id)
    finding = FindingState(
        id=_finding_id(ef.id, activity.name, "arrival"),
        kind="arrival", state="", equipment_id=ef.id, equipment_label=ef.label, activity=activity,
        open=False, tier=0, deadline=deadline, decision_open=decision_open,
        facts=facts, missing=[], reason="", views=fc.views + views, recipient=recipient,
        confidence=_round(min([v.confidence for v in fc.views + views] or [0.9])),
        forecast=fc, review_reason=fc.review_reason,
    )
    by = f"by {fmt(deadline, tz)}"
    name = activity.name.lower()

    if fc.status == "delivered":
        finding.state, finding.evidence_views = "delivered", fc.views
        finding.reason = f"{ef.id} has been received on site, so arrival no longer blocks the {name}."
        return finding
    if start < as_of:
        finding.state = "expired"
        finding.reason = f"The {name} time has passed without evidence that {ef.id} arrived."
        return finding
    if not binding:
        finding.state = "later_activity"
        finding.reason = f"Arrival of {ef.id} is tracked against an earlier activity."
        return finding

    finding.open = True
    late_from = None
    if fc.status == "estimated" and fc.earliest > start:
        late_from = f"its {fc.basis.qualifier} site arrival of {fmt_when(fc.basis.when, tz)}"
    elif fc.status != "estimated" and fc.lower_bound is not None and fc.lower_bound > start:
        late_from = f"its {fc.basis.qualifier} factory dispatch of {fmt_when(fc.basis.when, tz)}"
    if late_from:
        finding.state = "late"
        finding.reason = (
            f"{ef.id} cannot make the {name} on {fmt(start, tz)}: {late_from} is later. "
            + (f"The plan can still be changed {by}." if decision_open else "The last time to change the plan has passed.")
        )
        return finding

    if fc.status == "estimated":
        if fc.latest <= start:
            slack = start - fc.latest
            if fc.firm:
                finding.open, finding.state = False, "covered"
                finding.reason = f"{ef.id} has a confirmed arrival before the {name}."
                return finding
            what = f"{fc.basis.qualifier} for {fmt_when(fc.basis.when, tz)}"
            if slack < timedelta(hours=settings.min_slack_hours):
                finding.state = "thin"
                finding.missing = list(fc.missing)
                finding.need = f"Confirmation that {ef.id} will arrive on site by {fmt_when(fc.basis.when, tz)}" + (
                    f", including whether this still holds: {fc.basis.condition}" if fc.basis.condition else ""
                )
                finding.reason = (
                    f"Arrival of {ef.id} is only {what}, {_span(slack)} before the {name}. "
                    f"A slip would miss it, and the plan must be settled {by}."
                )
                return finding
            finding.state, finding.tier = "watch", 1
            finding.missing = list(fc.missing)
            finding.reason = f"Arrival of {ef.id} is {what}, not confirmed, but leaves {_span(slack)} before the {name}."
            return finding
        finding.state = "same_day"
        finding.missing = [f"Arrival time on {fmt_day(fc.earliest, tz)} relative to the {name} at {fmt(start, tz)}"]
        finding.need = f"What time {ef.id} will arrive on site on {fmt_day(fc.earliest, tz)}"
        finding.reason = f"{ef.id} is due the same day as the {name}; the arrival time decides whether it is there in time."
        return finding

    finding.state = "overdue" if fc.overdue else "unknown"
    finding.missing = list(fc.missing)
    finding.need = fc.missing[0] if fc.missing else f"When {ef.id} will arrive on site"
    lead = (
        f"The {fc.basis.qualifier} arrival of {ef.id} on {fmt_when(fc.basis.when, tz)} has passed with no site receipt, "
        f"so nothing establishes that it will be there for the {name} on {fmt(start, tz)}. "
        if fc.overdue
        else f"Nothing yet establishes that {ef.id} arrives before the {name} on {fmt(start, tz)}. "
    )
    finding.reason = (
        lead
        + (f"The plan must be settled {by}." if decision_open else "The last time to change the plan has passed.")
    )
    return finding


def _span(delta: timedelta) -> str:
    hours = delta.total_seconds() / 3600
    return f"{hours:.0f} hours" if hours < 48 else f"{delta.days} days"


def _obligation_finding(ef, responsibility: Responsibility, snap, as_of) -> FindingState:
    tz = snap.tz
    activity = responsibility.activity
    role = responsibility.role
    wanted = stems(role) | (stems(activity.name) if activity else set())
    candidates: list[Booking] = [b for b in ef.bookings if wanted & stems(b.text)]
    views = [responsibility.view]
    facts = [f"{responsibility.party} is responsible for the {role}. " + quote(responsibility.view, snap)]
    deadline = None
    if activity is not None:
        lines, activity_views = _activity_lines(activity, tz)
        facts += lines
        views += activity_views
        deadline = activity.deadline or activity.start
    target = f" for the {activity.name.lower()} on {fmt(activity.start, tz)}" if activity else ""
    finding = FindingState(
        id=_finding_id(ef.id, activity.name if activity else "general", role),
        kind="obligation", state="unbooked", equipment_id=ef.id, equipment_label=ef.label, activity=activity,
        open=True, tier=0, deadline=deadline, decision_open=deadline is None or as_of <= deadline,
        facts=facts, missing=[], reason="", views=views,
        recipient=recipient_for_party(snap, responsibility.party),
        confidence=_round(min(v.confidence for v in views)), responsibility=responsibility,
    )
    latest = candidates[-1] if candidates else None
    if latest is not None:
        finding.views = views + [latest.view]
        finding.facts.append(quote(latest.view, snap))
        finding.confidence = _round(min(finding.confidence, latest.view.confidence))

    if latest is None:
        finding.missing = [f"{role.capitalize()} booking that names {ef.id}{target}"]
        finding.need = f"A confirmed {role} booking for {ef.id}{target}, with the booking reference and time"
        finding.reason = f"{responsibility.party} owes the {role} for {ef.id}, and no booking has been evidenced."
    elif latest.view.equipment_id != ef.id or latest.view.review_reason:
        finding.state = "mismatch"
        finding.review_reason = latest.view.review_reason or f"The latest booking does not name {ef.id}."
        finding.missing = [f"{role.capitalize()} booking that names {ef.id}{target}"]
        finding.need = f"the {role} booking that names {ef.id}{target}; the booking received does not match this unit"
        finding.reason = f"A booking was received, but it cannot clear {ef.id}: {finding.review_reason}"
    elif CANCEL_BOOKING_RE.search(latest.text) and latest.qualifier not in FIRM:
        finding.state = "unbooked"
        finding.missing = [f"Replacement {role} booking for {ef.id}{target}"]
        finding.need = f"A replacement confirmed {role} booking for {ef.id}{target}"
        finding.reason = f"The earlier {role} booking for {ef.id} was cancelled or revoked, leaving no active booking."
    elif latest.qualifier not in FIRM:
        finding.state = "unconfirmed"
        finding.missing = [f"Confirmation of the {role} booking for {ef.id}{target}"]
        finding.need = f"Confirmation of the {role} booking for {ef.id}{target}"
        finding.reason = f"The {role} booking for {ef.id} is {latest.qualifier}, not confirmed."
    elif activity is not None and not latest.when.resolved:
        finding.state = "time_missing"
        finding.missing = [f"Date and time of the {role} booking for {ef.id}"]
        finding.need = f"The date and time of the {role} booking for {ef.id}{target}"
        finding.reason = f"The {role} booking for {ef.id} does not state when it is for."
    elif activity is not None and latest.when.kind != "instant" and latest.when.start <= activity.start <= latest.when.end:
        finding.state = "time_missing"
        finding.missing = [f"Time of day of the {role} booking for {ef.id}"]
        finding.need = f"The time of the {role} booking for {ef.id}{target}"
        finding.reason = f"The {role} booking for {ef.id} gives the day but not the time."
    elif activity is not None and latest.when.start != activity.start:
        finding.state = "time_mismatch"
        finding.review_reason = (
            f"The booking is for {fmt_when(latest.when, tz)}, but the {activity.name.lower()} is at {fmt(activity.start, tz)}."
        )
        finding.missing = [f"{role.capitalize()} booking for {ef.id} at the scheduled time"]
        finding.reason = f"A {role} booking names {ef.id} but not the scheduled time. {finding.review_reason}"
    else:
        finding.open, finding.state = False, "booked"
        finding.evidence_views = [latest.view]
        finding.reason = f"The {role} booking names {ef.id}" + (" and matches the scheduled time." if activity else ".")

    if finding.open and activity is not None and activity.start < as_of:
        finding.open, finding.state = False, "expired"
        finding.reason = f"The {activity.name.lower()} time has passed without a matching {role} booking."
    return finding


def _group_responsibilities(responsibilities: list[Responsibility]) -> list[tuple[list[Responsibility], list[str]]]:
    """Group responsibilities by role/activity (matching overlapping role stems) and detect conflicts."""
    groups: list[list[Responsibility]] = []
    for resp in responsibilities:
        r_stems = stems(resp.role)
        act_name = resp.activity.name.lower() if resp.activity else ""
        matched = next(
            (
                g for g in groups
                if (g[0].activity.name.lower() if g[0].activity else "") == act_name
                and (r_stems & stems(g[0].role) or resp.role.strip().lower() == g[0].role.strip().lower())
            ),
            None,
        )
        if matched is not None:
            matched.append(resp)
        else:
            groups.append([resp])
    return [(g, _unique(r.party for r in g)) for g in groups]


def analyse(snap: Snapshot, as_of: datetime, settings: Settings) -> tuple[list[FindingState], dict[str, ForecastState]]:
    """All findings (open and settled) plus one forecast per unit. Open findings carry a rank."""
    facts = build_facts(snap, as_of, apply_as_of=settings.as_of_filter)
    findings: list[FindingState] = []
    forecasts: dict[str, ForecastState] = {}
    for ef in facts.values():
        fc = forecasts[ef.id] = forecast_equipment(ef, snap, as_of)
        binding = next((a for a in ef.activities if a.start >= as_of), None)
        for activity in ef.activities:
            findings.append(_arrival_finding(ef, activity, activity is binding, fc, snap, as_of, settings))
        for group, parties in _group_responsibilities(ef.responsibilities):
            finding = _obligation_finding(ef, group[-1], snap, as_of)
            if len(parties) > 1 and finding.open:
                finding.state = "conflict"
                finding.views = [r.view for r in group] + [v for v in finding.views if v not in [r.view for r in group]]
                finding.review_reason = (
                    f"Conflicting responsibility assignments for {group[-1].role} ({' vs '.join(parties)}); "
                    "a person must confirm which governs."
                )
                finding.reason = finding.review_reason
            findings.append(finding)

    far = datetime.max.replace(tzinfo=as_of.tzinfo)
    ranked = sorted((f for f in findings if f.open), key=lambda f: (f.tier, f.deadline or far, f.id))
    for position, finding in enumerate(ranked, start=1):
        finding.rank = position
    return findings, forecasts


def finding_output(finding: FindingState, snap: Snapshot) -> dict[str, Any]:
    return {
        "id": finding.id,
        "project_id": snap.project_id,
        "equipment_id": finding.equipment_id,
        "activity": finding.activity.name if finding.activity else "",
        "decision_deadline": iso(finding.deadline, snap.tz) if finding.deadline else None,
        "facts": finding.facts,
        "missing": finding.missing,
        "reason": finding.reason,
        "rank": finding.rank or 1,
        "source_ids": finding.source_ids,
        "evidence_revision": snap.evidence_revision,
        "confidence": finding.confidence,
        "review_reason": finding.review_reason,
    }
