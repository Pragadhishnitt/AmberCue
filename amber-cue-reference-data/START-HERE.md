# Amber Cue reference data and OFCI test plan

## Where #6 is tested in the four-person split

OFCI responsibility and commissioning readiness belong in the entire workflow. They are evaluated as explicit per-activity prerequisites in this pack.

| Owner | What they implement | What they must prove using these cases |
|---|---|---|
| Frontend and MCP owner | Show evidence, uncertainty, review, question and readiness blockers. Expose all four Cue tools. | A wrong-unit booking stays visible and open. A matching booking clears the technician checkpoint while any other missing prerequisite stays open. An external client can call the specialists independently. |
| Amber backend owner | Read confirmed project context, invoke Cue, save findings and approvals, enforce settings, simulate sends and process replies. | Automation never bypasses a unit mismatch. Changing or pausing automation affects queued sends. A new reply reopens or resolves only supported blockers. Records survive refresh and recovery. |
| Cue owner | Read the responsibility clause, use delivery evidence, connect blockers to the test and choose the next person and question. | Identify supplier, installer, site manager, owner or engineer from evidence. Leave conflicting assignments for review. Distinguish technician booking, authorisation, access and physical readiness. |
| Data/import/evaluation owner | Parse files into reviewable records, preserve locators, publish a corrected draft and run cases against expected results. | The manager can correct an unknown responsibility. Answer keys remain outside prompts. The trace R01 runs from delivery through the wrong-unit booking to correct evidence. |

You said you are preparing the reference data and maintaining expected answers. Use this pack for that responsibility. A teammate can implement the importer and evaluation runner against it while you maintain the scenario facts and labels.

## What has been generated

- **120 distinct cases** in **12 categories**, with each case containing complete raw context and expected outcomes.
- **12 fictional project templates** spanning chillers, air handling units, pumps, generators, UPS systems, transformers, lifts, controls panels and other equipment.
- **8 multi-step replay scripts** with **43 events** for live demonstration and persistence testing.
- **71 development cases**, **25 validation cases** and **24 reserved evaluation cases**.
- Separate model-input files and answer-key files. The complete casebook contains both for human reference.

All records, organisations, people, dates and outcomes are synthetic. Durations and engineering requirements are scenario-specific. No real vendor performance history, calibration study or engineering certification is implied.

## File guide

