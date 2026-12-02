import { useEffect, useState } from "react";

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
 * Pure React + SVG isometric 3D industrial rigging & engineering-drawing backdrop.
 * Renders immediately as the fallback when video/poster files are absent.
 */
function ArchitecturalBackdrop3D() {
  return (
    <div
      aria-hidden="true"
      className="absolute inset-0 overflow-hidden bg-[#181715]"
    >
      <div className="blueprint-grid absolute inset-0 opacity-90" />

      {/* Warm directional engineering lighting */}
      <div
        className="absolute inset-0"
        style={{
          background:
            "radial-gradient(ellipse 75% 65% at 72% 45%, rgba(180, 83, 9, 0.22), transparent 70%), linear-gradient(125deg, rgba(24, 23, 21, 0.94) 15%, rgba(27, 27, 29, 0.72) 55%, rgba(24, 23, 21, 0.92) 100%)",
        }}
      />

      {/* Isometric 3D crane + chiller elevation CAD vector */}
      <div
        className="pointer-events-none absolute -right-10 top-1/2 hidden w-[640px] -translate-y-1/2 opacity-45 lg:block"
        style={{
          perspective: "1100px",
        }}
      >
        <div
          style={{
            transform: "rotateX(14deg) rotateY(-18deg)",
            transformStyle: "preserve-3d",
          }}
        >
          <svg
            viewBox="0 0 640 460"
            fill="none"
            className="h-auto w-full"
            aria-hidden="true"
          >
            {/* Isometric floor datum grid */}
            <path
              d="M80 340 L320 220 L560 340 L320 440 Z"
              stroke="#FAF7F0"
              strokeOpacity="0.18"
              strokeWidth="1"
              fill="#1E1D1A"
              fillOpacity="0.55"
            />
            <path
              d="M140 310 L380 410 M200 280 L440 380 M260 250 L500 350 M140 370 L380 250 M200 400 L440 280 M260 420 L500 310"
              stroke="#FAF7F0"
              strokeOpacity="0.09"
              strokeWidth="1"
            />

            {/* 3D Mechanical Pad */}
            <path
              d="M235 335 L340 282 L445 335 L340 388 Z"
              fill="#272521"
              stroke="#B45309"
              strokeOpacity="0.65"
              strokeWidth="1.2"
            />
            <path
              d="M235 335 L235 351 L340 404 L340 388 Z"
              fill="#1D1C19"
              stroke="#FAF7F0"
              strokeOpacity="0.2"
              strokeWidth="1"
            />
            <path
              d="M445 335 L445 351 L340 404 L340 388 Z"
              fill="#151412"
              stroke="#FAF7F0"
              strokeOpacity="0.2"
              strokeWidth="1"
            />

            {/* 3D Chiller CH-01 Isometric Enclosure */}
            <path
              d="M256 266 L340 224 L424 266 L340 308 Z"
              fill="#2F2C26"
              stroke="#FAF7F0"
              strokeOpacity="0.42"
              strokeWidth="1.2"
            />
            <path
              d="M256 266 L256 328 L340 370 L340 308 Z"
              fill="#22201C"
              stroke="#FAF7F0"
              strokeOpacity="0.34"
              strokeWidth="1.2"
            />
            <path
              d="M424 266 L424 328 L340 370 L340 308 Z"
              fill="#1A1916"
              stroke="#FAF7F0"
              strokeOpacity="0.28"
              strokeWidth="1.2"
            />
            {/* Top condenser fan rings */}
            <ellipse
              cx="316"
              cy="266"
              rx="20"
              ry="10"
              stroke="#B45309"
              strokeOpacity="0.75"
              strokeWidth="1.3"
            />
            <ellipse
              cx="364"
              cy="266"
              rx="20"
              ry="10"
              stroke="#B45309"
              strokeOpacity="0.75"
              strokeWidth="1.3"
            />

            {/* Rigging Slings & Crane Hook Elevation */}
            <line
              x1="340"
              y1="38"
              x2="340"
              y2="146"
              stroke="#B45309"
              strokeWidth="1.6"
              strokeDasharray="5 4"
            />
            <rect
              x="332"
              y="146"
              width="16"
              height="18"
              rx="3"
              fill="#B45309"
              fillOpacity="0.85"
            />
            <path
              d="M340 164 L264 262 M340 164 L416 262 M340 164 L340 224"
              stroke="#FAF7F0"
              strokeOpacity="0.55"
              strokeWidth="1.1"
            />

            {/* Crane Jib Truss */}
            <path
              d="M70 46 L520 46 M70 68 L520 68 M110 46 L140 68 L170 46 L200 68 L230 46 L260 68 L290 46 L320 68 L350 46 L380 68 L410 46 L440 68 L470 46"
              stroke="#FAF7F0"
              strokeOpacity="0.28"
              strokeWidth="1"
            />
            <rect
              x="328"
              y="40"
              width="24"
              height="32"
              rx="2"
              fill="#272521"
              stroke="#B45309"
              strokeWidth="1.2"
            />

            {/* Engineering Dimension Callout Lines */}
            <line
              x1="468"
              y1="224"
              x2="468"
              y2="370"
              stroke="#B45309"
              strokeOpacity="0.6"
              strokeWidth="1"
            />
            <line
              x1="462"
              y1="224"
              x2="474"
              y2="224"
              stroke="#B45309"
              strokeOpacity="0.6"
              strokeWidth="1"
            />
            <line
              x1="462"
              y1="370"
              x2="474"
              y2="370"
              stroke="#B45309"
              strokeOpacity="0.6"
              strokeWidth="1"
            />
            <text
              x="480"
              y="300"
              fill="#FAF7F0"
              fillOpacity="0.62"
              fontSize="11"
              fontFamily="Geist Mono, monospace"
            >
              CH-01 · 09:00 LIFT
            </text>
          </svg>
        </div>
      </div>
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
    <div className="pointer-events-none absolute inset-0 overflow-hidden bg-[#181715]">
      <ArchitecturalBackdrop3D />

      {!posterFailed && skipVideo && (
        <img
          src={posterSrc}
          alt=""
          className="absolute inset-0 h-full w-full object-cover opacity-45"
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
          className="absolute inset-0 h-full w-full object-cover opacity-45"
          onError={() => setVideoFailed(true)}
        >
          <source src={webmSrc} type="video/webm" />
          <source src={mp4Src} type="video/mp4" />
        </video>
      )}

      {/* Dark warm gradient overlay to guarantee WCAG AA contrast */}
      <div
        aria-hidden="true"
        className="absolute inset-0"
        style={{
          background:
            "linear-gradient(95deg, rgba(24, 23, 21, 0.88) 0%, rgba(24, 23, 21, 0.72) 52%, rgba(24, 23, 21, 0.62) 100%)",
        }}
      />
    </div>
  );
}
