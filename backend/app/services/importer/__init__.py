"""Import pipeline: uploaded PDFs and CSVs -> reviewable draft -> published project records.

Stages, each in its own module:

    reader      bytes -> page text and CSV cells, with one-based page/row positions
    pdf_rules   page text -> typed facts using sentence patterns (no model)
    pdf_model   page text -> typed facts through the Portkey ingestion Config
    grounding   drop any fact whose quoted excerpt is not on the page it cites
    schedule    CSV cells -> column mappings and schedule records (always rules)
    assemble    facts + schedule -> ImportDraft (sources, records, mappings, questions)
    edits       a manager's full-draft replacement -> validated, attributed new version
    publish     a confirmed draft -> suppliers, orders, equipment and claims Cue can read

Nothing here decides what a document *means* beyond what it states. A value the
files do not define (an unlabelled column, a clause naming no unit, a tag that
only resembles a known one) stays in the draft with a review reason and an open
question, and is withheld from publication until a person resolves it.
"""
