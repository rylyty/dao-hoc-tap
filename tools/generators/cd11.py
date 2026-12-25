"""Generators for Toán 2, topic 11: Độ dài và đơn vị đo độ dài. Tiền Việt Nam (Bài 55–58).

Units: 1 dm = 10 cm, 1 m = 10 dm = 100 cm, 1 km = 1000 m (1000 is never typed, so that fact is multiple choice).
Money uses the plain note cards of 100, 200, 500 and 1000 đồng. The hands-on lesson Bài 57 becomes picture
questions: reading a ruler, choosing the unit, comparing lengths in different units.

A spec's `check` says what is asked — ("measure", n), ("convert", amount, from, to), ("sign", a, unit, b, unit),
("calc", a, op, b), ("sum", notes), ("count", total, note), ("unit", unit) or ("max_note", notes) — so the tests
recompute every answer; the package ignores it.
"""
from __future__ import annotations

import random

import svg_length as L
import svg_money as M
from generators import register
from question_kit import sign_of

LENGTH, MONEY = "length-dm-m-km", "vietnamese-money"
CM = {"cm": 1, "dm": 10, "m": 100, "km": 100_000}
UNIT_ORDER = ("cm", "dm", "m", "km")
# (thing, shortest, longest) in the unit: real things keep a believable size, since Bài 57 builds a sense of length
RIBBONS = {"dm": (("băng giấy", 2, 9), ("thanh gỗ", 2, 9), ("dải ruy băng", 2, 9)),
           "m": (("sợi dây", 2, 9), ("tấm vải", 2, 9), ("đoạn ống nước", 2, 9))}
OBJECTS = {"cm": (("cục tẩy", 3, 5), ("cái kẹp giấy", 3, 5), ("chiếc lá", 4, 9)),
           "dm": (("quyển sách", 2, 3), ("tấm bảng con", 2, 4), ("cái hộp bút", 2, 3)),
           "m": (("sợi dây thừng", 2, 9), ("tấm vải", 2, 9), ("cái thang", 2, 4))}
# Things whose usual size makes exactly one unit sensible with the number given.
SENSE = [("Chiếc bút chì dài khoảng 15", "cm"), ("Cục tẩy dài khoảng 4", "cm"), ("Chiếc lá bàng dài khoảng 20", "cm"),
         ("Gang tay của em dài khoảng 12", "cm"), ("Quyển vở dài khoảng 2", "dm"), ("Cái bàn học dài khoảng 10", "dm"),
         ("Bảng con dài khoảng 3", "dm"), ("Cửa ra vào cao khoảng 2", "m"), ("Cột cờ ở sân trường cao khoảng 9", "m"),
         ("Phòng học dài khoảng 8", "m"), ("Bạn Nam cao khoảng 12", "dm"),
         ("Quãng đường từ nhà bà nội đến thành phố dài khoảng 30", "km"), ("Con đường từ Hà Nội đến Hải Phòng dài khoảng 100", "km"),
         ("Quãng đường từ làng em lên thị trấn dài khoảng 5", "km"), ("Chiếc đũa dài khoảng 2", "dm"),
         ("Cái thước kẻ dài khoảng 20", "cm"), ("Chiếc giường dài khoảng 2", "m"), ("Cây dừa cao khoảng 10", "m"),
         ("Con ốc sên dài khoảng 3", "cm"), ("Chiếc ô tô con dài khoảng 4", "m"), ("Bút sáp màu dài khoảng 8", "cm"),
         ("Quãng đường xe khách đi trong một giờ dài khoảng 50", "km"), ("Cái ti vi rộng khoảng 9", "dm"),
         ("Bể bơi dài khoảng 25", "m")]
GOODS = [("cái kẹo", 100), ("tờ giấy màu", 200), ("cái bút chì", 500), ("cục tẩy", 200), ("quyển vở nhỏ", 500), ("gói bim bim", 500)]


def value_q(skill: str, prompt: str, answer: int, check: tuple, steps: list[str], **extra) -> dict:
    return dict(skills=[skill], type="gapfill", prompt=prompt, answer=[str(answer)], check=check, steps=steps, **extra)


def sign_q(skill: str, a: int, ua: str, b: int, ub: str, steps_first: str) -> dict:
    x, y = a * CM.get(ua, 1), b * CM.get(ub, 1)
    sign = sign_of(x, y)
    return dict(skills=[skill], type="gapfill", prompt=f"Điền dấu >, <, = : {a} {ua} [ ] {b} {ub}", answer=[sign],
                check=("sign", a, ua, b, ub), steps=[steps_first, f"Vậy {a} {ua} {sign} {b} {ub}."])


