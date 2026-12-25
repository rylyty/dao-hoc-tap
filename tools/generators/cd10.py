"""Generators for Toán 2, topic 10: Các số trong phạm vi 1 000 (Bài 48–54).

A spec's `check` says what is asked — ("value", n), ("expanded", n), ("sign", a, b), ("order", nums, ascending),
("words", n) or ("pick", nums, rule) — so the tests recompute every answer; the package ignores it. Typed answers
stay ≤ 999 (the pad takes 3 digits); 1000 only appears as a choice.
"""
from __future__ import annotations

import random

import svg_place as P
from generators import register
from number_words import has_two_readings, number_words
from question_kit import sign_of

PLACE, ROUND, COMPARE = "place-value-hundreds", "round-hundreds-tens", "compare-numbers-to-1000"
NUMBERS, EXPANDED = "numbers-to-1000", "expanded-form"


def digits(n: int) -> tuple[int, int, int]:
    return n // 100, n // 10 % 10, n % 10


def blocks_fig(n: int) -> dict:
    h, t, o = digits(n)
    return dict(prompt_fig=lambda s: P.blocks(s, h, t, o), solution_fig=lambda s: P.blocks(s, h, t, o, True))


def value_q(skill: str, prompt: str, n: int, steps: list[str], **extra) -> dict:
    return dict(skills=[skill], type="gapfill", prompt=prompt, answer=[str(n)], check=("value", n), steps=steps, **extra)


def sign_q(skill: str, a: int, b: int, left: str | None = None, **extra) -> dict:
    sign = sign_of(a, b)
    ha, hb = digits(a), digits(b)
    why = ("Hai số có cùng chữ số hàng trăm" if ha[0] == hb[0] else f"So sánh hàng trăm: {ha[0]} {sign_of(ha[0], hb[0])} {hb[0]}")
    if ha[0] == hb[0]:
        why += (f", so sánh hàng chục: {ha[1]} {sign_of(ha[1], hb[1])} {hb[1]}" if ha[1] != hb[1]
                else f" và hàng chục, so sánh hàng đơn vị: {ha[2]} {sign_of(ha[2], hb[2])} {hb[2]}")
    return dict(skills=[skill], type="gapfill", prompt=f"Điền dấu >, <, = : {left or a} [ ] {b}", answer=[sign],
                check=("sign", a, b), steps=[why + ".", f"Vậy {a} {sign} {b}."], **extra)


def pick_q(skill: str, rng: random.Random, nums: list[int], rule: str, prompt: str, step: str) -> dict:
    nums = list(nums)
    rng.shuffle(nums)
    right = {"max": max, "min": min}[rule](nums) if rule in ("max", "min") else \
        next(v for v in nums if v % (100 if rule == "round-hundred" else 10) == 0)
    return dict(skills=[skill], type="multiple_choice", prompt=prompt, choices=[str(v) for v in nums],
                answer=nums.index(right), check=("pick", nums, rule), steps=[step, f"Đáp án: {right}."])


def order_q(skill: str, rng: random.Random, nums: list[int]) -> dict:
    ascending = rng.random() < .5
    order = sorted(nums, reverse=not ascending)
    how = "từ bé đến lớn" if ascending else "từ lớn đến bé"
    return dict(skills=[skill], type="gapfill", prompt=f"Viết các số {', '.join(map(str, nums))} theo thứ tự {how}: [ ], [ ], [ ].",
                answer=[str(v) for v in order], check=("order", nums, ascending),
                steps=["So sánh từng hàng, bắt đầu từ hàng trăm.", f"Thứ tự {how}: {', '.join(map(str, order))}."])


def three_digit(rng: random.Random, nonzero: bool = False) -> int:
    while True:
        n = rng.randint(101, 999)
        if not nonzero or all(digits(n)):
            return n


def close_pair(rng: random.Random) -> tuple[int, int]:
    """Two different three-digit numbers that share the hundreds digit (and often the tens)."""
    a = three_digit(rng)
    h, t, o = digits(a)
    b = h * 100 + (t * 10 + rng.choice([d for d in range(10) if d != o]) if rng.random() < .5
                   else rng.choice([d for d in range(10) if d != t]) * 10 + o)
    return a, b


