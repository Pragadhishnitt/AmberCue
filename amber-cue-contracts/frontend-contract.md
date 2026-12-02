# Amber Cue · React frontend contract

**Round 1 · v1.0**  
A project manager enters through a public landing page, signs in, and works in a procurement dashboard with Amber on the right. Amber is Kaya’s procurement agent. Cue supplies the evidence, forecasts and follow-up recommendations that Amber presents.

[HTTP wire contract](openapi.v1.json) · [Typed client interface](amber-api.d.ts) · [Example payloads](examples.v1.json) · [Python service contract](backend-contract.md)

## 1. Public entry and sign-in

| Browser route | What the user sees | Navigation and data |
|---|---|---|
| `/` | Public product hero with one primary button, **Start now** | Always accessible. Render from bundled content. **Start now** is a real link to `/sign-in`. The landing page needs zero API requests. |
| `/sign-in` | Username, password, **Sign in**, and a **Create an account** link | Submit with `login`. On success, store the returned CSRF token in memory and go to `/projects`. An already signed-in visitor can continue directly to Projects. |
| `/register` | Username, password and **Create account** | Submit with `register`. The response starts the session and opens `/projects`. Provide a link back to sign-in. |
| `/projects` | Private project cards, **Explore sample project**, **Create project** | Restore a session with `getSession` on refresh. A missing session sends the user to sign-in. |
| `/projects/:projectId` | Dashboard with the project selector, issue queue and Amber panel | Load the selected project only. After sign-out, clear private state and return to the public landing page. |

### Landing-page hero

Use the hero to show one decision a project manager recognises. Give the left half a short headline, one sentence and **Start now**. Use the right half for a designed preview of a supplier reply and the question Amber would ask. This preview is static, visibly marked **Sample conversation**, and contains synthetic data.

| Element | Proposed content or behaviour |
|---|---|
| Wordmark | **Amber Cue** |
| Headline | **Will it arrive? Will it be ready to work?** |
| Supporting line | Amber Cue helps procurement teams ask the right person the right question before a delivery or startup decision is due. |
| Primary action | **Start now** → `/sign-in`. Use the same label on desktop and mobile. |
| Sample conversation | **Supplier** · “Targeting Friday for CH-01.” **Amber** · “Does Friday mean the chiller leaves your factory or arrives before our 9 a.m. lift?” |
| Visual direction | Warm ivory background, charcoal type and a single deep amber accent for the action and important times. Use a tightly cropped construction-site photograph as a backdrop to the preview, or a dark solid panel if the image is unavailable. Keep the preview text on an opaque surface. |
| Responsive and accessible behaviour | Side-by-side layout on desktop. On mobile, put the headline and button before the preview. Use one H1, visible keyboard focus, sufficient text contrast and a decorative image with empty alt text. The CTA must work with a keyboard and without waiting for imagery or animation. |

**Acceptance.** From a fresh browser, a judge can open `/`, press **Start now**, reach `/sign-in`, register or sign in, then see their own Projects page. The hero remains usable while the API is unavailable. Authentication errors appear on the form.

## 2. Procurement workspace

| Surface | Reads | UI behaviour |
|---|---|---|
| Projects | `listProjects`, `getWorkspaceSettings` | Show project name, attention count and effective automation. Creating a sample returns a private Alpha. Creating Beta returns a draft project in the chosen IANA timezone. |
| Overview | `getOverview`, then project events after its cursor | Render findings in the supplied order. Show the affected activity, last useful decision time, reason and open reviews. Distinguish an empty queue from an unavailable service. |
| Orders, suppliers, deliveries | `listOrders`, `listSuppliers`, `listDeliveries`, `getEquipment` | Open equipment details from an order or finding. Render an unsupported arrival estimate as **Arrival unknown** and show the missing input. |
| Issue and evidence | `getIssue`, `getEvidence`, `getDocument` | The issue joins the finding, recommendation, follow-up and review ID. Show who owns the question, what decision it informs and its current status. Resolve source IDs in the active project. |
| Amber panel | `listMessages`, `sendMessage`, `getRun`, project events | Keep one conversation per project. Display the final saved Amber message and a compact activity trail. Show queued and in-progress work separately from an answer. |
| Review | `listReviews`, `resolveReview`, `pauseFollowUp`, `resumeFollowUp` | Show the exact wording, recipient, cited evidence, version and reason for review. Offer only actions in `allowed_decisions`. A paused follow-up stays visible. |
| Integrations | `listTokens`, `issueToken`, `revokeToken` | Show the scoped bearer secret once with **Copy**. The list contains labels, IDs and revocation times for later management. |
| Demo controls | `simulateReply`, `advanceClock`, `resetSample` | Label inbox, clock and sends **Simulated**. Show these controls only on sample projects. Confirm a sample reset in the UI. |

