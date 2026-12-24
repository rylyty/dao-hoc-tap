import { describe, expect, it } from "vitest";
import { freshState, migrate, SCHEMA_VERSION } from "./schema";
import { STARTER_BLOCKS_EACH } from "../engine/tuning";
import { manifestFixture } from "../test/fixtures";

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
});