# ── Bài 48: units, tens, hundreds, a thousand ───────────────────────────────
def b48_picture(rng: random.Random) -> dict:
    n = rng.randint(1, 9) * (100 if rng.random() < .6 else 10)
    prompt = rng.choice(["Hình bên biểu diễn số [ ].", "Đếm rồi viết số: [ ]."])
    unit = "trăm" if n >= 100 else "chục"
    k = n // 100 if n >= 100 else n // 10
    return value_q(PLACE, prompt, n, [f"Có {k} {'tấm một trăm' if unit == 'trăm' else 'thanh một chục'}: {k} {unit}.",
                                      f"{k} {unit} = {n}."], variant=f"{n}|{prompt[:4]}", **blocks_fig(n))


def b48_convert(rng: random.Random) -> dict:
    roll = rng.randrange(4)
    if roll == 0:
        k = rng.randint(1, 9)
        return value_q(PLACE, f"{k} chục = [ ] đơn vị", 10 * k, ["1 chục = 10 đơn vị.", f"{k} chục = {10 * k} đơn vị."])
    if roll == 1:
        k = rng.randint(1, 9)
        return value_q(PLACE, f"{k} trăm = [ ] chục", 10 * k, ["1 trăm = 10 chục.", f"{k} trăm = {10 * k} chục."])
    if roll == 2:
        k = rng.randint(1, 9)
        return value_q(PLACE, f"{k * 100} = [ ] trăm", k, [f"{k * 100} gồm {k} trăm."])
    fact = rng.choice([("10 đơn vị = [ ] chục", 1), ("10 chục = [ ] trăm", 1), ("1 nghìn = [ ] trăm", 10),
                       ("1 trăm = [ ] đơn vị", 100), ("10 trăm = [ ] nghìn", 1)])
    return value_q(PLACE, fact[0], fact[1], ["10 đơn vị = 1 chục, 10 chục = 1 trăm, 10 trăm = 1 nghìn.",
                                             f"{fact[0].replace('[ ]', str(fact[1]))}."])


def b48_word(rng: random.Random) -> dict:
    k = rng.randint(2, 9)
    size = 10 if rng.random() < .5 else 100
    holder, item = rng.choice(BUNDLES[size])
    unit = "chục" if size == 10 else "trăm"
    return value_q(PLACE, f"Mỗi {holder} có {size} {item}. Hỏi {k} {holder} có bao nhiêu {item}? Trả lời: [ ] {item}.", size * k,
                   [f"{k} {holder} là {k} {unit} {item}.", f"{k} {unit} = {size * k}.", f"Đáp số: {size * k} {item}."])


BUNDLES = {10: [("bó", "que tính"), ("túi", "quả táo"), ("hộp", "cái bút chì")],
           100: [("hộp", "viên phấn"), ("thùng", "quyển vở"), ("gói", "tờ giấy màu")]}


# ── Bài 49–50: round hundreds and tens ──────────────────────────────────────
def round_line(rng: random.Random) -> dict:
    if rng.random() < .5:
        start, step = rng.randint(0, 4) * 100, 100
    else:
        start, step = rng.randint(10, 94) * 10, 10
    blank = rng.randint(1, 5)
    n = start + blank * step
    return value_q(ROUND, "Viết số thích hợp vào chỗ trống trên tia số: [ ]", n,
                   [f"Hai vạch liền nhau hơn kém nhau {step}.", f"Số cần điền là {n}."], variant=f"{start}+{step}#{blank}",
                   prompt_fig=lambda s: P.number_line(s, start, step, 6, blank),
                   solution_fig=lambda s: P.number_line(s, start, step, 6, blank, True))


def round_pick(rng: random.Random) -> dict:
    if rng.random() < .5:
        right = rng.randint(1, 9) * 100
        others = rng.sample([v for v in range(110, 1000, 10) if v % 100], 3)
        return pick_q(ROUND, rng, [right] + others, "round-hundred", "Số nào là số tròn trăm?",
                      "Số tròn trăm có chữ số hàng chục và hàng đơn vị đều là 0.")
    right = rng.randint(11, 99) * 10
    others = rng.sample([v for v in range(101, 1000) if v % 10], 3)
    return pick_q(ROUND, rng, [right] + others, "round-ten", "Số nào là số tròn chục?", "Số tròn chục có chữ số hàng đơn vị là 0.")


def round_next(rng: random.Random) -> dict:
    if rng.random() < .5:
        k = rng.randint(2, 8)
        after = rng.random() < .5
        n = (k + 1) * 100 if after else (k - 1) * 100
        word = "liền sau" if after else "liền trước"
        return value_q(ROUND, f"Số tròn trăm {word} {k * 100} là [ ].", n, [f"Các số tròn trăm hơn kém nhau 100.", f"Số tròn trăm {word} {k * 100} là {n}."])
    k = rng.randint(11, 98)
    after = rng.random() < .5
    n = (k + 1) * 10 if after else (k - 1) * 10
    word = "liền sau" if after else "liền trước"
    return value_q(ROUND, f"Số tròn chục {word} {k * 10} là [ ].", n, [f"Các số tròn chục hơn kém nhau 10.", f"Số tròn chục {word} {k * 10} là {n}."])


