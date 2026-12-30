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
| C2 | Island view: place / remove / undo / rotate / zoom (undo reaches back through any block type and survives visits to other pages while the app is open) | 11 | done | `voxel.test.ts` (12), `controls.test.ts` (2), `store/game.test.ts` (2), `e2e/island.spec.ts` (5) |
| C3 | Home, mascot, collection book, trophy hall, topic map | 12 | done | `progressView.test.ts` (7), `e2e/progress.spec.ts` (3) |
| C4 | Parent screen (PIN, limit, progress, bonus, empty the island, backup) + goodbye screen | 13 | done | `pin.test.ts` (4), `backup.test.ts` (4), `actions.test.ts` (5), `e2e/parent.spec.ts` (6) |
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
| D6 | Package scope Bài 1–36, 4 new topic blocks, 26 animal friends (one per skill) | done | `test_content_package.py` (19), `test_generators_sem1.py::test_app_scope_is_the_whole_year_with_generators` (scope now Bài 1–75, see E9) |
| D7 | End-of-semester-1 practice papers (3 × 12 questions, 10 points) + `challenges` in the manifest | done | `tests/test_papers_end1.py` (5), `test_content_package.py::test_package_lists_four_challenges_each_with_its_papers`; built by `tools/build_papers.py` since E10 |
| D8 | Big Challenge per set: mid-term (topics 1–3) and end of semester 1 (topics 1–7), each with its own badge | done | `challenge.test.ts` (12), `progressView.test.ts` (set badges), `e2e/challenge.spec.ts` (5) |
| D9 | Island fits all 7 land rings (later topics widen by 1 cell a side; 28×28 fits at the widest zoom) | done | `voxel.test.ts` (2 new), WebKit screenshot at the widest zoom |
| D10 | Deploy semester 1 to https://dao-hoc-tap.netlify.app | todo (waiting for your OK) | — |
| D11 | Semester 2 (topics 8–14, Bài 37–75) | done (see section E) | — |

## E. Semester 2 (topics 8–14, Bài 37–75)

Plan: `docs/superpowers/plans/2026-12-25-semester-2-topics.md`. Rulings: `docs/superpowers/plans/2026-12-25-semester-2-rulings.md`.

| # | Feature | Status | Tests |
|---|---|---|---|
| E1 | Figures: equal groups and sharing, place-value blocks, number lines, solids and objects, money notes, scattered shapes, tally tables, picture charts, ball bag, ruler (`svg_groups.py`, `svg_place.py`, `svg_solids.py`, `svg_money.py`, `svg_data.py`, `svg_length.py`) | done | `tests/test_sem2_figures.py` (32) |
| E2 | Generators topic 8 (Bài 37–45): multiplying and dividing with the tables of 2 and 5 | done | `tests/test_generators_sem2.py` (3758 across E2–E8, incl. 5 final-review fixes) |
| E3 | Generators topic 9 (Bài 46–47): cylinders and spheres | done | same file |
| E4 | Generators topic 10 (Bài 48–54): numbers to 1000, place value, round numbers, words, expanded form, comparing | done | same file, `tests/test_number_words.py` (20) |
| E5 | Generators topic 11 (Bài 55–58): dm, m, km and Vietnamese money | done | same file |
| E6 | Generators topic 12 (Bài 59–63): column adding and subtracting to 1000 (no carry / exactly one carry) | done | same file |
| E7 | Generators topic 13 (Bài 64–67): tallies, picture charts, certain / possible / impossible | done | same file |
| E8 | Generators topic 14 (Bài 68–75): year-end review lessons | done | same file |
| E9 | Package scope Bài 1–75, 7 more topic blocks, 47 animal friends (one per skill) | done | `test_content_package.py` (19), `test_generators_sem1.py::test_app_scope_is_the_whole_year_with_generators` |
| E10 | Papers: one builder for end1 / mid2 / end2 (3 × 12 questions, 10 points each); mid-term 2 (Bài 37–54) and end of year (Bài 1–75); 4 challenge sets in the manifest | done | `tests/test_papers_sem2.py` (13), `tests/test_papers_end1.py` (5), `test_content_package.py::test_package_lists_four_challenges_each_with_its_papers` |
| E11 | Island stops growing at 32×32 (topics 8–9 add 1 cell a side) and still fits an iPad in portrait | replaced by F (the big world) | `voxel.test.ts` (2 new, removed with the land rings) |
| E12 | App runs all 14 topics and 4 challenges end to end, offline after one visit (8,644 files, 41 MB) | done | Playwright 22/22 (WebKit, iPad 820×1180) |
| E14 | Read-aloud says × (nhân), a dividing ":" (chia) and the textbook minus sign (trừ) | done | `speech.test.ts` (1 new); the iPad's voice itself still needs P1 |
| E13 | Deploy topics 4–14 to https://dao-hoc-tap.netlify.app | done (2026-12-28, deploy 6b31df6a) | Live check: 14 topics, 75 lessons, 4 challenges in the manifest; b57/b75 pools and mid2/end2 papers served |

