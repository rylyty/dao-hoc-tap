"""Generators for Toán 2, topic 2: Phép cộng, phép trừ trong phạm vi 20 (Bài 7–14)."""
from __future__ import annotations

import random

import svgkit as S
from generators import register
from question_kit import mc_numbers

NAMES = ["An", "Bình", "Mai", "Hà", "Nam", "Lan", "Minh", "Hoa", "Khôi", "Ngân"]
THINGS = ["quyển vở", "bông hoa", "quả cam", "viên bi", "cái kẹo", "con tem", "chiếc lá", "quả bóng"]


def crossing_pair(rng: random.Random, low: int = 2) -> tuple[int, int]:
    """Two one-digit numbers whose sum crosses 10 (11–18)."""
    while True:
        a, b = rng.randint(low, 9), rng.randint(low, 9)
        if a + b > 10:
            return a, b


def make_ten_steps(a: int, b: int) -> list[str]:
    big, small = max(a, b), min(a, b)
    need = 10 - big
    steps = [] if a >= b else [f"Đổi chỗ hai số: {a} + {b} = {big} + {small}."]
    return steps + [f"{big} cần thêm {need} để được 10.", f"Tách {small} = {need} + {small - need}.",
                    f"{big} + {small} = 10 + {small - need} = {a + b}."]


# ── Bài 7: Phép cộng (qua 10) trong phạm vi 20 ─────────────────────────────
B07_SKILLS = ["addition-within-20-bridging-10"]


def b07_level1(rng: random.Random) -> dict:
    a = rng.randint(6, 9)
    b = rng.randint(11 - a, 9)
    r = a + b
    figs = dict(prompt_fig=lambda s: S.make_ten(s, a, b, False), solution_fig=lambda s: S.make_ten(s, a, b, True))
    if rng.random() < .5:
        choices, ans = mc_numbers(rng, r, [r - 1, 10 + b, r + 1])
        return dict(skills=B07_SKILLS, type="multiple_choice", prompt=f"Đếm các chấm tròn. {a} + {b} bằng bao nhiêu?",
                    choices=choices, answer=ans, steps=make_ten_steps(a, b), **figs)
    return dict(skills=B07_SKILLS, type="gapfill", prompt=f"Gộp cho đủ 10 rồi tính: {a} + {b} = [ ]",
                answer=[str(r)], steps=make_ten_steps(a, b), **figs)


def b07_level2(rng: random.Random) -> dict:
    a, b = crossing_pair(rng)
    r = a + b
    if rng.random() < .5:
        return dict(skills=B07_SKILLS, type="gapfill", prompt=f"Tính: {a} + {b} = [ ]", answer=[str(r)],
                    steps=make_ten_steps(a, b))
    return dict(skills=B07_SKILLS, type="gapfill", prompt=f"Điền số thích hợp: {a} + [ ] = {r}", answer=[str(b)],
                steps=[f"Tìm số cộng với {a} được {r}.", f"{r} − {a} = {b}.", f"Thử lại: {a} + {b} = {r}."])


def b07_level3(rng: random.Random) -> dict:
    a, b = crossing_pair(rng, low=3)
    x, y = rng.sample(NAMES, 2)
    thing = rng.choice(THINGS)
    r = a + b
    return dict(skills=B07_SKILLS, type="gapfill",
                prompt=f"{x} có {a} {thing}. {y} cho {x} thêm {b} {thing}. Hỏi {x} có tất cả bao nhiêu {thing}? "
                       f"Trả lời: [ ] {thing}.",
                answer=[str(r)],
                steps=["Thêm vào thì làm phép cộng.", f"{a} + {b} = {r}.", f"{x} có tất cả {r} {thing}."])


register("g2-math-b07", 1, {1: b07_level1, 2: b07_level2, 3: b07_level3})
