import { AmberError } from "./errors";
import {
  createBetaDraftTemplate,
  createInitialAlphaState,
  SAMPLE_DOC_URLS,
  type MockProjectState,
} from "./mockData";
import { sessionStore } from "./sessionStore";
import type {
  Accepted,
  AmberApi,
  ClockInput,
  Credentials,
  DraftChange,
  Equipment,
  Event,
  EventPage,
  Finding,
  FollowUp,
  Forecast,
  ImportAccepted,
  ImportDraft,
  Issue,
  Message,
  MessageAccepted,
  MessageInput,
  NewProject,
  Order,
  Overview,
  Project,
  ProjectChange,
  ProjectSettings,
  Recommendation,
  Registration,
  ReplyInput,
  Resolution,
  Review,
  Run,
  Session,
  SourceRef,
  Supplier,
  Token,
  TokenInfo,
  TokenRequest,
  Upload,
  VersionCheck,
  WorkspaceChange,
  WorkspaceSettings,
} from "./types";

class MockEventSource extends EventTarget implements EventSource {
  static readonly CONNECTING = 0 as const;
  static readonly OPEN = 1 as const;
  static readonly CLOSED = 2 as const;
  readonly CONNECTING = 0 as const;
  readonly OPEN = 1 as const;
  readonly CLOSED = 2 as const;

  readonly url: string;
  readonly withCredentials = false;
  readyState: 0 | 1 | 2 = 0;

  onopen: ((this: EventSource, ev: globalThis.Event) => unknown) | null = null;
  onmessage: ((this: EventSource, ev: MessageEvent<unknown>) => unknown) | null =
    null;
  onerror: ((this: EventSource, ev: globalThis.Event) => unknown) | null = null;

  private unsubscribe: (() => void) | null = null;
  private openTimer: ReturnType<typeof setTimeout> | null = null;

  constructor(
    url: string,
    subscribeFn: (emit: (event: Event) => void) => () => void,
    initialEvents: Array<Event>
  ) {
    super();
    this.url = url;
    this.openTimer = setTimeout(() => {
      if (this.readyState === 2) return;
      this.readyState = 1;
      const openEvt = new globalThis.Event("open");
      this.dispatchEvent(openEvt);
      this.onopen?.call(this, openEvt);
      for (const ev of initialEvents) {
        this.emit(ev);
      }
      this.unsubscribe = subscribeFn((ev) => {
        if (this.readyState === 1) {
          this.emit(ev);
        }
      });
    }, 10);
  }

  private emit(ev: Event): void {
    const msgEvent = new MessageEvent<string>(ev.type, {
      data: JSON.stringify(ev),
      lastEventId: String(ev.cursor),
    });
    this.dispatchEvent(msgEvent);
    this.onmessage?.call(this, msgEvent);
  }

  override addEventListener<K extends keyof EventSourceEventMap>(
    type: K,
    listener: (this: EventSource, ev: EventSourceEventMap[K]) => unknown,
    options?: boolean | AddEventListenerOptions
  ): void;
  override addEventListener(
    type: string,
    listener: (this: EventSource, event: MessageEvent<unknown>) => unknown,
    options?: boolean | AddEventListenerOptions
  ): void;
  override addEventListener(
    type: string,
    listener: EventListenerOrEventListenerObject | null,
    options?: boolean | AddEventListenerOptions
  ): void;
  override addEventListener(
    type: string,
    listener:
      | EventListenerOrEventListenerObject
      | ((this: EventSource, event: MessageEvent<unknown>) => unknown)
      | null,
    options?: boolean | AddEventListenerOptions
  ): void {
    super.addEventListener(
      type,
      listener as EventListenerOrEventListenerObject | null,
      options
    );
  }

  override removeEventListener<K extends keyof EventSourceEventMap>(
    type: K,
    listener: (this: EventSource, ev: EventSourceEventMap[K]) => unknown,
    options?: boolean | EventListenerOptions
  ): void;
  override removeEventListener(
    type: string,
    listener: (this: EventSource, event: MessageEvent<unknown>) => unknown,
    options?: boolean | EventListenerOptions
  ): void;
  override removeEventListener(
    type: string,
    listener: EventListenerOrEventListenerObject | null,
    options?: boolean | EventListenerOptions
  ): void;
  override removeEventListener(
    type: string,
    listener:
      | EventListenerOrEventListenerObject
      | ((this: EventSource, event: MessageEvent<unknown>) => unknown)
      | null,
    options?: boolean | EventListenerOptions
  ): void {
    super.removeEventListener(
      type,
      listener as EventListenerOrEventListenerObject | null,
      options
    );
  }

  close(): void {
    this.readyState = 2;
    if (this.openTimer) {
      clearTimeout(this.openTimer);
      this.openTimer = null;
    }
    this.unsubscribe?.();
    this.unsubscribe = null;
  }
}

function clone<T>(value: T): T {
  return JSON.parse(JSON.stringify(value)) as T;
}

const COOKIE_KEY = "amber_mock_user=";

function readMockCookieUser(): string | null {
  if (typeof document === "undefined") return null;
  const parts = document.cookie.split(";").map((s) => s.trim());
  for (const part of parts) {
    if (part.startsWith(COOKIE_KEY)) {
      const val = decodeURIComponent(part.slice(COOKIE_KEY.length));
      return val || null;
    }
  }
  return null;
}

function writeMockCookieUser(username: string | null): void {
  if (typeof document === "undefined") return;
  if (username) {
    document.cookie = `${COOKIE_KEY}${encodeURIComponent(username)}; path=/; SameSite=Lax`;
  } else {
    document.cookie = `${COOKIE_KEY}; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT`;
  }
}

export class MockAmberApi implements AmberApi {
  private signedInUsername: string | null = readMockCookieUser();
  private workspaceId = "ws-kaya";
  private workspaceSettings: WorkspaceSettings = {
    auto_follow_ups: false,
    version: 1,
  };
  private projects = new Map<string, MockProjectState>();
  private runs = new Map<string, Run>();
  private events = new Map<string, Array<Event>>();
  private cursors = new Map<string, number>();
  private streamSubscribers = new Map<string, Set<(ev: Event) => void>>();
  private tokens = new Map<string, Array<TokenInfo>>();
  private idempotencyRecords = new Map<
    string,
    { fingerprint: string; result: unknown }
  >();
  private messageIdempotency = new Map<
    string,
    { text: string; result: MessageAccepted }
  >();
  private seq = 100;

  constructor(options?: { preauthenticated?: boolean }) {
    if (options?.preauthenticated) {
      this.signedInUsername = "kaya";
      this.issueSession("kaya");
    }
    this.seedInitialProjects();
  }

  private seedInitialProjects(): void {
    const alpha = createInitialAlphaState(
      this.workspaceSettings.auto_follow_ups,
      "alpha"
    );
    this.projects.set("alpha", alpha);
    this.events.set("alpha", []);
    this.cursors.set("alpha", 15);
    this.tokens.set("alpha", [
      {
        id: "tok-alpha-1",
        project_id: "alpha",
        label: "Local Cue MCP Inspector",
        created_at: "2026-12-01T08:00:00+05:30",
        revoked_at: null,
      },
    ]);
  }