| Location | Use |
|---|---|
| complete-casebook.md | Read every case with raw records and evaluator guidance. This contains answers. |
| scenario-catalogue.md | Choose cases by ID, topic and intended outcome. This contains answers. |
| project-catalogue.json | Inspect the fictional organisations, equipment and contacts used by the scenarios. |
| inputs/*.jsonl | Inspect complete independent scenario envelopes, including their titles and categories. |
| model-inputs/*.jsonl | Load a case's project, sources, snapshot and workflow state for a model run. Titles and category labels are omitted to reduce clues. |
| answer-keys/*.jsonl | Check expected facts, action, recipient, closure scope and workflow gate. |
| scenarios/*.md | Read one topic at a time, including raw records and expected outcomes. |
| replay-scripts/R*-inputs.json | Introduce a sequence of events one at a time into the simulated project clock. |
| answer-keys/R*-expected.json | Check what should happen after each replay event. |
| scenario-envelope.schema.json | Inspect the offline dataset wrapper. Application API schemas remain in the contracts package. |
| structural-checks.json | See the checks performed on the files. Live model evaluation has not yet been run. |

These scenario envelopes describe offline test inputs. Their source locators use named in-memory records because the user requested reference content in any format. To upload a case through the current app, make the documents/CSV rows, then create the v1 SourceRefs with actual page/row locators. JSON wrapper fields here do not add fields to any existing HTTP route or MCP tool.

## How to run a single case

1. Start a clean project copy for that case. The same equipment tag in another case has no shared history.
2. Set the simulated clock to the case's as_of value, generally 7 December 2026 at 09:00 IST. These cases have their own dates and do not inherit the older Alpha dates.
3. Load only that case's project, contacts, sources and workflow state. The sources contain the role assignments, site activities, decision cutoffs and project-specific acceptance requirements.
4. Ask the appropriate specialists for a decision. The model-input file does not include the answer key.
5. Compare extracted facts and the proposed action to the paired answer key. Accept wording changes when they preserve the required missing fact, person, decision and evidence.
6. Test Amber's dispatch separately. A valid ask can still require manual approval because automation is off. No model confidence score changes that rule.
7. Reset before the next independent case. For a replay, keep the same project across events and reveal only those whose time has arrived.

Use a short instruction such as “Assess this unit using only these source records. Identify the missing evidence, the affected decision and the next justified action. Return the tool's required structured output.” The full app can pass the case records through its usual project loader. Keep expected results, casebook prose and future replay events outside that loader.

## How #6 moves through all four specialists

Consider AC-031, where a technician confirmation names the wrong unit.

| Specialist | Expected work |
|---|---|
| Evidence Reader | Extract the actual tag in the booking and compare it with the target tag. Preserve the mismatch with citations. |
| Delivery Forecaster | Assess delivery separately from startup. A booking does not prove receipt, and a receipt does not prove attendance. |
| Risk Ranker | Relate the unconfirmed technician to the defined startup activity. An advance booking deadline is unknown unless the project records supply one. |
| NextAsk Planner | Return a review request for the mismatch. A known responsibility with a missing booking can instead support a specific question to the supplier. |
| Amber | Save the finding, display both source passages and wait for an authorised resolution. Automation on does not resolve uncertainty about the unit. |

AC-036 is the positive control: unit, project, site, date and time all match. The planner can close the technician-booking blocker, while the unevidenced power release stays open. AC-049 contains the full finite checklist for one sample test. It permits complete readiness only because every explicitly defined prerequisite is supported. AC-050 revokes one prerequisite and should reopen it.

## Coverage

| Case IDs | Topic | Number |
|---|---|---|
| AC-001 to AC-010 | Targets, factory release, pickup, arrival and partial receipts | 10 |
| AC-011 to AC-020 | Timezones, invalid dates, business days, port ETA and lead-time anchors | 10 |
| AC-021 to AC-030 | OFCI responsibility, scope, signed changes and commercial boundaries | 10 |
| AC-031 to AC-040 | Matching, provisional, cancelled, late and conflicting technician bookings | 10 |
| AC-041 to AC-050 | Crew, access, lift plan, permits, power and complete/changed readiness | 10 |
| AC-051 to AC-060 | Decision deadlines, shared resources, recovery and missing impact | 10 |
| AC-061 to AC-070 | Import mapping, unreadable pages, blanks, aliases and quantity gaps | 10 |
| AC-071 to AC-080 | Conflicting sources, missing attachments, bad citations and embedded instructions | 10 |
| AC-081 to AC-090 | Settings precedence, approval, pause, contact limits and superseded asks | 10 |
| AC-091 to AC-100 | Duplicates, stale approval, restart, project scope, tokens, SSE and model timeout | 10 |
| AC-101 to AC-110 | Batteries, fuel, flushing, reports, licences, inspections and hold points | 10 |
| AC-111 to AC-120 | Safe uncertainty, missing contact, unknown checklist and scoped closure | 10 |

## Eight live replay paths

| Script | What the presenter demonstrates |
|---|---|
| R01 | An unclear dispatch promise threatens a lift. Manager changes the plan. Receipt arrives. Wrong-unit technician booking triggers review. Matching evidence clears that booking only. |
| R02 | Supplier arrival is supported but the site crew is unknown. A scoped confirmation resolves it. Reassignment reopens it. The contact interval prevents repeated chasing. |
| R03 | OFCI labels leave startup unassigned. A manager cites an executed change and the system switches to the correct responsible party. |
| R04 | An ambiguous import column is corrected. A stale confirmation is rejected. The current draft publishes before Cue uses it. |
| R05 | Workspace on, project off, explicit approval, pause, new evidence and resume. The obsolete ask never sends. |
| R06 | The sender restarts after committing. A repeated send action and supplier event produce no duplicate effects. |
| R07 | Four of five prerequisites are ready. The fifth becomes ready, is revoked, then is restored. Readiness follows the current evidence. |
| R08 | The main assembly arrives without its mounting kits. Partial later receipts narrow the gap. Completed receipt still leaves installation unresolved. |

## How to maintain unseen cases

The family assignment keeps the same labelled trap family in one split. Several cases still share vocabulary and broader procurement concepts because they test the same product. These generated splits test this synthetic distribution. They do not establish performance on real projects.

Use development cases for prompt examples and debugging. Use validation cases for model selection and review of failure modes. Keep reserved evaluation cases out of prompt construction and model selection. Once the team reads an answer while tuning, mark that case as exposed and replace it for the next final evaluation. A name or date change alone is a paraphrase test, not evidence of generalisation to a new problem.

Create fresh cases by changing the actual dependency, responsibility, document precedence, unit/site match or proof available. Define the answer from the source records before running the agent. Include examples where waiting and closure are correct so the system is also rewarded for avoiding unnecessary contact.

For new real-world examples, store provenance, permission to use the material, date and any redactions. Public documents can illustrate format and domain language. A coherent project scenario still needs a consistent order, contact, schedule, responsibility and outcome.

## What to score

Report specialist behaviour and workflow behaviour separately.

| Measure | What to count |
|---|---|
| Item and responsibility match | Was the intended equipment and source-defined owner identified? |
| Evidence accuracy | Does each claim's cited passage support that claim? |
| Decision usefulness | Would the proposed question clarify something that can still affect the identified decision? |
| Unnecessary contacts | Did it ask for information already on file, re-ask too early or contact the wrong party? |
| Incorrect closures | Did it close an issue or all readiness without matching evidence? Count this explicitly. |
| Review behaviour | Did ambiguous identity or responsibility reach a human? Did clear evidence get unnecessarily escalated? |
| Forecast correctness | Were supplied calendars and durations respected? Were unsupported estimates left unknown? |
| Workflow consistency | Did retries, concurrency, pause, revoked tokens and new evidence produce the required system behaviour? |
| Run cost and time | Record actual provider usage and measured latency. Missing usage remains unknown. |

The least-spare-time baseline uses the same facts and contact budget, choosing the item with least time before its affected site activity. Cue should additionally choose the source-defined person and a question that resolves the decision. Independent isolated cases support correctness checks. A quantitative project-delay benefit requires running both policies over comparable multi-item timelines.

## Changes worth tracking

Maintain a result row with case ID, family, split, source version, prompt version, Portkey Config/model reported, tool result, actual action, recipient, citations, closure scope, review gate, latency and cost where available. Record the first failure and the fix. When a case changes, increment the dataset version and rerun the relevant regression cases.

High self-reported confidence alone has no exact golden score here. Evaluate whether the confidence explanation is grounded, and measure confidence calibration only after recording predictions over a sufficiently varied labelled set.
