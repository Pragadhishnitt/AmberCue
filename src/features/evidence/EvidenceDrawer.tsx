import { useQuery } from "@tanstack/react-query";
import { FileSpreadsheet, FileText, MessageSquare, UserCheck } from "lucide-react";
import { getAmberApi } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import type { SourceRef } from "@/api/types";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { ErrorBanner, LoadingSkeleton } from "@/components/ui/state-panels";
import { useSession } from "@/features/auth/SessionContext";
import { formatDateTime } from "@/lib/format";
import { CsvTableViewer } from "./CsvTableViewer";
import { useEvidenceDrawer } from "./EvidenceContext";
import { PdfPageViewer } from "./PdfPageViewer";

function LocatorContent({
  projectId,
  source,
  timezone,
}: {
  projectId: string;
  source: SourceRef;
  timezone?: string;
}) {
  const { session } = useSession();
  const workspaceId = session?.workspace_id ?? "default";
  const locator = source.locator;

  const docId =
    locator.kind === "pdf" || locator.kind === "csv"
      ? locator.document_id
      : null;

  const docQuery = useQuery({
    queryKey: [
      ...queryKeys.projectPrefix(workspaceId, projectId),
      "document",
      docId,
    ],
    queryFn: () =>
      getAmberApi().getDocument({
        project_id: projectId,
        document_id: docId ?? "",
      }),
    enabled: Boolean(docId),
  });

  if (locator.kind === "message") {
    return (
      <div className="space-y-3">
        <div className="flex items-center gap-2 text-xs text-muted">
          <MessageSquare className="h-4 w-4 text-amber" aria-hidden="true" />
          <span>
            Message <span className="font-mono-num">{locator.message_id}</span>
          </span>
        </div>
        <blockquote className="rounded-control border border-amber-border bg-amber-tint p-4 text-sm text-charcoal leading-relaxed">
          “{locator.excerpt}”
        </blockquote>
      </div>
    );
  }

  if (locator.kind === "manual") {
    return (
      <div className="space-y-3">
        <div className="flex items-center gap-2 text-xs text-muted">
          <UserCheck className="h-4 w-4 text-amber" aria-hidden="true" />
          <span>Manual correction</span>
        </div>
        <div className="rounded-control border border-border bg-ivory p-4 space-y-2 text-sm">
          <p>
            <span className="text-muted">Recorded by:</span>{" "}
            <span className="font-mono-num font-medium">{locator.user_id}</span>
          </p>
          <p>
            <span className="text-muted">At:</span>{" "}
            <span className="font-mono-num">
              {formatDateTime(locator.at, timezone)}
            </span>
          </p>
          <div className="border-t border-border pt-2">
            <p className="text-xs font-medium uppercase tracking-wide text-muted">
              Note
            </p>
            <p className="mt-1 text-charcoal">{locator.note}</p>
          </div>
        </div>
      </div>
    );
  }

  if (docQuery.isLoading) {
    return <LoadingSkeleton rows={2} />;
  }

  if (docQuery.isError || !docQuery.data) {
    return (
      <div className="space-y-3">
        <div className="rounded-control border border-amber-border bg-amber-tint p-3">
          <p className="text-xs font-medium uppercase tracking-wide text-amber">
            Cited excerpt
          </p>
          <p className="mt-1 text-sm text-charcoal">{locator.excerpt}</p>
        </div>
        {docQuery.error !== null && (
          <ErrorBanner
            error={docQuery.error}
            onRetry={() => void docQuery.refetch()}
          />
        )}
      </div>
    );
  }

  if (locator.kind === "pdf") {
    return (
      <div className="space-y-3">
        <div className="flex items-center gap-2 text-xs text-muted">
          <FileText className="h-4 w-4 text-amber" aria-hidden="true" />
          <span>
            PDF <span className="font-mono-num">{locator.document_id}</span> ·
            Page <span className="font-mono-num">{locator.page}</span>
          </span>
        </div>
        <PdfPageViewer
          blob={docQuery.data}
          page={locator.page}
          excerpt={locator.excerpt}
        />
      </div>
    );
  }

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-2 text-xs text-muted">
        <FileSpreadsheet className="h-4 w-4 text-amber" aria-hidden="true" />
        <span>
          CSV <span className="font-mono-num">{locator.document_id}</span> · Row{" "}
          <span className="font-mono-num">{locator.row}</span>
        </span>
      </div>
      <CsvTableViewer
        blob={docQuery.data}
        row={locator.row}
        column={locator.column}
        excerpt={locator.excerpt}
      />
    </div>
  );
}

export function EvidenceDrawer({ timezone }: { timezone?: string }) {
  const { active, closeEvidence } = useEvidenceDrawer();
  const { session } = useSession();
  const workspaceId = session?.workspace_id ?? "default";

  const evidenceQuery = useQuery({
    queryKey: active
      ? queryKeys.evidence(workspaceId, active.projectId, active.evidenceId)
      : ["evidence", "idle"],
    queryFn: () =>
      getAmberApi().getEvidence({
        project_id: active?.projectId ?? "",
        evidence_id: active?.evidenceId ?? "",
      }),
    enabled: Boolean(active && !active.inlineSource),
    initialData: active?.inlineSource,
  });

  const source = active?.inlineSource ?? evidenceQuery.data;

  return (
    <Dialog
      open={Boolean(active)}
      onOpenChange={(open) => {
        if (!open) closeEvidence();
      }}
    >
      <DialogContent side="right">
        <DialogHeader className="border-b border-border p-5">
          <DialogTitle>
            Evidence{" "}
            {active ? (
              <span className="font-mono-num text-base font-medium text-amber">
                {active.evidenceId}
              </span>
            ) : null}
          </DialogTitle>
          <DialogDescription>
            Source locator and verbatim excerpt within the active project.
          </DialogDescription>
        </DialogHeader>

        <div className="flex-1 overflow-y-auto p-5">
          {!active ? null : evidenceQuery.isLoading && !source ? (
            <LoadingSkeleton rows={2} />
          ) : evidenceQuery.isError && !source ? (
            <ErrorBanner
              error={evidenceQuery.error}
              onRetry={() => void evidenceQuery.refetch()}
            />
          ) : source ? (
            <LocatorContent
              projectId={active.projectId}
              source={source}
              timezone={timezone}
            />
          ) : null}
        </div>
      </DialogContent>
    </Dialog>
  );
}
