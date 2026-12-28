import { describe, expect, it } from "vitest";
import { manifestFixture, tinyWorldFile } from "../test/fixtures";
import { friendHome } from "./friends";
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
});
