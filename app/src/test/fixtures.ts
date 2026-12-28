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

/** An 8×8 world (x, z from −4 to 3): `start` where x < 0, `math/t1` where x ≥ 0; a hill of 2 at (2, 2), water at (3, 3),
 * a trunk at (−2, 0, −2) and a red flower at (−3, 0, −3). Raw JSON, as tools/build_world.py writes it. */
export function tinyWorldFile() {
  const rows = (cell: (x: number, z: number) => string) =>
    Array.from({ length: 8 }, (_, r) => Array.from({ length: 8 }, (_, c) => cell(c - 4, r - 4)).join(""));
  return {
    schema_version: 1,
    bounds: { min_x: -4, min_z: -4, size_x: 8, size_z: 8 },
    areas: [
      { id: "start", subject: null, topic: null, name: "Rừng xanh", ground: "#7BC950", side: "#A8744F" },
      { id: "math/t1", subject: "math", topic: "t1", name: "Đồi đá", ground: "#9AA5B1", side: "#6F7882" },
    ],
    area_rows: rows((x) => (x < 0 ? "0" : "1")),
    height_rows: rows((x, z) => (x === 2 && z === 2 ? "2" : x === 3 && z === 3 ? "w" : "0")),
    scenery_types: [{ id: "trunk", color: "#8B5A2B" }, { id: "flower_red", color: "#E8434B" }],
    scenery: { trunk: ["-2,0,-2"], flower_red: ["-3,0,-3"] },
  };
}
