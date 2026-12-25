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




def crossing_sub(rng: random.Random) -> tuple[int, int]:
    """a − b with a in 11–18 and b one digit bigger than a's ones (crosses 10)."""
    a = rng.randint(11, 18)
    b = rng.randint(a - 9, 9)
    b = max(b, a - 10 + 1)
    return a, b


def take_away_steps(a: int, b: int) -> list[str]:
    first = a - 10
    return [f"Tách {b} = {first} + {b - first}.", f"{a} − {first} = 10.", f"10 − {b - first} = {a - b}.",
            f"Vậy {a} − {b} = {a - b}."]


def distinct_results(rng: random.Random, make, k: int = 4) -> list[tuple[int, int, int]]:
    found: dict[int, tuple[int, int, int]] = {}
    while len(found) < k:
        x, y, r = make(rng)
        found.setdefault(r, (x, y, r))
    facts = list(found.values())
    rng.shuffle(facts)
    return facts


def add_fact(rng: random.Random) -> tuple[int, int, int]:
    a, b = crossing_pair(rng)
    return a, b, a + b


def sub_fact(rng: random.Random) -> tuple[int, int, int]:
    a, b = crossing_sub(rng)
    return a, b, a - b


# ── Bài 8: Bảng cộng (qua 10) ─────────────────────────────────────────────
B08_SKILLS = ["addition-facts-to-20"]


def b08_level1(rng: random.Random) -> dict:
    a, b = crossing_pair(rng)
    r = a + b
    choices, ans = mc_numbers(rng, r, [r - 1, r + 1, r - 10], limit=20)
    return dict(skills=B08_SKILLS, type="multiple_choice", prompt=f"Tính nhẩm: {a} + {b} = ?", choices=choices,
                answer=ans, steps=make_ten_steps(a, b), prompt_fig=lambda s: S.make_ten(s, max(a, b), min(a, b), False),
                solution_fig=lambda s: S.make_ten(s, max(a, b), min(a, b), True))


def b08_level2(rng: random.Random) -> dict:
    facts = distinct_results(rng, add_fact)
    target = facts[0][2]
    rng.shuffle(facts)
    exprs = [f"{x} + {y}" for x, y, _ in facts]
    return dict(skills=B08_SKILLS, type="multiple_choice", prompt=f"Phép tính nào có kết quả bằng {target}?",
                choices=exprs, answer=[r for _, _, r in facts].index(target),
                steps=[f"{e} = {r}" for e, (_, _, r) in zip(exprs, facts)] + [f"Phép tính có kết quả {target} là "
                                                                             f"{exprs[[r for _, _, r in facts].index(target)]}."])


def b08_level3(rng: random.Random) -> dict:
    (x, y, r1), (m, n, r2) = distinct_results(rng, add_fact, 2) if rng.random() < .7 else [add_fact(rng)] * 2
    sign = ">" if r1 > r2 else "<" if r1 < r2 else "="
    return dict(skills=B08_SKILLS, type="gapfill", prompt=f"Điền dấu >, <, = : {x} + {y} [ ] {m} + {n}", answer=[sign],
                steps=[f"{x} + {y} = {r1}.", f"{m} + {n} = {r2}.", f"{r1} {sign} {r2}, nên {x} + {y} {sign} {m} + {n}."])


# ── Bài 9: Bài toán về thêm, bớt một số đơn vị ─────────────────────────────
B09_SKILLS = ["word-problem-add-take-away"]
BIRDS = [("Trên cành có", "con chim", "bay đi"), ("Trong đĩa có", "cái bánh", "được ăn hết"),
         ("Trong bể có", "con cá", "được vớt ra"), ("Trên bàn có", "quả táo", "được lấy đi")]


