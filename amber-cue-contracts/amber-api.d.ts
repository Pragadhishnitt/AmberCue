// Declaration-only handoff derived from openapi.v1.json. No transport implementation.

export type Credentials = {
  username: string;
  password: string;
};

export type Registration = {
  username: string;
  password: string;
};

export type Session = {
  user_id: string;
  username: string;
  workspace_id: string;
  csrf_token: string;
};

export type FieldError = {
  path: string;
  message: string;
};

export type ApiError = {
  code: string;
  message: string;
  field_errors: Array<FieldError>;
  retryable: boolean;
  request_id: string;
  current_version?: number;
  current_evidence_revision?: number;
};

export type VersionCheck = {
  expected_version: number;
};

export type WorkspaceSettings = {
  auto_follow_ups: boolean;
  version: number;
};

export type WorkspaceChange = {
  auto_follow_ups: boolean;
  expected_version: number;
};

export type ProjectSettings = {
  auto_follow_ups_mode: "inherit" | "on" | "off";
  effective_auto_follow_ups: boolean;
  effective_source: "workspace" | "project";
  version: number;
};

export type ProjectChange = {
  auto_follow_ups_mode: "inherit" | "on" | "off";
  expected_version: number;
};

export type NewProject = {
  name: string;
  timezone: string;
};

export type Project = {
  id: string;
  name: string;
  timezone: string;
  kind: "sample" | "uploaded";
  status: "draft" | "active";
  attention_count: number;
  evidence_revision: number;
  settings: ProjectSettings;
  as_of: string;
};

export type PdfLocator = {
  kind: "pdf";
  document_id: string;
  page: number;
  excerpt: string;
};

export type CsvLocator = {
  kind: "csv";
  document_id: string;
  row: number;
  column: string;
  excerpt: string;
};

export type MessageLocator = {
  kind: "message";
  message_id: string;
  excerpt: string;
};

export type ManualLocator = {
  kind: "manual";
  user_id: string;
  at: string;
  note: string;
};

export type SourceRef = {
  id: string;
  project_id: string;
  locator: PdfLocator | CsvLocator | MessageLocator | ManualLocator;
};

export type Claim = {
  id: string;
  project_id: string;
  equipment_id: string | null;
  subject: string;
  value: string;
  qualifier: "targeted" | "confirmed" | "completed" | "reported" | "unknown";
  condition: string | null;
  source_ids: Array<string>;
  confidence: number;
  review_reason: string | null;
};

export type Forecast = {
  project_id: string;
  equipment_id: string;
  as_of: string;
  evidence_revision: number;
  status: "estimated" | "insufficient_evidence" | "delivered";
  earliest: string | null;
  latest: string | null;
  assumptions: Array<string>;
  missing_inputs: Array<string>;
  source_ids: Array<string>;
  confidence: number;
  review_reason: string | null;
};

export type Finding = {
  id: string;
  project_id: string;
  equipment_id: string | null;
  activity: string;
  decision_deadline: string | null;
  facts: Array<string>;
  missing: Array<string>;
  reason: string;
  rank: number;
  source_ids: Array<string>;
  evidence_revision: number;
  confidence: number;
  review_reason: string | null;
};

export type Recommendation = {
  id: string;
  project_id: string;
  finding_id: string;
  equipment_id: string | null;
  action: "ask" | "alert_internal" | "wait" | "request_review" | "close";
  recipient_id: string | null;
  draft: string | null;
  decision_supported: string;
  decision_deadline: string | null;
  source_ids: Array<string>;
  confidence: number;
  confidence_reason: string;
  evidence_revision: number;
  review_reason: string | null;
};

export type FollowUp = {
  id: string;
  recommendation_id: string;
  project_id: string;
  status: "awaiting_approval" | "queued" | "sent" | "answered" | "paused" | "declined" | "closed" | "uncertain";
  approval_reason: "workspace_auto_follow_ups_off" | "project_auto_follow_ups_off" | "uncertain_match" | "conflicting_evidence" | "low_confidence" | "responsibility_unknown" | "paused" | "contact_limit" | null;
  version: number;
  evidence_revision: number;
};