## F. Big world (15 areas, clearable scenery, area openings)

Design: `docs/superpowers/specs/2026-12-28-big-world-design.md`. Plan: `docs/superpowers/plans/2026-12-28-big-world.md`. Branch `feat/big-world`.

| # | Feature | Status | Tests |
|---|---|---|---|
| F1 | World builder: 64×64 world, start forest + 14 topic areas (wedges in topic order), hills 0–3, a lake and a river, themed scenery; flat empty home patch and 3 build patches per area; written by `npm run content` (24 KB) | done | `tests/test_world.py` (15) |
| F2 | Frozen terrain: areas, heights and water can never change once shipped (snapshot) | done | `test_world.py::test_terrain_matches_frozen_snapshot` |
| F3 | App loads and checks `world.json` at boot; area, height and water lookups; open areas from mastered topics; "Mở vùng …!" text | done | `world/world.test.ts` (8) |
| F4 | Building rules against the world: ground height, height limit from the ground, bridges on water, locked areas, scenery blocks placing until cleared, clearing gives nothing, ground and water unremovable, undo covers clearing; scenery inside his old blocks stays cleared | done | `island/voxel.test.ts` (18), `store/game.test.ts` (1 new) |
| F5 | Save keeps `clearedScenery` and `areasShown`; an old save keeps every block and never replays openings | done | `store/schema.test.ts` (4 new) |
| F6 | Scene: themed ground, shimmering water, cloud banks over locked areas, scenery cubes (small flowers), one-finger slide kept over the world, full zoom-out shows the whole world | done | `island/controls.test.ts` (3 new), Playwright `island.spec.ts` "one finger slides the view without placing a block"; looked at in WebKit 820×1180 |
| F7 | Friends live in their home areas, on top of whatever stands there | done | `world/friends.test.ts` (3) |
| F8 | Area opening: banner, clouds part, camera glides there once; the answer feedback names the opened area | done | Playwright "mastering a topic opens its area once", "a fresh world opens on the start forest and a tap builds at the centre"; full e2e 27/27 |
| F9 | Deploy the big world to https://dao-hoc-tap.netlify.app | done (2026-12-28, deploy 6b322461) | Live check: world.json served (15 areas, 64×64, 1,227 scenery cubes) and precached; new island code in the live bundle |
| F10 | A tap on a cloud never builds out of sight; it says the area is still under clouds | done | Playwright "a tap on a cloud never builds out of sight…" (failed first: built a hidden block) |
| F11 | Bushes and rocks no longer look like his building blocks: a bush is a clump of small cubes, a lone rock is two pebbles, a boulder is uneven; taps find the cell from the box hit | done | `island/sceneryLook.test.ts` (6, failed first: no module); looked at in WebKit 820×1180 |
| F12 | Netlify's corner badge on the live site never covers "Hoàn tác" | done (live 2026-12-30, deploy 6b348c25; on the live page the button ends at 1100 px, badge starts at 1116 px) | Playwright "Netlify's corner badge on the live site never covers the undo button" (failed first: button bottom 1160 > badge top 1116) |

## Needs the parent / the iPad

| # | Item | Status |
|---|---|---|
| P1 | Vietnamese voice check on his iPad | todo |
| P2 | Deploy to an HTTPS host and install on his iPad | deployed to https://dao-hoc-tap.netlify.app; install on the iPad: todo |
| P3 | Playtest with him and tune rewards | todo |
| P4 | Review question generators (sample pages), now 75 lessons | todo |
