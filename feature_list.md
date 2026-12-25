# Feature list — Learning Island v1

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

## Needs the parent / the iPad

| # | Item | Status |
|---|---|---|
| P1 | Vietnamese voice check on his iPad | todo |
| P2 | Deploy to an HTTPS host and install on his iPad | deployed to https://dao-hoc-tap.netlify.app; install on the iPad: todo |
| P3 | Playtest with him and tune rewards | todo |
| P4 | Review question generators (sample pages) | todo |
