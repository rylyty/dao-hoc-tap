# Spec: system architecture and tech stack (current state)

Status: snapshot of 2026-12-24. Describes what exists today, not the app still to be designed.

The project has two parts:

1. **Reference.** What we learned about kurio.vn, a Vietnamese maths app for children, by reading its
   shipped web bundle. Nothing was executed against its API and none of its content was copied.
2. **Our content pipeline.** Python tools that turn the grade-2 textbooks (scans in `assets/grade2/`)
   into structured, original learning content: topic outlines, question banks with SVG pictures,
   generated mid-term papers, and a revision road map. There is **no learner-facing app yet**.

---

## 1. Reference: kurio.vn

### 1.1 Tech stack

| Layer | Finding | Confidence |
|---|---|---|
| UI | React 19.3 (`createRoot`) single-page app | seen in bundle |
| Routing | React Router (`createBrowserRouter`), one lazily loaded chunk per screen (`OnboardingScreen`, `GamesHubScreen`, `EloScreen`, `ExamScreen`, …) | seen |
| Build | Vite / Rollup, hashed ES modules with `modulepreload` | seen |
| Language | TypeScript (comments name `core/responsive.ts`, `core/pixel.ts`) | inferred |
| State | Per-feature stores (`yearlyExamDetailStore`, `roadExamDetailStore`), zustand-style `create()` | inferred |
| Data | axios client with token refresh; Firebase Auth + Firestore; REST under `/services/*/v1`; WebSocket for Elo ranking | seen |
| Animation | Rive (`@rive-app/canvas`/`webgl`, wasm) for the mascot, lottie-react, CSS keyframes | seen |
| Maths | KaTeX | seen |
| Other | yup, DOMPurify, marked, clsx, moment, Google Text-to-Speech, Web Audio | seen |
| Hosting | AWS S3 + CloudFront; SPA fallback to `index.html`; static SEO pages | seen (headers) |
| Install | Web manifest, iOS home-screen tags, `viewport-fit=cover` | seen |

### 1.2 Styling

- CSS Modules (`._dialog_ryu93_41`) + clsx; no CSS framework. One CSS file per screen.
- Flutter-style scaling: sizes are `calc(N * var(--d))`, where JS sets `--d` from fixed design frames
  (phone 320×568, tablet 744×1133, desktop by 900 px height, each clamped). No width breakpoints;
  JS also sets `--vh`, `--kb` (keyboard), `--safe-*` (notch). Text floor 12 px / 14 px for reading.
- Palette in JS: purple `#572CD1`, navy text `#0A2A66`, yellow `#F3C00E`, red `#E64934`, green `#65A83D`,
  blue `#1D95F7`, with role names (`correctColor`, …).
- Type: Montserrat (body), Grandstander / Original Surfer (display), Be Vietnam Pro (loader).
- Look: "chunky cartoon": solid unblurred drop shadows, thick outlines, big radii, bouncy motion,
  `prefers-reduced-motion` respected.

### 1.3 Exam and Semester Prep architecture

Detailed diagram: `docs/exam-semester-prep-architecture.html`.

```
Exam tab / contest hubs ─┐                          ┌─ ExamRepository ─────────┐
                         ├─► ExamScreen (shared) ─► store ─┤                          ├─► axios ─► /services/practice/v1
Semester Prep road map ──┘    timer · autosave      └─ RoadMapExamRepository ──┘
```

One attempt:

1. `PUT take-exam/{examId}` → `takeExamId`; saved in localStorage per grade for resume.
2. `GET get-exam-questions/{takeExamId}` → questions + server `deadline` (if past: show solutions).
3. Each answer: `POST submit-exam-answers` with `submit:false` (errors ignored).
4. Countdown to `deadline − 4 s`; at zero auto-submit or time-up dialog; "leave site?" guard.
5. Finish: `submit:true` + `duration` → `GET get-exam-solutions` → score, correct count, ranking.

Semester Prep: road map → exams → problem sets, using `take-road-map-exam/*` and
`take-road-map-problem-set/*` twins of the same calls, plus restart/reset.

Answer encoding: MultipleChoice = index; MultipleResponse = index list; Gapfill = string list;
DragDrop = 0-based positions. Lessons use more interactive types (Sudoku, ColourFill, NumberTrace,
Rive scenes); a Games hub and Elo ranking exist alongside lessons.

### 1.4 Boundaries we keep

