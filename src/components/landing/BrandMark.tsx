import { cn } from "@/lib/cn";

export function AmberMark({ className }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 28 28"
      fill="none"
      aria-hidden="true"
      className={cn("h-7 w-7 shrink-0", className)}
    >
      <rect
        x="1"
        y="1"
        width="26"
        height="26"
        rx="6"
        className="fill-ivory stroke-border-strong"
        strokeWidth="1.5"
      />
      <path
        d="M8.5 20.5L14 7.5L19.5 20.5H16.6L14 14.1L11.4 20.5H8.5Z"
        fill="#B45309"
      />
      <rect x="12.75" y="18" width="2.5" height="2.5" rx="0.5" fill="#1B1B1D" />
    </svg>
  );
}

export function BrandWordmark({
  dark = false,
  size = "md",
  className,
}: {
  dark?: boolean;
  size?: "md" | "lg";
  className?: string;
}) {
  return (
    <span className={cn("inline-flex items-center gap-2.5", className)}>
      <AmberMark className={size === "lg" ? "h-9 w-9" : undefined} />
      <span
        className={cn(
          "font-semibold tracking-tight",
          size === "lg" ? "text-xl" : "text-base",
          dark ? "text-ivory" : "text-charcoal"
        )}
      >
        Amber Cue
      </span>
    </span>
  );
}
