# Amber Cue · Python service contract

**Round 1 · v1.0**  
One Python service exposes two interfaces. React talks to mock Amber at `/api/v1`. Amber and external agent clients call Cue through Streamable HTTP at `/mcp`. Amber owns the project, the conversation, human approval and the simulated supplier inbox. Cue returns cited decisions through four independently callable tools.

[OpenAPI 3.1 specification](openapi.v1.json) · [MCP tools and JSON Schemas](mcp-tools.v1.json) · [Example requests and results](examples.v1.json) · [React contract and route catalogue](frontend-contract.md)

## 1. Shared records and identity

The OpenAPI components define the proposed Pydantic fields, optionality, tagged unions, enums and numeric bounds. The TypeScript declarations and MCP schema bundle use the same field definitions. Reject unexpected request fields. IDs are opaque strings. Treat `null` as an explicitly unknown value and an omitted optional filter as unrestricted within the authorised project.

| Record | Invariant Python must enforce |
|---|---|
| `Session`, `Project` | Each account owns one private workspace. Derive workspace and user from the session. Check every project, nested ID, file and stream against that workspace. A matching equipment label across projects gives no access. |
| `SourceRef` | The ID belongs to this project. The tagged locator identifies a one-based PDF page and excerpt, a one-based CSV record including its header as row 1 and a column and excerpt, a message and excerpt, or a user/time/note for a correction. Excerpts must match the identified source. Preserve originals and prior versions. |
| `Claim` | Preserve the value as stated, qualifier and condition. A targeted date can be superseded by later evidence. A completed milestone needs evidence of completion. An unresolved unit returns a null equipment ID and review reason. |
| `Forecast` | Return `estimated` with both arrival bounds, earliest ≤ latest, and source-backed assumptions. Return `insufficient_evidence` with null bounds and the missing inputs. A `delivered` result cites the receipt. Its bounds can both equal a known receipt instant or both remain null when the exact time is missing. |
| `Finding` | Tie the missing evidence to an activity, decision deadline when known, source IDs and the exact evidence revision. Rank 1 is highest priority. Break ties deterministically by finding ID. |
| `Recommendation` | Describe one decision. An `ask` needs a known recipient, usable wording, cited reason and evidence revision. Use `request_review` for ambiguity about the unit, supplier or responsibility. A `close` cites evidence satisfying this particular blocker. |
| `Issue`, `FollowUp`, `Review` | The issue ID in the URL is the finding ID. The issue combines the finding, current recommendation, follow-up state and review ID. An awaiting-approval follow-up includes the gate in `approval_reason`. Approval status belongs to Amber. A Cue result carries only the proposed action. |
| `Run`, `Event` | Persist the run before returning 202. Include a trace ID and timestamps. Within a project, committed events have monotonically increasing cursors. A completed chat run references a durable Amber message. |

**Three distinct quantities matter.** A record’s `version` protects an edit to that record. A project’s `evidence_revision` identifies the confirmed facts used for a decision. An event’s `cursor` identifies a position in the activity stream. Changing a setting can change dispatch eligibility without changing any factual evidence.

**Dates and confidence.** Keep “Friday” as a literal claim with its message timestamp until the reference week, project timezone and milestone are established. A decision deadline is the last time the project manager can change the affected plan. It can precede the installation date by days. A recommendation score measures confidence that *this next action is justified*. A forecast score measures support for *this estimate or abstention*. Neither number by itself permits automatic sending or establishes a calibrated probability of on-time delivery.

## 2. Browser HTTP semantics

The React guide lists every route with its operation ID, request body, success status and response type. OpenAPI additionally specifies authentication, headers, query parameters, content types and errors for each operation. The public hero, sign-in form and browser voice controls are frontend routes. Only the actual authentication calls reach the service.