- No crawling of Kurio's logged-in API, no copying of its questions, art, mascot or branding.
- Textbook and exam exercises are not transcribed; questions are written fresh and aligned to lessons.

---

## 2. Our content pipeline

### 2.1 Stack

| Concern | Choice |
|---|---|
| Language | Python 3 (stdlib only for builders) |
| PDF reading | PyMuPDF + Pillow, used once to render scanned textbook pages for reading; textbooks have no text layer (PDF page = printed page + 1) |
| Pictures | Hand-written SVG generator (`tools/svgkit.py`), accessible `<title>`/`<desc>` |
| Data format | JSON, UTF-8, `schema_version: 1` |
| Tests | pytest (7484 tests) |
| Review | Static HTML preview pages, checked in headless Chrome |

### 2.2 Layout

```
assets/grade2/            source PDFs (textbooks, practice papers) – input only
tools/
  content_common.py       paths, JSON io, shared checks, finish() writes only when valid
  build_topics*.py        topic.json for math / vietnamese / english
  question_kit.py         calc(), distractors, question() record builder, image writer
  svgkit.py               figures: ten-frame make-ten, take-away, bar model, operation chain,
                          place value, number line, column arithmetic, term labels, balance scale, bottles
  build_questions_cd02.py question bank for Toán 2 topic 2
  build_papers_mid1.py    mid-term-1 paper generator (template of 11 slots, seeded)
  build_papers.py         later Big Challenge papers, one template per set: end1 (Bài 1–36), mid2 (Bài 37–54),
                          end2 (Bài 1–75); 12 slots drawn from the lesson generators, seeded
  svg_time.py, svg_shapes.py  figures for topics 5–6: clocks, month calendars, points/lines, polylines,
                          shape rows, strips/fans to count, cut pieces, ruler
  svg_groups.py, svg_place.py, svg_solids.py, svg_money.py, svg_data.py, svg_length.py  figures for topics
                          8–13: equal groups and sharing, hundreds/tens/ones blocks, number lines, solids and
                          everyday objects, money notes, scattered shapes, tally tables, picture charts, a ball
                          bag, a ruler in cm/dm/m
  number_words.py         Vietnamese words for 0–1000 ("ba trăm linh năm")
  build_roadmap_mid1.py   Semester Prep road map for mid-term 1
  validate_content.py     cross-file validator (exit 1 on any problem), incl. the app content package
  generators/             one question generator per lesson (3 levels each), registered in GENERATORS
  build_content_package.py  app content package: manifest + pools + images, then the world file
  build_world.py, world_themes.py  the big world (`app/public/content/world.json`): 15 themed areas
  preview_questions.py    HTML review page for a bank or a paper
data/grade2/<subject>/
  topic.json              topics → lessons → skills
  questions/<topic>.json  question banks
  exams/mid1/, exams/end1/, exams/mid2/, exams/end2/  template.json + de-NN.json papers
  roadmaps/mid1.json      road map
  img/                    <question-id>-{prompt,solution}.svg
tests/test_content_tools.py
tests/test_world.py, tests/fixtures/world_terrain.json   world builder; frozen terrain snapshot
```

Rebuild order and file formats: `data/README.md`.

### 2.3 Data model

```
Subject (topic.json)
 ├─ skills[]                 id, name
 └─ topics[]                 id, number, title, semester
     └─ lessons[]            id (g2-math-b05), number, title, kind (new|practice|review|hands-on),
                             page, pdf_page, skills[]

Question                     id, type, grade, lesson, skills[], difficulty (1 know · 2 understand · 3 apply),
                             prompt{text, images[]}, choices?, answer, solution{text, steps[], images[]},
                             source{kind: original}, status (draft|reviewed|published)
   answer:  multiple_choice → index · multiple_response → sorted indexes · gapfill → strings, one per "[ ]"

Exam paper (de-NN.json)      id, title, duration_min, total_points, seed, scope.lessons[],
                             sections[{kind: mcq|written, questions[Question + format + points]}]

Road map (mid1.json)         stages[] (one per topic, unlock.after chain)
                               └─ problem_sets[] (one per lesson, target 6, question ids)
                               └─ stage_test {size, draw_from[], ready}
                             mock_exam {papers[], unlock}, gaps[]
```

Images are SVG files referenced by `src` relative to `image_root`, with `alt`, `width`, `height`.

### 2.4 Current content