def round_between(rng: random.Random) -> dict:
    k = rng.randint(10, 95)
    lo, hi = k * 10, (k + 4) * 10
    mid = (k + 2) * 10
    return value_q(ROUND, f"Các số tròn chục lớn hơn {lo} và bé hơn {hi} là: {lo + 10}, [ ], {hi - 10}.", mid,
                   ["Các số tròn chục liền nhau hơn kém nhau 10.", f"{lo + 10} + 10 = {mid}."])


def round_number(rng: random.Random) -> int:
    return rng.randint(1, 9) * 100 if rng.random() < .4 else rng.randint(10, 99) * 10


def round_compare(rng: random.Random, picture: bool) -> dict:
    while True:
        a, b = round_number(rng), round_number(rng)
        if a != b or rng.random() < .1:
            break
    if picture:
        return sign_q(COMPARE, a, b, left="Số ở hình bên", variant=f"{a}?{b}", **blocks_fig(a))
    return sign_q(COMPARE, a, b)


def round_extreme(rng: random.Random) -> dict:
    nums = rng.sample(range(10, 100), 4)
    nums = [v * 10 for v in nums]
    rule = rng.choice(["max", "min"])
    return pick_q(COMPARE, rng, nums, rule, f"Số {'lớn nhất' if rule == 'max' else 'bé nhất'} là:",
                  "So sánh chữ số hàng trăm trước, rồi đến hàng chục.")


# ── Bài 51–53: three-digit numbers, expanded form, comparing ────────────────
def read_picture(rng: random.Random) -> dict:
    n = three_digit(rng)
    h, t, o = digits(n)
    return value_q(NUMBERS, "Hình bên biểu diễn số [ ].", n, [f"Có {h} trăm, {t} chục và {o} đơn vị.", f"Số đó là {n}."],
                   variant=str(n), **blocks_fig(n))


def from_digits(rng: random.Random) -> dict:
    n = three_digit(rng)
    h, t, o = digits(n)
    return value_q(NUMBERS, f"Số gồm {h} trăm, {t} chục và {o} đơn vị viết là [ ].", n, [f"Viết lần lượt {h}, {t}, {o}.", f"Số đó là {n}."])


def word_distractors(rng: random.Random, n: int) -> list[int]:
    h, t, o = digits(n)
    pool = [h * 100 + o * 10 + t, h * 100 + t * 10, h * 100 + o, n + 10, n - 10, n + 1, t * 100 + h * 10 + o]
    out = []
    for v in pool:
        if 100 <= v <= 999 and v != n and not has_two_readings(v) and v not in out:
            out.append(v)
    return out[:3]


def read_words(rng: random.Random) -> dict:
    while True:
        n = three_digit(rng)
        wrong = word_distractors(rng, n)
        if not has_two_readings(n) and len(wrong) == 3:
            break
    nums = [n] + wrong
    rng.shuffle(nums)
    choices = [number_words(v) for v in nums]
    return dict(skills=[NUMBERS], type="multiple_choice", prompt=f"Số {n} đọc là:", choices=choices, answer=nums.index(n),
                check=("words", n), steps=[f"{n} gồm {digits(n)[0]} trăm, {digits(n)[1]} chục, {digits(n)[2]} đơn vị.",
                                           f"Đọc là: {number_words(n)}."])


def write_words(rng: random.Random) -> dict:
    while True:
        n = three_digit(rng)
        if not has_two_readings(n):
            break
    return value_q(NUMBERS, f"Số “{number_words(n)}” viết là [ ].", n, [f"{number_words(n).capitalize()}: {digits(n)[0]} trăm, {digits(n)[1]} chục, {digits(n)[2]} đơn vị.",
                                                                       f"Viết là {n}."])


def neighbours(rng: random.Random) -> dict:
    n = three_digit(rng)
    if rng.random() < .5:
        n = n if n < 999 else 998
        return value_q(NUMBERS, f"Số liền sau của {n} là [ ].", n + 1, [f"Số liền sau hơn số đã cho 1 đơn vị.", f"{n} + 1 = {n + 1}."])
    return value_q(NUMBERS, f"Số liền trước của {n} là [ ].", n - 1, [f"Số liền trước kém số đã cho 1 đơn vị.", f"{n} − 1 = {n - 1}."])


