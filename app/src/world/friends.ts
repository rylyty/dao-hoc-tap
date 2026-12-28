import { MAX_HEIGHT } from "../engine/tuning";
import type { Manifest } from "../content/manifest";
import { areaCells, groundHeight, isWater, type World } from "./world";

/** The area a friend lives in: the area of the first topic that teaches its skill, while that area is open;
 * otherwise the start forest. */
export function friendHome(manifest: Manifest, w: World, open: Set<string>, skillId: string): string {
  const topic = manifest.topics.find((t) => t.lessons.some((l) => l.skills.includes(skillId)));
  const area = topic && w.areas.find((a) => a.topic === topic.id);
  return area && open.has(area.id) ? area.id : "start";
}

/** Blocks stack MAX_HEIGHT high and scenery a few cubes more: this many cells above the ground covers both. */
const COLUMN_SCAN = MAX_HEIGHT + 8;

function hash(s: string): number {
  let h = 7;
  for (const ch of s) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return h;
}

/** Where a friend stands: a dry cell of its home area picked by its id, on top of the highest block or scenery cube
 * in that column (or the ground). */
export function friendSpot(w: World, areaId: string, friendId: string, blocks: Record<string, string>,
                           scenery: Map<string, string>): { x: number; y: number; z: number } {
  const dry = areaCells(w, areaId).filter((c) => !isWater(w, c.x, c.z));
  const cells = dry.length > 0 ? dry : [{ x: 0, z: 0 }];
  const { x, z } = cells[hash(friendId) % cells.length];
  const ground = groundHeight(w, x, z);
  const taken = (h: number) => blocks[`${x},${h},${z}`] !== undefined || scenery.has(`${x},${h},${z}`);
  let y = ground;
  for (let h = ground; h < ground + COLUMN_SCAN; h++) if (taken(h)) y = h + 1;
  return { x, y, z };
}
