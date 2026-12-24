import { describe, expect, it } from "vitest";
import { rewardFor, unlockedBlockTypes, type RewardInput } from "./rewards";
import { BLOCKS_CORRECT, BLOCKS_CORRECT_HINTED, BLOCKS_LEVEL_PASS, BLOCKS_TOPIC_MASTERED } from "./tuning";
import { atLevel, manifestFixture, mastered, progressOf } from "../test/fixtures";

const manifest = manifestFixture();
const base: RewardInput = { correct: true, hint: false, replay: false, event: "none", lessonId: "L1", manifest, progress: {} };
const total = (blocks: Record<string, number>) => Object.values(blocks).reduce((a, b) => a + b, 0);

describe("rewards", () => {
  it("uses the spec's block numbers", () => {
    expect([BLOCKS_CORRECT, BLOCKS_CORRECT_HINTED, BLOCKS_LEVEL_PASS]).toEqual([2, 1, 10]);
  });

  it("gives 2 blocks of the newest unlocked type for a correct answer", () => {
    expect(rewardFor(base).blocks).toEqual({ wood: 2 });
  });

  it("gives 1 block for a correct answer with the hint on, and nothing for a wrong one", () => {
    expect(rewardFor({ ...base, hint: true }).blocks).toEqual({ wood: 1 });
    const wrong = rewardFor({ ...base, correct: false });
    expect(total(wrong.blocks)).toBe(0);
    expect(wrong.stars).toBe(0);
  });

  it("adds 10 blocks spread over unlocked types and a star for passing a level", () => {
    const r = rewardFor({ ...base, event: "level-up" });
    expect(total(r.blocks)).toBe(BLOCKS_CORRECT + BLOCKS_LEVEL_PASS);
    expect(Object.keys(r.blocks).sort()).toEqual(["dirt", "grass", "wood"]);
    expect(r.stars).toBe(1);
  });

  it("gives a lesson badge when a lesson is mastered", () => {
    const r = rewardFor({ ...base, event: "mastered", progress: progressOf({ L1: mastered() }) });
    expect(r.badges).toEqual(["badge-L1"]);
    expect(r.stars).toBe(1);
  });

  it("gives a skill's creature only when every lesson teaching that skill is mastered", () => {
    const partial = rewardFor({ ...base, event: "mastered", progress: progressOf({ L1: mastered() }) });
    expect(partial.creatures).toEqual([]);
    const full = rewardFor({ ...base, lessonId: "L3", event: "mastered",
      progress: progressOf({ L1: mastered(), L3: mastered(), L2: atLevel(2) }) });
    expect(full.creatures).toEqual(["creature-a"]);
  });

  it("gives a big badge, new land, the topic's block type and a mascot stage when a topic is mastered", () => {
    const r = rewardFor({ ...base, lessonId: "L3", event: "mastered",
      progress: progressOf({ L1: mastered(), L2: mastered(), L3: mastered() }) });
    expect(r.badges).toEqual(["badge-L3", "badge-t1"]);
    expect(r.creatures.sort()).toEqual(["creature-a", "creature-b"]);
    expect(r.landPatches).toEqual(["t1"]);
    expect(r.unlockedBlocks).toEqual(["stone"]);
    expect(r.blocks.stone).toBe(BLOCKS_TOPIC_MASTERED);
    expect(r.mascotStage).toBe(1);
  });

  it("halves rewards when replaying a mastered lesson, at least 1", () => {
    expect(rewardFor({ ...base, replay: true }).blocks).toEqual({ wood: 1 });
    expect(rewardFor({ ...base, replay: true, hint: true }).blocks).toEqual({ wood: 1 });
    const pass = rewardFor({ ...base, replay: true, event: "level-up" });
    expect(total(pass.blocks)).toBe(1 + BLOCKS_LEVEL_PASS / 2);
  });

  it("lists starter blocks then one type per mastered topic as unlocked", () => {
    expect(unlockedBlockTypes(manifest, {})).toEqual(["grass", "dirt", "wood"]);
    const done = progressOf({ L1: mastered(), L2: mastered(), L3: mastered() });
    expect(unlockedBlockTypes(manifest, done)).toEqual(["grass", "dirt", "wood", "stone"]);
  });
});
