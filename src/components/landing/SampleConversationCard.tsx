import { Clock, ShieldCheck } from "lucide-react";
import { motion } from "motion/react";

export function SampleConversationCard() {
  return (
    <motion.aside
      aria-label="Sample conversation"
      whileHover={{ y: -8 }}
      transition={{ duration: 0.25, ease: [0.16, 1, 0.3, 1] }}
      className="w-full rounded-card border border-transparent bg-surface p-5 text-charcoal shadow-[0_0_40px_rgba(245,158,11,0.48),0_18px_46px_-8px_rgba(234,88,12,0.58)] transition-[border-color,box-shadow] duration-200 hover:border-amber/70 hover:shadow-[0_0_54px_rgba(245,158,11,0.68),0_24px_60px_-8px_rgba(234,88,12,0.78)] sm:p-6"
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
    </motion.aside>
  );
}
