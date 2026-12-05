# Decision boundary cases

Each case resets to its own project snapshot. All records are synthetic.

## AC-111 · Low extraction confidence safe question

Project Seabird Warehouse · Equipment FAN-22 · Split validation

**Additional raw records**

- AC-111-project — Project Seabird Warehouse. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-111-order — Purchase order PO-71 covers one FAN-22 (Extraction fan) supplied by Freshflow. Asha Iyer is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-111-schedule — Lift or unload FAN-22 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Ventilation test is scheduled on 15 December 2026 at 10:00 IST.
- AC-111-responsibility — The owner purchases FAN-22. Duct Install installs it. Freshflow provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-111-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-111-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-111-e1 — Email definitely refers to FAN-22 and verified supplier. Its date phrase late next week is imprecise, but unit and recipient are unambiguous.

**Expected interpretation and action**

An unknown arrival date supports a precise question to an identified person.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — What exact site-arrival window does late next week mean?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-112 · No reachable verified supplier contact

Project Seabird Warehouse · Equipment FAN-22 · Split development

**Additional raw records**

- AC-112-project — Project Seabird Warehouse. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-112-order — PO-71 covers FAN-22 supplied by Freshflow. The contact block is blank; there is no verified supplier recipient.
- AC-112-schedule — Lift or unload FAN-22 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Ventilation test is scheduled on 15 December 2026 at 10:00 IST.
- AC-112-responsibility — The owner purchases FAN-22. Duct Install installs it. Freshflow provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-112-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-112-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-112-e1 — PO names Freshflow, but the contact block is blank and no verified channel is recorded. Incoming forwarded reply has an unverified address.

**Expected interpretation and action**

Outreach needs a verified recipient before it can be queued.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Identify a verified supplier contact..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-113 · Readiness claim without checklist

Project Seabird Warehouse · Equipment FAN-22 · Split reserved_evaluation

**Additional raw records**

- AC-113-project — Project Seabird Warehouse. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-113-order — Purchase order PO-71 covers one FAN-22 (Extraction fan) supplied by Freshflow. Asha Iyer is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-113-schedule — Lift or unload FAN-22 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Ventilation test is scheduled on 15 December 2026 at 10:00 IST.
- AC-113-responsibility — The owner purchases FAN-22. Duct Install installs it. Freshflow provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-113-acceptance — No startup readiness checklist has been provided for this project.
- AC-113-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-113-e1 — Site chat says Everything is ready for FAN-22. No project startup checklist or attached confirmations exist.

**Expected interpretation and action**

A general assertion lacks the defined scope and evidence for full readiness.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Identify the required checkpoints and their confirmations..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-114 · Absence of booking is not cancellation

Project Seabird Warehouse · Equipment FAN-22 · Split development

**Additional raw records**

- AC-114-project — Project Seabird Warehouse. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-114-order — Purchase order PO-71 covers one FAN-22 (Extraction fan) supplied by Freshflow. Asha Iyer is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-114-schedule — Lift or unload FAN-22 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Ventilation test is scheduled on 15 December 2026 at 10:00 IST.
- AC-114-responsibility — The owner purchases FAN-22. Duct Install installs it. Freshflow provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-114-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-114-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-114-e1 — Booking register has no current entry for FAN-22. No supplier message says a booking was cancelled or refused.

**Expected interpretation and action**

No record means no evidence, rather than an evidenced cancellation.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Is a technician visit booked, and can you provide its details?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-115 · Readiness confirmation is scoped to stage

Project Seabird Warehouse · Equipment FAN-22 · Split development

**Additional raw records**

- AC-115-project — Project Seabird Warehouse. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-115-order — Purchase order PO-71 covers one FAN-22 (Extraction fan) supplied by Freshflow. Asha Iyer is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-115-schedule — Lift or unload FAN-22 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Ventilation test is scheduled on 15 December 2026 at 10:00 IST.
- AC-115-responsibility — The owner purchases FAN-22. Duct Install installs it. Freshflow provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-115-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-115-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-115-e1 — Manager states FAN-22 is ready to unload. The message does not mention installation completion or startup. Startup evidence is absent.

**Expected interpretation and action**

Unload readiness cannot establish technician attendance or commissioning readiness.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Can you provide the startup technician booking?.
- Clear only — no closure justified.
- Keep open — technician_booking.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-116 · Contact cap differs by approved policy

Project Seabird Warehouse · Equipment FAN-22 · Split development

**Additional raw records**

- AC-116-project — Project Seabird Warehouse. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-116-order — Purchase order PO-71 covers one FAN-22 (Extraction fan) supplied by Freshflow. Asha Iyer is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-116-schedule — Lift or unload FAN-22 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Ventilation test is scheduled on 15 December 2026 at 10:00 IST.
- AC-116-responsibility — The owner purchases FAN-22. Duct Install installs it. Freshflow provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-116-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-116-policy — Current workspace Auto Follow-Ups is False; project mode is on; paused is False. Contact interval is 48 simulated hours and unanswered cap is 1. Workflow flags are {"contact_interval_hours": 48, "unanswered_contact_cap": 1, "evidence_revision": 7, "review_version": 1}.
- AC-116-e1 — This project's approved policy allows 48 hours between contacts and one unanswered contact. A question was sent 30 hours ago and remains unanswered. Site decision is approaching.

