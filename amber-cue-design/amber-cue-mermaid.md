# Amber Cue · Mermaid architecture and team handoff

**Round 1 design** for the mock Amber procurement agent and its four Cue specialists.

Open the HLD first for the system boundary. Use the LLD and sequence diagrams at implementation time. Each sequence runs from top to bottom. Solid arrows represent calls or writes, dotted arrows represent returned results or notifications, and an `alt` block shows alternative outcomes.

The `source/` folder contains one editable Mermaid file per diagram. The matching `svg/` file is a scalable preview for teammates reading without a Mermaid renderer. For Notion, paste the contents of an individual `.mmd` file into a Mermaid code block.

| Owner | Deliver first | Handoff |
|---|---|---|
| A · React | Show the CH-01 issue, evidence, approval and settings from fixtures. | Connect the approved action and replayable events to B’s API. |
| B · Mock Amber | Persist one Alpha review and simulated send. Own HTTP, permissions, PostgreSQL, jobs and sending. | Call C’s MCP tools and expose publication/storage interfaces to D. |
| C · Cue | Return independently testable, cited results from all four tools. Own the shared Portkey adapter. | Give B the project-scoped MCP endpoint and D the ingestion Config mapping. |
| D · Data and evaluation | Build the Beta PDF/CSV draft builder, Alpha sample and held-out commissioning cases. | Verify the integrated demo, cross-project isolation and performance against the least-spare-time baseline. |

**First integration checkpoint.** Open Alpha, ask Cue about CH-01 through Amber, approve the cited follow-up and see exactly one simulated send after a retry. The second checkpoint adds the wrong-unit reply, the matching technician booking and a corrected Beta import.

## High-level design (HLD)

**Where does each piece run?** React calls mock Amber through the versioned HTTP API. The external client and Amber both use Cue’s authenticated MCP interface. Amber and Cue run in the same Python service.

[Editable Mermaid](source/01-high-level-design.mmd) · [Rendered preview](svg/01-high-level-design.svg)

```mermaid
flowchart TB
    PM["Project manager"] --> UI["React workspace"]
    EXT["External MCP client"]
    subgraph Backend["One Python service"]
        A["Mock Amber · /api/v1"]
        C["Four Cue specialists · /mcp"]
        A <-->|"Scoped MCP calls and results"| C
    end
    UI <-->|"HTTP session · SSE or polling"| A
    EXT <-->|"Project token · Streamable HTTP"| C
    A <-->|"Project state and events"| DB[("PostgreSQL")]
    C -->|"Scoped reads"| DB
    A <-->|"PDF and CSV originals"| FILES["Persistent file storage"]
    A -->|"Import proposals"| GW["Portkey · saved Config IDs"]
    C -->|"Evidence extraction and wording"| GW
    GW --> PROVIDER["Configured model providers"]
```

## Low-level design (LLD)

**Who owns a request inside the service?** Amber validates browser requests, saves work, calls Cue and enforces dispatch rules. Each MCP tool reads the scoped project snapshot. The run queue and project records shown here live in the same PostgreSQL database. The import, evidence and wording calls share a server-side Portkey adapter.

[Editable Mermaid](source/02-low-level-design.mmd) · [Rendered preview](svg/02-low-level-design.svg)

```mermaid
flowchart TB
    subgraph Amber["Mock Amber · HTTP and workflow"]
        HTTP["FastAPI routes · session, CSRF and project scope"]
        RUN["Run worker · claim jobs and resume saved steps"]
        IMPORT["Import handler · parse, review and publish"]
        INBOX["Review resolution and simulated dispatch"]
        STREAM["Read committed events · SSE or polling"]
        HTTP -->|"Durable trigger"| JOBS[("Run queue in PostgreSQL")]
        JOBS --> RUN
        RUN -->|"Upload job"| IMPORT
        RUN -->|"Evaluate follow-up"| INBOX
        HTTP -->|"Review or pause"| INBOX
        HTTP -->|"Watch activity"| STREAM
    end
    subgraph Cue["Cue · project-scoped MCP server"]
        MCP["Validate token, tool input and project scope"]
        READ["read_evidence"]
        FORE["forecast_delivery"]
        RANK["rank_risks"]
        PLAN["plan_next_ask"]
        MCP --> READ
        MCP --> FORE
        MCP --> RANK
        MCP --> PLAN
    end
    RUN <-->|"Call selected tools and receive structured results"| MCP
    MCP -->|"Read confirmed evidence revision"| FACTS[("Project records in PostgreSQL")]
    IMPORT -->|"Publish reviewed revision"| FACTS
    IMPORT -->|"Keep originals"| FILES["Source file storage"]
    IMPORT -->|"Ingestion config"| GW["Portkey adapter"]
    READ -->|"Evidence config"| GW
    PLAN -->|"Wording config"| GW
    RUN -->|"Persist accepted results and events"| FACTS
    INBOX -->|"Commit approved or eligible send and event together"| FACTS
    STREAM -->|"Read by project cursor"| FACTS
```