export type Issue = {
  finding: Finding;
  recommendation: Recommendation | null;
  follow_up: FollowUp | null;
  review_id: string | null;
};

export type Order = {
  id: string;
  supplier_id: string | null;
  equipment_ids: Array<string>;
  source_ids: Array<string>;
};

export type Contact = {
  id: string;
  name: string;
  role: string;
  channel: "email" | "sms" | "phone" | "internal";
};

export type Supplier = {
  id: string;
  name: string;
  contacts: Array<Contact>;
  source_ids: Array<string>;
};

export type Equipment = {
  id: string;
  label: string;
  order_ids: Array<string>;
  finding_ids: Array<string>;
  claims: Array<Claim>;
  forecast: Forecast | null;
};

export type Overview = {
  project: Project;
  findings: Array<Finding>;
  pending_reviews: number;
  cursor: number;
};

export type Message = {
  id: string;
  project_id: string;
  role: "user" | "amber" | "supplier";
  text: string;
  created_at: string;
  run_id: string | null;
  source_ids: Array<string>;
};

export type MessageInput = {
  text: string;
  client_message_id: string;
};

export type ReplyInput = {
  text: string;
  client_message_id: string;
  supplier_id: string;
  follow_up_id?: string;
};

export type ClockInput = {
  as_of: string;
};

export type Accepted = {
  run_id: string;
  status_url: string;
};

export type MessageAccepted = {
  message_id: string;
  run_id: string;
  status_url: string;
};

export type ImportAccepted = {
  import_id: string;
  run_id: string;
  status_url: string;
};

export type Run = {
  id: string;
  project_id: string;
  trace_id: string;
  trigger: "import" | "confirm" | "chat" | "reply" | "clock" | "review" | "reset" | "sample" | "resume";
  status: "queued" | "running" | "succeeded" | "failed";
  created_at: string;
  updated_at: string;
  result_ids: Array<string>;
  error: ApiError | null;
};

export type Event = {
  cursor: number;
  project_id: string;
  run_id: string | null;
  at: string;
  type: "run.queued" | "run.started" | "tool.completed" | "import.ready" | "import.confirmed" | "review.opened" | "review.resolved" | "followup.queued" | "followup.sent" | "followup.paused" | "followup.resumed" | "project.updated" | "message.created" | "run.succeeded" | "run.failed";
  resource_type: "run" | "import" | "finding" | "recommendation" | "follow_up" | "review" | "project" | "message" | "tool";
  resource_id: string;
  summary: string;
  message?: Message;
};

export type EventPage = {
  items: Array<Event>;
  next_cursor: number;
};

export type Document = {
  id: string;
  filename: string;
  media_type: string;
};

export type Mapping = {
  document_id: string;
  column: string;
  field: string | null;
};

export type DraftRecord = {
  id: string;
  kind: "equipment" | "order" | "supplier" | "contact" | "milestone" | "commitment" | "responsibility" | "dependency" | "activity" | "deadline" | "confirmation";
  subject: string;
  relation: string;
  value: string;
  target_id: string | null;
  source_ids: Array<string>;
  review_reason: string | null;
};

export type ImportDraft = {
  id: string;
  project_id: string;
  status: "processing" | "draft_ready" | "confirmed" | "failed";
  version: number;
  documents: Array<Document>;
  sources: Array<SourceRef>;
  records: Array<DraftRecord>;
  mappings: Array<Mapping>;
  open_questions: Array<string>;
  run_id: string;
};

export type DraftChange = {
  expected_version: number;
  records: Array<DraftRecord>;
  mappings: Array<Mapping>;
  open_questions: Array<string>;
};

export type Review = {
  id: string;
  project_id: string;
  finding_id: string;
  follow_up_id: string | null;
  prompt: string;
  source_ids: Array<string>;
  status: "open" | "resolved" | "superseded";
  allowed_decisions: Array<"approve" | "edit_and_approve" | "decline" | "correct" | "keep_open">;
  version: number;
  evidence_revision: number;
  resolution: "approve" | "edit_and_approve" | "decline" | "correct" | "keep_open" | null;
};

