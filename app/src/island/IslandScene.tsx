import { OrbitControls } from "@react-three/drei";
import { Canvas, useFrame, useThree, type ThreeEvent } from "@react-three/fiber";
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { Color, Group, InstancedMesh, MOUSE, Object3D, TOUCH, Vector3 } from "three";
import type { OrbitControls as OrbitControlsImpl } from "three-stdlib";
import type { World } from "../world/world";
import { clampTarget, classifyGesture, cellFromHit, LONG_PRESS_MS, minZoomFor, pressAction } from "./controls";
import { parseKey, type Pos } from "./voxel";
import { lookOf, partsOf, placeBeside, type Look, type Part } from "./sceneryLook";
import { REVEAL_S, WorldGround } from "./WorldGround";

/** Isometric look: the camera's angle from straight up is fixed; he can spin, zoom and slide around the world. */
const POLAR = 0.96;
/** Blocks fill their cell exactly: a seam would let taps on a block's edge fall through to the ground. */
const BLOCK_SIZE = 1;
/** The narrowest screen the whole world must fit at full zoom-out (iPad in portrait, CSS px). */
const PORTRAIT_WIDTH_PX = 820;
/** First view: the home patch in the middle, with the forest's flowers around it (pixels per block). */
const START_ZOOM = 40;

interface SceneProps {
  world: World;
  /** Areas open to him; the others are under clouds. */
  open: Set<string>;
  /** Areas opening right now: clouds fade and the camera glides to `focus`. */
  revealing: Set<string>;
  focus: { x: number; z: number } | null;
  blocks: Record<string, string>;
  /** The scenery he can see (visibleScenery). */
  scenery: Map<string, string>;
  creatures: { id: string; color: string; spot: Pos }[];
  colors: Record<string, string>;
  onPlace(pos: Pos): void;
  onRemove(pos: Pos): void;
  /** A tap landed on the clouds over a locked area. */
  onCloudPress(): void;
}

const dummy = new Object3D();

/** Every cell drawn with the same boxes (`parts`, default one whole block). A tap reports the cell it landed in,
 * worked out from which box was hit, so small or flat parts (a pebble) are as easy to tap as a block. */
interface CubesProps {
  cells: Pos[];
  color: string;
  parts?: Part[];
  onPointerDown(e: ThreeEvent<PointerEvent>, cell: Pos): void;
}

const WHOLE = partsOf("cube");

function Cubes({ cells, color, parts = WHOLE, onPointerDown }: CubesProps) {
  const ref = useRef<InstancedMesh>(null);
  const total = cells.length * parts.length;
  useLayoutEffect(() => {
    const mesh = ref.current;
    if (!mesh) return;
    cells.forEach((c, i) => parts.forEach((p, j) => {
      dummy.position.set(c.x + p.x, c.y + p.y, c.z + p.z);
      dummy.scale.set(p.sx, p.sy, p.sz);
      dummy.updateMatrix();
      mesh.setMatrixAt(i * parts.length + j, dummy.matrix);
    }));
    dummy.scale.set(1, 1, 1);
    mesh.count = total;
    mesh.instanceMatrix.needsUpdate = true;
    mesh.computeBoundingSphere();
  }, [cells, parts, total]);
  if (cells.length === 0) return null;
  const down = (e: ThreeEvent<PointerEvent>) => onPointerDown(e, cells[Math.floor((e.instanceId ?? 0) / parts.length)]);
  return (
    <instancedMesh key={total} ref={ref} args={[undefined, undefined, total]} onPointerDown={down}>
      <boxGeometry args={[BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE]} />
      <meshLambertMaterial color={new Color(color)} />
    </instancedMesh>
  );
}

/** A friend that hops slowly around its spot in its home area. */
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

/** Keeps the camera over the world while he slides it around, glides it to a newly opened area, and reports
 * where it looks (rounded "x,z") for tests. */
