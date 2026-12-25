import { MAX_HEIGHT, UNDO_DEPTH } from "../engine/tuning";

export interface Pos { x: number; y: number; z: number }
type Action = { kind: "place" | "remove"; key: string; type: string };

/** Placed blocks ("x,y,z" → block type), the blocks in hand, and the last UNDO_DEPTH actions (not saved). */
export interface IslandState {
  blocks: Record<string, string>;
  inventory: Record<string, number>;
  history: Action[];
}

export type Refusal = "no-blocks" | "outside" | "too-high" | "occupied" | "empty" | "nothing-to-undo";
export type Result = { ok: true; state: IslandState } | { ok: false; reason: Refusal };

/** Half-width of the starting 8×8 patch, and how much each topic patch widens it on every side: the first
 * WIDE_RINGS topics (the land the app shipped with) by RING_PER_PATCH, later ones by LATE_RING so that a fully grown
 * island still fits the screen at ISLAND_MIN_ZOOM. It stops at MAX_HALF (32×32, reached with topic 9) because a wider
 * square no longer fits an iPad in portrait. Land only ever grows, so blocks already built stay on it. */
export const START_HALF = 4;
export const RING_PER_PATCH = 2;
export const WIDE_RINGS = 3;
export const LATE_RING = 1;
export const MAX_HALF = 16;
/** The widest the camera zooms out (pixels per block). */
export const ISLAND_MIN_ZOOM = 18;

export const voxelKey = ({ x, y, z }: Pos) => `${x},${y},${z}`;

export function parseKey(key: string): Pos {
  const [x, y, z] = key.split(",").map(Number);
  return { x, y, z };
}

/** Land cells "x,z": the start patch plus one ring per extra land patch (one per mastered topic). */
export function landHalf(patches: string[]): number {
  const rings = Math.max(0, patches.length - 1);
  const grown = START_HALF + RING_PER_PATCH * Math.min(rings, WIDE_RINGS) + LATE_RING * Math.max(0, rings - WIDE_RINGS);
  return Math.min(grown, MAX_HALF);
}

export function landCells(patches: string[]): Set<string> {
  const half = landHalf(patches);
  const cells = new Set<string>();
  for (let x = -half; x < half; x++) for (let z = -half; z < half; z++) cells.add(`${x},${z}`);
  return cells;
}

const record = (history: Action[], a: Action) => [...history, a].slice(-UNDO_DEPTH);
const fail = (reason: Refusal): Result => ({ ok: false, reason });

export function place(s: IslandState, pos: Pos, type: string, land: Set<string>): Result {
  if (pos.y < 0 || !land.has(`${pos.x},${pos.z}`)) return fail("outside");
  if (pos.y >= MAX_HEIGHT) return fail("too-high");
  if ((s.inventory[type] ?? 0) <= 0) return fail("no-blocks");
  const key = voxelKey(pos);
  if (s.blocks[key]) return fail("occupied");
  return { ok: true, state: {
    blocks: { ...s.blocks, [key]: type },
    inventory: { ...s.inventory, [type]: s.inventory[type] - 1 },
    history: record(s.history, { kind: "place", key, type }),
  } };
}

export function remove(s: IslandState, pos: Pos): Result {
  const key = voxelKey(pos);
  const type = s.blocks[key];
  if (!type) return fail("empty");
  const { [key]: _, ...blocks } = s.blocks;
  void _;
  return { ok: true, state: {
    blocks,
    inventory: { ...s.inventory, [type]: (s.inventory[type] ?? 0) + 1 },
    history: record(s.history, { kind: "remove", key, type }),
  } };
}

/** Reverse the last action, restoring both the map and the inventory. */
export function undo(s: IslandState): Result {
  const last = s.history.at(-1);
  if (!last) return fail("nothing-to-undo");
  const history = s.history.slice(0, -1);
  if (last.kind === "place") {
    const { [last.key]: _, ...blocks } = s.blocks;
    void _;
    return { ok: true, state: { blocks, history, inventory: { ...s.inventory, [last.type]: (s.inventory[last.type] ?? 0) + 1 } } };
  }
  return { ok: true, state: {
    blocks: { ...s.blocks, [last.key]: last.type },
    history,
    inventory: { ...s.inventory, [last.type]: (s.inventory[last.type] ?? 0) - 1 },
  } };
}
