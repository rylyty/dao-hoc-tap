# Session handoff — Learning Island v1

Last updated: 2026-12-25 · Branch: `feat/learning-island` · Base: `main` 2c1c8d4 · Not pushed, not merged.

## Accomplished
All 15 plan tasks are built and tested. Every feature row in `feature_list.md` from A1 to C6 passes its tests.

- Design approved: `docs/superpowers/specs/2026-12-24-island-learning-app-design.md`.
- Plan: `docs/superpowers/plans/2026-12-24-learning-island.md` (15 tasks).
- Git repository created; the existing pipeline is committed on `main`; work happens on `feat/learning-island`.
  `assets/` (textbook PDFs) is git-ignored and stays local.
- **Content (milestone A):** generators for all 18 lessons of topics 1–3 (3 levels each, about 50 questions per
  pool). The package builder also carries the 3 mid-term papers. Review ledger and sample pages.
- **Game rules (milestone B):** mastery levels and step-back, rewards and unlocking, question picker and warm-ups,
  the daily-limit clock, and the save on the iPad (IndexedDB) with safe migration.
- **App (milestone C):**
  - Lesson player: rounds of 5, number pad / sign buttons / choices, worked steps after a wrong answer, a picture
    hint on step-back, and read-aloud.
  - Island: tap to place, long-press to remove, undo, hotbar, and land that grows with each topic. Creatures hop.
  - Home: the island with Mây (the cloud mascot, who grows each topic), the topic map, the collection book, the
    trophy hall, and reward toasts.
  - Parent area ("Bố mẹ"):
    - A 4-digit PIN, stored only as a salted hash.
    - Daily limit with a 5-minute warning; the goodbye screen comes after the current question, and you can add
      10 minutes.
    - Each lesson's state and his wrong answers with worked steps; "Báo câu này sai" hides a bad question.
    - Minutes played over 14 days, bonus blocks, backup to a file and restore.
  - Big Challenge: unlocks when topics 1–3 are mastered. A mid-term paper with no time limit, scored out of 10.
    8 points or more wins the "Thử thách lớn" badge and one gold block, the first time only.
  - Works offline after the first visit (it precaches about 8 MB). It has a home-screen icon and installs from
    Safari.
- **Tests at the end:**
  - pytest: 1913 passed.
  - Vitest: 120 passed.
  - Playwright (WebKit, iPad 820×1180): 21 passed, including the offline launch.

## How to run
- `cd app && npm install && npm run content`, then `npm run dev` and open the printed address.
- Tests: `python -m pytest tests -q` (content), `cd app && npx vitest run && npx tsc -b && npx playwright test`.
- Deploy and install on the iPad: `docs/deploy.md`. Playtest checklist: `docs/playtest.md`.

## Remaining
- Final whole-branch review: done. No critical findings. All 9 important findings are fixed, each with a test
  that failed first:
  1. Erasing everything after a forgotten PIN now needs an adult sum.
  2. Restoring a backup keeps the current PIN.
  3. Goodbye and parent-screen minutes no longer count as play.
  4. A double tap on "Kiểm tra" counts once.
  5. Every level-1 question has an answer-hidden picture, and the hint never shows the solution.
  6. The review mark now picks the warm-ups.
  7. An unreadable save is kept aside instead of being overwritten.
  8. A generator version bump clears that lesson's old question ids.
  9. Malformed saves and backups are repaired instead of crashing the app.

  12 minor findings are deferred. The full list, with every ruling made on your behalf, is in
  `docs/superpowers/plans/2026-12-24-learning-island-rulings.md`.
- Merge or PR: waiting for your review; nothing has been pushed.
- Later versions: topics 4+ (new generators), blueprints, sound effects, spaced review beyond warm-ups, more than
  one child per iPad.

## Blockers / needs you
- **P1 Voice check:** on his iPad, tap 🔊 on a word problem. Is the Vietnamese voice clear? (The text is always on
  screen, so this only affects read-aloud.)
- **P2 Install:** the app is live at https://dao-hoc-tap.netlify.app (Netlify site `dao-hoc-tap`, deployed
  2026-12-25 from `main` d619d4e, at your request). Open it in Safari on his iPad, wait about a minute, then add it
  to the home screen (`docs/deploy.md` step 3) and set the parent PIN. The live site was checked in iPad-sized
  WebKit: the island loads, a lesson opens with its picture, and the offline worker installs.
- **P3 Playtest:** play a session with him and note what you see in `docs/playtest.md` → `app/src/engine/tuning.ts`.
- **P4 Question review:** run `python tools/review_samples.py`, open `data/review/index.html`, and mark lessons with
  `python tools/review_samples.py mark <lesson> reviewed|needs-fix`. All questions are still marked `draft`.

## Decisions
- Progress stays on the iPad (IndexedDB) with backup/restore files; no backend in v1 (your choice).
- He starts at topic 1 as revision before the exam (your choice).
- Claude built everything in one session; you review later (your choice).
- The implementer's rulings on the plan are in `docs/superpowers/plans/2026-12-24-learning-island-rulings.md`. Examples:
  - The home screen is the island.
  - A slow press on the ground still places a block.
  - Generators b01–b06, b08, b10, b12 and b14 are now version 2, so their questions were regenerated.
  - Gap-fill points are shared per blank.
  - The Big Challenge reward is given once.
  - "Báo câu này sai" lives in the parent area.
