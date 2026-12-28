import { OrbitControls } from "@react-three/drei";
import { Canvas, useFrame, type ThreeEvent } from "@react-three/fiber";
import { useLayoutEffect, useMemo, useRef, useState } from "react";
import { Color, Group, InstancedMesh, Object3D, TOUCH } from "three";
import { classifyGesture, cellFromHit, LONG_PRESS_MS, pressAction } from "./controls";
import { parseKey, type Pos } from "./voxel";
import { ISLAND_MIN_ZOOM } from "./controls";

/** Isometric look: the camera's angle from straight up is fixed; he can only spin around and zoom. */
const POLAR = 0.96;
const NO_GESTURE = -1 as unknown as TOUCH;
/** Pale meadow checker so each cell (and a grass block on it) reads clearly. */
const GROUND = ["#c2e58a", "#b2dc74"];
/** Blocks fill their cell exactly: a seam would let taps on a block's edge fall through to the ground. */
const BLOCK_SIZE = 1;
const ROCK = "#8c7a68";

interface SceneProps {
  blocks: Record<string, string>;
  creatures: { id: string; color: string }[];
  land: Set<string>;
  colors: Record<string, string>;
  onPlace(pos: Pos): void;
  onRemove(pos: Pos): void;
}

const dummy = new Object3D();

interface CubesProps { cells: Pos[]; color: string; size?: number; checker?: string[]; onPointerDown(e: ThreeEvent<PointerEvent>): void }

function Cubes({ cells, color, size = BLOCK_SIZE, checker, onPointerDown }: CubesProps) {
  const ref = useRef<InstancedMesh>(null);
  useLayoutEffect(() => {
    const mesh = ref.current;
    if (!mesh) return;
    cells.forEach((c, i) => {
      dummy.position.set(c.x + 0.5, c.y + 0.5, c.z + 0.5);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
      if (checker) mesh.setColorAt(i, new Color(checker[Math.abs(c.x + c.z) % 2]));
    });
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.count = cells.length;
    mesh.instanceMatrix.needsUpdate = true;
    mesh.computeBoundingSphere();
  }, [cells, checker]);
  if (cells.length === 0) return null;
  return (
    <instancedMesh key={cells.length} ref={ref} args={[undefined, undefined, cells.length]} onPointerDown={onPointerDown}>
      <boxGeometry args={[size, size, size]} />
      <meshLambertMaterial color={checker ? "#ffffff" : new Color(color)} />
    </instancedMesh>
  );
}

/** The floating island: grass-topped land, a rock underneath, and his blocks, one instanced mesh per type. */
function hash(s: string): number {
  let h = 7;
  for (const ch of s) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return h;
}

/** A friend that hops slowly around its home cell, standing on top of whatever he built there. */
function Creature({ color, home, seed }: { color: string; home: Pos; seed: number }) {
  const ref = useRef<Group>(null);
  useFrame(({ clock }) => {
    const g = ref.current;
    if (!g) return;
    const t = clock.elapsedTime * 0.5 + seed;
    g.position.set(home.x + 0.5 + Math.cos(t) * 0.25, home.y + 0.3 + Math.abs(Math.sin(t * 4)) * 0.12, home.z + 0.5 + Math.sin(t) * 0.25);
    g.rotation.y = -t;
  });
  return (
    <group ref={ref}>
      <mesh scale={[1, 0.85, 1]}><sphereGeometry args={[0.3, 16, 12]} /><meshLambertMaterial color={color} /></mesh>
      <mesh position={[0.1, 0.06, 0.26]}><sphereGeometry args={[0.05, 8, 6]} /><meshBasicMaterial color="#1e3a5f" /></mesh>
      <mesh position={[-0.1, 0.06, 0.26]}><sphereGeometry args={[0.05, 8, 6]} /><meshBasicMaterial color="#1e3a5f" /></mesh>
    </group>
  );
}

/** Marks the island ready once its first frame is drawn: before that a tap cannot hit anything. */
function FirstFrame({ onReady }: { onReady(): void }) {
  const done = useRef(false);
  useFrame(() => {
    if (done.current) return;
    done.current = true;
    onReady();
  });
  return null;
}

