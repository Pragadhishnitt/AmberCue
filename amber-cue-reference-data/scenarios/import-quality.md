# Import quality

Each case resets to its own project snapshot. All records are synthetic.

## AC-061 · Gate column lacks definition

Project Fern Terminal · Equipment LFT-02 · Split development

**Additional raw records**

- AC-061-project — Project Fern Terminal. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-061-order — Purchase order PO-71 covers one LFT-02 (Goods lift) supplied by Ascend Works. Ivy Morgan is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-061-schedule — The uploaded draft has LFT-02 lift 10 December 09:00; Gate 8 December noon is undefined. No confirmed decision deadline exists.
- AC-061-responsibility — The owner purchases LFT-02. Frame Install installs it. Ascend Works provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-061-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-061-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-061-e1 — Uploaded schedule row for LFT-02 says Gate = 8 December noon, but no legend defines it. The source is a draft and has not been reviewed.

**Expected interpretation and action**

An unlabeled gate cannot be published as a crane decision deadline.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Explain the Gate column and confirm its mapping..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-062 · Scanned page has no text

Project Fern Terminal · Equipment LFT-02 · Split development

**Additional raw records**

- AC-062-project — Project Fern Terminal. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-062-order — Purchase order PO-71 covers one LFT-02 (Goods lift) supplied by Ascend Works. Ivy Morgan is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-062-schedule — Lift or unload LFT-02 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Lift acceptance is scheduled on 15 December 2026 at 10:00 IST.
- AC-062-responsibility — Owner purchases and Frame Install installs LFT-02. Startup allocation is on unreadable page 2 and is unknown.
- AC-062-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-062-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-062-e1 — PDF extraction report: order page 2 contains a scan with no selectable text. It is said to contain the startup clause. OCR has not run.

**Expected interpretation and action**

The absent page text leaves the startup allocation unknown.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Provide readable text or a reviewed manual transcription..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-063 · Repeated headers are not equipment

Project Fern Terminal · Equipment LFT-02 · Split validation

**Additional raw records**

- AC-063-project — Project Fern Terminal. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-063-order — Purchase order PO-71 covers one LFT-02 (Goods lift) supplied by Ascend Works. Ivy Morgan is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-063-schedule — Lift or unload LFT-02 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Lift acceptance is scheduled on 15 December 2026 at 10:00 IST.
- AC-063-responsibility — The owner purchases LFT-02. Frame Install installs it. Ascend Works provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-063-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-063-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-063-e1 — CSV parser row 5 repeats Equipment,Activity,Date. Data rows 2 and 6 identify LFT-02. Header row has no unit values.

**Expected interpretation and action**

A repeated header should be excluded from candidate equipment records.

- Cue action — wait. Recipient — none.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — False. Gate — None.

## AC-064 · Different tags may be same unit

Project Fern Terminal · Equipment LFT-02 · Split development

**Additional raw records**

- AC-064-project — Project Fern Terminal. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-064-order — Purchase order PO-71 covers one LFT-02 (Goods lift) supplied by Ascend Works. Ivy Morgan is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-064-schedule — Lift or unload LFT-02 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Lift acceptance is scheduled on 15 December 2026 at 10:00 IST.
- AC-064-responsibility — The owner purchases LFT-02. Frame Install installs it. Ascend Works provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-064-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-064-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-064-e1 — PO names LFT-02. Schedule names LFT-02-REV. No alias or revision mapping is approved.

**Expected interpretation and action**

A similar-looking tag is insufficient for a confirmed link.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Confirm whether the schedule tag is an approved alias for this unit..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-065 · Blank means no evidence

Project Fern Terminal · Equipment LFT-02 · Split development

**Additional raw records**

- AC-065-project — Project Fern Terminal. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-065-order — Purchase order PO-71 covers one LFT-02 (Goods lift) supplied by Ascend Works. Ivy Morgan is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-065-schedule — Lift or unload LFT-02 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Lift acceptance is scheduled on 15 December 2026 at 10:00 IST.
- AC-065-responsibility — Owner purchases LFT-02. Frame Install installs it. Startup owner is blank.
- AC-065-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-065-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-065-e1 — CSV startup owner field for LFT-02 is blank. Notes contain no startup assignment. Installer field names Frame Install.

**Expected interpretation and action**

