"""Generators for Toán 2, topic 1: Ôn tập và bổ sung (Bài 1–6)."""
from __future__ import annotations

import random

import svgkit as S
from generators import register
from question_kit import mc_numbers, no_carry_pair, sign_of

NAMES = ["An", "Bình", "Mai", "Hà", "Nam", "Lan", "Minh", "Hoa", "Khôi", "Ngân"]
THINGS = ["quyển vở", "bông hoa", "quả cam", "viên bi", "cái kẹo", "con tem", "chiếc lá", "quả bóng"]
GROUPS = [("Lớp 2A", "Lớp 2B", "bạn"), ("Tổ Một", "Tổ Hai", "bạn"), ("Vườn nhà Mai", "Vườn nhà Nam", "cây"),
          ("Giỏ xanh", "Giỏ đỏ", "quả")]


def op_line(a: int, op: str, b: int) -> str:
    return f"{a} {'+' if op == '+' else '−'} {b} = {a + b if op == '+' else a - b}"


# ── Bài 1: Ôn tập các số đến 100 ────────────────────────────────────────────
def b01_level1(rng: random.Random) -> dict:
    t, u = rng.randint(1, 9), rng.randint(0, 9)
    n = 10 * t + u
    fig = dict(prompt_fig=lambda s: S.place_value(s, t, u, solved=False), solution_fig=lambda s: S.place_value(s, t, u))
    steps = [f"{t} chục là {10 * t}.", f"{10 * t} và {u} đơn vị là {n}.", f"Số {n} gồm {t} chục và {u} đơn vị."]
    if rng.random() < .5:
        wrong = [10 * u + t if u else n + 1, 10 * t, n + 10]
        choices, ans = mc_numbers(rng, n, wrong)
        return dict(skills=["numbers-to-100"], type="multiple_choice",
                    prompt=f"Số gồm {t} chục và {u} đơn vị được viết là:", choices=choices, answer=ans, steps=steps, **fig)
    return dict(skills=["numbers-to-100"], type="gapfill", prompt=f"Số {n} gồm [ ] chục và [ ] đơn vị.",
                answer=[str(t), str(u)], steps=steps, **fig)


def b01_level2(rng: random.Random) -> dict:
    a, b = rng.sample(range(10, 100), 2)
    if rng.random() < .25:
        b = a
    s = sign_of(a, b)
    why = ("Hai số bằng nhau." if a == b else
           f"So sánh hàng chục: {a // 10} và {b // 10}." if a // 10 != b // 10 else
           f"Hàng chục bằng nhau ({a // 10}), so sánh hàng đơn vị: {a % 10} và {b % 10}.")
    return dict(skills=["compare-numbers-to-100"], type="gapfill", prompt=f"Điền dấu >, <, = : {a} [ ] {b}",
                answer=[s], steps=[why, f"Vậy {a} {s} {b}."])


def b01_level3(rng: random.Random) -> dict:
    nums = rng.sample(range(10, 100), 4)
    if rng.random() < .5:
        order = sorted(nums)
        word, rule = "từ bé đến lớn", "Số nào có hàng chục bé hơn thì bé hơn; hàng chục bằng nhau thì so hàng đơn vị."
    else:
        order = sorted(nums, reverse=True)
        word, rule = "từ lớn đến bé", "Số nào có hàng chục lớn hơn thì lớn hơn; hàng chục bằng nhau thì so hàng đơn vị."
    return dict(skills=["compare-numbers-to-100"], type="gapfill",
                prompt=f"Sắp xếp các số {', '.join(map(str, nums))} theo thứ tự {word}: [ ], [ ], [ ], [ ]",
                answer=[str(n) for n in order], steps=[rule, f"Thứ tự {word}: {', '.join(map(str, order))}."])


