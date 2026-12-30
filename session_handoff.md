# Session handoff — Learning Island

Last updated: 2026-12-28 · Semesters 1 and 2 are live at https://dao-hoc-tap.netlify.app. The big world is merged
into `main`, pushed to GitHub (pull request #1, https://github.com/rylyty/dao-hoc-tap/pull/1) and live at
https://dao-hoc-tap.netlify.app since 2026-12-28 (deploy 6b322461), together with the undo fix. 2026-12-30: undo now
survives visits to other pages, a parent can empty the island (blocks go back to his hotbar), bushes and rocks no
longer look like blocks, and Netlify's badge no longer covers "Hoàn tác": merged into `main`, pushed, and live
since 2026-12-30 (deploy 6b348c25).

## Round 4: the big world

You said your son finds the island small and boring, and asked for something bigger, like a forest or a planet.
We agreed on a big world where new areas open up as he masters topics (design:
`docs/superpowers/specs/2026-12-28-big-world-design.md`, plan: `docs/superpowers/plans/2026-12-28-big-world.md`).

### Accomplished
- **The world:** 64×64 cells instead of the old square island. In the middle is "Rừng xanh", a start forest ringed
  with trees and full of flowers. Around it are 14 themed areas, one per maths topic, in topic order: stone hills,
  a lake, a red canyon, desert, jungle, snowy hills, a flower meadow, a crystal forest, a river, a coral beach, a
  mossy swamp, marble ruins, a volcano and a crystal peak. Each is made of plain coloured cubes, all original.
- **Opening areas:** areas he hasn't earned sit under drifting clouds. When he masters a topic, the answer feedback
  says "Mở vùng …!"; next time he visits the island a banner shows it, the clouds part and the camera glides there,
  once.
- **Building:** he builds anywhere in open areas, on hills (the 12-block limit counts from the ground), and on
  water as bridges. Trees, rocks and flowers block a spot until he clears them with a long press, one cube at a
  time. Clearing gives no blocks, and "Hoàn tác" brings scenery back too. Ground and water can't be dug.
- **Moving around:** one finger slides the view (it stays over the world), two fingers spin and zoom, and zooming
  all the way out shows the whole world on the iPad in portrait. The first view is a little wider than before.
- **Friends** now live in the area of the topic that taught them, standing on whatever is there.
- **His old island is safe:** the old square is flat, open forest with no trees on it, so every block he built
  stays where it was. An old save counts its open areas as already shown, so nothing replays.
- **Room for Tiếng Việt and Tiếng Anh:** area ids are `start` or `<subject>/<topic>`, and the world can grow at its
  edges. The terrain is frozen by a snapshot test, because his saved blocks sit on it.
- **Tests:** pytest 7484 passed; Vitest 157 passed; `tsc -b` clean; Playwright 27/27 (4 new world tests). I also
  looked at it in WebKit at iPad size: forest, clouds, zoom-out and the opening banner.
- **Final review** (a fresh reviewer on the strongest model): "ready with fixes", no critical issues. I fixed both
  important findings, each with a test that failed first:
  - A tap on the clouds near the forest's edge built a block on hidden ground behind them. Clouds now catch the
    tap and say the area is still under clouds.
  - Taking back an old block that sat on a flower made the flower reappear. Scenery inside his blocks now counts
    as cleared.

### Decisions I made for you
Every ruling, with its cost if wrong, is in `docs/superpowers/plans/2026-12-28-big-world-rulings.md`; the ones you
might notice:
- Clouds are solid, lumpy cloud banks, so locked areas are hidden rather than half-visible.
- The first view starts at 40 px per block (was 58), so he sees more of the forest at once.
- Flowers, mushrooms and other low plants are half-size cubes, so they read as plants and not blocks.
- Tapping a locked area says "Vùng này còn mây phủ. Học thêm để mở nhé!".
- An area's opening counts as seen as soon as it starts, so leaving early never replays it.

### Remaining
- Deployed 2026-12-28 (deploy 6b322461). The iPad picks up the new version in the background and shows it on the
  next launch; his save is untouched.
- Small things the review found that I left for later (none breaks anything):
  - A block placed on a half-size flower, or a friend standing on one, floats half a cell above it.
  - The "Mở vùng …!" banner stays for the whole visit and blocks taps right under it.
  - Friends' spots and the scenery are recomputed on every tap. If the iPad stutters, this is the first thing to
    speed up.
  - If `world.json` were missing or broken, the whole app would stop at start-up, lessons included.
  - The one-finger slide is tested with a mouse; the iPad touch path is checked only by hand.
  - The world file loader doesn't check every character of the map rows.
  - The terrain is recomputed with floating-point maths on each build; another computer could round differently,
    and the snapshot test would then fail loudly.
  - The message "Chỉ xây được trên đất của đảo." still says "island". There is one lake and one river, not
    several lakes.
- On the iPad: check the world feels smooth (several thousand cubes are drawn) and that one-finger sliding feels right.


## 2026-12-30: blocks "already there" on first load, look-alike scenery, Netlify badge

You reported: on the first load there were already some blocks, maybe from a previous session or the cache.
- **What it is:** nothing in the code ever adds blocks; a brand-new save starts with 0 (checked on the live site in
  a clean browser: "0 khối trên đảo", empty saved island). You saw a count above 0, so those blocks are saved on
  that iPad: most likely his blocks from before the big world (kept on purpose through the update), or blocks he
  could not undo because of the undo bug. The cache only holds app files, never blocks. Safari and the home-screen
  app keep separate saves.
- **Decision (yours):** add a parent option to empty the island that gives the blocks back. Bố mẹ → "Đảo của con"
  → "Dọn sạch đảo" → "Đúng, dọn sạch". Every block goes back into his hotbar; his learning stays.
- **Also found and fixed (your choice):** the forest's bushes and grey rocks looked exactly like his building
  blocks. Bushes are now clumps of small cubes, lone rocks are two flat pebbles, stacked boulders are uneven. Taps
  on scenery now find their cell from the box hit, so pebbles are as easy to clear as blocks.
- **Also found and fixed:** Netlify's free plan adds a "Powered by Netlify" badge in the bottom-right corner of the
  live site, and it covered "Hoàn tác" on the iPad. When the badge is there, the hotbar now sits above it.
- **Tests:** `actions.test.ts` "emptying the island gives every block back…" and `sceneryLook.test.ts` (6) failed
  first, then passed; the badge browser test failed first (button bottom 1160 px, badge top 1116 px), then passed;
  the parent browser test "a parent can empty the island…" was written before the code but only run after it
  (passed). Vitest 166 passed, `tsc -b` clean, Playwright 30/30.
- Live since 2026-12-30 (deploy 6b348c25), with the undo fix. Live check: the new bundle is served and precached;
  on the live page "Hoàn tác" ends at 1100 px and the real badge starts at 1116 px.

## Bug fix 2026-12-30: "Hoàn tác" forgot everything after a visit to another page

You reported: while removing blocks, he opened another page (e.g. the topic map), came back, and undo no longer
took anything back.
- **Cause:** undo's memory lived inside the island screen. Opening any other page closes that screen, so the
  memory was wiped and "Hoàn tác" answered "Chưa có gì để hoàn tác."
- **Fix:** the memory now lives in the game's shared state (`islandHistory` in `store/game.ts`), so it survives
  trips to the map, collection, trophies, lessons and the parent area while the app stays open. It is still not
  saved: if the iPad closes the app completely, undo starts fresh. It is also dropped when the whole island is
  replaced (parent reset or backup restore), so undo can never touch an island it didn't come from.
- **Tests:** a browser test (build a block, open Bản đồ, go home, press Hoàn tác) failed first with "Chưa có gì để
  hoàn tác.", then passed; two store tests (kept through lessons and pages; dropped on reset and on a new start)
  failed first, then passed. Vitest 159 passed, `tsc -b` clean, Playwright 28/28.
- **Decision:** keep undo in memory, not in the save; saving it would let undo reach back into yesterday's play.
- Live since 2026-12-30 (deploy 6b348c25).

## Bug fix 2026-12-28: "Hoàn tác" stopped at the last 10 actions

You reported: undo can't take back all the blocks he built once he switched block type (e.g. soil to wood); it only
removes the newest type.
- **Cause:** undo remembered only the last 10 actions (a limit in the spec). Build 3 grass, then 10 or more soil,
  and the grass blocks had already dropped out of undo's memory. Switching type itself was fine.
- **Fix:** undo now reaches back through the whole visit to the island (up to 1000 actions, any block type).
  It still forgets when he leaves the island (for a lesson, say), as before; long press still removes any block.
- **Tests:** a unit test of 3 grass + 12 soil + 15 undos failed first, then passed; a browser test builds grass,
  switches to soil, and undoes both. Vitest 132 passed, `tsc -b` clean, island browser tests 4/4.
- Not deployed yet: the live site still has the 10-action undo.

## Round 3: all of semester 2 (topics 8–14)

You asked: "build the question for semester 2". This round adds topics 8–14 (Bài 37–75), so the app now covers
all of Toán 2, plus mid-term-2 and end-of-year practice papers.

### Accomplished
- Plan: `docs/superpowers/plans/2026-12-25-semester-2-topics.md`. Decisions I made for you, the final review and
  the deferred minors: `docs/superpowers/plans/2026-12-25-semester-2-rulings.md`.
- **New pictures:**
  - Plates of equal groups, and sharing into plates.
  - Hundreds, tens and ones blocks, and number lines.
  - Cylinders, spheres, cubes and boxes, and everyday objects of those shapes.
  - Plain money notes (100, 200, 500 and 1000 đồng), not copies of real notes.
  - Scattered shapes to count, tally tables, picture charts and a bag of coloured balls.
  - A ruler in cm, dm or m.
- **Question generators** for 39 more lessons, 3 levels each:
  - Topic 8 (Bài 37–45): multiplying and dividing with the tables of 2 and 5. 2 × 3 is "2 được lấy 3 lần" =
    2 + 2 + 2, as in the book.
  - Topic 9 (Bài 46–47): cylinders and spheres.
  - Topic 10 (Bài 48–54): numbers to 1000. Place value, round tens and hundreds, reading numbers in words, expanded
    form, comparing and ordering.
  - Topic 11 (Bài 55–58): dm, m, km and Vietnamese money. The measuring lesson becomes reading a ruler and
    choosing the right unit.
  - Topic 12 (Bài 59–63): column sums to 1000. Bài 59 and 61 never carry; Bài 60 and 62 carry in exactly one
    column. The worked steps talk like the book: "viết 3, nhớ 1", "hạ 7".
  - Topic 13 (Bài 64–67): counting from pictures, tally tables, picture charts, and chắc chắn / có thể / không thể
    about drawing a ball from a bag.
  - Topic 14 (Bài 68–75): year-end review lessons.
- **App package:** the app now covers Bài 1–75 (14 topics). Each new topic unlocks its own block (Thạch anh tím,
  Nước, San hô, Rêu, Cẩm thạch, Than, Pha lê). There are 21 more animal friends, one for each of the 47 skills.
- **Papers:** 3 mid-term-2 papers (Bài 37–54) and 3 end-of-year papers (Bài 1–75, mostly semester 2), 12 questions
  and 10 points each. One builder now makes all the later paper sets; the end-of-semester-1 papers are unchanged.
- **Big Challenge:** four stones on the map now. "Thử thách giữa kì 2" opens after topics 1–10 and "Thử thách cuối
  năm" after topics 1–14, each with its own badge. The app needed no change for this.
- **Island:** topics 8 and 9 widen the land by 1 cell a side, then it stops at 32×32, the widest that fits the
  iPad screen when he pinches out. Saved islands never shrink.
- **Final review** by a fresh reviewer found no critical problems. It ran every new lesson with 2,000 seeds and
  built 300 papers per set without a failure. I fixed 6 findings, each with a test that failed first:
  - "Trong phép nhân 5 × 1 = 5, số 5 gọi là gì?" had two right answers (thừa số and tích).
  - Bài 37 hints said "Nhẩm bảng nhân 3"; Toán 2 only teaches the tables of 2 and 5, and Bài 37 comes before them.
    The hint now counts the repeated sum.
  - The ruler picture's unit was printed on top of its "10".
  - Bài 57 measured a 9 dm book and a 9 cm paper clip; each object now has a believable size.
  - Read-aloud did not say ×, ":" (chia) or the textbook's "−". This is the one app change in this round.
  - A column subtraction's steps spelled "05" for 599 − 594.
  The shipped papers 1–3 of each set never drew the faulty questions, so they did not change.
- **Tests at the end:**
  - pytest: 7469 passed.
  - Vitest: 131 passed. `tsc -b` is clean.
  - Playwright (WebKit, iPad 820×1180): 22 passed, including all four challenges and the offline launch.
- **Offline download:** the first visit now caches 41 MB (8,644 files), about twice as much as before. In the
  browser test the download took about 4½ minutes. On his iPad, open the updated app on Wi-Fi and leave it open
  for a few minutes. The app works online while it downloads.

### Remaining
- Done 2026-12-28: `feat/semester-2` merged into `main`; `main` is on GitHub (no pull request was possible, since
  GitHub's `main` already had every commit); deployed to https://dao-hoc-tap.netlify.app (deploy 6b31df6a). The
  live manifest has 14 topics, 75 lessons and 4 challenges.
- On his iPad: open the app on Wi-Fi and leave it open a few minutes so the 41 MB offline download finishes.
- `feat/semester-2` still exists locally and on GitHub; it adds nothing to `main` and can be deleted.
- 3 minor review findings are deferred; they are listed in the rulings file.
- **Screen size:** a fully grown 32×32 island fits an 820-px-wide iPad (iPad 10th/11th gen, iPad Air) at the
  widest zoom. It would be a few pixels too wide on a 10.2-inch iPad or an iPad mini. His iPad (11th gen) is fine.

### Blockers / needs you
- **Check the new questions:** run `python tools/review_samples.py`, open `data/review/index.html`, and mark lessons.
  All questions are still `draft`. The ones most worth a look:
  - choosing a unit of length (Bài 57);
  - numbers in words (Bài 51);
  - the chance questions (Bài 66).
- **Voice check (P1):** on his iPad, tap 🔊 on "4 × [ ] = 20" and "[ ] : 2 = 7". You should hear "nhân" and "chia".

### Decisions
- Built without further questions; you review later (your choice).
- Everything else I decided is in the rulings file, with what each costs if it turns out wrong.

## Round 2: all of semester 1 (topics 4–7)

You asked for every topic of Toán 2 to match the textbook, then: "semester 1 first, go ahead". This round adds
topics 4–7 (Bài 19–36) and end-of-semester-1 practice papers. Semester 2 (topics 8–14, Bài 37–75) is next.

### Accomplished
- Plan: `docs/superpowers/plans/2026-12-25-semester-1-topics.md`. Decisions I made for you, the final review and
  the deferred minors: `docs/superpowers/plans/2026-12-25-semester-1-rulings.md`.
- **New pictures** (`tools/svg_time.py`, `tools/svg_shapes.py`): clocks, real month calendars, points and lines,
  polylines with lengths, rows of shapes, strips and fans to count, cut pieces, a ruler.
- **Question generators** for 18 more lessons, 3 levels each:
  - Topic 4 (Bài 19–24): adding with carrying and subtracting with borrowing to 100. Every sum really carries.
    Level 1 shows the column sum, and its multiple-choice options include a "forgot the carry" answer.
  - Topic 5 (Bài 25–28): points, segments, lines, polylines and their length, quadrilaterals, counting shapes,
    folding and cutting, measuring with a ruler.
  - Topic 6 (Bài 29–32): reading clocks (:00, :15, :30, :45), chiều / tối / đêm hours, real calendars, weekdays.
  - Topic 7 (Bài 33–36): review lessons mixing questions from the lessons they review.
- **App package:** the app now covers Bài 1–36 (7 topics). Each new topic unlocks its own block (Cát, Lá, Tuyết,
  Hoa). There are 11 more animal friends, one for each of the 26 skills.
- **End-of-semester papers:** 3 papers (`data/grade2/math/exams/end1/`), 12 questions and 10 points each, mostly on
  topics 4–7.
- **Big Challenge:** now two stones on the map. "Thử thách giữa kì 1" opens after topics 1–3, as before.
  "Thử thách cuối kì 1" opens after topics 1–7. Each has its own badge, and its first pass gives one gold block.
  Saves from the live app keep their scores and badge.
- **Island:** with 7 topics the land would have grown to 36×36, too big to see. Topics 4–7 now add 1 cell a side
  instead of 2, so a fully grown island is 28×28. It fits the screen when he pinches out, and saved islands never
  shrink.
- **Final review** by a fresh reviewer found no critical problems. I fixed 3, each with a test that failed first:
  - A segment-counting question could hide a longer straight line.
  - 22–23 giờ was called "tối"; it is now "đêm", as in the textbook.
  - The worked steps said "viết 0" for an empty tens column.
- **Tests at the end:**
  - pytest: 3646 passed.
  - Vitest: 128 passed. `tsc -b` is clean.
  - Playwright (WebKit, iPad 820×1180): 22 passed, including both challenges and the offline launch.
- **Offline download:** the first visit now caches 20.5 MB (4,583 files) instead of 8.4 MB. Use Wi-Fi for the first
  visit after the update.

### Remaining
- Merged into `main` locally at your request; the full suite passed on `main` (pytest 3646, Vitest 128, Playwright
  22). A read-aloud browser test failed twice in full runs: it gave up when a round had no typed blank. Fixed
  in the test. Pushing `main` to GitHub (now 14 commits ahead): needs your OK.
- Deploy semester 1 to https://dao-hoc-tap.netlify.app: done 2026-12-28, together with semester 2.
- Semester 2 (topics 8–14, Bài 37–75) and its papers.
- 8 minor review findings are deferred; they are listed in the rulings file.

### Blockers / needs you
- **Check the new questions:** run `python tools/review_samples.py`, open `data/review/index.html`, and mark lessons.
  All questions are still `draft`. The ones most worth a look: clocks (Bài 29), calendars (Bài 30), and shape
  counting (Bài 27).
- **Decide whether a grown island should start zoomed out** to show all of it. Today it starts close-up, with blocks
  easy to tap, and he pinches out to see the whole island.

### Decisions
- Semester 1 first, then semester 2 (your choice).
- Built without further questions; you review later (your choice).
- Everything else I decided is in the rulings file, with what each costs if it turns out wrong.

## Round 1: Learning Island v1 (topics 1–3)

### Accomplished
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

### How to run
- `cd app && npm install && npm run content`, then `npm run dev` and open the printed address.
- Tests: `python -m pytest tests -q` (content), `cd app && npx vitest run && npx tsc -b && npx playwright test`.
- Deploy and install on the iPad: `docs/deploy.md`. Playtest checklist: `docs/playtest.md`.

### Remaining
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

### Blockers / needs you
- **P1 Voice check:** on his iPad, tap 🔊 on a word problem. Is the Vietnamese voice clear? (The text is always on
  screen, so this only affects read-aloud.)
- **P2 Install:** the app is live at https://dao-hoc-tap.netlify.app (Netlify site `dao-hoc-tap`, deployed
  2026-12-25 from `main` d619d4e, at your request). Open it in Safari on his iPad, wait about a minute, then add it
  to the home screen (`docs/deploy.md` step 3) and set the parent PIN. The live site was checked in iPad-sized
  WebKit: the island loads, a lesson opens with its picture, and the offline worker installs.
- **P3 Playtest:** play a session with him and note what you see in `docs/playtest.md` → `app/src/engine/tuning.ts`.
- **P4 Question review:** run `python tools/review_samples.py`, open `data/review/index.html`, and mark lessons with
  `python tools/review_samples.py mark <lesson> reviewed|needs-fix`. All questions are still marked `draft`.

### Decisions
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
