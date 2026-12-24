import { describe, expect, it } from "vitest";
import { afterAnswer, newSession, nextTarget } from "./session";
import { ROUND_SIZE } from "../engine/tuning";
import { atLevel, mastered } from "../test/fixtures";
import { newLessonProgress } from "../engine/mastery";

describe("lesson session", () => {
  it("serves warm-ups first, then the lesson at its current level", () => {
    let s = newSession([{ lesson: "L1", level: 2 }, { lesson: "L2", level: 2 }]);
    expect(nextTarget(s, "L3", {})).toEqual({ lesson: "L1", level: 2, hint: false, warmup: true });
    s = afterAnswer(s, true);
    expect(nextTarget(s, "L3", {})).toEqual({ lesson: "L2", level: 2, hint: false, warmup: true });
    s = afterAnswer(s, true);
    expect(nextTarget(s, "L3", { L3: atLevel(2) })).toEqual({ lesson: "L3", level: 2, hint: false, warmup: false });
  });

  it("serves level 1 with the hint during a step-back", () => {
    const s = newSession([]);
    expect(nextTarget(s, "L3", { L3: { ...newLessonProgress(), level: 2, stepBackLeft: 2 } }))
      .toEqual({ lesson: "L3", level: 1, hint: true, warmup: false });
  });

  it("ends the round after 5 lesson questions; warm-ups don't count", () => {
    expect(ROUND_SIZE).toBe(5);
    let s = newSession([{ lesson: "L1", level: 2 }]);
    s = afterAnswer(s, true);
    for (let i = 0; i < ROUND_SIZE; i++) {
      expect(nextTarget(s, "L3", { L1: mastered() })).not.toBeNull();
      s = afterAnswer(s, false);
    }
    expect(nextTarget(s, "L3", {})).toBeNull();
  });

  it("starts a new round without warm-ups", async () => {
    const { nextRound } = await import("./session");
    const s = nextRound({ warmups: [], answeredInRound: ROUND_SIZE });
    expect(s.answeredInRound).toBe(0);
    expect(nextTarget(s, "L3", {})?.warmup).toBe(false);
  });
});
