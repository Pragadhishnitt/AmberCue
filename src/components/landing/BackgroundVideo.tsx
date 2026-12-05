import {
  motion,
  useMotionTemplate,
  useMotionValue,
  useSpring,
} from "motion/react";
import { useEffect, useRef, useState } from "react";

interface NetworkInfoLike {
  saveData?: boolean;
}

interface NavigatorWithConnection extends Navigator {
  connection?: NetworkInfoLike;
}

function shouldSkipVideo(): boolean {
  if (typeof window === "undefined") return true;
  const reduced = window.matchMedia?.(
    "(prefers-reduced-motion: reduce)"
  ).matches;
  const isMobile = window.matchMedia?.("(max-width: 767px)").matches;
  const saveData =
    (navigator as NavigatorWithConnection).connection?.saveData === true;
  return Boolean(reduced || isMobile || saveData);
}

/**
 * 3D undulating particle-wave canvas with warm brownish-orange / amber dots.
 */
function ParticleWaveCanvas() {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const reducedMotion = window.matchMedia?.(
      "(prefers-reduced-motion: reduce)"
    ).matches;

    let animationId = 0;
    let width = 0;
    let height = 0;
    let dpr = 1;

    const resize = () => {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      width = canvas.clientWidth;
      height = canvas.clientHeight;
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };

    resize();
    window.addEventListener("resize", resize);

    const cols = 46;
    const rows = 30;
    const sep = 46;
    let phase = 0;

    const drawFrame = () => {
      ctx.clearRect(0, 0, width, height);

      const fov = 420;
      const camY = 175;
      const camZ = 560;
      const centerX = width * 0.5;
      const horizonY = height * 0.44;

      for (let ix = 0; ix < cols; ix++) {
        for (let iz = 0; iz < rows; iz++) {
          const x3d = (ix - cols / 2) * sep;
          const z3d = iz * sep - (rows * sep) / 2;

          const waveY =
            Math.sin((ix + phase) * 0.28) * 34 +
            Math.cos((iz + phase) * 0.34) * 34;

          const depth = z3d + camZ;
          if (depth <= 20) continue;

          const scale = fov / depth;
          const x2d = centerX + x3d * scale;
          const y2d = horizonY + (waveY + camY) * scale;

          if (x2d < -10 || x2d > width + 10 || y2d < -10 || y2d > height + 10) {
            continue;
          }

          const depthRatio = Math.max(0, Math.min(1, 1 - depth / (rows * sep + 220)));
          const radius = Math.max(0.8, 3.2 * scale);
          const alpha = 0.16 + depthRatio * 0.62;

          // Warm brownish-orange to amber crest highlight
          const crest = (waveY + 68) / 136;
          const r = Math.round(180 + crest * 65);
          const g = Math.round(83 + crest * 75);
          const b = Math.round(9 + crest * 22);

          ctx.fillStyle = `rgba(${r}, ${g}, ${b}, ${alpha.toFixed(3)})`;
          ctx.beginPath();
          ctx.arc(x2d, y2d, radius, 0, Math.PI * 2);
          ctx.fill();
        }
      }
    };

    const tick = () => {
      phase += 0.045;
      drawFrame();
      animationId = window.requestAnimationFrame(tick);
    };

    if (reducedMotion) {
      drawFrame();
    } else {
      animationId = window.requestAnimationFrame(tick);
    }

    return () => {
      window.removeEventListener("resize", resize);
      if (animationId) window.cancelAnimationFrame(animationId);
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      aria-hidden="true"
      className="absolute inset-0 h-full w-full opacity-90"
    />
  );
}

/**
 * Subtle cursor-following warm orange radial spotlight.
 */
function CursorOrangeGlow() {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const rawX = useMotionValue(-9999);
  const rawY = useMotionValue(-9999);
  const smoothX = useSpring(rawX, { stiffness: 120, damping: 24, mass: 0.5 });
  const smoothY = useSpring(rawY, { stiffness: 120, damping: 24, mass: 0.5 });
  const background = useMotionTemplate`radial-gradient(600px circle at ${smoothX}px ${smoothY}px, rgba(249, 115, 22, 0.27) 0%, rgba(234, 88, 12, 0.13) 35%, rgba(217, 119, 6, 0.04) 58%, transparent 72%)`;

  useEffect(() => {
    const reduced = window.matchMedia?.(
      "(prefers-reduced-motion: reduce)"
    ).matches;
    if (reduced) return;

    const handleMove = (e: PointerEvent) => {
      const el = containerRef.current;
      if (!el) return;
      const rect = el.getBoundingClientRect();
      rawX.set(e.clientX - rect.left);
      rawY.set(e.clientY - rect.top);
    };

    window.addEventListener("pointermove", handleMove, { passive: true });
    return () => window.removeEventListener("pointermove", handleMove);
  }, [rawX, rawY]);

  return (
    <motion.div
      ref={containerRef}
      aria-hidden="true"
      className="pointer-events-none absolute inset-0"
      style={{ background }}
    />
  );
}

/**
 * Fluid, multi-color aurora gradient backdrop with continuous organic movement.
 */
