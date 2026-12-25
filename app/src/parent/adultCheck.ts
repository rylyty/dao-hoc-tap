/** Factors for the adult check: products from 36 to 81, well past what grade 2 learns (×2, ×5). */
const MIN_FACTOR = 6;
const MAX_FACTOR = 9;

export interface AdultQuestion { a: number; b: number }

export function adultQuestion(rng: () => number = Math.random): AdultQuestion {
  const pick = () => MIN_FACTOR + Math.min(MAX_FACTOR - MIN_FACTOR, Math.floor(rng() * (MAX_FACTOR - MIN_FACTOR + 1)));
  return { a: pick(), b: pick() };
}

export function isAdultAnswer(q: AdultQuestion, text: string): boolean {
  return text.trim() !== "" && Number(text.trim()) === q.a * q.b;
}
