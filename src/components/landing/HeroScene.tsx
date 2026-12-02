import { Canvas, useFrame } from "@react-three/fiber";
import { useEffect, useMemo, useRef, type RefObject } from "react";
import { BoxGeometry, CanvasTexture, type Group } from "three";

const IVORY = "#faf7f0";
const AMBER = "#b45309";
const BODY = "#2a2723";
const BODY_DARK = "#1c1b18";
const PAD = "#24221e";

function usePlateTexture(text: string): CanvasTexture {
  const texture = useMemo(() => {
    const canvas = document.createElement("canvas");
    canvas.width = 256;
    canvas.height = 64;
    const ctx = canvas.getContext("2d");
    if (ctx) {
      ctx.fillStyle = AMBER;
      ctx.fillRect(0, 0, 256, 64);
      ctx.fillStyle = IVORY;
      ctx.font = "600 28px sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(text, 128, 34);
    }
    const next = new CanvasTexture(canvas);
    next.needsUpdate = true;
    return next;
  }, [text]);

  useEffect(() => {
    return () => {
      texture.dispose();
    };
  }, [texture]);

  return texture;
}

function ChillerPlate() {
  const texture = usePlateTexture("CH-01");
  return (
    <mesh position={[0, 0.12, 0.445]}>
      <planeGeometry args={[0.58, 0.15]} />
      <meshBasicMaterial map={texture} toneMapped={false} />
    </mesh>
  );
}

function Fan({
  groupRef,
  position,
}: {
  groupRef: RefObject<Group>;
  position: [number, number, number];
}) {
  return (
    <group ref={groupRef} position={position}>
      <mesh castShadow>
        <cylinderGeometry args={[0.16, 0.16, 0.04, 28]} />
        <meshStandardMaterial
          color="#3a332c"
          metalness={0.55}
          roughness={0.35}
        />
      </mesh>
      <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, 0.028, 0]}>
        <torusGeometry args={[0.155, 0.012, 8, 28]} />
        <meshStandardMaterial
          color={AMBER}
          emissive={AMBER}
          emissiveIntensity={0.55}
          metalness={0.4}
          roughness={0.3}
        />
      </mesh>
    </group>
  );
}

function Chiller() {
  const geom = useMemo(() => new BoxGeometry(1.35, 0.9, 0.86), []);
  const fanA = useRef<Group>(null);
  const fanB = useRef<Group>(null);

  useEffect(() => {
    return () => {
      geom.dispose();
    };
  }, [geom]);

  useFrame((_, delta) => {
    if (fanA.current) fanA.current.rotation.y += delta * 2.4;
    if (fanB.current) fanB.current.rotation.y += delta * 2.8;
  });

  return (
    <group position={[0.2, 0.53, 0]}>
      <mesh geometry={geom} castShadow receiveShadow>
        <meshStandardMaterial color={BODY} metalness={0.42} roughness={0.38} />
      </mesh>
      <lineSegments>
        <edgesGeometry args={[geom]} />
        <lineBasicMaterial color={IVORY} transparent opacity={0.28} />
      </lineSegments>
      <mesh position={[0, -0.02, 0.01]} castShadow>
        <boxGeometry args={[1.18, 0.58, 0.82]} />
        <meshStandardMaterial
          color={BODY_DARK}
          metalness={0.35}
          roughness={0.5}
        />
      </mesh>
      <ChillerPlate />
      <Fan groupRef={fanA} position={[-0.28, 0.48, 0]} />
      <Fan groupRef={fanB} position={[0.28, 0.48, 0]} />
    </group>
  );
}

function Crane({ hook }: { hook: RefObject<Group> }) {
  return (
    <group>
      <mesh position={[-1.55, 1.15, 0]} castShadow>
        <boxGeometry args={[0.08, 2.2, 0.08]} />
        <meshStandardMaterial color="#3a342c" metalness={0.5} roughness={0.4} />
      </mesh>
      <mesh position={[-0.35, 2.22, 0]} castShadow>
        <boxGeometry args={[2.5, 0.05, 0.05]} />
        <meshStandardMaterial
          color="#d8d2c6"
          metalness={0.65}
          roughness={0.28}
        />
      </mesh>
      <mesh position={[-0.35, 2.1, 0]}>
        <boxGeometry args={[2.5, 0.018, 0.018]} />
        <meshStandardMaterial
          color={AMBER}
          emissive={AMBER}
          emissiveIntensity={0.3}
        />
      </mesh>
      <group ref={hook} position={[0.35, 1.68, 0]}>
        <mesh position={[0, 0.08, 0]}>
          <cylinderGeometry args={[0.012, 0.012, 1.02, 8]} />
          <meshStandardMaterial
            color={IVORY}
            metalness={0.7}
            roughness={0.25}
          />
        </mesh>
        <mesh position={[0, -0.48, 0]} rotation={[0, 0, Math.PI]}>
          <torusGeometry args={[0.09, 0.016, 10, 18, Math.PI]} />
          <meshStandardMaterial color={AMBER} metalness={0.6} roughness={0.3} />
        </mesh>
      </group>
    </group>
  );
}

function SiteModel() {
  const rig = useRef<Group>(null);
  const hook = useRef<Group>(null);

  useFrame(({ clock }, delta) => {
    if (rig.current) rig.current.rotation.y += delta * 0.2;
    if (hook.current) {
      hook.current.position.y = 1.68 + Math.sin(clock.elapsedTime * 1.15) * 0.07;
    }
  });

  return (
    <group ref={rig}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <circleGeometry args={[3.15, 56]} />
        <meshStandardMaterial color={PAD} metalness={0.18} roughness={0.86} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.012, 0]}>
        <ringGeometry args={[1.72, 1.755, 64]} />
        <meshBasicMaterial color={AMBER} transparent opacity={0.8} />
      </mesh>
      <mesh position={[0.2, 0.045, 0]} receiveShadow>
        <boxGeometry args={[1.7, 0.08, 1.15]} />
        <meshStandardMaterial color="#312d28" metalness={0.25} roughness={0.7} />
      </mesh>
      <Chiller />
      <Crane hook={hook} />
      <mesh position={[1.25, 0.2, 0.72]} castShadow>
        <boxGeometry args={[0.42, 0.32, 0.42]} />
        <meshStandardMaterial color="#4a3b2a" roughness={0.8} />
      </mesh>
      <mesh position={[1.32, 0.16, -0.62]} castShadow>
        <boxGeometry args={[0.5, 0.24, 0.36]} />
        <meshStandardMaterial color="#3d342c" roughness={0.75} />
      </mesh>
    </group>
  );
}

function CameraAim() {
  useFrame((state) => {
    state.camera.lookAt(0.15, 0.8, 0);
  });
  return null;
}

export function HeroScene() {
  return (
    <Canvas
      camera={{ position: [3.55, 2.05, 4.2], fov: 33, near: 0.1, far: 40 }}
      dpr={[1, 1.75]}
      gl={{ antialias: true, alpha: false }}
      shadows
    >
      <color attach="background" args={["#161513"]} />
      <fog attach="fog" args={["#161513", 8, 16]} />
      <hemisphereLight args={["#f6f1e6", "#1b1b1d", 0.62]} />
      <directionalLight
        position={[4.5, 6.5, 3.2]}
        intensity={1.7}
        color="#fff6ea"
        castShadow
        shadow-mapSize={[1024, 1024]}
      />
      <pointLight
        position={[-2.1, 1.6, 1.8]}
        intensity={8}
        color={AMBER}
        distance={8}
      />
      <CameraAim />
      <SiteModel />
    </Canvas>
  );
}
