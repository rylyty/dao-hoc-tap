import { LIMIT_WARNING_MIN } from "./tuning";

/** Minutes played per local date (YYYY-MM-DD). */
export type Usage = Record<string, number>;
export type LimitState = "ok" | "warn" | "over";

export function dateKey(now: Date): string {
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
}

export function minutesUsed(usage: Usage, now: Date): number {
  return usage[dateKey(now)] ?? 0;
}

/** One more minute played, counted on the local date it was played. Returns new usage. */
export function addMinute(usage: Usage, now: Date): Usage {
  const key = dateKey(now);
  return { ...usage, [key]: (usage[key] ?? 0) + 1 };
}

/** `limitMin` null = no limit. `extraMin` = extra minutes the parent granted for today. */
export function limitState(usage: Usage, limitMin: number | null, extraMin: number, now: Date): LimitState {
  if (limitMin === null) return "ok";
  const left = limitMin + extraMin - minutesUsed(usage, now);
  if (left <= 0) return "over";
  if (left <= LIMIT_WARNING_MIN) return "warn";
  return "ok";
}
