import { describe, expect, it } from "vitest";
import { isLessonUnlocked, isTopicUnlocked, nextLesson } from "./unlock";
import { atLevel, manifestFixture, mastered, progressOf } from "../test/fixtures";

const manifest = manifestFixture();

describe("unlocking", () => {
  it("always unlocks the first lesson and the first topic", () => {
    expect(isLessonUnlocked("L1", manifest, {})).toBe(true);
    expect(isTopicUnlocked("t1", manifest, {})).toBe(true);
  });

  it("unlocks the next lesson once the previous one reaches level 2", () => {
    expect(isLessonUnlocked("L2", manifest, progressOf({ L1: atLevel(1) }))).toBe(false);
    expect(isLessonUnlocked("L2", manifest, progressOf({ L1: atLevel(2) }))).toBe(true);
  });

  it("unlocks the next topic only when every lesson of the previous topic is mastered", () => {
    const almost = progressOf({ L1: mastered(), L2: mastered(), L3: atLevel(3) });
    expect(isTopicUnlocked("t2", manifest, almost)).toBe(false);
    expect(isLessonUnlocked("L4", manifest, almost)).toBe(false);
    const done = progressOf({ L1: mastered(), L2: mastered(), L3: mastered() });
    expect(isLessonUnlocked("L4", manifest, done)).toBe(true);
  });

  it("returns false for an unknown lesson", () => {
    expect(isLessonUnlocked("nope", manifest, {})).toBe(false);
  });

  it("picks the first unlocked, unmastered lesson as next, or null when all are mastered", () => {
    expect(nextLesson(manifest, {})).toBe("L1");
    expect(nextLesson(manifest, progressOf({ L1: mastered(), L2: atLevel(1) }))).toBe("L2");
    const all = progressOf({ L1: mastered(), L2: mastered(), L3: mastered(), L4: mastered() });
    expect(nextLesson(manifest, all)).toBeNull();
  });
});
