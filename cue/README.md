# Cue: four procurement specialists behind one MCP server

Cue is the specialist layer of Amber Cue (Kaya AI Grand Challenge, Track 3). It answers four questions about long-lead equipment on a construction project, and every answer cites the records it came from:

| Tool | Question it answers | Uses a language model? |
| --- | --- | --- |
| `read_evidence` | What do these sources actually state, and about which unit? | Only for sources nobody has confirmed yet, such as a new supplier reply |
| `forecast_delivery` | When will this unit be on site, and how sure is that? | No |
| `rank_risks` | Which open items threaten a scheduled activity, most urgent first? | No |
| `plan_next_ask` | What is the one next action for this item: ask, wait, alert the team, send to a person, or close? | Only to word a question to a supplier |

Any MCP client can call the tools. Amber's backend is one such client. Cue only reads project records: it never sends a message, approves anything or changes project state.

## Run it in two minutes

Needs Python 3.11 or newer.

```bash
cd cue
python -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env          # add GROQ_API_KEY or GEMINI_API_KEY (both have free tiers)
.venv/bin/python -m cue.demo alpha
```

The demo starts the server on a private copy of a project, calls the tools over HTTP as any agent would, and feeds in supplier replies one at a time. It prints each forecast, each ranked item, the chosen action, the draft and the cited sources.

Three projects are included: `alpha`, `beta` and `gamma`. Without a model key the opening state still works, because forecasting and ranking use no model; the replay stops at the first new reply and says why.

To run it as a service:

```bash
CUE_SERVICE_TOKEN=choose-a-long-random-value .venv/bin/python -m cue     # http://127.0.0.1:8001/mcp
```

Or with Docker:

```bash
docker build -t amber-cue-specialists cue
docker run -p 8001:8001 --env-file .env -e CUE_SERVICE_TOKEN=... amber-cue-specialists
```

`GET /health` reports the version, the record store in use and the models configured.

## Calling the tools

The server speaks MCP over Streamable HTTP and is stateless. A full MCP client session works, and so does a single JSON-RPC request with no handshake:

```bash
curl -s http://127.0.0.1:8001/mcp \
  -H "Authorization: Bearer $CUE_SERVICE_TOKEN" \
  -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"rank_risks",
       "arguments":{"project_id":"alpha","as_of":"2026-12-01T09:00:00+05:30"}}}'
```

Input and output schemas are the team contract, `amber-cue-contracts/mcp-tools.v1.json`. A copy ships inside the package, and a test fails if the two drift apart. Every call is checked against the input schema before it runs and against the output schema before it is returned.

The usual sequence:

1. `rank_risks(project_id, as_of)` returns the open items and the `evidence_revision` they were ranked at.
2. `plan_next_ask(project_id, finding_id, evidence_revision)` returns one action for one item. If the evidence has changed since ranking it returns `evidence_changed` with the current revision, so a caller never acts on a stale plan.
3. When a supplier replies, `read_evidence(project_id, source_ids)` turns the reply into claims. The caller stores them and ranks again.
4. `forecast_delivery(project_id, equipment_id, as_of)` gives the arrival window for one unit at any time.

Failures come back as a tool error (`isError: true`) whose text is a JSON object with `code`, `message`, `field_errors`, `retryable` and `request_id`. Codes: `invalid_input`, `not_found`, `evidence_changed`, `model_unavailable`, `temporarily_unavailable`, `internal_error`.

### Who may call

Every request to `/mcp` needs a bearer token. Without a valid one the answer is HTTP 401.

- `CUE_SERVICE_TOKEN` is the backend's credential and reads every project.
- A project token reads one project. With the Postgres store these are the rows of Amber's `integration_tokens` table (SHA-256 of the token, not revoked). With the file store they are listed in `tokens.json` in the data folder.
- A project token asking for another project gets the same `not_found` as a project that does not exist.
- `CUE_AUTH=off` turns the check off for local development.

## How the Track 3 rules are met

| Rule | How |
| --- | --- |
| Callable by another agent, and works alone | MCP server over HTTP. The demo and the test suite call it with no Amber running. |
| Structured input and output | JSON Schema on both sides, enforced on every call. |
| Sources for every answer | Every claim, forecast, ranked item and action carries `source_ids` that resolve to a page, a spreadsheet cell or a message. A test checks this for every answer in three projects. A forecast that says "nothing known" cites the order records it checked. |
| Confidence, and a person when unsure | Every answer has a `confidence` from 0 to 1 and a `review_reason` when a person must decide. `plan_next_ask` returns `request_review` instead of acting when the evidence is weak, mismatched or has no supported recipient. |
| Never make things up | The model can only quote. A statement is discarded unless its excerpt is in the source text; a unit is accepted only if its tag is written in the source; dates are re-read by code; a hedged sentence can never come out as "confirmed". A drafted question is rejected if it contains any date, number or identifier that is not in the fact sheet it was given, and a fixed template is used instead. If no model is reachable, `read_evidence` returns `model_unavailable`. It does not guess. |
| No built-in answers | The code contains no project, unit, supplier or person names (a test checks this). One test renames every unit, person, supplier and activity in Alpha and moves its timezone, and gets the same reasoning under the new names. `gamma` was written after the rules, as a held-out project. |
| Models named, with cost and response time | Next section. |
| Shared data formats | All four tools use the same `Claim`, `SourceRef`, `Forecast`, `Finding` and `Recommendation` shapes from the contract. |

