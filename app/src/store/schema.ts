import { allLessons, type Manifest } from "../content/manifest";
import type { Usage } from "../engine/dailyLimit";
import type { SeenMap } from "../engine/picker";
import { STARTER_BLOCKS_EACH } from "../engine/tuning";
import type { LessonProgress } from "../engine/mastery";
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
  /** World scenery cubes ("x,y,z") he cleared away. */
  clearedScenery: string[];
  /** World areas ("start", "<subject>/<topic>") whose opening he has already watched. */
  areasShown: string[];
  settings: Settings;
  usage: Usage;
  /** Extra minutes granted by the parent, per local date. */
  extraMinutes: Record<string, number>;
  reported: string[];
  /** Big Challenge: best score per paper id. */
  challenges: Record<string, number>;
  /** Generator version of each lesson when its question ids were recorded (ids are reused across versions). */
  lessonVersions: Record<string, number>;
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
    stars: 0, badges: [], creatures: [], landPatches: ["start"], island: {}, clearedScenery: [], areasShown: ["start"],
    settings: { dailyLimitMin: null, pinHash: null, pinSalt: null, readAloud: true, sound: true },
    usage: {}, extraMinutes: {}, reported: [], challenges: {}, lessonVersions: lessonVersionsOf(m), contentVersion: m.content_version,
    persistRequested: false, recoveredFromError: false,
  };
}

function lessonVersionsOf(m: Manifest): Record<string, number> {
  return Object.fromEntries(allLessons(m).map((l) => [l.id, l.generator_version]));
}

function isObject(v: unknown): v is Record<string, unknown> {
  return typeof v === "object" && v !== null && !Array.isArray(v);
}

const isCount = (v: unknown): v is number => typeof v === "number" && Number.isFinite(v) && v >= 0;
const isText = (v: unknown): v is string => typeof v === "string";

/** Keeps only the entries whose value passes `ok`. */
function cleanMap<T>(v: unknown, ok: (x: unknown) => x is T): Record<string, T> {
  return isObject(v) ? Object.fromEntries(Object.entries(v).filter((e): e is [string, T] => ok(e[1]))) : {};
}

const cleanList = (v: unknown): string[] => (Array.isArray(v) ? v.filter(isText) : []);

function isLessonProgress(v: unknown): v is LessonProgress {
  if (!isObject(v)) return false;
  return [1, 2, 3].includes(v.level as number) && Array.isArray(v.recent) && v.recent.every((r) => typeof r === "boolean")
    && isCount(v.wrongStreak) && isCount(v.stepBackLeft) && typeof v.mastered === "boolean";
}

function cleanSettings(v: unknown, fresh: Settings): Settings {
  const r = isObject(v) ? v : {};
  const limit = r.dailyLimitMin;
  const hasPin = isText(r.pinHash) && isText(r.pinSalt);
  return {
    dailyLimitMin: typeof limit === "number" && Number.isFinite(limit) && limit > 0 ? limit : null,
    pinHash: hasPin ? (r.pinHash as string) : null,
    pinSalt: hasPin ? (r.pinSalt as string) : null,
    readAloud: typeof r.readAloud === "boolean" ? r.readAloud : fresh.readAloud,
    sound: typeof r.sound === "boolean" ? r.sound : fresh.sound,
  };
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
  const lists = ["review", "badges", "creatures", "landPatches", "reported", "clearedScenery", "areasShown"];
  return objects.some((k) => k in raw && !isObject(raw[k])) || lists.some((k) => k in raw && !Array.isArray(raw[k]));
}

function repair(raw: Record<string, unknown>, m: Manifest, fresh: SaveState): SaveState {
  const lessons = new Set(allLessons(m).map((l) => l.id));
  const current = lessonVersionsOf(m);
  // An old save without versions predates version tracking: treat its ids as current.
  const stored = "lessonVersions" in raw ? cleanMap(raw.lessonVersions, isCount) : current;
  const changed = new Set(allLessons(m).filter((l) => stored[l.id] !== undefined && stored[l.id] !== current[l.id])
    .map((l) => shortId(l.id)));
  const known = new Set([...lessons].map(shortId));
  const keep = (id: string) => known.has(questionLesson(id)) && !changed.has(questionLesson(id));
  const profile = isObject(raw.profile) ? raw.profile : {};
  const mistakes = isObject(raw.mistakes) ? raw.mistakes : {};
  const patches = cleanList(raw.landPatches);
  return {
    ...fresh,
    profile: {
      name: isText(profile.name) ? profile.name : fresh.profile.name,
      createdAt: isText(profile.createdAt) ? profile.createdAt : fresh.profile.createdAt,
      mascotStage: isCount(profile.mascotStage) ? profile.mascotStage : 0,
    },
    progress: Object.fromEntries(Object.entries(cleanMap(raw.progress, isLessonProgress)).filter(([id]) => lessons.has(id))),
    mistakes: Object.fromEntries(Object.entries(mistakes)
      .filter(([lesson, ids]) => lessons.has(lesson) && Array.isArray(ids))
      .map(([lesson, ids]) => [lesson, cleanList(ids).filter(keep)] as const)
      .filter(([, ids]) => ids.length > 0)),
    review: cleanList(raw.review).filter((id) => lessons.has(id)),
    seen: Object.fromEntries(Object.entries(cleanMap(raw.seen, isCount)).filter(([id]) => keep(id))),
    seenCounter: isCount(raw.seenCounter) ? raw.seenCounter : 0,
    inventory: cleanMap(raw.inventory, isCount),
    stars: isCount(raw.stars) ? raw.stars : 0,
    badges: cleanList(raw.badges),
    creatures: cleanList(raw.creatures),
    landPatches: patches.length > 0 ? patches : fresh.landPatches,
    island: cleanMap(raw.island, isText),
    clearedScenery: cleanList(raw.clearedScenery),
    // A save from before the big world has seen every area it had open: don't replay those openings.
    areasShown: "areasShown" in raw ? cleanList(raw.areasShown)
      : ["start", ...patches.filter((p) => p !== "start").map((t) => `${m.subject}/${t}`)],
    settings: cleanSettings(raw.settings, fresh.settings),
    usage: cleanMap(raw.usage, isCount),
    extraMinutes: cleanMap(raw.extraMinutes, isCount),
    reported: cleanList(raw.reported).filter(keep),
    challenges: cleanMap(raw.challenges, isCount),
    lessonVersions: current,
    persistRequested: raw.persistRequested === true,
  };
}

/** Turns whatever was stored into a valid state for this content. Never throws. */
export function migrate(raw: unknown, m: Manifest, now: Date): SaveState {
  const fresh = freshState(m, now);
  if (raw === undefined || raw === null) return fresh;
  if (!isObject(raw) || broken(raw)) return { ...fresh, recoveredFromError: true };
  try {
    return repair(raw, m, fresh);
  } catch {
    return { ...fresh, recoveredFromError: true };
  }
}
