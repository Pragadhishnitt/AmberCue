import { useQuery } from "@tanstack/react-query";
import { Mail, Phone, Users } from "lucide-react";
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

export function SuppliersView() {
  const { workspaceId, project } = useProjectContext();

  const suppliersQuery = useQuery({
    queryKey: queryKeys.suppliers(workspaceId, project.id),
    queryFn: () => getAmberApi().listSuppliers({ project_id: project.id }),
  });

  if (suppliersQuery.isLoading) {
    return <LoadingSkeleton rows={2} />;
  }

  if (suppliersQuery.isError) {
    return (
      <ErrorBanner
        error={suppliersQuery.error}
        onRetry={() => void suppliersQuery.refetch()}
      />
    );
  }

  const suppliers = suppliersQuery.data ?? [];

  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-base font-semibold text-ivory">Suppliers</h2>
        <p className="text-sm text-ivory/70">
          Authorized vendor contacts and communication channels cited from
          project orders.
        </p>
      </div>

      {suppliers.length === 0 ? (
        <EmptyState title="No suppliers confirmed for this project yet." />
      ) : (
        <div className="space-y-3">
          {suppliers.map((sup) => (
            <Card key={sup.id}>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Users className="h-4 w-4 text-amber" aria-hidden="true" />
                  {sup.name}
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {sup.contacts.length === 0 ? (
                  <p className="text-xs text-muted">
                    No named contacts extracted yet.
                  </p>
                ) : (
                  <div className="divide-y divide-border rounded-control border border-border bg-ivory">
                    {sup.contacts.map((c) => (
                      <div
                        key={c.id}
                        className="flex flex-wrap items-center justify-between gap-2 px-3 py-2 text-sm"
                      >
                        <div>
                          <p className="font-medium text-charcoal">{c.name}</p>
                          <p className="text-xs text-muted">{c.role}</p>
                        </div>
                        <StatusBadge
                          tone="neutral"
                          icon={
                            c.channel === "phone" ? (
                              <Phone className="h-3 w-3" />
                            ) : (
                              <Mail className="h-3 w-3" />
                            )
                          }
                        >
                          {c.channel}
                        </StatusBadge>
                      </div>
                    ))}
                  </div>
                )}

                {sup.source_ids.length > 0 && (
                  <div className="flex flex-wrap gap-1.5 pt-1">
                    {sup.source_ids.map((srcId) => (
                      <SourceChip
                        key={srcId}
                        projectId={project.id}
                        evidenceId={srcId}
                      />
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