# ── Lengths ─────────────────────────────────────────────────────────────────
def measure_q(rng: random.Random, units: tuple[str, ...], items: dict[str, tuple[tuple[str, int, int], ...]]) -> dict:
    unit = rng.choice(units)
    item, shortest, longest = rng.choice(items[unit])
    n = rng.randint(shortest, longest)
    return value_q(LENGTH, f"{item.capitalize()} dài [ ] {unit}.", n, ("measure", n),
                   [f"Một đầu {item} đặt ở vạch 0.", f"Đầu kia ở vạch {n}: {item} dài {n} {unit}."],
                   variant=f"{item}{n}{unit}", prompt_fig=lambda s: L.measure(s, n, unit, item),
                   solution_fig=lambda s: L.measure(s, n, unit, item, True))


def convert_q(rng: random.Random) -> dict:
    roll = rng.randrange(6)
    k = rng.randint(1, 9)
    if roll == 5:
        choices = ["10", "100", "1000"]
        return dict(skills=[LENGTH], type="multiple_choice", prompt="1 km = ? m", choices=choices, answer=2,
                    check=("convert", 1, "km", "m"), steps=["Ki-lô-mét là đơn vị đo độ dài lớn.", "1 km = 1000 m."])
    amount, frm, to = [(k, "dm", "cm"), (k, "m", "dm"), (k, "m", "cm"), (10 * k, "cm", "dm"), (10 * k, "dm", "m")][roll]
    result = amount * CM[frm] // CM[to]
    fact = {("dm", "cm"): "1 dm = 10 cm", ("m", "dm"): "1 m = 10 dm", ("m", "cm"): "1 m = 100 cm",
            ("cm", "dm"): "10 cm = 1 dm", ("dm", "m"): "10 dm = 1 m"}[(frm, to)]
    return value_q(LENGTH, f"{amount} {frm} = [ ] {to}", result, ("convert", amount, frm, to),
                   [f"{fact}.", f"{amount} {frm} = {result} {to}."])


def length_sign_q(rng: random.Random) -> dict:
    roll = rng.randrange(3)
    if roll == 0:
        a, b = rng.randint(1, 9), rng.choice([rng.randint(11, 95), 10 * rng.randint(1, 9)])
        return sign_q(LENGTH, a, "dm", b, "cm", f"Đổi: {a} dm = {10 * a} cm.")
    if roll == 1:
        b = rng.choice([90, 100, 110, rng.randint(50, 150)])
        return sign_q(LENGTH, 1, "m", b, "cm", "Đổi: 1 m = 100 cm.")
    a, b = rng.randint(1, 5), rng.randint(5, 50)
    return sign_q(LENGTH, a, "m", b, "dm", f"Đổi: {a} m = {10 * a} dm.")


def length_calc_q(rng: random.Random) -> dict:
    roll = rng.randrange(3)
    if roll == 0:
        op = rng.choice("+-")
        a, b = rng.randint(40, 60), rng.randint(10, 39)
        r = a + b if op == "+" else a - b
        sym = "+" if op == "+" else "−"
        unit = rng.choice(["dm", "m", "km"])
        return value_q(LENGTH, f"{a} {unit} {sym} {b} {unit} = [ ] {unit}", r, ("calc", a, op, b),
                       [f"Tính {a} {sym} {b} = {r}.", f"Viết thêm đơn vị: {r} {unit}."])
    if roll == 1:
        a, b = rng.randint(20, 90), rng.randint(10, 19)
        return value_q(LENGTH, f"Sợi dây dài {a} dm, bố cắt đi {b} dm. Sợi dây còn lại dài [ ] dm.", a - b, ("calc", a, "-", b),
                       [f"Cắt đi thì làm phép trừ.", f"{a} − {b} = {a - b}.", f"Đáp số: {a - b} dm."])
    a, b = rng.randint(10, 50), rng.randint(10, 45)
    return value_q(LENGTH, f"Từ nhà Mai đến chợ dài {a} km, từ chợ đến bến xe dài {b} km. Từ nhà Mai qua chợ đến bến xe dài [ ] km.",
                   a + b, ("calc", a, "+", b), ["Đi hết hai quãng đường thì cộng lại.", f"{a} + {b} = {a + b}.", f"Đáp số: {a + b} km."])


def unit_q(rng: random.Random) -> dict:
    thing, unit = rng.choice(SENSE)
    choices = list(UNIT_ORDER)
    return dict(skills=[LENGTH], type="multiple_choice", prompt=f"{thing} … Chọn đơn vị thích hợp.", choices=choices,
                answer=choices.index(unit), check=("unit", unit), variant=thing,
                steps=[f"Nghĩ xem vật đó dài hay ngắn: cm nhỏ nhất, rồi dm, m, km.", f"{thing} {unit}."])


