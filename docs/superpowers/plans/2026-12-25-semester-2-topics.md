# Semester 2 topics (Bài 37–75): build plan

**Goal:** the app teaches all of Toán 2. Topics 8–14 are added (39 lessons, 21 new skills), plus mid-term-2
and end-of-year practice papers in the Big Challenge.

**Decided by the parent (2026-12-25):** "build the question for semester 2", after semester 1 was merged. Standing
rule: build without further questions; the parent reviews later.

## Global constraints
These carry over from semester 1:
- Questions are original, with status `draft`.
- No Kurio, Minecraft or Roblox names or art. `assets/` is never committed or deployed.
- Answers are computed, never typed in by hand.
- Typed answers fit the pad: 1–3 digits (so at most 999), or one of >, <, =. Everything else is single-answer
  multiple choice. There is no new answer screen.
- Every level-1 question has a picture that does not give the answer away.
- Pools: 50 asked, at least 20 distinct.

New for semester 2:
- Numbers in text stay ≤ 100 up to Bài 47 (tables of 2 and 5 never pass 50) and ≤ 1000 from Bài 48.
- Multiplication follows the textbook: 2 × 3 means "2 được lấy 3 lần" = 2 + 2 + 2. Division uses ":".
- Money pictures are plain original notes (a coloured card with the value and "đồng"), never copies of real notes.

## Tasks
1. **Pictures** (one module per subject, each with pytest checks):
   - `svg_groups.py`: equal groups (b dishes of a items), sharing a items into b groups.
   - `svg_place.py`: hundreds squares, tens rods, ones cubes; a number line with round tens or hundreds.
   - `svg_solids.py`: cylinder, sphere, cube, box (numbered), and everyday objects drawn as those solids.
   - `svg_money.py`: notes of 100, 200, 500 and 1000 đồng.
   - `svg_data.py`: a tally table, a pictograph, a bag of coloured balls.
2. **Topic 8 (b37–b45), multiplication and division by 2 and 5.** `cd08.py`.
3. **Topic 9 (b46–b47), cylinders and spheres.** `cd09.py`.
4. **Topic 10 (b48–b54), numbers to 1000.** `cd10.py`. Place value, round tens and hundreds, comparing,
   expanded form.
5. **Topic 11 (b55–b58), dm, m, km and Vietnamese money.** `cd11.py`. The hands-on lesson b57 becomes
   picture questions: choosing the unit and estimating lengths.
6. **Topic 12 (b59–b63), adding and subtracting to 1000.** `cd12.py`. The b59/b61 facts never carry; the
   b60/b62 facts always carry in exactly one column; column pictures as in topic 4.
7. **Topic 13 (b64–b67), data and chance.** `cd13.py`. Tallies and pictographs from a picture; certain,
   possible or impossible from a bag of balls.
8. **Topic 14 (b68–b75), year-end review.** `cd14.py`, reusing `cd07.review`.
9. **Package:**
   - App scope becomes Bài 1–75.
   - 7 more topic blocks and 21 more original animal friends (47 skills in all).
   - The land stops growing at 32×32: topics 8–9 add 1 cell a side, then it stops. 32×32 still fits an iPad in
     portrait at the widest zoom.
10. **Papers:** generalise the end-of-semester paper builder into one builder with a template per set.
    - Mid-term 2: Bài 37–54, gate 10 topics, `badge-mid2`, "Thử thách giữa kì 2".
    - End of year: Bài 1–75, weighted to semester 2, gate 14 topics, `badge-end2`, "Thử thách cuối năm".
    - The manifest's `challenges` list gets these two sets. The app needs no change: it already handles any set.
11. **Checks and docs:** full suite, island check at 14 topics, spec / feature list / handoff, a fresh whole-branch
    review, then one fix pass.

## Rulings
- The mascot keeps 3 looks.
- The hands-on lessons (b57, b67) become picture questions, because the app has no camera or measuring input.
- "Chắc chắn, có thể, không thể" questions are multiple choice over a bag picture, worded about drawing one ball.
- The mid-term-2 scope (Bài 37–54) is an assumption, like the mid-term-1 scope was.
