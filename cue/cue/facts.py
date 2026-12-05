"""Turn a project's confirmed claims into typed facts the specialists can reason over.

Claims arrive with a free-text `subject`. This module reads each one into a small
fixed vocabulary (site activity, decision deadline, delivery statement,
responsibility, booking) using the subject wording, the value's shape and the
source locator. Nothing here is specific to a project, unit or supplier, and no
model is called: the same rules apply to any snapshot.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from cue.store import Snapshot
from cue.timeutil import When, parse_instant, parse_when

BOOKING_RE = re.compile(r"\b(booking|booked|appointment|reservation)\b")
RESPONSIBILITY_RE = re.compile(
    r"^(?:responsible|responsibility|obligation|obliged)\s+(?:for|to provide)\s+(?:the\s+)?(?P<a>.+)$"
    r"|^(?P<b>.+?)\s+(?:provider|responsibility|owed by)$"
)
RECEIPT_RE = re.compile(r"\b(receipt|received|delivered)\b")
DEADLINE_RE = re.compile(r"\b(deadline|cut-?off|change by|decide by|latest|last|rebook\w*|decision)\b")
DELIVERY_RE = re.compile(r"\b(dispatch\w*|ship\w*|ex-?works|arriv\w*|deliver\w*|eta|transit|factory)\b")
DISPATCH_RE = re.compile(r"\b(dispatch\w*|ship\w*|ex-?works|leav\w*|factory)\b")
ARRIVAL_RE = re.compile(r"\b(arriv\w*|eta|on site|at site|reach\w*)\b")
NON_SITE_HUB_RE = re.compile(r"\b(port|harbou?r|customs|terminal|vessel|airport|depot)\b")
SITE_LOC_RE = re.compile(r"\b(on site|at site|to site|site arrival|at project site|job ?site)\b")
HEDGE_RE = re.compile(r"\b(target\w*|aim\w*|expect\w*|plan\w*|tentative\w*|estimat\w*|provisional\w*|hop\w+|approx\w*|likely)\b")
CONDITION_RE = re.compile(
    r"\b(pending|subject to|provided that|provided|assuming|contingent on|conditional on|dependent on|once)\b[\s,:]*(.+)$",
    re.I,
)
ACTIVITY_SUFFIX_RE = re.compile(r"\s+(starts at|start time|starts|start|time|date|scheduled for)$")
STOPWORDS = {
    "the", "a", "an", "of", "for", "to", "at", "on", "in", "and", "or", "by", "is", "be", "with",
    "time", "date", "start", "starts", "scheduled", "site", "confirmation", "confirmed", "booking",
    "responsible", "latest", "deadline",
}
_SUFFIXES = ("ations", "ation", "ings", "ing", "ers", "er", "ors", "or", "ed", "es", "s")


def normalise(text: str | None) -> str:
    return re.sub(r"\s+", " ", (text or "").replace("_", " ").strip().lower())


def stems(text: str | None) -> set[str]:
    out = set()
    for word in re.findall(r"[a-z0-9]+", normalise(text)):
        if word in STOPWORDS:
            continue
        for suffix in _SUFFIXES:
            if word.endswith(suffix) and len(word) - len(suffix) >= 4:
                word = word[: -len(suffix)]
                break
        out.add(word)
    return out


def slug(text: str, limit: int = 24) -> str:
    return re.sub(r"[^a-z0-9]+", "-", normalise(text)).strip("-")[:limit].strip("-") or "item"


@dataclass
class ClaimView:
    raw: dict[str, Any]
    home_equipment: str | None  # the equipment row this claim is stored under, if any
    order: int
    at: datetime | None = None  # when the statement was made, from its message sources
    csv_rows: set[tuple[str, int]] = field(default_factory=set)
    columns: str = ""
    kind: str = "other"

    @property
    def id(self) -> str:
        return self.raw["id"]

    @property
    def equipment_id(self) -> str | None:
        return self.raw.get("equipment_id")

    @property
    def subject(self) -> str:
        return self.raw.get("subject") or ""

    @property
    def value(self) -> str:
        return str(self.raw.get("value") or "")

    @property
    def source_ids(self) -> list[str]:
        return list(self.raw.get("source_ids") or [])

    @property
    def confidence(self) -> float:
        return float(self.raw.get("confidence", 0.5))

    @property
    def review_reason(self) -> str | None:
        return self.raw.get("review_reason")

    @property
    def sort_key(self) -> tuple[datetime, int]:
        return (self.at or datetime.min.replace(tzinfo=timezone.utc), self.order)


@dataclass
class Activity:
    name: str
    start: datetime
    view: ClaimView
    deadline: datetime | None = None
    deadline_view: ClaimView | None = None


@dataclass
class Delivery:
    milestone: str  # dispatch | arrival | receipt | unspecified
    when: When
    qualifier: str
    condition: str | None
    view: ClaimView


@dataclass
class Responsibility:
    role: str
    party: str
    view: ClaimView
    activity: Activity | None = None


@dataclass
class Booking:
    when: When
    qualifier: str
    view: ClaimView
    text: str  # subject plus quoted source text, used for matching to a responsibility


@dataclass
class EquipmentFacts:
    id: str
    label: str
    activities: list[Activity] = field(default_factory=list)
    deliveries: list[Delivery] = field(default_factory=list)
    responsibilities: list[Responsibility] = field(default_factory=list)
    bookings: list[Booking] = field(default_factory=list)
    held_views: list[ClaimView] = field(default_factory=list)


def excerpt_of(view: ClaimView, snap: Snapshot) -> str:
    """Quoted text of the claim's sources, preferring the full message over a clipped excerpt."""
    parts = []
    for source_id in view.source_ids:
        locator = snap.sources.get(source_id) or {}
        if locator.get("kind") == "message":
            message = snap.messages.get(locator.get("message_id", ""))
            parts.append(message["text"] if message else locator.get("excerpt", ""))
        else:
            parts.append(locator.get("excerpt") or locator.get("note") or "")
    return " ".join(p for p in parts if p)