| Subject | Outline | Questions |
|---|---|---|
| Toán 2 (Kết nối tri thức) | 14 topics, 75 lessons, 47 skills | 14 in topic 2 bank; 3 generated mid-term papers × 11 |
| Tiếng Việt 2 (Kết nối tri thức) | 9 themes + 4 review weeks, 62 lessons, 26 skills | none |
| Tiếng Anh 2 (Global Success) | 16 units in 4 blocks, 48 skills | none |

Road map mid1: 3 stages, 14 practice questions placed, 94 still to write. All content is `draft`.

### 2.4b App content package (Learning Island)

`python tools/build_content_package.py` writes `app/public/content/grade2/math/` (generated, git-ignored):

- `manifest.json`: `content_version` (hash of all pools), `starter_blocks`, `block_types[]`, `skills[]` each with
  its `creature {id, name, color}`, `topics[]` (with the `block_type` mastering it unlocks) → `lessons[]` with
  `pools {"1","2","3"}`, `generator_version`, `status`, and `missing_lessons` (in scope, no generator yet).
- `pools/<bNN>-L<level>.json`: up to 50 questions with distinct prompts, ids `g2m-<bNN>-L<level>-<nnn>`,
  `difficulty` = level, seeded by lesson + level + generator version (reproducible).
- `img/`: question and solution SVGs. Scope: all of Toán 2, lessons Bài 1–75 (`APP_LAST_LESSON`, separate
  from each paper set's scope). Each topic unlocks its own block: stone, glass, brick, sand, leaf, snow, flower,
  amethyst, water, coral, moss, marble, coal, crystal (gold is the rare block). Each of the 47 skills has its own
  original animal friend.
- Generators written: topic 1 (Bài 1–6, `generators/cd01.py`; Bài 6 mixes Bài 1–5), topic 2 (Bài 7–14,
  `generators/cd02.py`; Bài 10 and 14 mix the lessons before them). Additions/subtractions in Bài 7, 8, 11, 12
  always cross 10; numbers stay ≤ 20. Topic 3 (Bài 15–18, `generators/cd03.py`): kg and l, with balance-scale
  and 1-litre-bottle pictures at level 1. Topic 4 (Bài 19–24, `generators/cd04.py`): adding with carrying and
  subtracting with borrowing to 100; every fact really carries or borrows, level 1 shows the column sum with a
  dashed blank, missing-number questions only from Bài 23 (they need borrowing). Topic 5 (Bài 25–28, `cd05.py`):
  points, segments, lines and curves, polylines and their length, quadrilaterals, counting shapes, folding and
  cutting, measuring with a ruler; "draw" skills become picture questions. Topic 6 (Bài 29–32, `cd06.py`): clocks
  at :00/:15/:30/:45, times of day, real month calendars (years 2025–2027 only in pictures), weekdays.
  Topic 7 (Bài 33–36, `cd07.py`): review lessons drawing from at least three of the lessons they review.
  Topic 8 (Bài 37–45, `cd08.py`): multiplication and division with the tables of 2 and 5 only (numbers ≤ 50);
  2 × 3 is "2 được lấy 3 lần" = 2 + 2 + 2, division uses ":" and never divides by 1. Topic 9 (Bài 46–47,
  `cd09.py`): cylinders and spheres among cubes and boxes, and everyday objects of those shapes. Topic 10
  (Bài 48–54, `cd10.py`): numbers to 1000, place value, round tens and hundreds, reading numbers in words
  (numbers whose last two digits are 24…94 are not asked in words: "tư" and "bốn" are both read), expanded form,
  comparing and ordering. Topic 11 (Bài 55–58, `cd11.py`): dm, m, km and Vietnamese money (plain original note
  cards of 100, 200, 500, 1000 đồng); the hands-on Bài 57 becomes reading a ruler, choosing a unit and comparing
  lengths. Topic 12 (Bài 59–63, `cd12.py`): column addition and subtraction to 1000; Bài 59/61 never carry,
  Bài 60/62 carry or borrow in exactly one column; steps follow the textbook ("viết 3, nhớ 1", "hạ 7"); round
  hundreds are done in the head. Topic 13 (Bài 64–67, `cd13.py`): counting from scattered shapes, tally tables
  and picture charts; "chắc chắn / có thể / không thể" as multiple choice about drawing one ball from a bag.
  Topic 14 (Bài 68–75, `cd14.py`): year-end review lessons built with topic 7's `review`. Numbers in questions
  stay ≤ 100 up to Bài 47 and ≤ 1000 from Bài 48; a typed answer never passes 999 (1000 appears only as a
  choice). All 75 lessons in scope have generators (tested). A spec may name its picture in `variant`, so the same words
  over different pictures ("how many quadrilaterals?") stay separate questions.
- Two questions count as the same when type, prompt and the set of choices match.
- Review: `data/review.json` maps `<lesson>@<generator version>` → `{status: reviewed|needs-fix|draft, note}`;
  the package copies the status into each lesson and pool (unknown status = build error). A new generator
  version starts as draft. `tools/review_samples.py` writes `data/review/` sample pages (10 per pool) and
  records verdicts (`mark`). The app plays every status; the parent screen shows which are unreviewed.

### 2.4c World file (`app/public/content/world.json`, about 24 KB)

Design: `docs/superpowers/specs/2026-12-28-big-world-design.md`. Plan: `docs/superpowers/plans/2026-12-28-big-world.md`.
Written by `tools/build_world.py` (also at the end of `build_content_package.py`), deterministic, compact JSON,
`schema_version: 1`:
- `bounds` {min_x −32, min_z −32, size_x 64, size_z 64}; the app reads the bounds from the file.
- `areas`: 15 areas, ids `start` or `<subject>/<topic>` (room for Tiếng Việt and Tiếng Anh later), each with a
  Vietnamese name and ground/side colours. Start = "Rừng xanh" [−20, 20)²; the 14 maths topics are wedges around it,
  clockwise from north in topic order (Đồi đá, Hồ trong, Hẻm núi đất đỏ, Sa mạc, Rừng rậm, Đồi tuyết, Đồng hoa,
  Rừng thạch anh, Sông thác, Bãi san hô, Đầm rêu, Phế tích cẩm thạch, Núi lửa, Đỉnh pha lê), so every area touches
  the start forest and the one before it.
- `area_rows` (base-36 area index per cell, "." = no cell) and `height_rows` ("0"–"3", "w" = water, surface 0).
  Ground fills y = −1 … h−1; his blocks start at y = h. A lake in Hồ trong, a river in Sông thác.
- `scenery_types` (27 cube types with colours) and `scenery` {type: ["x,y,z"]}: trees, rocks, cacti, coral,
  crystals, columns and more (about 1,200 cubes). Every cube stands on the ground or on other scenery; none in
  water except lily pads.
- Guarantees (tests/test_world.py): the old island square [−16, 16)² is flat, dry start forest with only flowers,
  bushes and mushrooms, and the home patch [−4, 4)² is empty; every area has 3 flat empty 6×6 build patches; the
  outer edge stays low and dry so later areas can join on.
- **Frozen terrain:** areas, heights and water must never change once shipped, because his saved blocks sit on
  them; `tests/fixtures/world_terrain.json` holds them and a test fails on any change. Only scenery may change.

### 2.5 Guarantees

- Answers and distractors are computed from the numbers, never typed.
- Builders validate before writing; nothing invalid reaches `data/`.
- Validator checks: unique ids; lesson/skill references; skills taught in the question's lesson;
  answer shape per type; SVG well-formed, inside the image root, size and alt present; papers add up
  and stay in scope; road-map questions belong to their lesson; unlock chain and stage-test sources resolve.
- Papers are reproducible from their seed; different seeds give different papers.

### 2.6 Known limitations

- Figure arguments and worked steps repeat the question's numbers as separate literals in the topic-2 bank.
- Skill tags for Tiếng Việt come from keyword rules over lesson titles.
- Semester split for Tiếng Anh (after Unit 8) and the paper scopes (mid-term 1: Bài 1–18, end of semester 1:
  Bài 1–36, mid-term 2: Bài 37–54, end of year: Bài 1–75) are assumptions.

---

## 3. Learning Island app (`app/`)

Design: `docs/superpowers/specs/2026-12-24-island-learning-app-design.md`. Plan: `docs/superpowers/plans/2026-12-24-learning-island.md`.

### 3.1 Stack
Vite 8 + React 19 + TypeScript (strict), three / @react-three/fiber / drei, zustand, idb, vite-plugin-pwa;
tests: Vitest (unit), Playwright (e2e). Scripts: `npm run content | dev | build | test | test:e2e | typecheck`.

### 3.2 Game rules (pure modules in `app/src/engine/`)
- `tuning.ts`: every tunable number (spec defaults).
- `mastery.ts`: `LessonProgress {level, recent, wrongStreak, stepBackLeft, mastered}`; `recordAnswer(p, correct)` →
  `{progress, event: none|level-up|step-back|mastered}`; `currentPlayLevel(p)` → `{level, hint}`.
  Pass = 4 of the last 5 correct (4 in a row passes at once); 2 wrong in a row → 3 questions one level lower with
  the picture hint (they don't count toward passing; recent answers are cleared); level 3 pass → mastered (sticky,
  announced once).
- `rewards.ts`: `rewardFor({correct, hint, replay, event, lessonId, manifest, progress})` → `{blocks, stars, badges,
  creatures, landPatches, unlockedBlocks, mascotStage?}`. Correct = 2 blocks of the newest unlocked type (1 with
  hint, 0 when wrong); level pass +10 blocks spread over unlocked types + 1 star; lesson mastered → `badge-<lesson>`;
  a skill's creature when every lesson teaching that skill is mastered; topic mastered → `badge-<topic>`, land
  patch, the topic's block type + 20 blocks of it, mascot stage = topics mastered; replay of a mastered lesson
  halves rewards (min 1). Unlocked block types = starter blocks + one per mastered topic.
- `unlock.ts`: first lesson/topic always open; next lesson opens at level 2 of the previous one in its topic; next
  topic opens when the previous topic is fully mastered; `nextLesson` = first open, unmastered lesson.
- `picker.ts`: `pickQuestion(pool, seen, reported, rng)` never serves a reported question, avoids the last 10
  served, else the least recently seen; null when nothing is left. `pickWarmups` = 2 level-2 questions from mastered
  lessons (distinct when possible).
- `dailyLimit.ts`: minutes per local date; `limitState(usage, limit|null, extraToday, now)` → ok | warn (≤ 5 min
  left) | over.
- `app/src/store/`: `schema.ts` (`SaveState` v1: profile, progress, mistakes, review, seen, inventory, stars,
  badges, creatures, landPatches, island voxels, clearedScenery, areasShown,
  settings {dailyLimitMin, pinHash, pinSalt, readAloud, sound},
  usage, extraMinutes, reported, challenges, lessonVersions; `migrate` never throws: unreadable record → fresh
  state + `recoveredFromError`, missing or malformed fields → defaults (an old save without `areasShown` counts its
  open areas as already shown, so openings never replay; bad progress entries, non-number counts,
  non-string ids are dropped), question ids of lessons no longer in the content dropped, and a lesson whose
  generator version changed loses its seen/mistake/reported ids, since ids are reused across versions); `db.ts`
  (IndexedDB `learning-island/state/save`; `loadSave` keeps an unreadable record under `unreadable-<time>` before
  the fresh state replaces it; `requestPersistence` once); `game.ts` (zustand vanilla store: `answer` applies
  mastery + rewards + mistakes + seen and saves before resolving; warm-ups never change progress, a wrong one marks
  the lesson for review, and warm-ups draw from review lessons first; a correct answer in a mastered lesson
  clears its review mark; `tick` counts a minute; `commit` saves any change).
- `app/src/lesson/` (screens): `LessonPlayer` runs a session = warm-ups (2, from mastered lessons, first visit
  of the session only) then rounds of 5 lesson questions; after each round "Học tiếp" or "Đi xây đảo". Gap-fill
  blanks `[ ]` render inline: digit blanks are inputs fed by an on-screen `NumberPad` (iPad keyboard suppressed,
  digits only, ≤ 3), sign blanks take `SignButtons` (>, <, =); multiple choice = `ChoiceInput`. Answers are
  checked by `answer.ts` (`checkAnswer`, leading zeros/spaces ignored). Wrong → worked steps + solution picture,
  then always a new question (no retry). "Kiểm tra" ignores a second tap while the answer is saved. Every
  level-1 question has a prompt picture that hides the answer (rods without counts, "?" on the number line, a
  blank result box, the asked term circled); the step-back hint is that picture. The solution picture appears only
  after answering. `speech.ts` reads the prompt in vi-VN (rate 0.85, device voice
  preferred; signs, blanks, ×, − and a dividing ":" read as words), automatically when `settings.readAloud`, and via the 🔊 button.
- Look: sky gradient, white cloud card, chunky "block" buttons that press down (Baloo 2, self-hosted via
  @fontsource, Vietnamese subset); round progress = 5 block slots (green = right, honey = tried).
- Voice check on his iPad (list `vi` voices, read two word problems): **pending — needs the parent's iPad**.
- `app/src/world/`: `world.ts` loads and checks `content/world.json` (`parseWorld` throws a readable error) and
  answers `areaAt`, `groundHeight`, `isWater`, `openAreaIds` (start + the area of every mastered topic),
  `areaCells`, `areaCentre`, `areaOpenedText` ("Mở vùng …!"); the app loads it at boot next to the manifest.
  `friends.ts`: a found friend lives in the area of the first topic that teaches its skill once that area is open
  (else the start forest), on a dry cell picked from its id, on top of whatever stands there.
- `app/src/island/`: `voxel.ts` (pure) builds against the world and its open areas: blocks `"x,y,z"` → type;
  `place` refuses with no blocks in hand, outside the world or below its ground, in an area still under clouds
  ("locked"), at 12 or more above the ground, or on a taken cell (a block or visible scenery) — inventory
  unchanged. Placing on water (a bridge, y 0) and on top of scenery is allowed. `remove` gives a block back, or
  clears one scenery cube (gives nothing; remembered in `clearedScenery`); ground and water can't be removed.
  `undo` reverses the last action — place, remove or clear — (up to 1000 actions, any block type). The history
  lives in the game store (`islandHistory`, written by `build(next, history)`), so it survives visits to other
  pages and lessons while the app is open; it is not saved, and is dropped when the whole island is replaced
  (parent reset, backup restore, a new start). `visibleScenery` = scenery minus cleared cubes minus cubes his
  older blocks sit in; `settleClearings` (applied when the store starts with the world) counts scenery inside his
  blocks as cleared and drops clearings of scenery the world no longer has, so taking a block back never makes a
  flower reappear. `controls.ts`: tap (< 500 ms, ≤ 12 px) = place beside the tapped face, hold 500 ms on a
  block or scenery = remove/clear (on the ground it still places), movement = drag; one finger (or the mouse)
  slides the view, two fingers spin/zoom; `clampTarget` keeps the view over the world and `minZoomFor` lets the
  whole 64×64 world fit an 820 px portrait screen (about 9 px per block). `WorldGround` draws ground columns in
  each area's colours, shimmering water, bedrock, and a drifting cloud bank over every locked area (a tap on a
  cloud is caught by it and answered with the locked message, so it never builds on ground hidden behind it). `IslandScene`: orthographic
  isometric camera with a fixed tilt, starting at 40 px per block over the home patch; scenery and blocks as
  instanced boxes; each scenery cube has a look (`island/sceneryLook.ts`) so only tree parts and other tall
  scenery look like whole blocks: flowers and other low scenery are half-size cubes, a bush is a clump of five small
  cubes, a lone rock is two flat pebbles, and rocks stacked into a boulder are uneven overlapping boxes. A tap
  finds its cell from the box it hit (not the hit point), so small parts tap like blocks; `data-target` on `.island-canvas` reports where the
  camera looks. When Netlify's corner badge (`#nl-badge-frame`, free plan, 64 px tall) is on the page, the hotbar
  is lifted above it so it never covers "Hoàn tác". `IslandView`: hotbar, "Hoàn tác", refusal messages ("Vùng này còn mây phủ…" for locked); an area
  opened since his last visit is shown once — a "Mở vùng …!" banner, its clouds fade and the camera glides there
  (1.5 s) — then recorded in `areasShown`. The answer feedback adds the same line when a topic is mastered.
  Every change is saved at once.
