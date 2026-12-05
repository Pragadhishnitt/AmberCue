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
      <div className="min-h-screen flex flex-col bg-[#0e0c10] text-ivory">
        <main className="flex-1 bg-[#0e0c10] text-ivory">
          <div className="relative overflow-hidden">
            <BackgroundVideo />

            <header className="relative z-10">
              <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-5 sm:px-6">
                <Link
                  to="/"
                  className="inline-flex items-center rounded-control focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-amber"
                >
                  <BrandWordmark dark size="lg" />
                </Link>

                {activeSession && (
                  <Link
                    to="/projects"
                    className="inline-flex items-center gap-1.5 rounded-control border border-ivory/15 bg-[#22201C]/75 px-3 py-1.5 text-sm font-medium text-ivory backdrop-blur-md transition-colors hover:border-amber/60 hover:bg-[#2A2721]/90"
                  >
                    Continue to Projects
                    <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                  </Link>
                )}
              </div>
            </header>

            <section className="relative z-10 mx-auto max-w-6xl px-4 pb-14 pt-8 sm:px-6 sm:pb-20 sm:pt-12 lg:pb-24 lg:pt-14">
              <div className="grid grid-cols-1 items-center gap-10 lg:grid-cols-12 lg:gap-12">
                {/* Left half: Headline, supporting line, and primary CTA first on mobile */}
                <div className="lg:col-span-6 space-y-6">
                  <motion.h1
                    initial={{ opacity: 0, y: 44 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{
                      duration: 1.15,
                      delay: 0.1,
                      ease: [0.16, 1, 0.3, 1],
                    }}
                    className="font-display font-normal text-ivory"
                    style={{
                      fontSize: "clamp(2.5rem, 5vw, 4.25rem)",
                      lineHeight: 1.05,
                      letterSpacing: "-0.02em",
                    }}
                  >
                    Will it arrive? Will it be ready to work?
                  </motion.h1>

                  <motion.p
                    initial={{ opacity: 0, y: 40 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{
                      duration: 1.15,
                      delay: 0.3,
                      ease: [0.16, 1, 0.3, 1],
                    }}
                    className="max-w-xl text-base leading-relaxed text-ivory/90 sm:text-lg"
                  >
                    Amber Cue helps procurement teams ask the right person the
                    right question before a delivery or startup decision is due.
                  </motion.p>

                  <motion.div
                    initial={{ opacity: 0, y: 36 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{
                      duration: 1.15,
                      delay: 0.5,
                      ease: [0.16, 1, 0.3, 1],
                    }}
                    className="pt-1"
                  >
                    <Link
                      to="/sign-in"
                      className="inline-flex items-center gap-2 rounded-control bg-amber px-6 py-3 text-sm font-medium text-white shadow-soft transition-colors duration-150 hover:bg-amber-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ivory focus-visible:ring-offset-2 focus-visible:ring-offset-[#141311]"
                    >
                      Start now
                      <ArrowRight className="h-4 w-4" aria-hidden="true" />
                    </Link>
                  </motion.div>
                </div>

                {/* Right half: Site model and Sample conversation cards enter right-to-left */}
                <div className="lg:col-span-6 space-y-5">
                  <motion.div
                    initial={{ opacity: 0, x: 56 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{
                      duration: 1.05,
                      delay: 0.15,
                      ease: [0.16, 1, 0.3, 1],
                    }}
                  >
                    <HeroStage />
                  </motion.div>
                  <motion.div
                    initial={{ opacity: 0, x: 56 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{
                      duration: 1.05,
                      delay: 0.32,
                      ease: [0.16, 1, 0.3, 1],
                    }}
                  >
                    <SampleConversationCard />
                  </motion.div>
                </div>
              </div>
            </section>

            <section
              aria-labelledby="how-it-works-heading"
              className="relative z-10 mx-auto max-w-6xl px-4 pb-16 pt-6 sm:px-6 sm:pb-20 sm:pt-8"
            >
              <h2
                id="how-it-works-heading"
                className="text-xs font-semibold uppercase tracking-wider text-ivory/60"
              >
                How it works
              </h2>

              <div className="mt-5 grid grid-cols-1 gap-5 md:grid-cols-3">
                {HOW_IT_WORKS_STEPS.map((step, index) => {
                  const Icon = step.icon;
                  return (
                    <motion.div
                      key={step.number}
                      initial={{ opacity: 0, y: 16 }}
                      whileInView={{ opacity: 1, y: 0 }}
                      whileHover={{ y: -8 }}
                      viewport={{ once: true, amount: 0.3 }}
                      transition={{
                        duration: 0.55,
                        delay: index * 0.08,
                        ease: [0.16, 1, 0.3, 1],
                      }}
                      className="rounded-card border border-ivory/15 bg-[#22201C]/75 p-5 backdrop-blur-md transition-[border-color,background-color,box-shadow] duration-200 hover:border-amber hover:bg-[#2A2721]/90 hover:shadow-[0_0_32px_rgba(245,158,11,0.38),0_22px_48px_-12px_rgba(217,119,6,0.55)]"
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-mono-num text-xs font-medium text-amber">
                          {step.number}
                        </span>
                        <Icon
                          className="h-4 w-4 text-ivory/60"
                          aria-hidden="true"
                        />
                      </div>
                      <h3 className="mt-3 text-base font-semibold text-ivory">
                        {step.title}
                      </h3>
                      <p className="mt-1.5 text-sm leading-relaxed text-ivory/75">
                        {step.description}
                      </p>
                    </motion.div>
                  );
                })}
              </div>
            </section>
          </div>
        </main>

        <footer className="border-t border-ivory/10 bg-[#0e0c10] text-ivory/70">
          <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-6 text-sm sm:px-6">
            <BrandWordmark dark />
            <span>© {currentYear} Amber Cue</span>
          </div>
        </footer>
      </div>
    </MotionConfig>
  );
}
