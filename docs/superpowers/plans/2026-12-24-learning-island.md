# Learning Island v1 — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax. Every task is TDD: write the named tests, see them fail, implement, see them pass, commit.

**Goal:** An iPad web app where a grade-2 child earns blocks by mastering Toán 2 topics 1–3 (Bài 1–18) and builds a floating island with them.

**Architecture:** Python pipeline generates a validated static content package (pools of questions per lesson and level) into `app/public/content/`. A React + TypeScript PWA plays it; game rules live in pure, unit-tested TS modules; the island is a Three.js voxel map seen through an orthographic isometric camera; state is saved in IndexedDB.

**Tech Stack:** Python 3 + pytest (existing tools); Vite, React 19, TypeScript strict, three + @react-three/fiber + @react-three/drei, zustand, idb, vite-plugin-pwa, Vitest, Playwright (webkit project, iPad viewport 820×1180).

**Spec:** `docs/superpowers/specs/2026-12-24-island-learning-app-design.md` (current system: `spec.md`).

## Global Constraints

- Vietnamese UI copy; read-aloud with `speechSynthesis`, `lang = "vi-VN"`.
- Touch targets ≥ 44 pt; no timers inside lessons; respect `prefers-reduced-motion`.
- Original art and names only: nothing from Minecraft, Roblox or Kurio.
- No backend; works offline after first load; static HTTPS hosting.
- Defaults from the spec: 3 levels; pass = 4 of last 5 correct; 2 wrong in a row = step back for 3 questions with hint; round = 5 questions; 2 warm-ups per session; ~50 questions per level per lesson; correct = 2 blocks, hinted correct = 1; level pass = +10 blocks + 1 star; replay of a mastered lesson = half rewards (rounded down, min 1); daily-limit warning at 5 min left.
- All tunable numbers live in `app/src/engine/tuning.ts`.

## Review Focus

- App killed mid-build or mid-question → on reopen the island and progress are exactly as last saved (tests in Tasks 9 and 11).
- Playing across midnight, or the parent changing the limit mid-day → minutes count against the local date the minute was played; a new limit applies at once (Task 8).
- Placing with an empty inventory, outside unlocked land, or above max height → refused with a mascot nudge, inventory unchanged (Task 11).
- A pool where every question was seen recently or reported → picker falls back to the least-recently-seen non-reported question; an entirely reported pool shows "Bài này đang được sửa" instead of crashing (Task 8).
- A new content version removes question ids his progress refers to → progress loads, unknown ids are dropped from "recent"/"mistakes", nothing crashes (Task 9).

---

## Milestone A — Content package (Python)

### Task 1: Repo setup and generator framework
**Files:** `git init`, `.gitignore` (node_modules, dist, `.superpowers/`, `__pycache__`); create `tools/generators/__init__.py`, `tools/build_content_package.py`; modify `tools/validate_content.py`, `data/README.md`; test `tests/test_content_package.py`.
**Interfaces — produces:** `LessonGenerator = Protocol: lesson: str; version: int; def make(self, rng: random.Random, level: int) -> dict` (same spec dict shape as `build_papers_mid1` slots); `GENERATORS: dict[str, LessonGenerator]`; package layout `app/public/content/grade2/math/manifest.json` + `pools/<lesson>-L<level>.json` + `img/*.svg`; manifest `{schema_version: 1, content_version, topics:[{id, title, block_type, lessons:[{id, title, skills, pools:{"1","2","3"}}]}], skills:[{id, name, creature}], block_types:[...]}`.
- [ ] Tests: `test_pool_has_requested_size_and_unique_prompts`, `test_question_ids_are_stable_for_same_seed` (id = `g2m-<lesson>-L<level>-<n:03d>`), `test_level1_questions_have_prompt_or_solution_image`, `test_manifest_lists_every_lesson_with_three_pools`, `test_validator_rejects_package_with_missing_pool`.
- [ ] Implement with one stub generator for `g2-math-b07`; reuse `question_kit.question`; dedupe prompts with up to 20 re-rolls per slot.
- [ ] Run `python -m pytest tests -q` → all pass; commit `feat: content package builder`.

### Task 2: Generators for topic 1 (Bài 1–6)
**Files:** `tools/generators/cd01.py`; test `tests/test_generators_cd01.py`.
- [ ] Parametrized over every cd01 lesson × level × 30 seeds: `check_answer` passes, skills ⊆ lesson skills, difficulty == level, numbers ≤ 100.
- [ ] Implement one class per lesson; level 1 uses `place_value` / `number_line` figures; commit.

