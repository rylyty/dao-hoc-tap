import { describe, expect, it } from "vitest";
import {
  challengeSets, formatElapsed, formatPoints, isChallengeUnlocked, nextPaper, paperQuestions,
  parsePaper, questionPoints, recordChallenge, scorePaper, unanswered, type ChallengeSet, type Paper,
} from "./challenge";
import { freshState } from "../store/schema";
import { manifestFixture, mastered } from "../test/fixtures";

const q = (id: string, extra: object) => ({
  id, grade: 2, lesson: "L1", skills: ["a"], difficulty: 1, prompt: { text: "?", images: [] },
  solution: { text: "", steps: [], images: [] }, status: "draft", ...extra,
});
const paper: Paper = parsePaper({
  id: "p1", title: "Đề 1", total_points: 10, image_root: "",
  sections: [
    { kind: "mcq", title: "I", questions: [q("m1", { type: "multiple_choice", choices: ["1", "2"], answer: 1, points: 4 })] },
    { kind: "written", title: "II", questions: [
      q("g1", { type: "gapfill", prompt: { text: "[ ] [ ] [ ] [ ]", images: [] }, answer: ["8", "9", "10", "=" ], points: 2 }),
      q("g2", { type: "gapfill", answer: ["14"], points: 4 }),
    ] },
  ],
});
const m = { ...manifestFixture(), papers: [{ id: "p1", title: "Đề 1", path: "papers/de-01.json" }, { id: "p2", title: "Đề 2", path: "papers/de-02.json" }] };
const [mid1] = challengeSets(m);
const MID: ChallengeSet = { id: "mid1", title: "Thử thách giữa kì 1", gate_topics: 1, badge: "badge-mid1" };
const END: ChallengeSet = { id: "end1", title: "Thử thách cuối kì 1", gate_topics: 2, badge: "badge-end1" };
const sets = {
  ...manifestFixture(), challenges: [MID, END],
  papers: [{ id: "p1", title: "Đề 1", path: "papers/de-01.json", set: "mid1" }, { id: "p2", title: "Đề 2", path: "papers/de-02.json", set: "mid1" },
           { id: "e1", title: "Đề cuối kì 1", path: "papers/end1-de-01.json", set: "end1" }],
};
const NOW = new Date(2026, 11, 25);
const allMastered = { L1: mastered(), L2: mastered(), L3: mastered(), L4: mastered() };

describe("Big Challenge", () => {
  it("reads an older package with papers but no sets as the single mid-term set", () => {
    expect(challengeSets(m)).toEqual([{ id: "mid1", title: "Thử thách lớn", gate_topics: 3, badge: "badge-mid1" }]);
    expect(challengeSets({ ...m, papers: [] })).toEqual([]);
  });

  it("lists only the sets that have papers", () => {
    expect(challengeSets(sets).map((c) => c.id)).toEqual(["mid1", "end1"]);
    expect(challengeSets({ ...sets, papers: sets.papers.filter((p) => p.set === "mid1") }).map((c) => c.id)).toEqual(["mid1"]);
  });

  it("unlocks only when the first three topics (all topics here) are mastered and papers exist", () => {
    expect(isChallengeUnlocked(m, allMastered, mid1)).toBe(true);
    expect(isChallengeUnlocked(m, { ...allMastered, L4: undefined! }, mid1)).toBe(false);
    expect(isChallengeUnlocked({ ...m, papers: [] }, allMastered, mid1)).toBe(false);
  });

  it("opens each set once its own first topics are mastered", () => {
    const firstTopic = { L1: mastered(), L2: mastered(), L3: mastered() };
    expect(isChallengeUnlocked(sets, firstTopic, MID)).toBe(true);
    expect(isChallengeUnlocked(sets, firstTopic, END)).toBe(false);
    expect(isChallengeUnlocked(sets, allMastered, END)).toBe(true);
  });

  it("scores a paper out of its points: choices all-or-nothing, blanks share the question's points", () => {
    expect(paperQuestions(paper).map((x) => x.id)).toEqual(["m1", "g1", "g2"]);
    expect(questionPoints(paperQuestions(paper)[0], 1)).toBe(4);
    expect(questionPoints(paperQuestions(paper)[0], 0)).toBe(0);
    expect(questionPoints(paperQuestions(paper)[1], ["8", "09", "11", "="])).toBe(1.5);
    expect(scorePaper(paper, [1, ["8", "9", "10", "="], ["14"]])).toBe(10);
    expect(scorePaper(paper, [0, ["8", "", "", ""], null])).toBe(0.5);
  });

  it("rejects a paper whose points do not add up to its total", () => {
    expect(() => parsePaper({ ...paper, total_points: 9 })).toThrow(/điểm/);
  });

  it("8 points or more earns the badge and one rare block, only the first time; best score is kept", () => {
    const save = freshState(m, NOW);
    const first = recordChallenge(save, m, mid1, "p1", 8.5);
    expect(first.earned).toBe(true);
    expect(first.save.badges).toContain("badge-mid1");
    expect(first.save.inventory.gold).toBe(1);
    expect(first.save.challenges).toEqual({ p1: 8.5 });
    const again = recordChallenge(first.save, m, mid1, "p1", 7);
    expect(again.earned).toBe(false);
    expect(again.save.inventory.gold).toBe(1);
    expect(again.save.challenges).toEqual({ p1: 8.5 });
    expect(recordChallenge(save, m, mid1, "p1", 7.75).save.badges).not.toContain("badge-mid1");
  });

  it("each set has its own badge and its own rare block", () => {
    const won = recordChallenge(freshState(sets, NOW), sets, MID, "p1", 9).save;
    const both = recordChallenge(won, sets, END, "e1", 8);
    expect(both.earned).toBe(true);
    expect(both.save.badges).toEqual(expect.arrayContaining(["badge-mid1", "badge-end1"]));
    expect(both.save.inventory.gold).toBe(2);
  });

  it("offers a paper he has not tried, then the one with his lowest best score", () => {
    expect(nextPaper(m, {}, mid1)?.id).toBe("p1");
    expect(nextPaper(m, { p1: 6 }, mid1)?.id).toBe("p2");
    expect(nextPaper(m, { p1: 6, p2: 9 }, mid1)?.id).toBe("p1");
  });

  it("offers only papers of the chosen set", () => {
    expect(nextPaper(sets, {}, END)?.id).toBe("e1");
    expect(nextPaper(sets, { p1: 3, p2: 4 }, MID)?.id).toBe("p1");
  });

  it("shows points with a Vietnamese decimal comma and time as minutes:seconds", () => {
    expect(formatPoints(8.5)).toBe("8,5");
    expect(formatPoints(10)).toBe("10");
    expect(formatElapsed(754)).toBe("12:34");
  });

  it("counts questions left untouched (a partly filled one counts as started)", () => {
    expect(unanswered(paper, [null, ["", "", "", ""], ["14"]])).toBe(2);
    expect(unanswered(paper, [0, ["8", "", "", ""], ["1"]])).toBe(0);
  });
});