export type Approve = {
  decision: "approve";
  expected_version: number;
  evidence_revision: number;
};

export type EditApprove = {
  decision: "edit_and_approve";
  expected_version: number;
  evidence_revision: number;
  draft: string;
};

export type Decline = {
  decision: "decline";
  expected_version: number;
  evidence_revision: number;
};

export type Correct = {
  decision: "correct";
  expected_version: number;
  evidence_revision: number;
  record_id: string;
  field: string;
  value: string;
  reason: string;
};

export type KeepOpen = {
  decision: "keep_open";
  expected_version: number;
  evidence_revision: number;
};

export type Resolution = Approve | EditApprove | Decline | Correct | KeepOpen;

export type TokenRequest = {
  label: string;
};

export type TokenInfo = {
  id: string;
  project_id: string;
  label: string;
  created_at: string;
  revoked_at: string | null;
};

export type Token = {
  id: string;
  project_id: string;
  label: string;
  bearer_token: string;
};

export type ReadEvidenceInput = {
  project_id: string;
  source_ids: Array<string>;
  equipment_id?: string;
};

export type ReadEvidenceResult = {
  claims: Array<Claim>;
  ambiguities: Array<string>;
  sources: Array<SourceRef>;
  evidence_revision: number;
};

export type ForecastInput = {
  project_id: string;
  equipment_id: string;
  as_of: string;
};

export type RankInput = {
  project_id: string;
  as_of: string;
  equipment_id?: string;
};

export type RankResult = {
  findings: Array<Finding>;
  evidence_revision: number;
};

export type PlannerInput = {
  project_id: string;
  finding_id: string;
  evidence_revision: number;
};

export type Upload = {
  files: Array<Blob>;
};

