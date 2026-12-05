import { useQuery } from "@tanstack/react-query";
import {
  AlertCircle,
  ArrowRight,
  CheckCircle2,
  Clock,
  HelpCircle,
} from "lucide-react";
import { Link } from "react-router-dom";
import { getAmberApi } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import type { Forecast } from "@/api/types";
import { useProjectContext } from "@/components/app/ProjectContext";
import { StatusBadge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  EmptyState,
  ErrorBanner,
  LoadingSkeleton,
} from "@/components/ui/state-panels";
import { SourceChip } from "@/features/evidence/SourceChip";
import { formatConfidence, formatDateTime } from "@/lib/format";

export function ForecastSummary({
  forecast,
  projectId,
  timezone,
}: {
  forecast: Forecast | null;
  projectId: string;
  timezone: string;
}) {
  if (!forecast || forecast.status === "insufficient_evidence") {
    return (
      <div className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <StatusBadge
            tone="amber"
            icon={<HelpCircle className="h-3.5 w-3.5" />}
          >
            Arrival unknown
          </StatusBadge>
          {forecast && (
            <span className="font-mono-num text-xs text-muted">
              Support: {formatConfidence(forecast.confidence)} · Rev{" "}
              {forecast.evidence_revision}
            </span>
          )}
        </div>

        {forecast && forecast.missing_inputs.length > 0 ? (
          <div className="rounded-control border border-border bg-ivory p-3 text-xs space-y-1">
            <p className="font-medium text-charcoal">Missing inputs</p>
            <ul className="list-disc pl-4 text-muted space-y-0.5">
              {forecast.missing_inputs.map((m, idx) => (
                <li key={idx}>{m}</li>
              ))}
            </ul>
          </div>
        ) : (
          <p className="text-xs text-muted">
            Missing confirmed dispatch or transit evidence.
          </p>
        )}

        {forecast && forecast.source_ids.length > 0 && (
          <div className="flex flex-wrap gap-1.5">
            {forecast.source_ids.map((srcId) => (
              <SourceChip
                key={srcId}
                projectId={projectId}
                evidenceId={srcId}
              />
            ))}
          </div>
        )}
      </div>
    );
  }

  const isDelivered = forecast.status === "delivered";

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <StatusBadge
          tone={isDelivered ? "success" : "info"}
          icon={
            isDelivered ? (
              <CheckCircle2 className="h-3.5 w-3.5" />
            ) : (
              <Clock className="h-3.5 w-3.5" />
            )
          }
        >
          {isDelivered ? "Delivered on site" : "Estimated arrival window"}
        </StatusBadge>

        <span className="font-mono-num text-xs text-muted">
          Support: {formatConfidence(forecast.confidence)} · Rev{" "}
          {forecast.evidence_revision}
        </span>
      </div>

      <div className="rounded-control border border-border bg-ivory p-3 text-xs space-y-1">
        {forecast.earliest && forecast.latest ? (
          <p className="font-mono-num text-sm font-medium text-charcoal">
            {formatDateTime(forecast.earliest, timezone)} —{" "}
            {formatDateTime(forecast.latest, timezone)}
          </p>
        ) : (
          <p className="text-charcoal">
            Receipt confirmed; exact timestamp not stated.
          </p>
        )}

        {forecast.assumptions.length > 0 && (
          <ul className="list-disc pl-4 text-muted space-y-0.5 pt-1">
            {forecast.assumptions.map((a, idx) => (
              <li key={idx}>{a}</li>
            ))}
          </ul>
        )}
      </div>

      {forecast.review_reason && (
        <StatusBadge tone="danger" icon={<AlertCircle className="h-3 w-3" />}>
          {forecast.review_reason}
        </StatusBadge>
      )}

      {forecast.source_ids.length > 0 && (
        <div className="flex flex-wrap gap-1.5">
          {forecast.source_ids.map((srcId) => (
            <SourceChip
              key={srcId}
              projectId={projectId}
              evidenceId={srcId}
            />
          ))}
        </div>
      )}
    </div>
  );
}

export function DeliveriesView() {
  const { workspaceId, project } = useProjectContext();

  const deliveriesQuery = useQuery({
    queryKey: queryKeys.deliveries(workspaceId, project.id),
    queryFn: () => getAmberApi().listDeliveries({ project_id: project.id }),
  });

  if (deliveriesQuery.isLoading) {
    return <LoadingSkeleton rows={2} />;
  }

  if (deliveriesQuery.isError) {
    return (
      <ErrorBanner
        error={deliveriesQuery.error}
        onRetry={() => void deliveriesQuery.refetch()}
      />
    );
  }

  const deliveries = deliveriesQuery.data ?? [];

  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-base font-semibold text-ivory">
          Delivery forecasts
        </h2>
        <p className="text-sm text-ivory/70">
          Evidence-backed arrival estimates. Unsupported delivery dates appear
          as Arrival unknown.
        </p>
      </div>

      {deliveries.length === 0 ? (
        <EmptyState title="No delivery forecasts available yet." />
      ) : (
        <div className="space-y-3">
          {deliveries.map((fc) => (
            <Card key={fc.equipment_id}>
              <CardHeader>
                <div className="flex items-center justify-between gap-2">
                  <CardTitle className="font-mono-num">
                    {fc.equipment_id}
                  </CardTitle>
                  <Link
                    to={`/projects/${encodeURIComponent(project.id)}/equipment/${encodeURIComponent(fc.equipment_id)}`}
                    className="inline-flex items-center gap-1 text-xs font-medium text-amber hover:text-amber-hover"
                  >
                    Equipment details
                    <ArrowRight className="h-3 w-3" aria-hidden="true" />
                  </Link>
                </div>
              </CardHeader>
              <CardContent>
                <ForecastSummary
                  forecast={fc}
                  projectId={project.id}
                  timezone={project.timezone}
                />
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
