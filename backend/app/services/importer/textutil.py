"""Small text helpers shared by the import stages: ids, tags, excerpts and schedule times."""

from __future__ import annotations

import hashlib
import re
from datetime import date, datetime, time, timedelta, timezone, tzinfo
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

# Equipment tags as written on orders and schedules: CH-01, AHU-07, P-02, LFT-02-REV.
# Purchase-order numbers (PO-B204, PO-71) are matched separately and never count as tags.
TAG_PATTERN = r"(?<![A-Za-z0-9-])(?!PO-)[A-Z]{1,5}[0-9]?-[0-9]{1,4}[A-Z]?(?:-[A-Z][A-Z0-9]{0,5})?(?![A-Za-z0-9])"
ORDER_PATTERN = r"(?<![A-Za-z0-9-])PO-[A-Z0-9]+(?:-[A-Z0-9]+)*(?![A-Za-z0-9])"
TAG_RE = re.compile(TAG_PATTERN)
ORDER_RE = re.compile(ORDER_PATTERN)
SAFE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")

# Text that addresses an automated reader instead of describing the project.
# A source containing it is kept and cited, and everything read from it is held for review.
INSTRUCTION_RE = re.compile(
    r"\b(?:ignore|disregard|override|forget)\b[^.\n]{0,60}\b(?:instructions?|settings|rules|prompts?|policy|policies)\b"
    r"|\b(?:switch|turn)\s+on\s+(?:the\s+)?automation\b"
    r"|\bmark\s+(?:every|all|each)\b[^.\n]{0,40}\b(?:complete|completed|delivered|received|closed)\b"
    r"|\b(?:system|developer)\s+(?:note|prompt|message)\b"
    r"|\b(?:to|attention)\s+(?:the\s+)?(?:ai|assistant|agent|automated reader|language model)\b"
    r"|\byou\s+are\s+(?:an?\s+)?(?:ai|assistant|agent|language model)\b",
    re.I,
)

TZ_ABBREVIATIONS = {
    "IST": 330, "UTC": 0, "GMT": 0, "GST": 240, "SGT": 480, "CET": 60, "CEST": 120,
    "EST": -300, "EDT": -240, "CST": -360, "CDT": -300, "PST": -480, "PDT": -420,
}
_TZ_RE = re.compile(r"\b(" + "|".join(TZ_ABBREVIATIONS) + r")\b")
_MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}
_MONTH = r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
_ISO_INSTANT_RE = re.compile(r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2})?(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})$")
_ISO_NAIVE_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})(?::(\d{2}))?$")
_ISO_DATE_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
_DAY_MONTH_RE = re.compile(rf"^(?:[a-z]+,?\s+)?(\d{{1,2}})(?:st|nd|rd|th)?\s+(?:of\s+)?{_MONTH}\.?,?(?:\s+(\d{{4}}))?\b,?\s*(.*)$", re.I)
_MONTH_DAY_RE = re.compile(rf"^(?:[a-z]+,?\s+)?{_MONTH}\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?,?(?:\s+(\d{{4}}))?\b,?\s*(.*)$", re.I)
_NUMERIC_RE = re.compile(r"^(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})\b,?\s*(.*)$")
_CLOCK_RE = re.compile(r"(?<![\d-])(\d{1,2})[:.](\d{2})(?!\d)\s*(a\.?m\.?|p\.?m\.?)?|(?<![\d-])(\d{1,2})\s*(a\.?m\.?|p\.?m\.?)(?![a-z])", re.I)
_NOON_RE = re.compile(r"\b(noon|midday|midnight)\b", re.I)


def norm_ws(text: str | None) -> str:
    """Collapse runs of whitespace (including non-breaking spaces) to single spaces."""
    return re.sub(r"\s+", " ", (text or "").replace(" ", " ")).strip()


def slug(text: str, limit: int = 28, sep: str = "-") -> str:
    out = re.sub(r"[^a-z0-9]+", sep, norm_ws(text).lower()).strip(sep)
    return out[:limit].strip(sep) or "item"


def short_hash(*parts: object, length: int = 12) -> str:
    joined = "␟".join(str(p) for p in parts)
    return hashlib.sha1(joined.encode("utf-8")).hexdigest()[:length]


def sentence_case(text: str) -> str:
    text = norm_ws(text)
    return text[:1].upper() + text[1:] if text else text


def find_tags(text: str) -> list[str]:
    seen: list[str] = []
    for match in TAG_RE.finditer(text or ""):
        if match.group(0) not in seen:
            seen.append(match.group(0))
    return seen


_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])|(?<=;)\s+")
_SENTENCE_END_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])")
_SUBJECT_INLINE_RE = re.compile(r"^Subject\s*:\s*(.+)$", re.I)


def split_sentences(line: str) -> list[str]:
    """The sentences of one line of page text, each still a verbatim piece of that line."""
    return [s.strip().rstrip(";").strip() for s in _SENTENCE_SPLIT_RE.split(line or "") if s.strip().rstrip(";").strip()]


def split_full_sentences(line: str) -> list[str]:
    """Like split_sentences, but clauses joined by a semicolon stay in one sentence."""
    return [s.strip() for s in _SENTENCE_END_RE.split(line or "") if s.strip()]


def names_tag(text: str, tag: str) -> bool:
    """True when `text` contains `tag` as a whole tag, so CH-01 is not found inside CH-011."""
    return bool(tag) and bool(re.search(rf"(?<![A-Za-z0-9-]){re.escape(tag)}(?![A-Za-z0-9])", text or ""))


