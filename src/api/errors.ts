import type { ApiError, FieldError } from "./types";

export class AmberError extends Error {
  readonly status: number;
  readonly code: string;
  readonly field_errors: Array<FieldError>;
  readonly retryable: boolean;
  readonly request_id: string;
  readonly current_version?: number;
  readonly current_evidence_revision?: number;

  constructor(status: number, payload: ApiError) {
    super(payload.message);
    this.name = "AmberError";
    this.status = status;
    this.code = payload.code;
    this.field_errors = payload.field_errors;
    this.retryable = payload.retryable;
    this.request_id = payload.request_id;
    this.current_version = payload.current_version;
    this.current_evidence_revision = payload.current_evidence_revision;
  }

  toDetailsText(): string {
    return JSON.stringify(
      {
        status: this.status,
        code: this.code,
        message: this.message,
        request_id: this.request_id,
        retryable: this.retryable,
        current_version: this.current_version,
        current_evidence_revision: this.current_evidence_revision,
        field_errors: this.field_errors,
      },
      null,
      2
    );
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

function parseFieldErrors(raw: unknown): Array<FieldError> {
  if (!Array.isArray(raw)) return [];
  const out: Array<FieldError> = [];
  for (const item of raw) {
    if (
      isRecord(item) &&
      typeof item.path === "string" &&
      typeof item.message === "string"
    ) {
      out.push({ path: item.path, message: item.message });
    }
  }
  return out;
}

export async function parseAmberError(response: Response): Promise<AmberError> {
  let raw: unknown = null;
  try {
    const contentType = response.headers.get("content-type") ?? "";
    if (contentType.includes("application/json")) {
      raw = (await response.json()) as unknown;
    } else {
      const text = await response.text();
      if (text) {
        try {
          raw = JSON.parse(text) as unknown;
        } catch {
          raw = { message: text };
        }
      }
    }
  } catch {
    raw = null;
  }

  if (isRecord(raw)) {
    const payload: ApiError = {
      code:
        typeof raw.code === "string"
          ? raw.code
          : defaultCodeForStatus(response.status),
      message:
        typeof raw.message === "string"
          ? raw.message
          : defaultMessageForStatus(response.status),
      field_errors: parseFieldErrors(raw.field_errors),
      retryable:
        typeof raw.retryable === "boolean"
          ? raw.retryable
          : response.status === 503,
      request_id:
        typeof raw.request_id === "string"
          ? raw.request_id
          : response.headers.get("X-Request-Id") ?? "unavailable",
      ...(typeof raw.current_version === "number"
        ? { current_version: raw.current_version }
        : {}),
      ...(typeof raw.current_evidence_revision === "number"
        ? { current_evidence_revision: raw.current_evidence_revision }
        : {}),
    };
    return new AmberError(response.status, payload);
  }

  return new AmberError(response.status, {
    code: defaultCodeForStatus(response.status),
    message: defaultMessageForStatus(response.status),
    field_errors: [],
    retryable: response.status === 503,
    request_id: response.headers.get("X-Request-Id") ?? "unavailable",
  });
}

function defaultCodeForStatus(status: number): string {
  switch (status) {
    case 401:
      return "session_expired";
    case 403:
      return "csrf_invalid";
    case 404:
      return "not_found";
    case 409:
      return "stale_version";
    case 413:
      return "upload_too_large";
    case 422:
      return "invalid_input";
    case 503:
      return "temporarily_unavailable";
    default:
      return "request_failed";
  }
}

function defaultMessageForStatus(status: number): string {
  switch (status) {
    case 401:
      return "Your session expired. Sign in to continue.";
    case 403:
      return "Security check failed. Refresh your session and retry.";
    case 404:
      return "The requested record was not found in this project.";
    case 409:
      return "This item changed while you were reviewing it. Refresh and review the latest version.";
    case 413:
      return "Uploaded files exceed the 20 MiB limit.";
    case 422:
      return "Check the highlighted fields or file format and try again.";
    case 503:
      return "The service is temporarily unavailable. Retry with the same request.";
    default:
      return "Something went wrong completing that request.";
  }
}

export function toAmberError(err: unknown): AmberError {
  if (err instanceof AmberError) return err;
  if (err instanceof Error) {
    return new AmberError(503, {
      code: "network_error",
      message: err.message || "Network request timed out or failed.",
      field_errors: [],
      retryable: true,
      request_id: "client-timeout",
    });
  }
  // A failed run carries its error as a plain object, not a thrown exception.
  if (isRecord(err) && typeof err.code === "string" && typeof err.message === "string") {
    const retryable = err.retryable === true;
    return new AmberError(
      retryable || err.code === "temporarily_unavailable" ? 503 : 422,
      {
        code: err.code,
        message: err.message,
        field_errors: parseFieldErrors(err.field_errors),
        retryable,
        request_id: typeof err.request_id === "string" ? err.request_id : "unavailable",
        ...(typeof err.current_version === "number"
          ? { current_version: err.current_version }
          : {}),
        ...(typeof err.current_evidence_revision === "number"
          ? { current_evidence_revision: err.current_evidence_revision }
          : {}),
      }
    );
  }
  return new AmberError(500, {
    code: "unknown_error",
    message: "An unexpected error occurred.",
    field_errors: [],
    retryable: false,
    request_id: "unknown",
  });
}