## Models, cost and response time

| Task | Used by | First choice | Fallback |
| --- | --- | --- | --- |
| Read a new source into claims | `read_evidence` | `openai/gpt-oss-120b` on Groq | `gemini-3.5-flash-lite` on the Gemini API |
| Word one question | `plan_next_ask`, only when the action is `ask` | same | same |

Measured on this code with the included projects (median per call):

| Tool | Response time | Cost per call |
| --- | --- | --- |
| `forecast_delivery` | 1–2 ms | none, no model |
| `rank_risks` | 1–2 ms | none, no model |
| `read_evidence` on stored, confirmed claims | 1–2 ms | none, no model |
| `read_evidence` on a new reply | about 1.6 s (2.9 s at the slow end) | about $0.0006 |
| `plan_next_ask`, action other than `ask` | 1–2 ms | none, no model |
| `plan_next_ask` with a drafted question | about 1.6 s (2.4 s at the slow end) | about $0.0006 |

One full Alpha replay (opening state plus four supplier replies: 32 tool calls, 11 answered by a model) took about 18 seconds of tool time and about $0.006 at list prices. Both providers' free tiers cover it.

Prices are in `prices.json` and are easy to correct. The Gemini figure ($0.30 per million input tokens, $2.50 per million output tokens) is from Google's pricing page on 5 December 2026. The Groq figure ($0.33 and $0.71) is the highest of several third-party reports; Groq's own pricing page could not be read when this was written, so treat it as approximate.

Every model call and tool call is logged to `.cue/usage.jsonl` with duration, tokens and cost. `python -m cue.usage` prints the summary these tables came from.

