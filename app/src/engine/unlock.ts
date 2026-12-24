import { allLessons, topicOf, type Manifest } from "../content/manifest";
import type { ProgressMap } from "./types";

export function isTopicMastered(topicId: string, m: Manifest, progress: ProgressMap): boolean {
  const topic = m.topics.find((t) => t.id === topicId);
  return !!topic && topic.lessons.every((l) => progress[l.id]?.mastered);
}

/** A topic opens when every lesson of the topic before it is mastered; the first is always open. */
export function isTopicUnlocked(topicId: string, m: Manifest, progress: ProgressMap): boolean {
  const i = m.topics.findIndex((t) => t.id === topicId);
  if (i < 0) return false;
  return i === 0 || isTopicMastered(m.topics[i - 1].id, m, progress);
}

/** A lesson opens when its topic is open and the lesson before it (in the topic) has reached level 2. */
export function isLessonUnlocked(lessonId: string, m: Manifest, progress: ProgressMap): boolean {
  const topic = topicOf(m, lessonId);
  if (!topic || !isTopicUnlocked(topic.id, m, progress)) return false;
  const i = topic.lessons.findIndex((l) => l.id === lessonId);
  if (i === 0) return true;
  const prev = progress[topic.lessons[i - 1].id];
  return !!prev && (prev.mastered || prev.level >= 2);
}

/** The lesson the "Học ▶" button opens: first unlocked lesson not yet mastered, in textbook order. */
export function nextLesson(m: Manifest, progress: ProgressMap): string | null {
  const next = allLessons(m).find((l) => !progress[l.id]?.mastered && isLessonUnlocked(l.id, m, progress));
  return next?.id ?? null;
}
