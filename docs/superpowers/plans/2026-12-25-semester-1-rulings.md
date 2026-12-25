# Semester 1 — decisions made on your behalf

Plan: `docs/superpowers/plans/2026-12-25-semester-1-topics.md`. Each line: what I decided — why — what it costs if wrong.

## Rulings

1. Gap-fill answers stay typeable on the pad (1–3 digits, or one of > < =); everything else is single-answer
   multiple choice — no new answer UI was needed — some textbook exercises (write a time as "7 giờ 30 phút")
   become two blanks or a choice.
2. "Draw" and "fold / cut / join" skills become picture questions (pick the shape, count, measure) — the app has no
   drawing input — he practises recognising, not drawing.
3. Topic 4 missing-number questions (a + [ ] = r) appear only from Bài 23 — they need borrowing, which Bài 23
   teaches — Bài 19–22 get "Tìm tổng / hiệu" instead.
4. Calendar years (2025–2027) appear only in pictures — question checks allow numbers ≤ 100 in text — none.
5. A question may name its picture (`variant`) so the same words over different pictures stay separate questions —
   "how many quadrilaterals?" would otherwise collapse to one — pools of other generators are unchanged.
6. Review lessons (Bài 33–36) pick a reviewed lesson's generator at the same level and keep the question only if its
   skills are taught in the review lesson; version = sum of the source versions — a change to cd07 itself would
   not bump the version (see deferred minors).
7. Mid-term papers keep their package paths (`papers/de-NN.json`); end-of-semester papers are
   `papers/end1-de-NN.json`; a package without `challenges` is read as one mid-term set — devices that cached the
   old package keep working — none.
8. The plan said 7 topics give 20×20 land; really they gave 36×36, which does not fit the screen even fully zoomed
   out. Topics 1–3 keep their 2-cell rings (saved islands never shrink); topics 4–7 add 1 cell a side → 28×28,
   which fits an iPad in portrait at the widest zoom — a little less land for building later.
9. The default zoom (58 px per block) is unchanged, so a grown island fills the screen until he pinches out —
   blocks stay big enough to tap — he may not see the whole island at first.
10. The name "Hoa" is not used in topic 4 word problems ("Hoa có 81 bông hoa" reads oddly) — none.
11. Generators for topics 4–6 were fixed after the review without a version bump — version 1 was never deployed or
    reviewed — none.

## Final review (fresh reviewer, whole branch)

No critical findings. Fixed, each with a test that failed first:

- `count_segments` could draw two segments forming one straight line, then count 2 where the textbook counts 3 —
  `test_counted_segments_never_join_into_one_straight_line`.
- Day parts: 22–23 giờ was called "tối" and "6 giờ tối" could appear; the textbook (SGK tập 1 p. 114–116) uses
  chiều 13–18, tối 19–21, đêm 22–24 — `test_day_parts_follow_the_textbook`.
- Worked steps said "viết 0" for a 0 in the tens column (53 − 45 = 8); now "không viết" (graded up from minor:
  the child reads these steps after a wrong answer) — `test_column_steps_write_nothing_for_a_zero_tens_digit`.

## Deferred minors

- Clock and ruler pictures' alt text names the hand positions / marks (seen only if a picture fails to load or
  with VoiceOver; read-aloud does not speak it).
- Wording: "Bình có 66 bông hoa, Bình cho bạn …" repeats the name.
- Dead code: cd06 `m == 30` branch, cd04 `r == 0` check, `build_papers_end1.validate` wrapper.
- Duplication: `main()` of the two paper builders, `mix` in cd05/cd06, `L()` in three files.
- `voxel.ts`: the comment above `landHalf` describes `landCells`.
- End-of-semester slot 10 can draw a fixed fact ("Một ngày có [ ] giờ.") worth 1 point.
- Missing tests: topic 5 count formulas and ruler length, Bài 19–22 never asking missing numbers, Big Challenge
  with an unknown set id.
- Review lesson version should add a cd07 version of its own.
