import { ArrowRight } from "lucide-react";
import type { ReactNode } from "react";
import { Link } from "react-router-dom";
import { BackgroundVideo } from "@/components/landing/BackgroundVideo";
import { BrandWordmark } from "@/components/landing/BrandMark";

export function AuthShell({
  showContinue,
  children,
}: {
  showContinue: boolean;
  children: ReactNode;
}) {
  return (
    <div className="relative min-h-screen flex flex-col overflow-hidden bg-[#0e0c10]">
      <BackgroundVideo />

      <header className="relative z-10">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-5 sm:px-6">
          <Link
            to="/"
            className="inline-flex items-center rounded-control focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-amber"
          >
            <BrandWordmark dark />
          </Link>
          {showContinue && (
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

      <main className="relative z-10 flex flex-1 items-center justify-center px-4 py-12">
        {children}
      </main>
    </div>
  );
}
