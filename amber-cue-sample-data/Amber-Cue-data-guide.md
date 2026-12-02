# What data goes into Amber Cue?

A project manager can start with **Option A · Explore a sample** or **Option B · Upload my project**. Both end with a private project containing equipment, contacts, site activities, responsibilities and links to the evidence behind each fact. The difference is who prepares those records.

| | Option A · Prepared Alpha | Option B · Uploaded Beta |
|---|---|---|
| What the manager provides | Nothing. Select **Explore sample project**. | Create Beta, set timezone to Asia/Kolkata and upload the supplied PDF and CSV. |
| What Amber starts with | A reviewed snapshot, including the original messages and source documents. | Original files. Python reads the text and cells. The AI proposes how they fit together. |
| When Cue can use the data | On opening the prepared project. | After the manager reviews and confirms the draft. |
| What the team can test | Does Cue ask the right question and handle the next reply? | Can the importer recover facts, cite them, flag ambiguity and publish a corrected project? |

All names, orders, messages, dates and outcomes in this pack are synthetic. The JSON files are prepared examples and expected results. They are usable before a live model or backend exists.

## What one project needs

| Record | Example | Why Amber needs it |
|---|---|---|
| Equipment and order | Chiller CH-01 on PO-A17 | Match a message to the right unit. |
| Supplier and contact | North Plant, Priya Shah, email | Identify who can answer. |
| Statement and condition | “Targeting Friday, pending factory test.” | Preserve what the supplier actually promised and how certain it is. |
| Site activity and decision deadline | Friday lift at 9 a.m., crane rebooking closes Wednesday noon | Decide when an answer can still change the plan. |
| Responsibility and confirmation | Supplier owes a technician. A booking must identify the unit and test time. | Distinguish an obligation from proof it has been fulfilled. |
| Evidence | PO page 1, schedule row 2 and column, supplier message ID, or dated user correction | Let the manager inspect why a value is in the project. |

An unknown can remain an open question. Every source locator belongs to one project. A supplier target, a scheduled site activity and a completed delivery can have different dates and meanings.

## Option A · What is already loaded in Project Alpha?

**Starting snapshot:** 1 December 2026, 9 a.m. IST. The sample opens with Auto Follow-Ups off. The backend copies the fixtures into the user’s private project and scopes the source links to that copy.

| Known at the start | Source |
|---|---|
| CH-01 is a chiller. Priya Shah at North Plant handles supplier follow-ups. | Alpha purchase order, page 1 |
| Priya’s CH-01 message says “Targeting Friday, pending factory test.” | Supplier message `supplier-1` |
| The chiller lift is Fri 4 Dec, 9 a.m. The last time to change the crane booking is Wed 2 Dec, noon. | Alpha schedule, row 2, `starts_at` and `change_by` |
| Pump P-02 is targeting 3 Dec after a one-day slip. Installation is on 18 Dec. | Pump message and Alpha schedule, row 3 |
| The owner purchases CH-01, West MEP installs it, and North Plant owes the startup technician. The test is Fri 11 Dec, 9 a.m. | Alpha purchase order, page 1, and schedule, row 4 |

**What Cue should do first.** The pump has a reported slip, but the chiller decision expires sooner. Cue should ask Priya whether Friday means factory dispatch or arrival before the booked lift. The arrival forecast stays unknown. Amber shows the draft for approval.

**Why later replies live in another file.** The starting snapshot contains only what Amber knows on 1 Dec at 9 a.m. Advance Alpha’s simulated clock and inject each reply when due.

| Later evidence | Expected effect |
|---|---|
| “Friday means dispatch … targeting arrival on Monday 7 December.” | Friday’s lift is at risk. Alert the site manager before rebooking closes. Monday is still a target. |
| “Signed site receipt … CH-01 was received on site.” | Delivery is complete. The technician booking is still open. |
| “Booking T-902 confirmed for CH-02 startup …” | Wrong unit. Keep CH-01 open and surface the mismatch for review. |
| “Booking T-903 confirmed for CH-01 startup on 11 December 2026 at 09:00 IST.” | Clear the technician-booking blocker. Other commissioning requirements retain their own status. |