## Sequence · Alpha’s chiller approval

**What happens between a dashboard question and a simulated send?** The supplier says “targeting Friday,” but the team must decide by Wednesday noon whether to move the crane booking. Automation is off. A 202 means the job was saved. The UI learns the outcome from saved events, including after a reconnect. If dispatch eligibility changes before the send, Amber holds or reassesses the ask.

[Editable Mermaid](source/03-sequence-alpha-approval.mmd) · [Rendered preview](svg/03-sequence-alpha-approval.svg)

```mermaid
sequenceDiagram
    autonumber
    actor PM as Project manager
    participant UI as React
    participant A as Mock Amber
    participant C as Cue via MCP
    participant DB as PostgreSQL
    PM->>UI: Ask what needs attention in Alpha
    UI->>A: sendMessage(text, client_message_id)
    A->>DB: Commit message, run and queued event
    A-->>UI: 202 with message_id and run_id
    A->>C: read_evidence for CH-01
    C-->>A: Friday is a target with an unclear milestone
    A->>C: forecast_delivery for CH-01
    C-->>A: Insufficient evidence for site arrival
    A->>C: rank_risks for Alpha
    C-->>A: Crane decision due Wednesday noon
    A->>C: plan_next_ask(finding_id, evidence_revision)
    C-->>A: Ask the supplier whether Friday means dispatch or arrival
    A->>DB: Save recommendation and open review at revision 7
    A-->>UI: review.opened via SSE
    UI->>A: getIssue and listReviews
    A-->>UI: Draft, recipient, sources and review versions
    PM->>UI: Approve the displayed draft
    UI->>A: resolveReview(approve, expected_version, evidence_revision)
    alt Evidence or review is stale
        A-->>UI: 409 and current revision
        UI->>A: Reload the issue for fresh review
    else Exact draft is current and allowed
        A->>DB: Commit review resolution and enqueue its run
        A-->>UI: 202 with run_id
        A->>DB: Recheck pause, recipient, revision and duplicate action
        opt Dispatch still eligible
            A->>DB: Atomically record one simulated send and its event
            A-->>UI: followup.sent via SSE
        end
    end
```

## Sequence · Auto Follow-Ups and commissioning

**What happens when a reply confirms the wrong chiller?** OFCI means owner-furnished, contractor-installed. Alpha’s agreement separately assigns the startup technician to the supplier. A new reply starts its own run. A CH-02 booking leaves CH-01 open. Matching equipment and test time clear only the technician blocker. The project default is inherit, and an explicit project override wins over the workspace default.

[Editable Mermaid](source/04-sequence-alpha-auto-and-ofci.mmd) · [Rendered preview](svg/04-sequence-alpha-auto-and-ofci.svg)

```mermaid
sequenceDiagram
    autonumber
    actor PM as Project manager
    participant UI as React
    participant A as Mock Amber
    participant C as Cue via MCP
    participant DB as PostgreSQL
    PM->>UI: Enable Auto Follow-Ups for Alpha and confirm
    UI->>A: setProjectSettings(on, expected_version)
    A->>DB: Save Alpha override
    A-->>UI: Effective on, source project
    Note over A,C: CH-01 is on site. The supplier owes a startup technician.
    A->>C: Rank the missing booking and plan the next ask
    C-->>A: Ask the named supplier for CH-01 booking and test time
    A->>DB: Queue ask, then recheck eligibility at dispatch
    alt Paused, superseded, or automation switched off
        A->>DB: Hold, reassess or route to approval
    else Still eligible
        A->>DB: Commit one simulated question and event
        A-->>UI: followup.sent
    end
    Note over UI,DB: On the sent path, each new reply starts a fresh run.
    loop Each simulated supplier reply
        UI->>A: simulateReply(text, client_message_id)
        A->>DB: Deduplicate and save new reply and run
        A-->>UI: 202 with existing or new IDs
        opt New reply
            A->>C: Read booking, check unit and time, plan next action
            alt Reply names CH-02
                C-->>A: request_review for wrong unit
                A->>DB: Keep CH-01 open and save review
                A-->>UI: review.opened with both sources
            else CH-01 and required test time match
                C-->>A: close the technician blocker with citations
                A->>DB: Save closure and supersede any obsolete review
                A-->>UI: project.updated
            else Booking details still missing
                C-->>A: Ask, wait or review based on current evidence
                A->>A: Apply the current policy again
            end
        end
    end
```

## Sequence · Beta’s reviewed import

