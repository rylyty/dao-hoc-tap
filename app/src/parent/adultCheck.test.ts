import { describe, expect, it } from "vitest";
import { adultQuestion, isAdultAnswer } from "./adultCheck";

describe("adult check before erasing everything", () => {
  it("asks a multiplication beyond grade 2 (both factors 6–9)", () => {
    for (const r of [0, 0.3, 0.6, 0.999]) {
      const q = adultQuestion(() => r);
      expect(q.a).toBeGreaterThanOrEqual(6);
      expect(q.a).toBeLessThanOrEqual(9);
      expect(q.b).toBeGreaterThanOrEqual(6);
      expect(q.b).toBeLessThanOrEqual(9);
    }
  });

  it("accepts only the product, ignoring spaces", () => {
    const q = { a: 7, b: 8 };
    expect(isAdultAnswer(q, " 56 ")).toBe(true);
    expect(isAdultAnswer(q, "15")).toBe(false);
    expect(isAdultAnswer(q, "")).toBe(false);
  });
});