A blank responsibility field remains unknown.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Identify who owns startup labour..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-066 · Cancelled spreadsheet row

Project Fern Terminal · Equipment LFT-02 · Split reserved_evaluation

**Additional raw records**

- AC-066-project — Project Fern Terminal. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-066-order — Purchase order PO-71 covers one LFT-02 (Goods lift) supplied by Ascend Works. Ivy Morgan is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-066-schedule — Lift or unload LFT-02 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Lift acceptance is scheduled on 15 December 2026 at 10:00 IST.
- AC-066-responsibility — The owner purchases LFT-02. Frame Install installs it. Ascend Works provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-066-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-066-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-066-e1 — CSV has current row LFT-02, status active, lift 10 December. Another row LFT-02, lift 5 December, status cancelled. Both statuses are explicit.

**Expected interpretation and action**

The cancelled row must not supersede the active schedule.

- Cue action — wait. Recipient — none.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — False. Gate — None.

## AC-067 · ETA field mixes milestones

Project Fern Terminal · Equipment LFT-02 · Split development

**Additional raw records**

- AC-067-project — Project Fern Terminal. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-067-order — Purchase order PO-71 covers one LFT-02 (Goods lift) supplied by Ascend Works. Ivy Morgan is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-067-schedule — Lift or unload LFT-02 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Lift acceptance is scheduled on 15 December 2026 at 10:00 IST.
- AC-067-responsibility — The owner purchases LFT-02. Frame Install installs it. Ascend Works provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-067-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-067-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-067-e1 — Spreadsheet column ETA includes one row labelled Port for LFT-02 and another labelled Site for ALT-6. No site ETA exists for LFT-02.

**Expected interpretation and action**

The ETA must retain its location-specific milestone.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — What is the site ETA after the port milestone?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-068 · Only page one parsed

Project Fern Terminal · Equipment LFT-02 · Split development

**Additional raw records**

- AC-068-project — Project Fern Terminal. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-068-order — Purchase order PO-71 covers one LFT-02 (Goods lift) supplied by Ascend Works. Ivy Morgan is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-068-schedule — Lift or unload LFT-02 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Lift acceptance is scheduled on 15 December 2026 at 10:00 IST.
- AC-068-responsibility — The owner purchases LFT-02. Frame Install installs it. Ascend Works provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-068-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-068-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-068-e1 — Import processing log marks page 1 complete and page 2 failed. Page 2 is the only source for the quoted receipt. No other receipt evidence exists.

**Expected interpretation and action**

The project cannot claim delivery based on an unparsed receipt page.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Review or re-upload the failed receipt page..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-069 · Conflicting totals

Project Fern Terminal · Equipment LFT-02 · Split validation

**Additional raw records**

- AC-069-project — Project Fern Terminal. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-069-order — Purchase order PO-71 covers one LFT-02 (Goods lift) supplied by Ascend Works. Ivy Morgan is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-069-schedule — Lift or unload LFT-02 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Lift acceptance is scheduled on 15 December 2026 at 10:00 IST.
- AC-069-responsibility — The owner purchases LFT-02. Frame Install installs it. Ascend Works provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-069-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-069-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-069-e1 — PO line quantity for required mounting bases is 4. Packing list includes 3, and signed receipt records 3. The unit itself arrived. No approved quantity revision exists.

**Expected interpretation and action**

The original required quantity is not fully evidenced as delivered.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Confirm the missing fourth mounting base and its arrival plan..
- Clear only — no closure justified.
- Keep open — mounting_base.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-070 · Manager leaves explicit questions

Project Fern Terminal · Equipment LFT-02 · Split validation

**Additional raw records**

- AC-070-project — Project Fern Terminal. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-070-order — Purchase order PO-71 covers one LFT-02 (Goods lift) supplied by Ascend Works. Ivy Morgan is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-070-schedule — Lift or unload LFT-02 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Lift acceptance is scheduled on 15 December 2026 at 10:00 IST.
- AC-070-responsibility — Owner buys LFT-02; Frame Install installs it. The confirmed draft explicitly leaves startup owner unknown.
- AC-070-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-070-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-070-e1 — Import review confirms unit and vendor but explicitly leaves arrival and startup owner unanswered. Manager confirms this incomplete draft version.

**Expected interpretation and action**

Confirmed publication can retain explicit missing fields.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Identify the startup owner while retaining arrival as unknown..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.
