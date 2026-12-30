import { dateKey, type Usage } from "../engine/dailyLimit";
import type { SaveState } from "../store/schema";

export const REPORT_DAYS = 14;

export function withBonus(s: SaveState, type: string, n: number): SaveState {
  return { ...s, inventory: { ...s.inventory, [type]: (s.inventory[type] ?? 0) + Math.max(0, Math.floor(n)) } };
}

/** Empties his island: every block he placed goes back into his hotbar. Learning, scenery he cleared and the rest stay. */
export function withIslandCleared(s: SaveState): SaveState {
  const inventory = { ...s.inventory };
  for (const type of Object.values(s.island)) inventory[type] = (inventory[type] ?? 0) + 1;
  return { ...s, island: {}, inventory };
}

export function withReported(s: SaveState, questionId: string): SaveState {
  return s.reported.includes(questionId) ? s : { ...s, reported: [...s.reported, questionId] };
}

export function withExtraMinutes(s: SaveState, now: Date, minutes: number): SaveState {
  const key = dateKey(now);
  return { ...s, extraMinutes: { ...s.extraMinutes, [key]: (s.extraMinutes[key] ?? 0) + minutes } };
}

export function withLimit(s: SaveState, minutes: number | null): SaveState {
  return { ...s, settings: { ...s.settings, dailyLimitMin: minutes } };
}

/** Minutes per day for the last `days` local days, oldest first. */
export function recentMinutes(usage: Usage, now: Date, days = REPORT_DAYS): { date: string; minutes: number }[] {
  return Array.from({ length: days }, (_, i) => {
    const d = new Date(now.getFullYear(), now.getMonth(), now.getDate() - (days - 1 - i));
    const date = dateKey(d);
    return { date, minutes: usage[date] ?? 0 };
  });
}
