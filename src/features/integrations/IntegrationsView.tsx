import { zodResolver } from "@hookform/resolvers/zod";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, Copy, Key, ShieldCheck, Trash2 } from "lucide-react";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { z } from "zod";
import { getAmberApi } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import type { Token, TokenInfo } from "@/api/types";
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
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  EmptyState,
  ErrorBanner,
  LoadingSkeleton,
} from "@/components/ui/state-panels";
import { formatDateTime } from "@/lib/format";

const tokenSchema = z.object({
  label: z.string().trim().min(1, "Enter a token label"),
});

type TokenFormValues = z.infer<typeof tokenSchema>;

export function IntegrationsView() {
  const { workspaceId, project } = useProjectContext();
  const queryClient = useQueryClient();

  const [issuedToken, setIssuedToken] = useState<Token | null>(null);
  const [copied, setCopied] = useState(false);
  const [revokeTarget, setRevokeTarget] = useState<TokenInfo | null>(null);
  const [actionError, setActionError] = useState<unknown>(null);

  const tokensQuery = useQuery({
    queryKey: queryKeys.tokens(workspaceId, project.id),
    queryFn: () => getAmberApi().listTokens({ project_id: project.id }),
  });

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<TokenFormValues>({
    resolver: zodResolver(tokenSchema),
    defaultValues: { label: "" },
  });

  const onIssue = async (values: TokenFormValues) => {
    setActionError(null);
    try {
      const token = await getAmberApi().issueToken({
        project_id: project.id,
        body: { label: values.label },
      });
      reset();
      setCopied(false);
      setIssuedToken(token);
      await queryClient.invalidateQueries({
        queryKey: queryKeys.tokens(workspaceId, project.id),
      });
    } catch (err) {
      setActionError(err);
    }
  };

  const handleCopyToken = async () => {
    if (!issuedToken) return;
    try {
      await navigator.clipboard.writeText(issuedToken.bearer_token);
      setCopied(true);
      toast.success("Bearer token copied");
    } catch {
      toast.error("Copy failed; select and copy the token manually.");
    }
  };

  const handleConfirmRevoke = async () => {
    if (!revokeTarget) return;
    const target = revokeTarget;
    setRevokeTarget(null);
    setActionError(null);
    try {
      await getAmberApi().revokeToken({
        project_id: project.id,
        token_id: target.id,
      });
      await queryClient.invalidateQueries({
        queryKey: queryKeys.tokens(workspaceId, project.id),
      });
      toast.success(`Revoked token "${target.label}"`);
    } catch (err) {
      setActionError(err);
    }
  };

  const tokens = tokensQuery.data ?? [];

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-base font-semibold text-ivory">
          Cue MCP integration tokens
        </h2>
        <p className="text-sm text-ivory/70">
          Project-scoped bearer tokens for external Streamable HTTP MCP clients
          reading Cue specialists.
        </p>
      </div>

      {actionError !== null && <ErrorBanner error={actionError} />}

      <Card>
        <CardHeader>
          <CardTitle>Issue integration token</CardTitle>
          <CardDescription>
            Bearer secrets are displayed once at creation and cannot be
            retrieved later.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form
            onSubmit={handleSubmit(onIssue)}
            className="flex flex-wrap items-end gap-3"
          >
            <div className="flex-1 min-w-[220px] space-y-1.5">
              <Label htmlFor="token-label">Token label</Label>
              <Input
                id="token-label"
                placeholder="e.g. Local Cue MCP Inspector"
                {...register("label")}
                aria-invalid={Boolean(errors.label)}
              />
              {errors.label && (
                <p className="text-xs text-danger">{errors.label.message}</p>
              )}
            </div>
            <Button type="submit" disabled={isSubmitting}>
              <Key className="h-4 w-4" aria-hidden="true" />
              {isSubmitting ? "Issuing..." : "Issue token"}
            </Button>
          </form>
        </CardContent>
      </Card>

      <div className="space-y-3">
        <h3 className="text-sm font-semibold text-ivory">Active &amp; revoked tokens</h3>
        {tokensQuery.isLoading ? (
          <LoadingSkeleton rows={2} />
        ) : tokensQuery.isError ? (
          <ErrorBanner
            error={tokensQuery.error}
            onRetry={() => void tokensQuery.refetch()}
          />
        ) : tokens.length === 0 ? (
          <EmptyState title="No integration tokens issued for this project." />
        ) : (
          <div className="divide-y divide-border rounded-card border border-border bg-surface">
            {tokens.map((tok) => {
              const revoked = Boolean(tok.revoked_at);
              return (
                <div
                  key={tok.id}
                  className="flex flex-wrap items-center justify-between gap-3 p-4 text-sm"
                >
                  <div className="space-y-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="font-medium text-charcoal">
                        {tok.label}
                      </span>
                      <StatusBadge
                        tone={revoked ? "neutral" : "success"}
                        icon={<ShieldCheck className="h-3 w-3" />}
                      >
                        {revoked ? "Revoked" : "Active"}
                      </StatusBadge>
                    </div>
                    <p className="font-mono-num text-xs text-muted">
                      ID: {tok.id} · Created{" "}
                      {formatDateTime(tok.created_at, project.timezone)}
                      {tok.revoked_at
                        ? ` · Revoked ${formatDateTime(tok.revoked_at, project.timezone)}`
                        : ""}
                    </p>
                  </div>

                  {!revoked && (
                    <Button
                      type="button"
                      size="sm"
                      variant="outline"
                      onClick={() => setRevokeTarget(tok)}
                    >
                      <Trash2 className="h-3.5 w-3.5 text-danger" aria-hidden="true" />
                      Revoke
                    </Button>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Show secret ONCE modal */}
      <Dialog
        open={Boolean(issuedToken)}
        onOpenChange={(open) => {
          if (!open) setIssuedToken(null);
        }}
      >
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Copy your project bearer token</DialogTitle>
            <DialogDescription>
              This secret is shown once for{" "}
              <strong className="text-charcoal">{issuedToken?.label}</strong>.
              Store it securely before closing.
            </DialogDescription>
          </DialogHeader>

          {issuedToken && (
            <div className="mt-4 space-y-4">
              <div className="rounded-control border border-amber-border bg-ivory p-3 font-mono-num text-xs break-all text-charcoal">
                {issuedToken.bearer_token}
              </div>

              <div className="flex justify-end gap-2">
                <Button
                  type="button"
                  variant="secondary"
                  onClick={handleCopyToken}
                >
                  {copied ? (
                    <>
                      <Check className="h-4 w-4 text-success" aria-hidden="true" />
                      Copied
                    </>
                  ) : (
                    <>
                      <Copy className="h-4 w-4" aria-hidden="true" />
                      Copy
                    </>
                  )}
                </Button>
                <Button type="button" onClick={() => setIssuedToken(null)}>
                  Done
                </Button>
              </div>
            </div>
          )}
        </DialogContent>
      </Dialog>

      <AlertDialog
        open={Boolean(revokeTarget)}
        onOpenChange={(open) => {
          if (!open) setRevokeTarget(null);
        }}
      >
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Revoke integration token?</AlertDialogTitle>
            <AlertDialogDescription>
              Any external Cue MCP client using{" "}
              <strong className="text-charcoal">{revokeTarget?.label}</strong>{" "}
              will lose access immediately.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel onClick={() => setRevokeTarget(null)}>
              Cancel
            </AlertDialogCancel>
            <AlertDialogAction variant="danger" onClick={handleConfirmRevoke}>
              Revoke token
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}
