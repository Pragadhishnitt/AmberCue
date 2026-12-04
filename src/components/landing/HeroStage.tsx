import { motion } from "motion/react";
import { lazy, Suspense, useEffect, useState } from "react";

const HeroScene = lazy(() =>
  import("./HeroScene").then((module) => ({ default: module.HeroScene }))
);

interface NetworkInfoLike {
  saveData?: boolean;
}

function useWebGLHero(): boolean {
  const [enabled, setEnabled] = useState(false);

  useEffect(() => {
    const reduced = window.matchMedia(
      "(prefers-reduced-motion: reduce)"
    ).matches;
    const saveData =
      (navigator as Navigator & { connection?: NetworkInfoLike }).connection
        ?.saveData === true;
    if (reduced || saveData) return;

    try {
      const canvas = document.createElement("canvas");
      const gl = canvas.getContext("webgl2") ?? canvas.getContext("webgl");
      setEnabled(gl !== null);
    } catch {
      setEnabled(false);
    }
  }, []);

  return enabled;
}

function HeroStageFallback() {
  return (
    <div className="absolute inset-0 bg-[#161513]">
      <div className="blueprint-grid absolute inset-0 opacity-80" />
      <div
        className="absolute inset-0"
        style={{
          background:
            "radial-gradient(ellipse 70% 60% at 50% 55%, rgba(180, 83, 9, 0.28), transparent 70%)",
        }}
      />
    </div>
  );
}

export function HeroStage() {
  const enabled = useWebGLHero();

  return (
    <motion.div
      aria-hidden="true"
      whileHover={{ y: -8 }}
      transition={{ duration: 0.25, ease: [0.16, 1, 0.3, 1] }}
      className="relative h-[250px] overflow-hidden rounded-card border border-transparent bg-[#161513] shadow-[0_0_28px_rgba(245,158,11,0.34),0_16px_40px_-10px_rgba(234,88,12,0.42)] transition-[border-color,box-shadow] duration-200 hover:border-amber/60 hover:shadow-[0_0_44px_rgba(245,158,11,0.58),0_24px_56px_-10px_rgba(234,88,12,0.68)] sm:h-[300px]"
    >
      {enabled ? (
        <Suspense fallback={<HeroStageFallback />}>
          <HeroScene />
        </Suspense>
      ) : (
        <HeroStageFallback />
      )}
      <div className="pointer-events-none absolute inset-x-0 bottom-0 flex items-center justify-between bg-gradient-to-t from-[#161513] via-[#161513]/70 to-transparent px-3.5 pb-3 pt-10">
        <span className="font-mono-num text-[11px] uppercase tracking-wider text-ivory/80">
          CH-01 · Friday lift
        </span>
        <span className="text-[11px] font-medium uppercase tracking-wider text-amber">
          Site model
        </span>
      </div>
    </motion.div>
  );
}