def _view(raw: dict[str, Any], home: str | None, order: int, snap: Snapshot) -> ClaimView:
    view = ClaimView(raw=raw, home_equipment=home, order=order)
    columns = []
    for source_id in view.source_ids:
        locator = snap.sources.get(source_id) or {}
        if locator.get("kind") == "message":
            message = snap.messages.get(locator.get("message_id", ""))
            if message and (view.at is None or message["created_at"] > view.at):
                view.at = message["created_at"]
        elif locator.get("kind") == "csv":
            view.csv_rows.add((locator.get("document_id", ""), int(locator.get("row", 0))))
            columns.append(locator.get("column", ""))
    view.columns = normalise(" ".join(columns))
    view.kind = _classify(view)
    return view


def _classify(view: ClaimView) -> str:
    subject = normalise(view.subject)
    has_instant = parse_instant(view.value) is not None
    if BOOKING_RE.search(subject):
        return "booking"
    if RESPONSIBILITY_RE.match(subject):
        return "responsibility"
    if RECEIPT_RE.search(subject):
        return "receipt"
    if has_instant and (DEADLINE_RE.search(subject) or DEADLINE_RE.search(view.columns)):
        return "deadline"
    if DELIVERY_RE.search(subject):
        return "delivery"
    if has_instant:
        return "activity"
    return "other"


def _milestone(view: ClaimView) -> str:
    for text in (normalise(view.subject), normalise(view.value)):
        if NON_SITE_HUB_RE.search(text) and not SITE_LOC_RE.search(text):
            return "unspecified"
        dispatch, arrival = bool(DISPATCH_RE.search(text)), bool(ARRIVAL_RE.search(text))
        if dispatch != arrival:
            return "dispatch" if dispatch else "arrival"
        if dispatch and arrival:
            return "unspecified"
    return "unspecified"


def _qualifier(view: ClaimView) -> str:
    stated = view.raw.get("qualifier") or "unknown"
    # A hedge in the wording always wins over a stronger stored qualifier, so a
    # target can never be promoted to a confirmation by a careless label.
    if stated != "completed" and HEDGE_RE.search(normalise(f"{view.subject} {view.value}")):
        return "targeted"
    return stated


def _condition(view: ClaimView) -> str | None:
    if view.raw.get("condition"):
        return str(view.raw["condition"])
    match = CONDITION_RE.search(view.value)
    return f"{match.group(1)} {match.group(2)}".strip(" .") if match else None


