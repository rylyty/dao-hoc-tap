# Design: learning island app (grade 2 maths first)

Date: 2026-12-24 · Status: draft for approval · Current system: `spec.md`

## 1. Intent

A parent wants to teach their son (7, grade 2, Vietnamese curriculum) at home, and later other grades.
The boy loves games during lessons and exercises; he plays Minecraft and Roblox and loves **collecting
and building**, and loves having a **mascot** and **badges** for what he achieves.

So: an app where learning earns him blocks and collectibles, and he builds his own floating island with
them. The island grows as he masters the textbook, so it shows his progress to him and to his parent.

Success: he asks to play it; he masters grade-2 maths lesson by lesson; his parent can see where he is
and set how long he plays.

## 2. Goals, non-goals, anti-goals

Goals
- Learning comes first in the loop and is the only source of building material.
- Difficulty rises in small steps; he never gets stuck or bored for long.
- Achievements are visible: badges, collected creatures, a growing island, a mascot that grows.
- The parent controls daily time and sees progress.
- Works on his iPad, offline, saved on the device.
- Built so other subjects (Tiếng Việt, Tiếng Anh) and grades plug in later without redesign.

Non-goals (v1)
- Accounts, sync, multiple children, multiplayer, chat, ads, payments.
- Blueprint builds that are themselves maths tasks (planned for later, see §10).
- Tiếng Việt and Tiếng Anh content.
- Kurio-style exams with server deadlines and rankings.

Anti-goals (failure even if it works)
- He learns to tap fast for loot: rewards must follow correct, thoughtful answers, not volume.
- Learning feels like a toll he resents before the "real" game.
- Endless play: the app must end the day cleanly at the parent's limit.
- A copy of Minecraft, Roblox or Kurio: no names, art, characters, sounds or look taken from them.
- Shaming: no lost blocks, lives or red crosses for wrong answers.

## 3. Constraints

- Device: his **iPad (11th generation, A16 chip)**, Safari / home-screen web app, touch only. Recent and
  capable: a generous island size is fine; still use instanced meshes. Must also run in desktop browsers
  for development.
- Language: Vietnamese UI and content; read-aloud in Vietnamese.
- Content source: the existing Python pipeline (`tools/`, `data/`); all content original and `draft`
  until the parent (or a teacher) reviews it.
- No backend in v1; static hosting over HTTPS (required for install and offline).
- A 7-year-old must use it without reading long instructions.

## 4. Approaches considered

