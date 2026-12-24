"""Generators for Toán 2, topic 3: Làm quen với khối lượng, dung tích (Bài 15–18)."""
from __future__ import annotations

import random

import svgkit as S
from generators import register
from question_kit import mc_numbers, no_carry_pair, sign_of

ITEMS = ["Quả bí", "Quả dưa", "Túi gạo", "Bao ngô", "Quả mít", "Túi cam"]
CONTAINERS = ["Can nước", "Thùng nước", "Xô nước", "Bình nước"]
MASS = dict(skill="mass-kilogram", unit="kg", word="ki-lô-gam", sacks=("Bao gạo", "Bao ngô"), verb="cân nặng")
CAPACITY = dict(skill="capacity-litre", unit="l", word="lít", sacks=("Thùng thứ nhất", "Thùng thứ hai"), verb="chứa")


def weights_for(rng: random.Random) -> list[int]:
    while True:
        ws = sorted((rng.choice(S.WEIGHTS) for _ in range(rng.randint(1, 3))), reverse=True)
        if sum(ws) <= 12:
            return ws


# ── Level makers shared by kg and l ─────────────────────────────────────────
def picture_question(rng: random.Random, kind: dict) -> dict:
    if kind is MASS:
        item, ws = rng.choice(ITEMS), weights_for(rng)
        total = sum(ws)
        figs = dict(prompt_fig=lambda s: S.scale(s, item, ws, False), solution_fig=lambda s: S.scale(s, item, ws, True))
        prompt = f"Cân thăng bằng. {item} cân nặng bao nhiêu ki-lô-gam?"
        steps = ["Cân thăng bằng thì hai bên nặng bằng nhau.", f"{' + '.join(map(str, ws))} = {total}.", f"{item} nặng {total} kg."]
    else:
        item, total = rng.choice(CONTAINERS), rng.randint(2, 10)
        figs = dict(prompt_fig=lambda s: S.bottles(s, item, total, False), solution_fig=lambda s: S.bottles(s, item, total, True))
        prompt = f"Rót hết {item.lower()} vào các chai 1 l thì được như hình. {item} chứa bao nhiêu lít?"
        steps = ["Mỗi chai chứa 1 l.", f"Có {total} chai, nên được {total} l.", f"{item} chứa {total} l."]
    unit = kind["unit"]
    if rng.random() < .5:
        choices, ans = mc_numbers(rng, total, [total + 1, total - 1, total + 2], unit=unit)
        return dict(skills=[kind["skill"]], type="multiple_choice", prompt=prompt, choices=choices, answer=ans, steps=steps, **figs)
    return dict(skills=[kind["skill"]], type="gapfill", prompt=prompt + f" Trả lời: [ ] {unit}.", answer=[str(total)],
                steps=steps, **figs)


def unit_arithmetic(rng: random.Random, kind: dict) -> dict:
    unit = kind["unit"]
    roll = rng.random()
    if roll < .4:
        a, b = no_carry_pair(rng, "+")
        return dict(skills=[kind["skill"]], type="gapfill", prompt=f"Tính: {a} {unit} + {b} {unit} = [ ] {unit}",
                    answer=[str(a + b)], steps=[f"Cộng các số rồi viết tên đơn vị {unit}.", f"{a} + {b} = {a + b}.",
                                                 f"{a} {unit} + {b} {unit} = {a + b} {unit}."])
    if roll < .8:
        a, b = no_carry_pair(rng, "-")
        return dict(skills=[kind["skill"]], type="gapfill", prompt=f"Tính: {a} {unit} − {b} {unit} = [ ] {unit}",
                    answer=[str(a - b)], steps=[f"Trừ các số rồi viết tên đơn vị {unit}.", f"{a} − {b} = {a - b}.",
                                                 f"{a} {unit} − {b} {unit} = {a - b} {unit}."])
    a, b = rng.sample(range(1, 100), 2)
    s = sign_of(a, b)
    return dict(skills=[kind["skill"]], type="gapfill", prompt=f"Điền dấu >, <, = : {a} {unit} [ ] {b} {unit}",
                answer=[s], steps=["Cùng đơn vị thì so sánh các số.", f"{a} {s} {b}, nên {a} {unit} {s} {b} {unit}."])