At desktop width keep navigation on the left, the active procurement view in the centre and Amber on the right. At narrow widths open Amber as a panel for the same project. Switching project closes the current stream, stops playback and dictation, clears the visible conversation and cancels or ignores late responses from the previous project. Cache keys include both workspace and project.

## 3. Calls, types and HTTP responses

The table uses the `/api/v1` prefix. `P` stands for `/projects/{project_id}`. HTTP payloads use snake_case. Times with known instants use RFC 3339 offsets. Identifiers are opaque strings. The declaration file defines a TypeScript interface for the eventual transport adapter. Inputs named `idempotencyKey` go in the HTTP header. CSRF and cookie handling belong to that adapter.

| HTTP operation | Client method | Body model | Success and result |
|---|---|---|---|
| `POST /auth/register` | `register` | `Registration` | 201 · `Session` |
| `POST /auth/login` | `login` | `Credentials` | 200 · `Session` |
| `GET /auth/me` | `getSession` | `—` | 200 · `Session` |
| `POST /auth/logout` | `logout` | `—` | 204 · `empty` |
| `GET /projects` | `listProjects` | `—` | 200 · `Array<Project>` |
| `POST /projects` | `createProject` | `NewProject` | 201 · `Project` |
| `POST /projects/sample` | `createSample` | `—` | 201 · `Project` |
| `GET P` | `getProject` | `—` | 200 · `Project` |
| `POST P/demo/reset` | `resetSample` | `—` | 202 · `Accepted` |
| `POST P/imports` | `uploadImport` | `Upload` | 202 · `ImportAccepted` |
| `GET P/imports/{import_id}` | `getImport` | `—` | 200 · `ImportDraft` |
| `PATCH P/imports/{import_id}/draft` | `editDraft` | `DraftChange` | 200 · `ImportDraft` |
| `POST P/imports/{import_id}/confirm` | `confirmImport` | `VersionCheck` | 202 · `Accepted` |
| `GET P/overview` | `getOverview` | `—` | 200 · `Overview` |
| `GET P/orders` | `listOrders` | `—` | 200 · `Array<Order>` |
| `GET P/suppliers` | `listSuppliers` | `—` | 200 · `Array<Supplier>` |
| `GET P/deliveries` | `listDeliveries` | `—` | 200 · `Array<Forecast>` |
| `GET P/equipment/{equipment_id}` | `getEquipment` | `—` | 200 · `Equipment` |
| `GET P/issues/{issue_id}` | `getIssue` | `—` | 200 · `Issue` |
| `GET P/evidence/{evidence_id}` | `getEvidence` | `—` | 200 · `SourceRef` |
| `GET P/messages` | `listMessages` | `—` | 200 · `Array<Message>` |
| `GET P/runs/{run_id}` | `getRun` | `—` | 200 · `Run` |
| `GET P/reviews` | `listReviews` | `—` | 200 · `Array<Review>` |
| `GET P/documents/{document_id}/content` | `getDocument` | `—` | 200 · `Blob` |
| `POST P/messages` | `sendMessage` | `MessageInput` | 202 · `MessageAccepted` |
| `POST P/demo/replies` | `simulateReply` | `ReplyInput` | 202 · `MessageAccepted` |
| `POST P/demo/advance` | `advanceClock` | `ClockInput` | 202 · `Accepted` |
| `GET P/events` | `listEvents` | `—` | 200 · `EventPage` |
| `GET P/events/stream` | `streamEvents` | `—` | 200 · `EventSource` |
| `GET /workspace/settings` | `getWorkspaceSettings` | `—` | 200 · `WorkspaceSettings` |
| `PATCH /workspace/settings` | `setWorkspaceSettings` | `WorkspaceChange` | 200 · `WorkspaceSettings` |
| `GET P/settings` | `getProjectSettings` | `—` | 200 · `ProjectSettings` |
| `PATCH P/settings` | `setProjectSettings` | `ProjectChange` | 200 · `ProjectSettings` |
| `POST P/reviews/{review_id}/resolve` | `resolveReview` | `Resolution` | 202 · `Accepted` |
| `POST P/follow-ups/{follow_up_id}/pause` | `pauseFollowUp` | `VersionCheck` | 200 · `FollowUp` |
| `POST P/follow-ups/{follow_up_id}/resume` | `resumeFollowUp` | `VersionCheck` | 200 · `FollowUp` |
| `GET P/integration-tokens` | `listTokens` | `—` | 200 · `Array<TokenInfo>` |
| `POST P/integration-tokens` | `issueToken` | `TokenRequest` | 201 · `Token` |
| `DELETE P/integration-tokens/{token_id}` | `revokeToken` | `—` | 204 · `empty` |

