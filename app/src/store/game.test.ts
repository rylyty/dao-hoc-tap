import { describe, expect, it } from "vitest";
import { createGame } from "./game";
import { freshState, type SaveState } from "./schema";
import { BLOCKS_CORRECT, STARTER_BLOCKS_EACH } from "../engine/tuning";
import { manifestFixture, mastered, tinyWorldFile } from "../test/fixtures";
import { parseWorld } from "../world/world";

const manifest = manifestFixture();
const NOW = new Date(2026, 11, 24, 18, 0);

function setup(initial?: SaveState) {
  const saved: SaveState[] = [];
  const game = createGame({ save: async (s) => { saved.push(structuredClone(s)); }, now: () => NOW });
  game.getState().start(manifest, initial ?? freshState(manifest, NOW));
  return { game, saved };
}

describe("game store", () => {
  it("applies a correct answer: progress, blocks, seen — and saves before resolving", async () => {
    const { game, saved } = setup();
    const result = await game.getState().answer({ lessonId: "L1", questionId: "g2m-L1-L1-001", correct: true, hint: false });
    const s = game.getState().save!;
    expect(result.event).toBe("none");
    expect(s.progress.L1.recent).toEqual([true]);
    expect(s.inventory.wood).toBe(STARTER_BLOCKS_EACH + BLOCKS_CORRECT);
    expect(s.seen["g2m-L1-L1-001"]).toBeGreaterThan(0);
    expect(saved.at(-1)).toEqual(s);
  });

  it("records a wrong answer as a mistake for the parent screen", async () => {
    const { game } = setup();
    await game.getState().answer({ lessonId: "L1", questionId: "g2m-L1-L1-004", correct: false, hint: false });
    expect(game.getState().save!.mistakes.L1).toEqual(["g2m-L1-L1-004"]);
  });

  it("gives badges and stars from rewards when a lesson is mastered", async () => {
    const { game } = setup();
    for (let i = 0; i < 12; i++) {
      await game.getState().answer({ lessonId: "L1", questionId: `g2m-L1-L${Math.min(3, 1 + Math.floor(i / 4))}-00${i}`, correct: true, hint: false });
    }
    const s = game.getState().save!;
    expect(s.progress.L1.mastered).toBe(true);
    expect(s.badges).toContain("badge-L1");
    expect(s.stars).toBe(3);
  });

  it("halves rewards when replaying a mastered lesson", async () => {
    const start = { ...freshState(manifest, NOW), progress: { L1: mastered() } };
    const { game } = setup(start);
    await game.getState().answer({ lessonId: "L1", questionId: "g2m-L1-L3-001", correct: true, hint: false });
    expect(game.getState().save!.inventory.wood).toBe(STARTER_BLOCKS_EACH + 1);
  });

  it("warm-up answers give blocks but never change lesson progress; a wrong one marks the lesson for review", async () => {
    const start = { ...freshState(manifest, NOW), progress: { L1: mastered() } };
    const { game } = setup(start);
    await game.getState().answer({ lessonId: "L1", questionId: "g2m-L1-L2-001", correct: false, hint: false, warmup: true });
    const s = game.getState().save!;
    expect(s.progress.L1).toEqual(mastered());
    expect(s.review).toEqual(["L1"]);
  });

  it("counts a played minute and saves", async () => {
    const { game, saved } = setup();
    await game.getState().tick();
    expect(game.getState().save!.usage).toEqual({ "2026-12-24": 1 });
    expect(saved).toHaveLength(1);
  });

  it("refuses to act before start", async () => {
    const empty = createGame({ save: async () => {}, now: () => NOW });
    await expect(empty.getState().tick()).rejects.toThrow(/not started/);
  });

  it("a correct warm-up or replay answer from a lesson marked for review clears the mark", async () => {
    const start = { ...freshState(manifest, NOW), progress: { L1: mastered(), L2: mastered() }, review: ["L1", "L2"] };
    const { game } = setup(start);
    await game.getState().answer({ lessonId: "L1", questionId: "g2m-L1-L2-001", correct: true, hint: false, warmup: true });
    expect(game.getState().save!.review).toEqual(["L2"]);
    await game.getState().answer({ lessonId: "L2", questionId: "g2m-L2-L3-001", correct: true, hint: false });
    expect(game.getState().save!.review).toEqual([]);
  });

  it("starting with the world counts scenery inside his old blocks as cleared", () => {
    const game = createGame({ save: async () => {}, now: () => NOW });
    const old = { ...freshState(manifest, NOW), island: { "-3,0,-3": "stone", "1,0,1": "grass" }, clearedScenery: ["7,7,7"] };
    game.getState().start(manifest, old, parseWorld(tinyWorldFile()));
    expect(game.getState().save!.clearedScenery).toEqual(["-3,0,-3"]);
    expect(game.getState().save!.island).toEqual(old.island);
  });

  it("keeps his undo list while he goes to lessons and other pages", async () => {
    const { game } = setup();
    const save = game.getState().save!;
    const step = { kind: "place" as const, key: "0,0,0", type: "grass" };
    await game.getState().build({ ...save, island: { "0,0,0": "grass" } }, [step]);
    await game.getState().answer({ lessonId: "L1", questionId: "g2m-L1-L1-001", correct: true, hint: false });
    await game.getState().tick();
    expect(game.getState().islandHistory).toEqual([step]);
  });

  it("drops his undo list when the whole island is replaced (reset, restore, a new start)", async () => {
    const { game } = setup();
    const step = { kind: "place" as const, key: "0,0,0", type: "grass" };
    await game.getState().build({ ...game.getState().save!, island: { "0,0,0": "grass" } }, [step]);
    await game.getState().commit(freshState(manifest, NOW));
    expect(game.getState().islandHistory).toEqual([]);
    await game.getState().build({ ...game.getState().save!, island: { "0,0,0": "grass" } }, [step]);
    game.getState().start(manifest, freshState(manifest, NOW));
    expect(game.getState().islandHistory).toEqual([]);
  });
});