function CameraRig({ world, focus, onTarget }: { world: World; focus: { x: number; z: number } | null; onTarget(t: string): void }) {
  const controls = useThree((st) => st.controls) as OrbitControlsImpl | null;
  const camera = useThree((st) => st.camera);
  const glide = useRef<{ from: Vector3; to: Vector3; start: number | null } | null>(null);

  const moveTo = (x: number, z: number) => {
    if (!controls) return;
    const dx = x - controls.target.x;
    const dz = z - controls.target.z;
    controls.target.set(x, controls.target.y, z);
    camera.position.set(camera.position.x + dx, camera.position.y, camera.position.z + dz);
  };

  useEffect(() => {
    if (!controls) return;
    const report = () => onTarget(`${Math.round(controls.target.x)},${Math.round(controls.target.z)}`);
    const clamp = () => {
      const t = clampTarget({ x: controls.target.x, z: controls.target.z }, world.bounds);
      if (t.x !== controls.target.x || t.z !== controls.target.z) moveTo(t.x, t.z);
      report();
    };
    report();
    controls.addEventListener("change", clamp);
    return () => controls.removeEventListener("change", clamp);
  });

  useEffect(() => {
    if (!controls || !focus) return;
    glide.current = { from: controls.target.clone(), to: new Vector3(focus.x + 0.5, controls.target.y, focus.z + 0.5), start: null };
  }, [controls, focus]);

  useFrame(({ clock }) => {
    const g = glide.current;
    if (!g || !controls) return;
    g.start ??= clock.elapsedTime;
    const k = Math.min(1, (clock.elapsedTime - g.start) / REVEAL_S);
    const ease = k * k * (3 - 2 * k);
    moveTo(g.from.x + (g.to.x - g.from.x) * ease, g.from.z + (g.to.z - g.from.z) * ease);
    controls.update();
    if (k >= 1) glide.current = null;
  });
  return null;
}

export function IslandScene({ world, open, revealing, focus, blocks, scenery, creatures, colors, onPlace, onRemove, onCloudPress }: SceneProps) {
  const [ready, setReady] = useState(false);
  const canvasRef = useRef<HTMLDivElement>(null);
  const byType = useMemo(() => {
    const groups: Record<string, Pos[]> = {};
    for (const [key, type] of Object.entries(blocks)) (groups[type] ??= []).push(parseKey(key));
    return groups;
  }, [blocks]);
  // Scenery grouped by type and look ("rock pebbles", "rock boulder", "bush bush"...).
  const sceneryGroups = useMemo(() => {
    const groups: Record<string, { type: string; look: Look; cells: Pos[] }> = {};
    for (const [key, type] of scenery) {
      const look = lookOf(type, key, scenery);
      (groups[`${type} ${look}`] ??= { type, look, cells: [] }).cells.push(parseKey(key));
    }
    return Object.entries(groups);
  }, [scenery]);
  const minZoom = minZoomFor(Math.max(world.bounds.sizeX, world.bounds.sizeZ), PORTRAIT_WIDTH_PX);

  const press = useRef<{ x: number; y: number; at: number; place: Pos; block: Pos; timer: number; done: boolean; onGround: boolean } | null>(null);
  const touches = useRef(0);

  const down = (e: ThreeEvent<PointerEvent>, isGround: boolean, hit?: Pos) => {
    e.stopPropagation();
    if (!e.face || touches.current > 1) return;
    const cells = hit ? { block: hit, place: placeBeside(hit, e.face.normal) } : cellFromHit(e.point, e.face.normal);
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
    <div ref={canvasRef} className="island-canvas" data-ready={String(ready)}
         onPointerDownCapture={() => { touches.current += 1; if (touches.current > 1 && press.current) { window.clearTimeout(press.current.timer); press.current = null; } }}
         onPointerUp={up} onPointerCancel={() => { touches.current = 0; press.current = null; }} onPointerMove={move}>
      <Canvas orthographic camera={{ position: [14, 14, 14], zoom: START_ZOOM, near: -200, far: 400 }} dpr={[1, 2]}>
        <FirstFrame onReady={() => setReady(true)} />
        <color attach="background" args={["#bfe3f5"]} />
        <ambientLight intensity={1.6} />
        <directionalLight position={[6, 12, 4]} intensity={2.2} />
        <WorldGround world={world} open={open} revealing={revealing} onPointerDown={(e) => down(e, true)} onCloudPress={onCloudPress} />
        {sceneryGroups.map(([id, g]) => (
          <Cubes key={`s-${id}`} cells={g.cells} color={world.sceneryColors[g.type] ?? "#ffffff"} parts={partsOf(g.look)}
                 onPointerDown={(e, cell) => down(e, false, cell)} />
        ))}
        {Object.entries(byType).map(([type, cells]) => (
          <Cubes key={type} cells={cells} color={colors[type] ?? "#ffffff"} onPointerDown={(e, cell) => down(e, false, cell)} />
        ))}
        {creatures.map((c, i) => <Creature key={c.id} color={c.color} home={c.spot} seed={i * 1.7} />)}
        <OrbitControls makeDefault enablePan screenSpacePanning={false} minPolarAngle={POLAR} maxPolarAngle={POLAR}
                       minZoom={minZoom} maxZoom={110} touches={{ ONE: TOUCH.PAN, TWO: TOUCH.DOLLY_ROTATE }}
                       mouseButtons={{ LEFT: MOUSE.PAN, MIDDLE: MOUSE.DOLLY, RIGHT: MOUSE.ROTATE }} />
        <CameraRig world={world} focus={focus} onTarget={(t) => { if (canvasRef.current) canvasRef.current.dataset.target = t; }} />
      </Canvas>
    </div>
  );
}
