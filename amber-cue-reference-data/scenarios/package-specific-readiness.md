# Package-specific readiness

Each case resets to its own project snapshot. All records are synthetic.

## AC-101 · UPS batteries absent

Project Quartz Data Hall · Equipment UPS-04 · Split development

**Additional raw records**

- AC-101-project — Project Quartz Data Hall. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-101-order — Purchase order PO-71 covers one UPS-04 (Uninterruptible power supply) supplied by Continuum Power. Ada Chen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-101-schedule — Lift or unload UPS-04 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. UPS startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-101-responsibility — The owner purchases UPS-04. VoltWorks installs it. Continuum Power provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-101-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-101-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-101-e1 — Project UPS acceptance plan requires both cabinet and battery strings BS-1. Receipt identifies cabinet UPS-04; battery strings are not received and supplier confirms they remain at the depot.

**Expected interpretation and action**

Cabinet delivery does not satisfy the battery prerequisite.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — When will the required BS-1 battery strings arrive?.
- Clear only — no closure justified.
- Keep open — battery_strings.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-102 · Generator fuel owned by site

Project Meadow Campus · Equipment GEN-03 · Split validation

**Additional raw records**

- AC-102-project — Project Meadow Campus. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-102-order — Purchase order PO-71 covers one GEN-03 (Standby generator) supplied by Prime Engine. Omar Aziz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-102-schedule — Lift or unload GEN-03 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Generator commissioning is scheduled on 15 December 2026 at 10:00 IST.
- AC-102-responsibility — The owner purchases GEN-03. Gridline Services installs it. Prime Engine provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-102-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time. For this generator test the site manager must also evidence fuel readiness.
- AC-102-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-102-e1 — Project startup checklist for GEN-03 requires fuel before the test. Site manager is explicitly responsible. Fuel delivery has not been booked.

**Expected interpretation and action**

The documented prerequisite belongs to the site team.

- Cue action — ask. Recipient — site-manager.
- Question intent — When will the required fuel delivery be booked and confirmed?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-103 · Pump wet test needs water

Project Orchard Utility · Equipment P-18 · Split development

**Additional raw records**

- AC-103-project — Project Orchard Utility. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-103-order — Purchase order PO-71 covers one P-18 (Water pump) supplied by Flowcraft. Nikhil Sen is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-103-schedule — Lift or unload P-18 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Pump wet test is scheduled on 15 December 2026 at 10:00 IST.
- AC-103-responsibility — The owner purchases P-18. Aqua Install installs it. Flowcraft provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-103-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time. For this pump wet test the installer must also evidence filling and flushing.
- AC-103-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-103-e1 — Project wet-test plan for P-18 requires a filled and flushed circuit. Installer owns the fill and flush. Current record says flushing incomplete.

**Expected interpretation and action**

The installation prerequisite is explicitly incomplete.

- Cue action — ask. Recipient — installer-contact.
- Question intent — When will the fill-and-flush record be available for the scheduled test?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-104 · Transformer release report missing

Project Birch Substation · Equipment TX-09 · Split validation

**Additional raw records**

- AC-104-project — Project Birch Substation. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-104-order — Purchase order PO-71 covers one TX-09 (Transformer) supplied by Coreline. Rosa Diaz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-104-schedule — Lift or unload TX-09 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Transformer energization is scheduled on 15 December 2026 at 10:00 IST.
- AC-104-responsibility — The owner purchases TX-09. Bay Electrical installs it. Coreline provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-104-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-104-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-104-e1 — Project energization checklist for TX-09 requires the supplier's specified release report. Report register has no approved copy. No technical acceptance criterion is provided beyond this requirement.

**Expected interpretation and action**

A project-required report is missing.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Please provide the required approved release report for this unit..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-105 · BMS point list wrong revision

Project Maple Complex · Equipment BMS-06 · Split reserved_evaluation

**Additional raw records**

- AC-105-project — Project Maple Complex. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-105-order — Purchase order PO-71 covers one BMS-06 (Building controls panel) supplied by Signal Systems. Maya Cole is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-105-schedule — Lift or unload BMS-06 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Controls integration is scheduled on 15 December 2026 at 10:00 IST.
- AC-105-responsibility — The owner purchases BMS-06. Control Link installs it. Signal Systems provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-105-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-105-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-105-e1 — Controls integration plan requires points list revision C for BMS-06. Supplied document is revision A. Project change register explicitly makes C current.

**Expected interpretation and action**

The current integration prerequisite has not been supplied.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Please supply points list revision C for this unit..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-106 · Lift inspection booking absent

Project Fern Terminal · Equipment LFT-02 · Split development