export interface AmberApi {
  /** POST /api/v1/auth/register · 201 */
  register(input: { body: Registration }): Promise<Session>;
  /** POST /api/v1/auth/login · 200 */
  login(input: { body: Credentials }): Promise<Session>;
  /** GET /api/v1/auth/me · 200 */
  getSession(): Promise<Session>;
  /** POST /api/v1/auth/logout · 204 */
  logout(): Promise<void>;
  /** GET /api/v1/projects · 200 */
  listProjects(): Promise<Array<Project>>;
  /** POST /api/v1/projects · 201 */
  createProject(input: { body: NewProject; idempotencyKey: string }): Promise<Project>;
  /** POST /api/v1/projects/sample · 201 */
  createSample(input: { idempotencyKey: string }): Promise<Project>;
  /** GET /api/v1/projects/{project_id} · 200 */
  getProject(input: { project_id: string }): Promise<Project>;
  /** POST /api/v1/projects/{project_id}/demo/reset · 202 */
  resetSample(input: { project_id: string; idempotencyKey: string }): Promise<Accepted>;
  /** POST /api/v1/projects/{project_id}/imports · 202 */
  uploadImport(input: { project_id: string; body: Upload; idempotencyKey: string }): Promise<ImportAccepted>;
  /** GET /api/v1/projects/{project_id}/imports/{import_id} · 200 */
  getImport(input: { project_id: string; import_id: string }): Promise<ImportDraft>;
  /** PATCH /api/v1/projects/{project_id}/imports/{import_id}/draft · 200 */
  editDraft(input: { project_id: string; import_id: string; body: DraftChange }): Promise<ImportDraft>;
  /** POST /api/v1/projects/{project_id}/imports/{import_id}/confirm · 202 */
  confirmImport(input: { project_id: string; import_id: string; body: VersionCheck; idempotencyKey: string }): Promise<Accepted>;
  /** GET /api/v1/projects/{project_id}/overview · 200 */
  getOverview(input: { project_id: string }): Promise<Overview>;
  /** GET /api/v1/projects/{project_id}/orders · 200 */
  listOrders(input: { project_id: string }): Promise<Array<Order>>;
  /** GET /api/v1/projects/{project_id}/suppliers · 200 */
  listSuppliers(input: { project_id: string }): Promise<Array<Supplier>>;
  /** GET /api/v1/projects/{project_id}/deliveries · 200 */
  listDeliveries(input: { project_id: string }): Promise<Array<Forecast>>;
  /** GET /api/v1/projects/{project_id}/equipment/{equipment_id} · 200 */
  getEquipment(input: { project_id: string; equipment_id: string }): Promise<Equipment>;
  /** GET /api/v1/projects/{project_id}/issues/{issue_id} · 200 */
  getIssue(input: { project_id: string; issue_id: string }): Promise<Issue>;
  /** GET /api/v1/projects/{project_id}/evidence/{evidence_id} · 200 */
  getEvidence(input: { project_id: string; evidence_id: string }): Promise<SourceRef>;
  /** GET /api/v1/projects/{project_id}/messages · 200 */
  listMessages(input: { project_id: string }): Promise<Array<Message>>;
  /** GET /api/v1/projects/{project_id}/runs/{run_id} · 200 */
  getRun(input: { project_id: string; run_id: string }): Promise<Run>;
  /** GET /api/v1/projects/{project_id}/reviews · 200 */
  listReviews(input: { project_id: string }): Promise<Array<Review>>;
  /** GET /api/v1/projects/{project_id}/documents/{document_id}/content · 200 */
  getDocument(input: { project_id: string; document_id: string }): Promise<Blob>;
  /** POST /api/v1/projects/{project_id}/messages · 202 */
  sendMessage(input: { project_id: string; body: MessageInput }): Promise<MessageAccepted>;
  /** POST /api/v1/projects/{project_id}/demo/replies · 202 */
  simulateReply(input: { project_id: string; body: ReplyInput }): Promise<MessageAccepted>;
  /** POST /api/v1/projects/{project_id}/demo/advance · 202 */
  advanceClock(input: { project_id: string; body: ClockInput; idempotencyKey: string }): Promise<Accepted>;
  /** GET /api/v1/projects/{project_id}/events · 200 */
  listEvents(input: { project_id: string; after?: number; limit?: number }): Promise<EventPage>;
  /** GET /api/v1/projects/{project_id}/events/stream · 200 */
  streamEvents(input: { project_id: string; after?: number }): EventSource;
  /** GET /api/v1/workspace/settings · 200 */
  getWorkspaceSettings(): Promise<WorkspaceSettings>;
  /** PATCH /api/v1/workspace/settings · 200 */
  setWorkspaceSettings(input: { body: WorkspaceChange }): Promise<WorkspaceSettings>;
  /** GET /api/v1/projects/{project_id}/settings · 200 */
  getProjectSettings(input: { project_id: string }): Promise<ProjectSettings>;
  /** PATCH /api/v1/projects/{project_id}/settings · 200 */
  setProjectSettings(input: { project_id: string; body: ProjectChange }): Promise<ProjectSettings>;
  /** POST /api/v1/projects/{project_id}/reviews/{review_id}/resolve · 202 */
  resolveReview(input: { project_id: string; review_id: string; body: Resolution; idempotencyKey: string }): Promise<Accepted>;
  /** POST /api/v1/projects/{project_id}/follow-ups/{follow_up_id}/pause · 200 */
  pauseFollowUp(input: { project_id: string; follow_up_id: string; body: VersionCheck; idempotencyKey: string }): Promise<FollowUp>;
  /** POST /api/v1/projects/{project_id}/follow-ups/{follow_up_id}/resume · 200 */
  resumeFollowUp(input: { project_id: string; follow_up_id: string; body: VersionCheck; idempotencyKey: string }): Promise<FollowUp>;
  /** GET /api/v1/projects/{project_id}/integration-tokens · 200 */
  listTokens(input: { project_id: string }): Promise<Array<TokenInfo>>;
  /** POST /api/v1/projects/{project_id}/integration-tokens · 201 */
  issueToken(input: { project_id: string; body: TokenRequest }): Promise<Token>;
  /** DELETE /api/v1/projects/{project_id}/integration-tokens/{token_id} · 204 */
  revokeToken(input: { project_id: string; token_id: string }): Promise<void>;
}