### Task 3: Generators for topic 2 (Bài 7–14)
**Files:** `tools/generators/cd02.py`; test `tests/test_generators_cd02.py`. Reuse the figure builders from `build_questions_cd02.py` (make_ten, take_away, bar_model, operation_chain). Same parametrized tests; plus "every addition crosses 10 where the lesson is about crossing 10". Commit.

### Task 4: Generators for topic 3 (Bài 15–18)
**Files:** `tools/generators/cd03.py`; test `tests/test_generators_cd03.py`. kg and l lessons; level 3 two-step problems. Same tests. Commit.

### Task 5: Review ledger and sample previews
**Files:** create `tools/review_samples.py`, `data/review.json`; modify `build_content_package.py`; test in `tests/test_content_package.py`.
**Produces:** ledger `{"<lesson>@<version>": {"status": "reviewed"|"needs-fix"|"draft", "note": str}}`; pool files carry `status` from it.
- [ ] Tests: `test_status_comes_from_ledger_and_survives_rebuild`, `test_bumping_generator_version_resets_status_to_draft`.
- [ ] `review_samples.py` writes `data/review/<lesson>-L<level>.preview.html` with 10 questions via `preview_questions`; commit.

## Milestone B — Game engine (pure TypeScript)

### Task 6: App scaffold and mastery engine
**Files:** `app/` via Vite react-ts template; `app/src/engine/tuning.ts`, `app/src/engine/mastery.ts`; test `app/src/engine/mastery.test.ts`.
**Produces:** `type Level = 1|2|3`; `type LessonProgress = {level: Level; recent: boolean[]; wrongStreak: number; stepBackLeft: number; mastered: boolean}`; `recordAnswer(p: LessonProgress, correct: boolean): {progress: LessonProgress; event: "none"|"level-up"|"step-back"|"mastered"}`; `currentPlayLevel(p): {level: Level; hint: boolean}`.
- [ ] Tests: 4 of 5 correct → level-up and `recent` cleared; 2 wrong in a row → step-back, next 3 questions at level−1 (level 1 stays 1) with hint true; answers during step-back don't count toward the pass; level 3 pass → mastered; mastered stays mastered after wrong answers.
- [ ] `npm run test` green; commit.

### Task 7: Rewards and unlocking
**Files:** `app/src/engine/rewards.ts`, `app/src/engine/unlock.ts`, `app/src/content/manifest.ts` (types + loader); tests alongside.
**Produces:** `rewardFor(input: {correct: boolean; hint: boolean; replay: boolean; event: MasteryEvent; lessonId: string; manifest: Manifest; progress: ProgressMap}): Reward` where `Reward = {blocks: Record<BlockType, number>; stars: number; badges: string[]; creatures: string[]; landPatches: string[]; mascotStage?: number}`; `isLessonUnlocked(id, manifest, progress): boolean`; `isTopicUnlocked(...)`.
- [ ] Tests: correct=2 blocks of newest unlocked type, hinted=1, wrong=0; level-up +10 blocks +1 star; lesson mastered → badge `badge-<lesson>`; all lessons of a skill mastered → its creature; topic mastered → big badge, land patch, next block type, mascot stage+1; replay halves (min 1); next lesson unlocks at level 2 of previous; next topic only when all lessons mastered; Bài 1 always unlocked. Commit.

### Task 8: Question picker and daily limit
**Files:** `app/src/engine/picker.ts`, `app/src/engine/dailyLimit.ts`; tests alongside.
**Produces:** `pickQuestion(pool: Question[], seen: Record<string, number>, reported: Set<string>, rng: () => number): Question | null`; `pickWarmups(manifest, progress, pools, n=2)`; `limitState(usage: Record<string /*YYYY-MM-DD*/, number>, limitMin: number|null, extraMin: number, now: Date): "ok"|"warn"|"over"`; `addMinute(usage, now)`.
- [ ] Tests: never returns a reported question; avoids the last 10 seen; falls back to least-recently-seen when all seen; returns null when all reported; warmups only from mastered lessons; minutes keyed by local date (23:59 and 00:01 land on different days); warn at limit−5; over at limit; null limit → always ok; extra minutes extend today only. Commit.

