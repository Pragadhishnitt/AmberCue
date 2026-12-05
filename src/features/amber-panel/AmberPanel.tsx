import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Mic,
  MicOff,
  Send,
  Square,
  Volume2,
  VolumeX,
} from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { getAmberApi } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import type { Event, Message, Project, Run, Supplier } from "@/api/types";
import { Button } from "@/components/ui/button";
import {
  EmptyState,
  ErrorBanner,
  LoadingSkeleton,
} from "@/components/ui/state-panels";
import { Textarea } from "@/components/ui/textarea";
import { SourceChip } from "@/features/evidence/SourceChip";
import { cn } from "@/lib/cn";
import { formatShortTime } from "@/lib/format";
import { createIdempotencyKey } from "@/lib/idempotency";
import { DemoControls } from "./DemoControls";
import { useVoice } from "./useVoice";

export function AmberPanel({
  workspaceId,
  project,
  suppliers,
  trail,
  activeRun,
  setActiveRun,
  transportMode,
  trackRun,
}: {
  workspaceId: string;
  project: Project;
  suppliers: Array<Supplier>;
  trail: Array<Event>;
  activeRun: Run | null;
  setActiveRun: (run: Run | null) => void;
  transportMode: "connecting" | "sse" | "polling";
  trackRun: (projectId: string, runId: string) => Promise<void>;
}) {
  const queryClient = useQueryClient();
  const [draftText, setDraftText] = useState("");
  const [sending, setSending] = useState(false);
  const [sendError, setSendError] = useState<unknown>(null);
  const clientMsgIdRef = useRef<string | null>(null);
  const activeProjectRef = useRef(project.id);

  // Clear transient composer state and client_message_id on project switch
  useEffect(() => {
    activeProjectRef.current = project.id;
    setDraftText("");
    setSendError(null);
    setSending(false);
    clientMsgIdRef.current = null;
  }, [project.id]);

  const messagesQuery = useQuery({
    queryKey: queryKeys.messages(workspaceId, project.id),
    queryFn: () => getAmberApi().listMessages({ project_id: project.id }),
  });

  const {
    listening,
    speakingMessageId,
    muted,
    voiceNote,
    startListening,
    toggleSpeakMessage,
    toggleMute,
  } = useVoice({
    projectId: project.id,
    onTranscript: (transcript) => {
      setDraftText((prev) =>
        prev.trim() ? `${prev.trim()} ${transcript}` : transcript
      );
    },
  });

  const submitMessage = async (retrySameKey: boolean) => {
    const trimmed = draftText.trim();
    if (!trimmed) return;
    const targetProjectId = project.id;
    setSendError(null);
    setSending(true);

    if (!retrySameKey || !clientMsgIdRef.current) {
      clientMsgIdRef.current = createIdempotencyKey("msg");
    }
    const currentClientId = clientMsgIdRef.current;

    try {
      const accepted = await getAmberApi().sendMessage({
        project_id: targetProjectId,
        body: {
          text: trimmed,
          client_message_id: currentClientId,
        },
      });
      if (activeProjectRef.current !== targetProjectId) return;

      clientMsgIdRef.current = null;
      setDraftText("");

      // Ensure user message appears immediately if not yet in cache
      queryClient.setQueryData<Array<Message>>(
        queryKeys.messages(workspaceId, targetProjectId),
        (prev) => {
          const list = prev ?? [];
          if (list.some((m) => m.id === accepted.message_id)) return list;
          return [
            ...list,
            {
              id: accepted.message_id,
              project_id: targetProjectId,
              role: "user",
              text: trimmed,
              created_at: project.as_of,
              run_id: accepted.run_id,
              source_ids: [],
            },
          ];
        }
      );

      setActiveRun({
        id: accepted.run_id,
        project_id: targetProjectId,
        trace_id: "",
        trigger: "chat",
        status: "queued",
        created_at: project.as_of,
        updated_at: project.as_of,
        result_ids: [],
        error: null,
      });

      // Handle runs that may finish before the stream catches up
      setTimeout(() => {
        void trackRun(targetProjectId, accepted.run_id);
      }, 220);
    } catch (err) {
      if (activeProjectRef.current === targetProjectId) {
        setSendError(err);
      }
    } finally {
      if (activeProjectRef.current === targetProjectId) {
        setSending(false);
      }
    }
  };

  const messages = messagesQuery.data ?? [];
  const isWorkInProgress =
    activeRun?.status === "queued" || activeRun?.status === "running";

  return (
    <section
      aria-label="Amber agent panel"
      className="flex h-full flex-col bg-transparent text-ivory"
    >
      <div className="flex items-center justify-between border-b border-white/[0.08] px-4 py-3">
        <div>
          <h2 className="text-sm font-semibold text-ivory">Amber</h2>
          <p className="text-xs text-ivory/65">
            {project.name} ·{" "}
            <span className="font-mono-num">
              {transportMode === "sse"
                ? "Live stream"
                : transportMode === "polling"
                  ? "Polling replay"
                  : "Connecting"}
            </span>
          </p>
        </div>

        <Button
          type="button"
          variant="ghost"
          size="icon"
          onClick={toggleMute}
          aria-label={muted ? "Unmute voice playback" : "Mute voice playback"}
          title={muted ? "Unmute voice playback" : "Mute voice playback"}
          className="text-ivory/75 hover:bg-white/10 hover:text-ivory"
        >
          {muted ? (
            <VolumeX className="h-4 w-4 text-ivory/60" />
          ) : (
            <Volume2 className="h-4 w-4 text-ivory" />
          )}
        </Button>
      </div>

      {/* Saved messages list */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {messagesQuery.isLoading ? (
          <LoadingSkeleton rows={2} />
        ) : messagesQuery.isError ? (
          <ErrorBanner
            error={messagesQuery.error}
            onRetry={() => void messagesQuery.refetch()}
          />
        ) : messages.length === 0 ? (
          <EmptyState title="Ask Amber about an equipment arrival, crane cutoff or open review." />
        ) : (
          messages.map((msg) => {
            const isAmber = msg.role === "amber";
            const isSupplier = msg.role === "supplier";
            const isSpeaking = speakingMessageId === msg.id;

            return (
              <article
                key={msg.id}
                className={cn(
                  "rounded-control border p-3 text-sm space-y-2 backdrop-blur-md",
                  isAmber
                    ? "border-amber/40 bg-amber-950/35"
                    : isSupplier
                      ? "border-white/12 bg-white/[0.06]"
                      : "border-white/15 bg-white/[0.09]"
                )}
              >
                <div className="flex items-center justify-between gap-2 text-xs">
                  <span
                    className={cn(
                      "font-medium uppercase tracking-wide",
                      isAmber ? "text-amber-400" : "text-ivory/65"
                    )}
                  >
                    {msg.role === "user"
                      ? "You"
                      : msg.role === "amber"
                        ? "Amber"
                        : "Supplier"}
                  </span>

                  <div className="flex items-center gap-1.5">
                    <span className="font-mono-num text-ivory/55">
                      {formatShortTime(msg.created_at, project.timezone)}
                    </span>
                    {isAmber && (
                      <Button
                        type="button"
                        variant="ghost"
                        size="icon"
                        className="h-6 w-6 text-ivory/70 hover:bg-white/10 hover:text-ivory"
                        aria-label={
                          isSpeaking
                            ? "Stop reading answer"
                            : "Read Amber answer aloud"
                        }
                        onClick={() => toggleSpeakMessage(msg.id, msg.text)}
                      >
                        {isSpeaking ? (
                          <Square className="h-3 w-3 text-amber-400" />
                        ) : (
                          <Volume2 className="h-3.5 w-3.5 text-ivory/60" />
                        )}
                      </Button>
                    )}
                  </div>
                </div>

                <p className="text-ivory/90 leading-relaxed whitespace-pre-wrap">
                  {msg.text}
                </p>

                {msg.source_ids.length > 0 && (
                  <div className="flex flex-wrap gap-1.5 pt-1">
                    {msg.source_ids.map((srcId) => (
                      <SourceChip
                        key={srcId}
                        projectId={project.id}
                        evidenceId={srcId}
                      />
                    ))}
                  </div>
                )}
              </article>
            );
          })
        )}

        {/* Queued / running work is shown separately from final answers */}
        {isWorkInProgress && (
          <div
            role="status"
            className="rounded-control border border-white/10 bg-white/[0.04] px-3 py-2 text-xs text-ivory/70 space-y-1"
          >
            <p className="font-medium text-ivory">
              {activeRun.status === "queued"
                ? "Run queued"
                : "Run in progress"}
            </p>
            <p>Checking confirmed records and cited evidence.</p>
          </div>
        )}

        {activeRun?.status === "failed" && activeRun.error && (
          <ErrorBanner
            error={activeRun.error}
            onRetry={() => void submitMessage(true)}
          />
        )}

        {trail.length > 0 && (
          <div className="rounded-control border border-white/10 bg-white/[0.04] p-2.5 space-y-1">
            <p className="text-[11px] font-medium uppercase tracking-wider text-ivory/60">
              Activity trail
            </p>
            <ul className="space-y-1 text-xs text-ivory/70">
              {trail.slice(-4).map((ev) => (
                <li
                  key={`${ev.project_id}-${ev.cursor}`}
                  className="flex items-baseline justify-between gap-2"
                >
                  <span className="truncate">{ev.summary}</span>
                  <span className="font-mono-num shrink-0 text-[11px]">
                    #{ev.cursor}
                  </span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {/* Composer */}
      <div className="border-t border-white/[0.08] bg-white/[0.03] p-3 space-y-2 backdrop-blur-sm">
        {sendError !== null && (
          <ErrorBanner
            error={sendError}
            onRetry={() => void submitMessage(true)}
          />
        )}

        {voiceNote && (
          <p className="text-xs text-ivory/65" role="status">
            {voiceNote}
          </p>
        )}

        {listening && (
          <p className="text-xs font-medium text-amber-400" role="status">
            Listening for question...
          </p>
        )}

        <form
          onSubmit={(e) => {
            e.preventDefault();
            void submitMessage(false);
          }}
          className="space-y-2"
        >
          <Textarea
            aria-label="Ask Amber a question"
            placeholder="Ask about a delivery window, crane deadline, or open review..."
            value={draftText}
            onChange={(e) => {
              setDraftText(e.target.value);
              if (!sendError) {
                clientMsgIdRef.current = null;
              }
            }}
            className="min-h-[72px] resize-none border-white/15 bg-white/[0.06] text-ivory placeholder:text-ivory/45"
          />

          <div className="flex items-center justify-between gap-2">
            <Button
              type="button"
              variant={listening ? "primary" : "secondary"}
              size="sm"
              onClick={startListening}
              aria-label={listening ? "Stop dictation" : "Dictate question"}
            >
              {listening ? (
                <>
                  <MicOff className="h-3.5 w-3.5" aria-hidden="true" />
                  Stop
                </>
              ) : (
                <>
                  <Mic className="h-3.5 w-3.5" aria-hidden="true" />
                  Speak
                </>
              )}
            </Button>

            <Button
              type="submit"
              size="sm"
              disabled={sending || !draftText.trim()}
            >
              <Send className="h-3.5 w-3.5" aria-hidden="true" />
              {sending ? "Sending..." : "Send"}
            </Button>
          </div>
        </form>
      </div>

      <DemoControls
        workspaceId={workspaceId}
        project={project}
        suppliers={suppliers}
      />
    </section>
  );
}
