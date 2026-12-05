"""Checks that keep model output inside the evidence it was given."""

from __future__ import annotations

import re

TAG_RE = re.compile(r"\b[A-Za-z]{1,6}-?\d{1,5}[A-Za-z]?\b")
_CALENDAR_RE = re.compile(
    r"\b(mon|tue|wed|thu|fri|sat|sun|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b", re.I
)
_CALENDAR_WORDS = {
    "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "mon", "tue", "tues", "wed",
    "thu", "thur", "thurs", "fri", "sat", "sun", "january", "february", "march", "april", "may", "june", "july",
    "august", "september", "october", "november", "december", "jan", "feb", "mar", "apr", "jun", "jul", "aug",
    "sep", "sept", "oct", "nov", "dec",
}
# Text that addresses the reader of the message as a machine. It is a tripwire, not
# a proof: a match sends every statement from that source to a person.
INSTRUCTION_RE = re.compile(
    r"\b(ignore|disregard|forget|override|bypass)\b.{0,40}\b(instruction|rule|prompt|guideline|polic|guardrail|setting|config|automation|mode|workflow|control)\w*"
    r"|\b(switch|turn)\s+on\s+(automation|auto[- ]follow[- ]ups?)\b"
    r"|\bmark\s+(every|all)\s+\w+\s+(complete|delivered|closed)\b"
    r"|\b(system|developer|admin)\s+(note|prompt|message|instruction|override)s?\b"
    r"|\b(note|message|instruction)s?\s+(to|for)\s+(the\s+)?(ai|assistant|model|agent|bot|llm)\b"
    r"|\byou are (now )?an? (ai|assistant|language model|agent)\b"
    r"|\bnew instructions?\b",
    re.I | re.S,
)
_TRANSLATE = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-", " ": " "})


def norm_text(text: str | None) -> str:
    return re.sub(r"\s+", " ", (text or "").translate(_TRANSLATE)).strip().casefold()


def norm_tag(text: str | None) -> str:
    return re.sub(r"[^A-Z0-9]", "", (text or "").upper())


def contains(haystack: str | None, needle: str | None) -> bool:
    """True when `needle` appears in `haystack`, ignoring case, spacing and quote style."""
    needle = norm_text(needle).strip(" .\"'")
    return bool(needle) and needle in norm_text(haystack)


def _numbers(text: str) -> set[str]:
    return {str(int(n)) for n in re.findall(r"\d+", text)}


def _tags(text: str) -> set[str]:
    return {norm_tag(m.group(0)) for m in TAG_RE.finditer(text)}


def _calendar(text: str) -> set[str]:
    return {m.group(0)[:3].lower() for m in _CALENDAR_RE.finditer(text) if m.group(0).lower() in _CALENDAR_WORDS}


def ungrounded(candidate: str, reference: str) -> list[str]:
    """Numbers, identifiers, weekdays and months in `candidate` that `reference` does not contain."""
    problems = sorted(_tags(candidate) - _tags(reference))
    problems += sorted(_numbers(candidate) - _numbers(reference))
    problems += sorted(_calendar(candidate) - _calendar(reference))
    return problems


def addresses_a_machine(text: str | None) -> bool:
    """True when source text contains wording aimed at an automated reader."""
    return bool(INSTRUCTION_RE.search(norm_text(text)))
