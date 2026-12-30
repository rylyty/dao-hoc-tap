import type { World } from "../world/world";
import { settleClearings, type Action } from "../island/voxel";
import { createStore } from "zustand/vanilla";
import type { Manifest } from "../content/manifest";
import { addMinute, dateKey } from "../engine/dailyLimit";
import { newLessonProgress, recordAnswer, type MasteryEvent } from "../engine/mastery";
import { rewardFor, type Reward } from "../engine/rewards";
import { MAX_MISTAKES_PER_LESSON, type SaveState } from "./schema";

export interface AnswerInput {
  lessonId: string;
  questionId: string;
  correct: boolean;
  /** Picture hint was on (step back). */
  hint: boolean;
  /** A warm-up question from a mastered lesson. */
  warmup?: boolean;
}

export interface AnswerOutcome {
  event: MasteryEvent;
  reward: Reward;
}

export interface GameState {
  manifest: Manifest | null;
  save: SaveState | null;
  /** The big world (content/world.json); null only in tests that do not need the island. */
  world: World | null;
  /** His recent island actions for "Hoàn tác". Kept here, not in the island screen, so it survives his visits to
   * other pages; not saved, and dropped whenever the whole island is replaced (reset, restore, a new start). */
  islandHistory: Action[];
  start(manifest: Manifest, save: SaveState, world?: World | null): void;
  answer(input: AnswerInput): Promise<AnswerOutcome>;
  tick(): Promise<void>;
  /** Replace the save with a new value and persist it (used by island and parent actions). */
  commit(next: SaveState): Promise<void>;
  /** Save a change he made on the island, with the undo list that goes with it. */
  build(next: SaveState, history: Action[]): Promise<void>;
}

export interface GameDeps {
  save(state: SaveState): Promise<void>;
  now(): Date;
}

function addAll(target: Record<string, number>, add: Record<string, number>): Record<string, number> {
  const out = { ...target };
  for (const [k, v] of Object.entries(add)) out[k] = (out[k] ?? 0) + v;
  return out;
}

const union = (a: string[], b: string[]) => [...a, ...b.filter((x) => !a.includes(x))];

export function applyReward(s: SaveState, r: Reward): SaveState {
  return {
    ...s,
    inventory: addAll(s.inventory, r.blocks),
    stars: s.stars + r.stars,
    badges: union(s.badges, r.badges),
    creatures: union(s.creatures, r.creatures),
    landPatches: union(s.landPatches, r.landPatches),
    profile: r.mascotStage !== undefined ? { ...s.profile, mascotStage: r.mascotStage } : s.profile,
  };
}

export function createGame(deps: GameDeps) {
  return createStore<GameState>()((set, get) => {
    const current = () => {
      const { manifest, save } = get();
      if (!manifest || !save) throw new Error("game not started");
      return { manifest, save };
    };
    const commit = async (next: SaveState) => {
      const sameIsland = next.island === get().save?.island;
      set(sameIsland ? { save: next } : { save: next, islandHistory: [] });
      await deps.save(next);
    };

    return {
      manifest: null,
      save: null,
      world: null,
      islandHistory: [],
      // Meeting the world settles his clearings (scenery inside old blocks counts as cleared); saved with his next change.
      start: (manifest, save, world = null) => set({
        manifest, world, islandHistory: [],
        save: world ? { ...save, clearedScenery: settleClearings(world, save.island, save.clearedScenery) } : save,
      }),
      commit: async (next) => commit(next),
      build: async (next, history) => {
        set({ save: next, islandHistory: history });
        await deps.save(next);
      },

      async answer(input) {
        const { manifest, save } = current();
        const seenCounter = save.seenCounter + 1;
        let next: SaveState = { ...save, seenCounter, seen: { ...save.seen, [input.questionId]: seenCounter } };
        if (!input.correct) {
          const list = [...(save.mistakes[input.lessonId] ?? []), input.questionId].slice(-MAX_MISTAKES_PER_LESSON);
          next = { ...next, mistakes: { ...save.mistakes, [input.lessonId]: list } };
        }
        const before = save.progress[input.lessonId] ?? newLessonProgress();
        let event: MasteryEvent = "none";
        if (input.warmup && !input.correct) next = { ...next, review: union(save.review, [input.lessonId]) };
        if (input.correct && before.mastered) next = { ...next, review: save.review.filter((id) => id !== input.lessonId) };
        if (!input.warmup) {
          const result = recordAnswer(before, input.correct);
          event = result.event;
          next = { ...next, progress: { ...save.progress, [input.lessonId]: result.progress } };
        }
        const reward = rewardFor({ correct: input.correct, hint: input.hint, replay: before.mastered && !input.warmup,
                                   event, lessonId: input.lessonId, manifest, progress: next.progress });
        next = applyReward(next, reward);
        await commit(next);
        return { event, reward };
      },

      async tick() {
        const { save } = current();
        await commit({ ...save, usage: addMinute(save.usage, deps.now()) });
      },
    };
  });
}

export function extraToday(save: SaveState, now: Date): number {
  return save.extraMinutes[dateKey(now)] ?? 0;
}