- `app/src/home/`: home = the island with Mây (original round cloud mascot; sprout at stage 1, scarf at 2,
  flower crown at 3) and a speech bubble from `mascotLine` (unreadable save → "ask a parent to restore", no
  blocks left → suggests a lesson and the Học button bobs, a missed warm-up → review that lesson, else a greeting;
  tapping Mây reads it aloud); nav to `TopicMap` (stepping stones per lesson: locked 🔒 / new / learning ●●○ /
  mastered ★; tapping an open one plays it), `CollectionBook` (one friend per skill, silhouettes until found) and
  `TrophyHall` (topic big badge + lesson badges, outlines until earned); stars count. `Toasts` announce new badges
  and creatures on any screen. Found creatures hop in their home area (see `app/src/world/`). Mây also appears in answer feedback (happy / kind).
- `app/src/parent/` + daily limit: "Bố mẹ" (home and goodbye) opens `ParentGate`: first visit creates a 4-digit
  PIN (typed twice), stored only as salted SHA-256 (SubtleCrypto, 16-byte random salt); a wrong PIN is refused;
  "Quên mã PIN?" explains and erases all data only after an adult check (a × b with both factors 6–9, typed
  on the keyboard) and "Xoá toàn bộ dữ liệu". `ParentScreen`: daily limit (off /
  15–60 min) and "+10 phút hôm nay"; every lesson's state with its wrong questions (prompt + worked steps) and
  "Báo câu này sai" (reported questions never appear again); minutes for the last 14 days; bonus blocks of any
  unlocked type; "Đảo của con" shows how many blocks are on the island and "Dọn sạch đảo" (confirmed with "Đúng,
  dọn sạch") empties it, every block going back into his hotbar (learning, cleared scenery and the rest unchanged;
  the undo list is dropped); backup to a JSON file (`dao-hoc-tap-YYYY-MM-DD.json`) and restore (validated, replaces all but
  keeps the PIN in use now); change PIN. The app counts a minute every 60 s while a child screen is visible (not
  the parent area, not the goodbye screen); at ≤ 5 min left a banner warns; at the limit the
  question on screen is finished, then `Goodbye` (Mây: "Hẹn con ngày mai nhé!") stays until the next local day or
  extra minutes.
