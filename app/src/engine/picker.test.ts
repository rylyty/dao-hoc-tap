import { describe, expect, it } from "vitest";
import type { Question } from "../content/manifest";
import { pickQuestion, pickWarmups } from "./picker";
import { RECENT_AVOID, WARMUP_QUESTIONS } from "./tuning";
import { atLevel, manifestFixture, mastered, progressOf } from "../test/fixtures";

const q = (n: number): Question => ({
  id: `q${n}`, type: "gapfill", grade: 2, lesson: "L1", skills: ["a"], difficulty: 1,
  prompt: { text: "[ ]", images: [] }, answer: [String(n)], solution: { text: "", steps: [""], images: [] }, status: "draft",
});
const pool = Array.from({ length: 12 }, (_, i) => q(i + 1));
const seq = (...values: number[]) => { let i = 0; return () => values[i++ % values.length]; };

describe("question picker", () => {
  it("never returns a reported question", () => {
    const reported = new Set(pool.slice(0, 11).map((x) => x.id));
    for (let i = 0; i < 20; i++) expect(pickQuestion(pool, {}, reported, Math.random)?.id).toBe("q12");
  });

  it("avoids the last 10 questions served from the pool", () => {
    expect(RECENT_AVOID).toBe(10);
    const seen = Object.fromEntries(pool.slice(0, 10).map((x, i) => [x.id, i + 1]));
    for (let i = 0; i < 20; i++) expect(["q11", "q12"]).toContain(pickQuestion(pool, seen, new Set(), Math.random)?.id);
  });

  it("falls back to the least recently seen question when every question was seen recently", () => {
    const small = pool.slice(0, 3);
    const seen = { q1: 30, q2: 10, q3: 20 };
    expect(pickQuestion(small, seen, new Set(), seq(0.99))?.id).toBe("q2");
  });

  it("returns null when every question is reported or the pool is empty", () => {
    expect(pickQuestion(pool, {}, new Set(pool.map((x) => x.id)), Math.random)).toBeNull();
    expect(pickQuestion([], {}, new Set(), Math.random)).toBeNull();
  });
});

describe("warm-ups", () => {
  const manifest = manifestFixture();

  it("draws only from mastered lessons, distinct when possible", () => {
    expect(WARMUP_QUESTIONS).toBe(2);
    const progress = progressOf({ L1: mastered(), L2: mastered(), L3: atLevel(2) });
    const w = pickWarmups(manifest, progress, seq(0, 0.9));
    expect(w).toHaveLength(2);
    expect(new Set(w.map((x) => x.lesson))).toEqual(new Set(["L1", "L2"]));
    expect(w.every((x) => x.level === 2)).toBe(true);
  });

  it("returns none when nothing is mastered, and repeats when only one lesson is", () => {
    expect(pickWarmups(manifest, {}, Math.random)).toEqual([]);
    const one = pickWarmups(manifest, progressOf({ L1: mastered() }), Math.random);
    expect(one.map((x) => x.lesson)).toEqual(["L1", "L1"]);
  });

  it("draws first from lessons marked for review", () => {
    const progress = progressOf({ L1: mastered(), L2: mastered(), L4: mastered() });
    const w = pickWarmups(manifest, progress, seq(0, 0), WARMUP_QUESTIONS, ["L4"]);
    expect(w[0].lesson).toBe("L4");
    expect(w[1].lesson).not.toBe("L4");
    expect(pickWarmups(manifest, progress, seq(0, 0), WARMUP_QUESTIONS, ["L4", "L2"]).map((x) => x.lesson).sort()).toEqual(["L2", "L4"]);
  });
});
