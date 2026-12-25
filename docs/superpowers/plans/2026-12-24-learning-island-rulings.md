# Learning Island v1 — build rulings and review outcome

Decisions taken during the build on the parent's behalf (each with what it costs if wrong), the final review's
fixes, and the minor findings left for later. Copied from the build ledger, in the order they were made.

## Rulings

- - T1 manifest → T7 Manifest type: T7 mirrors T1 manifest keys (snake_case in JSON). Ruling: TS types keep the JSON's snake_case keys — no mapping layer — cost if wrong: slightly un-idiomatic TS names.
- - T6 LessonProgress → T7 rewardFor(progress: ProgressMap), T9 SaveState. Ruling: ProgressMap = Record<string, LessonProgress> defined in app/src/engine/types.ts in T6 — plan never defined it — cost if wrong: none.
- Task 1: Ruling: question ids use the short lesson id (g2m-b07-L1-001), not the full id the plan wrote — shorter ids, same uniqueness — cost if wrong: none
- Task 1: Ruling: pools may come out shorter than 50 (min 20) when a lesson's question space is small; builder errors below 20 — spec says 'about 50' — cost if wrong: more repeats in small lessons
- Task 1: Ruling: generated package app/public/content/ is git-ignored and rebuilt by the pipeline — build output, thousands of files — cost if wrong: deploy must run the pipeline first
- Task 3: Ruling: duplicate check now includes the set of choices — 'which sum equals 12?' with different options is a different question; topic 2 fact lessons had only 8 distinct prompts otherwise — cost if wrong: some near-repeat prompts in b08/b12 L2
- Task 6: Ruling: app scaffolded by hand (create-vite refuses a non-empty app/ that already holds content) — same result — cost if wrong: none
- Task 6: Ruling: starting a step-back clears recent answers and the streak, so the 2 wrongs don't block passing afterwards — spec silent; kinder — cost if wrong: passing slightly easier
- Task 6: Ruling: 4 correct in a row passes without waiting for a 5th answer; re-passing level 3 of a mastered lesson emits 'none' — spec says 4 of last 5 — cost if wrong: none
- Task 7: Ruling: Reward gains `unlockedBlocks`, and mastering a topic also gifts 20 blocks of its new type (BLOCKS_TOPIC_MASTERED) — plan's Reward lacked a way to say which type unlocked; a new type with 0 blocks would feel empty — cost if wrong: slightly richer economy, tunable
- Task 7: Ruling: answer blocks go to the newest type held before this answer; level-pass blocks spread evenly over held types — spec says 'mostly the newest' — cost if wrong: tuning only
- Task 7: Ruling: a skill's creature needs every lesson that lists the skill mastered (incl. practice lessons) — spec: 'skill mastered' — cost if wrong: creatures arrive later than expected
- Task 8: Ruling: warm-ups are served at level 2 and pickWarmups returns lesson+level refs (questions picked once pools load) — plan passed pools in; separating keeps it pure and testable — cost if wrong: none
- Task 9: Ruling: island actions (placeBlock/removeBlock/undo) are built in Task 11 on top of the store's generic `commit`, not in Task 9 — voxel rules belong to Task 11 — cost if wrong: none
- Task 9: Ruling: 'unknown question id' = its lesson (from the id g2m-<lesson>-L<level>-<n>) is not in the content; pools aren't loaded at migration time — cost if wrong: a removed question within a kept lesson stays in seen/mistakes (harmless)
- Task 9: Ruling: warm-up answers earn normal (not halved) blocks and never change progress — spec silent on warm-up rewards — cost if wrong: tuning only
- Task 10: Ruling: the manual voice spike on his iPad can't run from here; built the speech path with device-voice preference and kept text always on screen, recorded the check as pending for the parent — a poor voice degrades read-aloud only — cost if wrong: read-aloud may need a recorded-audio fallback later
- Task 10: Ruling: hint = picture; when a level-1 prompt has no picture (≈46%), the step-back shows its solution picture — every L1 question is guaranteed a prompt or solution picture, not a prompt one — cost if wrong: hint may reveal the answer for some items (e.g. place-value rods) **(Reversed by the final review, fix #5: every level-1 question now has an answer-hidden prompt picture, and the hint never shows the solution.)**
- Task 10: Ruling: on-screen NumberPad with inputMode=none instead of the iPad keyboard — the system keyboard covers half the question on a portrait iPad — cost if wrong: none
- Task 10: Ruling: until Task 12, App shows a temporary home with one "Học ▶" button; the fresh save is committed at boot — cost if wrong: none
- Task 11: Ruling: voxel API takes one IslandState {blocks, inventory, history} instead of separate map/inventory args — undo needs all three together — cost if wrong: none
- Task 11: Ruling: land geometry = 8×8 start patch + a 2-cell ring per extra patch (count of landPatches), not per-topic shapes — spec leaves shape open; simple and always connected — cost if wrong: art pass later
- Task 11: Ruling: undo history lives per island visit, not in the save — spec says undo last 10; persisting it adds schema for little value — cost if wrong: undo lost after leaving the island
- Task 11: Ruling: hotbar shows unlocked types plus any type he holds (e.g. rare gold from the Big Challenge) — otherwise a gift block could never be placed — cost if wrong: none
- Task 11: Ruling: dropped the 0.94 block seam found by the e2e long-press test — taps on a block edge fell through to the ground — cost if wrong: same-colour neighbours merge visually (face shading and ground checker still show cells)
- Task 12: Ruling: home IS the island (island view takes a top-bar slot); the temporary home and "Xây đảo" button are gone and "Đi xây đảo" returns home — spec: build on the island, home shows it — cost if wrong: none
- Task 12: Ruling: mascot named Mây (cloud) with stage accessories sprout/scarf/flower crown — spec: original round creature that grows per topic — cost if wrong: art swap later
- Task 12: Ruling: the topic map lets him replay any open lesson (half rewards), and "Học ▶" with everything mastered opens the map — spec silent on choosing lessons — cost if wrong: none
- Task 12: Ruling: a press on the ground places however long it lasts (pressAction) — found by flaky e2e: a slow tap counted as a long press and did nothing; a 7-year-old's slow tap would fail the same way — cost if wrong: none (holding on ground had no meaning)
- Task 12: Ruling: island wrapper exposes data-ready after the first frame and e2e taps a cell middle — deterministic waits instead of timing — cost if wrong: none
- Task 13: Ruling: "report question" lives on each mistake in the parent screen (not in the child's lesson) — spec lists it under the parent screen; keeps the lesson simple for him — cost if wrong: a bad question seen but not missed can't be reported (parent can still mark the generator needs-fix)
- Task 13: Ruling: the minute clock ticks every 60 s only while the page is visible; usage keys by the local date at each tick, so midnight resets the limit — spec: counts all time in the app — cost if wrong: partial minutes are not counted
- Task 13: Ruling: @types/node added and "node" in tsconfig types so the e2e can read the downloaded backup — single tsconfig covers app + e2e — cost if wrong: Node globals type-check in app code
- Task 14: Ruling: papers live at package path papers/de-NN.json (plan said exams/mid1 copy) — keeps the package flat beside pools/ — cost if wrong: none (manifest carries the path)
- Task 14: Ruling: gap-fill points are shared equally per blank; choices all-or-nothing — matches how Vietnamese teachers mark "Đặt tính rồi tính" a/b/c/d — cost if wrong: scores slightly higher than strict all-or-nothing
- Task 14: Ruling: badge and gold block only the first time ≥ 8; best score per paper kept in new save field `challenges` (migrate defaults it) — stops farming the rare block — cost if wrong: repeat passes give no reward beyond the score
- Task 14: Ruling: "topics 1–3 mastered" = the first three topics in the manifest — the package currently holds exactly topics 1–3 — cost if wrong: when topics 4+ arrive the gate still only needs 1–3, as intended
- Task 14: Ruling: handing in with untouched questions asks first; the daily limit does not interrupt a paper (like a lesson question) — a 7-year-old skips by accident; the paper is one sitting — cost if wrong: a paper can run past the limit by its length
- Task 15: Ruling: web app manifest is generated by vite-plugin-pwa from vite.config.ts instead of a hand-written public/manifest.webmanifest — one source; the plugin also injects the link — cost if wrong: none
- Task 15: Ruling: offline e2e runs against a production build on a second preview server (port 4174) with a 240 s timeout — service workers do not exist on the dev server; precaching ~1,600 files takes ~20 s — cost if wrong: slower suite (~1 min)
- Task 15: Ruling: deploy, home-screen install and the playtest are left to the parent (feature rows P2/P3) — publishing to a host is outward-facing and needs their account; the playtest needs him — cost if wrong: none; docs/deploy.md and docs/playtest.md give the steps, tuning.ts points to the checklist
- Final: Ruling: 4-digit PIN brute force / offline cracking set aside by reviewer — the threat is a 7-year-old guessing, and the forgotten-PIN path now needs an adult sum — cost if wrong: a determined older child could still guess 10,000 PINs
- Final: Ruling: changing the iPad clock resets the daily limit — device-level; parents can use iPadOS Screen Time for a hard limit — cost if wrong: the in-app limit can be dodged by a child who knows the clock
- Final: Ruling: multiple_response has no input UI — no current question uses it (generators produce gap-fill and multiple choice only) — cost if wrong: a future generator using it would show unanswerable questions
- Final: Ruling: lessons later added to a mastered topic would un-master it and re-gift topic blocks — missing_lessons is empty; topics 4+ add new topics, not lessons to old ones — cost if wrong: a one-off double topic reward
- Final: Ruling: service-worker runtime on a real iPad not verified — offline launch is tested in WebKit; the device check is part of the parent's install step — cost if wrong: first offline launch on the iPad may need the page kept open longer

## Final review: fixed (each with a test that failed first)

- review #5 (level-1 had no prompt pictures in 8 lessons; step-back hint showed the solution with the answer) — test_level1_questions_have_a_prompt_picture + test_hidden_figures.py (4) + pictures.test.ts RED→GREEN; generators b01–b06, b08, b10, b12, b14 bumped to v2; suite pytest 1913/1913, vitest 108/108
- review #2 (restoring a backup brought back the forgotten PIN) — backup.test "restoring keeps the PIN in use now" RED→GREEN, vitest 114/114
- review #6 (review mark never scheduled anything, Mây nagged forever) — picker.test "draws first from lessons marked for review" + game.test "a correct warm-up or replay answer … clears the mark" RED→GREEN, vitest 114/114
- review #8 (question ids reused across generator versions) — schema.test "forgets a lesson's question history when its generator version changed" RED→GREEN; new save field lessonVersions; vitest 114/114
- review #9 (shallow validation; migrate could throw; malformed backup blanked the app) — schema.test "repairs malformed nested data" + "never throws" RED→GREEN, vitest 114/114
- review #7 (unreadable save overwritten at boot) — db.test "keeps an unreadable record under its own key" RED→GREEN, vitest 116/116
- review #3 (goodbye/parent minutes ate the granted extra time) — dailyLimit.test "which time counts as play" (2) RED→GREEN, vitest 118/118
- review #4 (double-tapping Kiểm tra recorded the answer twice) — lesson.spec "a double tap on Kiểm tra records the answer once" RED (2 slots)→GREEN; same guard added to Nộp bài (review minor 2) without its own test; e2e lesson+challenge 9/9
- review #1 (child could wipe all data and lift the limit in two taps) — adultCheck.test (2) RED→GREEN + parent.spec forgotten-PIN path asserts erase disabled until the product is typed; e2e parent 5/5, vitest 120/120

## Deferred minors

- first-run PIN is created by whoever taps "Bố mẹ" first (could be the child) — deploy.md step 5 has the parent set it at install
- the Big Challenge intro can be started after the daily limit when it was already open (finishing an open paper stays allowed)
- Big Challenge answers are kept in memory only; killing the app mid-paper loses them
- a warm-up whose level-2 pool is entirely reported blocks the chosen lesson instead of being skipped
- save failures are discarded silently (void commit) — no "chưa lưu được" message
- db.ts opens a new IndexedDB connection per operation and never closes it
- warm-ups from mastered lessons pay full blocks and refill each launch (4 blocks per relaunch)
- restoring a backup fires a toast for every badge it contains
- settings field persistRequested is never used
- the content validator does not check that gap-fill answers are typeable (≤ 3 digits or a sign); all current ones are
- spec says updates apply "on next launch"; autoUpdate actually takes over at once, so a session spanning an update may load new pools with the old manifest

## Task completions

- Task 1: complete (commits 1d1da5c..e657319, tests: python -m pytest tests -q → 74 passed in 0.23s)
- Task 2: complete (commits e657319..0797a5e, tests: python -m pytest tests -q → 663 passed in 1.45s)
- Task 3: complete (commits 0797a5e..36cad16, tests: python -m pytest tests -q → 1527 passed in 5.27s)
- Task 4: complete (commits 36cad16..d42440b, tests: python -m pytest tests -q → 1902 passed in 4.51s)
- Task 5: complete (commits d42440b..bcaf7f5, tests: python -m pytest tests -q → 1908 passed in 5.52s)
- Task 6: complete (commits bcaf7f5..fc98cf7, tests: bash -c 'cd app && npx vitest run' →    Duration  293ms (import 44%, transform 28%, tests 13%, worker 13%))
- Task 7: complete (commits fc98cf7..19eb0c5, tests: bash -c 'cd app && npx vitest run && npx tsc -b' →    Duration  455ms (import 43%, transform 26%, worker 20%, tests 11%))
- Task 8: complete (commits 19eb0c5..1312fb9, tests: bash -c 'cd app && npx vitest run && npx tsc -b' →    Duration  533ms (import 49%, transform 22%, worker 17%, tests 12%))
- Task 9: complete (commits 1312fb9..03b000e, tests: bash -c 'cd app && npx vitest run && npx tsc -b' →    Duration  744ms (import 51%, transform 23%, worker 16%, tests 10%))
- Task 10: complete (commits 03b000e..160b53b, tests: bash -c 'cd app && npx vitest run && npx tsc -b && npx playwright test' →   4 passed (19.8s))
- Task 11: complete (commits 308a9d7..a18fc7e, tests: bash -c 'cd app && npx vitest run && npx tsc -b && npx playwright test' →   7 passed (32.3s))
- Task 12: complete (commits a18fc7e..e1ddbad, tests: bash -c 'cd app && npx vitest run && npx tsc -b && npx playwright test' →   10 passed (1.0m))
- Task 13: complete (commits e1ddbad..bea90ea, tests: bash -c 'cd app && npx vitest run && npx tsc -b && npx playwright test' →   15 passed (1.9m))
- Task 14: complete (commits bea90ea..b535abf, tests: bash -c 'python -m pytest tests -q && cd app && npx vitest run && npx tsc -b && npx playwright test' →   19 passed (2.4m))
- Task 15: complete (commits b535abf..db8acc1, tests: bash -c 'python -m pytest tests -q && cd app && npx vitest run && npx tsc -b && npx playwright test' →   20 passed (2.6m))
- review #4 follow-up — the guard is now held until the next question shows (it was released when the save finished, before the second tap arrived); lesson.spec x3 15/15; full suite pytest 1913, vitest 120, e2e 21/21
