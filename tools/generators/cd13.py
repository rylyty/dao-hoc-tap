"""Generators for Toán 2, topic 13: Làm quen với yếu tố thống kê, xác suất (Bài 64–67).

Counting is read from a picture (scattered shapes, a tally table or a picture chart), so every data question shows
its data. "Chắc chắn, có thể, không thể" is about drawing one ball from a bag, as multiple choice. The hands-on
lesson Bài 67 becomes counting the shapes in a picture.

A spec's `check` says what is asked — ("count", label, rows), ("diff", a, b, rows), ("total", rows),
("most" | "least", rows), ("chance", colours, balls) or ("which", kind, balls, events) — so the tests recompute every
answer; the package ignores it.
"""
from __future__ import annotations

import random

import svg_data as D
from generators import register

COLLECT, PICTO, CHANCE = "collect-classify-count-data", "pictograph", "certain-possible-impossible"
THEMES = [("loại quả", "quả", ("Cam", "Táo", "Chuối", "Xoài", "Nho")), ("con vật", "con", ("Gà", "Vịt", "Ngỗng", "Thỏ", "Mèo")),
          ("loại xe", "chiếc", ("Ô tô", "Xe máy", "Xe đạp", "Xe buýt"))]
LEVEL_KINDS = {1: ("count",), 2: ("most", "count"), 3: ("diff", "total")}
WORDS = {"certain": "chắc chắn", "possible": "có thể", "impossible": "không thể"}
CHOICES = [WORDS["certain"], WORDS["possible"], WORDS["impossible"]]


# ── Data ────────────────────────────────────────────────────────────────────
def distinct_counts(rng: random.Random, k: int, lo: int, hi: int) -> list[int]:
    return rng.sample(range(lo, hi + 1), k)


def shape_rows(rng: random.Random) -> list[tuple[str, int]]:
    kinds = rng.sample(sorted(D.SHAPE_KINDS), rng.randint(3, 4))
    return [(k, n) for k, n in zip(kinds, distinct_counts(rng, len(kinds), 2, 9))]


def themed_rows(rng: random.Random, hi: int) -> tuple[str, str, list[tuple[str, int]]]:
    theme, classifier, labels = rng.choice(THEMES)
    labels = rng.sample(labels, rng.randint(3, 4))
    return theme, classifier, list(zip(labels, distinct_counts(rng, len(labels), 2, hi)))


def ask(rng: random.Random, rows: list[tuple[str, int]], skill: str, fig, noun, kinds: tuple[str, ...]) -> dict:
    """One question about `rows`, shown by `fig`: how many of one, the most/least, a difference or the total.
    `noun(label)` names the things counted in a row, `noun(None)` all of them."""
    counts = dict(rows)
    kind = rng.choice(kinds)
    base = dict(skills=[skill], prompt_fig=fig, variant="|".join(f"{a}{n}" for a, n in rows) + kind)
    listing = ", ".join(f"{a}: {n}" for a, n in rows)
    if kind == "count":
        label = rng.choice(list(counts))
        return dict(type="gapfill", prompt=f"Có [ ] {noun(label)}.", answer=[str(counts[label])], check=("count", label, rows),
                    steps=[f"Đếm {noun(label)}.", f"Có {counts[label]} {noun(label)}."], **base)
    if kind == "most":
        which = rng.choice(["most", "least"])
        best = (max if which == "most" else min)(counts.values())
        right = next(a for a, n in rows if n == best)
        choices = [a for a, _ in rows]
        word = "nhiều nhất" if which == "most" else "ít nhất"
        return dict(type="multiple_choice", prompt=f"Loại nào có số lượng {word}?", choices=choices, answer=choices.index(right),
                    check=(which, rows), steps=[f"Đếm từng loại: {listing}.", f"{right} có {best}, {word}."],
                    **(base | {"variant": base["variant"] + which}))
    if kind == "diff":
        (a, na), (b, nb) = sorted(rng.sample(rows, 2), key=lambda r: -r[1])
        return dict(type="gapfill", prompt=f"Số {noun(a)} nhiều hơn số {noun(b)} là [ ].", answer=[str(na - nb)],
                    check=("diff", a, b, rows), steps=[f"Có {na} {noun(a)} và {nb} {noun(b)}.", f"{na} − {nb} = {na - nb}."],
                    **(base | {"variant": base["variant"] + a + b}))
    total = sum(counts.values())
    return dict(type="gapfill", prompt=f"Có tất cả [ ] {noun(None)}.", answer=[str(total)], check=("total", rows),
                steps=[f"Đếm từng loại: {listing}.", f"Cộng lại: {' + '.join(str(n) for _, n in rows)} = {total}."], **base)


def shapes_q(rng: random.Random, level: int) -> dict:
    raw = shape_rows(rng)
    seed = rng.randrange(10_000)
    rows = [(D.SHAPE_KINDS[k], n) for k, n in raw]
    q = ask(rng, rows, COLLECT, lambda s: D.scattered(s, raw, seed), lambda label: label or "hình", LEVEL_KINDS[level])
    return q | {"prompt": "Đếm các hình trong tranh. " + q["prompt"], "variant": q["variant"] + str(seed)}