def build_facts(snap: Snapshot, as_of: datetime, *, apply_as_of: bool = True) -> dict[str, EquipmentFacts]:
    """Read every claim known by `as_of` into per-equipment facts."""
    views: list[ClaimView] = []
    order = 0
    for equipment in snap.equipment:
        for raw in equipment.get("claims") or []:
            views.append(_view(raw, equipment["id"], order, snap))
            order += 1
    for raw in snap.unassigned_claims:
        views.append(_view(raw, None, order, snap))
        order += 1
    if apply_as_of:
        views = [v for v in views if v.at is None or v.at <= as_of]
    views.sort(key=lambda v: v.sort_key)

    facts = {e["id"]: EquipmentFacts(id=e["id"], label=e.get("label") or e["id"]) for e in snap.equipment}
    deadlines: dict[str, list[ClaimView]] = {}
    loose_bookings: list[Booking] = []

    for view in views:
        target = view.equipment_id if view.equipment_id in facts else None
        reference = view.at or as_of
        if view.kind == "booking":
            booking = Booking(
                when=parse_when(view.value, snap.tz, reference),
                qualifier=_qualifier(view),
                view=view,
                text=f"{view.subject} {excerpt_of(view, snap)}",
            )
            # A booking that names no known unit stays a candidate for the unit it
            # is filed under, or for every unit when it is filed under none.
            home = target or (view.home_equipment if view.home_equipment in facts else None)
            (facts[home].bookings if home else loose_bookings).append(booking)
            continue
        if view.kind == "responsibility":
            match = RESPONSIBILITY_RE.match(normalise(view.subject))
            role = (match.group("a") or match.group("b")).strip()
            home = target or (view.home_equipment if view.home_equipment in facts else None)
            if home is not None:
                facts[home].responsibilities.append(Responsibility(role=role, party=view.value.strip(), view=view))
            continue
        if target is None:
            continue
        ef = facts[target]
        if view.kind == "activity":
            name = ACTIVITY_SUFFIX_RE.sub("", normalise(view.subject))
            name = re.sub(r"^scheduled\s+", "", name) or view.subject
            ef.activities.append(Activity(name=name[:1].upper() + name[1:], start=parse_instant(view.value), view=view))
        elif view.kind == "deadline":
            deadlines.setdefault(target, []).append(view)
        elif view.kind in ("delivery", "receipt"):
            milestone = "receipt" if view.kind == "receipt" else _milestone(view)
            ef.deliveries.append(
                Delivery(milestone, parse_when(view.value, snap.tz, reference), _qualifier(view), _condition(view), view)
            )
        elif view.review_reason:
            ef.held_views.append(view)

    for ef in facts.values():
        ef.activities.sort(key=lambda a: (a.start, a.name))
        ef.bookings.extend(loose_bookings)
        ef.bookings.sort(key=lambda b: b.view.sort_key)
        for view in deadlines.get(ef.id, []):
            activity = _activity_for_deadline(view, ef.activities)
            if activity is not None and (activity.deadline_view is None or view.sort_key > activity.deadline_view.sort_key):
                activity.deadline, activity.deadline_view = parse_instant(view.value), view
        for responsibility in ef.responsibilities:
            role_stems = stems(responsibility.role)
            scored = [(len(role_stems & stems(a.name)), a) for a in ef.activities]
            best = max((s for s, _ in scored), default=0)
            if best > 0:
                responsibility.activity = next(a for s, a in scored if s == best)
    return facts


def _activity_for_deadline(view: ClaimView, activities: list[Activity]) -> Activity | None:
    """Tie a decision deadline to its activity: same schedule row, then shared wording, then next activity."""
    moment = parse_instant(view.value)
    for activity in activities:
        if view.csv_rows & activity.view.csv_rows:
            return activity
    subject_stems = stems(view.subject)
    scored = [(len(subject_stems & stems(a.name)), a) for a in activities]
    best = max((s for s, _ in scored), default=0)
    if best > 0:
        return next(a for s, a in scored if s == best)
    return next((a for a in activities if moment is not None and a.start >= moment), None)