def b09_level1(rng: random.Random) -> dict:
    if rng.random() < .5:
        a, b = crossing_sub(rng)
        place, thing, gone = rng.choice(BIRDS)
        return dict(skills=B09_SKILLS, type="gapfill",
                    prompt=f"{place} {a} {thing}, {b} {thing} {gone}. Hỏi còn lại bao nhiêu {thing}? Trả lời: [ ] {thing}.",
                    answer=[str(a - b)], steps=["Bớt đi thì làm phép trừ."] + take_away_steps(a, b),
                    prompt_fig=lambda s: S.take_away(s, a, b, False), solution_fig=lambda s: S.take_away(s, a, b, True))
    a = rng.randint(6, 9)
    b = rng.randint(11 - a, 9)
    x = rng.choice(NAMES)
    thing = rng.choice(THINGS)
    return dict(skills=B09_SKILLS, type="gapfill",
                prompt=f"{x} có {a} {thing}, mẹ cho thêm {b} {thing}. Hỏi {x} có tất cả bao nhiêu {thing}? Trả lời: [ ] {thing}.",
                answer=[str(a + b)], steps=["Thêm vào thì làm phép cộng."] + make_ten_steps(a, b),
                prompt_fig=lambda s: S.make_ten(s, a, b, False), solution_fig=lambda s: S.make_ten(s, a, b, True))


def b09_level2(rng: random.Random) -> dict:
    if rng.random() < .5:
        a, b = crossing_sub(rng)
        x = rng.choice(NAMES)
        thing = rng.choice(THINGS)
        return dict(skills=B09_SKILLS, type="gapfill",
                    prompt=f"{x} có {a} {thing}, {x} cho bạn {b} {thing}. Hỏi {x} còn lại bao nhiêu {thing}? Trả lời: [ ] {thing}.",
                    answer=[str(a - b)], steps=["Cho bạn là bớt đi, làm phép trừ.", f"{a} − {b} = {a - b}.",
                                                f"{x} còn lại {a - b} {thing}."])
    a, b = crossing_pair(rng, low=3)
    x = rng.choice(NAMES)
    thing = rng.choice(THINGS)
    return dict(skills=B09_SKILLS, type="gapfill",
                prompt=f"{x} có {a} {thing}, {x} mua thêm {b} {thing}. Hỏi {x} có tất cả bao nhiêu {thing}? Trả lời: [ ] {thing}.",
                answer=[str(a + b)], steps=["Mua thêm là thêm vào, làm phép cộng.", f"{a} + {b} = {a + b}.",
                                            f"{x} có tất cả {a + b} {thing}."])


def b09_level3(rng: random.Random) -> dict:
    start = rng.randint(5, 9)
    add = rng.randint(11 - start, 9)
    mid = start + add
    sub = rng.randint(max(mid - 9, 2), 9)
    end = mid - sub
    return dict(skills=B09_SKILLS, type="gapfill",
                prompt=f"Trên xe buýt có {start} người. Đến bến, có thêm {add} người lên xe, rồi {sub} người xuống xe. "
                       f"Hỏi trên xe còn bao nhiêu người? Trả lời: [ ] người.",
                answer=[str(end)],
                steps=[f"Lên xe là thêm vào: {start} + {add} = {mid}.", f"Xuống xe là bớt đi: {mid} − {sub} = {end}.",
                       f"Trên xe còn {end} người."],
                solution_fig=lambda s: S.operation_chain(s, start, [add, -sub], True))


# ── Bài 11: Phép trừ (qua 10) trong phạm vi 20 ─────────────────────────────
B11_SKILLS = ["subtraction-within-20-bridging-10"]


def b11_level1(rng: random.Random) -> dict:
    a, b = crossing_sub(rng)
    r = a - b
    figs = dict(prompt_fig=lambda s: S.take_away(s, a, b, False), solution_fig=lambda s: S.take_away(s, a, b, True))
    if rng.random() < .5:
        choices, ans = mc_numbers(rng, r, [r + 1, r - 1, a - 10], limit=20)
        return dict(skills=B11_SKILLS, type="multiple_choice", prompt=f"Gạch bớt rồi đếm: {a} − {b} bằng bao nhiêu?",
                    choices=choices, answer=ans, steps=take_away_steps(a, b), **figs)
    return dict(skills=B11_SKILLS, type="gapfill", prompt=f"Bớt cho đủ 10 rồi tính: {a} − {b} = [ ]", answer=[str(r)],
                steps=take_away_steps(a, b), **figs)


