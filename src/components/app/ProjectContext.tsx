import { createContext, useContext } from "react";
import type { Overview, Project, Supplier } from "@/api/types";

interface ProjectContextValue {
  workspaceId: string;
  project: Project;
  overview: Overview | undefined;
  suppliers: Array<Supplier>;
}

const ProjectContext = createContext<ProjectContextValue | null>(null);

export function ProjectProvider({
  value,
  children,
}: {
  value: ProjectContextValue;
  children: React.ReactNode;
}) {
  return (
    <ProjectContext.Provider value={value}>{children}</ProjectContext.Provider>
  );
}

export function useProjectContext(): ProjectContextValue {
  const ctx = useContext(ProjectContext);
  if (!ctx) {
    throw new Error("useProjectContext must be used inside ProjectLayout");
  }
  return ctx;
}