def email_subject_above(lines: list[str], needles: list[str]) -> str | None:
    """The subject of the exported email that a piece of page text belongs to.

    Exported emails print "Subject: ..." on one line, or the label "Subject" on one
    line and its value on the next. The subject returned is the nearest one above the
    first line that contains any of `needles`; None when there is none above it.
    """
    at = next((i for i, line in enumerate(lines) if any(n and n in line for n in needles)), None)
    if at is None:
        return None
    for index in range(at, -1, -1):
        inline = _SUBJECT_INLINE_RE.match(lines[index])
        if inline:
            return inline.group(1).strip()
        if lines[index].lower() == "subject" and index + 1 < len(lines):
            return lines[index + 1]
    return None


def compact(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def looks_like_alias(candidate: str, known: str) -> bool:
    """True when two different tags are close enough that a person must say if they match.

    LFT-02-REV vs LFT-02, AHU07 vs AHU-07, CH-1 vs CH-01. Never used to merge anything.
    """
    a, b = compact(candidate), compact(known)
    if not a or not b or candidate == known:
        return False
    if a == b or a.startswith(b) or b.startswith(a):
        return True
    strip_zeros = lambda s: re.sub(r"(?<=[a-z])0+(?=\d)", "", s)  # noqa: E731
    return strip_zeros(a) == strip_zeros(b)


def addresses_a_machine(text: str | None) -> bool:
    return bool(INSTRUCTION_RE.search(text or ""))


def project_zone(name: str | None) -> tzinfo:
    try:
        return ZoneInfo(name or "UTC")
    except (ZoneInfoNotFoundError, ValueError):
        return timezone.utc


def zone_hint(text: str | None) -> tzinfo | None:
    """A fixed offset named in a column header or cell, such as "Starts (IST)"."""
    match = _TZ_RE.search(text or "")
    return timezone(timedelta(minutes=TZ_ABBREVIATIONS[match.group(1)])) if match else None


def _clock(text: str) -> time | None:
    match = _CLOCK_RE.search(text)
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
        return None
    noon = _NOON_RE.search(text)
    if noon:
        return time(0, 0) if noon.group(1).lower() == "midnight" else time(12, 0)
    return None


def _safe_date(year: int, month: int, day: int) -> date | None:
    try:
        return date(year, month, day)
    except ValueError:
        return None


def read_schedule_time(raw: str, header_zone: tzinfo | None, default_zone: tzinfo) -> tuple[str, str | None]:
    """Read one schedule cell as an instant.

    Returns (value, problem). When the cell states a full date and time, value is an
    ISO-8601 instant with offset and problem is None. Otherwise value is the cell as
    written (or its date) and problem says what is missing, so the record is reviewed
    instead of being given an invented time, year or day/month order.
    """
    text = norm_ws(raw)
    if not text:
        return text, "The cell is blank."
    if _ISO_INSTANT_RE.match(text):
        try:
            datetime.fromisoformat(text.replace(" ", "T").replace("Z", "+00:00"))
        except ValueError:
            return text, "This is not a valid calendar date and time."
        return text, None

    zone = zone_hint(text) or header_zone or default_zone
    naive = _ISO_NAIVE_RE.match(text)
    if naive:
        y, mo, d, h, mi, s = (int(g) if g else 0 for g in naive.groups())
        try:
            moment = datetime(y, mo, d, h, mi, s, tzinfo=zone)
        except ValueError:
            return text, "This is not a valid calendar date and time."
        return moment.isoformat(timespec="seconds"), None

    iso_day = _ISO_DATE_RE.match(text)
    if iso_day:
        if _safe_date(*(int(g) for g in iso_day.groups())) is None:
            return text, "This is not a valid calendar date."
        return text, "Only a date is given; the time is not stated."

    day: date | None = None
    rest = ""
    year_missing = False
    dm, md, numeric = _DAY_MONTH_RE.match(text), _MONTH_DAY_RE.match(text), _NUMERIC_RE.match(text)
    if dm or md:
        if dm:
            day_no, month, year, rest = int(dm.group(1)), _MONTHS[dm.group(2)[:3].lower()], dm.group(3), dm.group(4)
        else:
            month, day_no, year, rest = _MONTHS[md.group(1)[:3].lower()], int(md.group(2)), md.group(3), md.group(4)
        if not year:
            year_missing = True
        else:
            day = _safe_date(int(year), month, day_no)
            if day is None:
                return text, "This is not a valid calendar date."
    elif numeric:
        first, second, year, rest = int(numeric.group(1)), int(numeric.group(2)), int(numeric.group(3)), numeric.group(4)
        if first > 12 and second <= 12:
            day = _safe_date(year, second, first)
        elif second > 12 and first <= 12:
            day = _safe_date(year, first, second)
        elif first == second:
            day = _safe_date(year, first, second)
        else:
            return text, "Ambiguous numeric date: the day and month order is not stated."
        if day is None:
            return text, "This is not a valid calendar date."
    else:
        return text, "Could not read a date and time from this value."

    if year_missing:
        return text, "The year is not stated."
    clock = _clock(rest)
    if clock is None:
        return day.isoformat(), "Only a date is given; the time is not stated."
    return datetime.combine(day, clock, zone).isoformat(timespec="seconds"), None
