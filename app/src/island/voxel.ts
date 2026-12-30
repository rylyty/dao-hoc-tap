import { MAX_HEIGHT, UNDO_DEPTH } from "../engine/tuning";
import { areaAt, groundHeight, type World } from "../world/world";

export interface Pos { x: number; y: number; z: number }
/** place/remove move one of his blocks; clear takes away one scenery cube (type = scenery type). */
export type Action = { kind: "place" | "remove" | "clear"; key: string; type: string };

/** His blocks ("x,y,z" → block type), the blocks in hand, the scenery cubes he cleared, and the last UNDO_DEPTH
 * actions (the game store keeps the history while the app is open; it is not saved). */
export interface IslandState {
  blocks: Record<string, string>;
  inventory: Record<string, number>;
  cleared: string[];
  history: Action[];
}

/** The world and the areas open to him (from openAreaIds). */
export interface Ground { world: World; open: Set<string> }

export type Refusal = "no-blocks" | "outside" | "locked" | "too-high" | "occupied" | "empty" | "nothing-to-undo";
export type Result = { ok: true; state: IslandState } | { ok: false; reason: Refusal };

export const voxelKey = ({ x, y, z }: Pos) => `${x},${y},${z}`;

export function parseKey(key: string): Pos {
  const [x, y, z] = key.split(",").map(Number);
  return { x, y, z };
}

/** The world's scenery he can still see: minus what he cleared, minus cubes his blocks sit in (old saves). */
export function visibleScenery(world: World, blocks: Record<string, string>, cleared: string[]): Map<string, string> {
  const gone = new Set(cleared);
  const out = new Map<string, string>();
  for (const [key, type] of world.scenery) if (!gone.has(key) && !blocks[key]) out.set(key, type);
  return out;
}

function sceneryAt(g: Ground, s: IslandState, key: string): string | undefined {
  const type = g.world.scenery.get(key);
  return type && !s.cleared.includes(key) && !s.blocks[key] ? type : undefined;
}

const record = (history: Action[], a: Action) => [...history, a].slice(-UNDO_DEPTH);
const fail = (reason: Refusal): Result => ({ ok: false, reason });
const without = (blocks: Record<string, string>, key: string) => {
  const { [key]: _, ...rest } = blocks;
  void _;
  return rest;
};
const add = (inv: Record<string, number>, type: string, n: number) => ({ ...inv, [type]: (inv[type] ?? 0) + n });

/** Where a cell stands: outside the world or under its ground, in a locked area, or fine. */
function where(pos: Pos, g: Ground): Refusal | null {
  const area = areaAt(g.world, pos.x, pos.z);
  if (!area || pos.y < groundHeight(g.world, pos.x, pos.z)) return "outside";
  return g.open.has(area.id) ? null : "locked";
}

export function place(s: IslandState, pos: Pos, type: string, g: Ground): Result {
  const refusal = where(pos, g);
  if (refusal) return fail(refusal);
  if (pos.y - groundHeight(g.world, pos.x, pos.z) >= MAX_HEIGHT) return fail("too-high");
  if ((s.inventory[type] ?? 0) <= 0) return fail("no-blocks");
  const key = voxelKey(pos);
  if (s.blocks[key] || sceneryAt(g, s, key)) return fail("occupied");
  return { ok: true, state: {
    ...s,
    blocks: { ...s.blocks, [key]: type },
    inventory: add(s.inventory, type, -1),
    history: record(s.history, { kind: "place", key, type }),
  } };
}

/** Take back one of his blocks (it returns to the inventory), or clear one visible scenery cube (gives nothing).
 * Ground and water are never removable. */
export function remove(s: IslandState, pos: Pos, g: Ground): Result {
  const refusal = where(pos, g);
  if (refusal) return fail(refusal === "outside" ? "empty" : refusal);
  const key = voxelKey(pos);
  const type = s.blocks[key];
  if (type) {
    return { ok: true, state: {
      ...s, blocks: without(s.blocks, key), inventory: add(s.inventory, type, 1),
      history: record(s.history, { kind: "remove", key, type }),
    } };
  }
  const scenery = sceneryAt(g, s, key);
  if (!scenery) return fail("empty");
  return { ok: true, state: {
    ...s, cleared: [...s.cleared, key], history: record(s.history, { kind: "clear", key, type: scenery }),
  } };
}

/** Reverse the last action, restoring the map, the inventory and the cleared scenery. */
export function undo(s: IslandState): Result {
  const last = s.history.at(-1);
  if (!last) return fail("nothing-to-undo");
  const history = s.history.slice(0, -1);
  if (last.kind === "clear") return { ok: true, state: { ...s, history, cleared: s.cleared.filter((k) => k !== last.key) } };
  if (last.kind === "place") {
    return { ok: true, state: { ...s, history, blocks: without(s.blocks, last.key), inventory: add(s.inventory, last.type, 1) } };
  }
  return { ok: true, state: { ...s, history, blocks: { ...s.blocks, [last.key]: last.type }, inventory: add(s.inventory, last.type, -1) } };
}

/** Clearings as they should be when the save meets the world: scenery inside one of his blocks counts as cleared
 * (old saves, and later world versions that grow scenery into his builds), and clearings of scenery the world no
 * longer has are dropped. Without this, taking such a block back would make a flower pop up out of nowhere. */
export function settleClearings(world: World, blocks: Record<string, string>, cleared: string[]): string[] {
  const kept = cleared.filter((k) => world.scenery.has(k));
  const under = Object.keys(blocks).filter((k) => world.scenery.has(k) && !kept.includes(k));
  return [...kept, ...under];
}
