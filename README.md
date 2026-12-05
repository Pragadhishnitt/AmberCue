# Amber Cue

Amber Cue is an evidence-first procurement assistant for construction teams (Kaya AI Grand Challenge, Track 3). It tracks long-lead equipment deliveries, installation and commissioning obligations, and decision deadlines so project managers ask the right person the right question before a site plan slips.

Every answer cites the source record it came from (`pdf`, `csv`, `message`, or `manual`), carries a deterministic confidence score, and routes ambiguity or scope mismatches to human review instead of guessing.

---

## Architecture

Amber Cue splits ownership cleanly across two interfaces and a single Portkey model gateway:

- **React Workspace (`src/`)**: Public landing page, session/CSRF-authenticated workspace, issue & evidence drawer, review approval controls, integration token manager, and simulated supplier inbox/clock demo controls.
- **Mock Amber Backend (`backend/`, FastAPI on `:8000`)**: Owns PostgreSQL persistence (`alembic/`), sessions, settings precedence, idempotency, run execution, human review gates, simulated dispatch, and SSE/polling event streams (`/api/v1/*`), plus a `/mcp` reverse proxy to Cue.
- **Cue MCP Server (`cue/`, Streamable HTTP on `:8001/mcp` and proxied at `:8000/mcp`)**: Read-only specialist layer exposing four contract-validated MCP tools:

| Tool | Question it answers | Uses Portkey LLM? |
| --- | --- | --- |
| `read_evidence` | What do these sources state, and about which unit? | Only for unread sources without confirmed claims |
| `forecast_delivery` | When will this unit arrive on site, and how sure is that? | No (deterministic date & slip arithmetic) |
| `rank_risks` | Which open items threaten a scheduled activity, most urgent first? | No (deterministic deadline & obligation ranking) |
| `plan_next_ask` | What is the one next action: `ask`, `alert_internal`, `wait`, `request_review`, or `close`? | Only to word an `ask` question; falls back to template if unavailable |

- **Portkey AI Gateway (`cue/cue/llm.py`)**: All model calls (`evidence`, `wording`, `ingestion`) route through `portkey_ai.Portkey` using server-side saved Config IDs (`PORTKEY_AGENTS_CONFIG_ID`, `PORTKEY_DOCUMENTS_CONFIG_ID`, or per-task `PORTKEY_<TASK>_CONFIG_ID`). Provider selection, model overrides, and fallback chains live in Portkey Configs; Python adds bounded retry, strict JSON/grounding validation, and usage/cost logging.

Contracts live in [`amber-cue-contracts/`](amber-cue-contracts/) and Mermaid architecture diagrams in [`amber-cue-design/`](amber-cue-design/).

---

## Quick Start

### 1. Environment Configuration

Copy the unified template and populate your database and Portkey credentials:

```bash
cp .env.example .env
```

Key variables in `.env`:
- `DATABASE_URL` / `DIRECT_URL`: PostgreSQL connection strings (or use `--profile local-db` with Docker Compose).
- `PORTKEY_API_KEY`: Server-side Portkey API key.
- `PORTKEY_AGENTS_CONFIG_ID`: Saved Portkey Config ID for `read_evidence` and `plan_next_ask` wording (can also be overridden per task with `PORTKEY_EVIDENCE_CONFIG_ID` / `PORTKEY_WORDING_CONFIG_ID` and `PORTKEY_*_REQUEST_MODEL`).
- `PORTKEY_DOCUMENTS_CONFIG_ID`: Saved Portkey Config ID for document ingestion (`PORTKEY_INGESTION_CONFIG_ID`).
- `CUE_SERVICE_TOKEN`: Shared bearer token used by Amber's backend to authenticate with Cue's `/mcp` endpoint.

### 2. Run Everything with Docker Compose

```bash
docker compose up --build
```

Services started:
- **Frontend**: `http://localhost:5173` (Nginx proxies `/api/`, `/mcp`, and `/health` to `backend`)
- **Backend API & MCP proxy**: `http://localhost:8000` (`/api/v1/*`, `/mcp`, `/health`)
- **Cue MCP Server**: `http://localhost:8001` (`/mcp`, `/health`)
- **Optional local PostgreSQL**: `docker compose --profile local-db up --build`

