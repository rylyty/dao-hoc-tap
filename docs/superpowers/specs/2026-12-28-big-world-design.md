# Big world: the island becomes a world of 15 areas

Status: for the parent's approval · 2026-12-28 · Replaces the island design in
`2026-12-24-island-learning-app-design.md` (section "Island") where they differ.

## Why

His son (7, loves Minecraft-style building and collecting) says the island is small and not interesting.
Today a new island is an 8×8 square of grass on a rock that grows by one ring per mastered topic
(up to 32×32). Nothing is on it except the blocks he places and his animal friends. Early in the year,
where he is now, it is tiny and empty.

The parent wants it bigger and more attractive, "like a forest or a planet with other things".

## What the parent decided

1. **A big world where new areas open as he masters topics.** Opening an area replaces the old reward of
   growing the land by a ring.
2. **One big land (shape A)**, not a round planet and not separate islands. It is a single wide map split
   into themed areas, and he slides around it with one finger.
3. **Scenery can be cleared but gives nothing.** Trees, rocks and flowers can be taken away to make room.
   Clearing gives no blocks, so lessons stay the only way to earn blocks.
4. **The world comes from a file made by the content tools** (Python, like the questions), not generated in the
   app. It is the same world on every device and after every update, and it can be tested before it ships.
5. **Room for Tiếng Việt and Tiếng Anh later.** The original plan (other subjects on the same island, with their
   own land and friends) still stands. Those subjects will add new areas around the edge of this world, so it
   grows outward and nothing already built moves. This version builds only the maths areas.

## Approaches considered

- **Shape of the world:**
  - **A. One big land** (chosen): it feels the biggest, he can build across areas, and areas join naturally.
  - **B. A little planet he spins:** the most magical look, but placing cubes on a curved surface is fiddly to
    tap on an iPad.
  - **C. Islands in the sky joined by bridges:** keeps today's idea, but each island stays small on screen,
    which is his complaint.
- **Where the world comes from:**
  - **A world file built and tested by the Python content tools** (chosen): the same world everywhere, checked
    before it ships.
  - **Generated in the app from a seed** (rejected): a later change to the generator could move trees into his
    buildings, and a save that lives only on the iPad would be hard to repair.
  - **A ready-made game engine** (dropped): it would mean rebuilding the island screen and a much bigger
    download, for no gain he would notice.
- **Scenery:**
  - Fixed decoration, clearable for nothing (chosen), or chopped for blocks.
  - Chopping for blocks was rejected because it would give blocks without learning.

## Goals

- **It feels big and alive from the first visit.** The starting area alone is larger than any island he has
  today, and it is already full of trees, flowers, rocks, water and his friends.
- **Every mastered topic visibly opens a new place,** with its own look and its own block, so there is always
  somewhere new coming.
- **His current island is kept exactly.** Every block stays where it is, and his inventory, friends and progress
  are unchanged.
- **It runs smoothly on his iPad** (iPad 11th gen, Safari, portrait 820×1180) and works offline like the rest of
  the app.

## Non-goals (this version)

- No walking character. He moves the camera; he does not steer an avatar.
- No day and night, weather, sound effects or music.
- No new way to earn blocks: no chopping for wood, no treasure that gives blocks.
- No changes to lessons, the daily limit, the parent area or the Big Challenge, apart from the reward text
  that names the new area.
- No round planet. Existing cells never change shape. The world may only grow at its edges, when a new
  subject adds areas (not in this version).

## Anti-goals (a failure even if it works)

- **He loses or sees moved any block he has already built.**
- **Blocks can be had without learning.**
- **It stutters or drains the battery** so that building stops being fun.
- **The world is so full that he cannot find a flat place to build,** or so crowded that tapping places
  blocks in the wrong spot.
- **A locked area can be entered or built on** before its topic is mastered.

## The world

- **Size:** 64×64 cells for maths, x and z from −32 to 31, centred on the old island's centre (0, 0). That is four
  times the area of the biggest island today. Later subjects add areas beyond these edges.
  - The app must not assume the world is a 64×64 square centred on 0. It reads the bounds and the cells from
    the world file.
  - The layout keeps the outer border of the maths world passable (a coast or meadow rather than a sheer
    wall), so new areas can join on later.
- **Fifteen areas:** a starting forest plus one area per topic. Each is themed on the block that topic unlocks,
  so the area shows off its block:

  | Area | Opens with | Theme |
  |---|---|---|
  | Rừng xanh (start) | always | meadow and forest, the starter blocks: grass, dirt, wood |
  | 1 | cd01 Đá | rocky hills |
  | 2 | cd02 Kính | clear lake |
  | 3 | cd03 Gạch | red clay canyon |
  | 4 | cd04 Cát | desert with dunes |
  | 5 | cd05 Lá | jungle |
  | 6 | cd06 Tuyết | snowy hills |
  | 7 | cd07 Hoa | flower meadow |
  | 8 | cd08 Thạch anh tím | purple crystal grove |
  | 9 | cd09 Nước | river and waterfall |
  | 10 | cd10 San hô | coral beach |
  | 11 | cd11 Rêu | mossy swamp |
  | 12 | cd12 Cẩm thạch | marble ruins |
  | 13 | cd13 Than | volcano (no lava you can touch; dark rock and glowing cracks) |
  | 14 | cd14 Pha lê | crystal peak |

  The table is the theme list; names and exact looks are the builder's to polish.
- **Layout:** the start forest is in the middle of the world and covers at least the 32×32 square of the old
  island ([−16, 16) in x and z). The topic areas are arranged around it so that **each topic's area touches an
  area that opens before it** (topic order 1 → 14). The world spreads outward from home as he learns. Area
  shapes do not have to be squares; regions with natural borders (a river, a ridge) are better.
