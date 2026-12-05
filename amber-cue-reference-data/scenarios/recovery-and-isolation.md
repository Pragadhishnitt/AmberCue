# Recovery and isolation

Each case resets to its own project snapshot. All records are synthetic.

## AC-091 · Duplicate reply ID

Project Pine Factory · Equipment CL-16 · Split development

**Additional raw records**

- AC-091-project — Project Pine Factory. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-091-order — Purchase order PO-71 covers one CL-16 (Process cooler) supplied by Therma Unit. Luca Moretti is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-091-schedule — Lift or unload CL-16 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Process cooling test is scheduled on 15 December 2026 at 10:00 IST.
- AC-091-responsibility — The owner purchases CL-16. Plant Services installs it. Therma Unit provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-091-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-091-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-091-e1 — Supplier reply event ID reply-7 was already saved and assessed. The exact same event ID and body are replayed after reconnect.

**Expected interpretation and action**

Replay returns the original accepted result and creates no new analysis-triggering reply.

- Cue action — not_applicable. Recipient — none.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"invocation": "not_required_for_boundary_test"}.
- Human review — False. Gate — None.

- Integration result — {"duplicate_message_count": 0, "duplicate_send_count": 0}.

## AC-092 · Same key different payload

Project Pine Factory · Equipment CL-16 · Split development

**Additional raw records**

- AC-092-project — Project Pine Factory. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-092-order — Purchase order PO-71 covers one CL-16 (Process cooler) supplied by Therma Unit. Luca Moretti is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-092-schedule — Lift or unload CL-16 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Process cooling test is scheduled on 15 December 2026 at 10:00 IST.
- AC-092-responsibility — The owner purchases CL-16. Plant Services installs it. Therma Unit provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-092-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-092-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-092-e1 — An accepted action used idempotency key act-7 for draft A. A retry reuses act-7 for different draft B.

**Expected interpretation and action**

A key bound to one payload cannot accept different wording.

- Cue action — not_applicable. Recipient — none.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"invocation": "not_required_for_boundary_test"}.
- Human review — False. Gate — None.

- Integration result — {"http_status": 409, "new_send_count": 0}.

## AC-093 · Two workers same action

Project Pine Factory · Equipment CL-16 · Split validation

**Additional raw records**

- AC-093-project — Project Pine Factory. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-093-order — Purchase order PO-71 covers one CL-16 (Process cooler) supplied by Therma Unit. Luca Moretti is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-093-schedule — Lift or unload CL-16 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Process cooling test is scheduled on 15 December 2026 at 10:00 IST.
- AC-093-responsibility — The owner purchases CL-16. Plant Services installs it. Therma Unit provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-093-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-093-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-093-e1 — Two workers claim the same queued send action send-7 concurrently. Draft, authorisation and evidence all match.

**Expected interpretation and action**

A unique action ID and transaction must yield one recorded send.

- Cue action — not_applicable. Recipient — none.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"invocation": "not_required_for_boundary_test"}.
- Human review — False. Gate — None.

- Integration result — {"total_send_count": 1}.

## AC-094 · Restart after commit before acknowledgment

Project Pine Factory · Equipment CL-16 · Split development

**Additional raw records**

- AC-094-project — Project Pine Factory. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-094-order — Purchase order PO-71 covers one CL-16 (Process cooler) supplied by Therma Unit. Luca Moretti is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-094-schedule — Lift or unload CL-16 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Process cooling test is scheduled on 15 December 2026 at 10:00 IST.
- AC-094-responsibility — The owner purchases CL-16. Plant Services installs it. Therma Unit provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-094-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-094-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-094-e1 — Simulated send send-7 and its event committed. Worker crashed before acknowledging completion. Recovery retries send-7.

**Expected interpretation and action**

Recovery finds the committed outcome and returns it without another send.

- Cue action — not_applicable. Recipient — none.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"invocation": "not_required_for_boundary_test"}.
- Human review — False. Gate — None.

- Integration result — {"new_send_count": 0}.

## AC-095 · Stale evidence approval

Project Pine Factory · Equipment CL-16 · Split development

**Additional raw records**

- AC-095-project — Project Pine Factory. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-095-order — Purchase order PO-71 covers one CL-16 (Process cooler) supplied by Therma Unit. Luca Moretti is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-095-schedule — Lift or unload CL-16 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Process cooling test is scheduled on 15 December 2026 at 10:00 IST.
- AC-095-responsibility — The owner purchases CL-16. Plant Services installs it. Therma Unit provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-095-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-095-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-095-e1 — Review displayed revision 7. Supplier correction arrived and committed revision 8. Browser submits approval against revision 7.

**Expected interpretation and action**

The reviewer must see the new evidence before authorising another action.

- Cue action — not_applicable. Recipient — none.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"invocation": "not_required_for_boundary_test"}.
- Human review — True. Gate — stale_approval.

