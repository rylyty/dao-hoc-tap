import { PASS_CORRECT, PASS_WINDOW, STEP_BACK_QUESTIONS, WRONG_STREAK_STEP_BACK } from "./tuning";
import type { Level } from "./types";

export interface LessonProgress {
  level: Level;
  /** Last answers at the current level (true = correct), at most PASS_WINDOW. */
  recent: boolean[];
  wrongStreak: number;
  /** Questions left in the current step back (played one level lower, with hint). */
  stepBackLeft: number;
  mastered: boolean;
}

export type MasteryEvent = "none" | "level-up" | "step-back" | "mastered";

export interface AnswerResult {
  progress: LessonProgress;
  event: MasteryEvent;
}

export function newLessonProgress(): LessonProgress {
  return { level: 1, recent: [], wrongStreak: 0, stepBackLeft: 0, mastered: false };
}

/** The level to serve the next question from, and whether the picture hint is on. */
export function currentPlayLevel(p: LessonProgress): { level: Level; hint: boolean } {
  if (p.stepBackLeft > 0) {
    return { level: Math.max(1, p.level - 1) as Level, hint: true };
  }
  return { level: p.level, hint: false };
}

/** Apply one answer. Pure: returns new progress and what happened. */
export function recordAnswer(p: LessonProgress, correct: boolean): AnswerResult {
  if (p.stepBackLeft > 0) {
    return { progress: { ...p, stepBackLeft: p.stepBackLeft - 1 }, event: "none" };
  }
  const recent = [...p.recent, correct].slice(-PASS_WINDOW);
  const wrongStreak = correct ? 0 : p.wrongStreak + 1;
  const correctCount = recent.filter(Boolean).length;

  if (correctCount >= PASS_CORRECT) {
    if (p.level < 3) {
      return { progress: { ...p, level: (p.level + 1) as Level, recent: [], wrongStreak: 0 }, event: "level-up" };
    }
    const event: MasteryEvent = p.mastered ? "none" : "mastered";
    return { progress: { ...p, recent: [], wrongStreak: 0, mastered: true }, event };
  }
  if (wrongStreak >= WRONG_STREAK_STEP_BACK) {
    return { progress: { ...p, recent: [], wrongStreak: 0, stepBackLeft: STEP_BACK_QUESTIONS }, event: "step-back" };
  }
  return { progress: { ...p, recent, wrongStreak }, event: "none" };
}
