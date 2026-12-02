import { useQuery } from "@tanstack/react-query";
import { ArrowRight, Package } from "lucide-react";
import { Link } from "react-router-dom";
import { getAmberApi } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import { useProjectContext } from "@/components/app/ProjectContext";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  EmptyState,
  ErrorBanner,
  LoadingSkeleton,
} from "@/components/ui/state-panels";
import { SourceChip } from "@/features/evidence/SourceChip";

export function OrdersView() {
  const { workspaceId, project, suppliers } = useProjectContext();

  const ordersQuery = useQuery({
    queryKey: queryKeys.orders(workspaceId, project.id),
    queryFn: () => getAmberApi().listOrders({ project_id: project.id }),
  });

  if (ordersQuery.isLoading) {
    return <LoadingSkeleton rows={2} />;
  }

  if (ordersQuery.isError) {
    return (
      <ErrorBanner
        error={ordersQuery.error}
        onRetry={() => void ordersQuery.refetch()}
      />
    );
  }

  const orders = ordersQuery.data ?? [];
  const supplierNameMap = new Map(suppliers.map((s) => [s.id, s.name]));

  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-base font-semibold text-charcoal">
          Purchase orders
        </h2>
        <p className="text-sm text-muted">
          Confirmed purchase orders linked to equipment tags and supplier
          evidence.
        </p>
      </div>

      {orders.length === 0 ? (
        <EmptyState title="No purchase orders recorded for this project yet." />
      ) : (
        <div className="space-y-3">
          {orders.map((order) => (
            <Card key={order.id}>
              <CardHeader>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <CardTitle className="flex items-center gap-2 font-mono-num">
                    <Package
                      className="h-4 w-4 text-amber"
                      aria-hidden="true"
                    />
                    {order.id}
                  </CardTitle>
                  <span className="text-sm text-muted">
                    Supplier:{" "}
                    <strong className="font-medium text-charcoal">
                      {order.supplier_id
                        ? (supplierNameMap.get(order.supplier_id) ??
                          order.supplier_id)
                        : "Unassigned"}
                    </strong>
                  </span>
                </div>
              </CardHeader>

              <CardContent className="space-y-3">
                <div className="space-y-1.5">
                  <p className="text-xs font-medium uppercase tracking-wider text-muted">
                    Equipment covered
                  </p>
                  <div className="flex flex-wrap gap-2">
                    {order.equipment_ids.map((eqId) => (
                      <Link
                        key={eqId}
                        to={`/projects/${encodeURIComponent(project.id)}/equipment/${encodeURIComponent(eqId)}`}
                        className="inline-flex items-center gap-1.5 rounded-control border border-border bg-ivory px-3 py-1.5 text-xs font-mono-num font-medium text-charcoal hover:border-amber-border hover:bg-amber-tint hover:text-amber"
                      >
                        {eqId}
                        <ArrowRight className="h-3 w-3" aria-hidden="true" />
                      </Link>
                    ))}
                  </div>
                </div>

                {order.source_ids.length > 0 && (
                  <div className="flex flex-wrap gap-1.5 border-t border-border pt-3">
                    {order.source_ids.map((srcId) => (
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
