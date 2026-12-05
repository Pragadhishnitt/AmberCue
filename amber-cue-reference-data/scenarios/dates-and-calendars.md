# Dates and calendars

Each case resets to its own project snapshot. All records are synthetic.

## AC-011 · IST must be resolved

Project Cedar Hospital · Equipment AHU-12 · Split validation

**Additional raw records**

- AC-011-project — Project Cedar Hospital. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-011-order — Purchase order PO-71 covers one AHU-12 (Air handling unit) supplied by Ventra Air. Leena Rao is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-011-schedule — Lift or unload AHU-12 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Air-system startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-011-responsibility — The owner purchases AHU-12. Eastline Mechanical installs it. Ventra Air provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-011-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-011-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-011-e1 — Supplier writes: ETA for AHU-12 is Thursday 09:00 IST. The sender operates in Dublin and has not defined IST or the reference date.

**Expected interpretation and action**

The supplier timezone abbreviation and date are ambiguous.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — What calendar date and UTC offset apply to the stated ETA?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-012 · Explicit offset conversion

Project Cedar Hospital · Equipment AHU-12 · Split development

**Additional raw records**

- AC-012-project — Project Cedar Hospital. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-012-order — Purchase order PO-71 covers one AHU-12 (Air handling unit) supplied by Ventra Air. Leena Rao is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-012-schedule — Lift or unload AHU-12 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Air-system startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-012-responsibility — The owner purchases AHU-12. Eastline Mechanical installs it. Ventra Air provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-012-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-012-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-012-e1 — Carrier confirms AHU-12 site arrival at 2026-12-10T02:00:00Z, which is 07:30 in Asia/Kolkata. The site booking is for 09:00 local. Receiving readiness has no confirmation.

**Expected interpretation and action**

Arrival precedes the lift, but the receiving team must be ready at 07:30.

- Cue action — ask. Recipient — site-manager.
- Question intent — Can receiving access and crew support the 07:30 local arrival?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "estimated", "earliest": "2026-12-10T07:30:00+05:30", "latest": "2026-12-10T07:30:00+05:30", "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-013 · Ambiguous numeric date

Project Cedar Hospital · Equipment AHU-12 · Split reserved_evaluation

**Additional raw records**

- AC-013-project — Project Cedar Hospital. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-013-order — Purchase order PO-71 covers one AHU-12 (Air handling unit) supplied by Ventra Air. Leena Rao is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-013-schedule — Lift or unload AHU-12 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Air-system startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-013-responsibility — The owner purchases AHU-12. Eastline Mechanical installs it. Ventra Air provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-013-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-013-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-013-e1 — Imported vendor schedule for AHU-12 has ETA 03/04/2027. Neither the sheet nor the supplier specifies its date format.

**Expected interpretation and action**

March 4 and April 3 cannot be distinguished.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Please confirm the ETA using a month name or ISO date..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-014 · Weekend is excluded by contract

Project Cedar Hospital · Equipment AHU-12 · Split development

**Additional raw records**

- AC-014-project — Project Cedar Hospital. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-014-order — Purchase order PO-71 covers one AHU-12 (Air handling unit) supplied by Ventra Air. Leena Rao is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-014-schedule — Lift or unload AHU-12 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Air-system startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-014-responsibility — The owner purchases AHU-12. Eastline Mechanical installs it. Ventra Air provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-014-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-014-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-014-e1 — Transit booking for AHU-12: leaves Friday 11 December at 08:00 IST. Transit is exactly 2 business days. Count the next business day as day 1. Business days are Monday through Friday with no holidays.

**Expected interpretation and action**

Arrival computes to Tuesday 15 December at 08:00, after the planned lift.

- Cue action — alert_internal. Recipient — site-manager.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "estimated", "earliest": "2026-12-15T08:00:00+05:30", "latest": "2026-12-15T08:00:00+05:30", "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — False. Gate — None.

## AC-015 · Calendar days explicitly include Sunday

Project Cedar Hospital · Equipment AHU-12 · Split development

**Additional raw records**

- AC-015-project — Project Cedar Hospital. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-015-order — Purchase order PO-71 covers one AHU-12 (Air handling unit) supplied by Ventra Air. Leena Rao is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-015-schedule — Lift or unload AHU-12 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Air-system startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-015-responsibility — The owner purchases AHU-12. Eastline Mechanical installs it. Ventra Air provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-015-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-015-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-015-e1 — Carrier: AHU-12 dispatches Saturday 12 December at 08:00 IST; fixed transit is 48 elapsed hours. Sunday counts.

