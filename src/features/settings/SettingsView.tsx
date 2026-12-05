import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Power, PowerOff, SlidersHorizontal } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { getAmberApi } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import type { ProjectChange } from "@/api/types";
import { useProjectContext } from "@/components/app/ProjectContext";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";
import { StatusBadge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { ErrorBanner, LoadingSkeleton } from "@/components/ui/state-panels";
import { Switch } from "@/components/ui/switch";
import { cn } from "@/lib/cn";
import { formatAutomationDisplay } from "@/lib/format";

type PendingConfirm =
  | { kind: "workspace"; nextValue: boolean; expectedVersion: number }
  | {
      kind: "project";
      nextMode: ProjectChange["auto_follow_ups_mode"];
      expectedVersion: number;
    };

export function SettingsView() {
  const { workspaceId, project } = useProjectContext();
  const queryClient = useQueryClient();

  const [pendingConfirm, setPendingConfirm] = useState<PendingConfirm | null>(
    null
  );
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState<unknown>(null);

  const wsQuery = useQuery({
    queryKey: queryKeys.workspaceSettings(workspaceId),
    queryFn: () => getAmberApi().getWorkspaceSettings(),
  });

  const projSettingsQuery = useQuery({
    queryKey: queryKeys.projectSettings(workspaceId, project.id),
    queryFn: () => getAmberApi().getProjectSettings({ project_id: project.id }),
  });

  const invalidateAllSettings = async () => {
    await Promise.all([
      queryClient.invalidateQueries({
        queryKey: queryKeys.workspaceSettings(workspaceId),
      }),
      queryClient.invalidateQueries({
        queryKey: queryKeys.projectSettings(workspaceId, project.id),
      }),
      queryClient.invalidateQueries({
        queryKey: queryKeys.project(workspaceId, project.id),
      }),
      queryClient.invalidateQueries({
        queryKey: queryKeys.overview(workspaceId, project.id),
      }),
      queryClient.invalidateQueries({
        queryKey: queryKeys.projects(workspaceId),
      }),
    ]);
  };

  const commitWorkspaceChange = async (
    autoFollowUps: boolean,
    expectedVersion: number
  ) => {
    setSaveError(null);
    setSaving(true);
    try {
      await getAmberApi().setWorkspaceSettings({
        body: {
          auto_follow_ups: autoFollowUps,
          expected_version: expectedVersion,
        },
      });
      await invalidateAllSettings();
      toast.success(
        `App default auto follow-ups turned ${autoFollowUps ? "on" : "off"}`
      );
    } catch (err) {
      setSaveError(err);
    } finally {
      setSaving(false);
    }
  };

  const commitProjectChange = async (
    mode: ProjectChange["auto_follow_ups_mode"],
    expectedVersion: number
  ) => {
    setSaveError(null);
    setSaving(true);
    try {
      await getAmberApi().setProjectSettings({
        project_id: project.id,
        body: {
          auto_follow_ups_mode: mode,
          expected_version: expectedVersion,
        },
      });
      await invalidateAllSettings();
      toast.success("Project automation mode updated");
    } catch (err) {
      setSaveError(err);
    } finally {
      setSaving(false);
    }
  };

  if (wsQuery.isLoading || projSettingsQuery.isLoading) {
    return <LoadingSkeleton rows={2} />;
  }

  if (wsQuery.isError || projSettingsQuery.isError) {
    return (
      <ErrorBanner
        error={wsQuery.error ?? projSettingsQuery.error}
        onRetry={() => {
          void wsQuery.refetch();
          void projSettingsQuery.refetch();
        }}
      />
    );
  }

  const ws = wsQuery.data;
  const ps = projSettingsQuery.data;
  if (!ws || !ps) return null;

  const handleWorkspaceToggle = (checked: boolean) => {
    if (checked) {
      setPendingConfirm({
        kind: "workspace",
        nextValue: true,
        expectedVersion: ws.version,
      });
    } else {
      void commitWorkspaceChange(false, ws.version);
    }
  };

  const handleProjectModeSelect = (
    nextMode: ProjectChange["auto_follow_ups_mode"]
  ) => {
    if (nextMode === ps.auto_follow_ups_mode) return;
    const willBeEffectiveOn =
      nextMode === "on" || (nextMode === "inherit" && ws.auto_follow_ups);

    if (willBeEffectiveOn && !ps.effective_auto_follow_ups) {
      setPendingConfirm({
        kind: "project",
        nextMode,
        expectedVersion: ps.version,
      });
    } else if (nextMode === "on") {
      setPendingConfirm({
        kind: "project",
        nextMode,
        expectedVersion: ps.version,
      });
    } else {
      void commitProjectChange(nextMode, ps.version);
    }
  };

  const handleConfirmTurnOn = () => {
    if (!pendingConfirm) return;
    const target = pendingConfirm;
    setPendingConfirm(null);
    if (target.kind === "workspace") {
      void commitWorkspaceChange(target.nextValue, target.expectedVersion);
    } else {
      void commitProjectChange(target.nextMode, target.expectedVersion);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-base font-semibold text-ivory">
          Automation settings
        </h2>
        <p className="text-sm text-ivory/70">
          Control whether eligible follow-ups send automatically or await human
          approval.
        </p>
      </div>

      {saveError !== null && <ErrorBanner error={saveError} />}

      {/* Workspace Default */}
      <Card>
        <CardHeader>
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <CardTitle>Workspace app default</CardTitle>
              <CardDescription>
                Applies to every project set to Follow app default.
              </CardDescription>
            </div>
            <StatusBadge
              tone={ws.auto_follow_ups ? "amber" : "neutral"}
              icon={
                ws.auto_follow_ups ? (
                  <Power className="h-3.5 w-3.5" />
                ) : (
                  <PowerOff className="h-3.5 w-3.5" />
                )
              }
            >
              {ws.auto_follow_ups ? "On" : "Off"} · v
              <span className="font-mono-num">{ws.version}</span>
            </StatusBadge>
          </div>
        </CardHeader>
        <CardContent className="flex items-center justify-between gap-4">
          <label
            htmlFor="workspace-auto-toggle"
            className="text-sm text-charcoal cursor-pointer"
          >
            Auto follow-ups default across workspace
          </label>
          <Switch
            id="workspace-auto-toggle"
            checked={ws.auto_follow_ups}
            disabled={saving}
            onCheckedChange={handleWorkspaceToggle}
          />
        </CardContent>
      </Card>

      {/* Project Mode */}
      <Card>
        <CardHeader>
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <CardTitle>{project.name} override</CardTitle>
              <CardDescription>
                Override the workspace default for this project or follow it.
              </CardDescription>
            </div>
            <StatusBadge
              tone={ps.effective_auto_follow_ups ? "amber" : "neutral"}
              icon={<SlidersHorizontal className="h-3.5 w-3.5" />}
            >
              {formatAutomationDisplay(ps)}
            </StatusBadge>
          </div>
        </CardHeader>

        <CardContent className="space-y-4">
          <div
            role="radiogroup"
            aria-label="Project auto follow-ups mode"
            className="grid grid-cols-1 gap-2.5 sm:grid-cols-3"
          >
            {(
              [
                {
                  mode: "inherit",
                  title: "Follow app default",
                  desc: `Currently ${ws.auto_follow_ups ? "On" : "Off"} at workspace level`,
                },
                {
                  mode: "off",
                  title: "Off (Project override)",
                  desc: "Hold eligible questions for review",
                },
                {
                  mode: "on",
                  title: "On (Project override)",
                  desc: "Queue clear questions automatically",
                },
              ] as const
            ).map((opt) => {
              const selected = ps.auto_follow_ups_mode === opt.mode;
              return (
                <button
                  key={opt.mode}
                  type="button"
                  role="radio"
                  aria-checked={selected}
                  disabled={saving}
                  onClick={() => handleProjectModeSelect(opt.mode)}
                  className={cn(
                    "rounded-control border p-3 text-left transition-colors",
                    selected
                      ? "border-amber bg-amber-tint"
                      : "border-border bg-surface hover:bg-surface-subtle"
                  )}
                >
                  <p className="text-sm font-medium text-charcoal">
                    {opt.title}
                  </p>
                  <p className="mt-0.5 text-xs text-muted">{opt.desc}</p>
                </button>
              );
            })}
          </div>

          <div className="flex flex-wrap items-center justify-between border-t border-border pt-3 text-xs text-muted">
            <span>
              Effective behaviour:{" "}
              <strong className="text-charcoal">
                {ps.effective_auto_follow_ups
                  ? "Send automatically when clear"
                  : "Await approval"}
              </strong>
            </span>
            <span className="font-mono-num">Settings v{ps.version}</span>
          </div>
        </CardContent>
      </Card>

      <AlertDialog
        open={Boolean(pendingConfirm)}
        onOpenChange={(open) => {
          if (!open) setPendingConfirm(null);
        }}
      >
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Turn on auto follow-ups?</AlertDialogTitle>
            <AlertDialogDescription>
              Amber will send questions when the equipment, recipient and
              evidence are clear. You’ll review anything uncertain.
              {pendingConfirm?.kind === "workspace"
                ? " Applies to projects following the app default."
                : ""}
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel onClick={() => setPendingConfirm(null)}>
              Cancel
            </AlertDialogCancel>
            <AlertDialogAction onClick={handleConfirmTurnOn}>
              Turn on
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}
