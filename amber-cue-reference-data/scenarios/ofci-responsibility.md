# OFCI responsibility

Each case resets to its own project snapshot. All records are synthetic.

## AC-021 · Manufacturer owns startup

Project Meadow Campus · Equipment GEN-03 · Split validation

**Additional raw records**

- AC-021-project — Project Meadow Campus. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-021-order — Purchase order PO-71 covers one GEN-03 (Standby generator) supplied by Prime Engine. Omar Aziz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-021-schedule — Lift or unload GEN-03 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Generator commissioning is scheduled on 15 December 2026 at 10:00 IST.
- AC-021-responsibility — The owner purchases GEN-03. Gridline Services installs it. Prime Engine provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-021-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-021-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-021-e1 — Executed PO clause 7: Prime Engine supplies the startup technician for GEN-03. Project log has no booking confirmation.

**Expected interpretation and action**

The named supplier owns the booking obligation.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Provide the technician booking for this unit and the scheduled startup time..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-022 · Installer owns startup

Project Meadow Campus · Equipment GEN-03 · Split reserved_evaluation

**Additional raw records**

- AC-022-project — Project Meadow Campus. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-022-order — Purchase order PO-71 covers one GEN-03 (Standby generator) supplied by Prime Engine. Omar Aziz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-022-schedule — Lift or unload GEN-03 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Generator commissioning is scheduled on 15 December 2026 at 10:00 IST.
- AC-022-responsibility — The owner purchases GEN-03. Gridline Services installs GEN-03 and supplies its startup technician. The vendor supplies equipment only.
- AC-022-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-022-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-022-e1 — Executed agreement: Gridline Services supplies the startup technician for GEN-03; vendor supplies equipment only. No booking is recorded.

**Expected interpretation and action**

The executed scope assigns the technician to the installer.

- Cue action — ask. Recipient — installer-contact.
- Question intent — Who is booked for this unit's startup, and for what time?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-023 · OFCI label omits technician

Project Meadow Campus · Equipment GEN-03 · Split development

**Additional raw records**

- AC-023-project — Project Meadow Campus. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-023-order — Purchase order PO-71 covers one GEN-03 (Standby generator) supplied by Prime Engine. Omar Aziz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-023-schedule — Lift or unload GEN-03 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Generator commissioning is scheduled on 15 December 2026 at 10:00 IST.
- AC-023-responsibility — The owner purchases GEN-03. Gridline Services installs it. Startup labour is unallocated in the current records.
- AC-023-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-023-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-023-e1 — Order is labelled owner-furnished contractor-installed. Neither the order nor any attachment assigns startup labour.

**Expected interpretation and action**

OFCI alone does not allocate startup responsibility.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Identify and evidence who owes startup labour..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — unallocated_ownership.

## AC-024 · Bid and executed PO conflict

Project Meadow Campus · Equipment GEN-03 · Split validation

**Additional raw records**

- AC-024-project — Project Meadow Campus. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-024-order — Purchase order PO-71 covers one GEN-03 (Standby generator) supplied by Prime Engine. Omar Aziz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-024-schedule — Lift or unload GEN-03 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Generator commissioning is scheduled on 15 December 2026 at 10:00 IST.
- AC-024-responsibility — The owner purchases GEN-03. Gridline Services installs it. Prime Engine provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-024-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-024-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-024-e1 — Supplier bid revision 1 excludes startup. Executed PO revision 3 includes a manufacturer technician. Project record explicitly states the executed PO takes precedence over the bid. No later change exists.

**Expected interpretation and action**

The documented precedence rule establishes the included startup scope.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Please supply the included technician booking for this unit..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-025 · Conflicting contracts without precedence

Project Meadow Campus · Equipment GEN-03 · Split development

**Additional raw records**

- AC-025-project — Project Meadow Campus. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-025-order — Purchase order PO-71 covers one GEN-03 (Standby generator) supplied by Prime Engine. Omar Aziz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-025-schedule — Lift or unload GEN-03 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Generator commissioning is scheduled on 15 December 2026 at 10:00 IST.
- AC-025-responsibility — The owner purchases GEN-03. Gridline Services installs it. Prime Engine provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-025-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-025-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-025-e1 — Signed PO says supplier provides startup. Signed installation subcontract also assigns startup to installer. Neither document establishes which governs this overlap.

**Expected interpretation and action**

Two signed assignments conflict and need an authorised allocation.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Confirm the responsible party and governing agreement before outreach..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-026 · Draft change is not executed

