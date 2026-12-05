import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  AlertCircle,
  ArrowRight,
  CheckCircle2,
  Compass,
  FileUp,
  LogOut,
  Power,
  PowerOff,
  SlidersHorizontal,
} from "lucide-react";
import { useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { getAmberApi } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import type { Project } from "@/api/types";
import { BackgroundVideo } from "@/components/landing/BackgroundVideo";
import { BrandWordmark } from "@/components/landing/BrandMark";
import { StatusBadge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  EmptyState,
  ErrorBanner,
  LoadingSkeleton,
} from "@/components/ui/state-panels";
import { useSession } from "@/features/auth/SessionContext";
import { formatAutomationDisplay, formatShortTime } from "@/lib/format";
import { createIdempotencyKey } from "@/lib/idempotency";
import { CreateProjectDialog } from "./CreateProjectDialog";

export function ProjectsPage() {
  const { session, signOut } = useSession();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const workspaceId = session?.workspace_id ?? "default";

  const [sampleError, setSampleError] = useState<unknown>(null);
  const [creatingSample, setCreatingSample] = useState(false);
  const sampleKeyRef = useRef<string | null>(null);

  const projectsQuery = useQuery({
    queryKey: queryKeys.projects(workspaceId),
    queryFn: () => getAmberApi().listProjects(),
    enabled: Boolean(session),
  });

  const wsSettingsQuery = useQuery({
    queryKey: queryKeys.workspaceSettings(workspaceId),
    queryFn: () => getAmberApi().getWorkspaceSettings(),
    enabled: Boolean(session),
  });

  const handleExploreSample = async () => {
    setSampleError(null);
    setCreatingSample(true);
    if (!sampleKeyRef.current) {
      sampleKeyRef.current = createIdempotencyKey("sample");
    }
    try {
      const sample = await getAmberApi().createSample({
        idempotencyKey: sampleKeyRef.current,
      });
      sampleKeyRef.current = null;
      await queryClient.invalidateQueries({
        queryKey: queryKeys.projects(workspaceId),
      });
      toast.success(`Opened ${sample.name}`);
      navigate(`/projects/${encodeURIComponent(sample.id)}`);
    } catch (err) {
      setSampleError(err);
    } finally {
      setCreatingSample(false);
    }
  };

  const handleCreatedProject = async (project: Project) => {
    await queryClient.invalidateQueries({
      queryKey: queryKeys.projects(workspaceId),
    });
    toast.success(`Created ${project.name}`);
    navigate(`/projects/${encodeURIComponent(project.id)}/import`);
  };

  const handleSignOut = async () => {
    await signOut();
    navigate("/");
  };

  const projects = projectsQuery.data ?? [];

  return (
    <div className="relative min-h-screen overflow-hidden bg-[#0e0c10] text-ivory">
      <BackgroundVideo />

      <header className="relative z-10">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-5 sm:px-6">
          <Link to="/" className="inline-flex items-center rounded-control">
            <BrandWordmark dark />
          </Link>

          <div className="flex items-center gap-3 text-sm">
            {wsSettingsQuery.data && (
              <StatusBadge
                tone={wsSettingsQuery.data.auto_follow_ups ? "amber" : "neutral"}
                icon={
                  wsSettingsQuery.data.auto_follow_ups ? (
                    <Power className="h-3.5 w-3.5" />
                  ) : (
                    <PowerOff className="h-3.5 w-3.5" />
                  )
                }
              >
                App default:{" "}
                {wsSettingsQuery.data.auto_follow_ups ? "On" : "Off"}
              </StatusBadge>
            )}
            <span className="hidden text-ivory/70 sm:inline">
              {session?.username}
            </span>
            <Button
              type="button"
              variant="secondary"
              size="sm"
              onClick={handleSignOut}
            >
              <LogOut className="h-3.5 w-3.5" aria-hidden="true" />
              Sign out
            </Button>
          </div>
        </div>
      </header>

      <main className="relative z-10 mx-auto max-w-6xl px-4 py-8 sm:px-6 space-y-6">
        <div className="flex flex-wrap items-end justify-between gap-4 border-b border-white/[0.08] pb-5">
          <div>
            <h1 className="bg-gradient-to-r from-ivory via-amber-200 to-amber-400 bg-clip-text text-2xl font-semibold tracking-tight text-transparent">
              Projects
            </h1>
            <p className="mt-1 text-sm text-ivory/75">
              Open a project to review findings, cited evidence and outgoing
              questions.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <Button
              type="button"
              variant="secondary"
              onClick={handleExploreSample}
              disabled={creatingSample}
            >
              <Compass className="h-4 w-4 text-amber" aria-hidden="true" />
              {creatingSample ? "Preparing sample..." : "Explore sample project"}
            </Button>
            <CreateProjectDialog onCreated={handleCreatedProject} />
          </div>
        </div>

        {sampleError !== null && (
          <ErrorBanner
            error={sampleError}
            onRetry={() => void handleExploreSample()}
          />
        )}

        {projectsQuery.isLoading ? (
          <LoadingSkeleton rows={3} />
        ) : projectsQuery.isError ? (
          <ErrorBanner
            error={projectsQuery.error}
            onRetry={() => void projectsQuery.refetch()}
          />
        ) : projects.length === 0 ? (
          <EmptyState
            title="No projects in this workspace yet."
            action={
              <Button
                type="button"
                variant="secondary"
                onClick={handleExploreSample}
              >
                Explore sample project
              </Button>
            }
          />
        ) : (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
            {projects.map((project) => {
              const targetRoute =
                project.status === "draft"
                  ? `/projects/${encodeURIComponent(project.id)}/import`
                  : `/projects/${encodeURIComponent(project.id)}`;
              return (
                <Card
                  key={project.id}
                  className="flex flex-col justify-between transition-all duration-200 hover:-translate-y-1.5 hover:border-amber hover:shadow-[0_0_32px_rgba(245,158,11,0.38),0_22px_48px_-12px_rgba(217,119,6,0.55)]"
                >
                  <CardHeader>
                    <div className="flex items-start justify-between gap-2">
                      <CardTitle>{project.name}</CardTitle>
                      <StatusBadge
                        tone={project.status === "draft" ? "info" : "success"}
                        icon={
                          project.status === "draft" ? (
                            <FileUp className="h-3 w-3" />
                          ) : (
                            <CheckCircle2 className="h-3 w-3" />
                          )
                        }
                      >
                        {project.status === "draft" ? "Draft" : "Active"}
                      </StatusBadge>
                    </div>
                    <p className="font-mono-num text-xs text-muted">
                      {project.timezone} · as of{" "}
                      {formatShortTime(project.as_of, project.timezone)}
                    </p>
                  </CardHeader>

                  <CardContent className="space-y-4">
                    <div className="flex flex-wrap items-center gap-2">
                      <StatusBadge
                        tone={
                          project.attention_count > 0 ? "amber" : "neutral"
                        }
                        icon={<AlertCircle className="h-3 w-3" />}
                      >
                        <span className="font-mono-num">
                          {project.attention_count}
                        </span>{" "}
                        {project.attention_count === 1
                          ? "attention item"
                          : "attention items"}
                      </StatusBadge>

                      <StatusBadge
                        tone={
                          project.settings.effective_auto_follow_ups
                            ? "amber"
                            : "neutral"
                        }
                        icon={<SlidersHorizontal className="h-3 w-3" />}
                      >
                        {formatAutomationDisplay(project.settings)}
                      </StatusBadge>
                    </div>

                    <div className="flex items-center justify-between border-t border-border pt-3">
                      <span className="text-xs text-muted">
                        {project.kind === "sample"
                          ? "Sample workspace"
                          : "Uploaded project"}
                      </span>
                      <Link
                        to={targetRoute}
                        className="inline-flex items-center gap-1.5 text-sm font-medium text-amber hover:text-amber-hover"
                      >
                        {project.status === "draft"
                          ? "Upload documents"
                          : "Open project"}
                        <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                      </Link>
                    </div>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        )}
      </main>
    </div>
  );
}
