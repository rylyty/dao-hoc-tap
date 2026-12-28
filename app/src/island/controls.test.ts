import { describe, expect, it } from "vitest";
import { clampTarget, classifyGesture, LONG_PRESS_MS, cellFromHit, minZoomFor, pressAction } from "./controls";

describe("island touch controls", () => {
  it("a short still touch is a tap, a 500 ms still touch is a long press, movement is a drag", () => {
    expect(LONG_PRESS_MS).toBe(500);
    expect(classifyGesture(120, 3)).toBe("tap");
    expect(classifyGesture(520, 4)).toBe("long-press");
    expect(classifyGesture(150, 40)).toBe("drag");
  });

  it("places on the cell beside the tapped face and removes the tapped block", () => {
    // top face of the ground at y = 0, tapped near the middle of cell (2, -3)
    expect(cellFromHit({ x: 2.4, y: 0, z: -2.6 }, { x: 0, y: 1, z: 0 })).toEqual({ place: { x: 2, y: 0, z: -3 }, block: { x: 2, y: -1, z: -3 } });
    // east face of block (0,0,0) at x = 1
    expect(cellFromHit({ x: 1, y: 0.5, z: 0.5 }, { x: 1, y: 0, z: 0 })).toEqual({ place: { x: 1, y: 0, z: 0 }, block: { x: 0, y: 0, z: 0 } });
  });

  it("a half-size flower standing in cell (0,0,0) is tapped like a whole block", () => {
    // its top face is at y = 0.5: place on top of it, or hold to clear it
    expect(cellFromHit({ x: 0.5, y: 0.5, z: 0.4 }, { x: 0, y: 1, z: 0 })).toEqual({ place: { x: 0, y: 1, z: 0 }, block: { x: 0, y: 0, z: 0 } });
    // its east face is at x = 0.75
    expect(cellFromHit({ x: 0.75, y: 0.2, z: 0.5 }, { x: 1, y: 0, z: 0 })).toEqual({ place: { x: 1, y: 0, z: 0 }, block: { x: 0, y: 0, z: 0 } });
  });

  it("a press on the ground always places, however slow; on a block a hold removes and a tap places on top", () => {
    expect(pressAction("tap", true)).toBe("place");
    expect(pressAction("long-press", true)).toBe("place");
    expect(pressAction("tap", false)).toBe("place");
    expect(pressAction("long-press", false)).toBe("remove");
    expect(pressAction("drag", true)).toBe("none");
  });

  it("clampTarget keeps the view over the world", () => {
    const bounds = { minX: -32, minZ: -32, sizeX: 64, sizeZ: 64 };
    expect(clampTarget({ x: -100, z: 100 }, bounds)).toEqual({ x: -32, z: 31 });
    expect(clampTarget({ x: 3.5, z: -2 }, bounds)).toEqual({ x: 3.5, z: -2 });
  });

  it("minZoomFor fits the whole world on an 820 px portrait screen", () => {
    const zoom = minZoomFor(64, 820);
    expect(zoom * 64 * Math.SQRT2).toBeLessThanOrEqual(820);
    expect(zoom).toBeGreaterThan(8);
  });
});
