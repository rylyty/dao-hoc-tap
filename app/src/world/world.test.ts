import { describe, expect, it, vi } from "vitest";
import { tinyWorldFile } from "../test/fixtures";
import { areaAt, areaCells, areaCentre, areaOpenedText, groundHeight, isWater, loadWorld, openAreaIds, parseWorld } from "./world";

const tiny = () => parseWorld(tinyWorldFile());

describe("the world file", () => {
  it("refuses a file it does not understand", () => {
    expect(() => parseWorld({ ...tinyWorldFile(), schema_version: 2 })).toThrow(/world: /);
    const short = tinyWorldFile();
    short.height_rows[3] = "000";
    expect(() => parseWorld(short)).toThrow(/world: /);
    expect(() => parseWorld(null)).toThrow(/world: /);
  });

  it("reads each cell's area, height and water from the rows", () => {
    const w = tiny();
    expect(w.bounds).toEqual({ minX: -4, minZ: -4, sizeX: 8, sizeZ: 8 });
    expect(areaAt(w, -4, -4)?.id).toBe("start");
    expect(areaAt(w, 3, 3)?.id).toBe("math/t1");
    expect(areaAt(w, 4, 0)).toBeNull();
    expect(areaAt(w, 0, -5)).toBeNull();
    expect(groundHeight(w, 2, 2)).toBe(2);
    expect(groundHeight(w, 3, 3)).toBe(0);
    expect(isWater(w, 3, 3)).toBe(true);
    expect(isWater(w, 2, 2)).toBe(false);
    expect(w.scenery.get("-2,0,-2")).toBe("trunk");
    expect(w.sceneryColors.flower_red).toBe("#E8434B");
  });

  it("treats a '.' cell as no ground, kept for later subjects", () => {
    const f = tinyWorldFile();
    f.area_rows[0] = "." + f.area_rows[0].slice(1);
    expect(areaAt(parseWorld(f), -4, -4)).toBeNull();
  });

  it("opens the start forest and the area of every mastered topic", () => {
    const w = tiny();
    expect([...openAreaIds(w, ["start"])]).toEqual(["start"]);
    expect(openAreaIds(w, ["start", "t1"])).toEqual(new Set(["start", "math/t1"]));
  });

  it("lists an area's cells and finds its centre", () => {
    const w = tiny();
    expect(areaCells(w, "math/t1")).toHaveLength(32);
    expect(areaCentre(w, "math/t1")).toEqual({ x: 2, z: 0 });
  });

  it("names the area a topic opened", () => {
    expect(areaOpenedText(tiny(), ["t1"])).toBe("Mở vùng Đồi đá!");
    expect(areaOpenedText(tiny(), ["no-such-topic"])).toBeNull();
    expect(areaOpenedText(tiny(), [])).toBeNull();
  });

  it("the reward line names the opened area", () => {
    const f = tinyWorldFile();
    f.areas[1] = { id: "math/g2-math-cd02", subject: "math", topic: "g2-math-cd02", name: "Hồ trong", ground: "#8FD16A", side: "#A8744F" };
    expect(areaOpenedText(parseWorld(f), ["g2-math-cd02"])).toBe("Mở vùng Hồ trong!");
  });

  it("loads world.json next to the content packages", async () => {
    const fetchFn = vi.fn(async () => new Response(JSON.stringify(tinyWorldFile())));
    const w = await loadWorld("/base/content/", fetchFn as unknown as typeof fetch);
    expect(fetchFn).toHaveBeenCalledWith("/base/content/world.json");
    expect(areaAt(w, 0, 0)?.id).toBe("math/t1");
  });
});
