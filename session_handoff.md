# Session handoff — Learning Island v1

Last updated: 2026-12-24 · Branch: `feat/learning-island` · Base: `main` 2c1c8d4

## Accomplished
- Design approved: `docs/superpowers/specs/2026-12-24-island-learning-app-design.md`.
- Plan: `docs/superpowers/plans/2026-12-24-learning-island.md` (15 tasks).
- Git repository created; existing pipeline committed on `main`; work happens on `feat/learning-island`.
  `assets/` (textbook PDFs) is git-ignored and stays local.

- Milestone A (content) done: generators for all 18 lessons of topics 1–3 (3 levels each, ~50 questions per pool),
  content package builder (`tools/build_content_package.py`), review ledger + sample pages (`tools/review_samples.py`).

- Milestone B (game rules) done in `app/` (Vite + React + TypeScript): mastery levels and step-back, rewards and
  unlocking, question picker and warm-ups, daily-limit clock, progress saved on the iPad (IndexedDB) with safe
  migration of old/corrupt saves.
- Lesson player done: warm-ups, rounds of 5, number pad / sign buttons / choices, worked steps after a wrong answer,
  picture hint on step-back, Vietnamese read-aloud. Tested in WebKit at iPad size (`npm run test:e2e`).

## How to run
- `cd app && npm run content` (builds questions from `tools/`), then `npm run dev` and open the printed address.
- Tests: `python -m pytest tests -q` (content), `cd app && npm test && npm run test:e2e` (app).

## Remaining
- Island building (Task 11), home/collection/trophy hall/topic map (12), parent screen + daily limit + backup (13),
  Big Challenge mid-term papers (14), offline install + hosting + playtest (15). See `feature_list.md`.

## Blockers / needs you
- Voice check on his iPad: open the app, tap 🔊 on a word problem, tell me if the Vietnamese voice is clear.
  (Text is always on screen, so this only affects read-aloud.)
- Generator review: open `data/review/index.html` (after `python tools/review_samples.py`) and mark lessons.

## Decisions
- Progress stays on the iPad (IndexedDB) with backup/restore files; no backend in v1 (parent's choice).
- Start at topic 1 as revision before the exam (parent's choice).
- Build executed by Claude in one session; parent reviews later (parent's choice).
