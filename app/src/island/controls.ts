import type { World } from "../world/world";
import type { Pos } from "./voxel";

/** Keeps the camera's target (the point it looks at, on the ground) over the world. */
export function clampTarget(t: { x: number; z: number }, b: World["bounds"]): { x: number; z: number } {
  const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));
  return { x: clamp(t.x, b.minX, b.minX + b.sizeX - 1), z: clamp(t.z, b.minZ, b.minZ + b.sizeZ - 1) };
}

/** The widest zoom (pixels per block) at which the world's diagonal still fits the screen's width. */
export function minZoomFor(sizeCells: number, viewportPx: number): number {
  return viewportPx / (sizeCells * Math.SQRT2);
}

export const LONG_PRESS_MS = 500;
/** Finger movement (px) beyond which a touch is a drag (rotate), not a tap. */
export const TAP_SLOP_PX = 12;

export type Gesture = "tap" | "long-press" | "drag";

export function classifyGesture(durationMs: number, movedPx: number): Gesture {
  if (movedPx > TAP_SLOP_PX) return "drag";
  return durationMs >= LONG_PRESS_MS ? "long-press" : "tap";
}

interface Vec { x: number; y: number; z: number }

/** From a hit on a face: the empty cell beside that face (to place) and the cell that was hit (to remove). */
export function cellFromHit(point: Vec, normal: Vec): { place: Pos; block: Pos } {
  const cell = (sign: number): Pos => ({
    x: Math.floor(point.x + sign * normal.x * 0.5),
    y: Math.floor(point.y + sign * normal.y * 0.5),
    z: Math.floor(point.z + sign * normal.z * 0.5),
  });
  return { place: cell(1), block: cell(-1) };
}

export type PressAction = "place" | "remove" | "none";

/** What a finished press does. Holding on the ground has no other meaning, so a slow press there still places. */
export function pressAction(gesture: Gesture, onGround: boolean): PressAction {
  if (gesture === "drag") return "none";
  if (gesture === "long-press" && !onGround) return "remove";
  return "place";
}
