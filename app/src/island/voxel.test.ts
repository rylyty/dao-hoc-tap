import { describe, expect, it } from "vitest";
import { place, remove, settleClearings, undo, visibleScenery, voxelKey, type Ground, type IslandState } from "./voxel";
import { MAX_HEIGHT, UNDO_DEPTH } from "../engine/tuning";
import { tinyWorldFile } from "../test/fixtures";
import { parseWorld } from "../world/world";

/** tinyWorld: `start` where x < 0, `math/t1` where x ≥ 0; hill of 2 at (2,2), water at (3,3),
 * a trunk at (−2,0,−2) and a flower at (−3,0,−3). Both areas open unless a test says otherwise. */
const world = parseWorld(tinyWorldFile());
const g: Ground = { world, open: new Set(["start", "math/t1"]) };
const startOnly: Ground = { world, open: new Set(["start"]) };
const start = (inventory: Record<string, number> = { grass: 2 }): IslandState => ({ blocks: {}, inventory, cleared: [], history: [] });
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

  it("places a block, taking it from the inventory", () => {
    const s = ok(place(start(), at(0, 0, 0), "grass", g));
    expect(s.blocks[voxelKey(at(0, 0, 0))]).toBe("grass");
    expect(s.inventory.grass).toBe(1);
  });

  it("refuses with nothing in the inventory, outside the world, too high or on a taken cell — inventory unchanged", () => {
    const s0 = start({ grass: 0, dirt: 3 });
    expect(place(s0, at(0, 0, 0), "grass", g)).toMatchObject({ ok: false, reason: "no-blocks" });
    expect(place(s0, at(9, 0, 0), "dirt", g)).toMatchObject({ ok: false, reason: "outside" });
    expect(place(s0, at(0, MAX_HEIGHT, 0), "dirt", g)).toMatchObject({ ok: false, reason: "too-high" });
    expect(place(s0, at(0, -1, 0), "dirt", g)).toMatchObject({ ok: false, reason: "outside" });
    const s1 = ok(place(s0, at(0, 0, 0), "dirt", g));
    expect(place(s1, at(0, 0, 0), "dirt", g)).toMatchObject({ ok: false, reason: "occupied" });
    expect(s1.inventory.dirt).toBe(2);
  });

  it("places on a hill at its ground height and refuses below it", () => {
    expect(place(start(), at(2, 2, 2), "grass", g).ok).toBe(true);
    expect(place(start(), at(2, 1, 2), "grass", g)).toMatchObject({ ok: false, reason: "outside" });
  });

  it("the height limit counts from the ground", () => {
    expect(place(start(), at(2, 2 + MAX_HEIGHT - 1, 2), "grass", g).ok).toBe(true);
    expect(place(start(), at(2, 2 + MAX_HEIGHT, 2), "grass", g)).toMatchObject({ ok: false, reason: "too-high" });
  });

  it("builds a bridge on water at y 0", () => {
    expect(place(start(), at(3, 0, 3), "grass", g).ok).toBe(true);
  });

  it("refuses to place or remove in a locked area", () => {
    expect(place(start(), at(0, 0, 0), "grass", startOnly)).toMatchObject({ ok: false, reason: "locked" });
    const built = ok(place(start(), at(0, 0, 0), "grass", g));
    expect(remove(built, at(0, 0, 0), startOnly)).toMatchObject({ ok: false, reason: "locked" });
  });

  it("removing gives the block back; removing an empty cell is refused", () => {
    const s1 = ok(place(start(), at(1, 0, 1), "grass", g));
    const s2 = ok(remove(s1, at(1, 0, 1), g));
    expect(s2.blocks).toEqual({});
    expect(s2.inventory.grass).toBe(2);
    expect(remove(s2, at(1, 0, 1), g)).toMatchObject({ ok: false, reason: "empty" });
  });

  it("scenery blocks placing until cleared", () => {
    const trunk = at(-2, 0, -2);
    expect(place(start(), trunk, "grass", g)).toMatchObject({ ok: false, reason: "occupied" });
    const s1 = ok(remove(start(), trunk, g));
    expect(s1.inventory).toEqual({ grass: 2 });
    expect(s1.cleared).toEqual(["-2,0,-2"]);
    expect(s1.history.at(-1)).toEqual({ kind: "clear", key: "-2,0,-2", type: "trunk" });
    expect(remove(s1, trunk, g)).toMatchObject({ ok: false, reason: "empty" });
    expect(place(s1, trunk, "grass", g).ok).toBe(true);
  });

  it("clear, place, undo, undo brings back the scenery and the inventory", () => {
    const trunk = at(-2, 0, -2);
    let s = ok(remove(start(), trunk, g));
    s = ok(place(s, trunk, "grass", g));
    s = ok(undo(s));
    expect(s.blocks).toEqual({});
    expect(s.inventory.grass).toBe(2);
    expect(s.cleared).toEqual(["-2,0,-2"]);
    s = ok(undo(s));
    expect(s.cleared).toEqual([]);
    expect(visibleScenery(world, s.blocks, s.cleared).get("-2,0,-2")).toBe("trunk");
    expect(s.inventory).toEqual({ grass: 2 });
    expect(place(s, trunk, "grass", g)).toMatchObject({ ok: false, reason: "occupied" });
  });

  it("ground and water cannot be removed", () => {
    expect(remove(start(), at(0, -1, 0), g)).toMatchObject({ ok: false, reason: "empty" });
    expect(remove(start(), at(3, -1, 3), g)).toMatchObject({ ok: false, reason: "empty" });
  });

  it("his blocks hide the scenery they sit in", () => {
    const blocks = { "-3,0,-3": "stone" };
    const shown = visibleScenery(world, blocks, []);
    expect(shown.has("-3,0,-3")).toBe(false);
    expect(shown.get("-2,0,-2")).toBe("trunk");
    const s: IslandState = { ...start(), blocks };
    expect(place(s, at(-3, 1, -3), "grass", g).ok).toBe(true);
  });

  it("scenery under one of his old blocks counts as cleared, so taking the block back leaves the spot empty", () => {
    const blocks = { "-3,0,-3": "stone" };
    const cleared = settleClearings(world, blocks, []);
    expect(cleared).toEqual(["-3,0,-3"]);
    const s = ok(remove({ ...start(), blocks, cleared }, at(-3, 0, -3), g));
    expect(visibleScenery(world, s.blocks, s.cleared).has("-3,0,-3")).toBe(false);
    expect(s.inventory.stone).toBe(1);
  });

  it("settling drops clearings of scenery the world no longer has and keeps the rest", () => {
    expect(settleClearings(world, {}, ["-2,0,-2", "9,9,9"])).toEqual(["-2,0,-2"]);
    expect(settleClearings(world, { "-2,0,-2": "wood" }, ["-2,0,-2"])).toEqual(["-2,0,-2"]);
  });

  it("placing on top of scenery is allowed", () => {
    expect(place(start(), at(-2, 1, -2), "grass", g).ok).toBe(true);
  });

  it("undo restores both the map and the inventory, for the last UNDO_DEPTH actions only", () => {
    let s = start({ grass: 1 });
    for (let i = 0; i < UNDO_DEPTH + 2; i++) s = ok(i % 2 ? remove(s, at(0, 0, 0), g) : place(s, at(0, 0, 0), "grass", g));
    expect(s.history).toHaveLength(UNDO_DEPTH);
    for (let i = 0; i < UNDO_DEPTH; i++) s = ok(undo(s));
    expect(undo(s)).toMatchObject({ ok: false, reason: "nothing-to-undo" });
    let r = ok(remove(ok(place(start(), at(0, 0, 0), "grass", g)), at(0, 0, 0), g));
    r = ok(undo(r));
    expect(r.blocks["0,0,0"]).toBe("grass");
    expect(r.inventory.grass).toBe(1);
  });

  it("undo takes back everything built this visit, across a change of block type", () => {
    let s = start({ grass: 10, dirt: 20 });
    for (let x = 0; x < 3; x++) s = ok(place(s, at(x, 0, 0), "grass", g));
    for (let i = 0; i < 12; i++) s = ok(place(s, at(i % 4, 1 + Math.floor(i / 4), 0), "dirt", g));
    for (let i = 0; i < 15; i++) s = ok(undo(s));
    expect(s.blocks).toEqual({});
    expect(s.inventory).toEqual({ grass: 10, dirt: 20 });
    expect(undo(s)).toMatchObject({ ok: false, reason: "nothing-to-undo" });
  });

  it("does not mutate the state it is given", () => {
    const s = start();
    const copy = structuredClone(s);
    place(s, at(0, 0, 0), "grass", g);
    remove(s, at(-2, 0, -2), g);
    expect(s).toEqual(copy);
  });
});
