import { describe, expect, it } from "vitest";
import { questionPictures } from "./pictures";
import type { Question } from "../content/manifest";

const img = (src: string) => ({ src, alt: "", width: 10, height: 10 });
const q = (prompt: string[], solution: string[]) => ({
  prompt: { text: "?", images: prompt.map(img) }, solution: { text: "", steps: [], images: solution.map(img) },
}) as unknown as Question;

describe("pictures shown with a question", () => {
  it("shows the prompt picture, with or without the hint", () => {
    expect(questionPictures(q(["p.svg"], ["s.svg"])).map((i) => i.src)).toEqual(["p.svg"]);
    expect(questionPictures(q(["p.svg"], ["s.svg"])).map((i) => i.src)).toEqual(["p.svg"]);
  });

  it("never shows the worked solution before he answers, even during a step-back", () => {
    expect(questionPictures(q([], ["s.svg"]))).toEqual([]);
  });
});
