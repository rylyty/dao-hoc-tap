import type { Question } from "../content/manifest";

export const BLANK = "[ ]";
const SIGNS = new Set(["<", ">", "="]);
const MAX_DIGITS = 3;

/** What he has entered: a choice index, a set of choice indexes, or one string per blank. */
export type Response = number | number[] | string[] | null;
export type BlankKind = "digits" | "sign";

/** Prompt text as text pieces, with null where a blank goes. */
export function splitBlanks(text: string): (string | null)[] {
  const parts = text.split(BLANK);
  return parts.flatMap((part, i) => (i === 0 ? [part] : [null, part])).filter((p) => p !== "");
}

/** Which input each blank takes, from the answer's shape (a sign or a number). */
export function blankKinds(q: Question): BlankKind[] {
  return (q.answer as string[]).map((a) => (SIGNS.has(a) ? "sign" : "digits"));
}

export function digitsOnly(value: string): string {
  return value.replace(/\D/g, "").slice(0, MAX_DIGITS);
}

const normalise = (s: string) => {
  const t = s.trim();
  return /^\d+$/.test(t) ? String(Number(t)) : t;
};

export function isComplete(q: Question, response: Response): boolean {
  if (response === null) return false;
  if (q.type === "gapfill") return Array.isArray(response) && response.length === (q.answer as string[]).length
    && (response as string[]).every((r) => r.trim() !== "");
  if (q.type === "multiple_response") return Array.isArray(response) && response.length > 0;
  return typeof response === "number";
}

export function checkAnswer(q: Question, response: Response): boolean {
  if (!isComplete(q, response)) return false;
  if (q.type === "gapfill") {
    const answer = q.answer as string[];
    return (response as string[]).every((r, i) => normalise(r) === normalise(answer[i]));
  }
  if (q.type === "multiple_response") {
    const want = [...(q.answer as number[])].sort();
    const got = [...new Set(response as number[])].sort();
    return want.length === got.length && want.every((v, i) => v === got[i]);
  }
  return response === q.answer;
}
