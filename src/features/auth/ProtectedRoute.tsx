import { useEffect } from "react";
import { Navigate, Outlet, useLocation } from "react-router-dom";
import { LoadingSkeleton } from "@/components/ui/state-panels";
import { useSession } from "./SessionContext";

export function ProtectedRoute() {
  const { status, session, ensureSession } = useSession();
  const location = useLocation();

  useEffect(() => {
    if (!session && status === "idle") {
      void ensureSession();
    }
  }, [ensureSession, session, status]);

  if (status === "idle" || status === "loading") {
    return (
      <div className="min-h-screen bg-ivory p-6">
        <div className="mx-auto max-w-4xl">
          <LoadingSkeleton rows={3} />
        </div>
      </div>
    );
  }

  if (status === "unauthenticated" && !session) {
    return <Navigate to="/sign-in" replace state={{ from: location.pathname }} />;
  }

  return <Outlet />;
}
