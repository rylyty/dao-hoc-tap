# Big world: rulings and deferred minors

Decisions made while building the plan `docs/superpowers/plans/2026-12-28-big-world.md` (spec:
`docs/superpowers/specs/2026-12-28-big-world-design.md`), each with what it costs if wrong, and the final review's
findings. Copied from the execution ledger before it was deleted.

## Rulings

- Task 1: Ruling: flat build patches are found at any position (greedy, non-overlapping), not on a 6-cell grid — topic areas are wedges around the start forest and never align with a grid; same intent ("a few 6×6 patches per area") — cost if wrong: none for the child; the test is slightly looser than the plan text.
- Task 1: Ruling: "scenery never floats" = every cube is at or above the ground and joined (6-neighbour) through cubes to one standing on the ground or on water — tree canopies overhang their trunk, so "a cube directly below" would forbid trees — cost if wrong: none.
- Task 1: Ruling: write_world(path, topic_ids) takes the topic ids from the caller — build_content_package imports build_world, so build_world must not import it back — cost if wrong: none.
- Task 1: Ruling: world.json is written compact (one line) — indent-2 would spend the 300 KB budget on whitespace — cost if wrong: the file is harder to read by eye; tests decode it.
- Task 2: Ruling: World keeps the raw area/height rows (areaRows, heightRows) next to the plan's fields — lookups read them directly; no consumer depends on their absence — cost if wrong: none.
- Task 3: Ruling: ISLAND_MIN_ZOOM moves from voxel.ts to controls.ts unchanged (IslandScene still needs it until Task 5's minZoomFor) — the plan removes it from voxel.ts but names no new home before Task 5 — cost if wrong: none.
- Task 3: Ruling: interim IslandView keeps `cleared` in component state and draws land as the cells of open areas, until Task 4 saves clearedScenery and Task 5 replaces the scene — smallest change that compiles — cost if wrong: clearing is forgotten on reload between Task 3 and Task 4 commits only.
- Task 3: Ruling: remove() on a cell outside the world or under the ground answers "empty" (not "outside") — the brief says ground and water are never removable and answer "empty"; a locked area still answers "locked" — cost if wrong: one message wording.
- Task 3: Ruling: added the "locked" refusal message "Vùng này còn mây phủ. Học thêm để mở nhé!" — a refusal without words would look like a broken tap to a 7-year-old — cost if wrong: wording only.
- Task 4: Ruling: areasShown holds area ids ("start", "<subject>/<topic>"), and repair of an old save maps its landPatches to `${manifest.subject}/${topic}` — the plan wrote `["start", ...landPatches]` (bare topic ids) but Task 5 subtracts areasShown from openAreaIds (area ids), so bare ids would replay every opening, which is exactly what Review Focus 3 forbids — cost if wrong: none for maths; a future subject with its own manifest repairs the same way.
- Task 4: Ruling: added a test that stored lists keep their text entries and drop the rest — same behaviour as the other lists, now pinned — cost if wrong: none.
- Task 5: Ruling: the reward-line test passed on first run — areaOpenedText was already built and tested in Task 2; kept as the brief asks — cost if wrong: none.
- Task 5: Ruling: friend spots come from a new pure helper friendSpot(world, areaId, friendId, blocks, scenery) in world/friends.ts, test-first, instead of inline scene code — it is game logic, so it gets a unit test — cost if wrong: none.
- Task 5: Ruling: openings commit areasShown at once on arrival (the banner and glide are kept in component state for the visit) rather than after the 1.5 s glide — leaving the screen mid-glide would otherwise replay it, and committing twice is harmless (union) — cost if wrong: none.
- Task 5: Ruling: clouds are opaque, lumpy cloud banks at y = 3.5 that turn see-through only while fading — see-through puffs at y = 5 looked like scattered white blocks and sorted badly; lower clouds overlap the forest's near edge less — cost if wrong: looks only.
- Task 5: Ruling: starting zoom 40 (was 58) so the first view shows the forest's flowers and trees; e2e CELL_MIDDLE_DY scaled 20 → 14 to match — the son found the island small; full zoom-out still shows the whole world — cost if wrong: one constant.
- Task 5: Ruling: flowers, mushrooms, dead bushes, shells, embers and lily pads draw as half-size cubes standing on the ground; a test pins that taps on their faces map to the same cells as a whole block — whole-cube flowers read as building blocks — cost if wrong: looks only.
- Task 5: Ruling: mouse left button pans (right rotates, wheel zooms), matching one-finger pan on touch — desktop checks and the parent on a laptop get the same feel — cost if wrong: one prop.
- Task 5: Ruling: hill sides forward taps as ground too — otherwise a tap on a hill's side fell through to whatever lay behind it — cost if wrong: none.
- Task 6: Ruling: the three world browser tests were written after Task 5 built the behaviour (the plan orders them so); each asserts a state the old island could not reach (data-target, the opening banner), and the unit tests under them failed first in Tasks 2–5 — cost if wrong: none.
- Final: Ruling: settleClearings also drops clearings of scenery the world no longer has (reviewer's minor 5) — it is the same one-line filter the spec asks for ("keys that no longer exist are dropped") and the fix for finding 2 needed the function anyway — cost if wrong: none.
- Final: Ruling: clouds stay opaque at y 3.5 although the spec says the ground shape "shows through faintly" — see-through instanced puffs sorted badly and read as white blocks; with taps now caught, opaque clouds cost only the faint preview — cost if wrong: he can't glimpse locked areas' shape; a softer look can come later.
- Final: Ruling: declined-to-judge — iPad frame rate and battery — can only be measured on his iPad; listed in the handoff as a device check — cost if wrong: a stutter we find in the playtest.
- Final: Ruling: declined-to-judge — theme colours, wedge shapes, scenery density — design calls the spec leaves to the builder, looked at in screenshots — cost if wrong: looks only.
- Final: Ruling: declined-to-judge — zoom on screens narrower than 820 px or landscape — the spec targets his iPad in portrait; landscape is wider, so the world still fits across — cost if wrong: corners cut off on a phone.
- Final: Ruling: declined-to-judge — full zoom-out corner views that are mostly sky — the clamp keeps the target over the world, which is what the spec asks — cost if wrong: none.
- Final: Ruling: declined-to-judge — future world versions moving scenery around his builds — settleClearings now covers scenery growing into his blocks; keep each area's random sequence stable when adding scenery — cost if wrong: some clearings come back after a world update.
- Final: Ruling: declined-to-judge — Netlify deploy and precache — needs the parent's OK, not part of this branch — cost if wrong: none.

## Final review fixes

- Final: fixed taps on clouds built blocks out of sight on open ground behind them — clouds now catch taps and show the locked message (fading clouds of an opening area do not) — island.spec.ts "a tap on a cloud never builds out of sight…" RED (built "1 khối") → GREEN, suite vitest 157/157, Playwright 27/27
- Final: fixed scenery inside his old blocks reappearing when the block is taken back — settleClearings(world, blocks, cleared) applied when the game starts with the world — voxel.test.ts (2) and game.test.ts "starting with the world counts scenery inside his old blocks as cleared" RED → GREEN, suite vitest 157/157

## Deferred minors

- Final: minor (deferred): a block placed on a half-size flower, and a friend standing on one, float half a cell above it.
- Final: minor (deferred): the "Mở vùng …!" banner stays for the whole visit and its box swallows taps under it.
- Final: minor (deferred): friends' spots and the scenery meshes are recomputed on every tap (friendSpot scans all 4096 cells per friend); memoise if the iPad stutters.
- Final: minor (deferred): a missing or bad world.json stops the whole app at boot, lessons included (precache makes it unlikely).
- Final: minor (deferred): the one-finger pan browser test drives the mouse; the iPad touch path is only checked by hand.
- Final: minor (deferred): parseWorld doesn't check the row characters (a bad height char gives NaN); no app-level test that an old save's openAreaIds − areasShown is empty.
- Final: minor (deferred): terrain is recomputed with floating-point trig on each build; a different libm could flip a rounding and fail the snapshot test (loudly).
- Final: minor (deferred): the refusal "Chỉ xây được trên đất của đảo." still says "island"; the build has one lake and one river where the spec said "some lakes" (narrowed in the plan).
