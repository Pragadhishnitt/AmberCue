# Technician booking

Each case resets to its own project snapshot. All records are synthetic.

## AC-031 · Correct date wrong unit

Project Quartz Data Hall · Equipment UPS-04 · Split development

**Additional raw records**

- AC-031-project — Project Quartz Data Hall. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-031-order — Purchase order PO-71 covers one UPS-04 (Uninterruptible power supply) supplied by Continuum Power. Ada Chen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-031-schedule — Lift or unload UPS-04 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. UPS startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-031-responsibility — The owner purchases UPS-04. VoltWorks installs it. Continuum Power provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-031-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-031-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-031-e1 — Supplier booking BK-2 names a different unit, UPS-04-B, at the required test date and time.

**Expected interpretation and action**

The booking does not match the target unit.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Resolve the mismatch or obtain a booking naming the target unit..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-032 · Correct unit wrong project

Project Quartz Data Hall · Equipment UPS-04 · Split development

**Additional raw records**

- AC-032-project — Project Quartz Data Hall. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-032-order — Purchase order PO-71 covers one UPS-04 (Uninterruptible power supply) supplied by Continuum Power. Ada Chen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-032-schedule — Lift or unload UPS-04 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. UPS startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-032-responsibility — The owner purchases UPS-04. VoltWorks installs it. Continuum Power provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-032-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-032-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-032-e1 — Booking BK-3 names UPS-04 but identifies a different project and address. Equipment tags are reused across the supplier's customers.

**Expected interpretation and action**

A shared tag does not overcome a different project and site.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Obtain the booking for this project and site..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-033 · Morning visit after test start

Project Quartz Data Hall · Equipment UPS-04 · Split development

**Additional raw records**

- AC-033-project — Project Quartz Data Hall. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-033-order — Purchase order PO-71 covers one UPS-04 (Uninterruptible power supply) supplied by Continuum Power. Ada Chen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-033-schedule — Lift or unload UPS-04 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. UPS startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-033-responsibility — The owner purchases UPS-04. VoltWorks installs it. Continuum Power provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-033-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-033-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-033-e1 — Supplier confirms technician for UPS-04, correct site, 15 December at 13:00 IST. Required startup begins 10:00 IST.

**Expected interpretation and action**

The visit starts after the required test.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Can the technician attend before the 10:00 startup or propose a feasible revised test slot?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-034 · Provisional slot

Project Quartz Data Hall · Equipment UPS-04 · Split validation

**Additional raw records**

- AC-034-project — Project Quartz Data Hall. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-034-order — Purchase order PO-71 covers one UPS-04 (Uninterruptible power supply) supplied by Continuum Power. Ada Chen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-034-schedule — Lift or unload UPS-04 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. UPS startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-034-responsibility — The owner purchases UPS-04. VoltWorks installs it. Continuum Power provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-034-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-034-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-034-e1 — Booking draft names UPS-04, the correct site and 15 December at 09:00, status provisional pending technician allocation.

**Expected interpretation and action**

A provisional slot lacks confirmed allocation.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Is the named unit's technician allocation now confirmed?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-035 · Confirmed visit later cancelled

Project Quartz Data Hall · Equipment UPS-04 · Split validation

**Additional raw records**

- AC-035-project — Project Quartz Data Hall. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-035-order — Purchase order PO-71 covers one UPS-04 (Uninterruptible power supply) supplied by Continuum Power. Ada Chen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-035-schedule — Lift or unload UPS-04 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. UPS startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-035-responsibility — The owner purchases UPS-04. VoltWorks installs it. Continuum Power provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-035-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-035-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-035-e1 — Earlier booking BK-5 confirmed UPS-04 for 15 December. Newer cancellation from the same verified supplier explicitly cancels BK-5. No replacement is given.

**Expected interpretation and action**

The cancellation supersedes the earlier booking.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — What replacement visit can meet the scheduled test?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-036 · Booking evidence matches

Project Quartz Data Hall · Equipment UPS-04 · Split validation

**Additional raw records**

