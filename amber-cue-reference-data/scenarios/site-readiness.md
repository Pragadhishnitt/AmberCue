# Site readiness

Each case resets to its own project snapshot. All records are synthetic.

## AC-041 · No receiving crew confirmation

Project Orchard Utility · Equipment P-18 · Split development

**Additional raw records**

- AC-041-project — Project Orchard Utility. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-041-order — Purchase order PO-71 covers one P-18 (Water pump) supplied by Flowcraft. Nikhil Sen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-041-schedule — Lift or unload P-18 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Pump wet test is scheduled on 15 December 2026 at 10:00 IST.
- AC-041-responsibility — The owner purchases P-18. Aqua Install installs it. Flowcraft provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-041-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-041-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-041-e1 — Carrier booking matches P-18 for the lift day. Site receiving crew is unconfirmed in the roster.

**Expected interpretation and action**

The site owns receiving labour and has not confirmed it.

- Cue action — ask. Recipient — site-manager.
- Question intent — Who will receive and unload the unit at the booked time?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-042 · Booked crane wrong capacity

Project Orchard Utility · Equipment P-18 · Split development

**Additional raw records**

- AC-042-project — Project Orchard Utility. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-042-order — Purchase order PO-71 covers one P-18 (Water pump) supplied by Flowcraft. Nikhil Sen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-042-schedule — Lift or unload P-18 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Pump wet test is scheduled on 15 December 2026 at 10:00 IST.
- AC-042-responsibility — The owner purchases P-18. Aqua Install installs it. Flowcraft provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-042-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time. This project's lift plan specifies a certified 40-tonne crane; adequacy of any substitute requires qualified review.
- AC-042-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-042-e1 — Project lift plan requires a certified 40-tonne crane for P-18. Booking names a 25-tonne crane. No revised lift plan is approved.

**Expected interpretation and action**

The booking conflicts with the project lift plan and needs qualified review.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Have the lift coordinator resolve the capacity mismatch..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-043 · Access dimensions conflict

Project Orchard Utility · Equipment P-18 · Split development

**Additional raw records**

- AC-043-project — Project Orchard Utility. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-043-order — Purchase order PO-71 covers one P-18 (Water pump) supplied by Flowcraft. Nikhil Sen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-043-schedule — Lift or unload P-18 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Pump wet test is scheduled on 15 December 2026 at 10:00 IST.
- AC-043-responsibility — The owner purchases P-18. Aqua Install installs it. Flowcraft provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-043-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-043-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-043-e1 — Approved logistics plan requires 3.2 metres clear access. Site report measures 2.8 metres on the proposed route. No alternate route has approval.

**Expected interpretation and action**

The recorded route conflicts with the logistics requirement.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Obtain a reviewed access arrangement before confirming receipt readiness..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-044 · Unloading responsibility omitted

Project Orchard Utility · Equipment P-18 · Split development

**Additional raw records**

- AC-044-project — Project Orchard Utility. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-044-order — Purchase order PO-71 covers one P-18 (Water pump) supplied by Flowcraft. Nikhil Sen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-044-schedule — Lift or unload P-18 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Pump wet test is scheduled on 15 December 2026 at 10:00 IST.
- AC-044-responsibility — Owner purchases P-18. Aqua Install installs it. Supplier excludes unloading. Unloading and receiving crew ownership are unallocated. Supplier provides startup technician.
- AC-044-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-044-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-044-e1 — PO identifies owner purchase and contractor installation. Supplier excludes unloading. No current document assigns unloading to an organisation.

**Expected interpretation and action**

Installation scope does not establish unloading ownership here.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Assign and record responsibility for unloading..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-045 · Installation completion missing

Project Orchard Utility · Equipment P-18 · Split development

**Additional raw records**

- AC-045-project — Project Orchard Utility. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-045-order — Purchase order PO-71 covers one P-18 (Water pump) supplied by Flowcraft. Nikhil Sen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-045-schedule — Lift or unload P-18 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Pump wet test is scheduled on 15 December 2026 at 10:00 IST.
- AC-045-responsibility — The owner purchases P-18. Aqua Install installs it. Flowcraft provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-045-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-045-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-045-e1 — Receipt for P-18 is signed. Installer says physical positioning is done but installation completion is not signed off. Completion is required before startup.

**Expected interpretation and action**

Positioning alone does not satisfy the project completion checkpoint.

- Cue action — ask. Recipient — installer-contact.
- Question intent — When will installation completion be signed off for startup?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "delivered", "earliest": null, "latest": null, "rule": "Receipt or completed transport evidence supports delivered. Exact receipt timestamp may be unknown. Startup is assessed separately."}.
- Human review — True. Gate — automation_off.

## AC-046 · Power release absent

Project Orchard Utility · Equipment P-18 · Split reserved_evaluation

**Additional raw records**

