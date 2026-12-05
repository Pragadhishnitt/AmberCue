# Risk ranking

Each case resets to its own project snapshot. All records are synthetic.

## AC-051 · Late pump still has slack

Project Birch Substation · Equipment TX-09 · Split validation

**Additional raw records**

- AC-051-project — Project Birch Substation. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-051-order — Purchase order PO-71 covers one TX-09 (Transformer) supplied by Coreline. Rosa Diaz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-051-schedule — Lift or unload TX-09 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Transformer energization is scheduled on 15 December 2026 at 10:00 IST.
- AC-051-responsibility — The owner purchases TX-09. Bay Electrical installs it. Coreline provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-051-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-051-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-051-e1 — TX-09 arrival is uncertain and its lift booking decision expires 8 December noon. Pump ALT-1 has a one-day slip but is not installed until 29 December; its booking can be changed until 28 December.

**Expected interpretation and action**

The target unit has the earlier actionable decision deadline.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Confirm site arrival relative to the booked lift..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-052 · Tomorrow's test outranks next-week lift

Project Birch Substation · Equipment TX-09 · Split development

**Additional raw records**

- AC-052-project — Project Birch Substation. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-052-order — Purchase order PO-71 covers one TX-09 (Transformer) supplied by Coreline. Rosa Diaz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-052-schedule — Lift or unload TX-09 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Transformer energization is scheduled on 15 December 2026 at 10:00 IST.
- AC-052-responsibility — The owner purchases TX-09. Bay Electrical installs it. Coreline provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-052-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-052-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-052-e1 — Override to current schedule: TX-09 startup is tomorrow 8 December at 10:00; technician-booking decision cutoff is today 7 December noon and booking is missing. Other item ALT-2 has unknown delivery for a lift on 18 December with cutoff 16 December.

**Expected interpretation and action**

The startup technician decision expires first.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Confirm the technician booking before today's noon decision..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-053 · Question cannot recover elapsed deadline

Project Birch Substation · Equipment TX-09 · Split development

**Additional raw records**

- AC-053-project — Project Birch Substation. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-053-order — Purchase order PO-71 covers one TX-09 (Transformer) supplied by Coreline. Rosa Diaz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-053-schedule — Lift or unload TX-09 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Transformer energization is scheduled on 15 December 2026 at 10:00 IST.
- AC-053-responsibility — The owner purchases TX-09. Bay Electrical installs it. Coreline provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-053-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-053-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-053-e1 — Carrier confirms TX-09 cannot arrive until 11 December. Special confirmed booking notice moved the last change cutoff to 7 December at 08:00, already elapsed at this snapshot. Project manager must handle the missed booking.

**Expected interpretation and action**

The actionable rebooking cutoff has passed; alert the manager about recovery.

- Cue action — alert_internal. Recipient — site-manager.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — False. Gate — None.

## AC-054 · Common missing document blocks two tests

Project Birch Substation · Equipment TX-09 · Split development

**Additional raw records**

- AC-054-project — Project Birch Substation. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-054-order — Purchase order PO-71 covers one TX-09 (Transformer) supplied by Coreline. Rosa Diaz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-054-schedule — Lift or unload TX-09 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Transformer energization is scheduled on 15 December 2026 at 10:00 IST.
- AC-054-responsibility — The owner purchases TX-09. Bay Electrical installs it. Coreline provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-054-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-054-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-054-e1 — Owner-approved dependency register: required certificate DOC-7 blocks both TX-09 startup and ALT-4 commissioning. Both tests are 15 December. Vendor is responsible for DOC-7 and no copy exists.

**Expected interpretation and action**

One evidenced document question resolves a shared prerequisite.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Provide DOC-7 for both linked commissioning activities..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-055 · Replacement already approved

Project Birch Substation · Equipment TX-09 · Split development

**Additional raw records**

- AC-055-project — Project Birch Substation. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-055-order — Purchase order PO-71 covers one TX-09 (Transformer) supplied by Coreline. Rosa Diaz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-055-schedule — Lift or unload TX-09 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Transformer energization is scheduled on 15 December 2026 at 10:00 IST.
- AC-055-responsibility — The owner purchases TX-09. Bay Electrical installs it. Coreline provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-055-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-055-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-055-e1 — Original delivery for TX-09 is late. Signed site plan approves installed spare SP-2 for the 10 December lift and changes TX-09 need-by to 22 December. No earlier activity depends on TX-09.

