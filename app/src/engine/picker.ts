import { allLessons, type Manifest, type Question } from "../content/manifest";
import { RECENT_AVOID, WARMUP_QUESTIONS } from "./tuning";
import type { Level, ProgressMap } from "./types";

/** Question id → a counter that grows each time a question is served (higher = more recent). */
export type SeenMap = Record<string, number>;

/**
 * Next question from a pool: never a reported one; not one of the last RECENT_AVOID served when possible;
 * otherwise the least recently seen. Null when the pool has nothing left to serve.
 */
export function pickQuestion(pool: Question[], seen: SeenMap, reported: Set<string>, rng: () => number): Question | null {
  const candidates = pool.filter((q) => !reported.has(q.id));
  if (candidates.length === 0) return null;
  const recent = new Set(
    candidates.filter((q) => seen[q.id] !== undefined)
      .sort((a, b) => seen[b.id] - seen[a.id])
      .slice(0, RECENT_AVOID)
      .map((q) => q.id),
  );
  const fresh = candidates.filter((q) => !recent.has(q.id));
  if (fresh.length > 0) return fresh[Math.floor(rng() * fresh.length)];
  return candidates.reduce((oldest, q) => (seen[q.id] < seen[oldest.id] ? q : oldest));
}

export interface WarmupRef { lesson: string; level: Level }

/** Warm-up questions come from mastered lessons, at level 2; distinct lessons when there are enough. */
/** Warm-ups from mastered lessons, lessons marked for review first, distinct when possible. */
export function pickWarmups(m: Manifest, progress: ProgressMap, rng: () => number, n = WARMUP_QUESTIONS,
                            review: string[] = []): WarmupRef[] {
  const done = allLessons(m).filter((l) => progress[l.id]?.mastered).map((l) => l.id);
  if (done.length === 0) return [];
  const first = done.filter((id) => review.includes(id));
  const rest = done.filter((id) => !review.includes(id));
  const out: WarmupRef[] = [];
  for (let i = 0; i < n; i++) {
    if (first.length === 0 && rest.length === 0) rest.push(...done);
    const from = first.length > 0 ? first : rest;
    const [lesson] = from.splice(Math.floor(rng() * from.length), 1);
    out.push({ lesson, level: 2 });
  }
  return out;
}
