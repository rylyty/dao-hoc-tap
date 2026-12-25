import { describe, expect, it } from "vitest";
import { badgeShelf, creatureShelf, lessonState, mascotLine, rewardNames } from "./progressView";
import { atLevel, manifestFixture, mastered } from "../test/fixtures";
import { freshState } from "../store/schema";

const m = manifestFixture();
const save = () => freshState(m, new Date(2026, 11, 24));

describe("progress views", () => {
  it("names each lesson's state for the topic map", () => {
    expect(lessonState("L1", m, {})).toEqual({ kind: "new" });
    expect(lessonState("L2", m, {})).toEqual({ kind: "locked" });
    expect(lessonState("L1", m, { L1: atLevel(2) })).toEqual({ kind: "learning", level: 2 });
    expect(lessonState("L1", m, { L1: mastered() })).toEqual({ kind: "mastered" });
  });

  it("lists every lesson and topic badge, earned or not", () => {
    const shelf = badgeShelf(m, ["badge-L1", "badge-t1"]);
    expect(shelf.map((b) => [b.id, b.earned])).toEqual([
      ["badge-t1", true], ["badge-L1", true], ["badge-L2", false], ["badge-L3", false],
      ["badge-t2", false], ["badge-L4", false],
    ]);
    expect(shelf[0]).toMatchObject({ big: true, title: "Chủ đề 1" });
  });

  it("lists every creature, found or not", () => {
    expect(creatureShelf(m, ["creature-b"]).map((c) => [c.id, c.found])).toEqual([
      ["creature-a", false], ["creature-b", true], ["creature-c", false],
    ]);
  });

  it("turns reward ids into names for toasts", () => {
    expect(rewardNames(m, ["badge-L2", "badge-t1"], ["creature-a"])).toEqual([
      "Huy hiệu mới: Bài 2", "Huy hiệu lớn: Chủ đề 1", "Bạn mới trên đảo: a",
    ]);
  });

  it("the mascot suggests a lesson when every block is used up", () => {
    const empty = { ...save(), inventory: { grass: 0, dirt: 0, wood: 0 } };
    expect(mascotLine(m, empty)).toEqual({ text: "Hết khối rồi! Mình học một bài để có thêm khối nhé.", suggestLesson: true });
  });

  it("the mascot asks for review of a lesson missed in warm-up, otherwise greets", () => {
    expect(mascotLine(m, { ...save(), review: ["L2"] }).text).toBe("Mình ôn lại Bài 2 một chút nhé.");
    expect(mascotLine(m, save()).suggestLesson).toBe(false);
  });

  it("the mascot explains when saved progress could not be read", () => {
    expect(mascotLine(m, { ...save(), recoveredFromError: true }).text).toMatch(/bắt đầu lại/);
  });
});

describe("Big Challenge badge", () => {
  it("is on the trophy shelf when the content has papers", () => {
    const m = { ...manifestFixture(), papers: [{ id: "p1", title: "Đề 1", path: "papers/de-01.json" }] };
    const b = badgeShelf(m, ["badge-mid1"]).find((x) => x.id === "badge-mid1");
    expect(b).toMatchObject({ title: "Thử thách lớn", big: true, earned: true });
    expect(badgeShelf(manifestFixture(), []).some((x) => x.id === "badge-mid1")).toBe(false);
  });

  it("has one badge per challenge set, after the topics", () => {
    const m = {
      ...manifestFixture(),
      challenges: [{ id: "mid1", title: "Thử thách giữa kì 1", gate_topics: 1, badge: "badge-mid1" },
                   { id: "end1", title: "Thử thách cuối kì 1", gate_topics: 2, badge: "badge-end1" }],
      papers: [{ id: "p1", title: "Đề 1", path: "a", set: "mid1" }, { id: "e1", title: "Đề 1", path: "b", set: "end1" }],
    };
    const tail = badgeShelf(m, ["badge-end1"]).slice(-2);
    expect(tail.map((b) => [b.id, b.title, b.earned])).toEqual([
      ["badge-mid1", "Thử thách giữa kì 1", false], ["badge-end1", "Thử thách cuối kì 1", true]]);
  });
});
