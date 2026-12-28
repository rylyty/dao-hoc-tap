import { useFrame, type ThreeEvent } from "@react-three/fiber";
import { useLayoutEffect, useMemo, useRef } from "react";
import { Color, type Group, type InstancedMesh, type MeshLambertMaterial, Object3D } from "three";
import { areaAt, areaCells, groundHeight, isWater, type World } from "../world/world";

/** Clouds hang this high over a locked area; a revealed area's clouds fade over REVEAL_S seconds. */
const CLOUD_Y = 3.5;
export const REVEAL_S = 1.5;
const WATER = "#3d8fd9";
const BEDROCK = "#7a5f46";
/** Each cell's top is shaded a touch lighter or darker than its neighbour, so cells read as cells. */
const CHECKER = [1.04, 0.95];

/** A box over cell (x, z) from height y0 to y1; `width` cells wide (default 1), centred on the cell. */
interface Column { x: number; z: number; y0: number; y1: number; color: Color; width?: number }

const dummy = new Object3D();

/** One instanced box per column, stretched from y0 to y1, coloured per instance. */
function Columns({ columns, transparent, onPointerDown, materialRef }: {
  columns: Column[];
  transparent?: boolean;
  onPointerDown?(e: ThreeEvent<PointerEvent>): void;
  materialRef?: React.Ref<MeshLambertMaterial>;
}) {
  const ref = useRef<InstancedMesh>(null);
  useLayoutEffect(() => {
    const mesh = ref.current;
    if (!mesh) return;
    columns.forEach((c, i) => {
      dummy.position.set(c.x + 0.5, (c.y0 + c.y1) / 2, c.z + 0.5);
      dummy.scale.set(c.width ?? 1, c.y1 - c.y0, c.width ?? 1);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
      mesh.setColorAt(i, c.color);
    });
    dummy.scale.set(1, 1, 1);
    mesh.count = columns.length;
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.computeBoundingSphere();
  }, [columns]);
  if (columns.length === 0) return null;
  return (
    <instancedMesh key={columns.length} ref={ref} args={[undefined, undefined, columns.length]} onPointerDown={onPointerDown}>
      <boxGeometry args={[1, 1, 1]} />
      <meshLambertMaterial ref={materialRef} color="#ffffff" transparent={transparent} opacity={transparent ? 0.8 : 1} />
    </instancedMesh>
  );
}

function groundColumns(world: World): { tops: Column[]; sides: Column[]; water: Column[] } {
  const tops: Column[] = [];
  const sides: Column[] = [];
  const water: Column[] = [];
  const { minX, minZ, sizeX, sizeZ } = world.bounds;
  for (let x = minX; x < minX + sizeX; x++) {
    for (let z = minZ; z < minZ + sizeZ; z++) {
      const area = areaAt(world, x, z);
      if (!area) continue;
      if (isWater(world, x, z)) {
        water.push({ x, z, y0: -1, y1: 0, color: new Color(WATER) });
        continue;
      }
      const h = groundHeight(world, x, z);
      tops.push({ x, z, y0: h - 1, y1: h, color: new Color(area.ground).multiplyScalar(CHECKER[Math.abs(x + z) % 2]) });
      if (h > 0) sides.push({ x, z, y0: -1, y1: h - 1, color: new Color(area.side) });
    }
  }
  return { tops, sides, water };
}

/** Water that gently shimmers. */
function Water({ columns, onPointerDown }: { columns: Column[]; onPointerDown(e: ThreeEvent<PointerEvent>): void }) {
  const material = useRef<MeshLambertMaterial>(null);
  useFrame(({ clock }) => {
    if (material.current) material.current.opacity = 0.72 + Math.sin(clock.elapsedTime * 1.3) * 0.08;
  });
  return <Columns columns={columns} transparent onPointerDown={onPointerDown} materialRef={material} />;
}

function hash(x: number, z: number): number {
  return ((x * 73856093) ^ (z * 19349663)) >>> 0;
}

const CLOUD_TINTS = [new Color("#ffffff"), new Color("#eef5fb")];

/** A solid, lumpy cloud bank over one locked area: wide puffs on every other cell, smaller bumps on top. It drifts
 * slowly and, when the area is revealed, turns see-through and fades away. A tap on it is caught here: the cloud
 * hangs in front of ground (sometimes open ground at the forest's edge), and a tap must never build out of sight. */
function Cloud({ world, areaId, revealing, onPress }: { world: World; areaId: string; revealing: boolean; onPress(): void }) {
  const group = useRef<Group>(null);
  const material = useRef<MeshLambertMaterial>(null);
  const started = useRef<number | null>(null);
  const puffs = useMemo(() => areaCells(world, areaId).flatMap((c): Column[] => {
    const tint = CLOUD_TINTS[hash(c.x, c.z) % 2];
    const base = c.x % 2 === 0 && c.z % 2 === 0
      ? [{ x: c.x, z: c.z, y0: CLOUD_Y, y1: CLOUD_Y + 1.1, width: 2.6, color: tint }] : [];
    const bump = hash(c.x, c.z) % 5 === 0
      ? [{ x: c.x, z: c.z, y0: CLOUD_Y + 0.8, y1: CLOUD_Y + 1.7 + (hash(c.z, c.x) % 3) * 0.3, width: 1.8, color: tint }] : [];
    return [...base, ...bump];
  }), [world, areaId]);
  const seed = useMemo(() => (hash(puffs.length, areaId.length) % 100) / 10, [puffs.length, areaId]);
  useFrame(({ clock }) => {
    if (group.current) group.current.position.x = Math.sin(clock.elapsedTime * 0.15 + seed) * 0.6;
    const m = material.current;
    if (!m || !revealing) return;
    if (started.current === null) {
      started.current = clock.elapsedTime;
      m.transparent = true;
      m.needsUpdate = true;
    }
    const left = 1 - (clock.elapsedTime - started.current) / REVEAL_S;
    m.opacity = Math.max(0, left);
    if (group.current) group.current.visible = left > 0;
  });
  return (
    <group ref={group}>
      <Columns columns={puffs} materialRef={material}
               onPointerDown={revealing ? undefined : (e) => { e.stopPropagation(); onPress(); }} />
    </group>
  );
}

interface WorldGroundProps {
  world: World;
  open: Set<string>;
  /** Areas opening right now: their clouds fade away. */
  revealing: Set<string>;
  onPointerDown(e: ThreeEvent<PointerEvent>): void;
  /** A tap landed on a cloud. */
  onCloudPress(): void;
}

/** The world's ground, water and bedrock, and a cloud over each area he has not opened yet. */
export function WorldGround({ world, open, revealing, onPointerDown, onCloudPress }: WorldGroundProps) {
  const { tops, sides, water } = useMemo(() => groundColumns(world), [world]);
  const { minX, minZ, sizeX, sizeZ } = world.bounds;
  const clouded = world.areas.filter((a) => !open.has(a.id) || revealing.has(a.id));
  return (
    <>
      <Columns columns={sides} onPointerDown={onPointerDown} />
      <Columns columns={tops} onPointerDown={onPointerDown} />
      <Water columns={water} onPointerDown={onPointerDown} />
      <mesh position={[minX + sizeX / 2, -2.5, minZ + sizeZ / 2]}>
        <boxGeometry args={[sizeX, 3, sizeZ]} />
        <meshLambertMaterial color={BEDROCK} />
      </mesh>
      {clouded.map((a) => <Cloud key={a.id} world={world} areaId={a.id} revealing={revealing.has(a.id)} onPress={onCloudPress} />)}
    </>
  );
}
