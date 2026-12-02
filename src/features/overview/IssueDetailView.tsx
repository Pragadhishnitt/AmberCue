import { useQuery } from "@tanstack/react-query";
import {
  ArrowLeft,
  Clock,
  PauseCircle,
  PlayCircle,
  Send,
  ShieldAlert,
  User,
} from "lucide-react";
import { Link, useParams } from "react-router-dom";
import { getAmberApi } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import type { Contact } from "@/api/types";
import { useProjectContext } from "@/components/app/ProjectContext";
import { StatusBadge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ErrorBanner, LoadingSkeleton } from "@/components/ui/state-panels";
import { SourceChip } from "@/features/evidence/SourceChip";
import { ReviewCard } from "@/features/reviews/ReviewCard";
import {
  formatApprovalReason,
  formatConfidence,
  formatDateTime,
  formatFollowUpStatus,
} from "@/lib/format";

export function IssueDetailView() {
  const { issueId } = useParams<{ issueId: string }>();
  const { workspaceId, project, suppliers } = useProjectContext();

  const issueQuery = useQuery({
    queryKey: queryKeys.issue(workspaceId, project.id, issueId ?? ""),
    queryFn: () =>
      getAmberApi().getIssue({
        project_id: project.id,
        issue_id: issueId ?? "",
      }),
    enabled: Boolean(issueId),
  });

  const reviewsQuery = useQuery({
    queryKey: queryKeys.reviews(workspaceId, project.id),
    queryFn: () => getAmberApi().listReviews({ project_id: project.id }),
  });

  if (issueQuery.isLoading) {
    return <LoadingSkeleton rows={3} />;
  }

  if (issueQuery.isError) {
    return (
      <div className="space-y-3">
        <ErrorBanner
          error={issueQuery.error}
          onRetry={() => void issueQuery.refetch()}
        />
        <Link
          to={`/projects/${encodeURIComponent(project.id)}`}
          className="inline-flex items-center gap-1.5 text-sm font-medium text-amber"
        >
          <ArrowLeft className="h-4 w-4" aria-hidden="true" />
          Back to Overview
        </Link>
      </div>
    );
  }

  const issue = issueQuery.data;
  if (!issue) return null;

  const { finding, recommendation, follow_up: followUp, review_id: reviewId } =
    issue;

  const allContacts = new Map<string, { contact: Contact; supplierName: string }>();
  for (const sup of suppliers) {
    for (const c of sup.contacts) {
      allContacts.set(c.id, { contact: c, supplierName: sup.name });
    }
  }

  const recipientInfo = recommendation?.recipient_id
    ? allContacts.get(recommendation.recipient_id)
    : undefined;

  const matchedReview = reviewId
    ? (reviewsQuery.data ?? []).find((r) => r.id === reviewId)
    : undefined;

  const approvalReasonLabel = followUp
    ? formatApprovalReason(followUp.approval_reason)
    : null;

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap items-center gap-2">
          <span className="font-mono-num rounded-control border border-border bg-surface-subtle px-2 py-0.5 text-xs font-medium">
            Rank #{finding.rank}
          </span>
          {finding.equipment_id && (
            <Link
              to={`/projects/${encodeURIComponent(project.id)}/equipment/${encodeURIComponent(finding.equipment_id)}`}
              className="font-mono-num rounded-control border border-amber-border bg-amber-tint px-2 py-0.5 text-xs font-medium text-amber"
            >
              {finding.equipment_id}
            </Link>
          )}
          <h2 className="text-lg font-semibold text-charcoal">
            {finding.activity}
          </h2>
        </div>

        <Link
          to={`/projects/${encodeURIComponent(project.id)}`}
          className="inline-flex items-center gap-1.5 text-xs font-medium text-muted hover:text-charcoal"
        >
          <ArrowLeft className="h-3.5 w-3.5" aria-hidden="true" />
          Overview
        </Link>
      </div>

      {/* Finding summary */}
      <Card>
        <CardHeader>
          <CardTitle>Finding</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3 text-sm">
          <p className="text-charcoal">{finding.reason}</p>

          <div className="flex flex-wrap items-center gap-x-6 gap-y-1.5 rounded-control border border-border bg-ivory px-3 py-2 text-xs">
            <span className="inline-flex items-center gap-1.5">
              <Clock className="h-3.5 w-3.5 text-amber" aria-hidden="true" />
              Decision deadline:{" "}
              <strong className="font-mono-num text-amber">
                {formatDateTime(finding.decision_deadline, project.timezone)}
              </strong>
            </span>
            <span className="text-muted">
              Confidence:{" "}
              <span className="font-mono-num text-charcoal">
                {formatConfidence(finding.confidence)}
              </span>
            </span>
            <span className="font-mono-num text-muted">
              Rev {finding.evidence_revision}
            </span>
          </div>

          {finding.missing.length > 0 && (
            <div className="text-xs">
              <span className="font-medium text-muted">Missing evidence: </span>
              <span>{finding.missing.join(" · ")}</span>
            </div>
          )}

          {finding.facts.length > 0 && (
            <ul className="list-disc pl-5 text-xs text-muted space-y-0.5">
              {finding.facts.map((fact, idx) => (
                <li key={idx}>{fact}</li>
              ))}
            </ul>
          )}

          <div className="flex flex-wrap gap-1.5 pt-1">
            {finding.source_ids.map((srcId) => (
              <SourceChip
                key={srcId}
                projectId={project.id}
                evidenceId={srcId}
              />
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Recommendation + Follow-up */}
      {recommendation && (
        <Card>
          <CardHeader>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <CardTitle>Recommended action ({recommendation.action})</CardTitle>
              {followUp && (
                <StatusBadge
                  tone={
                    followUp.status === "sent" ||
                    followUp.status === "answered"
                      ? "success"
                      : followUp.status === "paused"
                        ? "neutral"
                        : "amber"
                  }
                  icon={
                    followUp.status === "paused" ? (
                      <PauseCircle className="h-3 w-3" />
                    ) : followUp.status === "sent" ? (
                      <Send className="h-3 w-3" />
                    ) : followUp.status === "queued" ? (
                      <PlayCircle className="h-3 w-3" />
                    ) : (
                      <ShieldAlert className="h-3 w-3" />
                    )
                  }
                >
                  {formatFollowUpStatus(followUp.status)}
                </StatusBadge>
              )}
            </div>
          </CardHeader>

          <CardContent className="space-y-3 text-sm">
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 rounded-control border border-border bg-ivory p-3 text-xs">
              <div>
                <p className="font-medium text-muted">Decision supported</p>
                <p className="mt-0.5 text-charcoal">
                  {recommendation.decision_supported}
                </p>
              </div>
              <div>
                <p className="font-medium text-muted">Recipient</p>
                <p className="mt-0.5 flex items-center gap-1.5 text-charcoal">
                  <User className="h-3.5 w-3.5 text-amber" aria-hidden="true" />
                  {recipientInfo
                    ? `${recipientInfo.contact.name} (${recipientInfo.supplierName} · ${recipientInfo.contact.channel})`
                    : recommendation.recipient_id ?? "Unassigned"}
                </p>
              </div>
            </div>

            {recommendation.draft && (
              <div className="rounded-control border border-amber-border bg-surface p-3 space-y-1">
                <p className="text-xs font-medium uppercase tracking-wide text-amber">
                  Draft question wording
                </p>
                <p className="text-charcoal">{recommendation.draft}</p>
              </div>
            )}

            <p className="text-xs text-muted">
              {recommendation.confidence_reason}
            </p>

            {approvalReasonLabel && (
              <p className="text-xs text-muted">
                Gate reason: <strong className="text-charcoal">{approvalReasonLabel}</strong>
              </p>
            )}
          </CardContent>
        </Card>
      )}

      {/* Linked Review Decision */}
      {matchedReview && (
        <ReviewCard
          workspaceId={workspaceId}
          projectId={project.id}
          review={matchedReview}
          issue={issue}
          suppliers={suppliers}
        />
      )}
    </div>
  );
}
