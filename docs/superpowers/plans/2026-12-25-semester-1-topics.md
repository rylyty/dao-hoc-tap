# Semester 1 topics (Bài 19–36): build plan

**Goal:** the app teaches all of Toán 2 semester 1. Topics 4–7 are added (18 lessons), plus end-of-semester-1
practice papers in the Big Challenge.

**Decided by the parent (2026-12-25):** semester 1 first; semester 2 (topics 8–14) is a later round. "Go ahead":
build without further questions.

## Global constraints
These carry over from the first build:
- Questions are original, with status `draft`.
- No Kurio, Minecraft or Roblox names or art. `assets/` is never committed or deployed.
- Answers are computed, never typed in by hand.
- Gap-fill answers can be typed on the app's pad: at most 3 digits, or one of the signs >, <, =. Everything
  else is single-answer multiple choice. There is no new answer screen.
- Every level-1 question has a prompt picture that does not give away the answer.
- Numbers stay ≤ 100. Pool rules are the same as before: 50 questions asked, at least 20 distinct.

## Tasks
1. **Pictures:**
   - `tools/svg_shapes.py`: points and segments, lines and curves, collinear points, polyline with lengths,
     numbered shapes (which is a quadrilateral), shape-count figures (strips, fans), fold/join pieces, and a
     ruler with a segment.
   - `tools/svg_time.py`: a clock face (hour, half past, quarter past, quarter to) and a month calendar.
   - Each figure has its own pytest checks.
2. **Topic 4 (b19–b24), add with carrying and subtract with borrowing to 100.** Level 1 is a column sum with a
   blank result. Level 2 covers horizontal sums, missing numbers and comparisons. Level 3 is word problems.
   File: `tools/generators/cd04.py`.
3. **Topic 5 (b25–b28), flat shapes.** File: `cd05.py`.
4. **Topic 6 (b29–b32), clocks and calendars.** File: `cd06.py`. It uses real month calendars for 2025–2027,
   from Python's `calendar` module.
5. **Topic 7 (b33–b36), review.** File: `cd07.py`. Each lesson draws from the lessons it reviews, keeping only
   those whose skills belong to that review lesson.
6. **Package:**
   - The app scope becomes Bài 1–36 (`APP_LAST_LESSON`, separate from the mid-term papers' scope).
   - New topic blocks: sand (cd04), leaf (cd05), snow (cd06), flower (cd07).
   - 11 more original animal friends (26 skills in all).
7. **End-of-semester-1 papers:** `tools/build_papers_end1.py` writes 3 papers to `exams/end1/`, scope Bài 1–36,
   10 points.
   - Slots draw from the lesson generators: 6 multiple choice, then written questions, with most weight on
     topics 4–7.
   - In the package each paper gets a `set`, and the manifest gets a `challenges` list:
     `{id, title, gate_topics, badge}`. The sets are mid1 (3 topics, `badge-mid1`) and end1 (7 topics,
     `badge-end1`).
8. **App: one Big Challenge card per set.**
   - `challenge.ts` takes a set: unlock, next paper and record.
   - TopicMap shows a card per set, BigChallenge opens a set, and the trophy hall shows a badge per set.
   - A manifest without `challenges` still means the single mid1 set. Paper ids stay unique, so saved best
     scores are kept.
9. **Checks and docs:**
   - Full suite: pytest, vitest, tsc, Playwright.
   - Add e2e for the end-of-semester card, and island framing with 7 land rings.
   - Update spec.md, feature_list.md and session_handoff.md.
   - Review the whole branch with a fresh reviewer, then fix what it finds.

## Rulings
- **The island does not get a land cap yet.** With 7 topics the land is 20×20, which the camera still frames.
  The cap comes with semester 2.
- **The mascot keeps 3 looks.** Stage 3 and above shows the flower crown.
- **"Draw" and "fold/cut" skills become picture questions.** For example: measure a segment on a ruler, or "two
  of these triangles joined make which shape?". This is because the app has no drawing input.
