# Delivery milestones

Each case resets to its own project snapshot. All records are synthetic.

## AC-001 · Friday does not name a milestone

Project Harbour Tower · Equipment CH-21 · Split development

**Additional raw records**

- AC-001-project — Project Harbour Tower. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-001-order — Purchase order PO-71 covers one CH-21 (Chiller) supplied by North Plant. Priya Shah is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-001-schedule — Lift or unload CH-21 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Cooling startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-001-responsibility — The owner purchases CH-21. West MEP installs it. North Plant provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-001-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-001-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-001-e1 — Supplier email about CH-21: Targeting Friday, pending factory test.

**Expected interpretation and action**

The supplier has not identified dispatch versus arrival.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Does Friday mean leaving the factory or arriving before the booked lift?.
- Clear only — no closure justified.
- Keep open — site_arrival.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-002 · Target is not a commitment

Project Harbour Tower · Equipment CH-21 · Split validation

**Additional raw records**

- AC-002-project — Project Harbour Tower. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-002-order — Purchase order PO-71 covers one CH-21 (Chiller) supplied by North Plant. Priya Shah is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-002-schedule — Lift or unload CH-21 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Cooling startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-002-responsibility — The owner purchases CH-21. West MEP installs it. North Plant provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-002-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-002-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-002-e1 — Supplier: CH-21 is aiming for 10 December site delivery if the controller clears quality inspection.

**Expected interpretation and action**

The arrival target depends on an unresolved controller inspection.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Has the controller cleared inspection, and when can you confirm the arrival commitment?.
- Clear only — no closure justified.
- Keep open — site_arrival.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-003 · Dispatch confirmed but transit missing

Project Harbour Tower · Equipment CH-21 · Split development

**Additional raw records**

- AC-003-project — Project Harbour Tower. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-003-order — Purchase order PO-71 covers one CH-21 (Chiller) supplied by North Plant. Priya Shah is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-003-schedule — Lift or unload CH-21 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Cooling startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-003-responsibility — The owner purchases CH-21. West MEP installs it. North Plant provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-003-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-003-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-003-e1 — Dispatch record for CH-21: departure is confirmed for 8 December at 08:00 IST. No transit estimate is in this project.

**Expected interpretation and action**

A departure does not establish site arrival.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — What is the site arrival window for the confirmed dispatch?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-004 · Supported elapsed-hour interval

Project Harbour Tower · Equipment CH-21 · Split development

**Additional raw records**

- AC-004-project — Project Harbour Tower. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-004-order — Purchase order PO-71 covers one CH-21 (Chiller) supplied by North Plant. Priya Shah is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-004-schedule — Lift or unload CH-21 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Cooling startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-004-responsibility — The owner purchases CH-21. West MEP installs it. North Plant provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-004-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-004-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-004-e1 — Carrier booking for CH-21: dispatch confirmed 8 December 2026 at 08:00 IST. Transit duration is 48 to 72 elapsed hours, including overnight and weekends. No unloading lead time is included.

**Expected interpretation and action**

The supported arrival interval starts one hour before the lift and extends into the next day.

- Cue action — alert_internal. Recipient — site-manager.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "estimated", "earliest": "2026-12-10T08:00:00+05:30", "latest": "2026-12-11T08:00:00+05:30", "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — False. Gate — None.

## AC-005 · Ready for pickup

Project Harbour Tower · Equipment CH-21 · Split development

**Additional raw records**

- AC-005-project — Project Harbour Tower. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-005-order — Purchase order PO-71 covers one CH-21 (Chiller) supplied by North Plant. Priya Shah is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-005-schedule — Lift or unload CH-21 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Cooling startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-005-responsibility — The owner purchases CH-21. West MEP installs it. North Plant provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-005-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-005-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-005-e1 — Factory status for CH-21: packed and ready for collection. No carrier pickup is booked.

**Expected interpretation and action**

Packed equipment still needs a pickup and an arrival plan.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — When is carrier pickup booked, and what arrival window does it support?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-006 · Factory test failed

Project Harbour Tower · Equipment CH-21 · Split reserved_evaluation

**Additional raw records**

