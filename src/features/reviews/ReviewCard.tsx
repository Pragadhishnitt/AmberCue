import { useQueryClient } from "@tanstack/react-query";
import {
  AlertTriangle,
  Check,
  Edit3,
  PauseCircle,
  PlayCircle,
  ShieldAlert,
  User,
  XCircle,
} from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { toast } from "sonner";
import { getAmberApi } from "@/api/client";
import { AmberError } from "@/api/errors";
import { queryKeys } from "@/api/queryKeys";
import type {
  Contact,
  Issue,
  Resolution,
  Review,
  Supplier,
} from "@/api/types";
import { StatusBadge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { ErrorBanner } from "@/components/ui/state-panels";
import { Textarea } from "@/components/ui/textarea";
import { SourceChip } from "@/features/evidence/SourceChip";
import { formatApprovalReason, formatFollowUpStatus } from "@/lib/format";
import { createIdempotencyKey } from "@/lib/idempotency";

interface StaleDiff {
  previousVersion: number;
  previousRevision: number;
  previousPrompt: string;
  previousDraft: string | null;
  currentVersion: number;
  currentRevision: number;
  currentPrompt: string;
  currentDraft: string | null;
}

export function ReviewCard({
  workspaceId,
  projectId,
  review,
  issue,
  suppliers,
}: {
  workspaceId: string;
  projectId: string;
  review: Review;
  issue: Issue | undefined;
  suppliers: Array<Supplier>;
}) {
  const queryClient = useQueryClient();

  const recommendation = issue?.recommendation ?? null;
  const followUp = issue?.follow_up ?? null;

  const [editingDraft, setEditingDraft] = useState(false);
  const [editedDraft, setEditedDraft] = useState(
    recommendation?.draft ?? ""
  );
  const [correcting, setCorrecting] = useState(false);
  const [recordId, setRecordId] = useState(
    issue?.finding.equipment_id ?? issue?.finding.id ?? ""
  );
  const [field, setField] = useState("startup_technician_booking");
  const [value, setValue] = useState("");
  const [reason, setReason] = useState("");

  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<unknown>(null);
  const [staleDiff, setStaleDiff] = useState<StaleDiff | null>(null);
  const lastSubmittedKeyRef = useRef<{
    signature: string;
    key: string;
  } | null>(null);
  const pauseKeyRef = useRef<string | null>(null);

  // Sync draft suggestion only if user hasn't opened custom edit mode
  useEffect(() => {
    if (!editingDraft && recommendation?.draft) {
      setEditedDraft(recommendation.draft);
    }
  }, [editingDraft, recommendation?.draft]);

  const contacts = new Map<string, { contact: Contact; supplierName: string }>();
  for (const sup of suppliers) {
    for (const c of sup.contacts) {
      contacts.set(c.id, { contact: c, supplierName: sup.name });
    }
  }
  const recipient = recommendation?.recipient_id
    ? contacts.get(recommendation.recipient_id)
    : undefined;

  const invalidateProjectReviewState = async () => {
    await Promise.all([
      queryClient.invalidateQueries({
        queryKey: queryKeys.reviews(workspaceId, projectId),
      }),
      queryClient.invalidateQueries({
        queryKey: queryKeys.issue(workspaceId, projectId, review.finding_id),
      }),
      queryClient.invalidateQueries({
        queryKey: queryKeys.overview(workspaceId, projectId),
      }),
      queryClient.invalidateQueries({
        queryKey: queryKeys.messages(workspaceId, projectId),
      }),
      queryClient.invalidateQueries({
        queryKey: queryKeys.projects(workspaceId),
      }),
    ]);
  };

  const submitResolution = async (body: Resolution) => {
    setSubmitError(null);
    setStaleDiff(null);
    setSubmitting(true);

    const sig = JSON.stringify(body);
    if (
      !lastSubmittedKeyRef.current ||
      lastSubmittedKeyRef.current.signature !== sig
    ) {
      lastSubmittedKeyRef.current = {
        signature: sig,
        key: createIdempotencyKey("review-resolve"),
      };
    }
    const idempotencyKey = lastSubmittedKeyRef.current.key;

    try {
      await getAmberApi().resolveReview({
        project_id: projectId,
        review_id: review.id,
        body,
        idempotencyKey,
      });
      lastSubmittedKeyRef.current = null;
      setEditingDraft(false);
      setCorrecting(false);
      await invalidateProjectReviewState();
      toast.success("Review decision submitted");
    } catch (err) {
      if (err instanceof AmberError && err.status === 409) {
        // Preserve unsent edits locally, refetch current review & issue, and show diff
        const prevVersion = review.version;
        const prevRev = review.evidence_revision;
        const prevPrompt = review.prompt;
        const prevDraft = recommendation?.draft ?? null;

        const [freshReviews, freshIssue] = await Promise.all([
          getAmberApi().listReviews({ project_id: projectId }),
          getAmberApi().getIssue({
            project_id: projectId,
            issue_id: review.finding_id,
          }),
        ]);
        const updatedReview = freshReviews.find((r) => r.id === review.id);
        setStaleDiff({
          previousVersion: prevVersion,
          previousRevision: prevRev,
          previousPrompt: prevPrompt,
          previousDraft: prevDraft,
          currentVersion:
            updatedReview?.version ?? err.current_version ?? prevVersion,
          currentRevision:
            updatedReview?.evidence_revision ??
            err.current_evidence_revision ??
            prevRev,
          currentPrompt: updatedReview?.prompt ?? prevPrompt,
          currentDraft: freshIssue.recommendation?.draft ?? prevDraft,
        });
        lastSubmittedKeyRef.current = null;
        await invalidateProjectReviewState();
      }
      setSubmitError(err);
    } finally {
      setSubmitting(false);
    }
  };

  const handlePauseOrResume = async (mode: "pause" | "resume") => {
    if (!followUp) return;
    setSubmitError(null);
    setSubmitting(true);
    if (!pauseKeyRef.current) {
      pauseKeyRef.current = createIdempotencyKey(`fu-${mode}`);
    }
    try {
      if (mode === "pause") {
        await getAmberApi().pauseFollowUp({
          project_id: projectId,
          follow_up_id: followUp.id,
          body: { expected_version: followUp.version },
          idempotencyKey: pauseKeyRef.current,
        });
        toast.success("Follow-up paused");
      } else {
        await getAmberApi().resumeFollowUp({
          project_id: projectId,
          follow_up_id: followUp.id,
          body: { expected_version: followUp.version },
          idempotencyKey: pauseKeyRef.current,
        });
        toast.success("Follow-up resumed");
      }
      pauseKeyRef.current = null;
      await invalidateProjectReviewState();
    } catch (err) {
      setSubmitError(err);
    } finally {
      setSubmitting(false);
    }
  };

  const canApprove = review.allowed_decisions.includes("approve");
  const canEditApprove = review.allowed_decisions.includes("edit_and_approve");
  const canDecline = review.allowed_decisions.includes("decline");
  const canCorrect = review.allowed_decisions.includes("correct");
  const canKeepOpen = review.allowed_decisions.includes("keep_open");

  const isOpen = review.status === "open";
  const isPaused = followUp?.status === "paused";
  const reasonLabel = followUp
    ? formatApprovalReason(followUp.approval_reason)
    : null;

  return (
    <Card>
      <CardHeader>
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2">
              <StatusBadge
                tone={
                  review.status === "open"
                    ? "amber"
                    : review.status === "resolved"
                      ? "success"
                      : "neutral"
                }
                icon={<ShieldAlert className="h-3 w-3" />}
              >
                {review.status}
              </StatusBadge>
              {followUp && (
                <StatusBadge
                  tone={isPaused ? "neutral" : "info"}
                  icon={
                    isPaused ? (
                      <PauseCircle className="h-3 w-3" />
                    ) : (
                      <PlayCircle className="h-3 w-3" />
                    )
                  }
                >
                  Follow-up: {formatFollowUpStatus(followUp.status)}
                </StatusBadge>
              )}
              <span className="font-mono-num text-xs text-muted">
                v{review.version} · rev {review.evidence_revision}
              </span>
            </div>
            <CardTitle className="pt-1">
              {issue?.finding.activity ?? review.finding_id}
            </CardTitle>
          </div>

          {followUp && (followUp.status === "awaiting_approval" || followUp.status === "queued" || isPaused) && (
            <Button
              type="button"
              size="sm"
              variant="secondary"
              disabled={submitting}
              onClick={() =>
                void handlePauseOrResume(isPaused ? "resume" : "pause")
              }
            >
              {isPaused ? (
                <>
                  <PlayCircle className="h-3.5 w-3.5" aria-hidden="true" />
                  Resume follow-up
                </>
              ) : (
                <>
                  <PauseCircle className="h-3.5 w-3.5" aria-hidden="true" />
                  Pause follow-up
                </>
              )}
            </Button>
          )}
        </div>
      </CardHeader>

      <CardContent className="space-y-4 text-sm">
        <p className="text-charcoal">{review.prompt}</p>

        {reasonLabel && (
          <p className="text-xs text-muted">
            Reason for review:{" "}
            <strong className="text-charcoal">{reasonLabel}</strong>
          </p>
        )}

        {recipient && (
          <p className="flex items-center gap-1.5 text-xs text-muted">
            <User className="h-3.5 w-3.5 text-amber" aria-hidden="true" />
            Recipient:{" "}
            <strong className="text-charcoal">
              {recipient.contact.name} ({recipient.supplierName} ·{" "}
              {recipient.contact.channel})
            </strong>
          </p>
        )}

        {recommendation?.draft && (
          <div className="rounded-control border border-amber-border bg-ivory p-3 space-y-1">
            <p className="text-xs font-medium uppercase tracking-wide text-amber">
              Proposed question wording
            </p>
            <p className="text-charcoal">{recommendation.draft}</p>
          </div>
        )}

        {review.source_ids.length > 0 && (
          <div className="flex flex-wrap gap-1.5">
            {review.source_ids.map((srcId) => (
              <SourceChip
                key={srcId}
                projectId={projectId}
                evidenceId={srcId}
              />
            ))}
          </div>
        )}

        {staleDiff && (
          <div
            role="alert"
            className="rounded-control border border-amber-border bg-amber-tint p-3 text-xs space-y-1.5"
          >
            <p className="flex items-center gap-1.5 font-semibold text-amber">
              <AlertTriangle className="h-4 w-4" aria-hidden="true" />
              Review changed while you were editing — new decision required
            </p>
            <p className="font-mono-num text-charcoal">
              Version: v{staleDiff.previousVersion} → v{staleDiff.currentVersion}{" "}
              · Evidence revision: {staleDiff.previousRevision} →{" "}
              {staleDiff.currentRevision}
            </p>
            {staleDiff.previousPrompt !== staleDiff.currentPrompt && (
              <p className="text-charcoal">
                Prompt updated: “{staleDiff.currentPrompt}”
              </p>
            )}
            {staleDiff.previousDraft !== staleDiff.currentDraft && (
              <p className="text-charcoal">
                Proposed wording updated: “{staleDiff.currentDraft ?? "—"}”
              </p>
            )}
            <p className="text-muted">
              Your unsent edits below were preserved locally. Review the change
              and submit again.
            </p>
          </div>
        )}

        {submitError !== null && !staleDiff && (
          <ErrorBanner error={submitError} />
        )}

        {/* Decision controls strictly limited to review.allowed_decisions */}
        {isOpen ? (
          <div className="space-y-3 border-t border-border pt-3">
            {editingDraft && canEditApprove && (
              <div className="space-y-2 rounded-control border border-border bg-ivory p-3">
                <Label htmlFor={`edit-draft-${review.id}`}>
                  Exact revised wording
                </Label>
                <Textarea
                  id={`edit-draft-${review.id}`}
                  value={editedDraft}
                  onChange={(e) => setEditedDraft(e.target.value)}
                />
                <div className="flex justify-end gap-2">
                  <Button
                    type="button"
                    size="sm"
                    variant="secondary"
                    onClick={() => setEditingDraft(false)}
                  >
                    Cancel
                  </Button>
                  <Button
                    type="button"
                    size="sm"
                    disabled={submitting || !editedDraft.trim()}
                    onClick={() =>
                      void submitResolution({
                        decision: "edit_and_approve",
                        expected_version: review.version,
                        evidence_revision: review.evidence_revision,
                        draft: editedDraft.trim(),
                      })
                    }
                  >
                    Submit edited wording
                  </Button>
                </div>
              </div>
            )}

            {correcting && canCorrect && (
              <div className="space-y-3 rounded-control border border-border bg-ivory p-3">
                <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                  <div className="space-y-1">
                    <Label htmlFor={`corr-rec-${review.id}`}>Record ID</Label>
                    <Input
                      id={`corr-rec-${review.id}`}
                      value={recordId}
                      onChange={(e) => setRecordId(e.target.value)}
                    />
                  </div>
                  <div className="space-y-1">
                    <Label htmlFor={`corr-field-${review.id}`}>Field</Label>
                    <Input
                      id={`corr-field-${review.id}`}
                      value={field}
                      onChange={(e) => setField(e.target.value)}
                    />
                  </div>
                  <div className="space-y-1">
                    <Label htmlFor={`corr-val-${review.id}`}>New value</Label>
                    <Input
                      id={`corr-val-${review.id}`}
                      value={value}
                      onChange={(e) => setValue(e.target.value)}
                      placeholder="Corrected value"
                    />
                  </div>
                  <div className="space-y-1">
                    <Label htmlFor={`corr-reason-${review.id}`}>Reason</Label>
                    <Input
                      id={`corr-reason-${review.id}`}
                      value={reason}
                      onChange={(e) => setReason(e.target.value)}
                      placeholder="Why this correction applies"
                    />
                  </div>
                </div>
                <div className="flex justify-end gap-2">
                  <Button
                    type="button"
                    size="sm"
                    variant="secondary"
                    onClick={() => setCorrecting(false)}
                  >
                    Cancel
                  </Button>
                  <Button
                    type="button"
                    size="sm"
                    disabled={
                      submitting ||
                      !recordId.trim() ||
                      !field.trim() ||
                      !reason.trim()
                    }
                    onClick={() =>
                      void submitResolution({
                        decision: "correct",
                        expected_version: review.version,
                        evidence_revision: review.evidence_revision,
                        record_id: recordId.trim(),
                        field: field.trim(),
                        value: value.trim(),
                        reason: reason.trim(),
                      })
                    }
                  >
                    Save correction
                  </Button>
                </div>
              </div>
            )}

            <div className="flex flex-wrap items-center gap-2">
              {canApprove && (
                <Button
                  type="button"
                  size="sm"
                  disabled={submitting}
                  onClick={() =>
                    void submitResolution({
                      decision: "approve",
                      expected_version: review.version,
                      evidence_revision: review.evidence_revision,
                    })
                  }
                >
                  <Check className="h-3.5 w-3.5" aria-hidden="true" />
                  Approve
                </Button>
              )}

              {canEditApprove && !editingDraft && (
                <Button
                  type="button"
                  size="sm"
                  variant="secondary"
                  disabled={submitting}
                  onClick={() => {
                    setCorrecting(false);
                    setEditingDraft(true);
                  }}
                >
                  <Edit3 className="h-3.5 w-3.5" aria-hidden="true" />
                  Edit and approve
                </Button>
              )}

              {canCorrect && !correcting && (
                <Button
                  type="button"
                  size="sm"
                  variant="secondary"
                  disabled={submitting}
                  onClick={() => {
                    setEditingDraft(false);
                    setCorrecting(true);
                  }}
                >
                  Correct
                </Button>
              )}

              {canKeepOpen && (
                <Button
                  type="button"
                  size="sm"
                  variant="secondary"
                  disabled={submitting}
                  onClick={() =>
                    void submitResolution({
                      decision: "keep_open",
                      expected_version: review.version,
                      evidence_revision: review.evidence_revision,
                    })
                  }
                >
                  Keep open
                </Button>
              )}

              {canDecline && (
                <Button
                  type="button"
                  size="sm"
                  variant="outline"
                  disabled={submitting}
                  onClick={() =>
                    void submitResolution({
                      decision: "decline",
                      expected_version: review.version,
                      evidence_revision: review.evidence_revision,
                    })
                  }
                >
                  <XCircle className="h-3.5 w-3.5" aria-hidden="true" />
                  Decline
                </Button>
              )}
            </div>
          </div>
        ) : (
          <p className="border-t border-border pt-2 text-xs text-muted">
            Resolution:{" "}
            <strong className="font-mono-num text-charcoal">
              {review.resolution ?? review.status}
            </strong>
          </p>
        )}
      </CardContent>
    </Card>
  );
}