def compare_lengths_q(rng: random.Random) -> dict:
    if rng.random() < .5:
        long_dm, short = rng.randint(10, 20), rng.randint(3, 9)
        return value_q(LENGTH, f"Cái bàn dài {long_dm} dm, cái ghế dài {short} dm. Cái bàn dài hơn cái ghế [ ] dm.",
                       long_dm - short, ("calc", long_dm, "-", short),
                       ["Tìm phần hơn thì làm phép trừ.", f"{long_dm} − {short} = {long_dm - short}.", f"Đáp số: {long_dm - short} dm."])
    b = rng.randint(5, 15)
    return sign_q(LENGTH, 1, "m", b, "dm", "Đổi: 1 m = 10 dm.") | {"prompt": f"Sợi dây xanh dài 1 m, sợi dây đỏ dài {b} dm. "
                                                                          f"Điền dấu >, <, = : 1 m [ ] {b} dm"}


# ── Money ───────────────────────────────────────────────────────────────────
def notes_sum_q(rng: random.Random) -> dict:
    while True:
        values = sorted((rng.choice((100, 200, 500)) for _ in range(rng.randint(2, 4))), reverse=True)
        if sum(values) <= 900:
            break
    total = sum(values)
    return value_q(MONEY, "Có tất cả [ ] đồng.", total, ("sum", values),
                   ["Cộng giá trị các tờ tiền.", f"{' + '.join(map(str, values))} = {total} đồng."],
                   variant="-".join(map(str, values)), prompt_fig=lambda s: M.notes(s, values),
                   solution_fig=lambda s: M.notes(s, values, True))


def biggest_note_q(rng: random.Random) -> dict:
    values = rng.sample(M.NOTE_VALUES, rng.randint(3, 4))
    choices = [f"{v} đồng" for v in values]
    return dict(skills=[MONEY], type="multiple_choice", prompt="Tờ tiền nào có giá trị lớn nhất?", choices=choices,
                answer=values.index(max(values)), check=("max_note", values), variant="-".join(map(str, values)),
                steps=["So sánh các số trên tờ tiền.", f"Lớn nhất là {max(values)} đồng."],
                prompt_fig=lambda s: M.notes(s, values))


def exchange_q(rng: random.Random) -> dict:
    total, note = rng.choice([(200, 100), (500, 100), (1000, 100), (1000, 200), (1000, 500), (400, 200), (600, 200)])
    n = total // note
    return value_q(MONEY, f"{total} đồng đổi được [ ] tờ {note} đồng.", n, ("count", total, note),
                   [f"Đếm thêm {note} cho đến {total}.", f"{total} đồng = {n} tờ {note} đồng."])


def money_sign_q(rng: random.Random) -> dict:
    a, b = rng.choice((100, 200, 500)), rng.choice((100, 200, 500))
    other = rng.choice([v for v in (a + b - 100, a + b, a + b + 100, a + b + 200) if v <= 1000])
    q = sign_q(MONEY, a + b, "đồng", other, "đồng", f"{a} đồng + {b} đồng = {a + b} đồng.")
    return q | {"prompt": f"Điền dấu >, <, = : {a} đồng + {b} đồng [ ] {other} đồng"}


def shopping_q(rng: random.Random) -> dict:
    (g1, p1), (g2, p2) = rng.sample(GOODS, 2)
    if rng.random() < .5:
        have = rng.choice([v for v in (700, 800, 900, 1000) if v > p1])
        return value_q(MONEY, f"Lan có {have} đồng, Lan mua một {g1} giá {p1} đồng. Lan còn lại [ ] đồng.", have - p1,
                       ("calc", have, "-", p1), ["Mua hết bao nhiêu thì trừ đi.", f"{have} − {p1} = {have - p1}.", f"Đáp số: {have - p1} đồng."])
    total = p1 + p2
    if total >= 1000:
        p2 = 200
        g2 = next(g for g, p in GOODS if p == 200 and g != g1)
        total = p1 + p2
    return value_q(MONEY, f"Hà mua một {g1} giá {p1} đồng và một {g2} giá {p2} đồng. Hà phải trả tất cả [ ] đồng.", total,
                   ("calc", p1, "+", p2), ["Mua cả hai thì cộng giá tiền.", f"{p1} + {p2} = {total}.", f"Đáp số: {total} đồng."])


def either(*makers):
    return lambda rng: rng.choice(makers)(rng)


B55 = {1: lambda rng: measure_q(rng, ("dm", "m"), RIBBONS), 2: either(convert_q, length_sign_q), 3: length_calc_q}
B56 = {1: either(notes_sum_q, biggest_note_q), 2: either(exchange_q, money_sign_q), 3: shopping_q}
B57 = {1: lambda rng: measure_q(rng, ("cm", "dm", "m"), OBJECTS), 2: either(unit_q, unit_q, length_sign_q), 3: compare_lengths_q}
register("g2-math-b55", 1, B55)
register("g2-math-b56", 1, B56)
register("g2-math-b57", 1, B57)
register("g2-math-b58", 1, {lv: either(B55[lv], B56[lv], B57[lv]) for lv in (1, 2, 3)})