### 3. Run the Cue Specialists & Demo Standalone (File Store)

Requires Python 3.11+:

```bash
cd cue
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
CUE_STORE=file .venv/bin/python -m cue.demo alpha
```

`cue.demo` boots a local Cue MCP server against a temporary copy of `alpha`, `beta`, or `gamma`, calls all four tools over HTTP MCP, feeds supplier replies through Portkey, and prints forecasts, ranked risks, recommendations, drafted questions, and cited sources.

To run the standalone Cue MCP service:

```bash
cd cue
.venv/bin/python -m cue   # serves http://127.0.0.1:8001/mcp and /health
```

---

## Calling the MCP Tools

Both `http://localhost:8000/mcp` (via backend proxy) and `http://localhost:8001/mcp` speak stateless Streamable HTTP MCP and require `Authorization: Bearer <token>` (either `CUE_SERVICE_TOKEN` or a project-scoped `integration_tokens` secret):

```bash
curl -s http://localhost:8000/mcp \
  -H "Authorization: Bearer $CUE_SERVICE_TOKEN" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "rank_risks",
      "arguments": {"project_id": "alpha", "as_of": "2026-12-01T09:00:00+05:30"}
    }
  }'
```

Every call validates inputs and outputs against [`amber-cue-contracts/mcp-tools.v1.json`](amber-cue-contracts/mcp-tools.v1.json). Domain errors return `isError: true` with a JSON `ApiError` body (`invalid_input`, `not_found`, `evidence_changed`, `model_unavailable`, `temporarily_unavailable`, `internal_error`).

---

## Verification & Evaluation

### Offline & Live Cue Tests

```bash
cd cue
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest            # offline logic, guards, auth, schema & MCP server tests
.venv/bin/python -m pytest -m live    # live Portkey read_evidence + prompt-injection tests
CUE_STORE=file .venv/bin/python -m cue.usage   # latency, token, and cost summary from .cue/usage.jsonl
```

### Contract Validation

```bash
cd amber-cue-contracts
../cue/.venv/bin/python validate_contracts.py
```

### Frontend Checks

```bash
npm install
npm test
npm run build
```

### Sample & Reference Data

- [`amber-cue-sample-data/`](amber-cue-sample-data/): Prepared Alpha snapshot/replays and Beta PDF/CSV upload fixtures.
- [`amber-cue-reference-data/`](amber-cue-reference-data/): 120 synthetic scenarios across 12 categories (`development`, `validation`, and `reserved_evaluation` splits) plus 8 multi-step replay scripts (`R01`–`R08`). Follow [`amber-cue-reference-data/START-HERE.md`](amber-cue-reference-data/START-HERE.md) and keep `reserved_evaluation` out of prompt tuning and model selection.

---

## Grounding, Safety & Limits

- **No invented facts**: Model-extracted claims must quote a contiguous substring in the source, reference a unit tag actually written in the source, and pass code-level date parsing and hedge/cancellation checks. Drafted questions are rejected and replaced with a deterministic template if they introduce any number, identifier, or date missing from the fact sheet.
- **Prompt-injection tripwires**: Sources containing automated-reader instructions (e.g., rules/settings/automation overrides) are retained for citation but flagged with `review_reason` and held for human review instead of clearing blockers or setting forecasts.
- **Partial receipts & scope mismatches**: Receipts noting excluded or missing components remain `insufficient_evidence` until complete; wrong-unit, wrong-project, or conflicting responsibility records route to `request_review`.
- **Telemetry**: Every tool and Portkey call logs task, Config ID, Portkey trace ID, provider, reported model, duration, tokens, and cost (null when unpriced in `cue/prices.json`) to `.cue/usage.jsonl`.
- **Limits**: Cue reads already-extracted source records and excerpts (PDF/CSV parsing belongs to the upload/import pipeline), attributes supplier claims rather than verifying physical truth, and resolves English calendar dates and fixed timezone abbreviations.
