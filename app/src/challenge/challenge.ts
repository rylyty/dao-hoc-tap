import { CONTENT_BASE, type ChallengeSet, type Manifest, type PaperRef, type Question } from "../content/manifest";
import type { ProgressMap } from "../engine/types";
import { isTopicMastered } from "../engine/unlock";
import { checkAnswer, type Response } from "../lesson/answer";
import type { SaveState } from "../store/schema";

export type { ChallengeSet };
export const CHALLENGE_PASS = 8;
/** How a package without a challenges list is read: every paper in one mid-term set. */
const LEGACY_SET: ChallengeSet = { id: "mid1", title: "Thử thách lớn", gate_topics: 3, badge: "badge-mid1" };
const RARE_BLOCKS_WON = 1;
const POINTS_EPSILON = 1e-6;

export type PaperQuestion = Question & { points: number };
export interface PaperSection { kind: string; title: string; questions: PaperQuestion[] }
export interface Paper { id: string; title: string; total_points: number; image_root: string; sections: PaperSection[] }

const round2 = (x: number) => Math.round(x * 100) / 100;

export function paperQuestions(p: Paper): PaperQuestion[] {
  return p.sections.flatMap((s) => s.questions);
}

/** A paper file, checked: it has questions and their points add up to the total. */
export function parsePaper(raw: unknown): Paper {
  const p = raw as Paper;
  if (!p || typeof p !== "object" || !Array.isArray(p.sections) || typeof p.total_points !== "number") {
    throw new Error("Đề thi bị hỏng.");
  }
  const sum = paperQuestions(p).reduce((acc, q) => acc + (typeof q.points === "number" ? q.points : NaN), 0);
  if (!(Math.abs(sum - p.total_points) < POINTS_EPSILON)) throw new Error(`Tổng điểm của đề (${sum}) khác ${p.total_points} điểm.`);
  return p;
}

export async function loadPaper(path: string, base = CONTENT_BASE, fetchFn: typeof fetch = fetch): Promise<Paper> {
  const res = await fetchFn(base + path);
  if (!res.ok) throw new Error(`Không tải được đề thi (${res.status}).`);
  return parsePaper(await res.json());
}

/** Points for one answer: a choice is all-or-nothing; blanks share the question's points equally. */
export function questionPoints(q: PaperQuestion, response: Response): number {
  if (q.type !== "gapfill") return checkAnswer(q, response) ? q.points : 0;
  const answer = q.answer as string[];
  const given = Array.isArray(response) ? (response as string[]) : [];
  const right = answer.filter((a, i) => given[i] !== undefined && given[i].trim() !== ""
    && checkAnswer({ ...q, answer: [a] }, [given[i]])).length;
  return round2((q.points * right) / answer.length);
}

export function scorePaper(p: Paper, responses: Response[]): number {
  return round2(paperQuestions(p).reduce((acc, q, i) => acc + questionPoints(q, responses[i] ?? null), 0));
}

export function papersOf(m: Manifest, set: ChallengeSet): PaperRef[] {
  return m.papers.filter((p) => (p.set ?? LEGACY_SET.id) === set.id);
}

/** The challenge sets that have papers, in package order. */
export function challengeSets(m: Manifest): ChallengeSet[] {
  const sets = m.challenges ?? [LEGACY_SET];
  return sets.filter((c) => papersOf(m, c).length > 0);
}

/** Open once the set's first topics are mastered (and it has papers). */
export function isChallengeUnlocked(m: Manifest, progress: ProgressMap, set: ChallengeSet): boolean {
  const topics = m.topics.slice(0, set.gate_topics);
  return papersOf(m, set).length > 0 && topics.length > 0 && topics.every((t) => isTopicMastered(t.id, m, progress));
}

/** A paper of the set he has not tried yet, otherwise the one with his lowest best score. */
export function nextPaper(m: Manifest, best: Record<string, number>, set: ChallengeSet): PaperRef | undefined {
  const papers = papersOf(m, set);
  const untried = papers.find((p) => best[p.id] === undefined);
  if (untried) return untried;
  return [...papers].sort((a, b) => best[a.id] - best[b.id])[0];
}

/** Keep the best score; 8 points or more wins the set's badge and a rare block, once per set. */
export function recordChallenge(save: SaveState, m: Manifest, set: ChallengeSet, paperId: string, score: number): { save: SaveState; earned: boolean } {
  const challenges = { ...save.challenges, [paperId]: Math.max(score, save.challenges[paperId] ?? 0) };
  const earned = score >= CHALLENGE_PASS && !save.badges.includes(set.badge);
  if (!earned) return { save: { ...save, challenges }, earned };
  return {
    earned,
    save: {
      ...save, challenges, badges: [...save.badges, set.badge],
      inventory: { ...save.inventory, [m.rare_block]: (save.inventory[m.rare_block] ?? 0) + RARE_BLOCKS_WON },
    },
  };
}

export function formatPoints(x: number): string {
  return String(round2(x)).replace(".", ",");
}

export function formatElapsed(seconds: number): string {
  const s = Math.max(0, Math.floor(seconds));
  return `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
}

/** Nothing entered at all (a partly filled question counts as started). */
export function isUntouched(r: Response | undefined): boolean {
  if (r === null || r === undefined) return true;
  return Array.isArray(r) && (r as unknown[]).every((v) => typeof v === "string" && v.trim() === "");
}

export function unanswered(p: Paper, responses: Response[]): number {
  return paperQuestions(p).filter((_, i) => isUntouched(responses[i])).length;
}
