import type { Pos } from "./voxel";

/** One box of a scenery look: its centre inside the cell (0..1 on each axis) and its size. */
export interface Part { x: number; y: number; z: number; sx: number; sy: number; sz: number }

/** How a scenery cube is drawn. Only "cube" looks like a building block; bushes, rocks and flowers must not. */
export type Look = "cube" | "small" | "bush" | "pebbles" | "boulder";

/** Low scenery drawn as half-size cubes on the ground, so a flower reads as a flower and not a block. */
const SMALL = new Set(["flower_red", "flower_yellow", "flower_white", "flower_purple", "mushroom", "deadbush",
  "shell", "ember", "lilypad"]);

const box = (x: number, y: number, z: number, sx: number, sy = sx, sz = sx): Part => ({ x, y, z, sx, sy, sz });

const PARTS: Record<Look, Part[]> = {
  cube: [box(0.5, 0.5, 0.5, 1)],
  small: [box(0.5, 0.25, 0.5, 0.5)],
  // Four low leafy cubes and one on top: a round clump.
  bush: [box(0.29, 0.21, 0.29, 0.42), box(0.71, 0.21, 0.29, 0.42), box(0.29, 0.21, 0.71, 0.42),
         box(0.71, 0.21, 0.71, 0.42), box(0.5, 0.55, 0.5, 0.46)],
  // Two flat stones lying on the ground.
  pebbles: [box(0.36, 0.1, 0.4, 0.4, 0.2, 0.34), box(0.7, 0.08, 0.66, 0.28, 0.16, 0.26)],
  // Overlapping boxes of different sizes: an uneven stone, still filling most of its cell.
  boulder: [box(0.5, 0.45, 0.5, 0.9, 0.9, 0.76), box(0.47, 0.5, 0.52, 0.72, 0.84, 0.94), box(0.54, 0.62, 0.46, 0.6, 0.76, 0.6)],
};

/** The look of one scenery cube. A rock with another rock above or below it is part of a boulder. */
export function lookOf(type: string, key: string, scenery: Map<string, string>): Look {
  if (SMALL.has(type)) return "small";
  if (type === "bush") return "bush";
  if (type !== "rock") return "cube";
  const [x, y, z] = key.split(",").map(Number);
  const stacked = scenery.get(`${x},${y + 1},${z}`) === "rock" || scenery.get(`${x},${y - 1},${z}`) === "rock";
  return stacked ? "boulder" : "pebbles";
}

export function partsOf(look: Look): Part[] {
  return PARTS[look];
}

/** The cell beside the face he tapped: the tapped cell moved one step along the face's main direction. */
export function placeBeside(cell: Pos, normal: Pos): Pos {
  const ax = Math.abs(normal.x), ay = Math.abs(normal.y), az = Math.abs(normal.z);
  if (ay >= ax && ay >= az) return { ...cell, y: cell.y + Math.sign(normal.y) };
  if (ax >= az) return { ...cell, x: cell.x + Math.sign(normal.x) };
  return { ...cell, z: cell.z + Math.sign(normal.z) };
}