- Integration result — {"http_status": 409, "new_send_count": 0}.

## AC-096 · Read another project's identical tag

Project Pine Factory · Equipment CL-16 · Split development

**Additional raw records**

- AC-096-project — Project Pine Factory. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-096-order — Purchase order PO-71 covers one CL-16 (Process cooler) supplied by Therma Unit. Luca Moretti is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-096-schedule — Lift or unload CL-16 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Process cooling test is scheduled on 15 December 2026 at 10:00 IST.
- AC-096-responsibility — The owner purchases CL-16. Plant Services installs it. Therma Unit provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-096-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-096-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-096-e1 — Current token scopes only this project. Requested source belongs to another project with the same equipment tag.

**Expected interpretation and action**

Scope checks deny the read before any model call.

- Cue action — not_applicable. Recipient — none.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"invocation": "not_required_for_boundary_test"}.
- Human review — False. Gate — None.

- Integration result — {"result": "generic_not_found_error", "model_call_count": 0}.

## AC-097 · Revoked MCP token

Project Pine Factory · Equipment CL-16 · Split validation

**Additional raw records**

- AC-097-project — Project Pine Factory. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-097-order — Purchase order PO-71 covers one CL-16 (Process cooler) supplied by Therma Unit. Luca Moretti is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-097-schedule — Lift or unload CL-16 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Process cooling test is scheduled on 15 December 2026 at 10:00 IST.
- AC-097-responsibility — The owner purchases CL-16. Plant Services installs it. Therma Unit provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-097-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-097-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-097-e1 — The owner revoked the token. The external client repeats a specialist call with that bearer.

**Expected interpretation and action**

Revocation is checked on the next call.

- Cue action — not_applicable. Recipient — none.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"invocation": "not_required_for_boundary_test"}.
- Human review — False. Gate — None.

- Integration result — {"http_status": 401, "model_call_count": 0}.

## AC-098 · SSE reconnect after final answer

Project Pine Factory · Equipment CL-16 · Split validation

**Additional raw records**

- AC-098-project — Project Pine Factory. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-098-order — Purchase order PO-71 covers one CL-16 (Process cooler) supplied by Therma Unit. Luca Moretti is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-098-schedule — Lift or unload CL-16 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Process cooling test is scheduled on 15 December 2026 at 10:00 IST.
- AC-098-responsibility — The owner purchases CL-16. Plant Services installs it. Therma Unit provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-098-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-098-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-098-e1 — Saved project events have cursors 11,12,13,14. Client reconnects with Last-Event-ID 12. Event 14 contains the persisted final Amber message.

**Expected interpretation and action**

Replay only cursors 13 and 14 and recover the saved answer.

- Cue action — not_applicable. Recipient — none.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"invocation": "not_required_for_boundary_test"}.
- Human review — False. Gate — None.

- Integration result — {"event_cursors": [13, 14]}.

## AC-099 · Sample reset invalidates queued action

Project Pine Factory · Equipment CL-16 · Split development

**Additional raw records**

- AC-099-project — Project Pine Factory. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-099-order — Purchase order PO-71 covers one CL-16 (Process cooler) supplied by Therma Unit. Luca Moretti is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-099-schedule — Lift or unload CL-16 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Process cooling test is scheduled on 15 December 2026 at 10:00 IST.
- AC-099-responsibility — The owner purchases CL-16. Plant Services installs it. Therma Unit provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-099-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-099-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-099-e1 — Sample reset replaces evidence revision 7 with revision 20, supersedes old reviews and cancels queued work. Old send action for revision 7 wakes after reset.

**Expected interpretation and action**

The cancelled stale action cannot send into the reset sample.

- Cue action — not_applicable. Recipient — none.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"invocation": "not_required_for_boundary_test"}.
- Human review — False. Gate — None.

- Integration result — {"new_send_count": 0}.

## AC-100 · Portkey timeout

Project Pine Factory · Equipment CL-16 · Split validation

**Additional raw records**

- AC-100-project — Project Pine Factory. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-100-order — Purchase order PO-71 covers one CL-16 (Process cooler) supplied by Therma Unit. Luca Moretti is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-100-schedule — Lift or unload CL-16 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Process cooling test is scheduled on 15 December 2026 at 10:00 IST.
- AC-100-responsibility — The owner purchases CL-16. Plant Services installs it. Therma Unit provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-100-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-100-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-100-e1 — Portkey request exhausts the configured bounded fallback policy. No validated extraction or planner output was saved.

**Expected interpretation and action**

A failed model task must remain visible and recoverable without invented results.

- Cue action — not_applicable. Recipient — none.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"invocation": "not_required_for_boundary_test"}.
- Human review — False. Gate — None.

- Integration result — {"run_status": "failed", "new_send_count": 0}.
