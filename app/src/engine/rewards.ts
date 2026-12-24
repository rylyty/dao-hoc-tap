import { allLessons, topicOf, type Manifest } from "../content/manifest";
import type { MasteryEvent } from "./mastery";
import {
  BLOCKS_CORRECT, BLOCKS_CORRECT_HINTED, BLOCKS_LEVEL_PASS, BLOCKS_TOPIC_MASTERED, STARS_LEVEL_PASS,
} from "./tuning";
import type { ProgressMap } from "./types";
import { isTopicMastered } from "./unlock";

export interface RewardInput {
  correct: boolean;
  /** Picture hint was on (step back). */
  hint: boolean;
  /** The lesson was already mastered before this answer. */
  replay: boolean;
  event: MasteryEvent;
  lessonId: string;
  manifest: Manifest;
  /** Progress after this answer has been applied. */
  progress: ProgressMap;
}

export interface Reward {
  blocks: Record<string, number>;
  stars: number;
  badges: string[];
  creatures: string[];
  landPatches: string[];
  unlockedBlocks: string[];
  mascotStage?: number;
}

/** Starter blocks, then the block type of each mastered topic, in topic order. */
export function unlockedBlockTypes(m: Manifest, progress: ProgressMap): string[] {
  return [...m.starter_blocks, ...m.topics.filter((t) => isTopicMastered(t.id, m, progress)).map((t) => t.block_type)];
}

function halve(n: number): number {
  return n > 0 ? Math.max(1, Math.floor(n / 2)) : 0;
}

function add(blocks: Record<string, number>, type: string, n: number): void {
  if (n > 0) blocks[type] = (blocks[type] ?? 0) + n;
}

/** Spread n blocks evenly over the types; the remainder goes to the newest. */
function spread(blocks: Record<string, number>, types: string[], n: number): void {
  const each = Math.floor(n / types.length);
  types.forEach((t) => add(blocks, t, each));
  add(blocks, types[types.length - 1], n - each * types.length);
}

function newlyMastered(input: RewardInput): Pick<Reward, "badges" | "creatures" | "landPatches" | "unlockedBlocks" | "mascotStage"> & { topicBlocks: number } {
  const { manifest: m, progress, lessonId } = input;
  const badges = [`badge-${lessonId}`];
  const lesson = allLessons(m).find((l) => l.id === lessonId);
  const creatures = (lesson?.skills ?? [])
    .filter((skill) => allLessons(m).filter((l) => l.skills.includes(skill)).every((l) => progress[l.id]?.mastered))
    .map((skill) => m.skills.find((s) => s.id === skill)?.creature.id)
    .filter((id): id is string => !!id);
  const topic = topicOf(m, lessonId);
  if (!topic || !isTopicMastered(topic.id, m, progress)) {
    return { badges, creatures, landPatches: [], unlockedBlocks: [], topicBlocks: 0 };
  }
  const mascotStage = m.topics.filter((t) => isTopicMastered(t.id, m, progress)).length;
  return { badges: [...badges, `badge-${topic.id}`], creatures, landPatches: [topic.id], unlockedBlocks: [topic.block_type],
           mascotStage, topicBlocks: BLOCKS_TOPIC_MASTERED };
}

/** What one answer earns. Pure. */
export function rewardFor(input: RewardInput): Reward {
  const scale = input.replay ? halve : (n: number) => n;
  const blocks: Record<string, number> = {};
  const reward: Reward = { blocks, stars: 0, badges: [], creatures: [], landPatches: [], unlockedBlocks: [] };
  if (!input.correct) return reward;

  const won = input.event === "mastered" ? newlyMastered(input) : null;
  // Answer and level-pass blocks use the types he had before this answer; a newly unlocked type comes as a gift.
  const types = unlockedBlockTypes(input.manifest, input.progress).filter((t) => !won?.unlockedBlocks.includes(t));
  add(blocks, types[types.length - 1], scale(input.hint ? BLOCKS_CORRECT_HINTED : BLOCKS_CORRECT));
  if (input.event === "level-up" || input.event === "mastered") {
    spread(blocks, types, scale(BLOCKS_LEVEL_PASS));
    reward.stars = STARS_LEVEL_PASS;
  }
  if (won) {
    const { topicBlocks, ...rest } = won;
    Object.assign(reward, rest);
    rest.unlockedBlocks.forEach((t) => add(blocks, t, topicBlocks));
  }
  return reward;
}