# ── Bài 2: Tia số. Số liền trước, số liền sau ────────────────────────────────
def b02_level1(rng: random.Random) -> dict:
    n = rng.randint(3, 98)
    after = rng.random() < .5
    target = n + 1 if after else n - 1
    word = "liền sau" if after else "liền trước"
    steps = [f"Số {word} {'lớn hơn' if after else 'bé hơn'} số đã cho 1 đơn vị.",
             f"{n} {'+' if after else '−'} 1 = {target}.", f"Số {word} của {n} là {target}."]
    fig = dict(prompt_fig=lambda s: S.number_line(s, n, target, solved=False), solution_fig=lambda s: S.number_line(s, n, target))
    if rng.random() < .5:
        choices, ans = mc_numbers(rng, target, [n - 1 if after else n + 1, n, n + 10 if after else n - 10])
        return dict(skills=["predecessor-successor"], type="multiple_choice", prompt=f"Số {word} của số {n} là:",
                    choices=choices, answer=ans, steps=steps, **fig)
    return dict(skills=["predecessor-successor"], type="gapfill", prompt=f"Số {word} của {n} là [ ].",
                answer=[str(target)], steps=steps, **fig)


def b02_level2(rng: random.Random) -> dict:
    start = rng.randint(0, 94)
    seq = list(range(start, start + 6))
    hide = sorted(rng.sample(range(1, 6), 2))
    shown = ", ".join("[ ]" if i in hide else str(v) for i, v in enumerate(seq))
    return dict(skills=["number-line"], type="gapfill", prompt=f"Viết số còn thiếu trên tia số: {shown}",
                answer=[str(seq[i]) for i in hide],
                steps=["Trên tia số, mỗi số hơn số đứng trước nó 1 đơn vị.", "Dãy số: " + ", ".join(map(str, seq)) + "."])


def b02_level3(rng: random.Random) -> dict:
    if rng.random() < .5:
        start = rng.randint(0, 5) * 10
        seq = [start + 10 * k for k in range(5)]
        hide = sorted(rng.sample(range(1, 5), 2))
        shown = ", ".join("[ ]" if i in hide else str(v) for i, v in enumerate(seq))
        return dict(skills=["number-line"], type="gapfill", prompt=f"Các số tròn chục liên tiếp: {shown}",
                    answer=[str(seq[i]) for i in hide],
                    steps=["Hai số tròn chục liên tiếp hơn kém nhau 10 đơn vị.", "Dãy số: " + ", ".join(map(str, seq)) + "."])
    lo = rng.randint(10, 97)
    return dict(skills=["predecessor-successor"], type="gapfill",
                prompt=f"Số ở giữa {lo} và {lo + 2} là [ ]. Số đó là số liền sau của [ ].",
                answer=[str(lo + 1), str(lo)],
                steps=[f"Số ở giữa {lo} và {lo + 2} là {lo + 1}.", f"{lo + 1} = {lo} + 1, nên {lo + 1} là số liền sau của {lo}."])


# ── Bài 3: Các thành phần của phép cộng, phép trừ ────────────────────────────
TERM_NAMES = {"+": ["Số hạng", "Tổng"], "-": ["Số bị trừ", "Số trừ", "Hiệu"]}


def b03_level1(rng: random.Random) -> dict:
    op = rng.choice("+-")
    a, b = no_carry_pair(rng, op)
    r = a + b if op == "+" else a - b
    parts = (a, b, r)
    names = ("số hạng", "số hạng", "tổng") if op == "+" else ("số bị trừ", "số trừ", "hiệu")
    pick = rng.choice([0, 1, 2])
    choices = ["Số hạng", "Tổng", "Số bị trừ", "Hiệu"] if op == "+" else ["Số bị trừ", "Số trừ", "Hiệu", "Tổng"]
    right = names[pick].capitalize()
    return dict(skills=["addition-subtraction-terms"], type="multiple_choice",
                prompt=f"Trong phép tính {op_line(a, op, b)}, số {parts[pick]} được gọi là:",
                choices=choices, answer=choices.index(right),
                steps=[f"Trong phép {'cộng' if op == '+' else 'trừ'}: " + ", ".join(f"{v} là {n}" for v, n in zip(parts, names)) + ".",
                       f"Vậy {parts[pick]} là {names[pick]}."],
                prompt_fig=lambda s: S.term_labels(s, a, op, b, ask=pick),
                solution_fig=lambda s: S.term_labels(s, a, op, b))


