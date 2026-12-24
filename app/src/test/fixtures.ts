import type { Manifest } from "../content/manifest";
import { newLessonProgress, type LessonProgress } from "../engine/mastery";
import type { ProgressMap } from "../engine/types";

/** Two topics: t1 = L1 (skill a), L2 (skill b), L3 practice (a, b); t2 = L4 (skill c). */
export function manifestFixture(): Manifest {
  const pools = (id: string) => ({ "1": `pools/${id}-L1.json`, "2": `pools/${id}-L2.json`, "3": `pools/${id}-L3.json` });
  const lesson = (id: string, number: number, skills: string[], kind = "new") => ({
    id, number, title: `Bài ${number}`, kind, skills, generator_version: 1, status: "draft", pools: pools(id),
  });
  return {
    schema_version: 1, content_version: "test", subject: "math", grade: 2, title: "Toán 2",
    starter_blocks: ["grass", "dirt", "wood"], rare_block: "gold",
    block_types: ["grass", "dirt", "wood", "stone", "glass", "gold"].map((id) => ({ id, name: id, color: "#000000" })),
    skills: ["a", "b", "c"].map((id) => ({ id, name: id, creature: { id: `creature-${id}`, name: id, color: "#000000" } })),
    topics: [
      { id: "t1", number: 1, title: "Chủ đề 1", block_type: "stone",
        lessons: [lesson("L1", 1, ["a"]), lesson("L2", 2, ["b"]), lesson("L3", 3, ["a", "b"], "practice")] },
      { id: "t2", number: 2, title: "Chủ đề 2", block_type: "glass", lessons: [lesson("L4", 4, ["c"])] },
    ],
    papers: [], missing_lessons: [],
  };
}

export function mastered(): LessonProgress {
  return { ...newLessonProgress(), level: 3, mastered: true };
}

export function atLevel(level: 1 | 2 | 3): LessonProgress {
  return { ...newLessonProgress(), level };
}

export function progressOf(entries: Record<string, LessonProgress>): ProgressMap {
  return { ...entries };
}
