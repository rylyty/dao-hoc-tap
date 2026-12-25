/** Types and loaders for the content package built by tools/build_content_package.py (JSON keys kept as-is). */

export const CONTENT_BASE = `${import.meta.env?.BASE_URL ?? "/"}content/grade2/math/`;

export interface BlockType { id: string; name: string; color: string }
export interface Creature { id: string; name: string; color: string }
export interface SkillEntry { id: string; name: string; creature: Creature }
export type PoolLevel = "1" | "2" | "3";
export interface LessonEntry {
  id: string; number: number; title: string; kind: string; skills: string[];
  generator_version: number; status: string; pools: Record<PoolLevel, string>;
}
export interface TopicEntry { id: string; number: number; title: string; block_type: string; lessons: LessonEntry[] }
export interface PaperRef { id: string; title: string; path: string; set?: string }
/** A Big Challenge set: its papers open once the first `gate_topics` topics are mastered; 8 points earns `badge`. */
export interface ChallengeSet { id: string; title: string; gate_topics: number; badge: string }
export interface Manifest {
  schema_version: number; content_version: string; subject: string; grade: number; title: string;
  starter_blocks: string[]; rare_block: string; block_types: BlockType[]; skills: SkillEntry[];
  topics: TopicEntry[]; papers: PaperRef[]; missing_lessons: string[];
  /** Absent in packages built before end-of-semester papers: then all papers form one mid-term set. */
  challenges?: ChallengeSet[];
}
export interface QuestionImage { src: string; alt: string; width: number; height: number }
export type QuestionType = "multiple_choice" | "multiple_response" | "gapfill";
export interface Question {
  id: string; type: QuestionType; grade: number; lesson: string; skills: string[]; difficulty: number;
  prompt: { text: string; images: QuestionImage[] };
  choices?: string[];
  answer: number | number[] | string[];
  solution: { text: string; steps: string[]; images: QuestionImage[] };
  status: string;
}
export interface Pool { lesson: string; level: number; generator_version: number; status: string; image_root: string; questions: Question[] }

function isObject(v: unknown): v is Record<string, unknown> {
  return typeof v === "object" && v !== null && !Array.isArray(v);
}

/** Checks the shape of a downloaded manifest; throws a readable error instead of failing later. */
export function parseManifest(raw: unknown): Manifest {
  if (!isObject(raw)) throw new Error("manifest: not an object");
  if (raw.schema_version !== 1) throw new Error(`manifest: unsupported schema_version ${String(raw.schema_version)}`);
  for (const key of ["topics", "skills", "block_types", "starter_blocks"]) {
    if (!Array.isArray(raw[key])) throw new Error(`manifest: ${key} must be a list`);
  }
  return raw as unknown as Manifest;
}

export function parsePool(raw: unknown): Pool {
  if (!isObject(raw) || !Array.isArray(raw.questions) || typeof raw.lesson !== "string") {
    throw new Error("pool: malformed pool file");
  }
  return raw as unknown as Pool;
}

async function fetchJson(url: string, fetchFn: typeof fetch): Promise<unknown> {
  const res = await fetchFn(url);
  if (!res.ok) throw new Error(`content: ${url} answered ${res.status}`);
  return res.json();
}

export async function loadManifest(base = CONTENT_BASE, fetchFn: typeof fetch = fetch): Promise<Manifest> {
  return parseManifest(await fetchJson(`${base}manifest.json`, fetchFn));
}

export async function loadPool(path: string, base = CONTENT_BASE, fetchFn: typeof fetch = fetch): Promise<Pool> {
  return parsePool(await fetchJson(`${base}${path}`, fetchFn));
}

export function imageUrl(src: string, base = CONTENT_BASE): string {
  return `${base}${src}`;
}

export function allLessons(m: Manifest): LessonEntry[] {
  return m.topics.flatMap((t) => t.lessons);
}

export function topicOf(m: Manifest, lessonId: string): TopicEntry | undefined {
  return m.topics.find((t) => t.lessons.some((l) => l.id === lessonId));
}
