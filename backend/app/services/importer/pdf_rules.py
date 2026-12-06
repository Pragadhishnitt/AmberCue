"""Read purchase orders and exported correspondence with sentence patterns. No model.

This is the extractor used when no Portkey ingestion Config is set, and the
fallback when the model call fails. It recognises a deliberately small set of
plain statements (what an order covers, who supplies, who to contact, who
installs or buys, who owes what, and a hedged delivery statement) and ignores
everything else, so it under-reads unusual wording instead of guessing at it.
"""

from __future__ import annotations

import re

from app.services.importer.facts import (
    Cite,
    ContactFact,
    EquipmentFact,
    OrderFact,
    PdfFacts,
    ResponsibilityFact,
    StatementFact,
    SupplierFact,
)
from app.services.importer.reader import ParsedPdf
from app.services.importer.textutil import ORDER_PATTERN, ORDER_RE, TAG_PATTERN, TAG_RE, sentence_case, slug, split_sentences

_FIELD_LABELS = {"from", "to", "cc", "sent", "date", "subject", "message"}
_ORG = r"[A-Z][A-Za-z0-9&.,'/ -]*?"

_COVERS_RE = re.compile(rf"^(?:Purchase order\s+)?({ORDER_PATTERN})\s+covers\s+(.+?)\.?$", re.I)
_SUPPLIED_BY_RE = re.compile(r"\s+supplied by\s+(.+)$", re.I)
_ITEM_RE = re.compile(
    rf"^(?:(?:one|two|three|four|five|six|seven|eight|nine|ten|a|an|the|\d+)\s+)?(.*?)\s*\(?({TAG_PATTERN})\)?(?:\s*\(([^)]+)\))?$"
)
_SUPPLIER_RE = re.compile(r"^(?:Supplier|Vendor|Manufacturer)\s*[:–-]\s*(.+?)\.?$", re.I)
_CONTACT_FOR_RE = re.compile(
    rf"^Supplier(?: procurement)? contact(?: for ({TAG_PATTERN}))?\s*[:–-]\s*([^,.;]+?)"
    r"(?:,\s*(?:by\s+)?(email|e-mail|phone|telephone|sms|text))?\.?$",
    re.I,
)
_FOLLOW_UPS_RE = re.compile(rf"^({TAG_PATTERN}):\s*supplier follow-?ups? to ([^,.;]+?) at ([^,;]+?)\.?$", re.I)
_IS_CONTACT_RE = re.compile(r"^([A-Z][A-Za-z.' -]+?) is the (?:verified )?supplier(?: procurement)? contact\.?$")
_CHANNEL_RE = re.compile(r"\bcorrespondence is by (email|e-mail|phone|telephone|sms|text)\b", re.I)
_INSTALLS_RE = re.compile(rf"^({_ORG}) (?:still )?(?:will install|installs|shall install|is to install) ({TAG_PATTERN}|it)\.?$")
_INSTALLER_IS_RE = re.compile(rf"^(?:[Tt]he )?[Ii]nstaller(?: for ({TAG_PATTERN}))? is ({_ORG})\.?$")
# "North Plant provides a manufacturer startup technician, books the visit ... for this equipment ..."
_PROVIDES_RE = re.compile(rf"^({_ORG}) provides (?:a |an |the )?(.+?)\.?$")
_THIS_UNIT_RE = re.compile(r"\bthis (?:equipment|unit)\b", re.I)
_INSTALLED_BY_RE = re.compile(rf"^({TAG_PATTERN}) (?:will be|is|is to be|shall be) installed by ({_ORG})\.?$")
_BUYS_RE = re.compile(rf"^({_ORG}) (?:buys|purchases|will buy|will purchase|furnishes|will furnish) ({TAG_PATTERN})\.?$")
_OWES_RE = re.compile(
    rf"^({_ORG}) (?:shall|will|must|is to|is required to) (?:provide|supply|furnish|arrange|book)s? "
    r"(?:the |a |an )?(.+?)\.?$"
)
_CLAUSE_SCOPE_RE = re.compile(rf"^The (.+?) clause applies to ({TAG_PATTERN})\.?$", re.I)
_HEDGED_RE = re.compile(
    r"^(Targeting|Targeted|Target|Expecting|Expected|Planning|Planned|Scheduled|Estimated|Confirmed)\s+(?:for\s+)?"
    r"(.+?)\s+(?:on|for|by|at)\s+(.+?)\.?$",
    re.I,
)
_UNIT_HEDGED_RE = re.compile(
    rf"^({TAG_PATTERN})\s+(.+?)\s+(?:is|was)\s+(?:now\s+)?(targeted|expected|scheduled|planned|estimated|confirmed)\s+for\s+(.+?)\.?$",
    re.I,
)
_DELIVERY_WORDS_RE = re.compile(r"\b(dispatch\w*|ship\w*|deliver\w*|arriv\w*|collect\w*|pick-?up|factory|release|ex-?works)\b", re.I)
_QUALIFIER = {
    "targeting": "targeted", "targeted": "targeted", "target": "targeted",
    "expecting": "expected", "expected": "expected",
    "planning": "planned", "planned": "planned",
    "scheduled": "scheduled", "estimated": "estimated", "confirmed": "confirmed",
}
_CHANNEL = {"email": "email", "e-mail": "email", "phone": "phone", "telephone": "phone", "sms": "sms", "text": "sms"}