**Additional raw records**

- AC-106-project — Project Fern Terminal. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-106-order — Purchase order PO-71 covers one LFT-02 (Goods lift) supplied by Ascend Works. Ivy Morgan is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-106-schedule — Lift or unload LFT-02 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Lift acceptance is scheduled on 15 December 2026 at 10:00 IST.
- AC-106-responsibility — The owner purchases LFT-02. Frame Install installs it. Ascend Works provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-106-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-106-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-106-e1 — Project handover plan requires a scheduled third-party inspection before acceptance of LFT-02. Owner representative is explicitly assigned the booking. No slot is confirmed.

**Expected interpretation and action**

The owner-assigned inspection step remains open.

- Cue action — ask. Recipient — owner-contact.
- Question intent — What confirmed inspection slot supports the planned handover?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-107 · Software licence blocks startup

Project Maple Complex · Equipment BMS-06 · Split reserved_evaluation

**Additional raw records**

- AC-107-project — Project Maple Complex. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-107-order — Purchase order PO-71 covers one BMS-06 (Building controls panel) supplied by Signal Systems. Maya Cole is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-107-schedule — Lift or unload BMS-06 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Controls integration is scheduled on 15 December 2026 at 10:00 IST.
- AC-107-responsibility — The owner purchases BMS-06. Control Link installs it. Signal Systems provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-107-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-107-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-107-e1 — Project checklist says the vendor must supply an activated controller licence for BMS-06. Vendor has delivered hardware but activation record remains pending.

**Expected interpretation and action**

Hardware receipt leaves the licence prerequisite unresolved.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — When will the controller licence be activated and evidenced for this unit?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-108 · Training slot is not commissioning

Project Cedar Hospital · Equipment AHU-12 · Split reserved_evaluation

**Additional raw records**

- AC-108-project — Project Cedar Hospital. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-108-order — Purchase order PO-71 covers one AHU-12 (Air handling unit) supplied by Ventra Air. Leena Rao is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-108-schedule — Lift or unload AHU-12 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Air-system startup is scheduled on 15 December 2026 at 10:00 IST.
- AC-108-responsibility — The owner purchases AHU-12. Eastline Mechanical installs it. Ventra Air provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-108-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-108-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-108-e1 — Supplier provides a user-training attendance certificate for AHU-12. Required evidence is a commissioning completion report. Project plan lists these as separate activities.

**Expected interpretation and action**

A training certificate does not satisfy commissioning evidence.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Please provide the commissioning completion report or its outstanding status..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-109 · Hold point awaits engineer

Project Birch Substation · Equipment TX-09 · Split reserved_evaluation

**Additional raw records**

- AC-109-project — Project Birch Substation. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-109-order — Purchase order PO-71 covers one TX-09 (Transformer) supplied by Coreline. Rosa Diaz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-109-schedule — Lift or unload TX-09 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Transformer energization is scheduled on 15 December 2026 at 10:00 IST.
- AC-109-responsibility — The owner purchases TX-09. Bay Electrical installs it. Coreline provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-109-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time. Engineer release of hold point HP-2 is additionally required for this installation.
- AC-109-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-109-e1 — Approved plan for TX-09: installation may proceed only after engineer releases hold point HP-2. Supplier delivery and all transport records are complete. HP-2 status remains awaiting engineer.

**Expected interpretation and action**

A site engineering release is the remaining dependency.

- Cue action — ask. Recipient — engineer.
- Question intent — What is needed to release HP-2 before installation?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "delivered", "earliest": null, "latest": null, "rule": "Receipt or completed transport evidence supports delivered. Exact receipt timestamp may be unknown. Startup is assessed separately."}.
- Human review — True. Gate — automation_off.

## AC-110 · Temporary power requires an approved plan

Project Meadow Campus · Equipment GEN-03 · Split development

**Additional raw records**

- AC-110-project — Project Meadow Campus. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-110-order — Purchase order PO-71 covers one GEN-03 (Standby generator) supplied by Prime Engine. Omar Aziz is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-110-schedule — Lift or unload GEN-03 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Generator commissioning is scheduled on 15 December 2026 at 10:00 IST.
- AC-110-responsibility — The owner purchases GEN-03. Gridline Services installs it. Prime Engine provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-110-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-110-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-110-e1 — Installer proposes temporary power to start GEN-03. Project plan requires engineer approval for that substitution. No approval or revised method is on file.

**Expected interpretation and action**

A proposed workaround cannot satisfy readiness without the required approval.

- Cue action — request_review. Recipient — engineer.
- Question intent — Review the proposed temporary-power method before changing readiness..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.