export function IslandScene({ blocks, creatures, land, colors, onPlace, onRemove }: SceneProps) {
  const [ready, setReady] = useState(false);
  const half = Math.sqrt(land.size) / 2;
  const ground = useMemo(() => [...land].map((k) => { const [x, z] = k.split(",").map(Number); return { x, y: -1, z }; }), [land]);
  const byType = useMemo(() => {
    const groups: Record<string, Pos[]> = {};
    for (const [key, type] of Object.entries(blocks)) (groups[type] ??= []).push(parseKey(key));
    return groups;
  }, [blocks]);

  const press = useRef<{ x: number; y: number; at: number; place: Pos; block: Pos; timer: number; done: boolean; onGround: boolean } | null>(null);
  const touches = useRef(0);

  const down = (e: ThreeEvent<PointerEvent>, isGround: boolean) => {
    e.stopPropagation();
    if (!e.face || touches.current > 1) return;
    const cells = cellFromHit(e.point, e.face.normal);
    const timer = window.setTimeout(() => {
      const p = press.current;
      if (!p || isGround) return;
      p.done = true;
      onRemove(p.block);
    }, LONG_PRESS_MS);
    press.current = { x: e.nativeEvent.clientX, y: e.nativeEvent.clientY, at: performance.now(), ...cells, timer, done: false, onGround: isGround };
  };

  const up = (e: React.PointerEvent) => {
    touches.current = Math.max(0, touches.current - 1);
    const p = press.current;
    press.current = null;
    if (!p) return;
    window.clearTimeout(p.timer);
    if (p.done) return;
    const moved = Math.hypot(e.clientX - p.x, e.clientY - p.y);
    if (pressAction(classifyGesture(performance.now() - p.at, moved), p.onGround) === "place") onPlace(p.place);
  };

  const move = (e: React.PointerEvent) => {
    const p = press.current;
    if (p && classifyGesture(0, Math.hypot(e.clientX - p.x, e.clientY - p.y)) === "drag") {
      window.clearTimeout(p.timer);
      press.current = null;
    }
  };

  return (
    <div className="island-canvas" data-ready={String(ready)}
         onPointerDownCapture={() => { touches.current += 1; if (touches.current > 1 && press.current) { window.clearTimeout(press.current.timer); press.current = null; } }}
         onPointerUp={up} onPointerCancel={() => { touches.current = 0; press.current = null; }} onPointerMove={move}>
      <Canvas orthographic camera={{ position: [14, 14, 14], zoom: 58, near: -100, far: 200 }} dpr={[1, 2]}>
        <FirstFrame onReady={() => setReady(true)} />
        <ambientLight intensity={1.6} />
        <directionalLight position={[6, 12, 4]} intensity={2.2} />
        <Cubes cells={ground} color={GROUND[0]} size={1} checker={GROUND} onPointerDown={(e) => down(e, true)} />
        <mesh position={[0, -1 - half * 0.75, 0]} rotation={[Math.PI, Math.PI / 4, 0]}>
          <coneGeometry args={[half * 1.35, half * 1.5, 4]} />
          <meshLambertMaterial color={ROCK} />
        </mesh>
        {Object.entries(byType).map(([type, cells]) => (
          <Cubes key={type} cells={cells} color={colors[type] ?? "#ffffff"} onPointerDown={(e) => down(e, false)} />
        ))}
        {creatures.map((c) => {
          const cells = [...land];
          const [x, z] = cells[hash(c.id) % cells.length].split(",").map(Number);
          let y = 0;
          while (blocks[`${x},${y},${z}`]) y += 1;
          return <Creature key={c.id} color={c.color} home={{ x, y, z }} seed={hash(c.id) % 10} />;
        })}
        <OrbitControls makeDefault enablePan={false} minPolarAngle={POLAR} maxPolarAngle={POLAR}
                       minZoom={ISLAND_MIN_ZOOM} maxZoom={110} touches={{ ONE: NO_GESTURE, TWO: TOUCH.DOLLY_ROTATE }} />
      </Canvas>
    </div>
  );
}
