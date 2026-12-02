import { useQuery } from "@tanstack/react-query";
import { ArrowLeft, CheckCircle2, Cpu, Info } from "lucide-react";
import { Link, useParams } from "react-router-dom";
import { getAmberApi } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import { useProjectContext } from "@/components/app/ProjectContext";
import { StatusBadge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  EmptyState,
  ErrorBanner,
  LoadingSkeleton,
} from "@/components/ui/state-panels";
import { SourceChip } from "@/features/evidence/SourceChip";
import { formatConfidence } from "@/lib/format";
import { ForecastSummary } from "./DeliveriesView";

export function EquipmentDetailView() {
  const { equipmentId } = useParams<{ equipmentId: string }>();
  const { workspaceId, project } = useProjectContext();

  const eqQuery = useQuery({
    queryKey: queryKeys.equipment(workspaceId, project.id, equipmentId ?? ""),
    queryFn: () =>
      getAmberApi().getEquipment({
        project_id: project.id,
        equipment_id: equipmentId ?? "",
      }),
    enabled: Boolean(equipmentId),
  });

  if (eqQuery.isLoading) {
    return <LoadingSkeleton rows={3} />;
  }

  if (eqQuery.isError) {
    return (
      <div className="space-y-3">
        <ErrorBanner
          error={eqQuery.error}
          onRetry={() => void eqQuery.refetch()}
        />
        <Link
          to={`/projects/${encodeURIComponent(project.id)}/deliveries`}
          className="inline-flex items-center gap-1.5 text-sm font-medium text-amber"
        >
          <ArrowLeft className="h-4 w-4" aria-hidden="true" />
          Back to Deliveries
        </Link>
      </div>
    );
  }

  const eq = eqQuery.data;
  if (!eq) return null;

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2.5">
          <Cpu className="h-5 w-5 text-amber" aria-hidden="true" />
          <h2 className="text-lg font-semibold text-charcoal">
            <span className="font-mono-num">{eq.id}</span> · {eq.label}
          </h2>
        </div>

        <Link
          to={`/projects/${encodeURIComponent(project.id)}`}
          className="inline-flex items-center gap-1.5 text-xs font-medium text-muted hover:text-charcoal"
        >
          <ArrowLeft className="h-3.5 w-3.5" aria-hidden="true" />
          Back to Overview
        </Link>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Arrival forecast</CardTitle>
        </CardHeader>
        <CardContent>
          <ForecastSummary
            forecast={eq.forecast}
            projectId={project.id}
            timezone={project.timezone}
          />
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Orders</CardTitle>
          </CardHeader>
          <CardContent>
            {eq.order_ids.length === 0 ? (
              <p className="text-xs text-muted">No purchase orders linked.</p>
            ) : (
              <div className="flex flex-wrap gap-2">
                {eq.order_ids.map((ordId) => (
                  <Link
                    key={ordId}
                    to={`/projects/${encodeURIComponent(project.id)}/orders`}
                    className="font-mono-num rounded-control border border-border bg-ivory px-2.5 py-1 text-xs font-medium text-charcoal hover:border-amber-border"
                  >
                    {ordId}
                  </Link>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Open findings</CardTitle>
          </CardHeader>
          <CardContent>
            {eq.finding_ids.length === 0 ? (
              <p className="text-xs text-muted">No open findings.</p>
            ) : (
              <div className="flex flex-wrap gap-2">
                {eq.finding_ids.map((fId) => (
                  <Link
                    key={fId}
                    to={`/projects/${encodeURIComponent(project.id)}/issues/${encodeURIComponent(fId)}`}
                    className="font-mono-num rounded-control border border-amber-border bg-amber-tint px-2.5 py-1 text-xs font-medium text-amber hover:bg-amber hover:text-white transition-colors"
                  >
                    {fId}
                  </Link>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      <div className="space-y-3">
        <h3 className="text-sm font-semibold text-charcoal">
          Confirmed claims & statements
        </h3>
        {eq.claims.length === 0 ? (
          <EmptyState title="No claims recorded for this equipment." />
        ) : (
          <div className="space-y-2.5">
            {eq.claims.map((claim) => (
              <Card key={claim.id}>
                <CardContent className="p-4 space-y-2">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="text-sm font-medium text-charcoal">
                      {claim.subject}
                    </span>
                    <div className="flex items-center gap-2">
                      <StatusBadge
                        tone={
                          claim.qualifier === "confirmed" ||
                          claim.qualifier === "completed"
                            ? "success"
                            : "amber"
                        }
                        icon={
                          claim.qualifier === "confirmed" ? (
                            <CheckCircle2 className="h-3 w-3" />
                          ) : (
                            <Info className="h-3 w-3" />
                          )
                        }
                      >
                        {claim.qualifier}
                      </StatusBadge>
                      <span className="font-mono-num text-xs text-muted">
                        {formatConfidence(claim.confidence)}
                      </span>
                    </div>
                  </div>

                  <p className="font-mono-num text-sm text-charcoal">
                    {claim.value}
                  </p>
                  {claim.condition && (
                    <p className="text-xs text-muted">
                      Condition: {claim.condition}
                    </p>
                  )}

                  <div className="flex flex-wrap gap-1.5 pt-1">
                    {claim.source_ids.map((srcId) => (
                      <SourceChip
                        key={srcId}
                        projectId={project.id}
                        evidenceId={srcId}
                      />
                    ))}
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
