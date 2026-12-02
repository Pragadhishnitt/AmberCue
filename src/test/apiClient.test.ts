import { afterEach, describe, expect, it, vi } from "vitest";
import { AmberError } from "@/api/errors";
import { FetchAmberApi } from "@/api/fetchClient";
import { sessionStore } from "@/api/sessionStore";

describe("FetchAmberApi transport adapter", () => {
  afterEach(() => {
    vi.restoreAllMocks();
    sessionStore.clear();
  });

  it("sends credentials: same-origin, X-CSRF-Token on writes, and Idempotency-Key header", async () => {
    const fetchMock = vi.spyOn(globalThis, "fetch").mockImplementation(
      async (input, init) => {
        const url = typeof input === "string" ? input : input.toString();
        if (url.endsWith("/auth/login")) {
          return new Response(
            JSON.stringify({
              user_id: "u1",
              username: "kaya",
              workspace_id: "ws1",
              csrf_token: "csrf-secret-xyz",
            }),
            { status: 200, headers: { "Content-Type": "application/json" } }
          );
        }
        return new Response(
          JSON.stringify({
            id: "beta",
            name: "Beta",
            timezone: "Asia/Kolkata",
            kind: "uploaded",
            status: "draft",
            attention_count: 0,
            evidence_revision: 0,
            settings: {
              auto_follow_ups_mode: "inherit",
              effective_auto_follow_ups: false,
              effective_source: "workspace",
              version: 1,
            },
            as_of: "2026-12-01T09:00:00+05:30",
          }),
          { status: 201, headers: { "Content-Type": "application/json" } }
        );
      }
    );

    const api = new FetchAmberApi("/api/v1");
    await api.login({ body: { username: "kaya", password: "password123" } });

    expect(sessionStore.getCsrfToken()).toBe("csrf-secret-xyz");
    expect(localStorage.length).toBe(0);
    expect(sessionStorage.length).toBe(0);

    await api.createProject({
      body: { name: "Beta", timezone: "Asia/Kolkata" },
      idempotencyKey: "idem-beta-1",
    });

    const secondCall = fetchMock.mock.calls[1];
    const reqInit = secondCall?.[1];
    expect(reqInit?.credentials).toBe("same-origin");
    const headers = reqInit?.headers as Headers;
    expect(headers.get("X-CSRF-Token")).toBe("csrf-secret-xyz");
    expect(headers.get("Idempotency-Key")).toBe("idem-beta-1");
  });

  it("uploads multipart FormData with repeated files part and lets browser set Content-Type", async () => {
    sessionStore.set({
      user_id: "u1",
      username: "kaya",
      workspace_id: "ws1",
      csrf_token: "csrf-1",
    });

    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(
        JSON.stringify({
          import_id: "imp-1",
          run_id: "run-1",
          status_url: "/api/v1/projects/beta/runs/run-1",
        }),
        { status: 202, headers: { "Content-Type": "application/json" } }
      )
    );

    const api = new FetchAmberApi("/api/v1");
    const pdf = new File(["pdf-data"], "order.pdf", {
      type: "application/pdf",
    });
    const csv = new File(["col\nval"], "schedule.csv", { type: "text/csv" });

    await api.uploadImport({
      project_id: "beta",
      body: { files: [pdf, csv] },
      idempotencyKey: "upload-1",
    });

    const call = fetchMock.mock.calls[0];
    const reqInit = call?.[1];
    const headers = reqInit?.headers as Headers;
    expect(headers.get("Content-Type")).toBeNull();
    expect(reqInit?.body).toBeInstanceOf(FormData);
    const form = reqInit?.body as FormData;
    expect(form.getAll("files")).toHaveLength(2);
  });

  it("parses ApiError envelope into AmberError and clears session on 401", async () => {
    sessionStore.set({
      user_id: "u1",
      username: "kaya",
      workspace_id: "ws1",
      csrf_token: "csrf-1",
    });
    const onUnauthorized = vi.fn();

    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(
        JSON.stringify({
          code: "session_expired",
          message: "Session expired.",
          field_errors: [],
          retryable: false,
          request_id: "req-401",
        }),
        { status: 401, headers: { "Content-Type": "application/json" } }
      )
    );

    const api = new FetchAmberApi("/api/v1", { onUnauthorized });
    await expect(api.listProjects()).rejects.toMatchObject({
      name: "AmberError",
      status: 401,
      code: "session_expired",
      request_id: "req-401",
    });
    expect(sessionStore.get()).toBeNull();
    expect(onUnauthorized).toHaveBeenCalledTimes(1);
  });

  it("preserves current_version and current_evidence_revision on 409 conflict", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(
        JSON.stringify({
          code: "stale_version",
          message: "Refresh the review before resolving it.",
          field_errors: [],
          retryable: false,
          request_id: "req-409",
          current_version: 3,
          current_evidence_revision: 10,
        }),
        { status: 409, headers: { "Content-Type": "application/json" } }
      )
    );

    const api = new FetchAmberApi("/api/v1");
    let caught: unknown = null;
    try {
      await api.resolveReview({
        project_id: "alpha",
        review_id: "review-1",
        body: {
          decision: "approve",
          expected_version: 1,
          evidence_revision: 7,
        },
        idempotencyKey: "res-1",
      });
    } catch (err) {
      caught = err;
    }
    expect(caught).toBeInstanceOf(AmberError);
    const amberErr = caught as AmberError;
    expect(amberErr.current_version).toBe(3);
    expect(amberErr.current_evidence_revision).toBe(10);
  });
});
