import { useQueryClient } from "@tanstack/react-query";
import {
  createContext,
  useCallback,
  useContext,
  useRef,
  useState,
  useSyncExternalStore,
} from "react";
import { getAmberApi } from "@/api/client";
import { AmberError } from "@/api/errors";
import { sessionStore } from "@/api/sessionStore";
import type { Session } from "@/api/types";

interface SessionContextValue {
  session: Session | null;
  status: "idle" | "loading" | "authenticated" | "unauthenticated";
  ensureSession: () => Promise<Session | null>;
  refreshSession: () => Promise<Session | null>;
  signOut: () => Promise<void>;
}

const SessionContext = createContext<SessionContextValue | null>(null);

export function SessionProvider({ children }: { children: React.ReactNode }) {
  const queryClient = useQueryClient();
  const session = useSyncExternalStore(
    (cb) => sessionStore.subscribe(cb),
    () => sessionStore.get()
  );
  const [checkedOnce, setCheckedOnce] = useState(
    () => sessionStore.get() !== null
  );
  const [loading, setLoading] = useState(false);
  const inflightRef = useRef<Promise<Session | null> | null>(null);

  const refreshSession = useCallback(async (): Promise<Session | null> => {
    if (inflightRef.current) return inflightRef.current;
    setLoading(true);
    const promise = (async () => {
      try {
        const s = await getAmberApi().getSession();
        return s;
      } catch (err) {
        if (err instanceof AmberError && err.status === 401) {
          sessionStore.clear();
          return null;
        }
        return sessionStore.get();
      } finally {
        setCheckedOnce(true);
        setLoading(false);
        inflightRef.current = null;
      }
    })();
    inflightRef.current = promise;
    return promise;
  }, []);

  const ensureSession = useCallback(async (): Promise<Session | null> => {
    const existing = sessionStore.get();
    if (existing) {
      setCheckedOnce(true);
      return existing;
    }
    return refreshSession();
  }, [refreshSession]);

  const signOut = useCallback(async () => {
    try {
      await getAmberApi().logout();
    } finally {
      sessionStore.clear();
      queryClient.clear();
      setCheckedOnce(true);
    }
  }, [queryClient]);

  const status: SessionContextValue["status"] = loading
    ? "loading"
    : session
      ? "authenticated"
      : checkedOnce
        ? "unauthenticated"
        : "idle";

  return (
    <SessionContext.Provider
      value={{ session, status, ensureSession, refreshSession, signOut }}
    >
      {children}
    </SessionContext.Provider>
  );
}

export function useSession(): SessionContextValue {
  const ctx = useContext(SessionContext);
  if (!ctx) {
    throw new Error("useSession must be used inside SessionProvider");
  }
  return ctx;
}
