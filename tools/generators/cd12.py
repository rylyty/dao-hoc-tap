"""Generators for Toán 2, topic 12: Phép cộng, phép trừ trong phạm vi 1 000 (Bài 59–63).

Bài 59 and 61 never carry; Bài 60 and 62 carry (or borrow) in exactly one column, as the textbook's examples do;
Bài 63 mixes both. Every result stays within 1–999, so it fits the 3-digit pad. Column pictures reuse topic 4's.

A spec's `check` is (kind, a, op, b[, c]) where kind says what is asked — "result", "a", "b" or "sign" (compare
a op b with c) — so the tests recompute every answer and count the carries; the package ignores it.
"""
from __future__ import annotations

import random

import svgkit as S
from generators import register
from question_kit import mc_numbers, sign_of

NO_CARRY, CARRY = "add-sub-within-1000-no-carry", "add-sub-within-1000-with-carry"
PLACES = ("đơn vị", "chục", "trăm")
Fact = tuple[int, str, int]


# ── Facts ───────────────────────────────────────────────────────────────────
def carry_count(a: int, op: str, b: int) -> int:
    count, carry = 0, 0
    for place in range(3):
        da, db = a // 10 ** place % 10, b // 10 ** place % 10
        carry = int(da + db + carry >= 10) if op == "+" else int(da < db + carry)
        count += carry
    return count


def make_fact(rng: random.Random, op: str, carry: int, round_ok: bool = False) -> Fact:
    """A three-digit fact with exactly `carry` carrying (or borrowing) columns and a result in 1–999."""
    while True:
        if carry == 0 and round_ok and rng.random() < .3:  # round hundreds, done in the head
            a, b = rng.randint(1, 8) * 100, rng.randint(1, 8) * 100
        else:
            a = rng.randint(100, 999)
            b = rng.randint(10, 99) if rng.random() < .3 else rng.randint(100, 999)
        if op == "-" and b >= a:
            a, b = b, a
        r = a + b if op == "+" else a - b
        if 0 < r <= 999 and a != b and carry_count(a, op, b) == carry and max(a, b, r) >= 100:
            return a, op, b


def result(f: Fact) -> int:
    a, op, b = f
    return a + b if op == "+" else a - b


def show(f: Fact) -> str:
    a, op, b = f
    return f"{a} {'+' if op == '+' else '−'} {b}"


def skill_of(f: Fact) -> str:
    return CARRY if carry_count(*f) else NO_CARRY


def digit(n: int, place: int) -> int:
    return n // 10 ** place % 10


def column_steps(a: int, op: str, b: int) -> list[str]:
    """The textbook's column talk: right to left, "viết …, nhớ 1", and "hạ" for a digit with nothing under it."""
    r = a + b if op == "+" else a - b
    top = len(str(a)) - 1
    steps = [f"Đặt tính thẳng cột, {'cộng' if op == '+' else 'trừ'} từ phải sang trái."]
    carry = 0
    for place in range(top + 1):
        da, db, out = digit(a, place), digit(b, place), digit(r, place)
        has_b = b >= 10 ** place
        head = f"Hàng {PLACES[place]}: "
        written = "không viết" if out == 0 and r < 10 ** place else f"viết {out}"  # 599 − 594 = 5, not 05
        if op == "+":
            if not has_b:
                line = f"hạ {da}." if not carry else f"{da} thêm 1 bằng {da + 1}, {written}."
            else:
                total = da + db + carry
                line = f"{da} + {db} = {da + db}" + (f", thêm 1 bằng {total}" if carry else "")
                line += f", viết {total % 10}, nhớ 1." if total >= 10 else f", {written}."
            carry = int(has_b and da + db + carry >= 10)
        else:
            if not has_b and not carry:
                line = f"hạ {da}."
            else:
                need = db + carry
                lead = f"{db} thêm 1 bằng {need}, " if carry and has_b else ""
                if not has_b:
                    line = f"{da} trừ 1 bằng {da - 1}, {written}."
                elif da < need:
                    line = lead + f"{da} không trừ được {need}, lấy {da + 10} trừ {need} bằng {da + 10 - need}, viết {da + 10 - need}, nhớ 1."
                else:
                    line = lead + f"{da} trừ {need} bằng {da - need}, {written}."
            carry = int(has_b and da < db + carry)
        steps.append(head + line)
    steps.append(f"Vậy {show((a, op, b))} = {r}.")
    return steps


def mental_steps(a: int, op: str, b: int) -> list[str]:
    """Round hundreds are added in the head: 2 trăm + 6 trăm = 8 trăm."""
    r = a + b if op == "+" else a - b
    sym = "+" if op == "+" else "−"
    return [f"Nhẩm: {a // 100} trăm {sym} {b // 100} trăm = {r // 100} trăm.", f"Vậy {show((a, op, b))} = {r}."]


def steps_for(f: Fact) -> list[str]:
    return mental_steps(*f) if all(n % 100 == 0 for n in (f[0], f[2])) else column_steps(*f)


