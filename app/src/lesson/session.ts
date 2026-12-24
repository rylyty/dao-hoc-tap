import { currentPlayLevel, newLessonProgress } from "../engine/mastery";
import type { WarmupRef } from "../engine/picker";
import { ROUND_SIZE } from "../engine/tuning";
import type { Level, ProgressMap } from "../engine/types";

export interface SessionState {
  /** Warm-ups still to serve, in order. */
  warmups: WarmupRef[];
  /** Lesson questions answered in this round. */
  answeredInRound: number;
}

export interface Target { lesson: string; level: Level; hint: boolean; warmup: boolean }

export function newSession(warmups: WarmupRef[]): SessionState {
  return { warmups, answeredInRound: 0 };
}

/** Where the next question comes from; null when the round is over. */
export function nextTarget(s: SessionState, lessonId: string, progress: ProgressMap): Target | null {
  const [warm] = s.warmups;
  if (warm) return { lesson: warm.lesson, level: warm.level, hint: false, warmup: true };
  if (s.answeredInRound >= ROUND_SIZE) return null;
  const { level, hint } = currentPlayLevel(progress[lessonId] ?? newLessonProgress());
  return { lesson: lessonId, level, hint, warmup: false };
}

export function afterAnswer(s: SessionState, warmup: boolean): SessionState {
  return warmup ? { ...s, warmups: s.warmups.slice(1) } : { ...s, answeredInRound: s.answeredInRound + 1 };
}

export function nextRound(s: SessionState): SessionState {
  return { ...s, warmups: [], answeredInRound: 0 };
}
