import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useMemo } from "react";
import { RouterProvider } from "react-router-dom";
import { Toaster } from "sonner";
import { AmberError } from "./api/errors";
import { SessionProvider } from "./features/auth/SessionContext";
import { EvidenceProvider } from "./features/evidence/EvidenceContext";
import { createAppRouter } from "./router";

export function createAppQueryClient() {
  return new QueryClient({
    defaultOptions: {
      queries: {
        retry: (failureCount, error) => {
          if (error instanceof AmberError) {
            return error.status === 503 && failureCount < 1;
          }
          return failureCount < 1;
        },
        staleTime: 10_000,
        refetchOnWindowFocus: false,
      },
    },
  });
}

export function App({
  queryClient: providedClient,
}: {
  queryClient?: QueryClient;
}) {
  const queryClient = useMemo(
    () => providedClient ?? createAppQueryClient(),
    [providedClient]
  );
  const router = useMemo(() => createAppRouter(), []);

  return (
    <QueryClientProvider client={queryClient}>
      <SessionProvider>
        <EvidenceProvider>
          <RouterProvider router={router} />
          <Toaster position="bottom-right" richColors={false} />
        </EvidenceProvider>
      </SessionProvider>
    </QueryClientProvider>
  );
}
