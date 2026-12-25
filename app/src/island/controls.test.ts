import { describe, expect, it } from "vitest";
import { classifyGesture, LONG_PRESS_MS, cellFromHit, pressAction } from "./controls";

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

  it("a press on the ground always places, however slow; on a block a hold removes and a tap places on top", () => {
    expect(pressAction("tap", true)).toBe("place");
    expect(pressAction("long-press", true)).toBe("place");
    expect(pressAction("tap", false)).toBe("place");
    expect(pressAction("long-press", false)).toBe("remove");
    expect(pressAction("drag", true)).toBe("none");
  });
});