def tally_q(rng: random.Random, level: int) -> dict:
    theme, classifier, rows = themed_rows(rng, 15)
    noun = lambda label: f"{classifier} {label.lower()}" if label else classifier  # noqa: E731
    q = ask(rng, rows, COLLECT, lambda s: D.tally(s, rows), noun, LEVEL_KINDS[level])
    return q | {"prompt": f"Bảng kiểm đếm các {theme}. " + q["prompt"]}


def picto_q(rng: random.Random, level: int) -> dict:
    theme, _, rows = themed_rows(rng, 9)
    noun = lambda label: f"bạn chọn {label.lower()}" if label else "bạn được hỏi"  # noqa: E731
    q = ask(rng, rows, PICTO, lambda s: D.pictograph(s, rows), noun, LEVEL_KINDS[level])
    return q | {"prompt": f"Biểu đồ tranh cho biết {theme} các bạn thích nhất, mỗi hình tròn là 1 bạn. " + q["prompt"]}


# ── Chance ──────────────────────────────────────────────────────────────────
def kind_of(event: tuple[str, ...], balls: dict[str, int]) -> str:
    hits = sum(n for c, n in balls.items() if c in event)
    return "certain" if hits == sum(balls.values()) else "impossible" if hits == 0 else "possible"


def bag(rng: random.Random) -> dict[str, int]:
    colours = rng.sample(sorted(D.BALL_COLOURS), rng.choice([1, 2, 2, 3]))
    return {c: rng.randint(1, 4) for c in colours}


def describe(balls: dict[str, int]) -> str:
    return ", ".join(f"{n} quả bóng {c}" for c, n in balls.items())


def chance_q(rng: random.Random, picture: bool) -> dict:
    balls = bag(rng)
    target = rng.choice(["certain", "possible", "impossible"])
    inside, outside = list(balls), [c for c in D.BALL_COLOURS if c not in balls]
    if target == "certain" and len(inside) == 1:
        colour = inside[0]
    elif target == "impossible" and outside:
        colour = rng.choice(outside)
    else:
        colour = rng.choice(inside)
    kind = kind_of((colour,), balls)
    why = {"certain": f"Trong túi chỉ có bóng {colour}.", "possible": f"Trong túi có bóng {colour} và bóng màu khác.",
           "impossible": f"Trong túi không có bóng {colour}."}[kind]
    where = "trong túi ở hình bên" if picture else f"Trong túi có {describe(balls)}"
    prompt = (f"Lấy ra 1 quả bóng {where}. Lấy được quả bóng {colour} là …" if picture
              else f"{where}. Lấy ra 1 quả bóng. Lấy được quả bóng {colour} là …")
    extra = dict(prompt_fig=lambda s: D.ball_bag(s, balls)) if picture else {}
    return dict(skills=[CHANCE], type="multiple_choice", prompt=prompt, choices=CHOICES, answer=CHOICES.index(WORDS[kind]),
                check=("chance", (colour,), balls), variant=f"{sorted(balls.items())}{colour}{picture}",
                steps=[why, f"Vậy lấy được quả bóng {colour} là {WORDS[kind]}."], **extra)


def which_q(rng: random.Random) -> dict:
    """Pick the one statement that is certain (or impossible) for this bag."""
    while True:
        balls = bag(rng)
        if len(balls) >= 2:
            break
    wanted = rng.choice(["certain", "impossible"])
    inside, outside = list(balls), [c for c in D.BALL_COLOURS if c not in balls]
    right = tuple(inside) if wanted == "certain" else (rng.choice(outside),)
    others = [(c,) for c in inside]  # each one colour of several: possible
    events = [right] + rng.sample(others, min(2, len(others)))
    rng.shuffle(events)
    say = lambda e: "Lấy được quả bóng " + " hoặc ".join(e)  # noqa: E731
    choices = [say(e) for e in events]
    word = WORDS[wanted]
    return dict(skills=[CHANCE], type="multiple_choice", prompt=f"Lấy ra 1 quả bóng trong túi ở hình bên. Khả năng nào là {word}?",
                choices=choices, answer=events.index(right), check=("which", wanted, balls, events),
                variant=f"{sorted(balls.items())}{wanted}{events}", prompt_fig=lambda s: D.ball_bag(s, balls),
                steps=[f"Trong túi có {describe(balls)}.", f"{say(right)} là {word}."])


def per_level(*makers) -> dict:
    return {lv: (lambda lv: lambda rng: rng.choice(makers)(rng, lv))(lv) for lv in (1, 2, 3)}


register("g2-math-b64", 1, per_level(shapes_q, tally_q))
register("g2-math-b65", 1, per_level(picto_q))
register("g2-math-b66", 1, {1: lambda rng: chance_q(rng, True), 2: which_q, 3: lambda rng: chance_q(rng, False)})
register("g2-math-b67", 1, per_level(shapes_q, tally_q, picto_q))
