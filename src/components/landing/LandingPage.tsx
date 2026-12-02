import { ArrowRight, CheckCircle2, FileText, Search } from "lucide-react";
import { MotionConfig, motion } from "motion/react";
import { Link } from "react-router-dom";
import { sessionStore } from "@/api/sessionStore";
import { BackgroundVideo } from "./BackgroundVideo";
import { BrandWordmark } from "./BrandMark";
import { HeroStage } from "./HeroStage";
import { SampleConversationCard } from "./SampleConversationCard";

const HOW_IT_WORKS_STEPS = [
  {
    number: "01",
    title: "Import project documents",
    description:
      "Upload purchase orders, site schedules and supplier updates. Every claim keeps its page, row or message link.",
    icon: FileText,
  },
  {
    number: "02",
    title: "Amber finds what is unclear",
    description:
      "Compare supplier dates against lift, rigging and startup deadlines to surface the decision that expires soonest.",
    icon: Search,
  },
  {
    number: "03",
    title: "You approve the question",
    description:
      "Inspect cited evidence and send the exact wording to the responsible contact, or pause and correct anytime.",
    icon: CheckCircle2,
  },
] as const;

export function LandingPage() {
  // Zero API calls on /: only read in-memory session if already signed in
  const activeSession = sessionStore.get();
  const currentYear = new Date().getFullYear();

  return (
    <MotionConfig reducedMotion="user">
      <div className="min-h-screen flex flex-col bg-ivory text-charcoal">
        <header className="border-b border-border bg-ivory">
          <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3.5 sm:px-6">
            <Link
              to="/"
              className="inline-flex items-center rounded-control focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-amber"
            >
              <BrandWordmark />
            </Link>

            {activeSession && (
              <Link
                to="/projects"
                className="inline-flex items-center gap-1.5 rounded-control border border-border bg-surface px-3 py-1.5 text-sm font-medium text-charcoal hover:bg-surface-subtle"
              >
                Continue to Projects
                <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
              </Link>
            )}
          </div>
        </header>

        <main className="flex-1">
          <section className="relative overflow-hidden border-b border-border bg-[#181715] text-ivory">
            <BackgroundVideo />

            <div className="relative z-10 mx-auto max-w-6xl px-4 py-14 sm:px-6 sm:py-20 lg:py-24">
              <div className="grid grid-cols-1 items-center gap-10 lg:grid-cols-12 lg:gap-12">
                {/* Left half: Headline, supporting line, and primary CTA first on mobile */}
                <motion.div
                  initial={{ opacity: 1, y: 12 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.65, ease: [0.16, 1, 0.3, 1] }}
                  className="lg:col-span-6 space-y-6"
                >
                  <h1
                    className="font-display font-normal text-ivory"
                    style={{
                      fontSize: "clamp(2.5rem, 5vw, 4.25rem)",
                      lineHeight: 1.05,
                      letterSpacing: "-0.02em",
                    }}
                  >
                    Will it arrive? Will it be ready to work?
                  </h1>

                  <p className="max-w-xl text-base leading-relaxed text-ivory/90 sm:text-lg">
                    Amber Cue helps procurement teams ask the right person the
                    right question before a delivery or startup decision is due.
                  </p>

                  <div className="pt-1">
                    <Link
                      to="/sign-in"
                      className="inline-flex items-center gap-2 rounded-control bg-amber px-6 py-3 text-sm font-medium text-white shadow-soft transition-colors duration-150 hover:bg-amber-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ivory focus-visible:ring-offset-2 focus-visible:ring-offset-[#181715]"
                    >
                      Start now
                      <ArrowRight className="h-4 w-4" aria-hidden="true" />
                    </Link>
                  </div>
                </motion.div>

                {/* Right half: Opaque Sample conversation card */}
                <motion.div
                  initial={{ opacity: 1, y: 16 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{
                    duration: 0.7,
                    delay: 0.08,
                    ease: [0.16, 1, 0.3, 1],
                  }}
                  className="lg:col-span-6 space-y-5"
                >
                  <HeroStage />
                  <SampleConversationCard />
                </motion.div>
              </div>
            </div>
          </section>

          <section
            aria-labelledby="how-it-works-heading"
            className="mx-auto max-w-6xl px-4 py-12 sm:px-6 sm:py-16"
          >
            <h2
              id="how-it-works-heading"
              className="text-xs font-semibold uppercase tracking-wider text-muted"
            >
              How it works
            </h2>

            <div className="mt-5 grid grid-cols-1 gap-5 md:grid-cols-3">
              {HOW_IT_WORKS_STEPS.map((step, index) => {
                const Icon = step.icon;
                return (
                  <motion.div
                    key={step.number}
                    initial={{ opacity: 0, y: 12 }}
                    whileInView={{ opacity: 1, y: 0 }}
                    viewport={{ once: true, amount: 0.3 }}
                    transition={{
                      duration: 0.65,
                      delay: index * 0.08,
                      ease: [0.16, 1, 0.3, 1],
                    }}
                    className="rounded-card border border-border bg-surface p-5"
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-mono-num text-xs font-medium text-amber">
                        {step.number}
                      </span>
                      <Icon
                        className="h-4 w-4 text-muted"
                        aria-hidden="true"
                      />
                    </div>
                    <h3 className="mt-3 text-base font-semibold text-charcoal">
                      {step.title}
                    </h3>
                    <p className="mt-1.5 text-sm leading-relaxed text-muted">
                      {step.description}
                    </p>
                  </motion.div>
                );
              })}
            </div>
          </section>
        </main>

        <footer className="border-t border-border bg-ivory">
          <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-6 text-sm text-muted sm:px-6">
            <BrandWordmark />
            <span>© {currentYear} Amber Cue</span>
          </div>
        </footer>
      </div>
    </MotionConfig>
  );
}
