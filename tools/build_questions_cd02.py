"""Build the question bank for Toán 2, topic 2 (Phép cộng, phép trừ trong phạm vi 20).

Writes data/grade2/math/questions/cd02.json and its images in data/grade2/math/img/.
All questions are original. Answers are computed from the numbers in each question, never typed,
so the answer key cannot drift from the question. Image src paths are relative to data/grade2/math/.

Usage: python tools/build_questions_cd02.py
"""
from __future__ import annotations

import sys

import svgkit
from content_common import DATA, finish, load_json
from question_kit import calc, only_index, question, write_images

MATH = DATA / "grade2" / "math"
OUT = MATH / "questions" / "cd02.json"
IMG = MATH / "img"


def mc_value(expr: str, choices: list[int]) -> tuple[list[str], int]:
    return [str(c) for c in choices], only_index(choices, calc(expr))


def build(written: dict[str, str]) -> list[dict]:
    qs: list[dict] = []
    add = qs.append
    sid = iter(f"g2-s1-c2-q{n:04d}" for n in range(1, 100))
    S = svgkit

    qid = next(sid); ch, ans = mc_value("9 + 4", [12, 13, 14, 15])
    add(question(qid, "multiple_choice", "g2-math-b07", ["addition-within-20-bridging-10"], 1,
                 "Đếm các chấm tròn. 9 + 4 bằng bao nhiêu?", ans,
                 ["9 cần thêm 1 để được 10.", "Tách 4 = 1 + 3.", "9 + 4 = 10 + 3 = 13."], written, choices=ch,
                 prompt_fig=lambda s: S.make_ten(s, 9, 4, False), solution_fig=lambda s: S.make_ten(s, 9, 4, True)))

    qid = next(sid)
    add(question(qid, "gapfill", "g2-math-b07", ["addition-within-20-bridging-10"], 2,
                 "Điền số: 8 + 5 = 8 + 2 + [ ] = [ ]", [str(5 - 2), str(calc("8 + 5"))],
                 ["8 cần thêm 2 để được 10.", "5 = 2 + 3, nên ô thứ nhất là 3.", "8 + 2 + 3 = 10 + 3 = 13."], written,
                 solution_fig=lambda s: S.make_ten(s, 8, 5, True)))

    qid = next(sid); exprs = ["7 + 6", "9 + 4", "8 + 5", "6 + 8"]; vals = [calc(e) for e in exprs]
    odd = next(v for v in vals if vals.count(v) == 1)
    add(question(qid, "multiple_choice", "g2-math-b08", ["addition-facts-to-20"], 2,
                 "Phép tính nào có kết quả khác các phép tính còn lại?", only_index(vals, odd),
                 [f"{e} = {v}" for e, v in zip(exprs, vals)] + [f"Chỉ có {exprs[vals.index(odd)]} = {odd}, các phép tính khác đều bằng {vals[0] if vals[0] != odd else vals[1]}."],
                 written, choices=exprs))

    qid = next(sid); exprs = ["9 + 6", "8 + 7", "7 + 7", "6 + 9"]
    add(question(qid, "multiple_response", "g2-math-b08", ["addition-facts-to-20"], 2,
                 "Chọn tất cả các phép tính có kết quả bằng 15.", [i for i, e in enumerate(exprs) if calc(e) == 15],
                 [f"{e} = {calc(e)}" for e in exprs] + ["Các phép tính bằng 15: " + ", ".join(e for e in exprs if calc(e) == 15) + "."],
                 written, choices=exprs))

    qid = next(sid)
    add(question(qid, "gapfill", "g2-math-b09", ["word-problem-add-take-away"], 2,
                 "Trong vườn có 7 con gà đang ăn thóc. Có thêm 6 con gà chạy tới. Hỏi trong vườn có tất cả bao nhiêu con gà? Trả lời: [ ] con gà.",
                 [str(calc("7 + 6"))],
                 ["Có thêm gà chạy tới nên số gà nhiều lên: làm phép cộng.", "7 + 6 = 13 (con gà).", "Trong vườn có tất cả 13 con gà."], written,
                 solution_fig=lambda s: S.make_ten(s, 7, 6, True)))

    qid = next(sid)
    add(question(qid, "gapfill", "g2-math-b09", ["word-problem-add-take-away"], 2,
                 "Hà có 14 quả bóng bay. Gió thổi bay mất 6 quả. Hỏi Hà còn lại bao nhiêu quả bóng bay? Trả lời: [ ] quả.",
                 [str(calc("14 − 6"))],
                 ["Bóng bay mất đi nên số bóng ít đi: làm phép trừ.", "14 − 4 − 2 = 8.", "Hà còn lại 8 quả bóng bay."], written,
                 prompt_fig=lambda s: S.take_away(s, 14, 6, False), solution_fig=lambda s: S.take_away(s, 14, 6, True)))

    qid = next(sid); ch, ans = mc_value("13 − 5", [7, 8, 9, 18])
    add(question(qid, "multiple_choice", "g2-math-b11", ["subtraction-within-20-bridging-10"], 1,
                 "Đếm các chấm tròn. 13 − 5 bằng bao nhiêu?", ans,
                 ["Bớt 3 chấm lẻ trước: 13 − 3 = 10.", "5 = 3 + 2, còn phải bớt 2 nữa: 10 − 2 = 8.", "13 − 5 = 8."], written, choices=ch,
                 prompt_fig=lambda s: S.take_away(s, 13, 5, False), solution_fig=lambda s: S.take_away(s, 13, 5, True)))

    qid = next(sid)
    add(question(qid, "gapfill", "g2-math-b11", ["subtraction-within-20-bridging-10"], 2,
                 "Điền số: 15 − 7 = 15 − 5 − [ ] = [ ]", [str(7 - 5), str(calc("15 − 7"))],
                 ["Bớt 5 trước để được 10: 15 − 5 = 10.", "7 = 5 + 2, nên ô thứ nhất là 2.", "10 − 2 = 8, vậy 15 − 7 = 8."], written,
                 solution_fig=lambda s: S.take_away(s, 15, 7, True)))

    qid = next(sid); ch, ans = mc_value("16 − 9", [6, 7, 8, 9])
    add(question(qid, "multiple_choice", "g2-math-b12", ["subtraction-facts-to-20"], 2,
                 "16 − 9 bằng bao nhiêu?", ans,
                 ["Nghĩ phép cộng: 9 + 7 = 16.", "Vậy 16 − 9 = 7."], written, choices=ch))

    qid = next(sid); exprs = ["12 − 6", "14 − 8", "13 − 6", "15 − 9"]
    add(question(qid, "multiple_response", "g2-math-b12", ["subtraction-facts-to-20"], 2,
                 "Chọn tất cả các phép trừ có hiệu bằng 6.", [i for i, e in enumerate(exprs) if calc(e) == 6],
                 [f"{e} = {calc(e)}" for e in exprs] + ["Các phép trừ có hiệu bằng 6: " + ", ".join(e for e in exprs if calc(e) == 6) + "."],
                 written, choices=exprs))

    qid = next(sid)
    add(question(qid, "gapfill", "g2-math-b13", ["word-problem-more-less"], 2,
                 "Tổ Một có 9 bạn. Tổ Hai nhiều hơn tổ Một 3 bạn. Hỏi tổ Hai có bao nhiêu bạn? Trả lời: [ ] bạn.",
                 [str(calc("9 + 3"))],
                 ["Tổ Hai nhiều hơn nên lấy số bạn tổ Một cộng thêm 3.", "9 + 3 = 12 (bạn).", "Tổ Hai có 12 bạn."], written,
                 prompt_fig=lambda s: S.bar_model(s, 9, 3, True, ("Tổ Một", "Tổ Hai"), "bạn", False),
                 solution_fig=lambda s: S.bar_model(s, 9, 3, True, ("Tổ Một", "Tổ Hai"), "bạn", True)))

    qid = next(sid); values = [7, 8, 9, 22]
    add(question(qid, "multiple_choice", "g2-math-b13", ["word-problem-more-less"], 3,
                 "Hộp bút xanh có 15 chiếc. Hộp bút đỏ ít hơn hộp bút xanh 7 chiếc. Hộp bút đỏ có bao nhiêu chiếc bút?",
                 only_index(values, calc("15 − 7")),
                 ["Hộp đỏ ít hơn nên lấy số bút hộp xanh trừ đi 7.", "Chú ý: 22 là kết quả của 15 + 7, sai vì đề bài nói ít hơn.", "15 − 7 = 8 (chiếc)."], written,
                 choices=[f"{v} chiếc" for v in values],
                 prompt_fig=lambda s: S.bar_model(s, 15, 7, False, ("Hộp xanh", "Hộp đỏ"), "chiếc", False),
                 solution_fig=lambda s: S.bar_model(s, 15, 7, False, ("Hộp xanh", "Hộp đỏ"), "chiếc", True)))

    qid = next(sid); ops = [7, -5]
    add(question(qid, "gapfill", "g2-math-b14", ["addition-within-20-bridging-10", "subtraction-within-20-bridging-10"], 2,
                 "Tính theo chiều mũi tên. Số ở hình thoi: [ ]. Số ở hình tam giác: [ ].", [str(calc("6 + 7")), str(calc("6 + 7 − 5"))],
                 ["6 + 7 = 13, điền 13 vào hình thoi.", "13 − 5 = 8, điền 8 vào hình tam giác."], written,
                 prompt_fig=lambda s: S.operation_chain(s, 6, ops, False), solution_fig=lambda s: S.operation_chain(s, 6, ops, True)))

    qid = next(sid); left, right = calc("7 + 8"), calc("16 − 9"); signs = [">", "<", "="]
    sign = ">" if left > right else "<" if left < right else "="
    add(question(qid, "multiple_choice", "g2-math-b14", ["addition-facts-to-20", "subtraction-facts-to-20"], 3,
                 "Chọn dấu thích hợp: 7 + 8 [ ] 16 − 9", only_index(signs, sign),
                 [f"7 + 8 = {left}.", f"16 − 9 = {right}.", f"{left} {sign} {right}, nên chọn dấu {sign}."], written, choices=signs))
    return qs


def validate(qs: list[dict], topic: dict) -> list[str]:
    skills_of = {les["id"]: set(les["skills"]) for t in topic["topics"] for les in t["lessons"]}
    errors = []
    for q in qs:
        errors += [f"{q['id']}: skill {s} not in {q['lesson']}" for s in q["skills"] if s not in skills_of.get(q["lesson"], set())]
        blanks = q["prompt"]["text"].count("[ ]")
        if q["type"] == "gapfill" and blanks != len(q["answer"]):
            errors.append(f"{q['id']}: {blanks} blanks but {len(q['answer'])} answers")
    return errors


def main() -> int:
    written: dict[str, str] = {}
    qs = build(written)
    errors = validate(qs, load_json(MATH / "topic.json"))
    if not errors:
        write_images(IMG, written)
    lessons = sorted({q["lesson"] for q in qs})
    bank = {"schema_version": 1, "subject": "math", "grade": 2, "topic": "g2-math-cd02",
            "image_root": "data/grade2/math/", "questions": qs}
    return finish(OUT, bank, errors, f"{len(qs)} questions over {len(lessons)} lessons, {len(written)} images")


if __name__ == "__main__":
    sys.exit(main())
