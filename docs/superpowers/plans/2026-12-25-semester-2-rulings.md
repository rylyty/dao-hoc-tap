# Semester 2 (Bài 37–75): rulings made while building

These are the calls I made on your behalf while building semester 2, in the order I made them. Each one says what
it costs if it turns out wrong. Plan: `2026-12-25-semester-2-topics.md`.

## From the plan
- The mascot keeps its 3 looks. Cost if wrong: one more picture set for topics 8–14.
- The hands-on lessons Bài 57 (measuring) and Bài 67 (collecting data) become picture questions, because the app
  has no camera or measuring input. Cost: he practises reading a ruler and counting a picture, not real measuring.
- "Chắc chắn, có thể, không thể" is multiple choice about drawing one ball from a bag. Cost: the textbook's other
  everyday examples (the sun rising, and so on) are not asked.
- The mid-term-2 papers cover Bài 37–54, an assumption like the mid-term-1 scope. Cost: if his school's mid-term
  stops earlier or later, a few questions are early or missing.

## While building
1. **A new ruler picture (`svg_length.py`).** Bài 55 and 57 need a level-1 picture and none of the planned pictures
   shows a length. It is a ribbon or object on a ruler marked 0–10 in cm, dm or m. Cost: a little more code.
2. **Numbers ending in 24…94 are never asked in words.** "Hai mươi tư" and "hai mươi bốn" are both correct, and a
   multiple-choice question would have to pick one. Cost: about 7% of numbers are not practised in words.
3. **Division never divides by 1** (Bài 41). In the "put 3 in each bag" story the quotient is the group size, and
   dividing by 1 is not taught in Toán 2. The final paper check caught this (Có 2 viên bi, xếp mỗi túi 1 viên bi).
4. **Round hundreds are done in the head.** 200 + 600 is only asked as a practice sum with "Nhẩm: 2 trăm + 6 trăm
   = 8 trăm", never as a column sum with "0 + 0 = 0, viết 0" lines.
5. **"More / fewer by" stories use a small difference.** "Khối lớp Một ít hơn khối lớp Hai 715 học sinh" (answer
   194) read wrongly, so the difference is always smaller than both numbers.
6. **Unit-choice questions use a number that fits one unit only** ("Cửa ra vào cao khoảng 2 …" → m; "Gang tay dài
   khoảng 12 …" → cm). Cost: if you judge one of the 24 items ambiguous, it is one line to change in `cd11.py`.
7. **Objects on a ruler match the unit.** A paper strip is measured in dm, a rope or cloth in m (no "băng giấy
   dài 5 m").
8. **Money stays within 1000 đồng,** with typed sums up to 900; 1000 appears as a note and in choices. The number
   is written "1000", not the textbook's "1 000". Cost: a small difference from the book's typesetting.
9. **Topic 14 reviews the lessons that teach its skills,** found from the textbook's skill list. Bài 48 is not a
   source for Bài 68 (its skill, place value, is not in Bài 68's list), and review lessons are not sources of
   other review lessons.
10. **The island stops at 32×32** (`MAX_HALF = 16`, reached at topic 9). A wider square does not fit an iPad in
    portrait at the widest zoom. Saved islands never shrink. Cost: topics 10–14 give no new land, only blocks and
    friends.
11. **7 new blocks and 21 new friends.** The blocks are Thạch anh tím, Nước, San hô, Rêu, Cẩm thạch, Than and Pha
    lê. The friends are generic animals (Ngựa Non … Kì Nhông), not characters from any game.
12. **One paper builder.** `tools/build_papers.py` replaces `build_papers_end1.py`, with a template per set. It
    writes the end1 papers byte for byte as before (tested). The mid2 and end2 templates are mine; see
    `data/grade2/math/exams/{mid2,end2}/template.json`.
13. **Word-problem slots must tell a story** (a prompt of 12 words or more) in the mid2 and end2 papers. One end2
    paper had drawn "46 m + 32 m = [ ] m" for its 1.5-point word problem. The end1 slots are unchanged, so its
    papers stay the same.
14. **The offline browser test now waits up to 7 minutes.** With 75 lessons the first visit caches 8,644 files
    (41 MB); headless WebKit took about 4½ minutes. Cost: on his iPad the first install also takes minutes, so the
    first visit after the update should be on Wi-Fi and left open for a while. The app works online meanwhile.

## Final review
A fresh reviewer read the whole branch. It ran every new lesson at all 3 levels with 2,000 seeds and built 300
papers per set. There were no crashes, no answers off the pad, and no numbers over the limits. No critical
findings.

Fixed, each with a test that failed first:
- **Important:** "5 × 1 = 5, số 5 gọi là gì?" had two right answers. Term questions now ask only about a number
  with one role (`test_term_questions_ask_about_a_number_with_one_role`).
- **Important:** concept-lesson hints named the tables of 3 and 4. They now count the repeated sum
  (`test_hints_only_name_the_tables_toan_2_teaches`).
- **Important:** the ruler's unit overlapped its "10" (`test_ruler_unit_label_stands_clear_of_the_last_number`).
- **Important:** Bài 57 measured impossible sizes (a 9 dm book). Each object has its own range
  (`test_measured_objects_have_a_believable_size`).
- **Important:** read-aloud did not say ×, a dividing ":" or "−" (`speech.test.ts`). The plan said the app would
  need no change; this small change was worth it.
- **Raised from minor to important:** column steps spelled "05" for 599 − 594, which teaches a wrong written
  answer (`test_column_steps_never_write_a_leading_zero`).

Rulings on the review:
15. **No generator version bumps for the fixes.** No semester-2 question has been deployed or reviewed, so there is
    no review mark or saved question id to invalidate. Cost if wrong: none for a fresh install. A device that
    tested this branch would show the new questions under the old version.
16. **"Linh bốn" vs "linh tư"** (305, 704): the reviewer could not decide. I kept "linh bốn" in the multiple choice
    and did not exclude these numbers; I believe the textbook reads them that way. Cost: if it uses "linh tư",
    those answers read differently from the book (Bài 51).
17. **Island width:** 32×32 at the widest zoom needs 815 px. That fits his iPad (820 px in portrait), not a 10.2-inch
    iPad or an iPad mini. Cost if he changes iPad: he pinches out a little less far to see the corners.

Deferred minors:
- Compare prompts for division show two colons: "Điền dấu >, <, = : 10 : 2 [ ] 4".
- Picture descriptions (alt text): the picture chart says "con vật hoặc đồ vật" where the prompt says "bạn"; the
  equal-groups description states two of the blanks of "Viết phép nhân theo hình". Only VoiceOver reads them.
- `svgkit.column_arith`'s docstring still says "two-digit numbers"; it draws 3-digit sums correctly.
