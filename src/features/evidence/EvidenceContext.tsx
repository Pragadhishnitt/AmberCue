import {
  createContext,
  useCallback,
  useContext,
  useState,
} from "react";
import type { SourceRef } from "@/api/types";

interface EvidenceRequest {
  projectId: string;
  evidenceId: string;
  inlineSource?: SourceRef;
}

interface EvidenceContextValue {
  active: EvidenceRequest | null;
  openEvidence: (
    projectId: string,
    evidenceId: string,
    inlineSource?: SourceRef
  ) => void;
  closeEvidence: () => void;
}

const EvidenceContext = createContext<EvidenceContextValue | null>(null);

export function EvidenceProvider({ children }: { children: React.ReactNode }) {
  const [active, setActive] = useState<EvidenceRequest | null>(null);

  const openEvidence = useCallback(
    (projectId: string, evidenceId: string, inlineSource?: SourceRef) => {
      setActive({ projectId, evidenceId, inlineSource });
    },
    []
  );

  const closeEvidence = useCallback(() => {
    setActive(null);
  }, []);

  return (
    <EvidenceContext.Provider value={{ active, openEvidence, closeEvidence }}>
      {children}
    </EvidenceContext.Provider>
  );
}

export function useEvidenceDrawer(): EvidenceContextValue {
  const ctx = useContext(EvidenceContext);
  if (!ctx) {
    throw new Error("useEvidenceDrawer must be used inside EvidenceProvider");
  }
  return ctx;
}