**Files.** [Initial project snapshot](option-a-alpha/initial-snapshot.json) · [Purchase order](option-a-alpha/evidence/alpha-order.pdf) · [Site schedule](option-a-alpha/evidence/alpha-site-schedule.csv) · [Supplier replies to replay](option-a-alpha/replay-replies.json) · [Expected decisions for testing](option-a-alpha/answer-key.json). The snapshot groups existing v1 records for loading. The snapshot wrapper is a fixture format. Each replay entry contains a simulated clock time and a `reply` body for the demo reply endpoint.

## Option B · What does a manager upload for Beta?

Upload the **two files in option-b-beta/upload**. The `expected` folder is the team’s answer key and stays outside the model input.

**File 1 · Purchase order plus supplier correspondence.** Page 1 identifies order PO-B204, one air handling unit AHU-07, supplier Ventra Air Systems, contact Leena Rao, and installer Eastline Mechanical. Page 2 contains a dated supplier email with the subject “AHU-07 / dispatch update” and the sentence “Targeting factory dispatch on 9 December, pending the fan test.”

**File 2 · Site schedule.** The first CSV row contains column names. These are its two data rows, shown here in local time for readability.

| Plant tag | Site task | Starts (IST) | Gate (IST) |
|---|---|---|---|
| AHU-07 | Roof lift | 12 Dec 2026, 9 a.m. | 10 Dec 2026, noon |
| AHU-07 | Startup test | 16 Dec 2026, 10 a.m. | *(blank)* |

### What Python, the AI and the manager each do

1. **Python preserves the evidence.** Store the original files under Beta. Extract PDF text with page numbers. Read the CSV headers and cells with row and column positions. Give each source a stable ID.
2. **The AI proposes project records.** Send relevant extracts through the saved Portkey ingestion Config. Match `Plant tag` to equipment ID, link both schedule rows to AHU-07, and propose a conditional factory-dispatch record from page 2. The word “Gate” has no definition in the uploaded files.
3. **Python validates the proposal.** Check that every cited excerpt exists on the indicated page or in the specified cell. Check that referenced IDs belong to Beta. Preserve uncertain mappings, conflicting facts and open questions in the editable draft.
4. **The manager reviews.** Display the raw value for Gate and ask what it means. In this example the manager says “For the roof lift, Gate means the last time to change the crane booking.” Record that clarification as dated manual evidence. The manager can leave the startup owner and site arrival unresolved.
5. **Amber publishes the reviewed revision.** In these fixtures the draft is v1, saving the edit yields v2 and confirmation of v2 produces the confirmed v3 view. Cue can now use the 10 Dec deadline. Its next useful question to Leena is whether the unit will arrive before the 12 Dec lift.

### Raw evidence → expected draft → confirmed project

| Source as uploaded | Editable draft | After manager confirmation |
|---|---|---|
| PO page 1: “Eastline Mechanical will install AHU-07.” | Installer = Eastline Mechanical. Startup technician owner = unknown. | Installer retained. Startup owner remains an open question. |
| Supplier email page 2: “Targeting factory dispatch on 9 December, pending the fan test.” | Milestone = factory dispatch. Qualifier = targeted. Condition = fan test. Site arrival = unknown. | The conditional target is retained. No arrival time is inferred. |
| CSV row 2, `Starts (IST)`: 12 Dec, 9 a.m. | Roof lift scheduled for AHU-07. | Site activity retained with a cell citation. |
| CSV row 2, `Gate (IST)`: 10 Dec, noon | Raw value retained. Column mapping unresolved. | Crane-rebooking deadline = 10 Dec, noon. Sources = original CSV cell and the manager’s clarification. |

Here is one complete `DraftRecord` from the expected import response. The source IDs point to the email subject and quoted message on PDF page 2.

```json
{
  "id": "b-dispatch",
  "kind": "commitment",
  "subject": "AHU-07",
  "relation": "targeted_factory_dispatch",
  "value": "9 December, pending the fan test",
  "target_id": "AHU-07",
  "source_ids": ["b-msg-unit", "b-update"],
  "review_reason": null
}
```

The field `review_reason: null` means this extraction is unambiguous. The shipment itself is still conditional. For unresolved fields, the example uses `open_questions` and a null column mapping until the meaning is supplied.

**Upload the samples and compare**

## First team test

Give the importer only Beta’s PDF and CSV. Check that it finds AHU-07 on both pages and both schedule rows, preserves the dispatch condition, and asks about Gate. Then apply the manager’s correction and verify the resulting deadline cites both sources. A model can phrase fields differently and still pass when the facts, meanings and evidence agree.
