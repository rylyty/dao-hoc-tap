import { describe, expect, it } from "vitest";
import { ISLAND_MIN_ZOOM, landCells, landHalf, place, remove, undo, voxelKey, type IslandState } from "./voxel";
import { MAX_HEIGHT, UNDO_DEPTH } from "../engine/tuning";

const land = landCells(["start"]);
const start = (inventory: Record<string, number> = { grass: 2 }): IslandState => ({ blocks: {}, inventory, history: [] });
const at = (x: number, y: number, z: number) => ({ x, y, z });

function ok(r: ReturnType<typeof place>): IslandState {
  if (!r.ok) throw new Error(`expected ok, got ${r.reason}`);
  return r.state;
}

describe("island voxels", () => {
  it("uses the spec's limits", () => {
    expect(MAX_HEIGHT).toBe(12);
    expect(UNDO_DEPTH).toBe(1000);
  });

  it("starts with an 8×8 patch of land and grows by a ring of 2 per topic patch", () => {
    expect(land.size).toBe(64);
    expect(land.has("-4,-4")).toBe(true);
    expect(land.has("4,0")).toBe(false);
    expect(landCells(["start", "cd01"]).size).toBe(144);
    expect(landCells(["start", "cd01", "cd02"]).size).toBe(256);
  });

  it("places a block, taking it from the inventory", () => {
    const s = ok(place(start(), at(0, 0, 0), "grass", land));
    expect(s.blocks[voxelKey(at(0, 0, 0))]).toBe("grass");
    expect(s.inventory.grass).toBe(1);
  });

  it("refuses with nothing in the inventory, outside land, too high or on a taken cell — inventory unchanged", () => {
    const s0 = start({ grass: 0, dirt: 3 });
    expect(place(s0, at(0, 0, 0), "grass", land)).toMatchObject({ ok: false, reason: "no-blocks" });
    expect(place(s0, at(9, 0, 0), "dirt", land)).toMatchObject({ ok: false, reason: "outside" });
    expect(place(s0, at(0, MAX_HEIGHT, 0), "dirt", land)).toMatchObject({ ok: false, reason: "too-high" });
    expect(place(s0, at(0, -1, 0), "dirt", land)).toMatchObject({ ok: false, reason: "outside" });
    const s1 = ok(place(s0, at(0, 0, 0), "dirt", land));
    const r = place(s1, at(0, 0, 0), "dirt", land);
    expect(r).toMatchObject({ ok: false, reason: "occupied" });
    expect(s1.inventory.dirt).toBe(2);
  });

  it("removing gives the block back; removing an empty cell is refused", () => {
    const s1 = ok(place(start(), at(1, 0, 1), "grass", land));
    const s2 = ok(remove(s1, at(1, 0, 1)));
    expect(s2.blocks).toEqual({});
    expect(s2.inventory.grass).toBe(2);
    expect(remove(s2, at(1, 0, 1))).toMatchObject({ ok: false, reason: "empty" });
  });

  it("undo restores both the map and the inventory, for the last UNDO_DEPTH actions only", () => {
    let s = start({ grass: 1 });
    for (let i = 0; i < UNDO_DEPTH + 2; i++) s = ok(i % 2 ? remove(s, at(0, 0, 0)) : place(s, at(0, 0, 0), "grass", land));
    expect(s.history).toHaveLength(UNDO_DEPTH);
    for (let i = 0; i < UNDO_DEPTH; i++) s = ok(undo(s));
    expect(undo(s)).toMatchObject({ ok: false, reason: "nothing-to-undo" });
    let r = ok(remove(ok(place(start(), at(0, 0, 0), "grass", land)), at(0, 0, 0)));
    r = ok(undo(r));
    expect(r.blocks["0,0,0"]).toBe("grass");
    expect(r.inventory.grass).toBe(1);
  });

  it("undo takes back everything built this visit, across a change of block type", () => {
    let s = start({ grass: 10, dirt: 20 });
    for (let x = 0; x < 3; x++) s = ok(place(s, at(x, 0, 0), "grass", land));
    for (let i = 0; i < 12; i++) s = ok(place(s, at(i % 4, 1 + Math.floor(i / 4), 0), "dirt", land));
    for (let i = 0; i < 15; i++) s = ok(undo(s));
    expect(s.blocks).toEqual({});
    expect(s.inventory).toEqual({ grass: 10, dirt: 20 });
    expect(undo(s)).toMatchObject({ ok: false, reason: "nothing-to-undo" });
  });

  it("does not mutate the state it is given", () => {
    const s = start();
    const copy = structuredClone(s);
    place(s, at(0, 0, 0), "grass", land);
    expect(s).toEqual(copy);
  });
});

describe("land for all of semester 1", () => {
  const patches = (topics: number) => ["start", ...Array.from({ length: topics }, (_, i) => `cd0${i + 1}`)];

  it("keeps the land of topics 1–3 as it shipped, then grows one cell a side per topic", () => {
    expect([0, 1, 2, 3].map((n) => landHalf(patches(n)))).toEqual([4, 6, 8, 10]);
    expect([4, 5, 6, 7].map((n) => landHalf(patches(n)))).toEqual([11, 12, 13, 14]);
    expect(landCells(patches(7)).size).toBe(28 * 28);
  });

  it("fits a fully grown island across an iPad in portrait at the widest zoom", () => {
    const IPAD_PORTRAIT_WIDTH = 820;
    const diagonal = 2 * landHalf(patches(7)) * Math.SQRT2;
    expect(diagonal * ISLAND_MIN_ZOOM).toBeLessThanOrEqual(IPAD_PORTRAIT_WIDTH);
  });
});

describe("land for the whole year", () => {
  const patches = (topics: number) => ["start", ...Array.from({ length: topics }, (_, i) => `cd${String(i + 1).padStart(2, "0")}`)];

  it("grows one cell a side for topics 8 and 9, then stops at 32×32", () => {
    expect([8, 9, 10, 11, 12, 13, 14].map((n) => landHalf(patches(n)))).toEqual([15, 16, 16, 16, 16, 16, 16]);
    expect(landCells(patches(14)).size).toBe(32 * 32);
  });

  it("still fits across an iPad in portrait at the widest zoom with all 14 topics", () => {
    const IPAD_PORTRAIT_WIDTH = 820;
    expect(2 * landHalf(patches(14)) * Math.SQRT2 * ISLAND_MIN_ZOOM).toBeLessThanOrEqual(IPAD_PORTRAIT_WIDTH);
  });
});
