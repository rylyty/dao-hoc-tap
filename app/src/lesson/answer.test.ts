import { describe, expect, it } from "vitest";
import type { Question } from "../content/manifest";
import { blankKinds, checkAnswer, digitsOnly, splitBlanks } from "./answer";

const base = { id: "g2m-b01-L1-001", grade: 2, lesson: "g2-math-b01", skills: [], difficulty: 1, status: "draft",
  solution: { text: "", steps: [""], images: [] } };
const gap = (text: string, answer: string[]): Question => ({ ...base, type: "gapfill", prompt: { text, images: [] }, answer });
const mc: Question = { ...base, type: "multiple_choice", prompt: { text: "?", images: [] }, choices: ["19", "92", "91"], answer: 2 };

describe("answer checking", () => {
  it("splits a prompt into text and blanks", () => {
    expect(splitBlanks("Số 55 gồm [ ] chục và [ ] đơn vị.")).toEqual(["Số 55 gồm ", null, " chục và ", null, " đơn vị."]);
    expect(splitBlanks("Không có chỗ trống")).toEqual(["Không có chỗ trống"]);
  });

  it("knows which blanks take a sign and which take digits", () => {
    expect(blankKinds(gap("22 [ ] 22", ["="]))).toEqual(["sign"]);
    expect(blankKinds(gap("[ ] chục và [ ] đơn vị", ["5", "5"]))).toEqual(["digits", "digits"]);
  });

  it("keeps only digits, at most 3", () => {
    expect(digitsOnly("1a2-")).toBe("12");
    expect(digitsOnly("12345")).toBe("123");
  });

  it("accepts a gap-fill only when every blank matches, ignoring spaces and leading zeros", () => {
    const q = gap("[ ] chục và [ ] đơn vị", ["5", "0"]);
    expect(checkAnswer(q, ["5", "0"])).toBe(true);
    expect(checkAnswer(q, [" 05", "0"])).toBe(true);
    expect(checkAnswer(q, ["5", ""])).toBe(false);
    expect(checkAnswer(q, ["0", "5"])).toBe(false);
    expect(checkAnswer(gap("22 [ ] 22", ["="]), ["="])).toBe(true);
  });

  it("checks multiple choice by index and multiple response as a set", () => {
    expect(checkAnswer(mc, 2)).toBe(true);
    expect(checkAnswer(mc, 1)).toBe(false);
    const mr: Question = { ...mc, type: "multiple_response", answer: [0, 2] };
    expect(checkAnswer(mr, [2, 0])).toBe(true);
    expect(checkAnswer(mr, [0])).toBe(false);
  });

  it("knows when an answer is ready to check", async () => {
    const { isComplete } = await import("./answer");
    expect(isComplete(gap("[ ] và [ ]", ["1", "2"]), ["1", ""])).toBe(false);
    expect(isComplete(gap("[ ] và [ ]", ["1", "2"]), ["1", "2"])).toBe(true);
    expect(isComplete(mc, null)).toBe(false);
    expect(isComplete(mc, 0)).toBe(true);
  });
});