  private nextId(prefix: string): string {
    this.seq += 1;
    return `${prefix}-${this.seq}`;
  }

  private issueSession(username: string): Session {
    const csrf = `csrf-${Math.random().toString(36).slice(2)}-${Date.now()}`;
    const session: Session = {
      user_id: `usr-${username.toLowerCase()}`,
      username,
      workspace_id: this.workspaceId,
      csrf_token: csrf,
    };
    this.signedInUsername = username;
    writeMockCookieUser(username);
    sessionStore.set(session);
    return clone(session);
  }

  private requireAuth(requireCsrf = false): void {
    if (!this.signedInUsername) {
      throw new AmberError(401, {
        code: "session_expired",
        message: "Session missing or expired. Sign in to continue.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    if (requireCsrf && !sessionStore.getCsrfToken()) {
      throw new AmberError(403, {
        code: "csrf_invalid",
        message: "CSRF token missing. Refresh session and retry.",
        field_errors: [],
        retryable: true,
        request_id: this.nextId("req"),
      });
    }
  }

  private requireProject(projectId: string): MockProjectState {
    this.requireAuth(false);
    const state = this.projects.get(projectId);
    if (!state) {
      throw new AmberError(404, {
        code: "not_found",
        message: "Project not found in this workspace.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    return state;
  }

  private pushEvent(
    projectId: string,
    partial: Omit<Event, "cursor" | "project_id" | "at"> & { at?: string }
  ): Event {
    const nextCursor = (this.cursors.get(projectId) ?? 0) + 1;
    this.cursors.set(projectId, nextCursor);
    const state = this.projects.get(projectId);
    const ev: Event = {
      cursor: nextCursor,
      project_id: projectId,
      at: partial.at ?? state?.project.as_of ?? new Date().toISOString(),
      run_id: partial.run_id,
      type: partial.type,
      resource_type: partial.resource_type,
      resource_id: partial.resource_id,
      summary: partial.summary,
      ...(partial.message ? { message: clone(partial.message) } : {}),
    };
    const log = this.events.get(projectId) ?? [];
    log.push(ev);
    this.events.set(projectId, log);

    const subs = this.streamSubscribers.get(projectId);
    if (subs) {
      for (const cb of subs) {
        cb(ev);
      }
    }
    return ev;
  }

  private checkIdempotency<T>(
    scope: string,
    key: string,
    fingerprint: string
  ): T | null {
    const mapKey = `${scope}:${key}`;
    const existing = this.idempotencyRecords.get(mapKey);
    if (!existing) return null;
    if (existing.fingerprint !== fingerprint) {
      throw new AmberError(409, {
        code: "idempotency_conflict",
        message: "Idempotency-Key reused with a different request payload.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    return clone(existing.result as T);
  }

  private saveIdempotency(
    scope: string,
    key: string,
    fingerprint: string,
    result: unknown
  ): void {
    this.idempotencyRecords.set(`${scope}:${key}`, {
      fingerprint,
      result: clone(result),
    });
  }

  async register(input: { body: Registration }): Promise<Session> {
    if (input.body.password.length < 8) {
      throw new AmberError(422, {
        code: "invalid_input",
        message: "Password must be at least 8 characters.",
        field_errors: [
          { path: "password", message: "Must be at least 8 characters." },
        ],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    return this.issueSession(input.body.username);
  }

  async login(input: { body: Credentials }): Promise<Session> {
    if (!input.body.username.trim() || !input.body.password) {
      throw new AmberError(401, {
        code: "invalid_credentials",
        message: "Enter both username and password.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    return this.issueSession(input.body.username.trim());
  }

  async getSession(): Promise<Session> {
    const cookieUser = this.signedInUsername ?? readMockCookieUser();
    if (!cookieUser) {
      throw new AmberError(401, {
        code: "session_expired",
        message: "Not signed in.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    return this.issueSession(cookieUser);
  }

  async logout(): Promise<void> {
    this.signedInUsername = null;
    writeMockCookieUser(null);
    sessionStore.clear();
  }

  async listProjects(): Promise<Array<Project>> {
    this.requireAuth(false);
    return Array.from(this.projects.values()).map((s) => clone(s.project));
  }

  async createProject(input: {
    body: NewProject;
    idempotencyKey: string;
  }): Promise<Project> {
    this.requireAuth(true);
    const fp = JSON.stringify(input.body);
    const replay = this.checkIdempotency<Project>(
      "createProject",
      input.idempotencyKey,
      fp
    );
    if (replay) return replay;

    const slug = input.body.name
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-|-$/g, "");
    const baseId = slug || "project";
    const id = this.projects.has(baseId) ? `${baseId}-${this.seq++}` : baseId;
    const project: Project = {
      id,
      name: input.body.name.trim(),
      timezone: input.body.timezone,
      kind: "uploaded",
      status: "draft",
      attention_count: 0,
      evidence_revision: 0,
      settings: {
        auto_follow_ups_mode: "inherit",
        effective_auto_follow_ups: this.workspaceSettings.auto_follow_ups,
        effective_source: "workspace",
        version: 1,
      },
      as_of: new Date().toISOString(),
    };

    this.projects.set(id, {
      project,
      documents: [],
      sources: [],
      suppliers: [],
      orders: [],
      equipment: [],
      deliveries: [],
      findings: [],
      recommendations: [],
      followUps: [],
      reviews: [],
      messages: [],
      imports: {},
    });
    this.events.set(id, []);
    this.cursors.set(id, 0);
    this.tokens.set(id, []);
    this.saveIdempotency("createProject", input.idempotencyKey, fp, project);
    return clone(project);
  }

  async createSample(input: { idempotencyKey: string }): Promise<Project> {
    this.requireAuth(true);
    const replay = this.checkIdempotency<Project>(
      "createSample",
      input.idempotencyKey,
      "sample"
    );
    if (replay) return replay;

    const sampleId = this.projects.has("alpha")
      ? `alpha-${++this.seq}`
      : "alpha";
    const sampleState = createInitialAlphaState(
      this.workspaceSettings.auto_follow_ups,
      sampleId
    );
    this.projects.set(sampleId, sampleState);
    this.events.set(sampleId, []);
    this.cursors.set(sampleId, 15);
    this.tokens.set(sampleId, []);
    this.saveIdempotency(
      "createSample",
      input.idempotencyKey,
      "sample",
      sampleState.project
    );
    return clone(sampleState.project);
  }

  async getProject(input: { project_id: string }): Promise<Project> {
    const state = this.requireProject(input.project_id);
    return clone(state.project);
  }

  async resetSample(input: {
    project_id: string;
    idempotencyKey: string;
  }): Promise<Accepted> {
    this.requireAuth(true);
    const state = this.requireProject(input.project_id);
    if (state.project.kind !== "sample") {
      throw new AmberError(409, {
        code: "invalid_state",
        message: "Only sample projects can be reset.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    const replay = this.checkIdempotency<Accepted>(
      `reset:${input.project_id}`,
      input.idempotencyKey,
      "reset"
    );
    if (replay) return replay;

    const preservedSettings = clone(state.project.settings);
    const fresh = createInitialAlphaState(
      this.workspaceSettings.auto_follow_ups,
      input.project_id
    );
    fresh.project.settings = preservedSettings;
    this.projects.set(input.project_id, fresh);

    const runId = this.nextId("run");
    const run: Run = {
      id: runId,
      project_id: input.project_id,
      trace_id: this.nextId("trace"),
      trigger: "reset",
      status: "succeeded",
      created_at: fresh.project.as_of,
      updated_at: fresh.project.as_of,
      result_ids: [input.project_id],
      error: null,
    };
    this.runs.set(runId, run);

    this.pushEvent(input.project_id, {
      run_id: runId,
      type: "project.updated",
      resource_type: "project",
      resource_id: input.project_id,
      summary: "Sample project reset to 1 Dec 2026 09:00 IST.",
    });
    this.pushEvent(input.project_id, {
      run_id: runId,
      type: "run.succeeded",
      resource_type: "run",
      resource_id: runId,
      summary: "Reset finished.",
    });

    const accepted: Accepted = {
      run_id: runId,
      status_url: `/api/v1/projects/${input.project_id}/runs/${runId}`,
    };
    this.saveIdempotency(
      `reset:${input.project_id}`,
      input.idempotencyKey,
      "reset",
      accepted
    );
    return accepted;
  }

  async uploadImport(input: {
    project_id: string;
    body: Upload;
    idempotencyKey: string;
  }): Promise<ImportAccepted> {
    this.requireAuth(true);
    const state = this.requireProject(input.project_id);
    if (input.body.files.length === 0) {
      throw new AmberError(422, {
        code: "invalid_input",
        message: "Select at least one PDF or CSV file.",
        field_errors: [
          { path: "files", message: "Upload one or more PDF or CSV files." },
        ],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    const totalBytes = input.body.files.reduce((sum, f) => sum + f.size, 0);
    if (totalBytes > 20 * 1024 * 1024) {
      throw new AmberError(413, {
        code: "upload_too_large",
        message: "Total upload exceeds 20 MiB.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }

    const filenames = input.body.files.map((f) =>
      f instanceof File ? f.name : "document"
    );
    const fp = filenames.join(",");
    const replay = this.checkIdempotency<ImportAccepted>(
      `upload:${input.project_id}`,
      input.idempotencyKey,
      fp
    );
    if (replay) return replay;

    const importId = this.nextId("imp");
    const runId = this.nextId("run");
    const draft = createBetaDraftTemplate(
      input.project_id,
      importId,
      runId,
      filenames
    );
    state.imports[importId] = draft;
    for (const doc of draft.documents) {
      if (!state.documents.some((d) => d.id === doc.id)) {
        state.documents.push(clone(doc));
      }
    }
    for (const src of draft.sources) {
      if (!state.sources.some((s) => s.id === src.id)) {
        state.sources.push(clone(src));
      }
    }

    const now = new Date().toISOString();
    const run: Run = {
      id: runId,
      project_id: input.project_id,
      trace_id: this.nextId("trace"),
      trigger: "import",
      status: "running",
      created_at: now,
      updated_at: now,
      result_ids: [importId],
      error: null,
    };
    this.runs.set(runId, run);

    this.pushEvent(input.project_id, {
      run_id: runId,
      type: "run.started",
      resource_type: "run",
      resource_id: runId,
      summary: "Extracting records and citations from uploaded files.",
    });

    setTimeout(() => {
      run.status = "succeeded";
      run.updated_at = new Date().toISOString();
      this.pushEvent(input.project_id, {
        run_id: runId,
        type: "import.ready",
        resource_type: "import",
        resource_id: importId,
        summary: "Draft ready for review.",
      });
      this.pushEvent(input.project_id, {
        run_id: runId,
        type: "run.succeeded",
        resource_type: "run",
        resource_id: runId,
        summary: "Import draft prepared.",
      });
    }, 180);

    const accepted: ImportAccepted = {
      import_id: importId,
      run_id: runId,
      status_url: `/api/v1/projects/${input.project_id}/runs/${runId}`,
    };
    this.saveIdempotency(
      `upload:${input.project_id}`,
      input.idempotencyKey,
      fp,
      accepted
    );
    return accepted;
  }

  async getImport(input: {
    project_id: string;
    import_id: string;
  }): Promise<ImportDraft> {
    const state = this.requireProject(input.project_id);
    const draft = state.imports[input.import_id];
    if (!draft) {
      throw new AmberError(404, {
        code: "not_found",
        message: "Import draft not found.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    return clone(draft);
  }

  async editDraft(input: {
    project_id: string;
    import_id: string;
    body: DraftChange;
  }): Promise<ImportDraft> {
    this.requireAuth(true);
    const state = this.requireProject(input.project_id);
    const draft = state.imports[input.import_id];
    if (!draft) {
      throw new AmberError(404, {
        code: "not_found",
        message: "Import draft not found.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    if (draft.version !== input.body.expected_version) {
      throw new AmberError(409, {
        code: "stale_version",
        message: "Draft changed before this edit. Reload and review changes.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
        current_version: draft.version,
      });
    }
    draft.records = clone(input.body.records);
    draft.mappings = clone(input.body.mappings);
    draft.open_questions = clone(input.body.open_questions);
    draft.version += 1;
    return clone(draft);
  }

  async confirmImport(input: {
    project_id: string;
    import_id: string;
    body: VersionCheck;
    idempotencyKey: string;
  }): Promise<Accepted> {
    this.requireAuth(true);
    const state = this.requireProject(input.project_id);
    const draft = state.imports[input.import_id];
    if (!draft) {
      throw new AmberError(404, {
        code: "not_found",
        message: "Import draft not found.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    const fp = JSON.stringify(input.body);
    const replay = this.checkIdempotency<Accepted>(
      `confirm:${input.project_id}:${input.import_id}`,
      input.idempotencyKey,
      fp
    );
    if (replay) return replay;

    if (draft.version !== input.body.expected_version) {
      throw new AmberError(409, {
        code: "stale_version",
        message: "Save or reload the latest draft version before confirming.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
        current_version: draft.version,
      });
    }

    draft.status = "confirmed";
    draft.version += 1;
    state.project.status = "active";
    state.project.evidence_revision += 1;

    // Publish confirmed records into project state
    const equipmentRecords = draft.records.filter(
      (r) => r.kind === "equipment"
    );
    const orderRecords = draft.records.filter((r) => r.kind === "order");
    const supplierRecords = draft.records.filter((r) => r.kind === "supplier");
    const contactRecords = draft.records.filter((r) => r.kind === "contact");

    state.suppliers = supplierRecords.map((sup) => ({
      id: sup.id,
      name: sup.value,
      contacts: contactRecords
        .filter((c) => c.target_id === sup.id || c.subject === sup.value)
        .map((c) => ({
          id: c.id,
          name: c.value,
          role: c.relation.replace(/_/g, " "),
          channel: "email" as const,
        })),
      source_ids: sup.source_ids,
    }));

    state.orders = orderRecords.map((ord) => ({
      id: ord.subject,
      supplier_id:
        supplierRecords.find((s) => s.subject === ord.subject)?.id ?? null,
      equipment_ids: [ord.value],
      source_ids: ord.source_ids,
    }));

    state.equipment = equipmentRecords.map((eq) => {
      const claims = draft.records
        .filter(
          (r) =>
            r.id !== eq.id &&
            (r.subject.includes(eq.subject) || r.target_id === eq.id)
        )
        .map((r) => ({
          id: r.id,
          project_id: input.project_id,
          equipment_id: eq.subject,
          subject: r.relation.replace(/_/g, " "),
          value: r.value,
          qualifier: "reported" as const,
          condition: null,
          source_ids: r.source_ids,
          confidence: 0.9,
          review_reason: r.review_reason,
        }));

      const forecast: Forecast = {
        project_id: input.project_id,
        equipment_id: eq.subject,
        as_of: state.project.as_of,
        evidence_revision: state.project.evidence_revision,
        status: "insufficient_evidence",
        earliest: null,
        latest: null,
        assumptions: [],
        missing_inputs: ["Confirmed site arrival date"],
        source_ids: eq.source_ids,
        confidence: 0.85,
        review_reason: null,
      };

      return {
        id: eq.subject,
        label: eq.value,
        order_ids: state.orders
          .filter((o) => o.equipment_ids.includes(eq.subject))
          .map((o) => o.id),
        finding_ids: ["beta-arrival-issue"],
        claims,
        forecast,
      };
    });

    state.deliveries = state.equipment
      .map((e) => e.forecast)
      .filter((f): f is Forecast => f !== null);

    const deadlineRec = draft.records.find(
      (r) => r.kind === "deadline" || r.relation.includes("deadline")
    );
    const primaryEq = equipmentRecords[0]?.subject ?? "AHU-07";
    const primaryContact = contactRecords[0]?.id ?? null;

    if (equipmentRecords.length > 0) {
      const finding: Finding = {
        id: "beta-arrival-issue",
        project_id: input.project_id,
        equipment_id: primaryEq,
        activity: "Roof lift",
        decision_deadline: deadlineRec?.value ?? null,
        facts: [
          "Factory dispatch targeted 9 December pending fan test.",
        ],
        missing: ["Confirmed site arrival date before roof lift"],
        reason:
          "Factory dispatch does not establish whether the unit arrives before the roof lift.",
        rank: 1,
        source_ids: draft.records.flatMap((r) => r.source_ids).slice(0, 4),
        evidence_revision: state.project.evidence_revision,
        confidence: 0.92,
        review_reason: null,
      };
      state.findings = [finding];
      state.project.attention_count = 1;

      const rec: Recommendation = {
        id: "beta-rec-1",
        project_id: input.project_id,
        finding_id: finding.id,
        equipment_id: primaryEq,
        action: "ask",
        recipient_id: primaryContact,
        draft: `Can you confirm when ${primaryEq} will arrive on site relative to the scheduled roof lift?`,
        decision_supported: "Confirm or reschedule crane booking for roof lift",
        decision_deadline: finding.decision_deadline,
        source_ids: finding.source_ids,
        confidence: 0.9,
        confidence_reason: "Dispatch target is known; site arrival is missing.",
        evidence_revision: state.project.evidence_revision,
        review_reason: null,
      };
      state.recommendations = [rec];

      const effective = state.project.settings.effective_auto_follow_ups;
      state.followUps = [
        {
          id: "beta-fu-1",
          project_id: input.project_id,
          recommendation_id: rec.id,
          status: effective ? "queued" : "awaiting_approval",
          approval_reason: effective
            ? null
            : state.project.settings.effective_source === "workspace"
              ? "workspace_auto_follow_ups_off"
              : "project_auto_follow_ups_off",
          version: 1,
          evidence_revision: state.project.evidence_revision,
        },
      ];

      state.reviews = effective
        ? []
        : [
            {
              id: "beta-review-1",
              project_id: input.project_id,
              finding_id: finding.id,
              follow_up_id: "beta-fu-1",
              prompt: `Approve follow-up to ${contactRecords[0]?.value ?? "supplier contact"} about ${primaryEq} site arrival.`,
              source_ids: finding.source_ids,
              status: "open",
              allowed_decisions: [
                "approve",
                "edit_and_approve",
                "decline",
                "keep_open",
              ],
              version: 1,
              evidence_revision: state.project.evidence_revision,
              resolution: null,
            },
          ];
    }

    const runId = this.nextId("run");
    const now = new Date().toISOString();
    const run: Run = {
      id: runId,
      project_id: input.project_id,
      trace_id: this.nextId("trace"),
      trigger: "confirm",
      status: "succeeded",
      created_at: now,
      updated_at: now,
      result_ids: [input.import_id],
      error: null,
    };
    this.runs.set(runId, run);

    this.pushEvent(input.project_id, {
      run_id: runId,
      type: "import.confirmed",
      resource_type: "import",
      resource_id: input.import_id,
      summary: "Confirmed draft published to project.",
    });
    this.pushEvent(input.project_id, {
      run_id: runId,
      type: "project.updated",
      resource_type: "project",
      resource_id: input.project_id,
      summary: "Project analysis refreshed.",
    });
    this.pushEvent(input.project_id, {
      run_id: runId,
      type: "run.succeeded",
      resource_type: "run",
      resource_id: runId,
      summary: "Import confirmation completed.",
    });

    const accepted: Accepted = {
      run_id: runId,
      status_url: `/api/v1/projects/${input.project_id}/runs/${runId}`,
    };
    this.saveIdempotency(
      `confirm:${input.project_id}:${input.import_id}`,
      input.idempotencyKey,
      fp,
      accepted
    );
    return accepted;
  }

  async getOverview(input: { project_id: string }): Promise<Overview> {
    const state = this.requireProject(input.project_id);
    const pendingReviews = state.reviews.filter(
      (r) => r.status === "open"
    ).length;
    return {
      project: clone(state.project),
      findings: clone(state.findings).sort((a, b) => a.rank - b.rank),
      pending_reviews: pendingReviews,
      cursor: this.cursors.get(input.project_id) ?? 0,
    };
  }

  async listOrders(input: { project_id: string }): Promise<Array<Order>> {
    const state = this.requireProject(input.project_id);
    return clone(state.orders);
  }

  async listSuppliers(input: { project_id: string }): Promise<Array<Supplier>> {
    const state = this.requireProject(input.project_id);
    return clone(state.suppliers);
  }

  async listDeliveries(input: {
    project_id: string;
  }): Promise<Array<Forecast>> {
    const state = this.requireProject(input.project_id);
    return clone(state.deliveries);
  }

  async getEquipment(input: {
    project_id: string;
    equipment_id: string;
  }): Promise<Equipment> {
    const state = this.requireProject(input.project_id);
    const item = state.equipment.find((e) => e.id === input.equipment_id);
    if (!item) {
      throw new AmberError(404, {
        code: "not_found",
        message: "Equipment not found.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    return clone(item);
  }

  async getIssue(input: {
    project_id: string;
    issue_id: string;
  }): Promise<Issue> {
    const state = this.requireProject(input.project_id);
    const finding = state.findings.find((f) => f.id === input.issue_id);
    if (!finding) {
      throw new AmberError(404, {
        code: "not_found",
        message: "Issue not found.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    const recommendation =
      state.recommendations.find((r) => r.finding_id === finding.id) ?? null;
    const followUp = recommendation
      ? (state.followUps.find(
          (fu) => fu.recommendation_id === recommendation.id
        ) ?? null)
      : null;
    const review =
      state.reviews.find(
        (r) => r.finding_id === finding.id && r.status === "open"
      ) ??
      state.reviews.find((r) => r.finding_id === finding.id) ??
      null;

    return {
      finding: clone(finding),
      recommendation: clone(recommendation),
      follow_up: clone(followUp),
      review_id: review?.id ?? null,
    };
  }

  async getEvidence(input: {
    project_id: string;
    evidence_id: string;
  }): Promise<SourceRef> {
    const state = this.requireProject(input.project_id);
    const source = state.sources.find((s) => s.id === input.evidence_id);
    if (!source) {
      throw new AmberError(404, {
        code: "not_found",
        message: "Evidence source not found in this project.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    return clone(source);
  }

  async listMessages(input: { project_id: string }): Promise<Array<Message>> {
    const state = this.requireProject(input.project_id);
    return clone(state.messages);
  }

  async getRun(input: { project_id: string; run_id: string }): Promise<Run> {
    this.requireProject(input.project_id);
    const run = this.runs.get(input.run_id);
    if (!run || run.project_id !== input.project_id) {
      throw new AmberError(404, {
        code: "not_found",
        message: "Run not found.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    return clone(run);
  }

  async listReviews(input: { project_id: string }): Promise<Array<Review>> {
    const state = this.requireProject(input.project_id);
    return clone(state.reviews);
  }

  async getDocument(input: {
    project_id: string;
    document_id: string;
  }): Promise<Blob> {
    const state = this.requireProject(input.project_id);
    const doc = state.documents.find((d) => d.id === input.document_id);
    if (!doc) {
      throw new AmberError(404, {
        code: "not_found",
        message: "Document not found.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    const sampleUrl = SAMPLE_DOC_URLS[doc.id];
    if (sampleUrl && typeof fetch === "function") {
      try {
        const res = await fetch(sampleUrl);
        if (res.ok) {
          return await res.blob();
        }
      } catch {
        // Fallback below for offline/jsdom unit tests
      }
    }
    if (doc.media_type === "text/csv") {
      const csvFallback =
        doc.id === "b-schedule"
          ? "Plant tag,Site task,Starts (IST),Gate (IST)\nAHU-07,Roof lift,2026-12-12T09:00:00+05:30,2026-12-10T12:00:00+05:30\nAHU-07,Startup test,2026-12-16T10:00:00+05:30,\n"
          : "equipment_id,activity,starts_at,change_by\nCH-01,Crane lift,2026-12-04T09:00:00+05:30,2026-12-02T12:00:00+05:30\nP-02,Pump installation,2026-12-18T09:00:00+05:30,\nCH-01,Commissioning test,2026-12-11T09:00:00+05:30,\n";
      return new Blob([csvFallback], { type: "text/csv" });
    }
    return new Blob(["%PDF-1.4\n%Mock PDF document"], {
      type: "application/pdf",
    });
  }

  async sendMessage(input: {
    project_id: string;
    body: MessageInput;
  }): Promise<MessageAccepted> {
    this.requireAuth(true);
    const state = this.requireProject(input.project_id);
    const key = `msg:${input.project_id}:${input.body.client_message_id}`;
    const existing = this.messageIdempotency.get(key);
    if (existing) {
      if (existing.text !== input.body.text) {
        throw new AmberError(409, {
          code: "idempotency_conflict",
          message: "client_message_id already used with different text.",
          field_errors: [],
          retryable: false,
          request_id: this.nextId("req"),
        });
      }
      return clone(existing.result);
    }

    const userMsgId = this.nextId("user");
    const runId = this.nextId("run");
    const now = state.project.as_of;

    const userMessage: Message = {
      id: userMsgId,
      project_id: input.project_id,
      role: "user",
      text: input.body.text,
      created_at: now,
      run_id: runId,
      source_ids: [],
    };
    state.messages.push(userMessage);

    const run: Run = {
      id: runId,
      project_id: input.project_id,
      trace_id: this.nextId("trace"),
      trigger: "chat",
      status: "queued",
      created_at: now,
      updated_at: now,
      result_ids: [],
      error: null,
    };
    this.runs.set(runId, run);

    this.pushEvent(input.project_id, {
      run_id: runId,
      type: "run.queued",
      resource_type: "run",
      resource_id: runId,
      summary: "Question queued for Amber.",
    });

    setTimeout(() => {
      run.status = "running";
      run.updated_at = new Date().toISOString();
      this.pushEvent(input.project_id, {
        run_id: runId,
        type: "run.started",
        resource_type: "run",
        resource_id: runId,
        summary: "Reading project evidence.",
      });
      this.pushEvent(input.project_id, {
        run_id: runId,
        type: "tool.completed",
        resource_type: "tool",
        resource_id: "rank_risks",
        summary: "Reviewed deadlines and open findings.",
      });
    }, 60);

    setTimeout(() => {
      const topFinding = state.findings[0];
      const answerText = topFinding
        ? `${topFinding.equipment_id ?? "Project"} requires attention for ${topFinding.activity}: ${topFinding.reason}`
        : `No active blockers remain in ${state.project.name} as of ${state.project.as_of}.`;
      const amberMsg: Message = {
        id: this.nextId("amber"),
        project_id: input.project_id,
        role: "amber",
        text: answerText,
        created_at: new Date().toISOString(),
        run_id: runId,
        source_ids: topFinding?.source_ids.slice(0, 3) ?? [],
      };
      state.messages.push(amberMsg);
      run.status = "succeeded";
      run.result_ids = [amberMsg.id];
      run.updated_at = new Date().toISOString();

      this.pushEvent(input.project_id, {
        run_id: runId,
        type: "message.created",
        resource_type: "message",
        resource_id: amberMsg.id,
        summary: "Amber answered.",
        message: amberMsg,
      });
      this.pushEvent(input.project_id, {
        run_id: runId,
        type: "run.succeeded",
        resource_type: "run",
        resource_id: runId,
        summary: "Run completed.",
      });
    }, 140);

    const accepted: MessageAccepted = {
      message_id: userMsgId,
      run_id: runId,
      status_url: `/api/v1/projects/${input.project_id}/runs/${runId}`,
    };
    this.messageIdempotency.set(key, {
      text: input.body.text,
      result: accepted,
    });
    return clone(accepted);
  }

  async simulateReply(input: {
    project_id: string;
    body: ReplyInput;
  }): Promise<MessageAccepted> {
    this.requireAuth(true);
    const state = this.requireProject(input.project_id);
    if (state.project.kind !== "sample") {
      throw new AmberError(409, {
        code: "invalid_state",
        message: "Simulated replies are available only on sample projects.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }

    const key = `reply:${input.project_id}:${input.body.client_message_id}`;
    const existing = this.messageIdempotency.get(key);
    if (existing) {
      if (existing.text !== input.body.text) {
        throw new AmberError(409, {
          code: "idempotency_conflict",
          message: "client_message_id already used with different reply text.",
          field_errors: [],
          retryable: false,
          request_id: this.nextId("req"),
        });
      }
      return clone(existing.result);
    }

    const msgId = this.nextId("supplier-reply");
    const runId = this.nextId("run");
    const srcId = this.nextId("src-reply");
    const lower = input.body.text.toLowerCase();

    state.sources.push({
      id: srcId,
      project_id: input.project_id,
      locator: {
        kind: "message",
        message_id: msgId,
        excerpt: input.body.text,
      },
    });

    const msg: Message = {
      id: msgId,
      project_id: input.project_id,
      role: "supplier",
      text: input.body.text,
      created_at: state.project.as_of,
      run_id: runId,
      source_ids: [srcId],
    };
    state.messages.push(msg);

    const run: Run = {
      id: runId,
      project_id: input.project_id,
      trace_id: this.nextId("trace"),
      trigger: "reply",
      status: "succeeded",
      created_at: state.project.as_of,
      updated_at: state.project.as_of,
      result_ids: [msgId],
      error: null,
    };
    this.runs.set(runId, run);

    let amberSummaryText = `Processed simulated reply: "${input.body.text}"`;
    state.project.evidence_revision += 1;

    if (lower.includes("ch-02")) {
      // Wrong unit booking triggers review-2 with correct & keep_open only
      const startupFinding: Finding = {
        id: "startup-issue",
        project_id: input.project_id,
        equipment_id: "CH-01",
        activity: "CH-01 startup test",
        decision_deadline: "2026-12-11T09:00:00+05:30",
        facts: ["Booking T-902 names CH-02 rather than CH-01."],
        missing: ["Technician booking confirmation for CH-01"],
        reason:
          "Wrong unit booking T-902 for CH-02 cannot clear CH-01 commissioning.",
        rank: 1,
        source_ids: ["technician-clause", srcId, "startup-time"],
        evidence_revision: state.project.evidence_revision,
        confidence: 0.96,
        review_reason: "Unit mismatch: CH-02 vs CH-01",
      };
      state.findings = [
        startupFinding,
        ...state.findings.filter((f) => f.id !== "startup-issue"),
      ];
      const review: Review = {
        id: "review-2",
        project_id: input.project_id,
        finding_id: "startup-issue",
        follow_up_id: null,
        prompt:
          "This booking names CH-02. Can you provide the booking for CH-01?",
        source_ids: ["technician-clause", srcId, "startup-time"],
        status: "open",
        allowed_decisions: ["correct", "keep_open"],
        version: 1,
        evidence_revision: state.project.evidence_revision,
        resolution: null,
      };
      state.reviews.unshift(review);
      amberSummaryText =
        "Booking T-902 is for CH-02. Keep CH-01 startup open and route the mismatch to review.";
      this.pushEvent(input.project_id, {
        run_id: runId,
        type: "review.opened",
        resource_type: "review",
        resource_id: review.id,
        summary: "Unit mismatch review opened for CH-01 startup.",
      });
    } else if (lower.includes("t-903") && lower.includes("ch-01")) {
      state.findings = state.findings.filter((f) => f.id !== "startup-issue");
      for (const r of state.reviews) {
        if (r.finding_id === "startup-issue" && r.status === "open") {
          r.status = "superseded";
        }
      }
      amberSummaryText =
        "Booking T-903 matches CH-01 and the required test time. Clear only the technician-booking blocker.";
    } else if (lower.includes("receipt") || lower.includes("sr-07")) {
      state.findings = state.findings.filter((f) => f.id !== "crane-issue");
      const ch01 = state.equipment.find((e) => e.id === "CH-01");
      if (ch01) {
        ch01.forecast = {
          project_id: input.project_id,
          equipment_id: "CH-01",
          as_of: state.project.as_of,
          evidence_revision: state.project.evidence_revision,
          status: "delivered",
          earliest: "2026-12-07T13:40:00+05:30",
          latest: "2026-12-07T13:40:00+05:30",
          assumptions: ["Signed site receipt SR-07 verified."],
          missing_inputs: [],
          source_ids: [srcId],
          confidence: 0.99,
          review_reason: null,
        };
        state.deliveries = state.equipment
          .map((e) => e.forecast)
          .filter((f): f is Forecast => f !== null);
      }
      amberSummaryText =
        "Clear the delivery blocker only. The supplier owes the technician, and no CH-01 booking has been evidenced.";
    } else if (lower.includes("dispatch") && lower.includes("monday")) {
      const crane = state.findings.find((f) => f.id === "crane-issue");
      if (crane) {
        crane.missing = [];
        crane.reason =
          "Friday is dispatch; Monday 7 Dec arrival misses Friday 4 Dec crane lift. Alert site manager before Wednesday noon cutoff.";
        crane.evidence_revision = state.project.evidence_revision;
      }
      amberSummaryText =
        "Friday is dispatch. Monday arrival is still a target. Alert the site manager before the Wednesday rebooking cutoff.";
    }

    state.project.attention_count = state.findings.length;

    const amberMsg: Message = {
      id: this.nextId("amber"),
      project_id: input.project_id,
      role: "amber",
      text: amberSummaryText,
      created_at: state.project.as_of,
      run_id: runId,
      source_ids: [srcId],
    };
    state.messages.push(amberMsg);

    this.pushEvent(input.project_id, {
      run_id: runId,
      type: "message.created",
      resource_type: "message",
      resource_id: msg.id,
      summary: "Simulated supplier reply received.",
      message: msg,
    });
    this.pushEvent(input.project_id, {
      run_id: runId,
      type: "message.created",
      resource_type: "message",
      resource_id: amberMsg.id,
      summary: "Amber analyzed simulated supplier reply.",
      message: amberMsg,
    });
    this.pushEvent(input.project_id, {
      run_id: runId,
      type: "project.updated",
      resource_type: "project",
      resource_id: input.project_id,
      summary: "Project state updated from reply.",
    });
    this.pushEvent(input.project_id, {
      run_id: runId,
      type: "run.succeeded",
      resource_type: "run",
      resource_id: runId,
      summary: "Reply processed.",
    });

    const accepted: MessageAccepted = {
      message_id: msgId,
      run_id: runId,
      status_url: `/api/v1/projects/${input.project_id}/runs/${runId}`,
    };
    this.messageIdempotency.set(key, {
      text: input.body.text,
      result: accepted,
    });
    return clone(accepted);
  }

  async advanceClock(input: {
    project_id: string;
    body: ClockInput;
    idempotencyKey: string;
  }): Promise<Accepted> {
    this.requireAuth(true);
    const state = this.requireProject(input.project_id);
    if (state.project.kind !== "sample") {
      throw new AmberError(409, {
        code: "invalid_state",
        message: "Clock control is available only on sample projects.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    const fp = JSON.stringify(input.body);
    const replay = this.checkIdempotency<Accepted>(
      `clock:${input.project_id}`,
      input.idempotencyKey,
      fp
    );
    if (replay) return replay;

    if (Date.parse(input.body.as_of) < Date.parse(state.project.as_of)) {
      throw new AmberError(422, {
        code: "invalid_input",
        message: "Simulated clock can only move forward.",
        field_errors: [
          { path: "as_of", message: "Must be after current project clock." },
        ],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }

    state.project.as_of = input.body.as_of;
    const runId = this.nextId("run");
    const run: Run = {
      id: runId,
      project_id: input.project_id,
      trace_id: this.nextId("trace"),
      trigger: "clock",
      status: "succeeded",
      created_at: input.body.as_of,
      updated_at: input.body.as_of,
      result_ids: [input.project_id],
      error: null,
    };
    this.runs.set(runId, run);

    this.pushEvent(input.project_id, {
      run_id: runId,
      type: "project.updated",
      resource_type: "project",
      resource_id: input.project_id,
      summary: `Simulated clock advanced to ${input.body.as_of}.`,
    });
    this.pushEvent(input.project_id, {
      run_id: runId,
      type: "run.succeeded",
      resource_type: "run",
      resource_id: runId,
      summary: "Clock update completed.",
    });

    const accepted: Accepted = {
      run_id: runId,
      status_url: `/api/v1/projects/${input.project_id}/runs/${runId}`,
    };
    this.saveIdempotency(
      `clock:${input.project_id}`,
      input.idempotencyKey,
      fp,
      accepted
    );
    return accepted;
  }

  async listEvents(input: {
    project_id: string;
    after?: number;
    limit?: number;
  }): Promise<EventPage> {
    this.requireProject(input.project_id);
    const after = input.after ?? 0;
    const limit = Math.min(Math.max(input.limit ?? 100, 1), 200);
    const all = (this.events.get(input.project_id) ?? []).filter(
      (e) => e.cursor > after
    );
    const items = all.slice(0, limit);
    const last = items[items.length - 1];
    return {
      items: clone(items),
      next_cursor: last ? last.cursor : after,
    };
  }

  streamEvents(input: { project_id: string; after?: number }): EventSource {
    const after = input.after ?? 0;
    const initial = (this.events.get(input.project_id) ?? []).filter(
      (e) => e.cursor > after
    );
    const url = `/api/v1/projects/${input.project_id}/events/stream?after=${after}`;
    return new MockEventSource(
      url,
      (emit) => {
        let set = this.streamSubscribers.get(input.project_id);
        if (!set) {
          set = new Set();
          this.streamSubscribers.set(input.project_id, set);
        }
        set.add(emit);
        return () => {
          set?.delete(emit);
        };
      },
      clone(initial)
    );
  }

  async getWorkspaceSettings(): Promise<WorkspaceSettings> {
    this.requireAuth(false);
    return clone(this.workspaceSettings);
  }

  async setWorkspaceSettings(input: {
    body: WorkspaceChange;
  }): Promise<WorkspaceSettings> {
    this.requireAuth(true);
    if (this.workspaceSettings.version !== input.body.expected_version) {
      throw new AmberError(409, {
        code: "stale_version",
        message: "Workspace settings changed elsewhere. Reload and retry.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
        current_version: this.workspaceSettings.version,
      });
    }
    this.workspaceSettings = {
      auto_follow_ups: input.body.auto_follow_ups,
      version: this.workspaceSettings.version + 1,
    };

    for (const [projectId, state] of this.projects.entries()) {
      if (state.project.settings.auto_follow_ups_mode === "inherit") {
        state.project.settings.effective_auto_follow_ups =
          this.workspaceSettings.auto_follow_ups;
        state.project.settings.effective_source = "workspace";
        this.pushEvent(projectId, {
          run_id: null,
          type: "project.updated",
          resource_type: "project",
          resource_id: projectId,
          summary: "Effective automation updated from workspace default.",
        });
      }
    }
    return clone(this.workspaceSettings);
  }

  async getProjectSettings(input: {
    project_id: string;
  }): Promise<ProjectSettings> {
    const state = this.requireProject(input.project_id);
    return clone(state.project.settings);
  }

  async setProjectSettings(input: {
    project_id: string;
    body: ProjectChange;
  }): Promise<ProjectSettings> {
    this.requireAuth(true);
    const state = this.requireProject(input.project_id);
    if (state.project.settings.version !== input.body.expected_version) {
      throw new AmberError(409, {
        code: "stale_version",
        message: "Project settings changed elsewhere. Reload and retry.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
        current_version: state.project.settings.version,
      });
    }
    const mode = input.body.auto_follow_ups_mode;
    const effective =
      mode === "inherit"
        ? this.workspaceSettings.auto_follow_ups
        : mode === "on";
    const source: "workspace" | "project" =
      mode === "inherit" ? "workspace" : "project";

    state.project.settings = {
      auto_follow_ups_mode: mode,
      effective_auto_follow_ups: effective,
      effective_source: source,
      version: state.project.settings.version + 1,
    };
    this.pushEvent(input.project_id, {
      run_id: null,
      type: "project.updated",
      resource_type: "project",
      resource_id: input.project_id,
      summary: "Project automation settings updated.",
    });
    return clone(state.project.settings);
  }

  async resolveReview(input: {
    project_id: string;
    review_id: string;
    body: Resolution;
    idempotencyKey: string;
  }): Promise<Accepted> {
    this.requireAuth(true);
    const state = this.requireProject(input.project_id);
    const review = state.reviews.find((r) => r.id === input.review_id);
    if (!review) {
      throw new AmberError(404, {
        code: "not_found",
        message: "Review not found.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }

    const fp = JSON.stringify(input.body);
    const replay = this.checkIdempotency<Accepted>(
      `resolve:${input.project_id}:${input.review_id}`,
      input.idempotencyKey,
      fp
    );
    if (replay) return replay;

    if (
      review.version !== input.body.expected_version ||
      review.evidence_revision !== input.body.evidence_revision
    ) {
      throw new AmberError(409, {
        code: "stale_version",
        message: "Refresh the review before resolving it.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
        current_version: review.version,
        current_evidence_revision: review.evidence_revision,
      });
    }

    if (!review.allowed_decisions.includes(input.body.decision)) {
      throw new AmberError(422, {
        code: "invalid_input",
        message: `Decision "${input.body.decision}" is not allowed for this review.`,
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }

    const runId = this.nextId("run");
    const now = state.project.as_of;
    const run: Run = {
      id: runId,
      project_id: input.project_id,
      trace_id: this.nextId("trace"),
      trigger: "review",
      status: "succeeded",
      created_at: now,
      updated_at: now,
      result_ids: [review.id],
      error: null,
    };
    this.runs.set(runId, run);

    review.status =
      input.body.decision === "keep_open" ? "open" : "resolved";
    review.resolution = input.body.decision;
    review.version += 1;

    const fu = review.follow_up_id
      ? state.followUps.find((f) => f.id === review.follow_up_id)
      : undefined;
    const rec = state.recommendations.find(
      (r) => r.finding_id === review.finding_id
    );

    if (
      input.body.decision === "approve" ||
      input.body.decision === "edit_and_approve"
    ) {
      const sentText =
        input.body.decision === "edit_and_approve"
          ? input.body.draft
          : rec?.draft ?? "Follow-up question approved.";
      if (rec && input.body.decision === "edit_and_approve") {
        rec.draft = input.body.draft;
      }
      if (fu) {
        fu.status = "sent";
        fu.approval_reason = null;
        fu.version += 1;
      }
      const sentMsg: Message = {
        id: this.nextId("amber-sent"),
        project_id: input.project_id,
        role: "amber",
        text: `Sent follow-up (Simulated): "${sentText}"`,
        created_at: now,
        run_id: runId,
        source_ids: review.source_ids,
      };
      state.messages.push(sentMsg);

      this.pushEvent(input.project_id, {
        run_id: runId,
        type: "review.resolved",
        resource_type: "review",
        resource_id: review.id,
        summary: `Review approved (${input.body.decision}).`,
      });
      this.pushEvent(input.project_id, {
        run_id: runId,
        type: "followup.sent",
        resource_type: "follow_up",
        resource_id: fu?.id ?? review.id,
        summary: "Simulated follow-up sent to supplier contact.",
      });
      this.pushEvent(input.project_id, {
        run_id: runId,
        type: "message.created",
        resource_type: "message",
        resource_id: sentMsg.id,
        summary: "Simulated outreach recorded.",
        message: sentMsg,
      });
    } else if (input.body.decision === "decline") {
      if (fu) {
        fu.status = "declined";
        fu.version += 1;
      }
      this.pushEvent(input.project_id, {
        run_id: runId,
        type: "review.resolved",
        resource_type: "review",
        resource_id: review.id,
        summary: "Follow-up declined.",
      });
    } else if (input.body.decision === "correct") {
      state.project.evidence_revision += 1;
      const srcId = this.nextId("manual-src");
      state.sources.push({
        id: srcId,
        project_id: input.project_id,
        locator: {
          kind: "manual",
          user_id: this.signedInUsername ?? "kaya",
          at: now,
          note: `${input.body.record_id}.${input.body.field} = ${input.body.value} (${input.body.reason})`,
        },
      });
      this.pushEvent(input.project_id, {
        run_id: runId,
        type: "review.resolved",
        resource_type: "review",
        resource_id: review.id,
        summary: `Manual correction recorded for ${input.body.record_id}.`,
      });
      this.pushEvent(input.project_id, {
        run_id: runId,
        type: "project.updated",
        resource_type: "project",
        resource_id: input.project_id,
        summary: "Evidence updated with manual correction.",
      });
    } else {
      this.pushEvent(input.project_id, {
        run_id: runId,
        type: "review.resolved",
        resource_type: "review",
        resource_id: review.id,
        summary: "Review kept open for further evidence.",
      });
    }

    this.pushEvent(input.project_id, {
      run_id: runId,
      type: "run.succeeded",
      resource_type: "run",
      resource_id: runId,
      summary: "Review resolution completed.",
    });

    const accepted: Accepted = {
      run_id: runId,
      status_url: `/api/v1/projects/${input.project_id}/runs/${runId}`,
    };
    this.saveIdempotency(
      `resolve:${input.project_id}:${input.review_id}`,
      input.idempotencyKey,
      fp,
      accepted
    );
    return accepted;
  }

  async pauseFollowUp(input: {
    project_id: string;
    follow_up_id: string;
    body: VersionCheck;
    idempotencyKey: string;
  }): Promise<FollowUp> {
    this.requireAuth(true);
    const state = this.requireProject(input.project_id);
    const fu = state.followUps.find((f) => f.id === input.follow_up_id);
    if (!fu) {
      throw new AmberError(404, {
        code: "not_found",
        message: "Follow-up not found.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    const fp = JSON.stringify(input.body);
    const replay = this.checkIdempotency<FollowUp>(
      `pause:${input.project_id}:${input.follow_up_id}`,
      input.idempotencyKey,
      fp
    );
    if (replay) return replay;

    if (fu.version !== input.body.expected_version) {
      throw new AmberError(409, {
        code: "stale_version",
        message: "Follow-up version changed. Refresh and retry.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
        current_version: fu.version,
      });
    }
    fu.status = "paused";
    fu.approval_reason = "paused";
    fu.version += 1;
    this.pushEvent(input.project_id, {
      run_id: null,
      type: "followup.paused",
      resource_type: "follow_up",
      resource_id: fu.id,
      summary: "Follow-up paused.",
    });
    this.saveIdempotency(
      `pause:${input.project_id}:${input.follow_up_id}`,
      input.idempotencyKey,
      fp,
      fu
    );
    return clone(fu);
  }

  async resumeFollowUp(input: {
    project_id: string;
    follow_up_id: string;
    body: VersionCheck;
    idempotencyKey: string;
  }): Promise<FollowUp> {
    this.requireAuth(true);
    const state = this.requireProject(input.project_id);
    const fu = state.followUps.find((f) => f.id === input.follow_up_id);
    if (!fu) {
      throw new AmberError(404, {
        code: "not_found",
        message: "Follow-up not found.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    const fp = JSON.stringify(input.body);
    const replay = this.checkIdempotency<FollowUp>(
      `resume:${input.project_id}:${input.follow_up_id}`,
      input.idempotencyKey,
      fp
    );
    if (replay) return replay;

    if (fu.version !== input.body.expected_version) {
      throw new AmberError(409, {
        code: "stale_version",
        message: "Follow-up version changed. Refresh and retry.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
        current_version: fu.version,
      });
    }
    const effective = state.project.settings.effective_auto_follow_ups;
    fu.status = effective ? "queued" : "awaiting_approval";
    fu.approval_reason = effective
      ? null
      : state.project.settings.effective_source === "workspace"
        ? "workspace_auto_follow_ups_off"
        : "project_auto_follow_ups_off";
    fu.version += 1;
    this.pushEvent(input.project_id, {
      run_id: null,
      type: "followup.resumed",
      resource_type: "follow_up",
      resource_id: fu.id,
      summary: "Follow-up resumed.",
    });
    this.saveIdempotency(
      `resume:${input.project_id}:${input.follow_up_id}`,
      input.idempotencyKey,
      fp,
      fu
    );
    return clone(fu);
  }

  async listTokens(input: { project_id: string }): Promise<Array<TokenInfo>> {
    this.requireProject(input.project_id);
    return clone(this.tokens.get(input.project_id) ?? []);
  }

  async issueToken(input: {
    project_id: string;
    body: TokenRequest;
  }): Promise<Token> {
    this.requireAuth(true);
    this.requireProject(input.project_id);
    const id = this.nextId("tok");
    const info: TokenInfo = {
      id,
      project_id: input.project_id,
      label: input.body.label.trim(),
      created_at: new Date().toISOString(),
      revoked_at: null,
    };
    const list = this.tokens.get(input.project_id) ?? [];
    list.unshift(info);
    this.tokens.set(input.project_id, list);

    return {
      id,
      project_id: input.project_id,
      label: info.label,
      bearer_token: `ac_proj_${input.project_id}_${Math.random().toString(36).slice(2, 14)}`,
    };
  }

  async revokeToken(input: {
    project_id: string;
    token_id: string;
  }): Promise<void> {
    this.requireAuth(true);
    this.requireProject(input.project_id);
    const list = this.tokens.get(input.project_id) ?? [];
    const target = list.find((t) => t.id === input.token_id);
    if (!target) {
      throw new AmberError(404, {
        code: "not_found",
        message: "Token not found.",
        field_errors: [],
        retryable: false,
        request_id: this.nextId("req"),
      });
    }
    target.revoked_at = new Date().toISOString();
  }
}
