export const queryKeys = {
  session: () => ["auth", "session"] as const,
  workspaceSettings: (workspaceId: string) =>
    ["ws", workspaceId, "workspace", "settings"] as const,
  projects: (workspaceId: string) =>
    ["ws", workspaceId, "projects"] as const,
  project: (workspaceId: string, projectId: string) =>
    ["ws", workspaceId, "project", projectId, "detail"] as const,
  overview: (workspaceId: string, projectId: string) =>
    ["ws", workspaceId, "project", projectId, "overview"] as const,
  orders: (workspaceId: string, projectId: string) =>
    ["ws", workspaceId, "project", projectId, "orders"] as const,
  suppliers: (workspaceId: string, projectId: string) =>
    ["ws", workspaceId, "project", projectId, "suppliers"] as const,
  deliveries: (workspaceId: string, projectId: string) =>
    ["ws", workspaceId, "project", projectId, "deliveries"] as const,
  equipment: (workspaceId: string, projectId: string, equipmentId: string) =>
    ["ws", workspaceId, "project", projectId, "equipment", equipmentId] as const,
  issue: (workspaceId: string, projectId: string, issueId: string) =>
    ["ws", workspaceId, "project", projectId, "issue", issueId] as const,
  evidence: (workspaceId: string, projectId: string, evidenceId: string) =>
    ["ws", workspaceId, "project", projectId, "evidence", evidenceId] as const,
  messages: (workspaceId: string, projectId: string) =>
    ["ws", workspaceId, "project", projectId, "messages"] as const,
  run: (workspaceId: string, projectId: string, runId: string) =>
    ["ws", workspaceId, "project", projectId, "run", runId] as const,
  reviews: (workspaceId: string, projectId: string) =>
    ["ws", workspaceId, "project", projectId, "reviews"] as const,
  projectSettings: (workspaceId: string, projectId: string) =>
    ["ws", workspaceId, "project", projectId, "settings"] as const,
  tokens: (workspaceId: string, projectId: string) =>
    ["ws", workspaceId, "project", projectId, "tokens"] as const,
  importDraft: (workspaceId: string, projectId: string, importId: string) =>
    ["ws", workspaceId, "project", projectId, "import", importId] as const,
  projectPrefix: (workspaceId: string, projectId: string) =>
    ["ws", workspaceId, "project", projectId] as const,
  workspacePrefix: (workspaceId: string) => ["ws", workspaceId] as const,
};
