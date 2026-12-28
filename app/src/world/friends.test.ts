import { describe, expect, it } from "vitest";
import { manifestFixture, tinyWorldFile } from "../test/fixtures";
import { friendHome, friendSpot } from "./friends";
import { parseWorld } from "./world";

describe("where a friend lives", () => {
  const world = parseWorld(tinyWorldFile());
  const manifest = manifestFixture();

  it("lives in the area of the topic that teaches its skill, once that area is open", () => {
    expect(friendHome(manifest, world, new Set(["start", "math/t1"]), "a")).toBe("math/t1");
  });

  it("stays in the start forest while its area is locked or the world has no area for it", () => {
    expect(friendHome(manifest, world, new Set(["start"]), "a")).toBe("start");
    expect(friendHome(manifest, world, new Set(["start", "math/t1"]), "c")).toBe("start");
  });

  it("stands on a dry cell of its home area, above whatever is built there", () => {
    const spot = friendSpot(world, "math/t1", "creature-a", {}, new Map());
    expect(spot.x).toBeGreaterThanOrEqual(0);
    expect(spot.x === 3 && spot.z === 3).toBe(false);
    expect(spot).toEqual(friendSpot(world, "math/t1", "creature-a", {}, new Map()));
    const ground = spot.x === 2 && spot.z === 2 ? 2 : 0;
    expect(spot.y).toBe(ground);
    const key = (y: number) => `${spot.x},${y},${spot.z}`;
    const higher = friendSpot(world, "math/t1", "creature-a", { [key(ground)]: "stone", [key(ground + 1)]: "wood" },
                              new Map([[key(ground + 2), "trunk"]]));
    expect(higher).toEqual({ ...spot, y: ground + 3 });
  });
});
