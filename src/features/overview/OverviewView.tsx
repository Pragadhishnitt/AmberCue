import { useQuery } from "@tanstack/react-query";
import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Clock,
  FileUp,
  ShieldAlert,
} from "lucide-react";
import { Link } from "react-router-dom";
import { getAmberApi } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import { useProjectContext } from "@/components/app/ProjectContext";
import { StatusBadge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  EmptyState,
  ErrorBanner,
  LoadingSkeleton,
} from "@/components/ui/state-panels";
import { SourceChip } from "@/features/evidence/SourceChip";
import { formatConfidence, formatDateTime } from "@/lib/format";

export function OverviewView() {
  const { workspaceId, project } = useProjectContext();

  const overviewQuery = useQuery({
    queryKey: queryKeys.overview(workspaceId, project.id),
    queryFn: () => getAmberApi().getOverview({ project_id: project.id }),
  });

  const reviewsQuery = useQuery({
    queryKey: queryKeys.reviews(workspaceId, project.id),
    queryFn: () => getAmberApi().listReviews({ project_id: project.id }),
  });

  if (overviewQuery.isLoading) {
    return <LoadingSkeleton rows={3} />;
  }

  if (overviewQuery.isError) {
    return (
      <div className="space-y-3">
        <h2 className="text-base font-semibold text-ivory">
          Procurement risk queue unavailable
        </h2>
        <ErrorBanner
          error={overviewQuery.error}
          onRetry={() => void overviewQuery.refetch()}
        />
      </div>
    );
  }

  const overview = overviewQuery.data;
  if (!overview) return null;

  const openReviewsByFinding = new Set(
    (reviewsQuery.data ?? [])
      .filter((r) => r.status === "open")
      .map((r) => r.finding_id)
  );

  // Render findings strictly in the supplied order
  const findings = overview.findings;

  return (
    <div className="space-y-6">
      {project.status === "draft" && (
        <div className="rounded-card border border-amber/40 bg-amber-950/50 p-4 flex flex-wrap items-center justify-between gap-3 backdrop-blur-md">
          <div className="space-y-0.5 text-sm">
            <p className="font-semibold text-ivory">
              Draft project awaiting confirmed documents
            </p>
            <p className="text-ivory/80">
              Upload purchase orders and schedules, then confirm the extracted
              draft before Cue ranks risks.
            </p>
          </div>
          <Button asChild size="sm">
            <Link to={`/projects/${encodeURIComponent(project.id)}/import`}>
              <FileUp className="h-4 w-4" aria-hidden="true" />
              Import documents
            </Link>
          </Button>
        </div>
      )}

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-base font-semibold text-ivory">
            Priority issues
          </h2>
          <p className="text-sm text-ivory/70">
            Ordered by nearest decision deadline and unresolved dependencies.
          </p>
        </div>

        <StatusBadge
          tone={overview.pending_reviews > 0 ? "amber" : "success"}
          icon={
            overview.pending_reviews > 0 ? (
              <ShieldAlert className="h-3.5 w-3.5" />
            ) : (
              <CheckCircle2 className="h-3.5 w-3.5" />
            )
          }
        >
          <span className="font-mono-num">{overview.pending_reviews}</span> open{" "}
          {overview.pending_reviews === 1 ? "review" : "reviews"}
        </StatusBadge>
      </div>

      {findings.length === 0 ? (
        <EmptyState
          title="No active procurement issues surfaced for this project snapshot."
          action={
            project.status === "draft" ? (
              <Button asChild variant="secondary" size="sm">
                <Link to={`/projects/${encodeURIComponent(project.id)}/import`}>
                  Upload project files
                </Link>
              </Button>
            ) : (
              <Button asChild variant="secondary" size="sm">
                <Link
                  to={`/projects/${encodeURIComponent(project.id)}/deliveries`}
                >
                  Inspect deliveries
                </Link>
              </Button>
            )
          }
        />
      ) : (
        <div className="space-y-4">
          {findings.map((finding) => {
            const hasOpenReview = openReviewsByFinding.has(finding.id);
            return (
              <Card
                key={finding.id}
                className="transition-all duration-200 hover:-translate-y-1.5 hover:border-amber hover:shadow-[0_0_32px_rgba(245,158,11,0.38),0_22px_48px_-12px_rgba(217,119,6,0.55)]"
              >
                <CardHeader>
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div className="space-y-1">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="font-mono-num rounded-control border border-border bg-surface-subtle px-2 py-0.5 text-xs font-medium text-charcoal">
                          Rank #{finding.rank}
                        </span>
                        {finding.equipment_id && (
                          <Link
                            to={`/projects/${encodeURIComponent(project.id)}/equipment/${encodeURIComponent(finding.equipment_id)}`}
                            className="font-mono-num rounded-control border border-amber-border bg-amber-tint px-2 py-0.5 text-xs font-medium text-amber hover:bg-amber hover:text-white transition-colors"
                          >
                            {finding.equipment_id}
                          </Link>
                        )}
                        <CardTitle>{finding.activity}</CardTitle>
                      </div>
                      <p className="text-sm text-charcoal">{finding.reason}</p>
                    </div>

                    <div className="flex flex-wrap items-center gap-2">
                      {hasOpenReview && (
                        <StatusBadge
                          tone="amber"
                          icon={<ShieldAlert className="h-3 w-3" />}
                        >
                          Open review
                        </StatusBadge>
                      )}
                      {finding.review_reason && (
                        <StatusBadge
                          tone="danger"
                          icon={<AlertTriangle className="h-3 w-3" />}
                        >
                          {finding.review_reason}
                        </StatusBadge>
                      )}
                    </div>
                  </div>
                </CardHeader>

                <CardContent className="space-y-3 text-sm">
                  <div className="flex flex-wrap items-center gap-x-6 gap-y-1.5 rounded-control border border-border bg-ivory px-3 py-2 text-xs">
                    <span className="inline-flex items-center gap-1.5 text-charcoal">
                      <Clock className="h-3.5 w-3.5 text-amber" aria-hidden="true" />
                      Decision deadline:{" "}
                      <strong className="font-mono-num font-semibold text-amber">
                        {formatDateTime(
                          finding.decision_deadline,
                          project.timezone
                        )}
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
                      <span className="font-medium text-muted">Missing: </span>
                      <span className="text-charcoal">
                        {finding.missing.join(" · ")}
                      </span>
                    </div>
                  )}

                  {finding.facts.length > 0 && (
                    <ul className="list-disc pl-5 text-xs text-muted space-y-0.5">
                      {finding.facts.map((fact, idx) => (
                        <li key={idx}>{fact}</li>
                      ))}
                    </ul>
                  )}

                  <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border pt-3">
                    <div className="flex flex-wrap items-center gap-1.5">
                      {finding.source_ids.map((srcId) => (
                        <SourceChip
                          key={srcId}
                          projectId={project.id}
                          evidenceId={srcId}
                        />
                      ))}
                    </div>

                    <Link
                      to={`/projects/${encodeURIComponent(project.id)}/issues/${encodeURIComponent(finding.id)}`}
                      className="inline-flex items-center gap-1.5 text-sm font-medium text-amber hover:text-amber-hover"
                    >
                      Open issue
                      <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                    </Link>
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
}