| | Approach | Trade-off | Verdict |
|---|---|---|---|
| 1 | Web app (React + TypeScript + Vite), island rendered in **Three.js with an orthographic isometric camera**, installable PWA | Real 3D cubes: face picking, stacking, rotate and zoom come from the engine; questions, SVG figures and read-aloud are normal web UI; ~150 KB extra for Three.js | **Chosen** (builder's call, parent handed over the how) |
| 2 | Same web app, island drawn as 2D isometric sprites (e.g. PixiJS) | Lighter and crisp, but face picking, stacking order and rotation are custom maths; each block needs art from four sides | Rejected |
| 3 | Game engine (Godot/Unity) exported to web | Strong tooling, but 30–40 MB download, slow start in iPad Safari, awkward to mix with Vietnamese text, SVG figures and speech | Rejected |

World view was chosen by the parent from three mockups: side view, **floating island (isometric)**,
walk-around 3D. He picked the floating island.

Questions: generated ahead of time by the Python pipeline into a reviewed pool per lesson and level,
shipped as static files. Rejected: porting the generators to TypeScript to generate live (two sources of
truth, bypasses the validator and review).

## 5. The experience

### 5.1 The island
- Starts as a few grass tiles, the mascot and a small starter pile of blocks.
- Each **topic** mastered adds a new patch of land and unlocks a new **block type** (e.g. glass, brick).
- Each **skill** mastered gives a **creature** that moves onto the island and wanders. The collection book
  lists every creature as a silhouette until earned, so the textbook outline is his collection list.
- A **trophy hall** on the island shows his badges.
- Controls: tap a tile or block face to place the selected block; press-and-hold a block to remove it
  (block returns to his inventory); two fingers to rotate and zoom. Undo for the last few actions.
- Building is free play: no goals, no scoring.

### 5.2 Learning
- Entry: the **Học ▶** button, or tapping the mascot. It opens the next lesson on his path; he can also
  pick any unlocked lesson from a map of the topics.
- Order follows the textbook (Toán 2, Kết nối tri thức): topics in order, lessons in order within a topic.
  The next lesson unlocks when the current one reaches level 2; the next topic unlocks when every lesson
  in the current topic is mastered.
- Each lesson has **3 levels**, matching question `difficulty`:
  1. small numbers, pictures do most of the work;
  2. no pictures, bigger numbers;
  3. word problems and two-step problems.
- Level rules (defaults, tunable):
  - passes when **4 of the last 5** answers are correct on the first try;
  - **2 wrong in a row** steps back to the easier level for a few questions, with the picture hint on;
  - a lesson is **mastered** when level 3 passes.
- A round is 5 questions; after each round he can keep going or go build.
- Wrong answer: gentle mascot reaction, then the worked steps and solution picture, then a similar
  fresh question. No second try at the same question (retries on 4-choice questions reward guessing).
  No penalties. *(builder's call)*
- **Hint** means the picture support of the easier level: it is on automatically during a step-back
  (after 2 wrong in a row), and level 1 questions always have it. *(builder's call)*
- Read-aloud: tapping the mascot or a speaker icon reads the question in Vietnamese.
- Answer input on iPad: big tap targets for choices; a number pad for gap-fill numbers; three buttons
  for `>`, `<`, `=`.
- Review: each session starts with 2 warm-up questions from mastered lessons (spaced review); a wrong
  warm-up marks that lesson for more review but never un-masters it.

### 5.3 Rewards and economy (defaults, tunable)
- Correct: 2 blocks of a block type unlocked so far (mostly the newest); correct during a step-back
  (hint on): 1 block. Wrong: 0, nothing taken away. Every question is answered once, so "first try" is
  simply "correct".
- Level passed: bonus of 10 blocks and a star; lesson mastered: a badge; skill mastered: its creature;
  topic mastered: a big badge, new land and a new block type; the mascot grows a stage.
- Re-playing mastered lessons gives half rewards, so new learning pays most.
- Mid-term practice papers (`exams/mid1/de-NN.json`) appear as a **Big Challenge** once topics 1–3 are
  mastered: a timed-but-forgiving paper whose score earns a special badge and a rare block.
- Blocks run out: when his inventory is empty the mascot suggests a lesson.

### 5.4 The mascot
- An original character (no borrowed designs): a small round creature, the app's guide.
- Cheers right answers, comforts wrong ones, reads questions aloud, warns before the daily limit.
- Grows or changes look at each topic mastered (a collectible in itself).

### 5.5 Ending the day
- The parent sets a **daily limit** (minutes, or off). It counts all time in the app, learning and building.
- 5 minutes before: mascot warning. At the limit: he finishes the current question, the island saves,
  the mascot says goodbye until tomorrow, and the app stays on the goodbye screen until the next day
  (or until the parent grants extra time).

### 5.6 Parent screen
- Behind a 4-digit PIN, set on first launch and changeable from the parent screen. A forgotten PIN
  can only be cleared by erasing all data, after a clear warning.
- Daily limit; grant extra minutes today.
- Progress: every lesson's state (locked, not started, learning L1/L2/L3, mastered), mistakes per lesson
  with the question and worked steps, minutes per day for the last 14 days.
- Give bonus blocks (rewarding effort away from the app).
- Back up progress to a file and restore it (guards against iPad storage loss).

## 6. Content

- v1 scope: **Toán 2 topics 1–3 (Bài 1–18)**, the mid-term-1 scope already modelled in the road map,
  followed by topics 4–14 in later releases.
- *(Parent's answer)* He is around topic 6 at school, but an exam is coming, so starting at topic 1 as
  revision is right. No placement test or parent unlock in v1; the strict order stands.
- For each lesson: one generator in the Python pipeline producing a pool of about **50 questions per
  level**, each with worked steps and, at level 1, a picture. Generators reuse `question_kit` and
  `svgkit` like `build_papers_mid1.py`. Fresh pools can be regenerated with new seeds.
- The pipeline writes an app content package:
  `content/grade2/math/manifest.json` (topics, lessons, skills, block type and creature per topic/skill,
  pool file per lesson and level, content version) plus the question JSON and SVG files.
- `validate_content.py` gains checks for the package (every lesson has pools at all 3 levels, every
  creature/badge reference resolves, pools are non-empty).
- Review *(builder's call)*: the parent reviews **each generator by sampling**, not 2,700 questions one
  by one: the pipeline writes a preview page per lesson and level with ~10 sample questions, and a
  review ledger `data/review.json` (generator id + generator version → reviewed / needs-fix, with notes)
  that survives rebuilds. A pool's status in the package comes from the ledger. The app plays drafts in v1.
- In the app, a **"report this question"** button (parent screen, on each mistake) hides that question on
  the device and lists it for the parent to pass back; the question id identifies it in the pipeline.
- Answer formats as in `spec.md` §2.3 (index, sorted indexes, strings per blank).

## 7. Architecture

```
Python pipeline (tools/) ──► content package (static JSON + SVG) ──┐
                                                                    ▼
iPad (home-screen PWA) ─ React UI ─┬─ Island view (Three.js, orthographic camera)
                                   ├─ Lesson player (question, figures, input, feedback, read-aloud)
                                   ├─ Collection book · trophy hall · topic map
                                   └─ Parent screen (PIN)
                     game state store ──► IndexedDB (profile, progress, inventory, island, usage)
                     service worker   ──► offline cache of app + content package
```

- Stack: React + TypeScript + Vite; Three.js (directly or via react-three-fiber: builder's call);
  a small state store; IndexedDB; service worker and web manifest; Web Speech API (`vi-VN`).
- Pure, unit-tested modules with no UI: mastery engine (§5.2 rules), reward rules (§5.3),
  daily-limit clock (§5.5), question picker (pool, avoid recent repeats, warm-ups).
- Island: voxel grid map `{x,y,z} → blockType`, bounded by unlocked land; rendered with instanced
  meshes; saved after every change.
- Hosting: any static HTTPS host; content updates ship by re-deploying the package (versioned).

### 7.1 Saved state (per device, single child in v1)
- Profile: name, created date, mascot stage.
- Progress per lesson: current level, recent answers (for 4-of-5 and 2-in-a-row), state, mistakes.
- Inventory: count per block type; unlocked block types; creatures; badges; stars.
- Island: voxel map, unlocked land patches, creature positions (cosmetic).
- Settings: daily limit, PIN hash, read-aloud on/off, sound on/off.
- Usage: minutes per day.
- Schema versioned, with migrations, so later subjects and grades add fields without losing progress.

## 8. Quality

- Unit tests for the mastery engine, rewards, limit clock and picker; content validated by the pipeline.
- iPad testing on his actual device: tap accuracy on blocks, rotate/zoom, read-aloud voice, offline start,
  storage after closing.
- Accessibility: big targets (≥ 44 pt), no time pressure in lessons, reduced-motion respected.
- Playtest with him early (island + one lesson) before building the rest.

## 9. Risks

- iPad Safari can clear website storage: install to home screen, request persistent storage, offer
  backup/restore in the parent screen.
- Vietnamese voice may be missing or poor on his iPad: **check it in the first spike** *(builder's call;
  his reading level was not stated)*. If it is poor, pre-recorded audio generated per question by the
  pipeline moves into v1.
- WebGL memory on older iPads: cap island size and use instanced meshes.
- Reward balance: defaults are guesses; tune after watching him play.

## 10. Later (not v1)

- Blueprint builds: special structures that need maths to complete (towers of tens and ones, measured
  bridges), unlocked by mastery.
- Tiếng Việt and Tiếng Anh content packs on the same island (new land and creatures per subject).
- Other grades; accounts and sync for more children and devices.

## 11. Left to the builder

- Exact art, palette, block and creature designs (original, cartoon, chunky; not Minecraft-like textures).
- react-three-fiber or plain Three.js; state library; folder structure.
- Animation and sound design.
- Exact numbers for rewards and pool sizes within the rules above.
