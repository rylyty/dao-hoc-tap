import { describe, expect, it } from "vitest";
import { currentPlayLevel, newLessonProgress, recordAnswer, type LessonProgress } from "./mastery";
import { PASS_CORRECT, STEP_BACK_QUESTIONS } from "./tuning";

function play(p: LessonProgress, answers: boolean[]) {
  const events: string[] = [];
  for (const a of answers) {
    const r = recordAnswer(p, a);
    p = r.progress;
    events.push(r.event);
  }
  return { progress: p, events };
}

describe("mastery engine", () => {
  it("uses the spec's tuning values", () => {
    expect(PASS_CORRECT).toBe(4);
    expect(STEP_BACK_QUESTIONS).toBe(3);
  });

  it("starts a lesson at level 1, no hint, not mastered", () => {
    const p = newLessonProgress();
    expect(p).toEqual({ level: 1, recent: [], wrongStreak: 0, stepBackLeft: 0, mastered: false });
    expect(currentPlayLevel(p)).toEqual({ level: 1, hint: false });
  });

  it("levels up after 4 of the last 5 correct and clears recent answers", () => {
    const { progress, events } = play(newLessonProgress(), [true, false, true, true, true]);
    expect(events.at(-1)).toBe("level-up");
    expect(progress.level).toBe(2);
    expect(progress.recent).toEqual([]);
  });

  it("does not level up with only 3 of the last 5 correct", () => {
    const { progress, events } = play(newLessonProgress(), [true, false, true, false, true]);
    expect(events).not.toContain("level-up");
    expect(progress.level).toBe(1);
  });

  it("levels up after 4 correct in a row without waiting for a fifth answer", () => {
    const { progress } = play(newLessonProgress(), [true, true, true, true]);
    expect(progress.level).toBe(2);
  });

  it("steps back after 2 wrong in a row: next 3 questions one level lower with hint", () => {
    let { progress, events } = play(newLessonProgress(), [true, true, true, true]); // level 2
    ({ progress, events } = play(progress, [false, false]));
    expect(events.at(-1)).toBe("step-back");
    for (let i = 0; i < STEP_BACK_QUESTIONS; i++) {
      expect(currentPlayLevel(progress)).toEqual({ level: 1, hint: true });
      progress = recordAnswer(progress, true).progress;
    }
    expect(currentPlayLevel(progress)).toEqual({ level: 2, hint: false });
  });

  it("stays at level 1 with hint when stepping back from level 1", () => {
    const { progress } = play(newLessonProgress(), [false, false]);
    expect(currentPlayLevel(progress)).toEqual({ level: 1, hint: true });
  });

  it("does not count answers during a step-back toward passing", () => {
    let { progress } = play(newLessonProgress(), [false, false]);
    ({ progress } = play(progress, [true, true, true])); // step-back questions
    expect(progress.level).toBe(1);
    expect(progress.recent).toEqual([]);
  });

  it("masters the lesson when level 3 passes", () => {
    const { progress, events } = play(newLessonProgress(), Array(12).fill(true));
    expect(events.filter((e) => e === "level-up")).toHaveLength(2);
    expect(events.at(-1)).toBe("mastered");
    expect(progress.mastered).toBe(true);
    expect(progress.level).toBe(3);
  });

  it("stays mastered after wrong answers and does not re-announce mastery", () => {
    let { progress } = play(newLessonProgress(), Array(12).fill(true));
    let events: string[];
    ({ progress, events } = play(progress, [false, false, true, true, true, true, true, true, true]));
    expect(progress.mastered).toBe(true);
    expect(events).not.toContain("mastered");
  });

  it("does not mutate the progress it is given", () => {
    const p = newLessonProgress();
    const frozen = structuredClone(p);
    recordAnswer(p, true);
    expect(p).toEqual(frozen);
  });
});