def _party(text: str) -> str:
    text = re.sub(r"^the\s+", "", text.strip(), flags=re.I)
    return "Project owner" if text.lower() == "owner" else sentence_case(text) if text.islower() else text


_ROLE_PARTIES = {"owner", "supplier", "vendor", "manufacturer", "installer", "contractor", "site manager", "engineer", "project owner"}
_NAME_JOINERS = {"of", "and", "for", "de", "the", "&"}


def _is_party(text: str) -> bool:
    """A name ("West MEP", "Ventra Air Systems") or a role ("the owner"), not a stretch of sentence.

    Stops "Owner purchases and Frame Install installs CH-01" from naming the party
    "Owner purchases and Frame Install".
    """
    text = re.sub(r"^the\s+", "", text.strip(), flags=re.I)
    if text.lower() in _ROLE_PARTIES:
        return True
    words = text.split()
    return bool(words) and len(words) <= 6 and all(w[0].isupper() or w[0].isdigit() or w.lower() in _NAME_JOINERS for w in words)


def extract(pdf: ParsedPdf) -> PdfFacts:
    facts = PdfFacts(extractor="rules")
    doc = pdf.document_id
    current_order: str | None = None
    order_cites: dict[str, Cite] = {}
    default_channel: str | None = None
    pending_owed: list[ResponsibilityFact] = []

    for page in pdf.pages:
        if not page.lines:
            facts.empty_pages.append([doc, page.number])
            continue

        # Exported emails print a label on one line and its value on the next.
        subject_line: str | None = None
        for index, line in enumerate(page.lines):
            inline = re.match(r"^Subject\s*:\s*(.+)$", line, re.I)
            if inline:
                subject_line = inline.group(1).strip()
            elif line.lower() == "subject" and index + 1 < len(page.lines):
                subject_line = page.lines[index + 1]
        subject_tags = TAG_RE.findall(subject_line or "")

        for line in page.lines:
            if line.lower().rstrip(":") in _FIELD_LABELS:
                continue
            if default_channel is None:
                channel = _CHANNEL_RE.search(line)
                if channel:
                    default_channel = _CHANNEL[channel.group(1).lower()]

            # "it" and "this equipment" refer to the unit an earlier sentence of the same
            # paragraph names. The fact then cites that sentence too.
            named_before: tuple[str, Cite] | None = None
            for sentence in split_sentences(line):
                cite = Cite(doc, page.number, sentence)
                earlier_unit = named_before
                tags_here = TAG_RE.findall(sentence)
                if tags_here:
                    named_before = (tags_here[-1], cite)

                covers = _COVERS_RE.match(sentence)
                if covers:
                    current_order = ORDER_RE.search(sentence).group(0)
                    order_cites[current_order] = cite
                    items = covers.group(2)
                    supplied_by = _SUPPLIED_BY_RE.search(items)
                    if supplied_by:
                        items = items[: supplied_by.start()]
                        facts.suppliers.append(SupplierFact(supplied_by.group(1).strip(" ."), current_order, [cite]))
                    tags: list[str] = []
                    for item in re.split(r",\s*(?:and\s+)?|\s+and\s+", items):
                        match = _ITEM_RE.match(item.strip())
                        if not match:
                            continue
                        description = (match.group(1) or match.group(3) or "").strip()
                        tags.append(match.group(2))
                        facts.equipment.append(EquipmentFact(match.group(2), sentence_case(description) or None, [cite]))
                    if tags:
                        facts.orders.append(OrderFact(current_order, tags, [cite]))
                    continue
                if current_order is None:
                    heading = ORDER_RE.search(sentence)
                    if heading:
                        current_order = heading.group(0)

                supplier = _SUPPLIER_RE.match(sentence)
                if supplier:
                    cites = [order_cites[current_order], cite] if current_order in order_cites else [cite]
                    facts.suppliers.append(SupplierFact(supplier.group(1).strip(), current_order, cites))
                    continue

                contact = _CONTACT_FOR_RE.match(sentence)
                if contact:
                    channel = _CHANNEL.get((contact.group(3) or "").lower())
                    facts.contacts.append(ContactFact(contact.group(2).strip(), None, "procurement_contact", channel, contact.group(1), [cite]))
                    continue
                follow_ups = _FOLLOW_UPS_RE.match(sentence)
                if follow_ups:
                    facts.contacts.append(
                        ContactFact(follow_ups.group(2).strip(), follow_ups.group(3).strip(), "procurement_contact", None, follow_ups.group(1), [cite])
                    )
                    continue
                is_contact = _IS_CONTACT_RE.match(sentence)
                if is_contact:
                    facts.contacts.append(ContactFact(is_contact.group(1).strip(), None, "procurement_contact", None, None, [cite]))
                    continue

                installs = _INSTALLS_RE.match(sentence)
                installed_by = _INSTALLED_BY_RE.match(sentence)
                if installs or installed_by:
                    party, unit = (installs.group(1), installs.group(2)) if installs else (installed_by.group(2), installed_by.group(1))
                    if not _is_party(party):
                        continue
                    unit_cites: list[Cite] = []
                    if unit == "it":
                        if earlier_unit is None:
                            continue  # nothing nearby says which unit "it" is
                        unit, unit_cites = earlier_unit[0], [earlier_unit[1]]
                    facts.responsibilities.append(ResponsibilityFact(unit, "installer", _party(party), [cite], unit_cites))
                    continue
                installer_is = _INSTALLER_IS_RE.match(sentence)
                if installer_is and _is_party(installer_is.group(2)):
                    if installer_is.group(1):
                        facts.responsibilities.append(ResponsibilityFact(installer_is.group(1), "installer", _party(installer_is.group(2)), [cite]))
                    elif earlier_unit is not None:
                        facts.responsibilities.append(
                            ResponsibilityFact(earlier_unit[0], "installer", _party(installer_is.group(2)), [cite], [earlier_unit[1]])
                        )
                    continue
                buys = _BUYS_RE.match(sentence)
                if buys and _is_party(buys.group(1)):
                    facts.responsibilities.append(ResponsibilityFact(buys.group(2), "purchaser", _party(buys.group(1)), [cite]))
                    continue

                scope = _CLAUSE_SCOPE_RE.match(sentence)
                if scope:
                    wanted = set(slug(scope.group(1)).split("-"))
                    for owed in pending_owed:
                        if owed.unit is None and wanted & set(slug(owed.role).split("-")):
                            owed.unit, owed.unit_cites = scope.group(2), [cite]
                    continue
                owes = _OWES_RE.match(sentence)
                if owes and len(owes.group(2).split()) <= 8 and _is_party(owes.group(1)):
                    thing = owes.group(2)
                    unit_match = TAG_RE.search(thing)
                    thing = re.sub(rf"\s+(?:for|to|on)\s+{TAG_PATTERN}.*$", "", thing).strip()
                    owed = ResponsibilityFact(unit_match.group(0) if unit_match else None, thing, _party(owes.group(1)), [cite])
                    facts.responsibilities.append(owed)
                    pending_owed.append(owed)
                    continue
                provides = _PROVIDES_RE.match(sentence)
                if provides and _is_party(provides.group(1)):
                    thing = re.split(r",|\s+and\s+|\s+for\s+", provides.group(2))[0].strip()
                    in_sentence = TAG_RE.search(sentence)
                    if in_sentence:
                        unit, unit_cites = in_sentence.group(0), []
                    elif _THIS_UNIT_RE.search(sentence) and earlier_unit is not None:
                        unit, unit_cites = earlier_unit[0], [earlier_unit[1]]
                    else:
                        unit, unit_cites = None, []
                    if thing and len(thing.split()) <= 6 and not TAG_RE.search(thing):
                        owed = ResponsibilityFact(unit, thing, _party(provides.group(1)), [cite], unit_cites)
                        facts.responsibilities.append(owed)
                        pending_owed.append(owed)
                    continue

                unit_hedged = _UNIT_HEDGED_RE.match(sentence)
                hedged = None if unit_hedged else _HEDGED_RE.match(sentence)
                if unit_hedged and _DELIVERY_WORDS_RE.search(unit_hedged.group(2)):
                    relation = f"{_QUALIFIER[unit_hedged.group(3).lower()]}_{slug(unit_hedged.group(2), sep='_')}"
                    facts.statements.append(StatementFact(unit_hedged.group(1), "commitment", relation, unit_hedged.group(4), [cite]))
                elif hedged and _DELIVERY_WORDS_RE.search(hedged.group(2)):
                    relation = f"{_QUALIFIER[hedged.group(1).lower()]}_{slug(hedged.group(2), sep='_')}"
                    in_sentence = TAG_RE.search(sentence)
                    if in_sentence:
                        unit, unit_cites = in_sentence.group(0), []
                    elif len(subject_tags) == 1:
                        unit, unit_cites = subject_tags[0], [Cite(doc, page.number, subject_line)]
                    else:
                        unit, unit_cites = None, []
                    facts.statements.append(StatementFact(unit, "commitment", relation, hedged.group(3), [cite], unit_cites))

    # A contact stated without a channel takes the document's stated channel, if any.
    if default_channel:
        for contact_fact in facts.contacts:
            contact_fact.channel = contact_fact.channel or default_channel
    return facts