POST bodies are JSON except for imports. Use browser FormData with one repeated `files` part per PDF or CSV. Allow the browser to set the multipart boundary. HTTP 202 acknowledges saved work and includes a `run_id` and project-bound `status_url`. A 204 response has no body. `getDocument` returns bytes. Use the locator kind (PDF or CSV) and its page or row to preview the right page or highlight the CSV row and column. Escape excerpts as plain text.

## 4. Upload, correct and publish a project

1. Create Beta with its name and timezone. Upload one or more text-based PDFs or CSVs and retain both the import ID and run ID returned by `uploadImport`.
2. Open the draft after `import.ready`, or fetch the import after its run finishes. Group records by equipment, order, contact, responsibility and activity. Show the source beside each proposed value. Display unmapped columns, conflicting values and failed pages in the review surface.
3. Send `editDraft` the full edited record, mapping and open-question arrays with `expected_version`. Deleting a row from those arrays removes it from this draft. Keep IDs for retained rows. User additions get a draft-local stable ID and the server attributes the change to the signed-in user.
4. Confirm the version returned by the last save. Confirmation may preserve explicit open questions. After the confirmation run succeeds, refresh the overview. A later upload has its own draft and leaves the current confirmed project usable until publication.

## 5. Auto Follow-Ups and review

The workspace starts **Off** and each project starts **Follow app default**. Show the effective state and its source beside the project name. Values come from the server.

| Workspace default | Project mode | Project display | Eligible simulated question |
|---|---|---|---|
| Off | Inherit | Off · App default | Await approval |
| On | Inherit | On · App default | Send automatically |
| Either | Off | Off · Project override | Await approval |
| Either | On | On · Project override | Send automatically |

On an action that enables auto follow-ups, including changing an off override to inherit an on default, show **Turn on auto follow-ups?** with **Cancel** and **Turn on**. Suggested copy: “Amber will send questions when the equipment, recipient and evidence are clear. You’ll review anything uncertain.” At workspace level add “Applies to projects following the app default.” Cancel makes no request. Save with the displayed settings version, then render the server’s effective state. Switching the workspace default does not clear explicit overrides.

A review submits its displayed version, evidence revision and one decision. **Edit and approve** includes the exact revised text. **Correct** includes the affected record, field, new value and reason. On a stale review, preserve unsent edits locally, refetch the issue and show what changed before accepting another decision. A wrong-unit technician booking can offer **Correct** and **Keep open** without offering **Approve**.

## 6. Live events, voice and failures

- **First load and reconnect.** Fetch the overview with its snapshot cursor, open the stream with `?after=<cursor>`, and listen for named events. On `message.created`, render the embedded saved `message` by its ID. Use the history endpoint to restore the conversation on refresh. Native EventSource uses the last event ID on reconnect. For polling use `listEvents({project_id, after, limit})`, consume events in order, then advance to `next_cursor`. Drain full pages before waiting. Deduplicate by project and cursor. A run may have already finished by the time the stream opens.
- **Voice.** The mic starts browser speech recognition on user gesture. Show a listening state and place the finished transcript in the editable composer. The ordinary Send action submits the same `MessageInput` used for typing. The speaker plays a saved Amber answer using `speechSynthesis`. Prefer an available Google voice for the selected language, fall back to an installed voice and support mute/stop. A missing API, denied mic or empty voice list keeps the typed workflow available. No audio upload route or Cloud speech key is part of this contract. Some browsers process recognition remotely. [Speech recognition](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition) · [Browser voices](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesis/getVoices)
- **Session and retries.** Send the same-origin cookie on private reads and writes. Send `X-CSRF-Token` on authenticated mutations. Reuse the original `Idempotency-Key` or `client_message_id` for a retry of the same intent. Create a fresh one for a new user action. A write timeout alone cannot establish whether the server accepted it.
- **Failure layout.** The error envelope contains `code`, `message`, `field_errors`, `retryable` and `request_id`. For 401 restore sign-in. For 403 refresh the session/CSRF context. For 404 return to the current project or Projects. For 409 reload the current version. For 413 or 422 show the size, field or file correction. For 503 show retry with the original key where available. A failed asynchronous run returns its error in a successful `getRun` response.

## 7. Frontend acceptance examples

| Exercise | Observable result |
|---|---|
| Load the public page at phone width | Headline and **Start now** are usable before the sample conversation. The CTA opens sign-in. |
| Open Alpha, then switch to Beta while Alpha is streaming | Only Beta’s evidence, messages, cursor and controls remain visible. |
| Approve “Does Friday mean dispatch or arrival?” | One accepted review run, one simulated send, and a saved event after refresh. |
| Turn workspace automation on and explicitly turn Alpha off | Alpha shows **Off · Project override**. An inheriting project shows **On · App default**. |
| Deny microphone permission, then submit the typed question | The same project message and run appear as for a reviewed voice transcript. |
| Disconnect after submitting a message | Polling or SSE replay recovers the durable final answer once. |
