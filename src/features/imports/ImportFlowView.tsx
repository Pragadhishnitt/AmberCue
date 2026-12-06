import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  AlertTriangle,
  CheckCircle2,
  Download,
  FileSpreadsheet,
  FileText,
  FileUp,
  Plus,
  Save,
  Trash2,
} from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { toast } from "sonner";
import { getAmberApi } from "@/api/client";
import { AmberError } from "@/api/errors";
import { queryKeys } from "@/api/queryKeys";
import type {
  ApiError,
  DraftRecord,
  ImportDraft,
  Mapping,
  SourceRef,
} from "@/api/types";
import { useProjectContext } from "@/components/app/ProjectContext";
import { StatusBadge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  EmptyState,
  ErrorBanner,
  LoadingSkeleton,
} from "@/components/ui/state-panels";
import { SourceChip } from "@/features/evidence/SourceChip";
import { createIdempotencyKey } from "@/lib/idempotency";

const RECORD_GROUPS: Array<{
  title: string;
  kinds: Array<DraftRecord["kind"]>;
}> = [
  { title: "Equipment", kinds: ["equipment"] },
  { title: "Orders", kinds: ["order"] },
  { title: "Suppliers & contacts", kinds: ["supplier", "contact"] },
  { title: "Responsibilities", kinds: ["responsibility"] },
  { title: "Activities & deadlines", kinds: ["activity", "deadline"] },
  {
    title: "Commitments, milestones & confirmations",
    kinds: ["commitment", "milestone", "dependency", "confirmation"],
  },
];

// Field names the importer understands for a schedule column. Any other text is
// kept as the manager's own name for the column.
const MAPPING_FIELDS = [
  "equipment_id",
  "activity",
  "starts_at",
  "decision_deadline",
  "responsible_party",
  "installer",
  "supplier",
  "order_id",
  "description",
  "quantity",
  "notes",
];
const MAPPING_FIELDS_LIST_ID = "import-mapping-fields";

const SAMPLE_PDF = "/sample-docs/beta-order-and-update.pdf";
const SAMPLE_CSV = "/sample-docs/beta-site-schedule.csv";

const SAMPLE_PDF_PAGES = [
  {
    page: "Page 1 · purchase order",
    lines: [
      "Purchase order PO-B204",
      "PO-B204 covers one air handling unit AHU-07.",
      "Supplier: Ventra Air Systems.",
      "Supplier contact for AHU-07: Leena Rao, by email.",
      "Eastline Mechanical will install AHU-07.",
    ],
  },
  {
    page: "Page 2 · supplier update",
    lines: [
      "Subject: AHU-07 / dispatch update",
      "Targeting factory dispatch on 9 December, pending the fan test.",
    ],
  },
];

const SAMPLE_CSV_ROWS = [
  ["Plant tag", "Site task", "Starts (IST)", "Gate (IST)"],
  [
    "AHU-07",
    "Roof lift",
    "2026-12-12T09:00:00+05:30",
    "2026-12-10T12:00:00+05:30",
  ],
  ["AHU-07", "Startup test", "2026-12-16T10:00:00+05:30", ""],
];

