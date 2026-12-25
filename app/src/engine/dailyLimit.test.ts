import { describe, expect, it } from "vitest";
import { addMinute, countsAsPlay, dateKey, limitState, minutesUsed } from "./dailyLimit";
import { LIMIT_WARNING_MIN } from "./tuning";

const at = (y: number, m: number, d: number, h: number, min: number) => new Date(y, m - 1, d, h, min);

describe("daily limit clock", () => {
  it("keys minutes by the local date", () => {
    expect(dateKey(at(2026, 12, 24, 23, 59))).toBe("2026-12-24");
    expect(dateKey(at(2026, 12, 25, 0, 1))).toBe("2026-12-25");
  });

  it("counts a minute played across midnight against the day it was played", () => {
    let usage = addMinute({}, at(2026, 12, 24, 23, 59));
    usage = addMinute(usage, at(2026, 12, 25, 0, 1));
    expect(usage).toEqual({ "2026-12-24": 1, "2026-12-25": 1 });
  });

  it("does not mutate the usage it is given", () => {
    const usage = { "2026-12-24": 3 };
    addMinute(usage, at(2026, 12, 24, 10, 0));
    expect(usage).toEqual({ "2026-12-24": 3 });
  });

  it("warns 5 minutes before the limit and is over at the limit", () => {
    expect(LIMIT_WARNING_MIN).toBe(5);
    const now = at(2026, 12, 24, 18, 0);
    expect(limitState({ "2026-12-24": 24 }, 30, 0, now)).toBe("ok");
    expect(limitState({ "2026-12-24": 25 }, 30, 0, now)).toBe("warn");
    expect(limitState({ "2026-12-24": 30 }, 30, 0, now)).toBe("over");
  });

  it("is always ok without a limit", () => {
    expect(limitState({ "2026-12-24": 999 }, null, 0, at(2026, 12, 24, 18, 0))).toBe("ok");
  });

  it("applies a new limit at once and extra minutes extend today only", () => {
    const usage = { "2026-12-24": 30, "2026-12-25": 0 };
    expect(limitState(usage, 30, 10, at(2026, 12, 24, 18, 0))).toBe("ok");
    expect(limitState(usage, 20, 0, at(2026, 12, 24, 18, 0))).toBe("over");
    expect(minutesUsed(usage, at(2026, 12, 25, 8, 0))).toBe(0);
  });
});

describe("which time counts as play", () => {
  it("counts child screens, but not the parent area or the goodbye screen", () => {
    expect(countsAsPlay("home", "ok")).toBe(true);
    expect(countsAsPlay("lesson", "warn")).toBe(true);
    expect(countsAsPlay("parent", "ok")).toBe(false);
    expect(countsAsPlay("parent-gate", "warn")).toBe(false);
    expect(countsAsPlay("home", "over")).toBe(false);
  });

  it("still counts a lesson or paper he is finishing after the limit", () => {
    expect(countsAsPlay("lesson", "over")).toBe(true);
    expect(countsAsPlay("challenge", "over")).toBe(true);
  });
});