def b03_level2(rng: random.Random) -> dict:
    op = rng.choice("+-")
    a, b = no_carry_pair(rng, op)
    if op == "+":
        return dict(skills=["addition-subtraction-terms"], type="gapfill",
                    prompt=f"Hai số hạng là {a} và {b}. Tổng là [ ].", answer=[str(a + b)],
                    steps=["Tổng = số hạng + số hạng.", f"{a} + {b} = {a + b}."])
    return dict(skills=["addition-subtraction-terms"], type="gapfill",
                prompt=f"Số bị trừ là {a}, số trừ là {b}. Hiệu là [ ].", answer=[str(a - b)],
                steps=["Hiệu = số bị trừ − số trừ.", f"{a} − {b} = {a - b}."])


def b03_level3(rng: random.Random) -> dict:
    a, b = no_carry_pair(rng, "+")
    s = a + b
    return dict(skills=["addition-subtraction-terms"], type="gapfill",
                prompt=f"Tổng của hai số là {s}. Một số hạng là {a}. Số hạng kia là [ ].", answer=[str(b)],
                steps=["Số hạng kia = tổng − số hạng đã biết.", f"{s} − {a} = {b}.", f"Thử lại: {a} + {b} = {s}."])


# ── Bài 4: Hơn, kém nhau bao nhiêu ─────────────────────────────────────────
def b04_level1(rng: random.Random) -> dict:
    small = rng.randint(2, 9)
    d = rng.randint(1, 8)
    big = small + d
    x, y = rng.sample(NAMES, 2)
    thing = rng.choice(THINGS)
    choices, ans = mc_numbers(rng, d, [big + small, d + 1, big])
    return dict(skills=["more-less-by"], type="multiple_choice",
                prompt=f"{x} có {big} {thing}, {y} có {small} {thing}. {x} có nhiều hơn {y} bao nhiêu {thing}?",
                choices=choices, answer=ans,
                steps=["Muốn biết nhiều hơn bao nhiêu, lấy số lớn trừ số bé.", f"{big} − {small} = {d}.",
                       f"{x} có nhiều hơn {y} {d} {thing}."],
                prompt_fig=lambda s: S.bar_model(s, small, d, True, (y, x), thing, False),
                solution_fig=lambda s: S.bar_model(s, small, d, True, (y, x), thing, True))


def b04_level2(rng: random.Random) -> dict:
    a, b = no_carry_pair(rng, "-")
    word = rng.choice(["hơn", "kém"])
    big, small = (a, b) if word == "hơn" else (b, a)
    return dict(skills=["more-less-by"], type="gapfill", prompt=f"{big} {word} {small} [ ] đơn vị.",
                answer=[str(a - b)],
                steps=["Lấy số lớn trừ số bé.", f"{a} − {b} = {a - b}.", f"{big} {word} {small} {a - b} đơn vị."])


def b04_level3(rng: random.Random) -> dict:
    while True:
        a, b = no_carry_pair(rng, "-")
        if a <= 45:  # realistic sizes for classes, groups, gardens and baskets
            break
    g1, g2, unit = rng.choice(GROUPS)
    return dict(skills=["more-less-by"], type="gapfill",
                prompt=f"{g1} có {b} {unit}, {g2} có {a} {unit}. {g1} ít hơn {g2} bao nhiêu {unit}? Trả lời: [ ] {unit}.",
                answer=[str(a - b)],
                steps=["Ít hơn bao nhiêu thì lấy số lớn trừ số bé.", f"{a} − {b} = {a - b}.",
                       f"{g1} ít hơn {g2} {a - b} {unit}."])


