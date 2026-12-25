"""Generators for Toán 2, topic 4: Phép cộng, phép trừ (có nhớ) trong phạm vi 100 (Bài 19–24).

Every fact really carries (ones add up to 10 or more) or borrows (the ones digit on top is the smaller one), and
every result stays within 0–100. A spec's `facts` lists the sums it asks, for the tests; the package ignores it.
"""
from __future__ import annotations

import random

import svgkit as S
from generators import register
from question_kit import mc_numbers, sign_of

ADD = "addition-within-100-with-carry"
SUB = "subtraction-within-100-with-borrow"
NAMES = ["An", "Bình", "Mai", "Hà", "Nam", "Lan", "Minh", "Hương"]  # no "Hoa": "Hoa có 8 bông hoa" reads oddly
THINGS = ["quả cam", "viên bi", "bông hoa", "quyển truyện", "cái kẹo", "con tem"]
SHOP_ITEMS = ["quyển vở", "hộp sữa", "cái bánh", "chiếc bút chì"]
Fact = tuple[int, str, int]


# ── Facts ───────────────────────────────────────────────────────────────────
def carry_add(rng: random.Random, one_digit: bool) -> Fact:
    while True:
        a = rng.randint(11, 89)
        b = rng.randint(2, 9) if one_digit else rng.randint(11, 89)
        if a % 10 + b % 10 >= 10 and a + b <= 100:
            return a, "+", b