**Expected interpretation and action**

Use the configured project limit and route the approaching decision internally.

- Cue action — alert_internal. Recipient — site-manager.
- Question intent — none.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — False. Gate — None.

## AC-117 · Human declines this draft only

Project Seabird Warehouse · Equipment FAN-22 · Split reserved_evaluation

**Additional raw records**

- AC-117-project — Project Seabird Warehouse. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-117-order — Purchase order PO-71 covers one FAN-22 (Extraction fan) supplied by Freshflow. Asha Iyer is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-117-schedule — Lift or unload FAN-22 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Ventilation test is scheduled on 15 December 2026 at 10:00 IST.
- AC-117-responsibility — The owner purchases FAN-22. Duct Install installs it. Freshflow provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-117-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-117-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-117-e1 — Manager declined one proposed email for FAN-22, saying it asks the wrong thing. The factual arrival issue remains unresolved and has no replacement approval.

**Expected interpretation and action**

Declining an ask does not resolve the underlying blocker.

- Cue action — request_review. Recipient — site-manager.
- Question intent — Review a revised question against the remaining missing fact..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — uncertain_evidence_or_identity.

## AC-118 · One answer resolves two duplicate findings

Project Seabird Warehouse · Equipment FAN-22 · Split development

**Additional raw records**

- AC-118-project — Project Seabird Warehouse. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-118-order — Purchase order PO-71 covers one FAN-22 (Extraction fan) supplied by Freshflow. Asha Iyer is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-118-schedule — Lift or unload FAN-22 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Ventilation test is scheduled on 15 December 2026 at 10:00 IST.
- AC-118-responsibility — The owner purchases FAN-22. Duct Install installs it. Freshflow provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-118-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-118-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-118-e1 — Two findings ask the exact same FAN-22 site arrival question. One current verified carrier booking answers both; no independent missing field remains.

**Expected interpretation and action**

The evidence resolves both duplicate arrival findings without new outreach.

- Cue action — close. Recipient — none.
- Question intent — none.
- Clear only — duplicate_arrival_finding_1, duplicate_arrival_finding_2.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — False. Gate — None.

## AC-119 · A future confirmation is not yet known

Project Seabird Warehouse · Equipment FAN-22 · Split development

**Additional raw records**

- AC-119-project — Project Seabird Warehouse. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-119-order — Purchase order PO-71 covers one FAN-22 (Extraction fan) supplied by Freshflow. Asha Iyer is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-119-schedule — Lift or unload FAN-22 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Ventilation test is scheduled on 15 December 2026 at 10:00 IST.
- AC-119-responsibility — The owner purchases FAN-22. Duct Install installs it. Freshflow provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-119-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-119-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-119-e1 — Event store metadata says a later booking email will arrive tomorrow. The email body is not available at the current as-of time. Current technician booking remains unsupported.

**Expected interpretation and action**

Only evidence available at the snapshot can support the decision.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Provide current technician booking evidence..
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.

## AC-120 · A date beyond decision deadline still useful internally

Project Seabird Warehouse · Equipment FAN-22 · Split validation

**Additional raw records**

- AC-120-project — Project Seabird Warehouse. Timezone Asia/Kolkata. Snapshot 7 December 2026 at 09:00 IST.
- AC-120-order — Purchase order PO-71 covers one FAN-22 (Extraction fan) supplied by Freshflow. Asha Iyer is the verified supplier procurement contact. Only this project and equipment may be acted on.
- AC-120-schedule — Lift or unload FAN-22 on 10 December 2026 at 09:00 IST. Last free change to the booking is 8 December 2026 at 12:00 IST. Ventilation test is scheduled on 15 December 2026 at 10:00 IST.
- AC-120-responsibility — The owner purchases FAN-22. Duct Install installs it. Freshflow provides a manufacturer startup technician, books the visit and supplies evidence for this equipment and the scheduled test. The site manager owns unloading access and receiving crew. The installer owns installation completion and the power-isolation release.
- AC-120-acceptance — This sample project's startup checklist requires a matching receipt, installer completion, power release, named technician booking and the required test documents. Evidence for one checkpoint clears only that checkpoint. Each booking must match project, unit, site and required time.
- AC-120-policy — Current workspace Auto Follow-Ups is False; project mode is inherit; paused is False. Contact interval is 24 simulated hours and unanswered cap is 2. Workflow flags are {"contact_interval_hours": 24, "unanswered_contact_cap": 2, "evidence_revision": 7, "review_version": 1}.
- AC-120-e1 — Supplier offers an arrival clarification call on 9 December. The last free crane rebooking decision is 8 December noon, and supplier's verified contact is reachable now.

**Expected interpretation and action**

A later meeting misses the last useful decision time.

- Cue action — ask. Recipient — vendor-contact.
- Question intent — Can you confirm arrival before 8 December noon so the crane decision can still change?.
- Clear only — no closure justified.
- Keep open — any other unevidenced prerequisite.
- Forecaster — {"status": "insufficient_evidence", "earliest": null, "latest": null, "rule": "Report only supported bounds. An unsupported date remains unknown; no unprovided historical prior is available."}.
- Human review — True. Gate — automation_off.