def word_problem(rng: random.Random, kind: dict) -> dict:
    unit, word = kind["unit"], kind["word"]
    first, second = kind["sacks"]
    if rng.random() < .5:
        a, b = no_carry_pair(rng, "+")
        return dict(skills=[kind["skill"]], type="gapfill",
                    prompt=f"{first} {kind['verb']} {a} {unit}, {second.lower()} {kind['verb']} {b} {unit}. "
                           f"Hỏi cả hai {kind['verb']} bao nhiêu {word}? Trả lời: [ ] {unit}.",
                    answer=[str(a + b)], steps=["Tìm cả hai thì làm phép cộng.", f"{a} + {b} = {a + b} ({unit}).",
                                                f"Đáp số: {a + b} {unit}."])
    a, b = no_carry_pair(rng, "-")
    more = "nặng hơn" if kind is MASS else "nhiều hơn"
    return dict(skills=[kind["skill"]], type="gapfill",
                prompt=f"{first} {kind['verb']} {a} {unit}, {second.lower()} {kind['verb']} {b} {unit}. "
                       f"Hỏi {first.lower()} {more} {second.lower()} bao nhiêu {word}? Trả lời: [ ] {unit}.",
                answer=[str(a - b)], steps=[f"Muốn biết {more} bao nhiêu, lấy số lớn trừ số bé.",
                                            f"{a} − {b} = {a - b} ({unit}).", f"Đáp số: {a - b} {unit}."])


def two_step(rng: random.Random, kind: dict) -> dict:
    unit, word = kind["unit"], kind["word"]
    a = rng.randint(12, 18)
    b = rng.randint(max(a - 9, 2), 9)
    left = a - b
    c = rng.randint(max(11 - left, 2), 9)
    total = left + c
    if kind is MASS:
        prompt = (f"Cửa hàng có {a} kg đường. Buổi sáng bán {b} kg, buổi chiều nhập thêm {c} kg. "
                  f"Hỏi cuối ngày cửa hàng có bao nhiêu {word} đường? Trả lời: [ ] kg.")
    else:
        prompt = (f"Can to có {a} l nước. Mẹ rót ra {b} l để tưới cây, sau đó đổ thêm {c} l nước vào can. "
                  f"Hỏi lúc này can to có bao nhiêu {word} nước? Trả lời: [ ] l.")
    return dict(skills=[kind["skill"]], type="gapfill", prompt=prompt, answer=[str(total)],
                steps=[f"Bước 1 – bớt đi: {a} − {b} = {left} ({unit}).", f"Bước 2 – thêm vào: {left} + {c} = {total} ({unit}).",
                       f"Đáp số: {total} {unit}."],
                solution_fig=lambda s: S.operation_chain(s, a, [-b, c], True))


def for_kind(fn, kind: dict):
    return lambda rng: fn(rng, kind)


def either(fn):
    return lambda rng: fn(rng, rng.choice([MASS, CAPACITY]))


register("g2-math-b15", 1, {1: for_kind(picture_question, MASS), 2: for_kind(unit_arithmetic, MASS),
                            3: for_kind(word_problem, MASS)})
register("g2-math-b16", 1, {1: for_kind(picture_question, CAPACITY), 2: for_kind(unit_arithmetic, CAPACITY),
                            3: for_kind(word_problem, CAPACITY)})
register("g2-math-b17", 1, {1: either(picture_question), 2: either(unit_arithmetic), 3: either(word_problem)})
register("g2-math-b18", 1, {1: either(picture_question), 2: either(word_problem), 3: either(two_step)})
