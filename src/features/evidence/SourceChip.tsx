import { FileText } from "lucide-react";
import { useEvidenceDrawer } from "./EvidenceContext";
import type { SourceRef } from "@/api/types";

export function SourceChip({
  projectId,
  evidenceId,
  inlineSource,
  label,
}: {
  projectId: string;
  evidenceId: string;
  inlineSource?: SourceRef;
  label?: string;
}) {
  const { openEvidence } = useEvidenceDrawer();

  return (
    <button
      type="button"
      onClick={() => openEvidence(projectId, evidenceId, inlineSource)}
      className="inline-flex items-center gap-1 rounded-control border border-border bg-surface-subtle px-2 py-0.5 text-xs font-mono-num text-charcoal transition-colors hover:border-amber-border hover:bg-amber-tint hover:text-amber"
    >
      <FileText className="h-3 w-3 shrink-0 text-amber" aria-hidden="true" />
      <span>{label ?? evidenceId}</span>
    </button>
  );
}