def b11_level2(rng: random.Random) -> dict:
    a, b = crossing_sub(rng)
    r = a - b
    if rng.random() < .5:
        return dict(skills=B11_SKILLS, type="gapfill", prompt=f"Tính: {a} − {b} = [ ]", answer=[str(r)],
                    steps=take_away_steps(a, b))
    return dict(skills=B11_SKILLS, type="gapfill", prompt=f"Điền số thích hợp: {a} − [ ] = {r}", answer=[str(b)],
                steps=[f"Số cần tìm = {a} − {r}.", f"{a} − {r} = {b}.", f"Thử lại: {a} − {b} = {r}."])


def b11_level3(rng: random.Random) -> dict:
    a, b = crossing_sub(rng)
    x = rng.choice(NAMES)
    thing = rng.choice(THINGS)
    return dict(skills=B11_SKILLS, type="gapfill",
                prompt=f"{x} có {a} {thing}. {x} đã dùng {b} {thing}. Hỏi {x} còn bao nhiêu {thing}? Trả lời: [ ] {thing}.",
                answer=[str(a - b)], steps=["Đã dùng là bớt đi, làm phép trừ.", f"{a} − {b} = {a - b}.",
                                            f"{x} còn {a - b} {thing}."])


# ── Bài 12: Bảng trừ (qua 10) ─────────────────────────────────────────────
B12_SKILLS = ["subtraction-facts-to-20"]


def b12_level1(rng: random.Random) -> dict:
    a, b = crossing_sub(rng)
    r = a - b
    choices, ans = mc_numbers(rng, r, [r + 1, r - 1, a - 10], limit=20)
    return dict(skills=B12_SKILLS, type="multiple_choice", prompt=f"Tính nhẩm: {a} − {b} = ?", choices=choices,
                answer=ans, steps=take_away_steps(a, b), prompt_fig=lambda s: S.take_away(s, a, b, False),
                solution_fig=lambda s: S.take_away(s, a, b, True))


def b12_level2(rng: random.Random) -> dict:
    facts = distinct_results(rng, sub_fact)
    smallest = rng.random() < .5
    results = [r for _, _, r in facts]
    pick = min(results) if smallest else max(results)
    exprs = [f"{x} − {y}" for x, y, _ in facts]
    word = "bé" if smallest else "lớn"
    return dict(skills=B12_SKILLS, type="multiple_choice", prompt=f"Phép tính nào có kết quả {word} nhất?",
                choices=exprs, answer=results.index(pick),
                steps=[f"{e} = {r}" for e, r in zip(exprs, results)] + [f"Kết quả {word} nhất là {pick}."])


def b12_level3(rng: random.Random) -> dict:
    (x, y, r1), (m, n, r2) = distinct_results(rng, sub_fact, 2)
    sign = ">" if r1 > r2 else "<"
    return dict(skills=B12_SKILLS, type="gapfill", prompt=f"Điền dấu >, <, = : {x} − {y} [ ] {m} − {n}", answer=[sign],
                steps=[f"{x} − {y} = {r1}.", f"{m} − {n} = {r2}.", f"{r1} {sign} {r2}, nên {x} − {y} {sign} {m} − {n}."])


# ── Bài 13: Bài toán về nhiều hơn, ít hơn một số đơn vị ─────────────────────
B13_SKILLS = ["word-problem-more-less"]
PAIRS = [(("Tổ Một", "Tổ Hai"), "bạn"), (("Cây cam", "Cây bưởi"), "quả"), (("Hộp xanh", "Hộp đỏ"), "chiếc bút"),
         (("Bình", "An"), "viên bi")]


def more_less_numbers(rng: random.Random, more: bool, small: bool) -> tuple[int, int, int]:
    if more:
        base = rng.randint(3, 9) if small else rng.randint(6, 9)
        d = rng.randint(1, 9 - base + 9) if small else rng.randint(11 - base, 9)
        d = min(d, 20 - base)
        return base, d, base + d
    base = rng.randint(8, 18) if small else rng.randint(11, 18)
    d = rng.randint(1, base - 1) if small else rng.randint(max(base - 9, 2), 9)
    return base, d, base - d