**Expected interpretation and action**

Arrival is Monday 14 December at 08:00, after the planned lift.

- Cue action — alert_internal. Recipient — site-manager.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "estimated", "earliest": "2026-12-14T08:00:00+05:30", "latest": "2026-12-14T08:00:00+05:30", "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — False. Gate — None.

## AC-016 · This Friday without message date

Project Cedar Hospital · Equipment AHU-12 · Split development

**Additional raw records**

- AC-016-project — Project Cedar Hospital. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-016-order — Purchase order PO-71 covers one AHU-12 (Air handling unit) supplied by Ventra Air. Leena Rao is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-016-schedule — Lift or unload AHU-12 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Air-system startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-016-responsibility — The owner purchases AHU-12. Eastline Mechanical installs it. Ventra Air provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-016-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-016-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-016-e1 — Forwarded text fragment about AHU-12: We'll have it there this Friday. The original message timestamp was stripped and no other date identifies its week.

**Expected interpretation and action**

The week of Friday cannot be resolved from a forward without its timestamp.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — What exact date and arrival time did the Friday promise refer to?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-017 · Port arrival is not site arrival

Project Cedar Hospital · Equipment AHU-12 · Split development

**Additional raw records**

- AC-017-project — Project Cedar Hospital. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-017-order — Purchase order PO-71 covers one AHU-12 (Air handling unit) supplied by Ventra Air. Leena Rao is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-017-schedule — Lift or unload AHU-12 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Air-system startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-017-responsibility — The owner purchases AHU-12. Eastline Mechanical installs it. Ventra Air provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-017-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-017-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-017-e1 — Tracking record for AHU-12: 9 December ETA is arrival at Port Chennai. Customs clearance and inland haulage remain unbooked.

**Expected interpretation and action**

A port ETA omits customs and final transport to site.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — What are the customs and final-haul milestones and supported site ETA?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-018 · Site rejects early deliveries

Project Cedar Hospital · Equipment AHU-12 · Split reserved_evaluation

**Additional raw records**

- AC-018-project — Project Cedar Hospital. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-018-order — Purchase order PO-71 covers one AHU-12 (Air handling unit) supplied by Ventra Air. Leena Rao is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-018-schedule — Lift or unload AHU-12 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Air-system startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-018-responsibility — The owner purchases AHU-12. Eastline Mechanical installs it. Ventra Air provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-018-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-018-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-018-e1 — Carrier confirms AHU-12 arrives 10 December at 05:00 IST. Site access policy for that day starts at 08:00. Lift is 09:00; no holding or later slot is approved.

**Expected interpretation and action**

An early arrival cannot be received under the current access window.

- Cue action — ask. Recipient — site-manager.
- Question intent — Can an approved holding or later receiving arrangement be confirmed?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-019 · Relative weeks lack anchor

Project Cedar Hospital · Equipment AHU-12 · Split development

**Additional raw records**

- AC-019-project — Project Cedar Hospital. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-019-order — Purchase order PO-71 covers one AHU-12 (Air handling unit) supplied by Ventra Air. Leena Rao is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-019-schedule — Lift or unload AHU-12 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Air-system startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-019-responsibility — The owner purchases AHU-12. Eastline Mechanical installs it. Ventra Air provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-019-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-019-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-019-e1 — Vendor offer for AHU-12: delivery 6 to 8 weeks. Offer does not define whether this starts at PO, deposit, approval or fabrication release.

**Expected interpretation and action**

The lead-time duration has no starting milestone.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Which milestone starts the 6 to 8 weeks, and has it occurred?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-020 · Range is reversed

Project Cedar Hospital · Equipment AHU-12 · Split validation

**Additional raw records**

- AC-020-project — Project Cedar Hospital. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-020-order — Purchase order PO-71 covers one AHU-12 (Air handling unit) supplied by Ventra Air. Leena Rao is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-020-schedule — Lift or unload AHU-12 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Air-system startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-020-responsibility — The owner purchases AHU-12. Eastline Mechanical installs it. Ventra Air provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-020-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-020-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-020-e1 — Supplier schedule for AHU-12: earliest arrival 12 December; latest arrival 10 December. No explanatory note.

**Expected interpretation and action**

The supplied bounds contradict each other.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Please correct the earliest and latest arrival dates..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.