# ── Bài 5: Ôn tập phép cộng, phép trừ (không nhớ) trong phạm vi 100 ─────────
def b05_level1(rng: random.Random) -> dict:
    op = rng.choice("+-")
    a, b = no_carry_pair(rng, op)
    r = a + b if op == "+" else a - b
    return dict(skills=["add-sub-within-100-no-carry"], type="gapfill",
                prompt=f"Đặt tính rồi tính: {a} {'+' if op == '+' else '−'} {b} = [ ]", answer=[str(r)],
                steps=["Viết các chữ số cùng hàng thẳng cột.", "Tính từ phải sang trái: hàng đơn vị trước, hàng chục sau.",
                       op_line(a, op, b) + "."],
                prompt_fig=lambda s: S.column_arith(s, [(a, op, b)], solved=False),
                solution_fig=lambda s: S.column_arith(s, [(a, op, b)]))


def b05_level2(rng: random.Random) -> dict:
    op = rng.choice("+-")
    a, b = no_carry_pair(rng, op)
    if op == "+":
        return dict(skills=["add-sub-within-100-no-carry"], type="gapfill", prompt=f"Điền số: {a} + [ ] = {a + b}",
                    answer=[str(b)], steps=[f"Số cần tìm = {a + b} − {a}.", f"{a + b} − {a} = {b}.", f"Thử lại: {a} + {b} = {a + b}."])
    return dict(skills=["add-sub-within-100-no-carry"], type="gapfill", prompt=f"Điền số: {a} − [ ] = {a - b}",
                answer=[str(b)], steps=[f"Số cần tìm = {a} − {a - b}.", f"{a} − {a - b} = {b}.", f"Thử lại: {a} − {b} = {a - b}."])


def b05_level3(rng: random.Random) -> dict:
    while True:
        a, b = no_carry_pair(rng, "-")
        left = a - b
        c = rng.randint(1, 30)
        if left % 10 + c % 10 < 10 and left + c < 100:
            break
    thing = rng.choice(["quả cam", "quyển truyện", "bông hoa", "cái bánh"])
    return dict(skills=["add-sub-within-100-no-carry"], type="gapfill",
                prompt=f"Cửa hàng có {a} {thing}. Buổi sáng bán {b} {thing}, buổi chiều nhập thêm {c} {thing}. "
                       f"Hỏi cửa hàng có bao nhiêu {thing}? Trả lời: [ ] {thing}.",
                answer=[str(left + c)],
                steps=[f"Bước 1 – bán đi: {op_line(a, '-', b)}.", f"Bước 2 – nhập thêm: {op_line(left, '+', c)}.",
                       f"Cửa hàng có {left + c} {thing}."])


# ── Bài 6: Luyện tập chung (mixes Bài 1–5) ─────────────────────────────────
TOPIC1 = {1: [b01_level1, b02_level1, b03_level1, b04_level1, b05_level1],
          2: [b01_level2, b02_level2, b03_level2, b04_level2, b05_level2],
          3: [b01_level3, b02_level3, b03_level3, b04_level3, b05_level3]}


def mixed(level: int):
    return lambda rng: rng.choice(TOPIC1[level])(rng)


register("g2-math-b01", 2, {1: b01_level1, 2: b01_level2, 3: b01_level3})
register("g2-math-b02", 2, {1: b02_level1, 2: b02_level2, 3: b02_level3})
register("g2-math-b03", 2, {1: b03_level1, 2: b03_level2, 3: b03_level3})
register("g2-math-b04", 2, {1: b04_level1, 2: b04_level2, 3: b04_level3})
register("g2-math-b05", 2, {1: b05_level1, 2: b05_level2, 3: b05_level3})
register("g2-math-b06", 2, {1: mixed(1), 2: mixed(2), 3: mixed(3)})
