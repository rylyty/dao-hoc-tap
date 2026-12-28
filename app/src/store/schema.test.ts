import { describe, expect, it } from "vitest";
import { freshState, migrate, SCHEMA_VERSION } from "./schema";
import { STARTER_BLOCKS_EACH } from "../engine/tuning";
import { manifestFixture, mastered } from "../test/fixtures";

const manifest = manifestFixture();
const NOW = new Date(2026, 11, 24, 18, 0);

describe("saved state schema", () => {
  it("starts with the starter blocks, no progress and no limit", () => {
    const s = freshState(manifest, NOW);
    expect(s.schemaVersion).toBe(SCHEMA_VERSION);
    expect(s.inventory).toEqual({ grass: STARTER_BLOCKS_EACH, dirt: STARTER_BLOCKS_EACH, wood: STARTER_BLOCKS_EACH });
    expect(s.progress).toEqual({});
    expect(s.settings.dailyLimitMin).toBeNull();
    expect(s.recoveredFromError).toBe(false);
  });

  it("keeps a valid saved state as it is", () => {
    const s = { ...freshState(manifest, NOW), stars: 3 };
    expect(migrate(JSON.parse(JSON.stringify(s)), manifest, NOW)).toEqual(s);
  });

  it("drops question ids from lessons the content no longer has", () => {
    const s = { ...freshState(manifest, NOW), seen: { "g2m-L1-L1-001": 1, "g2m-gone-L1-001": 2 },
      mistakes: { L1: ["g2m-L1-L1-002"], gone: ["g2m-gone-L2-001"] }, reported: ["g2m-gone-L3-004", "g2m-L1-L2-003"] };
    const m = migrate(s, manifest, NOW);
    expect(m.seen).toEqual({ "g2m-L1-L1-001": 1 });
    expect(m.mistakes).toEqual({ L1: ["g2m-L1-L1-002"] });
    expect(m.reported).toEqual(["g2m-L1-L2-003"]);
  });

  it("starts fresh and flags recovery for a corrupted record, never throws", () => {
    for (const raw of ["garbage", 42, [], { schemaVersion: 99 }, { schemaVersion: 1, progress: "x" }]) {
      const m = migrate(raw, manifest, NOW);
      expect(m.recoveredFromError).toBe(true);
      expect(m.inventory.grass).toBe(STARTER_BLOCKS_EACH);
    }
  });

  it("treats nothing saved yet as a new player, not an error", () => {
    expect(migrate(undefined, manifest, NOW).recoveredFromError).toBe(false);
  });

  it("fills fields missing from an older save with defaults", () => {
    const { settings, ...rest } = freshState(manifest, NOW);
    void settings;
    const m = migrate({ ...rest, stars: 5 }, manifest, NOW);
    expect(m.stars).toBe(5);
    expect(m.settings.readAloud).toBe(true);
  });

  it("forgets a lesson's question history when its generator version changed (same ids, new questions)", () => {
    const s = { ...freshState(manifest, NOW), lessonVersions: { L1: 1, L2: 1 },
      seen: { "g2m-L1-L1-001": 1, "g2m-L2-L1-001": 2 }, mistakes: { L1: ["g2m-L1-L1-002"], L2: ["g2m-L2-L1-003"] },
      reported: ["g2m-L1-L2-003", "g2m-L2-L2-004"] };
    const bumped = { ...manifest, topics: manifest.topics.map((t) => ({ ...t,
      lessons: t.lessons.map((l) => (l.id === "L1" ? { ...l, generator_version: 2 } : l)) })) };
    const m = migrate(s, bumped, NOW);
    expect(m.seen).toEqual({ "g2m-L2-L1-001": 2 });
    expect(m.mistakes).toEqual({ L2: ["g2m-L2-L1-003"] });
    expect(m.reported).toEqual(["g2m-L2-L2-004"]);
    expect(m.lessonVersions).toMatchObject({ L1: 2, L2: 1 });
    expect(freshState(manifest, NOW).lessonVersions).toEqual({ L1: 1, L2: 1, L3: 1, L4: 1 });
  });

  it("repairs malformed nested data instead of crashing later", () => {
    const s = { ...freshState(manifest, NOW),
      progress: { L1: { level: 1 }, L2: mastered(), L3: "x" },
      mistakes: { L1: "abc", L2: ["g2m-L2-L1-001", 5] },
      seen: { "g2m-L1-L1-001": "x", "g2m-L1-L1-002": 3 },
      inventory: { wood: "lots", grass: 4 }, usage: { "2026-12-24": -3, "2026-12-23": 12 },
      island: { "0,0,0": "grass", "1,0,0": 7 }, badges: ["b1", 2], reported: [null],
      settings: { dailyLimitMin: "30", pinHash: 5, pinSalt: null, readAloud: "yes", sound: true },
      challenges: { p1: "ten" }, stars: "many" };
    const m = migrate(JSON.parse(JSON.stringify(s)), manifest, NOW);
    expect(m.recoveredFromError).toBe(false);
    expect(m.progress).toEqual({ L2: mastered() });
    expect(m.mistakes).toEqual({ L2: ["g2m-L2-L1-001"] });
    expect(m.seen).toEqual({ "g2m-L1-L1-002": 3 });
    expect(m.inventory).toEqual({ grass: 4 });
    expect(m.usage).toEqual({ "2026-12-23": 12 });
    expect(m.island).toEqual({ "0,0,0": "grass" });
    expect(m.badges).toEqual(["b1"]);
    expect(m.reported).toEqual([]);
    expect(m.settings).toEqual({ dailyLimitMin: null, pinHash: null, pinSalt: null, readAloud: true, sound: true });
    expect(m.challenges).toEqual({});
    expect(m.stars).toBe(0);
  });

  it("never throws, whatever the record holds", () => {
    const weird = [{ schemaVersion: 1, mistakes: { L1: "abc" } }, { schemaVersion: 1, progress: { L1: null } },
      { schemaVersion: 1, settings: null }, { schemaVersion: 1, profile: "x" }];
    for (const raw of weird) expect(() => migrate(raw, manifest, NOW)).not.toThrow();
  });

  it("a fresh save has no clearings and has seen only the start forest", () => {
    const s = freshState(manifest, NOW);
    expect(s.clearedScenery).toEqual([]);
    expect(s.areasShown).toEqual(["start"]);
  });

  it("an old save without the new fields keeps every block and treats its open areas as already seen", () => {
    const { clearedScenery, areasShown, ...old } = freshState(manifest, NOW);
    void clearedScenery; void areasShown;
    const island = { "0,0,0": "grass", "5,2,-3": "wood" };
    const m = migrate({ ...old, island, landPatches: ["start", "t1", "t2"] }, manifest, NOW);
    expect(m.island).toEqual(island);
    expect(m.areasShown).toEqual(["start", "math/t1", "math/t2"]);
    expect(m.clearedScenery).toEqual([]);
    expect(m.recoveredFromError).toBe(false);
  });

  it("keeps stored clearings and seen openings, dropping anything that is not text", () => {
    const s = { ...freshState(manifest, NOW), clearedScenery: ["-2,0,-2", 7], areasShown: ["start", "math/t1", null] };
    const m = migrate(s, manifest, NOW);
    expect(m.clearedScenery).toEqual(["-2,0,-2"]);
    expect(m.areasShown).toEqual(["start", "math/t1"]);
  });

  it("a non-list clearedScenery or areasShown makes the record broken", () => {
    expect(migrate({ ...freshState(manifest, NOW), clearedScenery: "x" }, manifest, NOW).recoveredFromError).toBe(true);
    expect(migrate({ ...freshState(manifest, NOW), areasShown: {} }, manifest, NOW).recoveredFromError).toBe(true);
  });
});