**When can uploaded records influence Cue?** The original PDF or CSV keeps its project-scoped location. Portkey proposes records. A project manager reviews the versioned draft and confirms it. The publication transaction makes that revision available for decisions. Amber can preserve open questions when some inputs are missing.

[Editable Mermaid](source/05-sequence-beta-import.mmd) · [Rendered preview](svg/05-sequence-beta-import.svg)

```mermaid
sequenceDiagram
    autonumber
    actor PM as Project manager
    participant UI as React
    participant A as Mock Amber
    participant F as Source storage
    participant DB as PostgreSQL
    participant G as Portkey
    PM->>UI: Upload Beta purchase order and schedule
    UI->>A: uploadImport(PDF, CSV, idempotency key)
    A->>F: Preserve validated originals
    A->>DB: Commit Beta import, run and source metadata
    A-->>UI: 202 with import_id and run_id
    A->>F: Read pages and CSV rows with source locators
    A->>G: Request draft records via saved ingestion Config
    G-->>A: Candidate fields and evidence references
    A->>A: Validate types, excerpts and project references
    A->>DB: Save editable draft, conflicts and open questions
    A-->>UI: import.ready via SSE
    UI->>A: getImport
    A-->>UI: Draft, sources and version
    PM->>UI: Correct a mapping and review the draft
    UI->>A: editDraft(full draft, expected_version)
    A-->>UI: Saved draft with newer version
    UI->>A: confirmImport(expected_version, idempotency key)
    alt Submitted version is stale
        A-->>UI: 409 and current version
    else Version matches
        A->>DB: Save confirmation run
        A-->>UI: 202 with run_id
        A->>DB: Revalidate, publish reviewed Beta revision and event
        A-->>UI: import.confirmed, then refresh Beta
    end
```

## Sequence · External MCP client

**How does another agent invoke a specialist?** The owner obtains a revocable read token for one project. This example shows a rank call followed by a planner call. A client that already has a valid finding ID and revision can call the planner directly. Each tool call rechecks token scope and revocation.

[Editable Mermaid](source/06-sequence-external-mcp.mmd) · [Rendered preview](svg/06-sequence-external-mcp.svg)

```mermaid
sequenceDiagram
    autonumber
    actor PM as Project owner
    participant UI as React
    participant A as Amber HTTP API
    participant E as External MCP client
    participant C as Cue MCP server
    participant DB as PostgreSQL
    PM->>UI: Create a token for Alpha
    UI->>A: issueToken(label)
    A->>DB: Save token verifier and Alpha scope
    A-->>UI: 201 with token ID and one-time secret
    PM->>E: Configure Alpha bearer token
    E->>C: Initialize Streamable HTTP session
    C-->>E: Negotiated protocol and capabilities
    E->>C: Initialized notification
    E->>C: tools/list
    C-->>E: Four tools and their schemas
    E->>C: tools/call rank_risks for Alpha
    C->>DB: Verify token and read scoped snapshot
    C-->>E: Structured findings and evidence revision
    E->>C: tools/call plan_next_ask for a finding at that revision
    C-->>E: Cited recommendation
    Note over E,C: The client has no tool for approvals, sends or settings.
    PM->>UI: Revoke the token
    UI->>A: revokeToken(token_id)
    A->>DB: Mark verifier revoked
    A-->>UI: 204
    E->>C: Next tool call with the same bearer
    C-->>E: HTTP 401
```

## Logical evidence data model (ERD)

**Which records connect evidence to a review?** This is the decision-making subset of the domain model. A claim can refer to an unresolved item. A finding can have a review even when there is no follow-up yet. Record version protects an edit, evidence revision identifies the facts behind a decision, and event cursor tracks replay position. Physical tables and indexes remain implementation choices.

[Editable Mermaid](source/07-evidence-data-model.mmd) · [Rendered preview](svg/07-evidence-data-model.svg)

```mermaid
erDiagram
    WORKSPACE ||--o{ PROJECT : owns
    PROJECT ||--o{ EQUIPMENT : tracks
    PROJECT ||--o{ SOURCE_REF : scopes
    PROJECT ||--o{ CLAIM : stores
    SOURCE_REF }o--o{ CLAIM : supports
    EQUIPMENT o|--o{ CLAIM : identifies
    PROJECT ||--o{ FINDING : contains
    EQUIPMENT o|--o{ FINDING : concerns
    SOURCE_REF }o--o{ FINDING : supports
    FINDING ||--o{ RECOMMENDATION : informs
    RECOMMENDATION ||--o{ FOLLOW_UP : proposes
    FINDING ||--o{ REVIEW : raises
    FOLLOW_UP o|--o{ REVIEW : may_require
    PROJECT ||--o{ RUN : schedules
    PROJECT ||--o{ EVENT : logs
    RUN o|--o{ EVENT : produces
```

