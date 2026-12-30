import { describe, expect, it } from "vitest";
import { recentMinutes, withBonus, withExtraMinutes, withIslandCleared, withLimit, withReported } from "./actions";
import { freshState } from "../store/schema";
import { manifestFixture } from "../test/fixtures";
import { STARTER_BLOCKS_EACH } from "../engine/tuning";

const m = manifestFixture();
const NOW = new Date(2026, 11, 24, 18, 0);
const save = () => freshState(m, NOW);

describe("parent actions", () => {
  it("bonus blocks add to the inventory", () => {
    expect(withBonus(save(), "wood", 5).inventory.wood).toBe(STARTER_BLOCKS_EACH + 5);
    expect(withBonus(save(), "stone", 3).inventory.stone).toBe(3);
  });

  it("emptying the island gives every block back to his hotbar and keeps his learning", () => {
    const s = { ...save(), stars: 4, island: { "0,0,0": "grass", "0,1,0": "grass", "1,0,1": "stone" } };
    const out = withIslandCleared(s);
    expect(out.island).toEqual({});
    expect(out.inventory.grass).toBe(STARTER_BLOCKS_EACH + 2);
    expect(out.inventory.stone).toBe(1);
    expect(out.stars).toBe(4);
    expect(out.progress).toBe(s.progress);
  });

  it("a reported question is remembered once", () => {
    const s = withReported(withReported(save(), "g2m-b01-L1-001"), "g2m-b01-L1-001");
    expect(s.reported).toEqual(["g2m-b01-L1-001"]);
  });

  it("extra minutes add up for today only; the limit can be set or turned off", () => {
    const s = withExtraMinutes(withExtraMinutes(save(), NOW, 10), NOW, 5);
    expect(s.extraMinutes).toEqual({ "2026-12-24": 15 });
    expect(withLimit(save(), 30).settings.dailyLimitMin).toBe(30);
    expect(withLimit(withLimit(save(), 30), null).settings.dailyLimitMin).toBeNull();
  });

  it("lists minutes for the last 14 days, oldest first, zero where he did not play", () => {
    const days = recentMinutes({ "2026-12-24": 20, "2026-12-11": 5, "2026-12-10": 99 }, NOW);
    expect(days).toHaveLength(14);
    expect(days[0]).toEqual({ date: "2026-12-11", minutes: 5 });
    expect(days[13]).toEqual({ date: "2026-12-24", minutes: 20 });
    expect(days[5].minutes).toBe(0);
  });
});