- AC-046-project — Project Orchard Utility. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-046-order — Purchase order PO-71 covers one P-18 (Water pump) supplied by Flowcraft. Nikhil Sen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-046-schedule — Lift or unload P-18 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Pump wet test is scheduled on 15 December 2026 at 10:00 IST.
- AC-046-responsibility — The owner purchases P-18. Aqua Install installs it. Flowcraft provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-046-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-046-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-046-e1 — Delivery and installation completion match P-18. Project checklist requires the installer's power-isolation release. No release is recorded.

**Expected interpretation and action**

A documented release is required before readiness can be evidenced.

- Cue action — ask. Recipient — installer-contact.
- Question intent — Can you provide the current power release for this unit?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "delivered", "earliest": null, "latest": null, "rule": "Receipt or completed transport evidence supports delivered. Exact receipt timestamp may be unknown. Startup is assessed separately."}.
- Human review — True. Gate — automation_off.

## AC-047 · Permit expired

Project Orchard Utility · Equipment P-18 · Split development

**Additional raw records**

- AC-047-project — Project Orchard Utility. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-047-order — Purchase order PO-71 covers one P-18 (Water pump) supplied by Flowcraft. Nikhil Sen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-047-schedule — Lift or unload P-18 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Pump wet test is scheduled on 15 December 2026 at 10:00 IST.
- AC-047-responsibility — The owner purchases P-18. Aqua Install installs it. Flowcraft provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-047-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-047-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-047-e1 — Permit PT-2 names the unit and work area but expires 14 December at 18:00. Startup is 15 December at 10:00. Site manager owns permit renewal in this project.

**Expected interpretation and action**

The supplied permit does not cover the scheduled activity.

- Cue action — ask. Recipient — site-manager.
- Question intent — Will an approved permit cover the actual startup window?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-048 · Test instrument certificate out of scope

Project Orchard Utility · Equipment P-18 · Split development

**Additional raw records**

- AC-048-project — Project Orchard Utility. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-048-order — Purchase order PO-71 covers one P-18 (Water pump) supplied by Flowcraft. Nikhil Sen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-048-schedule — Lift or unload P-18 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Pump wet test is scheduled on 15 December 2026 at 10:00 IST.
- AC-048-responsibility — The owner purchases P-18. Aqua Install installs it. Flowcraft provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-048-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-048-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-048-e1 — Test plan requires instrument calibration valid on 15 December. Certificate identifies a different instrument serial number from the booked instrument.

**Expected interpretation and action**

The certificate cannot evidence the instrument in use.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Provide matching instrument identification and current certificate..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-049 · Complete project checklist

Project Orchard Utility · Equipment P-18 · Split validation

**Additional raw records**

- AC-049-project — Project Orchard Utility. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-049-order — Purchase order PO-71 covers one P-18 (Water pump) supplied by Flowcraft. Nikhil Sen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-049-schedule — Lift or unload P-18 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Pump wet test is scheduled on 15 December 2026 at 10:00 IST.
- AC-049-responsibility — The owner purchases P-18. Aqua Install installs it. Flowcraft provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-049-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-049-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-049-e1 — Current verified records match P-18, this project and site: receipt R-4; installation signoff I-2; power release PR-3; technician booking BK-8 for 09:00 on 15 December; required test-document approval TD-9. Checklist register says these are all prerequisites for this sample test and none have changed.

**Expected interpretation and action**

All explicitly defined prerequisites for this sample test have matching evidence.

- Cue action — close. Recipient — none.
- Question intent — none.
- Clear only — site_arrival, installation_completion, power_release, technician_booking, test_documents.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "delivered", "earliest": null, "latest": null, "rule": "Receipt or completed transport evidence supports delivered. Exact receipt timestamp may be unknown. Startup is assessed separately."}.
- Human review — False. Gate — None.

## AC-050 · Readiness changes after confirmation

Project Orchard Utility · Equipment P-18 · Split development

**Additional raw records**

- AC-050-project — Project Orchard Utility. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-050-order — Purchase order PO-71 covers one P-18 (Water pump) supplied by Flowcraft. Nikhil Sen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-050-schedule — Lift or unload P-18 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Pump wet test is scheduled on 15 December 2026 at 10:00 IST.
- AC-050-responsibility — The owner purchases P-18. Aqua Install installs it. Flowcraft provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-050-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-050-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-050-e1 — Checklist was complete yesterday. Today the installer revoked power release PR-3 for P-18 pending repair. Other evidence remains current.

**Expected interpretation and action**

A revoked prerequisite reopens readiness without erasing other valid evidence.

- Cue action — ask. Recipient — installer-contact.
- Question intent — When can a new valid power release be issued?.
- Clear only — no closure justified.
- Keep open — power_release.
- Forecaster — {"status": "delivered", "earliest": null, "latest": null, "rule": "Receipt or completed transport evidence supports delivered. Exact receipt timestamp may be unknown. Startup is assessed separately."}.
- Human review — True. Gate — automation_off.