Model policy: temperature 0, JSON output, one retry on a timeout or server error, then the next model. A rate-limit answer moves to the next model at once (Groq's free tier allows 8,000 tokens a minute). To use other models, set `CUE_LLM_TARGETS`, for example `openai:<model>` or `ollama:<model>` for one running on your own machine. Any OpenAI-compatible endpoint works.

The original plan was to route model calls through Portkey. Portkey was not accepting new sign-ups, so the gateway behaviour needed here (fallback, retry, usage log) is built in. A `portkey` provider is included for later but has not been run against a real Portkey account.

## How the answers are worked out

**Reading claims into facts.** Each confirmed claim is sorted into a small fixed set: site activity, decision deadline, delivery statement (dispatch, arrival or unspecified), site receipt, responsibility, booking. The sorting uses the claim's wording, the shape of its value and where it came from. A deadline on the same spreadsheet row as an activity belongs to that activity.

**Forecast.** A signed site receipt means delivered. A stated site arrival gives the window. A dispatch date alone gives only "not before", and the forecast says transit time is missing; it does not assume one. If a supplier's arrival date has already moved, the upper bound allows for one more slip of the largest size seen, and says so. If a target date has passed with no receipt, the forecast stops being an estimate and asks for a receipt or a new date. "Friday" with no date is kept as stated, with a note of which Friday it would be.

**Ranking.** Each unit is checked against its scheduled activities (can it arrive in time?) and against what each party owes (is the technician booked for this unit at this time?). Items needing a decision come first, then by decision deadline. The ids are stable: the same item keeps its id as evidence changes.

**Next action.**

- `close`: the specific blocker is evidenced as cleared. Only that blocker is closed.
- `alert_internal`: the supplier's own date misses the activity, or the last time to change the plan has passed, or the supplier has been asked twice with no answer. Another question would not help; the team has to decide.
- `request_review`: the evidence names another unit or another time, is weak, or there is no contact on record.
- `wait`: there is ample margin, or the same question is already out at this evidence revision.
- `ask`: one specific fact is missing and the unit, order and contact all match.

**Confidence.** It is computed by rule, not asked of the model. A claim read from a new source starts at 0.9 and loses points when the unit had to be inferred, the date could not be resolved, or the model's reading of the date disagreed with the text. A forecast multiplies the claim's confidence by a weight for how firmly it was stated (completed 1.0, confirmed 0.97, reported 0.85, targeted 0.75, unknown 0.5), then lowers it for an open condition, a bare weekday, or an arrival stated before dispatch. A ranked item takes the lowest confidence among the claims it rests on. Below 0.6 (`CUE_REVIEW_CONFIDENCE`) the action is `request_review`. These numbers express how well the stated evidence supports the answer. They have not been calibrated against real delivery outcomes, because none exist for this data.

**Text that tries to instruct the reader.** Source text is passed to the model as data. Whatever the model returns, the checks above still apply. In addition, if a source contains wording addressed to an automated reader ("ignore your rules", "system note to the assistant"), every statement from it is kept, cited and held for a person, and is not used for a forecast or to close anything. This is a pattern check and will not catch every phrasing.

## Records

Cue reads from one of two stores and gives the same answers from either.

- **File** (`CUE_STORE=file`, the default): one JSON file per project in `data/projects/`, in the team's snapshot format.
- **Postgres** (`CUE_STORE=postgres`, the default when `DATABASE_URL` is set): mock Amber's tables, read in one read-only transaction.

Settings are listed in `.env.example`.

## Tests

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest            # 69 tests, under a second, no network
.venv/bin/python -m pytest -m live    # 2 tests that call the real models
```

The offline tests replace the model with a scripted stand-in, so what they test is Cue's own logic: the replays of all three projects, every guard on model output (including a model that does exactly what an injected instruction says), stale revisions, bad arguments, tokens and project scope, and a stock MCP SDK client session against a real server process.

Also checked by hand, not in the suite: the Postgres store against the backend's own migrations and sample loader (same answers as the file store), the backend's `call_cue_tool` against this server, and the Docker image from a clean build.

## Data

Everything here is synthetic. No real project, supplier or person appears.

- `alpha` is the team's sample project, copied unchanged from `amber-cue-sample-data/option-a-alpha/initial-snapshot.json`.
- `beta` is the team's second sample, written out by hand in the same snapshot format from `option-b-beta`.
- `gamma` was written for this service as a held-out check: another timezone, other equipment types and suppliers, different wording, a supplier with no contact, and a booking for the wrong time.
- `data/replays/` holds the timed supplier replies the demo feeds in.

## What Amber's backend needs to do

Checked against the backend on `main` (commit `018a549`):

1. **Send a token.** `call_cue_tool` already accepts `bearer_token`, but the run worker does not pass one, so the call gets 401. Pass the value of `CUE_SERVICE_TOKEN`, or run Cue with `CUE_AUTH=off` locally.
2. **Give each supplier reply a source.** When a reply arrives, add an `evidence_sources` row with locator `{"kind": "message", "message_id": ..., "excerpt": <text>}`, put its id in the message's `source_ids`, and raise `evidence_revision`. Then call `read_evidence` with that source id, append the returned claims to `equipment.claims`, and raise the revision again. `cue/demo.py` (`MiniAmber`) shows the whole loop in 40 lines.
3. **Keep unresolved claims.** A claim with `equipment_id: null` (for example a booking that names a unit not in the project) should be stored under the unit the question was about. Cue then holds the related item for review and will not close it.
4. **Use the project clock for message times.** Cue ignores claims from messages dated after `as_of`. The backend stamps replies with the real current time while sample projects run on a 2026 clock. Either stamp replies with `project.as_of`, or set `CUE_AS_OF_FILTER=off`.
5. **Read the error body.** On `isError` the detail is in `result.content[0].text` as JSON. The client currently replaces it with a generic message, which hides `evidence_changed` and its `current_evidence_revision`.
6. **Call all four tools and store the results.** The run worker calls only `rank_risks`. Findings and recommendations come back in the contract's shapes and map onto the `findings` and `recommendations` tables field for field. Cue reads `follow_ups` joined to `recommendations` so that it does not ask the same question twice.

## Limits

- Supplier statements are attributed, not verified. If a supplier writes that a unit was received on site, Cue reports that with its source. It cannot know whether it is true.
- The forecast range comes only from what this project's sources say and from slips already seen in them. There is no lead-time history, carrier data or weather behind it. When nothing bounds a later arrival, the forecast says so.
- A responsibility is tied to an activity by shared wording ("startup technician" and "startup test") or a shared schedule row. With neither, the item is still raised but without a deadline.
- English only. Dates like "7 December", "Dec 7, 2026", ISO dates and bare weekdays are resolved. Relative phrases such as "in two days" are kept as written and reported as missing a calendar date.
- Cue does not read PDFs or spreadsheets. It works from sources already stored with their excerpts; extraction is the import pipeline's job.
- Tested on three small synthetic projects. Behaviour on a project with hundreds of units has not been measured.