def expanded_parts(n: int) -> list[int]:
    h, t, o = digits(n)
    return [p for p in (h * 100, t * 10, o) if p]


def expanded(rng: random.Random, picture: bool) -> dict:
    n = three_digit(rng, nonzero=picture)
    parts = expanded_parts(n)
    blanks = " + ".join(["[ ]"] * len(parts))
    extra = dict(variant=str(n), **blocks_fig(n)) if picture else {}
    return dict(skills=[EXPANDED], type="gapfill", prompt=f"Viết số thành tổng các trăm, chục, đơn vị: {n} = {blanks}",
                answer=[str(p) for p in parts], check=("expanded", n),
                steps=[f"{n} gồm {digits(n)[0]} trăm, {digits(n)[1]} chục, {digits(n)[2]} đơn vị.", f"{n} = {' + '.join(map(str, parts))}."],
                **extra)


def from_sum(rng: random.Random) -> dict:
    n = three_digit(rng)
    parts = expanded_parts(n)
    return value_q(EXPANDED, f"{' + '.join(map(str, parts))} = [ ]", n, [f"Gộp các trăm, chục, đơn vị.", f"{' + '.join(map(str, parts))} = {n}."])


def gapped_number(rng: random.Random) -> dict:
    """A number with a 0 digit described in words ("7 trăm và 6 đơn vị")."""
    h = rng.randint(1, 9)
    if rng.random() < .5:
        o = rng.randint(1, 9)
        n, said = h * 100 + o, f"{h} trăm và {o} đơn vị"
    else:
        t = rng.randint(1, 9)
        n, said = h * 100 + t * 10, f"{h} trăm và {t} chục"
    return value_q(EXPANDED, f"Số gồm {said} viết là [ ].", n,
                   [f"Hàng nào không có thì viết chữ số 0: {digits(n)[0]} trăm, {digits(n)[1]} chục, {digits(n)[2]} đơn vị.", f"Số đó là {n}."])


def compare_close(rng: random.Random, picture: bool) -> dict:
    a, b = close_pair(rng)
    if picture:
        return sign_q(COMPARE, a, b, left="Số ở hình bên", variant=f"{a}?{b}", **blocks_fig(a))
    return sign_q(COMPARE, a, b)


def extreme3(rng: random.Random) -> dict:
    base = three_digit(rng)
    nums = list(dict.fromkeys([base, *close_pair(rng), three_digit(rng)]))
    while len(nums) < 4:
        nums.append(three_digit(rng))
        nums = list(dict.fromkeys(nums))
    rule = rng.choice(["max", "min"])
    return pick_q(COMPARE, rng, nums[:4], rule, f"Số {'lớn nhất' if rule == 'max' else 'bé nhất'} là:",
                  "So sánh hàng trăm, rồi hàng chục, rồi hàng đơn vị.")


def order3(rng: random.Random) -> dict:
    while True:
        a, b = close_pair(rng)
        c = three_digit(rng)
        if len({a, b, c}) == 3:
            return order_q(COMPARE, rng, [a, b, c])


def round_order(rng: random.Random) -> dict:
    return order_q(COMPARE, rng, [v * 10 for v in rng.sample(range(10, 100), 3)])


def either(*makers):
    return lambda rng: rng.choice(makers)(rng)


B48 = {1: b48_picture, 2: b48_convert, 3: b48_word}
B49 = {1: round_line, 2: either(round_pick, round_next), 3: round_between}
B50 = {1: lambda rng: round_compare(rng, True), 2: either(lambda rng: round_compare(rng, False), round_extreme), 3: round_order}
B51 = {1: read_picture, 2: either(from_digits, read_words, write_words), 3: neighbours}
B52 = {1: lambda rng: expanded(rng, True), 2: either(lambda rng: expanded(rng, False), from_sum), 3: gapped_number}
B53 = {1: lambda rng: compare_close(rng, True), 2: either(lambda rng: compare_close(rng, False), extreme3), 3: order3}
register("g2-math-b48", 1, B48)
register("g2-math-b49", 1, B49)
register("g2-math-b50", 1, B50)
register("g2-math-b51", 1, B51)
register("g2-math-b52", 1, B52)
register("g2-math-b53", 1, B53)
register("g2-math-b54", 1, {lv: either(*(lesson[lv] for lesson in (B48, B49, B50, B51, B52, B53))) for lv in (1, 2, 3)})