function AnimatedGradientBackdrop() {
  return (
    <div
      aria-hidden="true"
      className="absolute inset-0 overflow-hidden bg-[#0e0c10]"
    >
      {/* Base deep gradient wash */}
      <div
        className="absolute inset-0"
        style={{
          background:
            "radial-gradient(ellipse 100% 80% at 50% 0%, rgba(45, 27, 20, 0.75) 0%, #0e0c10 70%)",
        }}
      />

      {/* Orb 1: Warm Amber Gold (top-left sweeping right) */}
      <motion.div
        className="absolute -left-[12%] -top-[10%] h-[620px] w-[620px] rounded-full blur-[95px]"
        style={{
          background:
            "radial-gradient(circle, rgba(245, 158, 11, 0.42) 0%, rgba(217, 119, 6, 0.22) 45%, transparent 72%)",
        }}
        animate={{
          x: [0, 220, 90, 0],
          y: [0, 140, 240, 0],
          scale: [1, 1.22, 0.92, 1],
        }}
        transition={{ duration: 13, repeat: Infinity, ease: "easeInOut" }}
      />

      {/* Orb 2: Burnt Copper / Terracotta (right sweeping down-left) */}
      <motion.div
        className="absolute -right-[10%] top-[8%] h-[680px] w-[680px] rounded-full blur-[110px]"
        style={{
          background:
            "radial-gradient(circle, rgba(234, 88, 12, 0.38) 0%, rgba(180, 83, 9, 0.20) 50%, transparent 74%)",
        }}
        animate={{
          x: [0, -240, -100, 0],
          y: [0, 180, -80, 0],
          scale: [1.05, 0.88, 1.18, 1.05],
        }}
        transition={{ duration: 15, repeat: Infinity, ease: "easeInOut" }}
      />

      {/* Orb 3: Deep Indigo / Plum accent for rich color contrast */}
      <motion.div
        className="absolute left-[22%] top-[28%] h-[640px] w-[640px] rounded-full blur-[115px]"
        style={{
          background:
            "radial-gradient(circle, rgba(99, 102, 241, 0.24) 0%, rgba(124, 58, 237, 0.14) 48%, transparent 74%)",
        }}
        animate={{
          x: [-80, 180, -40, -80],
          y: [60, -120, 90, 60],
          scale: [0.95, 1.2, 1, 0.95],
        }}
        transition={{ duration: 17, repeat: Infinity, ease: "easeInOut" }}
      />

      {/* Orb 4: Lower warm amber glow behind "How it works" */}
      <motion.div
        className="absolute -bottom-[14%] right-[12%] h-[620px] w-[620px] rounded-full blur-[105px]"
        style={{
          background:
            "radial-gradient(circle, rgba(217, 119, 6, 0.34) 0%, rgba(180, 83, 9, 0.16) 48%, transparent 74%)",
        }}
        animate={{
          x: [0, -200, 110, 0],
          y: [0, -130, -40, 0],
          scale: [1, 1.16, 0.9, 1],
        }}
        transition={{ duration: 14, repeat: Infinity, ease: "easeInOut" }}
      />

      {/* Flowing diagonal gradient ribbon */}
      <motion.div
        className="absolute -inset-y-24 w-[70%] opacity-40 blur-3xl"
        style={{
          background:
            "linear-gradient(110deg, transparent 15%, rgba(245, 158, 11, 0.22) 45%, rgba(99, 102, 241, 0.16) 65%, transparent 88%)",
        }}
        animate={{ x: ["-45%", "125%"] }}
        transition={{ duration: 11, repeat: Infinity, ease: "easeInOut" }}
      />

      <ParticleWaveCanvas />
      <CursorOrangeGlow />
    </div>
  );
}

export interface BackgroundVideoProps {
  mp4Src?: string;
  webmSrc?: string;
  posterSrc?: string;
}

export function BackgroundVideo({
  mp4Src = "/media/hero.mp4",
  webmSrc = "/media/hero.webm",
  posterSrc = "/media/hero-poster.jpg",
}: BackgroundVideoProps) {
  const [skipVideo, setSkipVideo] = useState<boolean>(shouldSkipVideo);
  const [videoFailed, setVideoFailed] = useState(false);
  const [posterFailed, setPosterFailed] = useState(false);

  useEffect(() => {
    const mq = window.matchMedia?.("(prefers-reduced-motion: reduce)");
    const update = () => setSkipVideo(shouldSkipVideo());
    mq?.addEventListener?.("change", update);
    window.addEventListener("resize", update);
    return () => {
      mq?.removeEventListener?.("change", update);
      window.removeEventListener("resize", update);
    };
  }, []);

  return (
    <div className="pointer-events-none absolute inset-0 overflow-hidden bg-[#0e0c10]">
      <AnimatedGradientBackdrop />

      {!posterFailed && skipVideo && (
        <img
          src={posterSrc}
          alt=""
          className="absolute inset-0 h-full w-full object-cover opacity-35"
          onError={() => setPosterFailed(true)}
        />
      )}

      {!skipVideo && !videoFailed && (
        <video
          autoPlay
          muted
          loop
          playsInline
          preload="metadata"
          poster={posterFailed ? undefined : posterSrc}
          aria-hidden="true"
          className="absolute inset-0 h-full w-full object-cover opacity-35"
          onError={() => setVideoFailed(true)}
        >
          <source src={webmSrc} type="video/webm" />
          <source src={mp4Src} type="video/mp4" />
        </video>
      )}

      {/* Subtle vignette for crisp text contrast without flattening the gradient */}
      <div
        aria-hidden="true"
        className="absolute inset-0"
        style={{
          background:
            "radial-gradient(ellipse 90% 85% at 50% 45%, rgba(14, 12, 16, 0.15) 0%, rgba(14, 12, 16, 0.62) 100%)",
        }}
      />
    </div>
  );
}