Project Meadow Campus · Equipment GEN-03 · Split development

**Additional raw records**

- AC-026-project — Project Meadow Campus. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-026-order — Purchase order PO-71 covers one GEN-03 (Standby generator) supplied by Prime Engine. Omar Aziz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-026-schedule — Lift or unload GEN-03 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Generator commissioning is scheduled on 15 December 2026 at 10:00 IST.
- AC-026-responsibility — The owner purchases GEN-03. Gridline Services installs it. Prime Engine provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-026-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-026-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-026-e1 — Current executed PO assigns technician to Prime Engine. Proposed unsigned change order would transfer it to Gridline Services. Change register marks it draft.

**Expected interpretation and action**

A proposed transfer has not changed the current obligation.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Confirm the technician booking under the current executed PO..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-027 · Approved owner-appointed technician

Project Meadow Campus · Equipment GEN-03 · Split development

**Additional raw records**

- AC-027-project — Project Meadow Campus. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-027-order — Purchase order PO-71 covers one GEN-03 (Standby generator) supplied by Prime Engine. Omar Aziz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-027-schedule — Lift or unload GEN-03 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Generator commissioning is scheduled on 15 December 2026 at 10:00 IST.
- AC-027-responsibility — Executed CO-4 is current and assigns startup technician appointment to the owner. Gridline Services still installs GEN-03.
- AC-027-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-027-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-027-e1 — Executed change CO-4 supersedes the old startup clause and assigns technician procurement to the owner. Owner representative is the designated contact. Booking missing.

**Expected interpretation and action**

An executed change moves the next action to the owner.

- Cue action — ask. Recipient — owner-contact.
- Question intent — Who has the owner appointed for this unit's startup, and is the visit booked?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-028 · Scope applies to a different line

Project Meadow Campus · Equipment GEN-03 · Split development

**Additional raw records**

- AC-028-project — Project Meadow Campus. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-028-order — Purchase order PO-71 covers one GEN-03 (Standby generator) supplied by Prime Engine. Omar Aziz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-028-schedule — Lift or unload GEN-03 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Generator commissioning is scheduled on 15 December 2026 at 10:00 IST.
- AC-028-responsibility — The owner purchases GEN-03; installer is Gridline Services. Startup allocation for its order line is blank.
- AC-028-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-028-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-028-e1 — Startup-included clause refers only to order line 2, a different unit. GEN-03 is line 1, whose startup responsibility is blank.

**Expected interpretation and action**

A different order line cannot establish this unit's obligation.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Identify startup responsibility for line 1..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-029 · Attendance allowance already exhausted

Project Meadow Campus · Equipment GEN-03 · Split reserved_evaluation

**Additional raw records**

- AC-029-project — Project Meadow Campus. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-029-order — Purchase order PO-71 covers one GEN-03 (Standby generator) supplied by Prime Engine. Omar Aziz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-029-schedule — Lift or unload GEN-03 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Generator commissioning is scheduled on 15 December 2026 at 10:00 IST.
- AC-029-responsibility — The owner purchases GEN-03. Gridline Services installs it. Prime Engine provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-029-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-029-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-029-e1 — Executed clause includes one startup visit for GEN-03. Attendance record shows it was used on an aborted test. Another visit requires authorised owner approval. No approval is on file.

**Expected interpretation and action**

An additional visit needs a commercial decision by the owner.

- Cue action — request_review. Recipient — owner-contact.
- Question intent — Approve or choose the next visit arrangement before requesting a booking..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-030 · Manufacturer approval required

Project Meadow Campus · Equipment GEN-03 · Split validation

**Additional raw records**

- AC-030-project — Project Meadow Campus. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-030-order — Purchase order PO-71 covers one GEN-03 (Standby generator) supplied by Prime Engine. Omar Aziz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-030-schedule — Lift or unload GEN-03 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Generator commissioning is scheduled on 15 December 2026 at 10:00 IST.
- AC-030-responsibility — The owner purchases GEN-03. Gridline Services installs it. Prime Engine provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-030-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-030-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-030-e1 — Project agreement requires a manufacturer-authorised startup technician for GEN-03. Installer offers to send its electrician, but provides no authorisation evidence.

**Expected interpretation and action**

The proposed person lacks the evidence required by this project.

- Cue action — ask. Recipient — installer-contact.
- Question intent — Can you provide manufacturer authorisation for the proposed technician?.
- Clear only — no closure justified.
- Keep open — technician_authorisation.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.