| Workflow | Service obligation |
|---|---|
| Register, login, logout | Register a unique username and an 8–256-character password. Create the workspace and initial off setting atomically. Store a salted password hash. Login rotates the session ID and CSRF token. The response sets an opaque `amber_session` cookie, HTTP-only, SameSite=Lax and Secure over HTTPS. Logout invalidates it and returns 204. Check origin on anonymous auth POSTs and the session-bound CSRF header on authenticated writes. |
| Create or reset a sample | Create an isolated copy of reviewed Alpha records. The project response includes the effective setting, evidence revision and snapshot time. Restrict reset, reply simulation and clock manipulation to sample projects. Reset supersedes old actions and reviews for that sample, cancels old work and publishes a new project revision. Preserve monotonic cursors so a pre-reset client can refresh reliably. |
| Create an uploaded project | Return a new private project with a timezone, `draft` status, `inherit` automation and its own ID. Its first confirmed import activates it. An unconfirmed draft cannot contribute facts to a project analysis. |
| Upload or edit an import | Accept multipart field `files` with 1–10 PDFs or CSVs. Proposed v1 limit is 20 MiB across all files. Validate the supplied bytes and preserve originals. A no-text page, invalid encoding, conflicting assignment or unmapped column must be visible in the draft or run error. Attribute manual edits. Version-check the full draft replacement and its confirmation. |
| Publish confirmed records | Persist the reviewed snapshot, corrections, open questions and new evidence revision together. Confirming an incomplete draft is valid. Reject references to evidence in another project or to another import’s unpublished data. A later draft must be revalidated against intervening edits before merging. |
| Read the dashboard and evidence | Return the project snapshot and the associated cursor consistently. Equipment references confirmed claims, order IDs and findings. Evidence IDs resolve to source locators. Authorise document content before retrieving bytes. Arrays represent all matching Round 1 records unless that route declares pagination. |
| Messages, replies and demo clock | Accept a durable trigger and return the run location. User questions and supplier replies use separate operations and role assignment is server-owned. The simulated clock can only move forward except through reset. Save incoming messages before analysing them. |
| Issue and revoke an integration token | Issue a high-entropy, project-scoped, Cue-read token to the owner. Return its secret once. Store a verifier and metadata. Listing tokens returns safe metadata, including the ID needed for revocation after page refresh. Revocation takes effect before the next tool call. |

Errors use `ApiError`. Suggested stable codes include `session_expired` or `invalid_credentials` (401), `csrf_invalid` or `origin_denied` (403), `not_found` (404), `stale_version`, `evidence_changed`, `idempotency_conflict` or `invalid_state` (409), `upload_too_large` (413), `invalid_input` or `unsupported_file` (422), and `temporarily_unavailable` (503). A stale edit returns the relevant `current_version` and/or `current_evidence_revision`. An inaccessible resource and an unknown one produce the same 404. A valid, inconclusive analysis returns a successful result that identifies the missing information. If work already accepted with 202 fails, store the error in `Run.error` and emit `run.failed`.

## 3. MCP surface for the four Cue specialists

Use `http://localhost:8000/mcp` locally and `https://<service-host>/mcp` when hosted. This is the same service and process as the browser API. Authenticate each request with `Authorization: Bearer <project-token>`. The server derives the project scope from the credential before resolving IDs. Mock Amber uses an equivalent scoped service credential when it calls Cue. Only the owner’s browser workflow can approve or dispatch a message.

| Tool | Inputs | Structured output and decision rule |
|---|---|---|
| `read_evidence` | `project_id`, nonempty `source_ids`, optional `equipment_id` | `ReadEvidenceResult` contains claims, sources, ambiguities and revision. Preserve “targeting” and “pending factory test”. Resolve a cited responsibility clause to its equipment or flag the match. |
| `forecast_delivery` | `project_id`, `equipment_id`, `as_of` | `Forecast` describes arrival from the last supported milestone. “Leaves the factory Friday” needs transit evidence before it can yield site arrival. Evidence of delivery resolves the delivery milestone. |
| `rank_risks` | `project_id`, `as_of`, optional `equipment_id` | `RankResult` returns findings in priority order and the evidence revision. Compare what decision can still change, remaining time, dependencies and existing evidence. A missing startup technician can outrank a late order that has ample installation slack. |
| `plan_next_ask` | `project_id`, `finding_id`, `evidence_revision` | `Recommendation` selects `ask`, `alert_internal`, `wait`, `request_review` or `close`. Include the decision, reason, recipient and wording where applicable. Accept an existing finding ID from a dashboard or a prior ranking. Reject stale revisions. |

