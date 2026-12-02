import { useQueryClient } from "@tanstack/react-query";
import { useCallback, useEffect, useRef, useState } from "react";
import { getAmberApi } from "@/api/client";
import { AmberError } from "@/api/errors";
import { queryKeys } from "@/api/queryKeys";
import type { Event, Message, Run } from "@/api/types";

const NAMED_EVENTS: Array<Event["type"]> = [
  "run.queued",
  "run.started",
  "tool.completed",
  "import.ready",
  "import.confirmed",
  "review.opened",
  "review.resolved",
  "followup.queued",
  "followup.sent",
  "followup.paused",
  "followup.resumed",
  "project.updated",
  "message.created",
  "run.succeeded",
  "run.failed",
];

export function useProjectEvents({
  workspaceId,
  projectId,
  initialCursor,
  enabled,
}: {
  workspaceId: string;
  projectId: string | undefined;
  initialCursor: number | undefined;
  enabled: boolean;
}) {
  const queryClient = useQueryClient();
  const activeProjectRef = useRef<string | undefined>(projectId);
  const seenCursorsRef = useRef<Set<string>>(new Set());
  const lastCursorRef = useRef<number>(initialCursor ?? 0);
  const abortControllerRef = useRef<AbortController | null>(null);
  const eventSourceRef = useRef<EventSource | null>(null);

  const [trail, setTrail] = useState<Array<Event>>([]);
  const [activeRun, setActiveRun] = useState<Run | null>(null);
  const [transportMode, setTransportMode] = useState<
    "connecting" | "sse" | "polling"
  >("connecting");

  const upsertMessage = useCallback(
    (targetProjectId: string, msg: Message) => {
      if (activeProjectRef.current !== targetProjectId) return;
      queryClient.setQueryData<Array<Message>>(
        queryKeys.messages(workspaceId, targetProjectId),
        (prev) => {
          const list = prev ?? [];
          if (list.some((m) => m.id === msg.id)) {
            return list;
          }
          return [...list, msg];
        }
      );
    },
    [queryClient, workspaceId]
  );

  const processEvent = useCallback(
    (targetProjectId: string, ev: Event) => {
      if (activeProjectRef.current !== targetProjectId) return;
      if (ev.project_id !== targetProjectId) return;

      const dedupeKey = `${ev.project_id}:${ev.cursor}`;
      if (seenCursorsRef.current.has(dedupeKey)) return;
      seenCursorsRef.current.add(dedupeKey);

      if (ev.cursor > lastCursorRef.current) {
        lastCursorRef.current = ev.cursor;
      }

      setTrail((prev) => [...prev.slice(-14), ev]);

      if (ev.type === "message.created" && ev.message) {
        upsertMessage(targetProjectId, ev.message);
      }

      if (ev.type === "run.queued" || ev.type === "run.started") {
        const status = ev.type === "run.queued" ? "queued" : "running";
        setActiveRun((prev) => ({
          id: ev.run_id ?? ev.resource_id,
          project_id: targetProjectId,
          trace_id: prev?.trace_id ?? "",
          trigger: prev?.trigger ?? "chat",
          status,
          created_at: prev?.created_at ?? ev.at,
          updated_at: ev.at,
          result_ids: prev?.result_ids ?? [],
          error: null,
        }));
      } else if (ev.type === "run.succeeded") {
        setActiveRun((prev) =>
          prev && prev.id === (ev.run_id ?? ev.resource_id)
            ? { ...prev, status: "succeeded", updated_at: ev.at }
            : prev
        );
        void queryClient.invalidateQueries({
          queryKey: queryKeys.messages(workspaceId, targetProjectId),
        });
      } else if (ev.type === "run.failed") {
        const runId = ev.run_id ?? ev.resource_id;
        void getAmberApi()
          .getRun({ project_id: targetProjectId, run_id: runId })
          .then((run) => {
            if (activeProjectRef.current === targetProjectId) {
              setActiveRun(run);
            }
          })
          .catch(() => {
            // Ignored if project changed or network failed
          });
      }

      if (ev.type === "import.ready" || ev.type === "import.confirmed") {
        void queryClient.invalidateQueries({
          queryKey: queryKeys.importDraft(
            workspaceId,
            targetProjectId,
            ev.resource_id
          ),
        });
      }

      if (
        ev.type === "review.opened" ||
        ev.type === "review.resolved" ||
        ev.type === "followup.queued" ||
        ev.type === "followup.sent" ||
        ev.type === "followup.paused" ||
        ev.type === "followup.resumed"
      ) {
        void queryClient.invalidateQueries({
          queryKey: queryKeys.reviews(workspaceId, targetProjectId),
        });
        void queryClient.invalidateQueries({
          queryKey: queryKeys.overview(workspaceId, targetProjectId),
        });
        void queryClient.invalidateQueries({
          queryKey: [
            ...queryKeys.projectPrefix(workspaceId, targetProjectId),
            "issue",
          ],
        });
      }

      if (ev.type === "project.updated" || ev.type === "import.confirmed") {
        void queryClient.invalidateQueries({
          queryKey: queryKeys.projectPrefix(workspaceId, targetProjectId),
        });
        void queryClient.invalidateQueries({
          queryKey: queryKeys.projects(workspaceId),
        });
      }
    },
    [queryClient, upsertMessage, workspaceId]
  );

  const trackRun = useCallback(
    async (targetProjectId: string, runId: string) => {
      if (activeProjectRef.current !== targetProjectId) return;
      try {
        const run = await getAmberApi().getRun({
          project_id: targetProjectId,
          run_id: runId,
        });
        if (activeProjectRef.current !== targetProjectId) return;
        setActiveRun(run);
        if (run.status === "succeeded") {
          void queryClient.invalidateQueries({
            queryKey: queryKeys.messages(workspaceId, targetProjectId),
          });
          void queryClient.invalidateQueries({
            queryKey: queryKeys.overview(workspaceId, targetProjectId),
          });
        }
      } catch {
        // Ignore if run is not yet retrievable or project switched
      }
    },
    [queryClient, workspaceId]
  );

  const drainPollingEvents = useCallback(
    async (targetProjectId: string, signal: AbortSignal) => {
      const api = getAmberApi();
      const pageLimit = 100;
      let keepDraining = true;

      while (keepDraining && !signal.aborted) {
        if (activeProjectRef.current !== targetProjectId) return;
        try {
          const page = await api.listEvents({
            project_id: targetProjectId,
            after: lastCursorRef.current,
            limit: pageLimit,
          });
          if (signal.aborted || activeProjectRef.current !== targetProjectId) {
            return;
          }
          for (const item of page.items) {
            processEvent(targetProjectId, item);
          }
          if (page.next_cursor > lastCursorRef.current) {
            lastCursorRef.current = page.next_cursor;
          }
          // Drain full pages before waiting
          keepDraining = page.items.length >= pageLimit;
        } catch (err) {
          if (err instanceof AmberError && err.status === 409) {
            void queryClient.invalidateQueries({
              queryKey: queryKeys.overview(workspaceId, targetProjectId),
            });
          }
          keepDraining = false;
        }
      }
    },
    [processEvent, queryClient, workspaceId]
  );

  // Immediately reset and close streams on project switch
  useEffect(() => {
    activeProjectRef.current = projectId;
    eventSourceRef.current?.close();
    eventSourceRef.current = null;
    abortControllerRef.current?.abort();
    abortControllerRef.current = new AbortController();
    seenCursorsRef.current = new Set();
    lastCursorRef.current = initialCursor ?? 0;
    setTrail([]);
    setActiveRun(null);
    setTransportMode("connecting");

    return () => {
      eventSourceRef.current?.close();
      eventSourceRef.current = null;
      abortControllerRef.current?.abort();
    };
  }, [projectId, initialCursor]);

  useEffect(() => {
    if (!enabled || !projectId || initialCursor === undefined) return;
    const currentProjectId = projectId;
    const controller = abortControllerRef.current ?? new AbortController();
    abortControllerRef.current = controller;

    let pollTimer: ReturnType<typeof setTimeout> | null = null;
    let pollingActive = false;

    const startPolling = () => {
      if (pollingActive || controller.signal.aborted) return;
      pollingActive = true;
      setTransportMode("polling");

      const loop = async () => {
        if (
          controller.signal.aborted ||
          activeProjectRef.current !== currentProjectId
        ) {
          return;
        }
        await drainPollingEvents(currentProjectId, controller.signal);
        if (
          !controller.signal.aborted &&
          activeProjectRef.current === currentProjectId
        ) {
          pollTimer = setTimeout(() => void loop(), 1800);
        }
      };
      void loop();
    };

    try {
      const es = getAmberApi().streamEvents({
        project_id: currentProjectId,
        after: lastCursorRef.current,
      });
      eventSourceRef.current = es;

      es.onopen = () => {
        if (activeProjectRef.current === currentProjectId) {
          setTransportMode("sse");
        }
      };

      const handleEvent = (raw: MessageEvent<string>) => {
        if (activeProjectRef.current !== currentProjectId) return;
        try {
          const parsed = JSON.parse(raw.data) as Event;
          processEvent(currentProjectId, parsed);
        } catch {
          // Ignore malformed heartbeat or frame
        }
      };

      for (const evtName of NAMED_EVENTS) {
        es.addEventListener(evtName, handleEvent);
      }

      es.onerror = () => {
        if (activeProjectRef.current !== currentProjectId) return;
        // Close broken EventSource and switch to polling fallback
        es.close();
        if (eventSourceRef.current === es) {
          eventSourceRef.current = null;
        }
        startPolling();
      };
    } catch {
      startPolling();
    }

    return () => {
      if (pollTimer) clearTimeout(pollTimer);
      eventSourceRef.current?.close();
      eventSourceRef.current = null;
    };
  }, [drainPollingEvents, enabled, initialCursor, processEvent, projectId]);

  const forceSync = useCallback(async () => {
    if (!projectId) return;
    const controller = abortControllerRef.current ?? new AbortController();
    await drainPollingEvents(projectId, controller.signal);
  }, [drainPollingEvents, projectId]);

  return {
    trail,
    activeRun,
    setActiveRun,
    transportMode,
    trackRun,
    forceSync,
    lastCursorRef,
  };
}
