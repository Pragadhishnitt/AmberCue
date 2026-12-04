import { useQuery } from "@tanstack/react-query";
import {
  AlertCircle,
  CheckSquare,
  FileUp,
  FolderKanban,
  Key,
  LayoutDashboard,
  LogOut,
  Menu,
  MessageSquare,
  Package,
  Settings,
  SlidersHorizontal,
  Truck,
  Users,
} from "lucide-react";
import { useState } from "react";
import {
  Link,
  NavLink,
  Outlet,
  useNavigate,
  useParams,
} from "react-router-dom";
import { getAmberApi } from "@/api/client";
import { AmberError } from "@/api/errors";
import { queryKeys } from "@/api/queryKeys";
import { BackgroundVideo } from "@/components/landing/BackgroundVideo";
import { BrandWordmark } from "@/components/landing/BrandMark";
import { StatusBadge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { ErrorBanner, LoadingSkeleton } from "@/components/ui/state-panels";
import { AmberPanel } from "@/features/amber-panel/AmberPanel";
import { useProjectEvents } from "@/features/amber-panel/useProjectEvents";
import { useSession } from "@/features/auth/SessionContext";
import { EvidenceDrawer } from "@/features/evidence/EvidenceDrawer";
import { cn } from "@/lib/cn";
import { formatAutomationDisplay, formatShortTime } from "@/lib/format";
import { ProjectProvider } from "./ProjectContext";

const NAV_ITEMS = [
  { to: "", label: "Overview", icon: LayoutDashboard, end: true },
  { to: "/reviews", label: "Reviews", icon: CheckSquare, end: false },
  { to: "/orders", label: "Orders", icon: Package, end: false },
  { to: "/suppliers", label: "Suppliers", icon: Users, end: false },
  { to: "/deliveries", label: "Deliveries", icon: Truck, end: false },
  { to: "/import", label: "Import", icon: FileUp, end: false },
  { to: "/settings", label: "Settings", icon: Settings, end: false },
  { to: "/integrations", label: "Integrations", icon: Key, end: false },
] as const;

export function ProjectLayout() {
  const { projectId } = useParams<{ projectId: string }>();
  const navigate = useNavigate();
  const { session, signOut, refreshSession } = useSession();
  const workspaceId = session?.workspace_id ?? "default";

  const [mobileNavOpen, setMobileNavOpen] = useState(false);
  const [mobileAmberOpen, setMobileAmberOpen] = useState(false);

  const projectsQuery = useQuery({
    queryKey: queryKeys.projects(workspaceId),
    queryFn: () => getAmberApi().listProjects(),
    enabled: Boolean(session),
  });

  const projectQuery = useQuery({
    queryKey: queryKeys.project(workspaceId, projectId ?? ""),
    queryFn: () => getAmberApi().getProject({ project_id: projectId ?? "" }),
    enabled: Boolean(session && projectId),
  });

  const overviewQuery = useQuery({
    queryKey: queryKeys.overview(workspaceId, projectId ?? ""),
    queryFn: () => getAmberApi().getOverview({ project_id: projectId ?? "" }),
    enabled: Boolean(session && projectId),
  });

  const suppliersQuery = useQuery({
    queryKey: queryKeys.suppliers(workspaceId, projectId ?? ""),
    queryFn: () => getAmberApi().listSuppliers({ project_id: projectId ?? "" }),
    enabled: Boolean(session && projectId),
  });

  const activeProject = overviewQuery.data?.project ?? projectQuery.data;

  const { trail, activeRun, setActiveRun, transportMode, trackRun } =
    useProjectEvents({
      workspaceId,
      projectId,
      initialCursor: overviewQuery.data?.cursor,
      enabled: Boolean(session && projectId && overviewQuery.data !== undefined),
    });

  const handleSignOut = async () => {
    await signOut();
    navigate("/");
  };

  if (!projectId) {
    return null;
  }

  if (projectQuery.isLoading && !activeProject) {
    return (
      <div className="relative min-h-screen overflow-hidden bg-[#0e0c10] p-6">
        <BackgroundVideo />
        <div className="relative z-10 mx-auto max-w-5xl">
          <LoadingSkeleton rows={4} />
        </div>
      </div>
    );
  }

  if (projectQuery.isError && !activeProject) {
    const err = projectQuery.error;
    const isNotFound = err instanceof AmberError && err.status === 404;
    return (
      <div className="relative min-h-screen overflow-hidden bg-[#0e0c10] p-6">
        <BackgroundVideo />
        <div className="relative z-10 mx-auto max-w-2xl space-y-4">
          <ErrorBanner
            error={err}
            onRetry={() => void projectQuery.refetch()}
            onRefreshSession={() => void refreshSession()}
          />
          <Link
            to="/projects"
            className="inline-flex items-center gap-2 text-sm font-medium text-amber hover:text-amber-hover"
          >
            <FolderKanban className="h-4 w-4" aria-hidden="true" />
            {isNotFound ? "Back to Projects" : "View all projects"}
          </Link>
        </div>
      </div>
    );
  }

  if (!activeProject) {
    return null;
  }

  const projectsList = projectsQuery.data ?? [activeProject];
  const pendingReviews = overviewQuery.data?.pending_reviews ?? 0;
  const suppliers = suppliersQuery.data ?? [];

  const renderNavLinks = (onNavigate?: () => void) => (
    <nav aria-label="Project navigation" className="space-y-1">
      {NAV_ITEMS.map((item) => {
        const Icon = item.icon;
        const target = `/projects/${encodeURIComponent(projectId)}${item.to}`;
        return (
          <NavLink
            key={item.label}
            to={target}
            end={item.end}
            onClick={onNavigate}
            className={({ isActive }) =>
              cn(
                "flex items-center justify-between gap-2 rounded-control px-3 py-2 text-sm font-medium transition-colors",
                isActive
                  ? "bg-amber/20 text-amber-300"
                  : "text-ivory/80 hover:bg-white/10 hover:text-ivory"
              )
            }
          >
            <span className="flex items-center gap-2.5">
              <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
              <span>{item.label}</span>
            </span>
            {item.label === "Reviews" && pendingReviews > 0 && (
              <span className="font-mono-num rounded-control border border-amber-border bg-surface px-1.5 py-0.5 text-[11px] font-semibold text-amber">
                {pendingReviews}
              </span>
            )}
          </NavLink>
        );
      })}
    </nav>
  );

  const renderSidebarHeader = () => (
    <div className="space-y-3 border-b border-white/[0.06] p-4">
      <div className="flex items-center justify-between">
        <Link to="/projects" className="inline-flex items-center rounded-control">
          <BrandWordmark dark />
        </Link>
      </div>

      <div className="space-y-1.5">
        <label
          htmlFor="project-selector"
          className="text-[11px] font-medium uppercase tracking-wider text-ivory/60"
        >
          Active project
        </label>
        <Select
          value={projectId}
          onValueChange={(nextId) => {
            setMobileNavOpen(false);
            navigate(`/projects/${encodeURIComponent(nextId)}`);
          }}
        >
          <SelectTrigger
            id="project-selector"
            aria-label="Select project"
            className="border-white/15 bg-white/[0.06] text-ivory"
          >
            <SelectValue placeholder="Choose project" />
          </SelectTrigger>
          <SelectContent>
            {projectsList.map((p) => (
              <SelectItem key={p.id} value={p.id}>
                {p.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div className="space-y-1.5">
        <StatusBadge
          tone={
            activeProject.settings.effective_auto_follow_ups
              ? "amber"
              : "neutral"
          }
          icon={<SlidersHorizontal className="h-3 w-3" />}
          className="w-full justify-start"
        >
          {formatAutomationDisplay(activeProject.settings)}
        </StatusBadge>
        <p className="font-mono-num text-[11px] text-ivory/60">
          As of {formatShortTime(activeProject.as_of, activeProject.timezone)} ·
          Rev {activeProject.evidence_revision}
        </p>
      </div>
    </div>
  );

  return (
    <ProjectProvider
      value={{
        workspaceId,
        project: activeProject,
        overview: overviewQuery.data,
        suppliers,
      }}
    >
      <div className="relative min-h-screen flex flex-col lg:h-screen lg:flex-row lg:overflow-hidden bg-[#0e0c10] text-ivory">
        <BackgroundVideo />

        {/* Mobile top header */}
        <header className="relative z-10 flex items-center justify-between border-b border-white/[0.06] bg-white/[0.03] px-4 py-2.5 backdrop-blur-md lg:hidden">
          <div className="flex items-center gap-2 min-w-0">
            <Button
              type="button"
              variant="ghost"
              size="icon"
              aria-label="Open navigation menu"
              onClick={() => setMobileNavOpen(true)}
            >
              <Menu className="h-5 w-5" />
            </Button>
            <div className="min-w-0">
              <p className="truncate text-sm font-semibold text-ivory">
                {activeProject.name}
              </p>
              <p className="truncate text-[11px] text-ivory/65">
                {formatAutomationDisplay(activeProject.settings)}
              </p>
            </div>
          </div>

          <Button
            type="button"
            variant="secondary"
            size="sm"
            onClick={() => setMobileAmberOpen(true)}
          >
            <MessageSquare className="h-4 w-4 text-amber" aria-hidden="true" />
            Amber
          </Button>
        </header>

        {/* Desktop Left Navigation */}
        <aside className="relative z-10 hidden lg:flex lg:w-64 lg:shrink-0 lg:flex-col border-r border-white/[0.06] bg-white/[0.02] backdrop-blur-sm">
          {renderSidebarHeader()}
          <div className="flex-1 overflow-y-auto p-3">{renderNavLinks()}</div>
          <div className="border-t border-white/[0.06] p-3 space-y-2">
            <Link
              to="/projects"
              className="flex items-center gap-2 rounded-control px-3 py-1.5 text-xs font-medium text-ivory/65 hover:bg-white/10 hover:text-ivory"
            >
              <FolderKanban className="h-3.5 w-3.5" aria-hidden="true" />
              All projects
            </Link>
            <button
              type="button"
              onClick={handleSignOut}
              className="flex w-full items-center gap-2 rounded-control px-3 py-1.5 text-xs font-medium text-ivory/65 hover:bg-white/10 hover:text-ivory"
            >
              <LogOut className="h-3.5 w-3.5" aria-hidden="true" />
              Sign out ({session?.username})
            </button>
          </div>
        </aside>

        {/* Centre Workspace */}
        <main className="relative z-10 flex-1 overflow-y-auto p-4 sm:p-6">
          <div className="mx-auto max-w-4xl space-y-6">
            {/* Project banner */}
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.06] pb-4">
              <div className="flex flex-wrap items-center gap-2.5">
                <h1 className="bg-gradient-to-r from-ivory via-amber-200 to-amber-400 bg-clip-text text-xl font-semibold tracking-tight text-transparent">
                  {activeProject.name}
                </h1>
                <StatusBadge
                  tone={
                    activeProject.settings.effective_auto_follow_ups
                      ? "amber"
                      : "neutral"
                  }
                  icon={<SlidersHorizontal className="h-3 w-3" />}
                >
                  {formatAutomationDisplay(activeProject.settings)}
                </StatusBadge>
                {activeProject.kind === "sample" && (
                  <StatusBadge
                    tone="info"
                    icon={<AlertCircle className="h-3 w-3" />}
                  >
                    Simulated sample
                  </StatusBadge>
                )}
              </div>

              <span className="font-mono-num text-xs text-ivory/65">
                {activeProject.timezone}
              </span>
            </div>

            <div className="text-ivory">
              <Outlet />
            </div>
          </div>
        </main>

        {/* Desktop Right Amber Panel */}
        <aside className="relative z-10 hidden lg:block lg:w-96 lg:shrink-0 border-l border-white/[0.06] bg-white/[0.02] text-ivory backdrop-blur-sm">
          <AmberPanel
            workspaceId={workspaceId}
            project={activeProject}
            suppliers={suppliers}
            trail={trail}
            activeRun={activeRun}
            setActiveRun={setActiveRun}
            transportMode={transportMode}
            trackRun={trackRun}
          />
        </aside>

        {/* Mobile Navigation Sheet */}
        <Dialog open={mobileNavOpen} onOpenChange={setMobileNavOpen}>
          <DialogContent side="right" className="max-w-xs">
            <DialogHeader className="sr-only">
              <DialogTitle>Project navigation</DialogTitle>
            </DialogHeader>
            {renderSidebarHeader()}
            <div className="flex-1 overflow-y-auto p-3">
              {renderNavLinks(() => setMobileNavOpen(false))}
            </div>
            <div className="border-t border-border p-3 space-y-2">
              <Link
                to="/projects"
                onClick={() => setMobileNavOpen(false)}
                className="flex items-center gap-2 rounded-control px-3 py-1.5 text-xs font-medium text-muted hover:bg-surface-subtle hover:text-charcoal"
              >
                <FolderKanban className="h-3.5 w-3.5" aria-hidden="true" />
                All projects
              </Link>
              <button
                type="button"
                onClick={() => {
                  setMobileNavOpen(false);
                  void handleSignOut();
                }}
                className="flex w-full items-center gap-2 rounded-control px-3 py-1.5 text-xs font-medium text-muted hover:bg-surface-subtle hover:text-charcoal"
              >
                <LogOut className="h-3.5 w-3.5" aria-hidden="true" />
                Sign out
              </button>
            </div>
          </DialogContent>
        </Dialog>

        {/* Mobile Amber Sheet */}
        <Dialog open={mobileAmberOpen} onOpenChange={setMobileAmberOpen}>
          <DialogContent side="right" className="max-w-md">
            <DialogHeader className="sr-only">
              <DialogTitle>Amber panel</DialogTitle>
            </DialogHeader>
            <AmberPanel
              workspaceId={workspaceId}
              project={activeProject}
              suppliers={suppliers}
              trail={trail}
              activeRun={activeRun}
              setActiveRun={setActiveRun}
              transportMode={transportMode}
              trackRun={trackRun}
            />
          </DialogContent>
        </Dialog>

        <EvidenceDrawer timezone={activeProject.timezone} />
      </div>
    </ProjectProvider>
  );
}