### Task 9: Saved state
**Files:** `app/src/store/schema.ts`, `app/src/store/db.ts`, `app/src/store/game.ts`; tests `app/src/store/*.test.ts` (fake-indexeddb).
**Produces:** `SaveState` (spec §7.1 fields, `schemaVersion: 1`); `loadState(): Promise<SaveState>`; `saveState(s): Promise<void>`; `migrate(raw: unknown, manifest): SaveState`; zustand `useGame` exposing `answer(questionId, correct)`, `placeBlock(pos, type)`, `removeBlock(pos)`, `tick(now)`.
- [ ] Tests: round-trip save/load; every store action persists before resolving; unknown question ids dropped on load; corrupted record → fresh state plus a `recoveredFromError` flag, never a throw; `navigator.storage.persist()` requested once. Commit.

## Milestone C — Screens

### Task 10: Lesson player and read-aloud (do first in this milestone: voice check)
**Files:** `app/src/lesson/LessonPlayer.tsx`, `ChoiceInput.tsx`, `NumberPad.tsx`, `SignButtons.tsx`, `Feedback.tsx`, `speech.ts`; Playwright `app/e2e/lesson.spec.ts`.
- [ ] Manual spike on his iPad: list `speechSynthesis.getVoices()` filtered to `vi`; read two word problems; record result in the spec §9. If poor, stop and raise it before continuing.
- [ ] E2E: a session opens with 2 warm-ups from mastered lessons (none if nothing mastered); a round of 5 questions completes; during a step-back the level-1 picture is shown; wrong answer shows steps + solution image then a new question; gap-fill accepts only digits; `[ ]` blanks render as inputs; speaker button calls `speechSynthesis.speak` (stubbed). Commit.

### Task 11: Island view
**Files:** `app/src/island/voxel.ts` (pure), `IslandView.tsx`, `controls.ts`; tests `voxel.test.ts`, `app/e2e/island.spec.ts`.
**Produces:** `VoxelMap` with `place(map, pos, type, inventory, land): Result`, `remove(map, pos): Result`, `MAX_HEIGHT = 12`, `undo` of the last 10 actions.
- [ ] Unit tests: refuse when inventory 0, outside land, above max height, or cell occupied — inventory unchanged; remove returns the block; undo restores both map and inventory.
- [ ] Render with instanced meshes per block type; tap = place on hit face normal; long-press 500 ms = remove; two fingers rotate/zoom (drei OrbitControls with orthographic camera, polar angle locked). E2E: reload after placing keeps the block. Commit.

### Task 12: Home, mascot, collection, trophy hall, topic map
**Files:** `app/src/home/Home.tsx`, `Mascot.tsx`, `CollectionBook.tsx`, `TrophyHall.tsx`, `TopicMap.tsx`; e2e `app/e2e/progress.spec.ts`.
- [ ] E2E: mastering a lesson (seeded state) shows badge toast, badge in trophy hall, creature on island when its skill completes; locked lessons show a lock; empty inventory → mascot suggests a lesson. Commit.

### Task 13: Parent screen and daily limit UX
**Files:** `app/src/parent/ParentScreen.tsx`, `pin.ts`, `backup.ts`, `app/src/home/Goodbye.tsx`; tests `pin.test.ts`, `backup.test.ts`, e2e `app/e2e/parent.spec.ts`.
- [ ] Tests: PIN stored as salted SHA-256 (SubtleCrypto); wrong PIN denied; forgotten-PIN path erases data only after confirm; backup → restore round-trips byte-identical state; at limit the current question finishes, then Goodbye shows until next local day or extra time; report-question hides it from the picker; bonus blocks add to inventory; progress lists every lesson's state (locked, not started, L1/L2/L3, mastered), its mistakes with worked steps, and minutes for the last 14 days. Commit.

### Task 14: Big Challenge
**Files:** modify `build_content_package.py` to copy `exams/mid1/de-*.json` into the package; `app/src/challenge/BigChallenge.tsx`; e2e.
- [ ] Unlocks only when topics 1–3 are mastered; score shown out of 10 using paper `points`; ≥ 8 points → badge `badge-mid1` + 1 rare block; no time pressure (elapsed time shown only). Commit.

### Task 15: Offline install, deploy, playtest
**Files:** `app/vite.config.ts` (vite-plugin-pwa, precache app + content), `app/public/manifest.webmanifest`, `docs/deploy.md`.
- [ ] Playwright: second load with network offline still opens island and a lesson.
- [ ] Deploy to a static HTTPS host; install to his iPad home screen; playtest island + one lesson with him; write tuning notes into `tuning.ts` comments. Commit.
