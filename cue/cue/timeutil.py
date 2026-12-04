"""Deterministic date handling. No model is involved in any arithmetic here."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone, tzinfo

MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}
WEEKDAYS = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}
# Fixed-offset abbreviations seen in project correspondence. Anything else falls
# back to the project timezone.
TZ_ABBREVIATIONS = {
    "IST": 330, "UTC": 0, "GMT": 0, "GST": 240, "SGT": 480, "CET": 60, "CEST": 120,
    "EST": -300, "EDT": -240, "CST": -360, "CDT": -300, "PST": -480, "PDT": -420,
}

_MONTH = r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
_WEEKDAY = r"(mon(?:day)?|tue(?:s(?:day)?)?|wed(?:nesday)?|thu(?:r(?:s(?:day)?)?)?|fri(?:day)?|sat(?:urday)?|sun(?:day)?)"
ISO_INSTANT_RE = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2})?(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})")
ISO_DATE_RE = re.compile(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?![\dT])")
DAY_MONTH_RE = re.compile(rf"(?<![\d:])(\d{{1,2}})(?:st|nd|rd|th)?\s+(?:of\s+)?{_MONTH}\b(?:,?\s+(\d{{4}}))?", re.I)
MONTH_DAY_RE = re.compile(rf"\b{_MONTH}\s+(\d{{1,2}})(?:st|nd|rd|th)?\b(?!\s*[:.]\d)(?:,?\s+(\d{{4}}))?", re.I)
WEEKDAY_RE = re.compile(rf"\b{_WEEKDAY}\b", re.I)
TIME_RE = re.compile(r"(?<![\d-])(\d{1,2})[:.](\d{2})(?!\d)\s*(a\.?m\.?|p\.?m\.?)?|(?<![\d-])(\d{1,2})\s*(a\.?m\.?|p\.?m\.?)(?![a-z])", re.I)
NOON_RE = re.compile(r"\b(noon|midday|midnight)\b", re.I)
TZ_RE = re.compile(r"\b(" + "|".join(TZ_ABBREVIATIONS) + r")\b")


@dataclass(frozen=True)
class When:
    """A resolved time expression. `kind` is instant, date, weekday or none."""

    kind: str
    text: str
    start: datetime | None = None
    end: datetime | None = None
    note: str | None = None

    @property
    def resolved(self) -> bool:
        return self.start is not None


def parse_instant(text: str | None) -> datetime | None:
    if not text:
        return None
    match = ISO_INSTANT_RE.search(text)
    if not match:
        return None
    raw = match.group(0).replace(" ", "T").replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(raw)
    except ValueError:
        return None


def day_bounds(day: date, tz: tzinfo) -> tuple[datetime, datetime]:
    return datetime.combine(day, time(0, 0), tz), datetime.combine(day, time(23, 59, 59), tz)


def _clock(text: str) -> time | None:
    noon = NOON_RE.search(text)
    match = TIME_RE.search(text)
    if match:
        hour = int(match.group(1) or match.group(4))
        minute = int(match.group(2) or 0)
        meridiem = (match.group(3) or match.group(5) or "").lower().replace(".", "")
        if meridiem == "pm" and hour < 12:
            hour += 12
        if meridiem == "am" and hour == 12:
            hour = 0
        if hour < 24 and minute < 60:
            return time(hour, minute)
    if noon:
        return time(0, 0) if noon.group(1).lower() == "midnight" else time(12, 0)
    return None


def _zone(text: str, tz: tzinfo) -> tzinfo:
    match = TZ_RE.search(text)
    return timezone(timedelta(minutes=TZ_ABBREVIATIONS[match.group(1)])) if match else tz


def _safe_date(year: int, month: int, day: int) -> date | None:
    try:
        return date(year, month, day)
    except ValueError:
        return None


def parse_when(text: str | None, tz: tzinfo, reference: datetime) -> When:
    """Resolve a time expression against the project timezone and a reference instant.

    The reference is the time the statement was made (a message timestamp) or the
    project clock. It supplies a missing year and anchors a bare weekday.
    """
    text = (text or "").strip()
    if not text:
        return When("none", text)
    instant = parse_instant(text)
    if instant is not None:
        return When("instant", text, instant, instant)

    ref_day = reference.astimezone(tz).date()
    weekday_match = WEEKDAY_RE.search(text)
    weekday = WEEKDAYS[weekday_match.group(1)[:3].lower()] if weekday_match else None

    day: date | None = None
    rest = text
    note = None
    iso = ISO_DATE_RE.search(text)
    if iso:
        day = _safe_date(int(iso.group(1)), int(iso.group(2)), int(iso.group(3)))
        rest = text[iso.end():]
    else:
        dm, md = DAY_MONTH_RE.search(text), MONTH_DAY_RE.search(text)
        match = dm if dm and (not md or dm.start() <= md.start()) else md
        if match:
            if match is dm:
                day_no, month, year = int(match.group(1)), MONTHS[match.group(2)[:3].lower()], match.group(3)
            else:
                month, day_no, year = MONTHS[match.group(1)[:3].lower()], int(match.group(2)), match.group(3)
            rest = text[match.end():]
            if year:
                day = _safe_date(int(year), month, day_no)
            else:
                # Nearest occurrence to the statement. A stated weekday never moves the
                # year: a mismatch is reported instead, so a typo cannot shift a date.
                options = [d for d in (_safe_date(ref_day.year + k, month, day_no) for k in (-1, 0, 1)) if d]
                day = min(options, key=lambda d: abs((d - ref_day).days)) if options else None
                note = "year taken from the date of the statement"
    if day is not None:
        if weekday is not None and day.weekday() != weekday:
            note = "stated weekday does not match the calendar date"
        clock = _clock(rest) or _clock(text[: text.find(rest)] if rest and rest in text else "")
        if clock is not None:
            moment = datetime.combine(day, clock, _zone(text, tz))
            return When("instant", text, moment, moment, note)
        start, end = day_bounds(day, tz)
        return When("date", text, start, end, note)

    if weekday is not None:
        ahead = (weekday - ref_day.weekday()) % 7 or 7
        start, end = day_bounds(ref_day + timedelta(days=ahead), tz)
        return When("weekday", text, start, end, "weekday read as the first one after the statement was made")
    return When("none", text)


def iso(moment: datetime, tz: tzinfo) -> str:
    return moment.astimezone(tz).isoformat(timespec="seconds")


def fmt(moment: datetime, tz: tzinfo) -> str:
    local = moment.astimezone(tz)
    return f"{local:%a} {local.day} {local:%b %Y %H:%M}"


def fmt_day(moment: datetime, tz: tzinfo) -> str:
    local = moment.astimezone(tz)
    return f"{local:%a} {local.day} {local:%b %Y}"


def fmt_when(when: When, tz: tzinfo) -> str:
    if when.start is None:
        return f'"{when.text}"'
    return fmt(when.start, tz) if when.kind == "instant" else fmt_day(when.start, tz)