def figs(f: Fact) -> dict:
    return dict(prompt_fig=lambda s: S.column_arith(s, [f], False), solution_fig=lambda s: S.column_arith(s, [f], True))


# ── Questions ───────────────────────────────────────────────────────────────
def column_q(rng: random.Random, op: str, carry: int) -> dict:
    f = make_fact(rng, op, carry)
    r = result(f)
    base = dict(skills=[skill_of(f)], steps=column_steps(*f), check=("result", *f), **figs(f))
    if rng.random() < .35:
        slip = r - 10 if op == "+" else r + 10
        choices, ans = mc_numbers(rng, r, [slip, r + 100, r - 100, r + 1], limit=999)
        return dict(type="multiple_choice", prompt=f"Đặt tính rồi tính: {show(f)} = ?", choices=choices, answer=ans, **base)
    return dict(type="gapfill", prompt=f"Đặt tính rồi tính: {show(f)} = [ ]", answer=[str(r)], **base)


def practice_q(rng: random.Random, op: str, carry: int) -> dict:
    roll = rng.randrange(3)
    f = make_fact(rng, op, carry, round_ok=roll == 0)
    a, _, b = f
    r = result(f)
    base = dict(skills=[skill_of(f)])
    if roll == 0:
        return dict(type="gapfill", prompt=f"{show(f)} = [ ]", answer=[str(r)], check=("result", *f), steps=steps_for(f), **base)
    if roll == 1:
        if op == "+":
            return dict(type="gapfill", prompt=f"[ ] + {b} = {r}", answer=[str(a)], check=("a", *f), **base,
                        steps=[f"Số hạng chưa biết = tổng − số hạng kia.", f"{r} − {b} = {a}."])
        return dict(type="gapfill", prompt=f"{a} − [ ] = {r}", answer=[str(b)], check=("b", *f), **base,
                    steps=[f"Số trừ = số bị trừ − hiệu.", f"{a} − {r} = {b}."])
    other = max(1, min(999, r + rng.choice([-10, -1, 0, 1, 10, 100])))
    sign = sign_of(r, other)
    return dict(type="gapfill", prompt=f"Điền dấu >, <, = : {show(f)} [ ] {other}", answer=[sign], check=("sign", *f, other),
                steps=[f"Tính: {show(f)} = {r}.", f"{r} {sign} {other}."], **base)


ADD_STORIES = [("Trường em có {a} bạn nam và {b} bạn nữ. Trường em có tất cả [ ] bạn.", "bạn"),
               ("Thư viện có {a} quyển truyện và {b} quyển sách khoa học. Thư viện có tất cả [ ] quyển.", "quyển"),
               ("Đàn gà có {a} con, đàn vịt nhiều hơn đàn gà {b} con. Đàn vịt có [ ] con.", "con"),
               ("Buổi sáng cửa hàng bán được {a} kg gạo, buổi chiều bán được {b} kg gạo. Cả ngày bán được [ ] kg gạo.", "kg")]
SUB_STORIES = [("Cửa hàng có {a} quyển vở, đã bán {b} quyển. Cửa hàng còn lại [ ] quyển vở.", "quyển vở"),
               ("Một trang trại có {a} con bò, đã bán đi {b} con. Trang trại còn lại [ ] con bò.", "con bò"),
               ("Khối lớp Hai có {a} học sinh, khối lớp Một ít hơn khối lớp Hai {b} học sinh. Khối lớp Một có [ ] học sinh.", "học sinh"),
               ("Con đường dài {a} m, đội công nhân đã sửa {b} m. Còn [ ] m đường chưa sửa.", "m")]


def word_q(rng: random.Random, op: str, carry: int) -> dict:
    story, unit = rng.choice(ADD_STORIES if op == "+" else SUB_STORIES)
    while True:
        f = make_fact(rng, op, carry)
        a, _, b = f
        r = result(f)
        if "hơn" not in story or b < min(a, r):  # "more/fewer by b": the difference is the small number
            break
    return dict(skills=[skill_of(f)], type="gapfill", prompt=story.format(a=a, b=b), answer=[str(r)], check=("result", *f),
                steps=[f"Làm phép {'cộng' if op == '+' else 'trừ'}: {show(f)}.", *column_steps(*f)[1:], f"Đáp số: {r} {unit}."])


def lesson(op: str | None, carry: int | None) -> dict:
    def pick(maker):
        return lambda rng: maker(rng, op or rng.choice("+-"), rng.randint(0, 1) if carry is None else carry)
    return {1: pick(column_q), 2: pick(practice_q), 3: pick(word_q)}


register("g2-math-b59", 1, lesson("+", 0))
register("g2-math-b60", 1, lesson("+", 1))
register("g2-math-b61", 1, lesson("-", 0))
register("g2-math-b62", 1, lesson("-", 1))
register("g2-math-b63", 1, lesson(None, None))