def borrow_sub(rng: random.Random, one_digit: bool) -> Fact:
    while True:
        a = rng.randint(11, 99)
        b = rng.randint(2, 9) if one_digit else rng.randint(11, 89)
        if a % 10 < b % 10 and a - b >= 0 and (one_digit or b // 10 < a // 10):
            return a, "-", b


def fact_for(rng: random.Random, op: str, one_digit: bool | None) -> Fact:
    digits = rng.random() < .5 if one_digit is None else one_digit
    return carry_add(rng, digits) if op == "+" else borrow_sub(rng, digits)


def result(f: Fact) -> int:
    a, op, b = f
    return a + b if op == "+" else a - b


def show(f: Fact) -> str:
    a, op, b = f
    return f"{a} {'+' if op == '+' else '−'} {b}"


def skill_of(op: str) -> str:
    return ADD if op == "+" else SUB


def column_steps(f: Fact) -> list[str]:
    a, op, b = f
    au, at, bu, bt = a % 10, a // 10, b % 10, b // 10
    if op == "+":
        ones = au + bu
        tens = at + bt + 1
        return [f"Đặt tính thẳng cột, cộng từ phải sang trái.",
                f"Hàng đơn vị: {au} + {bu} = {ones}, viết {ones % 10}, nhớ 1.",
                f"Hàng chục: {at} + {bt} = {at + bt}, thêm 1 bằng {tens}, viết {tens}." if bt else
                f"Hàng chục: {at} thêm 1 bằng {tens}, viết {tens}.",
                f"Vậy {show(f)} = {result(f)}."]
    tens = at - bt - 1
    return ["Đặt tính thẳng cột, trừ từ phải sang trái.",
            f"Hàng đơn vị: {au} không trừ được {bu}, lấy {au + 10} trừ {bu} bằng {au + 10 - bu}, viết {au + 10 - bu}, nhớ 1.",
            f"Hàng chục: {bt} thêm 1 bằng {bt + 1}, {at} trừ {bt + 1} bằng {tens}, {write(tens)}." if bt else
            f"Hàng chục: {at} trừ 1 bằng {tens}, {write(tens)}.",
            f"Vậy {show(f)} = {result(f)}."]


def write(tens: int) -> str:
    """A 0 in the tens column of the result is not written (53 − 45 = 8, not 08)."""
    return f"viết {tens}" if tens else "không viết"


def column_figs(f: Fact) -> dict:
    a, op, b = f
    return dict(prompt_fig=lambda s: S.column_arith(s, [(a, op, b)], False),
                solution_fig=lambda s: S.column_arith(s, [(a, op, b)], True))


# ── Level 1: column sums with the picture ───────────────────────────────────
def column_question(rng: random.Random, op: str | None, one_digit: bool | None) -> dict:
    f = fact_for(rng, op or rng.choice("+-"), one_digit)
    r = result(f)
    base = dict(skills=[skill_of(f[1])], steps=column_steps(f), facts=[f], **column_figs(f))
    if rng.random() < .4:
        forgot = r - 10 if f[1] == "+" else r + 10  # the answer without the carried 1
        choices, ans = mc_numbers(rng, r, [forgot, r + 1, r - 1])
        return dict(type="multiple_choice", prompt=f"Đặt tính rồi tính: {show(f)} = ?", choices=choices, answer=ans, **base)
    return dict(type="gapfill", prompt=f"Đặt tính rồi tính: {show(f)} = [ ]", answer=[str(r)], **base)


# ── Level 2: horizontal sums, missing numbers, comparisons ──────────────────
def practice_question(rng: random.Random, op: str | None, one_digit: bool | None, missing: bool = False) -> dict:
    """`missing` allows "a − [ ] = r" style questions: only once two-digit borrowing has been taught (Bài 23)."""
    f = fact_for(rng, op or rng.choice("+-"), one_digit)
    a, o, b = f
    r = result(f)
    skills = [skill_of(o)]
    roll = rng.random()
    if roll < .4:
        return dict(skills=skills, type="gapfill", prompt=f"Tính: {show(f)} = [ ]", answer=[str(r)],
                    steps=column_steps(f), facts=[f])
    if roll < .7:
        c = r + rng.choice([-2, -1, 0, 1, 2])
        if not 0 <= c <= 100:
            c = r
        s = sign_of(r, c)
        return dict(skills=skills, type="gapfill", prompt=f"Điền dấu >, <, = : {show(f)} [ ] {c}", answer=[s],
                    steps=[f"Tính trước: {show(f)} = {r}.", f"So sánh: {r} {s} {c}.", f"Vậy {show(f)} {s} {c}."], facts=[f])
    if not missing:
        word = "tổng" if o == "+" else "hiệu"
        return dict(skills=skills, type="gapfill", prompt=f"Tìm {word} của {a} và {b}. Trả lời: [ ]", answer=[str(r)],
                    steps=[f"Tìm {word} thì làm phép {'cộng' if o == '+' else 'trừ'}.", *column_steps(f)[1:]], facts=[f])
    if o == "+":  # a + [ ] = r is solved by r − a: a two-digit subtraction with borrowing
        return dict(skills=skills, type="gapfill", prompt=f"Số? {a} + [ ] = {r}", answer=[str(b)],
                    steps=[f"Số cần tìm là số hạng: lấy tổng trừ số hạng kia.", f"{r} − {a} = {b}.", f"Vậy {a} + {b} = {r}."],
                    facts=[f])
    return dict(skills=skills, type="gapfill", prompt=f"Số? {a} − [ ] = {r}", answer=[str(b)],
                steps=["Số cần tìm là số trừ: lấy số bị trừ trừ đi hiệu.", f"{a} − {r} = {b}.", f"Vậy {a} − {b} = {r}."], facts=[f])


# ── Level 3: word problems ──────────────────────────────────────────────────
def word_question(rng: random.Random, op: str | None, one_digit: bool | None) -> dict:
    op = op or rng.choice("+-")
    f = fact_for(rng, op, one_digit)
    a, o, b = f
    r = result(f)
    name, other = rng.sample(NAMES, 2)
    thing = rng.choice(THINGS)
    skills = [skill_of(o)]
    if o == "+" and rng.random() < .5:
        prompt = f"{name} có {a} {thing}, {other} có {b} {thing}. Hỏi cả hai bạn có bao nhiêu {thing}? Trả lời: [ ] {thing}."
        steps = ["Tìm cả hai bạn thì làm phép cộng.", f"{show(f)} = {r} ({thing}).", f"Đáp số: {r} {thing}."]
        return dict(skills=skills, type="gapfill", prompt=prompt, answer=[str(r)], steps=steps, facts=[f])
    if o == "+":
        prompt = (f"{name} có {a} {thing}. {other} có nhiều hơn {name} {b} {thing}. "
                  f"Hỏi {other} có bao nhiêu {thing}? Trả lời: [ ] {thing}.")
        steps = [f"Nhiều hơn thì làm phép cộng.", f"{show(f)} = {r} ({thing}).", f"Đáp số: {r} {thing}."]
        return dict(skills=skills, type="gapfill", prompt=prompt, answer=[str(r)], steps=steps, facts=[f],
                    solution_fig=lambda s: S.bar_model(s, a, b, True, (name, other), "", True))
    if rng.random() < .5:
        prompt = f"{name} có {a} {thing}, {name} cho bạn {b} {thing}. Hỏi {name} còn lại bao nhiêu {thing}? Trả lời: [ ] {thing}."
        steps = ["Cho bớt đi thì làm phép trừ.", f"{show(f)} = {r} ({thing}).", f"Đáp số: {r} {thing}."]
        return dict(skills=skills, type="gapfill", prompt=prompt, answer=[str(r)], steps=steps, facts=[f])
    if r == 0:
        return word_question(rng, "-", one_digit)
    prompt = (f"{name} có {a} {thing}. {other} có ít hơn {name} {b} {thing}. "
              f"Hỏi {other} có bao nhiêu {thing}? Trả lời: [ ] {thing}.")
    steps = ["Ít hơn thì làm phép trừ.", f"{show(f)} = {r} ({thing}).", f"Đáp số: {r} {thing}."]
    return dict(skills=skills, type="gapfill", prompt=prompt, answer=[str(r)], steps=steps, facts=[f],
                solution_fig=lambda s: S.bar_model(s, a, b, False, (name, other), "", True))


def two_step_add(rng: random.Random) -> dict:
    """Two additions in a row, the second one carrying: a + b + c."""
    while True:
        a, b = rng.randint(10, 40), rng.randint(10, 30)
        c = rng.randint(2, 29)
        if (a + b) % 10 + c % 10 >= 10 and a + b + c <= 100:
            break
    total = a + b + c
    thing = rng.choice(SHOP_ITEMS)
    prompt = (f"Ngày thứ nhất cửa hàng bán {a} {thing}, ngày thứ hai bán {b} {thing}, ngày thứ ba bán {c} {thing}. "
              f"Hỏi cả ba ngày bán bao nhiêu {thing}? Trả lời: [ ] {thing}.")
    return dict(skills=[ADD], type="gapfill", prompt=prompt, answer=[str(total)], facts=[(a + b, "+", c)],
                steps=[f"Cộng hai ngày đầu: {a} + {b} = {a + b}.", f"Cộng thêm ngày thứ ba: {a + b} + {c} = {total}.",
                       f"Đáp số: {total} {thing}."],
                solution_fig=lambda s: S.operation_chain(s, a, [b, c], True))


def levels(op: str | None, one_digit: bool | None, extra=None, missing: bool = False) -> dict:
    third = (lambda rng: extra(rng) if extra and rng.random() < .3 else word_question(rng, op, one_digit))
    return {1: lambda rng: column_question(rng, op, one_digit),
            2: lambda rng: practice_question(rng, op, one_digit, missing),
            3: third}


register("g2-math-b19", 1, levels("+", True))
register("g2-math-b20", 1, levels("+", False))
register("g2-math-b21", 1, levels("+", None, two_step_add))
register("g2-math-b22", 1, levels("-", True))
register("g2-math-b23", 1, levels("-", False, missing=True))
register("g2-math-b24", 1, levels(None, None, missing=True))