**Expected interpretation and action**

The approved recovery plan removes this week's delivery urgency.

- Cue action — wait. Recipient — none.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — False. Gate — None.

## AC-056 · Missing dependency mapping

Project Birch Substation · Equipment TX-09 · Split reserved_evaluation

**Additional raw records**

- AC-056-project — Project Birch Substation. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-056-order — Purchase order PO-71 covers one TX-09 (Transformer) supplied by Coreline. Rosa Diaz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-056-schedule — The schedule has three lifts with booking change cutoffs, but none names or can be mapped to the target equipment. No unit-specific activity or deadline is confirmed.
- AC-056-responsibility — The owner purchases TX-09. Bay Electrical installs it. Coreline provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-056-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-056-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-056-e1 — TX-09 is delayed. Activity schedule names three lifts but no equipment tags or links. None can be matched to the order.

**Expected interpretation and action**

A specific affected activity and deadline cannot be assigned reliably.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Link the unit to the correct site activity..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-057 · No new fact needed

Project Birch Substation · Equipment TX-09 · Split development

**Additional raw records**

- AC-057-project — Project Birch Substation. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-057-order — Purchase order PO-71 covers one TX-09 (Transformer) supplied by Coreline. Rosa Diaz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-057-schedule — Lift or unload TX-09 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Transformer energization is scheduled on 15 December 2026 at 10:00 IST.
- AC-057-responsibility — The owner purchases TX-09. Bay Electrical installs it. Coreline provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-057-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-057-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-057-e1 — A verified site arrival at 11 December is already on file. Manager has not acknowledged the conflict with 10 December lift. Vendor has already answered this exact question.

**Expected interpretation and action**

The useful action is an internal decision using the existing answer.

- Cue action — alert_internal. Recipient — site-manager.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — False. Gate — None.

## AC-058 · Conditional recovery option

Project Birch Substation · Equipment TX-09 · Split development

**Additional raw records**

- AC-058-project — Project Birch Substation. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-058-order — Purchase order PO-71 covers one TX-09 (Transformer) supplied by Coreline. Rosa Diaz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-058-schedule — Lift or unload TX-09 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Transformer energization is scheduled on 15 December 2026 at 10:00 IST.
- AC-058-responsibility — The owner purchases TX-09. Bay Electrical installs it. Coreline provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-058-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-058-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-058-e1 — Vendor says air freight might allow TX-09 to meet the lift. Price, carrier capacity and owner approval are absent. Standard freight misses it.

**Expected interpretation and action**

A recovery option needs evidence before it can support an owner decision.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — What confirmed capacity, arrival window and quoted incremental cost support the air-freight option?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-059 · Impact missing despite known lateness

Project Birch Substation · Equipment TX-09 · Split development

**Additional raw records**

- AC-059-project — Project Birch Substation. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-059-order — Purchase order PO-71 covers one TX-09 (Transformer) supplied by Coreline. Rosa Diaz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-059-schedule — The current schedule has no mapped activity or decision cutoff for TX-09.
- AC-059-responsibility — The owner purchases TX-09. Bay Electrical installs it. Coreline provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-059-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-059-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-059-e1 — TX-09 arrives after the original target. The current schedule has no need-by date or dependent activity for it.

**Expected interpretation and action**

Lateness alone cannot establish the project impact.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Provide the affected activity and last useful decision time..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-060 · Parallel activities share lift

Project Birch Substation · Equipment TX-09 · Split development

**Additional raw records**

- AC-060-project — Project Birch Substation. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-060-order — Purchase order PO-71 covers one TX-09 (Transformer) supplied by Coreline. Rosa Diaz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-060-schedule — Lift or unload TX-09 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Transformer energization is scheduled on 15 December 2026 at 10:00 IST.
- AC-060-responsibility — The owner purchases TX-09. Bay Electrical installs it. Coreline provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-060-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-060-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-060-e1 — Owner-reviewed logistics plan: TX-09 and ALT-5 share the only 10 December crane booking. TX-09 arrival is confirmed; ALT-5 arrival is unknown and is linked to supplier contact vendor-contact. Cancelling the crane affects both.

**Expected interpretation and action**

The missing ALT-5 arrival determines the shared booking decision.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Confirm ALT-5 arrival for the shared crane booking..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.
