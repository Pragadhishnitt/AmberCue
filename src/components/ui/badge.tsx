import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/cn";

const badgeVariants = cva(
  "inline-flex items-center gap-1.5 rounded-control border px-2 py-0.5 text-xs font-medium leading-5",
  {
    variants: {
      tone: {
        neutral: "border-border bg-surface-subtle text-charcoal",
        amber: "border-amber-border bg-amber-tint text-amber",
        success: "border-success/25 bg-success-tint text-success",
        danger: "border-danger/25 bg-danger-tint text-danger",
        info: "border-info/25 bg-info-tint text-info",
      },
    },
    defaultVariants: {
      tone: "neutral",
    },
  }
);

export interface StatusBadgeProps
  extends React.HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> {
  icon: React.ReactNode;
}

/**
 * Status is always icon + text, never color alone.
 */
export function StatusBadge({
  tone,
  icon,
  children,
  className,
  ...props
}: StatusBadgeProps) {
  return (
    <span className={cn(badgeVariants({ tone }), className)} {...props}>
      <span aria-hidden="true" className="inline-flex shrink-0 items-center">
        {icon}
      </span>
      <span>{children}</span>
    </span>
  );
}
