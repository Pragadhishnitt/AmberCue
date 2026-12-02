import { AlertTriangle, Check, Copy, RefreshCw } from "lucide-react";
import { useState } from "react";
import { toAmberError } from "@/api/errors";
import { Button } from "./button";
import { Skeleton } from "./skeleton";

export function LoadingSkeleton({ rows = 3 }: { rows?: number }) {
  return (
    <div className="space-y-3" aria-busy="true" aria-label="Loading content">
      {Array.from({ length: rows }).map((_, i) => (
        <div
          key={i}
          className="rounded-card border border-border bg-surface p-4 space-y-2.5"
        >
          <Skeleton className="h-4 w-1/3" />
          <Skeleton className="h-3.5 w-3/4" />
          <Skeleton className="h-3.5 w-1/2" />
        </div>
      ))}
    </div>
  );
}

export function EmptyState({
  title,
  action,
}: {
  title: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="rounded-card border border-border bg-surface p-6 text-sm text-muted flex flex-wrap items-center justify-between gap-4">
      <p className="m-0">{title}</p>
      {action}
    </div>
  );
}

export function ErrorBanner({
  error,
  onRetry,
  onRefreshSession,
}: {
  error: unknown;
  onRetry?: () => void;
  onRefreshSession?: () => void;
}) {
  const amberErr = toAmberError(error);
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(amberErr.toDetailsText());
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      // Clipboard may be unavailable in restricted contexts
    }
  };

  return (
    <div
      role="alert"
      className="rounded-card border border-danger/30 bg-danger-tint p-4 text-sm text-charcoal space-y-3"
    >
      <div className="flex items-start gap-2.5">
        <AlertTriangle className="h-4 w-4 text-danger shrink-0 mt-0.5" />
        <div className="space-y-1 flex-1 min-w-0">
          <p className="font-medium text-danger">{amberErr.message}</p>
          {amberErr.field_errors.length > 0 && (
            <ul className="list-disc pl-5 text-xs text-charcoal space-y-0.5">
              {amberErr.field_errors.map((fe, idx) => (
                <li key={`${fe.path}-${idx}`}>
                  <span className="font-mono-num">{fe.path}</span>: {fe.message}
                </li>
              ))}
            </ul>
          )}
          <p className="text-xs text-muted font-mono-num">
            {amberErr.code} · request {amberErr.request_id}
          </p>
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-2">
        {amberErr.status === 403 && onRefreshSession && (
          <Button
            type="button"
            variant="secondary"
            size="sm"
            onClick={onRefreshSession}
          >
            <RefreshCw className="h-3.5 w-3.5" />
            Refresh session
          </Button>
        )}
        {onRetry && (amberErr.retryable || amberErr.status === 503 || amberErr.status === 403) && (
          <Button
            type="button"
            variant="secondary"
            size="sm"
            onClick={onRetry}
          >
            <RefreshCw className="h-3.5 w-3.5" />
            Retry
          </Button>
        )}
        <Button
          type="button"
          variant="ghost"
          size="sm"
          onClick={handleCopy}
          className="text-muted"
        >
          {copied ? (
            <>
              <Check className="h-3.5 w-3.5 text-success" />
              Copied
            </>
          ) : (
            <>
              <Copy className="h-3.5 w-3.5" />
              Copy details
            </>
          )}
        </Button>
      </div>
    </div>
  );
}
