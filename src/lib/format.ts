import type { FollowUp, ProjectSettings } from "@/api/types";

export function formatDateTime(
  iso: string | null | undefined,
  timezone?: string
): string {
  if (!iso) return "Not set";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  try {
    return new Intl.DateTimeFormat("en-GB", {
      day: "numeric",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
      hour12: false,
      timeZone: timezone || undefined,
      timeZoneName: "short",
    }).format(date);
  } catch {
    return iso;
  }
}

export function formatShortTime(
  iso: string | null | undefined,
  timezone?: string
): string {
  if (!iso) return "—";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  try {
    return new Intl.DateTimeFormat("en-GB", {
      day: "numeric",
      month: "short",
      hour: "2-digit",
      minute: "2-digit",
      hour12: false,
      timeZone: timezone || undefined,
    }).format(date);
  } catch {
    return iso;
  }
}

/**
 * Contract §5 automation display strings:
 * - Off · App default
 * - On · App default
 * - Off · Project override
 * - On · Project override
 */
export function formatAutomationDisplay(settings: ProjectSettings): string {
  const stateLabel = settings.effective_auto_follow_ups ? "On" : "Off";
  const sourceLabel =
    settings.effective_source === "workspace"
      ? "App default"
      : "Project override";
  return `${stateLabel} · ${sourceLabel}`;
}

export function formatFollowUpStatus(status: FollowUp["status"]): string {
  switch (status) {
    case "awaiting_approval":
      return "Awaiting approval";
    case "queued":
      return "Queued";
    case "sent":
      return "Sent";
    case "answered":
      return "Answered";
    case "paused":
      return "Paused";
    case "declined":
      return "Declined";
    case "closed":
      return "Closed";
    case "uncertain":
      return "Uncertain";
  }
}

export function formatApprovalReason(
  reason: FollowUp["approval_reason"]
): string | null {
  switch (reason) {
    case "workspace_auto_follow_ups_off":
      return "Workspace auto follow-ups are off";
    case "project_auto_follow_ups_off":
      return "Project auto follow-ups are off";
    case "uncertain_match":
      return "Equipment or contact match is uncertain";
    case "conflicting_evidence":
      return "Evidence conflicts across sources";
    case "low_confidence":
      return "Confidence is below automatic threshold";
    case "responsibility_unknown":
      return "Responsible party is unknown";
    case "paused":
      return "Paused by manager";
    case "contact_limit":
      return "Unanswered contact limit reached";
    case null:
      return null;
  }
}

export function formatConfidence(confidence: number): string {
  return `${Math.round(confidence * 100)}%`;
}
