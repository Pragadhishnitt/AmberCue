import { useQueryClient } from "@tanstack/react-query";
import { Clock, Mail, RotateCcw } from "lucide-react";
import { useRef, useState } from "react";
import { toast } from "sonner";
import { getAmberApi } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import type { Project, Supplier } from "@/api/types";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { ErrorBanner } from "@/components/ui/state-panels";
import { Textarea } from "@/components/ui/textarea";
import { createIdempotencyKey } from "@/lib/idempotency";

const SAMPLE_PRESETS = [
  {
    label: "1. Friday = dispatch, Mon 7 Dec target",
    asOf: "2026-12-01T11:00:00+05:30",
    clientMessageId: "alpha-dispatch",
    text: "Friday means dispatch from our factory for CH-01. We are targeting arrival on Monday 7 December.",
  },
  {
    label: "2. Signed site receipt SR-07",
    asOf: "2026-12-07T14:00:00+05:30",
    clientMessageId: "alpha-receipt",
    text: "Signed site receipt SR-07: CH-01 was received on site on 7 December 2026 at 13:40 IST.",
  },
  {
    label: "3. Wrong-unit booking CH-02",
    asOf: "2026-12-08T09:00:00+05:30",
    clientMessageId: "alpha-wrong",
    text: "Booking T-902 confirmed for CH-02 startup on 11 December 2026 at 09:00 IST.",
  },
  {
    label: "4. Matching booking T-903 for CH-01",
    asOf: "2026-12-08T11:00:00+05:30",
    clientMessageId: "alpha-match",
    text: "Booking T-903 confirmed for CH-01 startup on 11 December 2026 at 09:00 IST.",
  },
];

export function DemoControls({
  workspaceId,
  project,
  suppliers,
}: {
  workspaceId: string;
  project: Project;
  suppliers: Array<Supplier>;
}) {
  const queryClient = useQueryClient();
  const [open, setOpen] = useState(false);
  const [replyText, setReplyText] = useState(
    SAMPLE_PRESETS[0]?.text ?? ""
  );
  const [clockValue, setClockValue] = useState(project.as_of);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);

  const resetKeyRef = useRef<string | null>(null);
  const clockKeyRef = useRef<string | null>(null);

  if (project.kind !== "sample") return null;

  const primarySupplierId = suppliers[0]?.id ?? "north-plant";

  const refreshProjectData = async () => {
    await queryClient.invalidateQueries({
      queryKey: queryKeys.projectPrefix(workspaceId, project.id),
    });
  };

  const handleSimulateReply = async (
    text: string,
    clientMessageId?: string
  ) => {
    if (!text.trim()) return;
    setError(null);
    setBusy(true);
    try {
      await getAmberApi().simulateReply({
        project_id: project.id,
        body: {
          text: text.trim(),
          client_message_id:
            clientMessageId ?? createIdempotencyKey("sim-reply"),
          supplier_id: primarySupplierId,
        },
      });
      await refreshProjectData();
      toast.success("Simulated supplier reply delivered");
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  };

  const handleAdvanceClock = async (asOf: string) => {
    setError(null);
    setBusy(true);
    if (!clockKeyRef.current) {
      clockKeyRef.current = createIdempotencyKey("sim-clock");
    }
    try {
      await getAmberApi().advanceClock({
        project_id: project.id,
        body: { as_of: asOf },
        idempotencyKey: clockKeyRef.current,
      });
      clockKeyRef.current = null;
      await refreshProjectData();
      toast.success("Simulated clock updated");
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  };

  const handleReset = async () => {
    setError(null);
    setBusy(true);
    if (!resetKeyRef.current) {
      resetKeyRef.current = createIdempotencyKey("sim-reset");
    }
    try {
      await getAmberApi().resetSample({
        project_id: project.id,
        idempotencyKey: resetKeyRef.current,
      });
      resetKeyRef.current = null;
      await refreshProjectData();
      toast.success("Sample project reset");
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="border-t border-white/[0.08] bg-white/[0.03] px-4 py-3 text-xs text-ivory">
      <div className="flex items-center justify-between gap-2">
        <button
          type="button"
          onClick={() => setOpen((v) => !v)}
          className="font-medium text-ivory hover:text-amber-300"
        >
          {open ? "Hide simulated controls" : "Simulated demo controls"}
        </button>
        <span className="rounded-control border border-amber/40 bg-amber-950/50 px-1.5 py-0.5 font-mono-num text-[11px] font-medium text-amber-300">
          Simulated
        </span>
      </div>

      {open && (
        <div className="mt-3 space-y-3">
          {error !== null && <ErrorBanner error={error} />}

          <div className="space-y-1.5">
            <Label htmlFor="sim-clock" className="text-xs text-ivory/80">
              Simulated clock (RFC 3339)
            </Label>
            <div className="flex gap-1.5">
              <Input
                id="sim-clock"
                value={clockValue}
                onChange={(e) => setClockValue(e.target.value)}
                className="h-8 border-white/15 bg-white/[0.06] font-mono-num text-xs text-ivory"
              />
              <Button
                type="button"
                size="sm"
                variant="secondary"
                disabled={busy}
                onClick={() => void handleAdvanceClock(clockValue)}
              >
                <Clock className="h-3.5 w-3.5" aria-hidden="true" />
                Advance
              </Button>
            </div>
          </div>

          <div className="space-y-1.5">
            <p className="font-medium text-ivory">
              Simulated supplier inbox presets
            </p>
            <div className="flex flex-wrap gap-1.5">
              {SAMPLE_PRESETS.map((preset) => (
                <button
                  key={preset.clientMessageId}
                  type="button"
                  disabled={busy}
                  onClick={() => {
                    setReplyText(preset.text);
                    setClockValue(preset.asOf);
                  }}
                  className="rounded-control border border-white/15 bg-white/[0.06] px-2 py-1 text-[11px] text-ivory hover:border-amber/60 hover:bg-amber-950/40"
                >
                  {preset.label}
                </button>
              ))}
            </div>
            <Textarea
              aria-label="Simulated supplier reply text"
              value={replyText}
              onChange={(e) => setReplyText(e.target.value)}
              className="min-h-[60px] border-white/15 bg-white/[0.06] text-xs text-ivory placeholder:text-ivory/45"
            />
            <div className="flex items-center justify-between gap-2">
              <Button
                type="button"
                size="sm"
                variant="secondary"
                disabled={busy || !replyText.trim()}
                onClick={() => void handleSimulateReply(replyText)}
              >
                <Mail className="h-3.5 w-3.5" aria-hidden="true" />
                Send simulated reply
              </Button>

              <AlertDialog>
                <AlertDialogTrigger asChild>
                  <Button type="button" size="sm" variant="outline" disabled={busy}>
                    <RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />
                    Reset sample
                  </Button>
                </AlertDialogTrigger>
                <AlertDialogContent>
                  <AlertDialogHeader>
                    <AlertDialogTitle>Reset sample project?</AlertDialogTitle>
                    <AlertDialogDescription>
                      This restores Project Alpha to its initial 1 December 2026
                      snapshot and supersedes any open simulated follow-ups or
                      reviews.
                    </AlertDialogDescription>
                  </AlertDialogHeader>
                  <AlertDialogFooter>
                    <AlertDialogCancel>Cancel</AlertDialogCancel>
                    <AlertDialogAction
                      variant="danger"
                      onClick={() => void handleReset()}
                    >
                      Reset sample
                    </AlertDialogAction>
                  </AlertDialogFooter>
                </AlertDialogContent>
              </AlertDialog>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
