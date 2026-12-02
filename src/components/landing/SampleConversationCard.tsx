import { Clock, ShieldCheck } from "lucide-react";

export function SampleConversationCard() {
  return (
    <aside
      aria-label="Sample conversation"
      className="w-full rounded-card border border-border bg-surface p-5 text-charcoal shadow-soft sm:p-6"
    >
      <div className="flex items-center justify-between gap-3 border-b border-border pb-3.5">
        <span className="inline-flex items-center gap-1.5 text-xs font-medium uppercase tracking-wider text-muted">
          <Clock className="h-3.5 w-3.5 text-amber" aria-hidden="true" />
          Sample conversation
        </span>
        <span className="font-mono-num rounded-control border border-amber-border bg-amber-tint px-2 py-0.5 text-xs font-medium text-amber">
          CH-01
        </span>
      </div>

      <div className="mt-4 space-y-4 text-sm leading-relaxed">
        <div className="rounded-control border border-border bg-ivory p-3.5">
          <p className="text-xs font-medium uppercase tracking-wide text-muted">
            Supplier
          </p>
          <p className="mt-1 text-charcoal">
            “Targeting{" "}
            <mark className="rounded-[4px] bg-amber-tint px-1 py-0.5 font-mono-num font-medium text-amber">
              Friday
            </mark>{" "}
            for{" "}
            <mark className="rounded-[4px] bg-amber-tint px-1 py-0.5 font-mono-num font-medium text-amber">
              CH-01
            </mark>
            .”
          </p>
        </div>

        <div className="rounded-control border border-amber-border bg-surface p-3.5">
          <div className="flex items-center justify-between gap-2">
            <p className="text-xs font-medium uppercase tracking-wide text-amber">
              Amber
            </p>
            <span className="inline-flex items-center gap-1 text-xs text-muted">
              <ShieldCheck
                className="h-3.5 w-3.5 text-amber"
                aria-hidden="true"
              />
              Draft for approval
            </span>
          </div>
          <p className="mt-1 text-charcoal">
            “Does{" "}
            <mark className="rounded-[4px] bg-amber-tint px-1 py-0.5 font-mono-num font-medium text-amber">
              Friday
            </mark>{" "}
            mean the chiller leaves your factory or arrives before our{" "}
            <mark className="rounded-[4px] bg-amber-tint px-1 py-0.5 font-mono-num font-medium text-amber">
              9 a.m.
            </mark>{" "}
            lift?”
          </p>
        </div>
      </div>

      <div className="mt-4 flex items-center justify-between border-t border-border pt-3 text-xs text-muted">
        <span>Decision: crane rebooking</span>
        <span className="font-mono-num text-charcoal">Cutoff Wed 12:00</span>
      </div>
    </aside>
  );
}