- `app/src/challenge/` (Big Challenge): one set per exam, listed in `manifest.challenges`
  (`{id, title, gate_topics, badge}`): "Thử thách giữa kì 1" (`mid1`, opens when topics 1–3 are mastered,
  `badge-mid1`), "Thử thách cuối kì 1" (`end1`, topics 1–7, `badge-end1`), "Thử thách giữa kì 2" (`mid2`,
  topics 1–10, `badge-mid2`) and "Thử thách cuối năm" (`end2`, topics 1–14, `badge-end2`). The content package copies
  `exams/<set>/de-*.json` to `papers/` (mid-term papers keep `papers/de-NN.json`; others are
  `papers/<set>-de-NN.json`; image root "", SVGs into `img/`) and lists them in `manifest.papers` with
  `total_points` and `set`. A package without `challenges` is read as one mid-term set. The map shows one stone
  per set, disabled ("Giỏi hết Chủ đề 1, 2, 3 để mở." / "Giỏi hết Chủ đề 1 đến 7 để mở.") until its topics are
  mastered. It offers an untried paper of that set, else the one with the lowest best score. Questions go one at a time with numbered
  dots to jump between them; no time limit, only elapsed time is shown. Choices score all-or-nothing; a gap-fill
  question's points are shared equally among its blanks. Handing in with untouched questions asks first ("Làm
  tiếp" jumps to the first one). The result shows the score out of 10 (decimal comma), the time, and each
  question's points with its worked steps when points were lost. ≥ 8 points the first time in a set → that set's badge (on
  the trophy shelf under the set's title) and 1 rare gold block; the best score per paper is saved (`challenges`). A
  daily limit reached mid-paper lets him hand it in first.
- Offline install (`vite.config.ts`, vite-plugin-pwa): the service worker precaches the app and the whole
  content package (8,644 files, 41 MB with all 75 lessons, plus `content/world.json`) on the first visit; afterwards it opens with no network.
  Installing takes minutes (headless WebKit caches about 35 files a second from a local server), and the app
  works online meanwhile. Web app
  manifest "Đảo Học Tập" (standalone, original Mây-and-island icon 180/192/512 px, apple-touch-icon). Updates
  install in the background and apply on the next launch; the IndexedDB save is untouched. `BASE_PATH` sets the
  base for sub-folder hosting. Deploy and install steps: `docs/deploy.md`; playtest checklist: `docs/playtest.md`.
- `app/src/content/manifest.ts`: package types (JSON keys kept snake_case), `parseManifest`/`parsePool` shape checks,
  `loadManifest`/`loadPool` from `CONTENT_BASE`.

## 4. What does not exist yet

- Other grades and subjects.
- More than one learner profile per iPad; any sync between devices (backup files are the only transfer).
- Blueprints, sound effects and the spaced-review schedule beyond warm-ups (planned for a later version).
- Installing on his iPad is a parent step (`docs/deploy.md`). https://dao-hoc-tap.netlify.app serves all
  14 topics and 4 challenge sets since 2026-12-28, and the big world since deploy 6b322461 the same day.