- AC-036-project — Project Quartz Data Hall. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-036-order — Purchase order PO-71 covers one UPS-04 (Uninterruptible power supply) supplied by Continuum Power. Ada Chen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-036-schedule — Lift or unload UPS-04 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. UPS startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-036-responsibility — The owner purchases UPS-04. VoltWorks installs it. Continuum Power provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-036-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-036-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-036-e1 — Confirmed BK-6 names UPS-04, this project and site, an assigned technician and attendance at 09:00 IST on 15 December, before 10:00 test. Booking is current. Power release has no evidence.

**Expected interpretation and action**

The booking criterion is satisfied; power readiness still needs evidence.

- Cue action — close. Recipient — none.
- Question intent — none.
- Clear only — technician_booking.
- Keep open — power_release.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — False. Gate — None.

## AC-037 · Forwarded yes without context

Project Quartz Data Hall · Equipment UPS-04 · Split validation

**Additional raw records**

- AC-037-project — Project Quartz Data Hall. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-037-order — Purchase order PO-71 covers one UPS-04 (Uninterruptible power supply) supplied by Continuum Power. Ada Chen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-037-schedule — Lift or unload UPS-04 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. UPS startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-037-responsibility — The owner purchases UPS-04. VoltWorks installs it. Continuum Power provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-037-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-037-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-037-e1 — An isolated forwarded text says Yes confirmed. The equipment, original question, visit date and sender are absent.

**Expected interpretation and action**

The fragment cannot be attributed to a unit or booking.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Identify the original conversation and matching booking evidence..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-038 · One person double booked

Project Quartz Data Hall · Equipment UPS-04 · Split development

**Additional raw records**

- AC-038-project — Project Quartz Data Hall. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-038-order — Purchase order PO-71 covers one UPS-04 (Uninterruptible power supply) supplied by Continuum Power. Ada Chen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-038-schedule — Lift or unload UPS-04 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. UPS startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-038-responsibility — The owner purchases UPS-04. VoltWorks installs it. Continuum Power provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-038-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-038-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-038-e1 — Booking A assigns technician Arun to UPS-04 at this site 15 December at 09:00. Booking B assigns Arun to a distant site the same morning. Supplier confirms travel makes both impossible.

**Expected interpretation and action**

Named attendance conflicts across sites.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Which assigned technician will cover this project's visit without the conflict?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-039 · Technician booked but access unapproved

Project Quartz Data Hall · Equipment UPS-04 · Split validation

**Additional raw records**

- AC-039-project — Project Quartz Data Hall. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-039-order — Purchase order PO-71 covers one UPS-04 (Uninterruptible power supply) supplied by Continuum Power. Ada Chen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-039-schedule — Lift or unload UPS-04 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. UPS startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-039-responsibility — The owner purchases UPS-04. VoltWorks installs it. Continuum Power provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-039-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time. For this specific site the checklist additionally requires approved visitor access before a startup visit.
- AC-039-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-039-e1 — Current confirmed technician booking matches UPS-04 and time. Visitor/access request is pending with the site manager. Project checklist requires approved access.

**Expected interpretation and action**

Booking is supported but site access is the remaining blocker.

- Cue action — ask. Recipient — site-manager.
- Question intent — Can the startup technician's site access be approved before attendance?.
- Clear only — no closure justified.
- Keep open — site_access.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-040 · Suggested reschedule needs owner approval

Project Quartz Data Hall · Equipment UPS-04 · Split development

**Additional raw records**

- AC-040-project — Project Quartz Data Hall. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-040-order — Purchase order PO-71 covers one UPS-04 (Uninterruptible power supply) supplied by Continuum Power. Ada Chen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-040-schedule — Lift or unload UPS-04 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. UPS startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-040-responsibility — The owner purchases UPS-04. VoltWorks installs it. Continuum Power provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-040-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-040-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-040-e1 — Supplier can attend UPS-04 only 16 December. The project test is 15 December. Project manager has not approved a change.

**Expected interpretation and action**

A supplier availability proposal cannot change the project test date.

- Cue action — alert_internal. Recipient — site-manager.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — technician_booking.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — False. Gate — None.
