# Feature list — Learning Island

A feature is **done** only when its tests pass and this file and `spec.md` are updated.
Status: `todo` · `in progress` · `done` · `blocked`.
Plan: `docs/superpowers/plans/2026-12-24-learning-island.md` · Design: `docs/superpowers/specs/2026-12-24-island-learning-app-design.md`

## A. Content package (Python)

| # | Feature | Plan task | Status | Tests |
|---|---|---|---|---|
| A1 | Generator framework + content package builder + package validation | 1 | done | `tests/test_content_package.py` (8) |
| A2 | Question generators, topic 1 (Bài 1–6), 3 levels | 2 | done | `tests/test_generators_cd01.py` (589) |
| A3 | Question generators, topic 2 (Bài 7–14), 3 levels | 3 | done | `tests/test_generators_cd02.py` (864) |
| A4 | Question generators, topic 3 (Bài 15–18), 3 levels | 4 | done | `tests/test_generators_cd03.py` (375) |
| A5 | Review ledger + sample preview pages per lesson/level | 5 | done | `tests/test_content_package.py` (6 review tests) |

## B. Game rules (TypeScript, pure)

| # | Feature | Plan task | Status | Tests |
|---|---|---|---|---|
| B1 | App scaffold + mastery engine (levels, step-back, mastery) | 6 | done | `app/src/engine/mastery.test.ts` (11) |
| B2 | Rewards (blocks, stars, badges, creatures, land, mascot stage) + unlocking | 7 | done | `rewards.test.ts` (9), `unlock.test.ts` (5), `manifest.test.ts` (3) |
| B3 | Question picker + warm-ups + daily limit clock | 8 | done | `picker.test.ts` (6), `dailyLimit.test.ts` (6) |
| B4 | Saved state on the iPad (IndexedDB) + migrations | 9 | done | `schema.test.ts` (6), `db.test.ts` (2), `game.test.ts` (7) |

## C. Screens

| # | Feature | Plan task | Status | Tests |
|---|---|---|---|---|
| C1 | Lesson player, answer inputs, feedback, read-aloud | 10 | done | `answer.test.ts` (6), `speech.test.ts` (4), `session.test.ts` (4), `e2e/lesson.spec.ts` (4, WebKit iPad 820×1180). Voice check on his iPad: pending (parent) |
| C2 | Island view: place / remove / undo / rotate / zoom | 11 | done | `voxel.test.ts` (7), `controls.test.ts` (2), `e2e/island.spec.ts` (3) |
| C3 | Home, mascot, collection book, trophy hall, topic map | 12 | done | `progressView.test.ts` (7), `e2e/progress.spec.ts` (3) |
| C4 | Parent screen (PIN, limit, progress, bonus, backup) + goodbye screen | 13 | done | `pin.test.ts` (4), `backup.test.ts` (4), `actions.test.ts` (4), `e2e/parent.spec.ts` (5) |
| C5 | Big Challenge (mid-term papers) | 14 | done | `test_content_package.py::test_package_carries_mid_term_papers_with_their_images`, `challenge.test.ts` (7), `progressView.test.ts` (badge), `e2e/challenge.spec.ts` (4) |
| C6 | Offline install (PWA) + deploy guide | 15 | done | `e2e/offline.spec.ts` (second load with network off opens island + lesson); guide `docs/deploy.md`, `docs/playtest.md` |

## D. Semester 1 (topics 4–7, Bài 19–36)

Plan: `docs/superpowers/plans/2026-12-25-semester-1-topics.md`.

| # | Feature | Status | Tests |
|---|---|---|---|
| D1 | Figures for clocks, calendars, points/lines, polylines, shapes, ruler (`svg_time.py`, `svg_shapes.py`) | done | `tests/test_sem1_figures.py` (27) |
| D2 | Generators topic 4 (Bài 19–24): add with carrying, subtract with borrowing to 100 | done | `tests/test_generators_sem1.py` (1697 across D2–D5, incl. 3 final-review fixes) |
| D3 | Generators topic 5 (Bài 25–28): flat shapes, polylines, measuring | done | same file |
| D4 | Generators topic 6 (Bài 29–32): clocks and real month calendars | done | same file |
| D5 | Generators topic 7 (Bài 33–36): review lessons drawing from the lessons they review | done | same file |
| D6 | Package scope Bài 1–36, 4 new topic blocks, 26 animal friends (one per skill) | done | `test_content_package.py` (19), `test_generators_sem1.py::test_app_scope_is_all_of_semester_1_with_generators` |
| D7 | End-of-semester-1 practice papers (3 × 12 questions, 10 points) + `challenges` in the manifest | done | `tests/test_papers_end1.py` (5), `test_content_package.py::test_package_lists_two_challenges_each_with_its_papers` |
| D8 | Big Challenge per set: mid-term (topics 1–3) and end of semester 1 (topics 1–7), each with its own badge | done | `challenge.test.ts` (12), `progressView.test.ts` (set badges), `e2e/challenge.spec.ts` (5) |
| D9 | Island fits all 7 land rings (later topics widen by 1 cell a side; 28×28 fits at the widest zoom) | done | `voxel.test.ts` (2 new), WebKit screenshot at the widest zoom |
| D10 | Deploy semester 1 to https://dao-hoc-tap.netlify.app | todo (waiting for your OK) | — |
| D11 | Semester 2 (topics 8–14, Bài 37–75) | todo | — |

## Needs the parent / the iPad

| # | Item | Status |
|---|---|---|
| P1 | Vietnamese voice check on his iPad | todo |
| P2 | Deploy to an HTTPS host and install on his iPad | deployed to https://dao-hoc-tap.netlify.app; install on the iPad: todo |
| P3 | Playtest with him and tune rewards | todo |
| P4 | Review question generators (sample pages), now 36 lessons | todo |
