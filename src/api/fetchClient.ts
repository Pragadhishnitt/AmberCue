import { AmberError, parseAmberError, toAmberError } from "./errors";
import { sessionStore } from "./sessionStore";
import type {
  Accepted,
  AmberApi,
  ClockInput,
  Credentials,
  DraftChange,
  Equipment,
  EventPage,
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

export interface FetchApiHooks {
  onUnauthorized?: () => void;
  onCsrfError?: () => void;
}

export class FetchAmberApi implements AmberApi {
  private readonly baseUrl: string;
  private readonly hooks: FetchApiHooks;

  constructor(baseUrl?: string, hooks: FetchApiHooks = {}) {
    const configured =
      baseUrl ??
      (import.meta.env.VITE_API_URL as string | undefined) ??
      "/api/v1";
    this.baseUrl = configured.replace(/\/$/, "");
    this.hooks = hooks;
  }

  private url(path: string): string {
    return `${this.baseUrl}${path}`;
  }

  private async requestJson<T>(
    path: string,
    options: {
      method: "GET" | "POST" | "PATCH" | "DELETE";
      body?: unknown;
      requireCsrf?: boolean;
      idempotencyKey?: string;
      signal?: AbortSignal;
    }
  ): Promise<T> {
    const headers = new Headers();
    headers.set("Accept", "application/json");

    if (options.requireCsrf) {
      const csrf = sessionStore.getCsrfToken();
      if (csrf) {
        headers.set("X-CSRF-Token", csrf);
      }
    }

    if (options.idempotencyKey) {
      headers.set("Idempotency-Key", options.idempotencyKey);
    }

    let bodyInit: BodyInit | undefined;
    if (options.body instanceof FormData) {
      // Allow the browser to compute multipart/form-data boundary automatically
      bodyInit = options.body;
    } else if (options.body !== undefined) {
      headers.set("Content-Type", "application/json");
      bodyInit = JSON.stringify(options.body);
    }

    let response: Response;
    try {
      response = await fetch(this.url(path), {
        method: options.method,
        headers,
        body: bodyInit,
        credentials: "same-origin",
        signal: options.signal,
      });
    } catch (err) {
      throw toAmberError(err);
    }

    if (!response.ok) {
      const amberErr = await parseAmberError(response);
      if (amberErr.status === 401) {
        sessionStore.clear();
        this.hooks.onUnauthorized?.();
      } else if (amberErr.status === 403) {
        this.hooks.onCsrfError?.();
      }
      throw amberErr;
    }

    if (response.status === 204) {
      return undefined as T;
    }

    try {
      return (await response.json()) as T;
    } catch {
      throw new AmberError(response.status, {
        code: "invalid_response",
        message: "Received malformed JSON from server.",
        field_errors: [],
        retryable: false,
        request_id: response.headers.get("X-Request-Id") ?? "unavailable",
      });
    }
  }

  private async requestBlob(path: string, signal?: AbortSignal): Promise<Blob> {
    let response: Response;
    try {
      response = await fetch(this.url(path), {
        method: "GET",
        credentials: "same-origin",
        signal,
      });
    } catch (err) {
      throw toAmberError(err);
    }

    if (!response.ok) {
      const amberErr = await parseAmberError(response);
      if (amberErr.status === 401) {
        sessionStore.clear();
        this.hooks.onUnauthorized?.();
      }
      throw amberErr;
    }

    return response.blob();
  }

  async register(input: { body: Registration }): Promise<Session> {
    const session = await this.requestJson<Session>("/auth/register", {
      method: "POST",
      body: input.body,
    });
    sessionStore.set(session);
    return session;
  }

  async login(input: { body: Credentials }): Promise<Session> {
    const session = await this.requestJson<Session>("/auth/login", {
      method: "POST",
      body: input.body,
    });
    sessionStore.set(session);
    return session;
  }

  async getSession(): Promise<Session> {
    const session = await this.requestJson<Session>("/auth/me", {
      method: "GET",
    });
    sessionStore.set(session);
    return session;
  }

  async logout(): Promise<void> {
    try {
      await this.requestJson<void>("/auth/logout", {
        method: "POST",
        requireCsrf: true,
      });
    } finally {
      sessionStore.clear();
    }
  }

  listProjects(): Promise<Array<Project>> {
    return this.requestJson<Array<Project>>("/projects", { method: "GET" });
  }

  createProject(input: {
    body: NewProject;
    idempotencyKey: string;
  }): Promise<Project> {
    return this.requestJson<Project>("/projects", {
      method: "POST",
      body: input.body,
      requireCsrf: true,
      idempotencyKey: input.idempotencyKey,
    });
  }

  createSample(input: { idempotencyKey: string }): Promise<Project> {
    return this.requestJson<Project>("/projects/sample", {
      method: "POST",
      requireCsrf: true,
      idempotencyKey: input.idempotencyKey,
    });
  }

  getProject(input: { project_id: string }): Promise<Project> {
    return this.requestJson<Project>(
      `/projects/${encodeURIComponent(input.project_id)}`,
      { method: "GET" }
    );
  }

  resetSample(input: {
    project_id: string;
    idempotencyKey: string;
  }): Promise<Accepted> {
    return this.requestJson<Accepted>(
      `/projects/${encodeURIComponent(input.project_id)}/demo/reset`,
      {
        method: "POST",
        requireCsrf: true,
        idempotencyKey: input.idempotencyKey,
      }
    );
  }

  uploadImport(input: {
    project_id: string;
    body: Upload;
    idempotencyKey: string;
  }): Promise<ImportAccepted> {
    const formData = new FormData();
    for (const file of input.body.files) {
      const filename =
        file instanceof File ? file.name : "upload";
      formData.append("files", file, filename);
    }
    return this.requestJson<ImportAccepted>(
      `/projects/${encodeURIComponent(input.project_id)}/imports`,
      {
        method: "POST",
        body: formData,
        requireCsrf: true,
        idempotencyKey: input.idempotencyKey,
      }
    );
  }

  getImport(input: {
    project_id: string;
    import_id: string;
  }): Promise<ImportDraft> {
    return this.requestJson<ImportDraft>(
      `/projects/${encodeURIComponent(input.project_id)}/imports/${encodeURIComponent(input.import_id)}`,
      { method: "GET" }
    );
  }

  editDraft(input: {
    project_id: string;
    import_id: string;
    body: DraftChange;
  }): Promise<ImportDraft> {
    return this.requestJson<ImportDraft>(
      `/projects/${encodeURIComponent(input.project_id)}/imports/${encodeURIComponent(input.import_id)}/draft`,
      {
        method: "PATCH",
        body: input.body,
        requireCsrf: true,
      }
    );
  }

  confirmImport(input: {
    project_id: string;
    import_id: string;
    body: VersionCheck;
    idempotencyKey: string;
  }): Promise<Accepted> {
    return this.requestJson<Accepted>(
      `/projects/${encodeURIComponent(input.project_id)}/imports/${encodeURIComponent(input.import_id)}/confirm`,
      {
        method: "POST",
        body: input.body,
        requireCsrf: true,
        idempotencyKey: input.idempotencyKey,
      }
    );
  }

  getOverview(input: { project_id: string }): Promise<Overview> {
    return this.requestJson<Overview>(
      `/projects/${encodeURIComponent(input.project_id)}/overview`,
      { method: "GET" }
    );
  }

  listOrders(input: { project_id: string }): Promise<Array<Order>> {
    return this.requestJson<Array<Order>>(
      `/projects/${encodeURIComponent(input.project_id)}/orders`,
      { method: "GET" }
    );
  }

  listSuppliers(input: { project_id: string }): Promise<Array<Supplier>> {
    return this.requestJson<Array<Supplier>>(
      `/projects/${encodeURIComponent(input.project_id)}/suppliers`,
      { method: "GET" }
    );
  }

  listDeliveries(input: { project_id: string }): Promise<Array<Forecast>> {
    return this.requestJson<Array<Forecast>>(
      `/projects/${encodeURIComponent(input.project_id)}/deliveries`,
      { method: "GET" }
    );
  }

  getEquipment(input: {
    project_id: string;
    equipment_id: string;
  }): Promise<Equipment> {
    return this.requestJson<Equipment>(
      `/projects/${encodeURIComponent(input.project_id)}/equipment/${encodeURIComponent(input.equipment_id)}`,
      { method: "GET" }
    );
  }

  getIssue(input: { project_id: string; issue_id: string }): Promise<Issue> {
    return this.requestJson<Issue>(
      `/projects/${encodeURIComponent(input.project_id)}/issues/${encodeURIComponent(input.issue_id)}`,
      { method: "GET" }
    );
  }

  getEvidence(input: {
    project_id: string;
    evidence_id: string;
  }): Promise<SourceRef> {
    return this.requestJson<SourceRef>(
      `/projects/${encodeURIComponent(input.project_id)}/evidence/${encodeURIComponent(input.evidence_id)}`,
      { method: "GET" }
    );
  }

  listMessages(input: { project_id: string }): Promise<Array<Message>> {
    return this.requestJson<Array<Message>>(
      `/projects/${encodeURIComponent(input.project_id)}/messages`,
      { method: "GET" }
    );
  }

  getRun(input: { project_id: string; run_id: string }): Promise<Run> {
    return this.requestJson<Run>(
      `/projects/${encodeURIComponent(input.project_id)}/runs/${encodeURIComponent(input.run_id)}`,
      { method: "GET" }
    );
  }

  listReviews(input: { project_id: string }): Promise<Array<Review>> {
    return this.requestJson<Array<Review>>(
      `/projects/${encodeURIComponent(input.project_id)}/reviews`,
      { method: "GET" }
    );
  }

  getDocument(input: {
    project_id: string;
    document_id: string;
  }): Promise<Blob> {
    return this.requestBlob(
      `/projects/${encodeURIComponent(input.project_id)}/documents/${encodeURIComponent(input.document_id)}/content`
    );
  }

  sendMessage(input: {
    project_id: string;
    body: MessageInput;
  }): Promise<MessageAccepted> {
    return this.requestJson<MessageAccepted>(
      `/projects/${encodeURIComponent(input.project_id)}/messages`,
      {
        method: "POST",
        body: input.body,
        requireCsrf: true,
      }
    );
  }

  simulateReply(input: {
    project_id: string;
    body: ReplyInput;
  }): Promise<MessageAccepted> {
    return this.requestJson<MessageAccepted>(
      `/projects/${encodeURIComponent(input.project_id)}/demo/replies`,
      {
        method: "POST",
        body: input.body,
        requireCsrf: true,
      }
    );
  }

  advanceClock(input: {
    project_id: string;
    body: ClockInput;
    idempotencyKey: string;
  }): Promise<Accepted> {
    return this.requestJson<Accepted>(
      `/projects/${encodeURIComponent(input.project_id)}/demo/advance`,
      {
        method: "POST",
        body: input.body,
        requireCsrf: true,
        idempotencyKey: input.idempotencyKey,
      }
    );
  }

  listEvents(input: {
    project_id: string;
    after?: number;
    limit?: number;
  }): Promise<EventPage> {
    const params = new URLSearchParams();
    if (input.after !== undefined) {
      params.set("after", String(input.after));
    }
    if (input.limit !== undefined) {
      params.set("limit", String(input.limit));
    }
    const qs = params.toString();
    return this.requestJson<EventPage>(
      `/projects/${encodeURIComponent(input.project_id)}/events${qs ? `?${qs}` : ""}`,
      { method: "GET" }
    );
  }

  streamEvents(input: { project_id: string; after?: number }): EventSource {
    const params = new URLSearchParams();
    if (input.after !== undefined) {
      params.set("after", String(input.after));
    }
    const qs = params.toString();
    const streamUrl = this.url(
      `/projects/${encodeURIComponent(input.project_id)}/events/stream${qs ? `?${qs}` : ""}`
    );
    return new EventSource(streamUrl);
  }

  getWorkspaceSettings(): Promise<WorkspaceSettings> {
    return this.requestJson<WorkspaceSettings>("/workspace/settings", {
      method: "GET",
    });
  }

  setWorkspaceSettings(input: {
    body: WorkspaceChange;
  }): Promise<WorkspaceSettings> {
    return this.requestJson<WorkspaceSettings>("/workspace/settings", {
      method: "PATCH",
      body: input.body,
      requireCsrf: true,
    });
  }

  getProjectSettings(input: { project_id: string }): Promise<ProjectSettings> {
    return this.requestJson<ProjectSettings>(
      `/projects/${encodeURIComponent(input.project_id)}/settings`,
      { method: "GET" }
    );
  }

  setProjectSettings(input: {
    project_id: string;
    body: ProjectChange;
  }): Promise<ProjectSettings> {
    return this.requestJson<ProjectSettings>(
      `/projects/${encodeURIComponent(input.project_id)}/settings`,
      {
        method: "PATCH",
        body: input.body,
        requireCsrf: true,
      }
    );
  }

  resolveReview(input: {
    project_id: string;
    review_id: string;
    body: Resolution;
    idempotencyKey: string;
  }): Promise<Accepted> {
    return this.requestJson<Accepted>(
      `/projects/${encodeURIComponent(input.project_id)}/reviews/${encodeURIComponent(input.review_id)}/resolve`,
      {
        method: "POST",
        body: input.body,
        requireCsrf: true,
        idempotencyKey: input.idempotencyKey,
      }
    );
  }

  pauseFollowUp(input: {
    project_id: string;
    follow_up_id: string;
    body: VersionCheck;
    idempotencyKey: string;
  }): Promise<FollowUp> {
    return this.requestJson<FollowUp>(
      `/projects/${encodeURIComponent(input.project_id)}/follow-ups/${encodeURIComponent(input.follow_up_id)}/pause`,
      {
        method: "POST",
        body: input.body,
        requireCsrf: true,
        idempotencyKey: input.idempotencyKey,
      }
    );
  }

  resumeFollowUp(input: {
    project_id: string;
    follow_up_id: string;
    body: VersionCheck;
    idempotencyKey: string;
  }): Promise<FollowUp> {
    return this.requestJson<FollowUp>(
      `/projects/${encodeURIComponent(input.project_id)}/follow-ups/${encodeURIComponent(input.follow_up_id)}/resume`,
      {
        method: "POST",
        body: input.body,
        requireCsrf: true,
        idempotencyKey: input.idempotencyKey,
      }
    );
  }

  listTokens(input: { project_id: string }): Promise<Array<TokenInfo>> {
    return this.requestJson<Array<TokenInfo>>(
      `/projects/${encodeURIComponent(input.project_id)}/integration-tokens`,
      { method: "GET" }
    );
  }

  issueToken(input: {
    project_id: string;
    body: TokenRequest;
  }): Promise<Token> {
    return this.requestJson<Token>(
      `/projects/${encodeURIComponent(input.project_id)}/integration-tokens`,
      {
        method: "POST",
        body: input.body,
        requireCsrf: true,
      }
    );
  }

  revokeToken(input: { project_id: string; token_id: string }): Promise<void> {
    return this.requestJson<void>(
      `/projects/${encodeURIComponent(input.project_id)}/integration-tokens/${encodeURIComponent(input.token_id)}`,
      {
        method: "DELETE",
        requireCsrf: true,
      }
    );
  }
}