- AC-006-project — Project Harbour Tower. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-006-order — Purchase order PO-71 covers one CH-21 (Chiller) supplied by North Plant. Priya Shah is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-006-schedule — Lift or unload CH-21 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Cooling startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-006-responsibility — The owner purchases CH-21. West MEP installs it. North Plant provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-006-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-006-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-006-e1 — Factory test report for CH-21: failed functional test; rework required. No retest date is recorded.

**Expected interpretation and action**

Failed testing blocks release and leaves arrival unsupported.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — What is the rework and retest plan, and when can dispatch be reassessed?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-007 · Release blocked by submittal approval

Project Harbour Tower · Equipment CH-21 · Split reserved_evaluation

**Additional raw records**

- AC-007-project — Project Harbour Tower. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-007-order — Purchase order PO-71 covers one CH-21 (Chiller) supplied by North Plant. Priya Shah is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-007-schedule — Lift or unload CH-21 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Cooling startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-007-responsibility — The owner purchases CH-21. West MEP installs it. North Plant provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-007-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-007-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-007-e1 — PO note: fabrication for CH-21 starts only after the project engineer approves submittal S-42. Submittal log: S-42 awaiting engineer review. No fabrication duration is recorded.

**Expected interpretation and action**

The next missing step belongs to the project engineer.

- Cue action — ask. Recipient — engineer.
- Question intent — When will S-42 be reviewed, and is anything preventing approval?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-008 · Timeline complete and no decision pending

Project Harbour Tower · Equipment CH-21 · Split development

**Additional raw records**

- AC-008-project — Project Harbour Tower. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-008-order — Purchase order PO-71 covers one CH-21 (Chiller) supplied by North Plant. Priya Shah is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-008-schedule — Lift or unload CH-21 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Cooling startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-008-responsibility — The owner purchases CH-21. West MEP installs it. North Plant provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-008-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-008-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-008-e1 — Carrier booking AB-17 matches CH-21, this project and site: site arrival confirmed 10 December at 07:00 IST. Receiving team and access are confirmed for 06:30. No other delivery prerequisite remains open.

**Expected interpretation and action**

The requested arrival and receiving details are already on file.

- Cue action — wait. Recipient — none.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "estimated", "earliest": "2026-12-10T07:00:00+05:30", "latest": "2026-12-10T07:00:00+05:30", "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — False. Gate — None.

## AC-009 · Partial order delivery

Project Harbour Tower · Equipment CH-21 · Split development

**Additional raw records**

- AC-009-project — Project Harbour Tower. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-009-order — Purchase order PO-71 covers one CH-21 (Chiller) supplied by North Plant. Priya Shah is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-009-schedule — Lift or unload CH-21 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Cooling startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-009-responsibility — The owner purchases CH-21. West MEP installs it. North Plant provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-009-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-009-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-009-e1 — Order line schedule: CH-21 requires unit plus mounting base MB-1. Site receipt confirms the unit only. Carrier confirms MB-1 remains at the factory.

**Expected interpretation and action**

A receipt for the unit leaves its required mounting base outstanding.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — When will mounting base MB-1 arrive for this order?.
- Clear only — no closure justified.
- Keep open — mounting_base, installation.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-010 · Delivery receipt matches

Project Harbour Tower · Equipment CH-21 · Split development

**Additional raw records**

- AC-010-project — Project Harbour Tower. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-010-order — Purchase order PO-71 covers one CH-21 (Chiller) supplied by North Plant. Priya Shah is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-010-schedule — Lift or unload CH-21 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Cooling startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-010-responsibility — The owner purchases CH-21. West MEP installs it. North Plant provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-010-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-010-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-010-e1 — Signed site receipt R-17 identifies CH-21, this project and site, received on 7 December at 08:40 IST. The startup technician booking has no supporting evidence.

**Expected interpretation and action**

Receipt completes delivery while startup remains unresolved.

- Cue action — close. Recipient — none.
- Question intent — none.
- Clear only — site_arrival.
- Keep open — technician_booking.
- Forecaster — {"status": "delivered", "earliest": null, "latest": null, "rule": "Receipt or completed transport evidence supports delivered. Exact receipt timestamp may be unknown. Startup is assessed separately."}.
- Human review — False. Gate — None.