- **Terrain:**
  - Gentle hills, with ground height 0 to 3 cells.
  - Water: a river and some lakes.
  - The start forest's old-island square is **flat at height 0**, so his existing blocks rest on the ground
    exactly as now.
- **Scenery:** trees, bushes, rocks, flowers, cactus, snowmen, crystals and so on, all made of the same cubes as
  his blocks, so it looks like Minecraft-style blocks, not smooth models.
  - Density is the builder's call, within the anti-goals: every area keeps open flat patches large enough to
    build on (at least a few 6×6 patches per area).
  - The old-island square in the start forest gets **light scenery only**: a few flowers and bushes, no trees.
- **His friends:** each friend has a home area, the area of the topic where its skill is first taught. When an
  area is open, its friends wander there, standing on top of whatever is under them. When a friend's area is
  locked, it stays in the start forest. Today all friends hop near the centre.
- **Locked areas** are hidden under a layer of soft clouds. The ground shape shows through faintly, so he can tell
  something is there. Nothing in a locked area can be tapped, built on or cleared.

## What he can do

- **Move around:** slide one finger to pan, two fingers to rotate and zoom (zoom as today).
  - The camera stays over the world.
  - He can zoom out until the whole world fits the screen; today the zoom stops at 32 cells.
- **Place:** a short tap places the chosen block, as today.
  - Placing is allowed on the ground, on water (so he can build bridges), on top of his blocks and on top of
    scenery, in any open area.
  - The height limit of 12 counts **from the ground under that cell**, so building on a hill is not cut short.
- **Remove and clear:** a long press removes the cube he holds.
  - One of his blocks goes back to his inventory, as today.
  - A scenery cube is cleared and gives nothing.
  - Clearing works one cube at a time, like removing a block, so a tree is cleared by long-pressing each cube.
  - Water and ground can't be removed.
- **Undo:** "Hoàn tác" reverses placing, removing and clearing, for the whole visit, as fixed on 2026-12-28.
- **A new area opens:**
  - On the reward screen after the lesson that masters a topic, the reward line says which area opened (for
    example "Mở vùng Sa mạc!") instead of "the land grew".
  - The next time the island shows, the clouds over that area part with a short animation and the camera glides
    to it once.
- **Life on screen** (light touches, all cheap to draw):
  - Water surfaces shimmer.
  - Clouds drift over locked areas.
  - Friends hop around their home area as today.

## His save

- **What's saved:** the save keeps `island` (his blocks, same keys, same coordinates) and `landPatches` (now:
  the areas open, by topic id plus `"start"`). It adds `clearedScenery`, the list of scenery cubes he has
  cleared. The world file gives each scenery cube a stable key.
- **Upgrading an existing save:**
  - His blocks stay put.
  - Mastered topics open their areas.
  - **Every cell of his old land stays open even if it falls outside the open areas.** His old land is the
    square `landHalf(landPatches)` from today's code.
  - Scenery that would sit inside one of his blocks counts as cleared.
- **Fresh saves** start with only the start forest open.
- **Ground, water and area borders are frozen once shipped** (builder's call, made so his blocks can never end
  up buried, flooded or locked again). A pytest snapshot fails the build if a later world file changes any
  cell's height, water or area. Only scenery may change in later versions.
- A save from after this change must still load in the app if the world file is updated later. Scenery keys
  that no longer exist are dropped, cleared keys that still exist stay cleared, and new scenery that would
  sit inside one of his blocks counts as cleared.

## How it is built (the parent chose the world file)

- **Python world builder:** a new builder in `tools/` writes one world file for the whole app, not inside the maths content
  (for example `app/public/content/world.json`), as part of `npm run content`. It holds:
  - the world bounds;
  - the ground height of every cell;
  - which cells are water;
  - the area of every cell;
  - each area's subject and topic (area ids like `math/g2-math-cd04`, the start forest `start`), name and theme
    colours;
  - every scenery cube with its type and key.

  The builder is deterministic: same input, same file, byte for byte.
- **Tests on the world file (pytest):**
  - Areas are connected and each touches an earlier one.
  - The old-island square is flat and free of trees.
  - Every area has flat build space.
  - No scenery floats or sits in water, unless it is meant to (lily pads).
  - Keys are unique.
  - Each maths topic has exactly one area, and every area names a subject and topic that exist.
  - The file size stays within a budget (aim for under 300 KB).
- **App:** the island view draws the ground, water, scenery and his blocks with the instanced cubes it uses
  today.
  - The `place` / `remove` / `undo` rules move to the world (open areas, ground height, scenery).
  - The gesture code gains one-finger panning.
  - Rewards and the save schema change as above, with a save upgrade covered by tests.
- **Tests in the app:**
  - Vitest for the rules: placing on hills and water, refusing in locked areas, clearing gives nothing, undo of
    a clear, and the save upgrade keeping every old block and old land cell.
  - Playwright for pan, build, clear and undo, and for an area opening, on the iPad-sized WebKit setup used
    today.

## Left to the builder

- Exact area shapes and positions within the layout rule.
- Scenery density and the variety in each theme.
- Colours of the scenery cubes, the clouds and the animations.
- How the world data is split across files, and how drawing is optimised (chunking, hiding what is off screen).
- The minimum zoom, as long as the whole world fits the iPad screen in portrait.

## Constraints carried over

- **Offline, iPad Safari, no backend.** Data stays on the iPad.
- Original art only. No Minecraft, Roblox or Kurio names, textures or characters.
- All text a child sees is Vietnamese.
- Blocks are earned only by learning, and the daily limit is unchanged.
