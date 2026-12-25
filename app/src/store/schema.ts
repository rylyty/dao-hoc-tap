import { allLessons, type Manifest } from "../content/manifest";
import type { Usage } from "../engine/dailyLimit";
import type { SeenMap } from "../engine/picker";
import { STARTER_BLOCKS_EACH } from "../engine/tuning";
import type { ProgressMap } from "../engine/types";

export const SCHEMA_VERSION = 1;
export const MAX_MISTAKES_PER_LESSON = 30;

export interface Settings {
  /** Minutes per day, or null for no limit. */
  dailyLimitMin: number | null;
  pinHash: string | null;
  pinSalt: string | null;
  readAloud: boolean;
  sound: boolean;
}

/** Everything saved on the device for one child. */
export interface SaveState {
  schemaVersion: typeof SCHEMA_VERSION;
  profile: { name: string; createdAt: string; mascotStage: number };
  progress: ProgressMap;
  /** Wrong answers per lesson, newest last (question ids). */
  mistakes: Record<string, string[]>;
  /** Mastered lessons whose warm-up was answered wrong. */
  review: string[];
  seen: SeenMap;
  seenCounter: number;
  inventory: Record<string, number>;
  stars: number;
  badges: string[];
  creatures: string[];
  landPatches: string[];
  /** Placed blocks: "x,y,z" → block type id. */
  island: Record<string, string>;
  settings: Settings;
  usage: Usage;
  /** Extra minutes granted by the parent, per local date. */
  extraMinutes: Record<string, number>;
  reported: string[];
  /** Big Challenge: best score per paper id. */
  challenges: Record<string, number>;
  contentVersion: string;
  persistRequested: boolean;
  /** Not saved meaningfully: true when the stored record was unreadable and a fresh state replaced it. */
  recoveredFromError: boolean;
}

export function freshState(m: Manifest, now: Date): SaveState {
  return {
    schemaVersion: SCHEMA_VERSION,
    profile: { name: "", createdAt: now.toISOString(), mascotStage: 0 },
    progress: {}, mistakes: {}, review: [], seen: {}, seenCounter: 0,
    inventory: Object.fromEntries(m.starter_blocks.map((b) => [b, STARTER_BLOCKS_EACH])),
    stars: 0, badges: [], creatures: [], landPatches: ["start"], island: {},
    settings: { dailyLimitMin: null, pinHash: null, pinSalt: null, readAloud: true, sound: true },
    usage: {}, extraMinutes: {}, reported: [], challenges: {}, contentVersion: m.content_version,
    persistRequested: false, recoveredFromError: false,
  };
}

function isObject(v: unknown): v is Record<string, unknown> {
  return typeof v === "object" && v !== null && !Array.isArray(v);
}

const shortId = (lessonId: string) => lessonId.split("-").pop()!;

/** Question ids look like g2m-<short lesson>-L<level>-<n>. */
function questionLesson(id: string): string {
  return id.split("-")[1] ?? "";
}

/** Shape problems that make a stored record unusable. */
function broken(raw: Record<string, unknown>): boolean {
  if (raw.schemaVersion !== SCHEMA_VERSION) return true;
  const objects = ["progress", "mistakes", "seen", "inventory", "island", "usage", "extraMinutes", "settings", "profile"];
  const lists = ["review", "badges", "creatures", "landPatches", "reported"];
  return objects.some((k) => k in raw && !isObject(raw[k])) || lists.some((k) => k in raw && !Array.isArray(raw[k]));
}

/** Turns whatever was stored into a valid state for this content. Never throws. */
export function migrate(raw: unknown, m: Manifest, now: Date): SaveState {
  const fresh = freshState(m, now);
  if (raw === undefined || raw === null) return fresh;
  if (!isObject(raw) || broken(raw)) return { ...fresh, recoveredFromError: true };

  const merged = { ...fresh, ...raw, settings: { ...fresh.settings, ...(raw.settings as object) },
                   profile: { ...fresh.profile, ...(raw.profile as object) } } as SaveState;
  const known = new Set(allLessons(m).map((l) => shortId(l.id)));
  const lessons = new Set(allLessons(m).map((l) => l.id));
  const keep = (id: string) => known.has(questionLesson(id));
  return {
    ...merged,
    seen: Object.fromEntries(Object.entries(merged.seen).filter(([id]) => keep(id))),
    mistakes: Object.fromEntries(Object.entries(merged.mistakes)
      .filter(([lesson]) => lessons.has(lesson))
      .map(([lesson, ids]) => [lesson, ids.filter(keep)])),
    reported: merged.reported.filter(keep),
    contentVersion: m.content_version,
    recoveredFromError: false,
  };
}