def b13_level1(rng: random.Random) -> dict:
    more = rng.random() < .5
    base, d, other = more_less_numbers(rng, more, small=True)
    labels, unit = rng.choice(PAIRS)
    word = "nhiều" if more else "ít"
    choices, ans = mc_numbers(rng, other, [base - d if more else base + d, d, other + 1], limit=20)
    return dict(skills=B13_SKILLS, type="multiple_choice",
                prompt=f"{labels[0]} có {base} {unit}. {labels[1]} có {word} hơn {labels[0]} {d} {unit}. "
                       f"Hỏi {labels[1]} có bao nhiêu {unit}?",
                choices=[f"{c} {unit}" for c in choices], answer=ans,
                steps=[f"{word.capitalize()} hơn thì làm phép {'cộng' if more else 'trừ'}.",
                       f"{base} {'+' if more else '−'} {d} = {other}.", f"{labels[1]} có {other} {unit}."],
                prompt_fig=lambda s: S.bar_model(s, base, d, more, labels, unit, False),
                solution_fig=lambda s: S.bar_model(s, base, d, more, labels, unit, True))


def b13_level2(rng: random.Random) -> dict:
    more = rng.random() < .5
    base, d, other = more_less_numbers(rng, more, small=False)
    labels, unit = rng.choice(PAIRS)
    word = "nhiều" if more else "ít"
    return dict(skills=B13_SKILLS, type="gapfill",
                prompt=f"{labels[0]} có {base} {unit}. {labels[1]} có {word} hơn {labels[0]} {d} {unit}. "
                       f"Hỏi {labels[1]} có bao nhiêu {unit}? Trả lời: [ ] {unit}.",
                answer=[str(other)],
                steps=[f"{word.capitalize()} hơn thì làm phép {'cộng' if more else 'trừ'}.",
                       f"{base} {'+' if more else '−'} {d} = {other}.", f"{labels[1]} có {other} {unit}."])


def b13_level3(rng: random.Random) -> dict:
    """Reverse problem: the bigger amount is given; find the smaller one."""
    small = rng.randint(4, 9)
    d = rng.randint(11 - small, 9)
    big = small + d
    labels, unit = rng.choice(PAIRS)
    return dict(skills=B13_SKILLS, type="gapfill",
                prompt=f"{labels[1]} có {big} {unit}, nhiều hơn {labels[0]} {d} {unit}. "
                       f"Hỏi {labels[0]} có bao nhiêu {unit}? Trả lời: [ ] {unit}.",
                answer=[str(small)],
                steps=[f"{labels[1]} nhiều hơn, nên {labels[0]} ít hơn {labels[1]} {d} {unit}.",
                       f"{big} − {d} = {small}.", f"{labels[0]} có {small} {unit}."],
                solution_fig=lambda s: S.bar_model(s, big, d, False, (labels[1], labels[0]), unit, True))


# ── Practice lessons ────────────────────────────────────────────────────────
def mixed(*fns_by_level: dict[int, list]):
    return {level: (lambda fns: lambda rng: rng.choice(fns)(rng))(fns) for level, fns in fns_by_level[0].items()}


B10_MIX = {1: [b07_level1, b08_level1, b09_level1], 2: [b07_level2, b08_level2, b09_level2],
           3: [b07_level3, b08_level3, b09_level3]}
B14_MIX = {1: [b07_level1, b08_level1, b09_level1, b11_level1, b12_level1, b13_level1],
           2: [b07_level2, b08_level2, b09_level2, b11_level2, b12_level2, b13_level2],
           3: [b07_level3, b08_level3, b09_level3, b11_level3, b12_level3, b13_level3]}

register("g2-math-b07", 1, {1: b07_level1, 2: b07_level2, 3: b07_level3})
register("g2-math-b08", 2, {1: b08_level1, 2: b08_level2, 3: b08_level3})
register("g2-math-b09", 1, {1: b09_level1, 2: b09_level2, 3: b09_level3})
register("g2-math-b10", 2, mixed(B10_MIX))
register("g2-math-b11", 1, {1: b11_level1, 2: b11_level2, 3: b11_level3})
register("g2-math-b12", 2, {1: b12_level1, 2: b12_level2, 3: b12_level3})
register("g2-math-b13", 1, {1: b13_level1, 2: b13_level2, 3: b13_level3})
register("g2-math-b14", 2, mixed(B14_MIX))
