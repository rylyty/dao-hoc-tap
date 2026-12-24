import type { LessonProgress } from "./mastery";

export type Level = 1 | 2 | 3;
/** Progress per lesson id. */
export type ProgressMap = Record<string, LessonProgress>;
