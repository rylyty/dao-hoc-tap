import { CONTENT_BASE, type Manifest, type Question } from "../content/manifest";
import type { ProgressMap } from "../engine/types";
import { isTopicMastered } from "../engine/unlock";
import { checkAnswer, type Response } from "../lesson/answer";
import type { SaveState } from "../store/schema";

export const CHALLENGE_TOPICS = 3;
export const CHALLENGE_PASS = 8;
export const CHALLENGE_BADGE = "badge-mid1";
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

/** Open once the first three topics are mastered (and the content has papers). */
export function isChallengeUnlocked(m: Manifest, progress: ProgressMap): boolean {
  const topics = m.topics.slice(0, CHALLENGE_TOPICS);
  return m.papers.length > 0 && topics.length > 0 && topics.every((t) => isTopicMastered(t.id, m, progress));
}

/** A paper he has not tried yet, otherwise the one with his lowest best score. */
export function nextPaper(m: Manifest, best: Record<string, number>) {
  const untried = m.papers.find((p) => best[p.id] === undefined);
  if (untried) return untried;
  return [...m.papers].sort((a, b) => best[a.id] - best[b.id])[0];
}

/** Keep the best score; 8 points or more wins the badge and a rare block, once. */
export function recordChallenge(save: SaveState, m: Manifest, paperId: string, score: number): { save: SaveState; earned: boolean } {
  const challenges = { ...save.challenges, [paperId]: Math.max(score, save.challenges[paperId] ?? 0) };
  const earned = score >= CHALLENGE_PASS && !save.badges.includes(CHALLENGE_BADGE);
  if (!earned) return { save: { ...save, challenges }, earned };
  return {
    earned,
    save: {
      ...save, challenges, badges: [...save.badges, CHALLENGE_BADGE],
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
