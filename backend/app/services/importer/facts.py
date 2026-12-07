"""Typed facts read from PDF pages, before they become draft records.

Both extractors (pattern rules and the model) produce these, so one assembler and
one grounding check serve both. Every fact carries the excerpts it was read from.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from typing import Any

from app.services.importer.reader import ParsedPdf
from app.services.importer.textutil import (
    addresses_a_machine,
    email_subject_above,
    find_tags,
    names_tag,
    norm_ws,
    split_full_sentences,
    split_sentences,
)


SUPPLIER_WORDS = {"supplier", "vendor", "manufacturer"}
ROLE_WORDS = SUPPLIER_WORDS | {"project owner", "owner", "installer", "site manager", "contractor", "engineer"}


@dataclass(frozen=True)
class Cite:
    document_id: str
    page: int
    excerpt: str


@dataclass
class EquipmentFact:
    tag: str
    description: str | None
    cites: list[Cite]


@dataclass
class OrderFact:
    order_id: str
    tags: list[str]
    cites: list[Cite]


@dataclass
class SupplierFact:
    name: str
    order_id: str | None
    cites: list[Cite]


@dataclass
class ContactFact:
    name: str
    organisation: str | None
    role: str  # snake_case, e.g. procurement_contact
    channel: str | None  # email | phone | sms | None when the document does not say
    unit: str | None
    cites: list[Cite]


@dataclass
class ResponsibilityFact:
    unit: str | None
    role: str  # "installer", "purchaser", or the thing owed, e.g. "startup technician"
    party: str
    cites: list[Cite]
    unit_cites: list[Cite] = field(default_factory=list)
    # Set by grounding when the cited sentence does not plainly support the duty.
    review: str | None = None


@dataclass
class StatementFact:
    unit: str | None
    kind: str  # commitment | milestone | dependency | confirmation
    relation: str  # snake_case, e.g. targeted_factory_dispatch
    value: str  # as stated, including any condition
    cites: list[Cite]
    unit_cites: list[Cite] = field(default_factory=list)


@dataclass
class PdfFacts:
    equipment: list[EquipmentFact] = field(default_factory=list)
    orders: list[OrderFact] = field(default_factory=list)
    suppliers: list[SupplierFact] = field(default_factory=list)
    contacts: list[ContactFact] = field(default_factory=list)
    responsibilities: list[ResponsibilityFact] = field(default_factory=list)
    statements: list[StatementFact] = field(default_factory=list)
    # [document_id, page] pairs with no extractable text (for example a scan).
    empty_pages: list[list[Any]] = field(default_factory=list)
    # Excerpts that address an automated reader; anything citing them is held for review.
    flagged_excerpts: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    extractor: str = "rules"
    dropped: int = 0  # facts discarded because their excerpt was not on the cited page

    def extend(self, other: "PdfFacts") -> None:
        for name in ("equipment", "orders", "suppliers", "contacts", "responsibilities", "statements",
                     "empty_pages", "flagged_excerpts", "notes"):
            getattr(self, name).extend(getattr(other, name))
        self.dropped += other.dropped

    def to_json(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_json(cls, raw: dict[str, Any] | None) -> "PdfFacts":
        raw = raw or {}
        cites = lambda items: [Cite(**c) for c in items or []]  # noqa: E731
        return cls(
            equipment=[EquipmentFact(e["tag"], e.get("description"), cites(e.get("cites"))) for e in raw.get("equipment", [])],
            orders=[OrderFact(o["order_id"], list(o.get("tags") or []), cites(o.get("cites"))) for o in raw.get("orders", [])],
            suppliers=[SupplierFact(s["name"], s.get("order_id"), cites(s.get("cites"))) for s in raw.get("suppliers", [])],
            contacts=[
                ContactFact(c["name"], c.get("organisation"), c.get("role") or "procurement_contact", c.get("channel"),
                            c.get("unit"), cites(c.get("cites")))
                for c in raw.get("contacts", [])
            ],
            responsibilities=[
                ResponsibilityFact(r.get("unit"), r["role"], r["party"], cites(r.get("cites")), cites(r.get("unit_cites")), r.get("review"))
                for r in raw.get("responsibilities", [])
            ],
            statements=[
                StatementFact(s.get("unit"), s.get("kind") or "commitment", s["relation"], s["value"],
                              cites(s.get("cites")), cites(s.get("unit_cites")))
                for s in raw.get("statements", [])
            ],
            empty_pages=[list(p) for p in raw.get("empty_pages", [])],
            flagged_excerpts=list(raw.get("flagged_excerpts", [])),
            notes=list(raw.get("notes", [])),
            extractor=raw.get("extractor", "rules"),
            dropped=int(raw.get("dropped", 0)),
        )


# "it", "this equipment": the sentence points back at a unit named just before it.
_BACK_REFERENCE_RE = re.compile(r"\b(?:it|its|this (?:equipment|unit|item|plant|asset|package)|the (?:unit|equipment))\b", re.I)
# The sentence takes a duty away instead of assigning it ("Supplier excludes unloading").
_NEGATED_RE = re.compile(r"\b(?:excludes?|excluded|excluding|not|never|without|except|no longer)\b|n't\b", re.I)
_TOPIC_STOPWORDS = {"this", "that", "with", "from", "into", "will", "shall", "must", "their", "responsible", "provides", "provide"}
_ROLE_STEMS = {"installer": {"install"}, "purchaser": {"purchas", "buys", "buy", "bought", "furnish", "procur"}}
# One cited excerpt and one sentence inside it.
Anchor = tuple[Cite, str]


def _stems(text: str) -> set[str]:
    """Word stems that say what a duty or statement is about ("startup technician" -> start, techn)."""
    key = norm_ws(text).lower().replace("_", " ")
    if key in _ROLE_STEMS:
        return _ROLE_STEMS[key]
    return {word[:5] for word in re.findall(r"[a-z]{4,}", key) if word not in _TOPIC_STOPWORDS}


def _about(sentence: str, stems: set[str]) -> int:
    low = sentence.lower()
    return sum(1 for stem in stems if re.search(rf"\b{re.escape(stem)}", low))


def _dedupe(anchors: list[Anchor]) -> list[Anchor]:
    seen: list[Anchor] = []
    for cite, sentence in anchors:
        if not any(c.document_id == cite.document_id and c.page == cite.page and s == sentence for c, s in seen):
            seen.append((cite, sentence))
    return seen


def _duty_sentences(cites: list[Cite], role: str, party: str) -> list[Anchor]:
    """The sentences inside the cited text that state this duty.

    A model often cites a whole paragraph. The duty is stated by the sentence that is
    about the same thing as the role; among equals, the one that names the party.
    """
    stems = _stems(role)
    names = {party.lower(), re.sub(r"^(?:the|project)\s+", "", party.lower())}
    scored: list[tuple[int, bool, Cite, str]] = []
    for cite in cites:
        for sentence in split_sentences(cite.excerpt):
            low = sentence.lower()
            named = any(n and re.search(rf"(?<![a-z0-9]){re.escape(n)}(?![a-z0-9])", low) for n in names)
            scored.append((_about(sentence, stems), named, cite, sentence))
    best = max((score for score, *_ in scored), default=0)
    chosen = [x for x in scored if x[0] == best] if best else [x for x in scored if x[1]]
    if best and any(x[1] for x in chosen):
        chosen = [x for x in chosen if x[1]]
    return _dedupe([(cite, sentence) for _, _, cite, sentence in chosen])


def _named_before(excerpt: str, sentence: str, unit: str) -> str | None:
    """The nearest earlier sentence of `excerpt` that names a unit, if the unit it names is `unit`."""
    sentences = split_sentences(excerpt)
    if sentence not in sentences:
        return None
    for earlier in reversed(sentences[: sentences.index(sentence)]):
        if find_tags(earlier):
            return earlier if names_tag(earlier, unit) else None
    return None


def _earlier_clause(page_lines: list[str], clause: str, unit: str) -> str | None:
    """The clause naming `unit` that `clause` is joined to by a semicolon, in one sentence.

    "The owner purchases GEN-03; installer is Gridline Services." names the unit for
    both clauses. Only the nearest earlier clause that names any unit counts.
    """
    for line in page_lines:
        for sentence in split_full_sentences(line):
            clauses = split_sentences(sentence)
            if clause not in clauses:
                continue
            for earlier in reversed(clauses[: clauses.index(clause)]):
                if find_tags(earlier):
                    return earlier if names_tag(earlier, unit) else None
    return None


def _resolve_unit(
    unit: str,
    anchors: list[Anchor],
    unit_cites: list[Cite],
    topic: set[str],
    lines: dict[tuple[str, int], list[str]],
    locators: list[str],
) -> tuple[str | None, list[Cite]]:
    """Decide whether the page supports attaching `unit` to the fact stated by `anchors`.

    Returns the unit and the extra citations that tie it to the fact, or (None, [])
    when nothing does. A unit named somewhere else in the same paragraph is not enough:
    "Owner purchases P-18. ... Supplier provides startup technician." does not say the
    technician is for P-18.
    """
    # 1. The sentence itself names the unit.
    if any(names_tag(sentence, unit) for _, sentence in anchors):
        return unit, []
    # 2. An earlier clause of the same sentence names it ("... purchases GEN-03; installer is ...").
    for cite, sentence in anchors:
        earlier = _earlier_clause(lines.get((cite.document_id, cite.page), []), sentence, unit)
        if earlier:
            return unit, [Cite(cite.document_id, cite.page, earlier)]
    # 3. The sentence points back ("it", "this equipment") at a unit named just before.
    for cite, sentence in anchors:
        if not _BACK_REFERENCE_RE.search(sentence):
            continue
        earlier = _named_before(cite.excerpt, sentence, unit)
        if earlier:
            return unit, [Cite(cite.document_id, cite.page, earlier)]
        for other in unit_cites:
            if (other.document_id, other.page) != (cite.document_id, cite.page):
                continue
            for candidate in split_sentences(other.excerpt):
                if names_tag(candidate, unit):
                    return unit, [Cite(other.document_id, other.page, candidate)]
    # 4. Another cited sentence says this matter applies to the unit
    #    ("The startup technician clause applies to CH-01.").
    for other in unit_cites:
        for candidate in split_sentences(other.excerpt):
            if names_tag(candidate, unit) and _about(candidate, topic):
                return unit, [Cite(other.document_id, other.page, candidate)]
    # 5. The sentence is in an exported email whose subject names this unit and no other.
    for cite, sentence in anchors:
        subject = email_subject_above(lines.get((cite.document_id, cite.page), []), [sentence, *locators])
        if subject and find_tags(subject) == [unit]:
            return unit, [Cite(cite.document_id, cite.page, subject)]
    return None, []


def _order_sentence(order_id: str, tag: str, cites: list[Cite], lines: dict[tuple[str, int], list[str]]) -> Cite | None:
    """The sentence, in a document the order already cites, that names both the order and the unit."""
    documents = {c.document_id for c in cites}
    for (document_id, page), page_lines in sorted(lines.items()):
        if document_id not in documents:
            continue
        for line in page_lines:
            for sentence in split_full_sentences(line):
                if order_id in sentence and names_tag(sentence, tag):
                    return Cite(document_id, page, norm_ws(sentence))
    return None


def _grounded(cites: list[Cite], pages: dict[tuple[str, int], str]) -> list[Cite]:
    """Keep only citations whose excerpt really is on the page they name."""
    kept: list[Cite] = []
    for cite in cites:
        excerpt = norm_ws(cite.excerpt)
        page_text = pages.get((cite.document_id, cite.page))
        if excerpt and page_text is not None and excerpt in page_text:
            grounded = Cite(cite.document_id, cite.page, excerpt)
            if grounded not in kept:
                kept.append(grounded)
    return kept


def ground(facts: PdfFacts, pdfs: list[ParsedPdf]) -> PdfFacts:
    """Discard every fact that cannot be traced to text on the page it cites.

    This is the check that stops a model (or a faulty pattern) from introducing a
    supplier, date or unit that the uploaded files do not contain. A fact must keep
    at least one grounded citation, its key value must appear in its own citations,
    and a unit must be tied to the sentence that states the fact (see `_resolve_unit`),
    not merely appear somewhere in the same cited paragraph.
    """
    pages = {(pdf.document_id, page.number): page.text for pdf in pdfs for page in pdf.pages}
    lines = {(pdf.document_id, page.number): page.lines for pdf in pdfs for page in pdf.pages}
    out = PdfFacts(
        empty_pages=[list(p) for p in facts.empty_pages], notes=list(facts.notes),
        extractor=facts.extractor, dropped=facts.dropped,
    )
    for pdf in pdfs:
        for page in pdf.pages:
            for line in page.lines:
                if addresses_a_machine(line) and line not in out.flagged_excerpts:
                    out.flagged_excerpts.append(line)

    def quoted(cites: list[Cite]) -> str:
        return " ".join(c.excerpt for c in cites)

    def on_cited_pages(text: str, cites: list[Cite]) -> bool:
        return any(text in pages.get((c.document_id, c.page), "") for c in cites)

    for e in facts.equipment:
        cites = _grounded(e.cites, pages)
        if cites and e.tag in quoted(cites):
            description = e.description if e.description and norm_ws(e.description).lower() in quoted(cites).lower() else None
            out.equipment.append(EquipmentFact(e.tag, description, cites))
        else:
            out.dropped += 1
    for o in facts.orders:
        cites = _grounded(o.cites, pages)
        tags: list[str] = []
        if cites and o.order_id in quoted(cites):
            for t in o.tags:
                if t in quoted(cites):
                    tags.append(t)
                    continue
                # A model often cites only the order's heading. Accept the unit when a
                # sentence of that document names both the order and the unit, and cite it.
                covering = _order_sentence(o.order_id, t, cites, lines)
                if covering:
                    tags.append(t)
                    if covering not in cites:
                        cites.append(covering)
        if tags:
            out.orders.append(OrderFact(o.order_id, tags, cites))
        else:
            out.dropped += 1
    for s in facts.suppliers:
        cites = _grounded(s.cites, pages)
        if cites and norm_ws(s.name) and norm_ws(s.name) in quoted(cites):
            order_id = s.order_id if s.order_id and on_cited_pages(s.order_id, cites) else None
            out.suppliers.append(SupplierFact(norm_ws(s.name), order_id, cites))
        else:
            out.dropped += 1
    for c in facts.contacts:
        cites = _grounded(c.cites, pages)
        if cites and norm_ws(c.name) and norm_ws(c.name) in quoted(cites):
            unit = c.unit if c.unit and c.unit in quoted(cites) else None
            channel = c.channel if c.channel in ("email", "phone", "sms") else None
            out.contacts.append(ContactFact(norm_ws(c.name), norm_ws(c.organisation) or None, c.role, channel, unit, cites))
        else:
            out.dropped += 1
    for r in facts.responsibilities:
        cites, unit_cites = _grounded(r.cites, pages), _grounded(r.unit_cites, pages)
        party = norm_ws(r.party)
        # A party is either named on a cited page or is a role word the assembler
        # resolves ("Supplier" -> the supplier named on the unit's order).
        if not cites or not party or not norm_ws(r.role) or not (
            party.lower() in ROLE_WORDS or on_cited_pages(party, cites + unit_cites)
        ):
            out.dropped += 1
            continue
        anchors = _duty_sentences(cites, norm_ws(r.role), party)
        review = r.review
        if anchors:
            unit, unit_cites = _resolve_unit(r.unit, anchors, unit_cites, _stems(r.role), lines, []) if r.unit else (None, [])
            cites = [Cite(c.document_id, c.page, sentence) for c, sentence in anchors]
            negated = next((sentence for _, sentence in anchors if _NEGATED_RE.search(sentence)), None)
            if negated and not review:
                review = f'The cited sentence may exclude this rather than assign it ("{negated}"). Check it against the document.'
        else:
            # The duty could not be located in the cited text; keep the earlier, looser check.
            unit = r.unit if r.unit and names_tag(quoted(cites + unit_cites), r.unit) else None
        out.responsibilities.append(
            ResponsibilityFact(unit, norm_ws(r.role), norm_ws(r.party), cites, unit_cites if unit else [], review)
        )
    for s in facts.statements:
        cites, unit_cites = _grounded(s.cites, pages), _grounded(s.unit_cites, pages)
        value = norm_ws(s.value)
        if not cites or not value or value not in quoted(cites) or not norm_ws(s.relation):
            out.dropped += 1
            continue
        # The statement is made by the sentence that carries its value.
        anchors = _dedupe([(c, sentence) for c in cites for sentence in split_sentences(c.excerpt) if value in sentence])
        if anchors:
            if s.unit:
                unit, unit_cites = _resolve_unit(s.unit, anchors, unit_cites, _stems(s.relation), lines, [value])
            else:
                # No unit proposed. An exported email about exactly one unit still says which unit it is about.
                unit, unit_cites = None, []
                if not any(find_tags(sentence) for _, sentence in anchors):
                    for c, sentence in anchors:
                        subject = email_subject_above(lines.get((c.document_id, c.page), []), [sentence, value])
                        if subject and len(find_tags(subject)) == 1:
                            unit, unit_cites = find_tags(subject)[0], [Cite(c.document_id, c.page, subject)]
                            break
            cites = [Cite(c.document_id, c.page, sentence) for c, sentence in anchors]
        else:
            unit = s.unit if s.unit and names_tag(quoted(cites + unit_cites), s.unit) else None
        kind = s.kind if s.kind in ("commitment", "milestone", "dependency", "confirmation") else "commitment"
        out.statements.append(StatementFact(unit, kind, s.relation, value, cites, unit_cites if unit else []))
    return out