function UploadSamples() {
  return (
    <div className="space-y-2">
      <p className="text-xs font-medium text-charcoal">
        What to include
      </p>
      <div className="grid gap-3 lg:grid-cols-2">
        <div className="space-y-2 rounded-control border border-border bg-ivory p-3">
          <div className="flex items-center gap-2 text-xs font-medium text-charcoal">
            <FileText className="h-3.5 w-3.5 text-amber" aria-hidden="true" />
            Text PDF · order and updates
          </div>
          <p className="text-xs text-muted">
            A text-based purchase order naming the unit, supplier, contact, and
            installer, plus any dated supplier note on a later page.
          </p>
          {SAMPLE_PDF_PAGES.map((page) => (
            <div key={page.page} className="space-y-1">
              <p className="text-[11px] font-medium uppercase tracking-wide text-muted">
                {page.page}
              </p>
              <pre className="overflow-x-auto whitespace-pre-wrap font-mono-num text-[11px] leading-relaxed text-charcoal">
                {page.lines.join("\n")}
              </pre>
            </div>
          ))}
          <a
            href={SAMPLE_PDF}
            download="beta-order-and-update.pdf"
            className="inline-flex items-center gap-1.5 text-xs font-medium text-amber hover:text-amber-hover"
          >
            <Download className="h-3.5 w-3.5" aria-hidden="true" />
            Download sample PDF
          </a>
        </div>

        <div className="space-y-2 rounded-control border border-border bg-ivory p-3">
          <div className="flex items-center gap-2 text-xs font-medium text-charcoal">
            <FileSpreadsheet
              className="h-3.5 w-3.5 text-amber"
              aria-hidden="true"
            />
            CSV · site schedule
          </div>
          <p className="text-xs text-muted">
            A header row, then one activity per row. Times use an offset, and a
            blank cell is fine.
          </p>
          <div className="overflow-x-auto rounded-control border border-border">
            <table className="w-full border-collapse text-left font-mono-num text-[11px]">
              <thead>
                <tr className="bg-surface-subtle text-charcoal">
                  {SAMPLE_CSV_ROWS[0]?.map((cell) => (
                    <th key={cell} className="px-2 py-1.5 font-medium">
                      {cell}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {SAMPLE_CSV_ROWS.slice(1).map((row, index) => (
                  <tr key={index} className="border-t border-border">
                    {row.map((cell, cellIndex) => (
                      <td
                        key={cellIndex}
                        className="px-2 py-1.5 text-charcoal"
                      >
                        {cell || "—"}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <a
            href={SAMPLE_CSV}
            download="beta-site-schedule.csv"
            className="inline-flex items-center gap-1.5 text-xs font-medium text-amber hover:text-amber-hover"
          >
            <Download className="h-3.5 w-3.5" aria-hidden="true" />
            Download sample CSV
          </a>
        </div>
      </div>
    </div>
  );
}

// A failed run reports its error in the run body, not as an HTTP error.
function runFailure(error: ApiError): AmberError {
  return new AmberError(error.retryable ? 503 : 422, error);
}

export function ImportFlowView() {
  const { importId } = useParams<{ importId?: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { workspaceId, project } = useProjectContext();

  const [selectedFiles, setSelectedFiles] = useState<Array<File>>([]);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState<unknown>(null);
  const [trackingRunId, setTrackingRunId] = useState<string | null>(null);
  const [pendingImportId, setPendingImportId] = useState<string | null>(null);
  const uploadKeyRef = useRef<string | null>(null);

  // Editable draft buffers
  const [records, setRecords] = useState<Array<DraftRecord>>([]);
  const [mappings, setMappings] = useState<Array<Mapping>>([]);
  const [openQuestions, setOpenQuestions] = useState<Array<string>>([]);
  const [newQuestion, setNewQuestion] = useState("");
  const [draftVersion, setDraftVersion] = useState<number>(1);
  const [savingDraft, setSavingDraft] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const [draftError, setDraftError] = useState<unknown>(null);
  const confirmKeyRef = useRef<string | null>(null);

  const draftQuery = useQuery({
    queryKey: queryKeys.importDraft(workspaceId, project.id, importId ?? ""),
    queryFn: () =>
      getAmberApi().getImport({
        project_id: project.id,
        import_id: importId ?? "",
      }),
    enabled: Boolean(importId),
  });

  useEffect(() => {
    const d: ImportDraft | undefined = draftQuery.data;
    if (!d) return;
    setRecords(d.records);
    setMappings(d.mappings);
    setOpenQuestions(d.open_questions);
    setDraftVersion(d.version);
  }, [draftQuery.data]);

  // Poll run status while an upload import is processing
  useEffect(() => {
    if (!trackingRunId || !pendingImportId) return;
    let active = true;

    const timer = setInterval(() => {
      void getAmberApi()
        .getRun({ project_id: project.id, run_id: trackingRunId })
        .then((run) => {
          if (!active) return;
          if (run.status === "succeeded") {
            clearInterval(timer);
            const impId = pendingImportId;
            setTrackingRunId(null);
            setPendingImportId(null);
            navigate(
              `/projects/${encodeURIComponent(project.id)}/import/${encodeURIComponent(impId)}`
            );
          } else if (run.status === "failed") {
            clearInterval(timer);
            setTrackingRunId(null);
            setPendingImportId(null);
            if (run.error) setUploadError(runFailure(run.error));
          }
        })
        .catch(() => {
          // Keep polling until run resolves
        });
    }, 150);

    return () => {
      active = false;
      clearInterval(timer);
    };
  }, [navigate, pendingImportId, project.id, trackingRunId]);

  const handleUpload = async () => {
    if (selectedFiles.length === 0) return;
    setUploadError(null);
    setUploading(true);
    if (!uploadKeyRef.current) {
      uploadKeyRef.current = createIdempotencyKey("upload");
    }
    try {
      const accepted = await getAmberApi().uploadImport({
        project_id: project.id,
        body: { files: selectedFiles },
        idempotencyKey: uploadKeyRef.current,
      });
      uploadKeyRef.current = null;
      setSelectedFiles([]);
      setPendingImportId(accepted.import_id);
      setTrackingRunId(accepted.run_id);
      toast.success("Files uploaded — preparing draft");
    } catch (err) {
      setUploadError(err);
    } finally {
      setUploading(false);
    }
  };

  const savedDraft = draftQuery.data;
  const hasUnsavedEdits =
    savedDraft !== undefined &&
    savedDraft.status === "draft_ready" &&
    (JSON.stringify(records) !== JSON.stringify(savedDraft.records) ||
      JSON.stringify(mappings) !== JSON.stringify(savedDraft.mappings) ||
      JSON.stringify(openQuestions) !==
        JSON.stringify(savedDraft.open_questions));

  const handleSaveDraft = async (): Promise<number | null> => {
    if (!importId) return null;
    setDraftError(null);
    setSavingDraft(true);
    try {
      const updated = await getAmberApi().editDraft({
        project_id: project.id,
        import_id: importId,
        body: {
          expected_version: draftVersion,
          records,
          mappings,
          open_questions: openQuestions,
        },
      });
      setDraftVersion(updated.version);
      confirmKeyRef.current = null;
      await queryClient.invalidateQueries({
        queryKey: queryKeys.importDraft(workspaceId, project.id, importId),
      });
      toast.success(`Draft saved (v${updated.version})`);
      return updated.version;
    } catch (err) {
      setDraftError(err);
      return null;
    } finally {
      setSavingDraft(false);
    }
  };

  const handleConfirm = async () => {
    if (!importId) return;
    setDraftError(null);
    setConfirming(true);
    try {
      // Edits still on screen are part of what the manager is confirming, and a
      // confirmed import can no longer be edited: save them first.
      let version = draftVersion;
      if (hasUnsavedEdits) {
        const savedVersion = await handleSaveDraft();
        if (savedVersion === null) return;
        version = savedVersion;
      }
      if (!confirmKeyRef.current) {
        confirmKeyRef.current = createIdempotencyKey("confirm");
      }
      const accepted = await getAmberApi().confirmImport({
        project_id: project.id,
        import_id: importId,
        body: { expected_version: version },
        idempotencyKey: confirmKeyRef.current,
      });
      confirmKeyRef.current = null;
      // Wait for confirm run if still running
      const run = await getAmberApi().getRun({
        project_id: project.id,
        run_id: accepted.run_id,
      });
      if (run.status === "failed" && run.error) {
        setDraftError(runFailure(run.error));
        return;
      }
      await queryClient.invalidateQueries({
        queryKey: queryKeys.projectPrefix(workspaceId, project.id),
      });
      await queryClient.invalidateQueries({
        queryKey: queryKeys.projects(workspaceId),
      });
      toast.success("Project records confirmed and published");
      navigate(`/projects/${encodeURIComponent(project.id)}`);
    } catch (err) {
      setDraftError(err);
    } finally {
      setConfirming(false);
    }
  };

  const handleAddRecord = (kind: DraftRecord["kind"]) => {
    const id = createIdempotencyKey("draft-rec");
    setRecords((prev) => [
      ...prev,
      {
        id,
        kind,
        subject: "",
        relation: "",
        value: "",
        target_id: null,
        source_ids: [],
        review_reason: null,
      },
    ]);
  };

  // Upload screen when no importId is active
  if (!importId) {
    return (
      <div className="space-y-6">
        <div>
          <h2 className="text-base font-semibold text-ivory">
            Upload project documents
          </h2>
          <p className="text-sm text-ivory/70">
            Select 1 to 10 text-based PDFs or CSV schedules (up to 20 MiB
            total). Amber prepares an editable draft before publishing.
          </p>
        </div>

        {uploadError !== null && (
          <ErrorBanner
            error={uploadError}
            onRetry={() => void handleUpload()}
          />
        )}

        <Card>
          <CardHeader>
            <CardTitle>Document upload</CardTitle>
            <CardDescription>
              Files are uploaded as multipart form data and preserved with
              page/row citations.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="import-files">PDF or CSV files</Label>
              <Input
                id="import-files"
                type="file"
                multiple
                accept=".pdf,.csv,application/pdf,text/csv"
                onChange={(e) => {
                  const list = e.target.files ? Array.from(e.target.files) : [];
                  setSelectedFiles(list);
                  uploadKeyRef.current = null;
                }}
              />
            </div>

            {selectedFiles.length > 0 && (
              <ul className="rounded-control border border-border bg-ivory p-3 text-xs space-y-1">
                {selectedFiles.map((f, idx) => (
                  <li key={`${f.name}-${idx}`} className="font-mono-num">
                    {f.name} ({Math.max(1, Math.round(f.size / 1024))} KiB)
                  </li>
                ))}
              </ul>
            )}

            <UploadSamples />

            {trackingRunId && (
              <p role="status" className="text-xs font-medium text-amber">
                Run in progress: extracting records and source citations...
              </p>
            )}

            <Button
              type="button"
              disabled={
                uploading ||
                Boolean(trackingRunId) ||
                selectedFiles.length === 0
              }
              onClick={() => void handleUpload()}
            >
              <FileUp className="h-4 w-4" aria-hidden="true" />
              {uploading || trackingRunId
                ? "Processing upload..."
                : "Upload and extract draft"}
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  if (draftQuery.isLoading) {
    return <LoadingSkeleton rows={4} />;
  }

  if (draftQuery.isError) {
    return (
      <ErrorBanner
        error={draftQuery.error}
        onRetry={() => void draftQuery.refetch()}
      />
    );
  }

  const draft = draftQuery.data;
  if (!draft) return null;

  const sourceMap = new Map<string, SourceRef>(
    draft.sources.map((s) => [s.id, s])
  );
  const unmappedCount = mappings.filter((m) => m.field === null).length;
  const flaggedCount = records.filter((r) => r.review_reason !== null).length;
  const isConfirmed = draft.status === "confirmed";

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-base font-semibold text-ivory">
            Review import draft{" "}
            <span className="font-mono-num text-amber">{draft.id}</span>
          </h2>
          <p className="text-xs font-mono-num text-ivory/70">
            Status: {draft.status} · Version v{draftVersion} ·{" "}
            {draft.documents.map((d) => d.filename).join(", ")}
          </p>
        </div>

        {!isConfirmed && (
          <div className="flex flex-wrap items-center gap-2">
            <Button
              type="button"
              variant="secondary"
              disabled={savingDraft || confirming}
              onClick={() => void handleSaveDraft()}
            >
              <Save className="h-4 w-4" aria-hidden="true" />
              {savingDraft ? "Saving..." : `Save draft (v${draftVersion})`}
            </Button>
            <Button
              type="button"
              disabled={savingDraft || confirming}
              onClick={() => void handleConfirm()}
            >
              <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
              {confirming
                ? "Confirming..."
                : hasUnsavedEdits
                  ? "Save and confirm"
                  : `Confirm v${draftVersion}`}
            </Button>
          </div>
        )}
      </div>

      {draftError !== null && (
        <ErrorBanner
          error={draftError}
          onRetry={() => void draftQuery.refetch()}
        />
      )}

      {(unmappedCount > 0 || flaggedCount > 0) && (
        <div className="rounded-control border border-amber-border bg-amber-tint p-3 text-xs text-ivory flex items-start gap-2">
          <AlertTriangle
            className="h-4 w-4 text-amber shrink-0 mt-0.5"
            aria-hidden="true"
          />
          <div>
            <p className="font-semibold">
              {unmappedCount} unmapped column(s) · {flaggedCount} record(s)
              flagged for review
            </p>
            <p className="text-ivory/70">
              Review mappings and flagged values below, save your edits, then
              confirm the latest saved version.
            </p>
          </div>
        </div>
      )}

      {/* Column mappings */}
      <Card>
        <CardHeader>
          <CardTitle>CSV column mappings</CardTitle>
          <CardDescription>
            Map unknown columns (such as Gate) or leave unresolved.
          </CardDescription>
        </CardHeader>
        <CardContent>
          {mappings.length === 0 ? (
            <EmptyState title="No CSV column mappings in this draft." />
          ) : (
            <div className="space-y-2">
              <datalist id={MAPPING_FIELDS_LIST_ID}>
                {MAPPING_FIELDS.map((name) => (
                  <option key={name} value={name} />
                ))}
              </datalist>
              {mappings.map((m, idx) => (
                <div
                  key={`${m.document_id}-${m.column}-${idx}`}
                  className="grid grid-cols-1 gap-2 sm:grid-cols-3 items-center rounded-control border border-border bg-ivory p-2.5 text-xs"
                >
                  <span className="font-mono-num font-medium">
                    {m.column}
                  </span>
                  <Input
                    aria-label={`Mapped field for ${m.column}`}
                    list={MAPPING_FIELDS_LIST_ID}
                    value={m.field ?? ""}
                    disabled={isConfirmed}
                    placeholder="Unmapped (leave blank or enter field)"
                    onChange={(e) => {
                      const val = e.target.value;
                      setMappings((prev) =>
                        prev.map((item, i) =>
                          i === idx
                            ? { ...item, field: val.trim() ? val : null }
                            : item
                        )
                      );
                    }}
                    className="h-8 font-mono-num text-xs"
                  />
                  <div>
                    {m.field === null ? (
                      <StatusBadge
                        tone="amber"
                        icon={<AlertTriangle className="h-3 w-3" />}
                      >
                        Unmapped
                      </StatusBadge>
                    ) : (
                      <StatusBadge
                        tone="success"
                        icon={<CheckCircle2 className="h-3 w-3" />}
                      >
                        Mapped
                      </StatusBadge>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Grouped Draft Records */}
      {RECORD_GROUPS.map((group) => {
        const groupRecords = records.filter((r) =>
          group.kinds.includes(r.kind)
        );
        return (
          <Card key={group.title}>
            <CardHeader>
              <div className="flex items-center justify-between gap-2">
                <CardTitle>{group.title}</CardTitle>
                {!isConfirmed && (
                  <Button
                    type="button"
                    size="sm"
                    variant="secondary"
                    onClick={() => handleAddRecord(group.kinds[0] ?? "equipment")}
                  >
                    <Plus className="h-3.5 w-3.5" aria-hidden="true" />
                    Add row
                  </Button>
                )}
              </div>
            </CardHeader>
            <CardContent className="space-y-3">
              {groupRecords.length === 0 ? (
                <p className="text-xs text-muted">No rows in this group.</p>
              ) : (
                groupRecords.map((rec) => (
                  <div
                    key={rec.id}
                    className="rounded-control border border-border bg-ivory p-3 space-y-2.5 text-xs"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <span className="font-mono-num text-muted">
                          {rec.kind} · {rec.id}
                        </span>
                        {rec.review_reason && (
                          <StatusBadge
                            tone="amber"
                            icon={<AlertTriangle className="h-3 w-3" />}
                          >
                            {rec.review_reason}
                          </StatusBadge>
                        )}
                      </div>

                      {!isConfirmed && (
                        <Button
                          type="button"
                          size="sm"
                          variant="ghost"
                          aria-label={`Remove record ${rec.id}`}
                          onClick={() =>
                            setRecords((prev) =>
                              prev.filter((item) => item.id !== rec.id)
                            )
                          }
                        >
                          <Trash2 className="h-3.5 w-3.5 text-danger" />
                        </Button>
                      )}
                    </div>

                    <div className="grid grid-cols-1 gap-2 sm:grid-cols-3">
                      <Input
                        aria-label={`Subject for ${rec.id}`}
                        value={rec.subject}
                        disabled={isConfirmed}
                        placeholder="Subject"
                        onChange={(e) =>
                          setRecords((prev) =>
                            prev.map((item) =>
                              item.id === rec.id
                                ? { ...item, subject: e.target.value }
                                : item
                            )
                          )
                        }
                        className="h-8 text-xs"
                      />
                      <Input
                        aria-label={`Relation for ${rec.id}`}
                        value={rec.relation}
                        disabled={isConfirmed}
                        placeholder="Relation"
                        onChange={(e) =>
                          setRecords((prev) =>
                            prev.map((item) =>
                              item.id === rec.id
                                ? { ...item, relation: e.target.value }
                                : item
                            )
                          )
                        }
                        className="h-8 font-mono-num text-xs"
                      />
                      <Input
                        aria-label={`Value for ${rec.id}`}
                        value={rec.value}
                        disabled={isConfirmed}
                        placeholder="Value"
                        onChange={(e) =>
                          setRecords((prev) =>
                            prev.map((item) =>
                              item.id === rec.id
                                ? { ...item, value: e.target.value }
                                : item
                            )
                          )
                        }
                        className="h-8 text-xs"
                      />
                    </div>

                    {rec.source_ids.length > 0 && (
                      <div className="flex flex-wrap gap-1.5">
                        {rec.source_ids.map((srcId) => (
                          <SourceChip
                            key={srcId}
                            projectId={project.id}
                            evidenceId={srcId}
                            inlineSource={sourceMap.get(srcId)}
                          />
                        ))}
                      </div>
                    )}
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        );
      })}

      {/* Open questions */}
      <Card>
        <CardHeader>
          <CardTitle>Open questions</CardTitle>
          <CardDescription>
            Confirming a draft may preserve explicit open questions for Cue to
            follow up.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          {openQuestions.length === 0 ? (
            <p className="text-xs text-muted">No open questions.</p>
          ) : (
            <ul className="space-y-2">
              {openQuestions.map((q, idx) => (
                <li
                  key={`${idx}-${q.slice(0, 12)}`}
                  className="flex items-center justify-between gap-2 rounded-control border border-border bg-ivory px-3 py-2 text-xs"
                >
                  <span>{q}</span>
                  {!isConfirmed && (
                    <Button
                      type="button"
                      size="sm"
                      variant="ghost"
                      aria-label={`Remove question ${idx + 1}`}
                      onClick={() =>
                        setOpenQuestions((prev) =>
                          prev.filter((_, i) => i !== idx)
                        )
                      }
                    >
                      <Trash2 className="h-3.5 w-3.5 text-danger" />
                    </Button>
                  )}
                </li>
              ))}
            </ul>
          )}

          {!isConfirmed && (
            <div className="flex gap-2">
              <Input
                aria-label="Add open question"
                placeholder="Add an unresolved question..."
                value={newQuestion}
                onChange={(e) => setNewQuestion(e.target.value)}
                className="h-8 text-xs"
              />
              <Button
                type="button"
                size="sm"
                variant="secondary"
                disabled={!newQuestion.trim()}
                onClick={() => {
                  setOpenQuestions((prev) => [...prev, newQuestion.trim()]);
                  setNewQuestion("");
                }}
              >
                Add
              </Button>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