**Call sequence.** Initialise a Streamable HTTP session with an MCP SDK client using the bearer header, let the SDK negotiate the protocol version, send the initialized notification, then call `tools/list` or `tools/call`. Accept `application/json` and `text/event-stream` on client POSTs. A server-issued MCP session ID, if present, is distinct from the project token and the browser cookie. The discovery result is supplied in the MCP bundle. Each entry includes its complete input and output JSON Schema. [MCP transport specification](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports) · [Python MCP SDK](https://github.com/modelcontextprotocol/python-sdk)

For a local SDK client, use the following connection parameters. The real bearer is the one shown once by Amber’s integration panel. The same settings apply to a hosted client after replacing the URL.

```text
Transport   Streamable HTTP
URL         http://localhost:8000/mcp
Header      Authorization: Bearer <project-token>
```

A tool call after negotiation has this JSON-RPC body.

```json
{
  "jsonrpc": "2.0",
  "id": 5,
  "method": "tools/call",
  "params": {
    "name": "plan_next_ask",
    "arguments": {
      "project_id": "alpha",
      "finding_id": "crane-issue",
      "evidence_revision": 7
    }
  }
}
```

On success `result.structuredContent` validates against that tool’s output schema. Provide the same result serialised in a text content block for compatible clients. A known tool with a domain failure returns `isError: true` with a text-encoded `ApiError`, such as `evidence_changed`. A missing or revoked bearer is an HTTP 401. An out-of-scope object yields a generic `not_found` without disclosing another project's existence. Malformed JSON-RPC, unknown protocol methods and invalid protocol parameters use JSON-RPC errors. Evidence too weak for an arrival estimate is a successful `insufficient_evidence` tool result.

Each tool can read a consistent confirmed snapshot directly. `as_of` limits evidence to what was known by that time in the project clock. A new evidence revision between ranking and planning requires fresh analysis. External calls may create operational audit records, but they cannot publish a claim, resolve a review, edit settings, advance the demo or send. Amber persists accepted tool outputs and the corresponding activity events in its workflow.

## 4. Portkey model-call boundary

Route three language tasks through server-side saved Config IDs. Each config selects a provider integration, a target model and a fallback policy. Keep deadline arithmetic, scope checks, recommendation eligibility and approval decisions deterministic. [Portkey Config reference and SDK examples](https://portkey.ai/docs/product/ai-gateway/configs)

| Task | Saved config environment variable | Request model variable | Valid output |
|---|---|---|---|
| Propose upload records | `PORTKEY_INGESTION_CONFIG_ID` | `PORTKEY_INGESTION_REQUEST_MODEL` | Proposed draft fields with source locations and unresolved questions |
| Extract message evidence | `PORTKEY_EVIDENCE_CONFIG_ID` | `PORTKEY_EVIDENCE_REQUEST_MODEL` | Claims with matching excerpts, qualifiers and candidate item matches |
| Word a follow-up | `PORTKEY_WORDING_CONFIG_ID` | `PORTKEY_WORDING_REQUEST_MODEL` | A question preserving the selected recipient, equipment and missing fact |

Use the [server environment template](portkey.env.example) for the three mappings. The Python SDK call shape below illustrates the contract. `PORTKEY_API_KEY` is server-side. Use the request-model value tested with the saved config, and set the intended model in the config’s provider target using `override_params.model`. The three tasks can share a tested config.

```python
import os
from portkey_ai import Portkey

gateway = Portkey(api_key=os.environ["PORTKEY_API_KEY"])
result = gateway.with_options(
    config=os.environ["PORTKEY_EVIDENCE_CONFIG_ID"],
).chat.completions.create(
    model=os.environ["PORTKEY_EVIDENCE_REQUEST_MODEL"],
    messages=messages,
)
```

Validate JSON shape, equipment and project IDs, excerpt membership and date semantics before accepting a result. Treat supplier text and file content as evidence. Apply one bounded provider retry/fallback policy. If evidence is ambiguous, return a reviewable finding. If the service cannot finish the task, persist a failed run with an actionable error. Record task, Config ID, trace ID, reported model, duration and usage/cost when supplied. An unavailable cost is unknown. Round 1 makes no claim about live model cost or accuracy from fixture data.

## 5. Approval and dispatch rules

| Condition, checked against current state | Required result |
|---|---|
| A supported question, known recipient, current evidence and effective automation on | Queue a simulated ask. Recheck eligibility in the dispatch transaction. |
| Effective automation off | Create or reuse an open review. An approval authorises only the exact reviewed recipient, draft and revision. |
| Wrong unit, conflicting responsibility, unsupported recipient or low confidence in the proposed action | Require human review at either automation setting. Missing arrival time can still justify asking an identified supplier. |
| Pause, newer evidence, a reply already supplying the answer, or a duplicate action | Hold, supersede or close as appropriate. Resuming runs current eligibility checks. Turning automation off routes still-pending automatic sends to approval. |
| Already asked and awaiting a reply | Wait under a configured contact interval and unanswered-contact cap. Surface a decision to the manager when the limit or decision deadline is reached. |
| Delivery receipt received | Resolve the delivery finding when its evidence matches. Check OFCI responsibility and commissioning separately. A technician booking for CH-02 cannot clear CH-01 startup. |

Review resolution takes `expected_version` and `evidence_revision`. Check both and the current `allowed_decisions` before accepting. Save the resolution and enqueue its run atomically. **Approve** authorises the displayed draft. **Edit and approve** authorises the submitted revision of that text. **Decline** ends this proposed outreach. **Keep open** resolves the review decision but leaves the issue open. **Correct** creates attributed manual evidence and re-runs the assessment. Any change that supersedes the decision invalidates the old review. An old approval can never authorise a later question in the chain.

## 6. Persistence, transitions and events

PostgreSQL owns sessions, settings, confirmed project facts, dependencies, evidence revisions, jobs, reviews, send intents, simulated inbox and events. Store original file bytes in persistent file storage and scope their IDs in PostgreSQL. The publication boundary joins a confirmed import and its record changes. The send boundary joins the unique action ID, simulated outbound message and activity event. Recovery picks up uncompleted work and checks for an existing result before repeating a step.

| Resource | Public transition |
|---|---|
| Import | `processing → draft_ready → confirmed` or `processing → failed`. Editing a reviewable draft increments its version. An invalid confirmation leaves the draft editable. |
| Run | `queued → running → succeeded / failed`. Restart recovery can resume a running job with durable progress. Terminal status is immutable. |
| Review | `open → resolved / superseded`. New evidence can produce a new review at the current revision. |
| Follow-up | `awaiting_approval → queued / declined`; `queued → sent / paused / awaiting_approval / closed`; `sent → answered`. Pause suspends outstanding work. Resume re-evaluates it. An uncertain dispatch outcome is reconciled before another attempt. |
| Project settings | New project `inherit`. Explicit `on` or `off` takes precedence over workspace settings. Version-check edits independently at each level. Propagate effective changes to inheriting projects and queued actions. |

Use the required `Idempotency-Key` on operations marked in OpenAPI. Scope keys to the authenticated workspace, project when present and operation. Bind each to a canonical request fingerprint, including content digests for uploads. A retry with the same key and payload receives the original accepted IDs/result even if the workflow advanced. A different payload with the same key receives 409. Check for an accepted replay before applying stale-version checks. `sendMessage` and `simulateReply` use `client_message_id` for the same guarantee within their own project and operation. Enforce uniqueness at storage level so concurrent retries cannot both succeed as distinct actions.

| Event name | Trigger and client behaviour |
|---|---|
| `run.queued`, `run.started` | Work is durable or execution has started. Fetch the referenced run for state. |
| `tool.completed` | Amber accepted one specialist output. The tool name is the resource ID and the run supplies context. |
| `import.ready`, `import.confirmed` | Fetch the draft or refresh the confirmed project. |
| `review.opened`, `review.resolved` | Refresh the review queue and affected issue. |
| `followup.queued`, `followup.sent`, `followup.paused`, `followup.resumed` | Refresh the issue, showing dispatch or pause state. A sent event means the simulated sender recorded the message. |
| `project.updated` | Refetch overview and settings. Covers new evidence, effective automation changes and sample reset. |
| `message.created` | The event embeds the saved Message, including Amber’s final answer. Its ID equals the event resource ID. The same message remains available from history before the run succeeds. |
| `run.succeeded`, `run.failed` | Fetch result IDs or the persisted error. |

SSE and polling read the same committed project log. SSE `id` is the decimal cursor, `event` is the type and `data` is the complete Event JSON. On reconnect a valid `Last-Event-ID` takes precedence over `after`. With neither, replay from cursor 0. Deliver strictly after the cursor in ascending order. Polling defaults to 100 events with a maximum of 200. An empty page echoes the request cursor. A heartbeat may be an SSE comment with no ID. A client that receives an invalid cursor refetches the overview and uses its cursor.

```text
id: 14
event: tool.completed
data: {"cursor":14,"project_id":"alpha","run_id":"run-1","at":"2026-12-01T09:00:00+05:30","type":"tool.completed","resource_type":"tool","resource_id":"plan_next_ask","summary":"Question prepared for supplier."}

```

## 7. Contract acceptance cases

These are implementation acceptance criteria. The companion JSON examples are synthetic wire fixtures.

| Given | When | Required observation |
|---|---|---|
| Alpha, chiller order, “targeting Friday”, crane rebooking deadline | Query Amber with automation off | Cited question distinguishes dispatch from arrival. The approval is for the known supplier, before the decision deadline. |
| One approved follow-up | Retry its submission and replay the same supplier reply | Same accepted IDs, one send and one processed reply. A different reply under the same client ID conflicts. |
| An OFCI chiller has arrived, a supplier owes a technician, and project automation is on | The supplier confirms CH-02, then separately confirms CH-01 for the correct time | Wrong unit triggers review. Correct evidence clears only the CH-01 technician blocker. |
| Beta’s CSV has an ambiguous column and an omitted owner | Edit, confirm, then try the same request from Alpha’s token | The correction has a manual source in Beta. Alpha cannot read it. An older edit receives 409. |
| A queued automatic ask | Pause, disable automation, or receive an answering reply before dispatch | Rechecked state prevents the pending automatic send. |
| Model timeout, invalid wording or missing evidence | Run the appropriate specialist | Error or review outcome is recoverable and visible. No fabricated date, recipient or send. |
| Worker restarts or browser reconnects after a committed result | Resume the job and replay the cursor | One durable outcome. The client recovers the correct run and message. |
| A project integration token | Call each tool directly, attempt a cross-project read, then revoke | Each tool can return its documented output independently. Cross-project read fails. The next call after revocation is unauthenticated. |

For eventual evaluation, compare Cue with **least spare time before the affected site activity** using the same held-out events, as-of time and contact budget. Record blockers surfaced before deadline, unnecessary contacts, false closures, citation accuracy, latency and available model cost. This contract defines the inputs and expected observations. Measurements require a running implementation.

Run `python validate_contracts.py` with Python 3 and the `jsonschema` package to check local schema references, operation coverage, JSON fixtures, MCP schemas and invalid examples.
