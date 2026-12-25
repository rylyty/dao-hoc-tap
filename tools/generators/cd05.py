"""Generators for Toán 2, topic 5: Làm quen với hình phẳng (Bài 25–28).

The app has no drawing input, so "draw" and "fold, cut, join" skills are asked about pictures: measure a segment on
a ruler, or say which shape two pieces make. The same words often go with different pictures ("how many
quadrilaterals?"); such specs name their picture in `variant`, so the package keeps them apart.
"""
from __future__ import annotations

import itertools
import random

import svg_shapes as SH
from generators import register
from question_kit import mc_numbers

LINE = "point-segment-line-curve"
COLLINEAR = "collinear-points"
POLYLINE = "polyline-length"
QUAD = "quadrilateral"
COUNT = "counting-figures"
FOLD = "fold-cut-assemble-shapes"
DRAW = "draw-segment"
LABELS = "ABCDE"
GRID_X = (60, 140, 220, 300, 380)
GRID_Y = (50, 120, 190)
KIND_NAMES = {"segment": "đoạn thẳng", "line": "đường thẳng", "curve": "đường cong"}
QUADS = ("quad-square", "quad-rect", "quad-kite", "quad-trapezoid", "quad-irregular")
OTHERS = ("triangle", "circle", "pentagon")
Pt = tuple[int, int]


# ── Geometry helpers ────────────────────────────────────────────────────────
def cross(o: Pt, a: Pt, b: Pt) -> int:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def on_segment(p: Pt, a: Pt, b: Pt) -> bool:
    """p lies strictly inside segment ab."""
    return p not in (a, b) and cross(a, b, p) == 0 and min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) \
        and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])


def joins_straight(pts: list[Pt], chosen: list[tuple[int, int]]) -> bool:
    """Two segments sharing an end and pointing the same way look like one line, which the textbook counts as 3."""
    for (i, j), (k, l) in itertools.combinations(chosen, 2):
        shared = {i, j} & {k, l}
        if shared and cross(pts[shared.pop()], pts[({i, j} - {k, l}).pop()], pts[({k, l} - {i, j}).pop()]) == 0:
            return True
    return False


def grid_points(rng: random.Random, n: int) -> list[Pt]:
    return rng.sample([(x, y) for x in GRID_X for y in GRID_Y], n)


def name_list(names: list[str]) -> str:
    return ", ".join(names)


# ── Points, segments, lines, curves (Bài 25) ────────────────────────────────
def which_line_kind(rng: random.Random) -> dict:
    kinds = list(KIND_NAMES)
    rng.shuffle(kinds)
    ask = rng.choice(kinds)
    choices = [f"({i + 1})" for i in range(3)]
    return dict(skills=[LINE], type="multiple_choice", prompt=f"Hình nào là {KIND_NAMES[ask]}?", choices=choices,
                answer=kinds.index(ask), variant="".join(k[0] for k in kinds),
                steps=["Đoạn thẳng có hai đầu là hai điểm.", "Đường thẳng là đường thẳng kéo dài mãi về hai phía, không có hai đầu.",
                       "Đường cong là đường không thẳng.", f"Vậy hình ({kinds.index(ask) + 1}) là {KIND_NAMES[ask]}."],
                prompt_fig=lambda s: SH.line_kinds(s, kinds))


def count_segments(rng: random.Random) -> dict:
    while True:
        n = rng.randint(3, 5)
        pts = grid_points(rng, n)
        pairs = list(itertools.combinations(range(n), 2))
        chosen = sorted(rng.sample(pairs, rng.randint(2, min(6, len(pairs)))))
        clean = all(not on_segment(pts[k], pts[i], pts[j]) for i, j in chosen for k in range(n))
        if clean and not joins_straight(pts, chosen):
            break
    names = [f"{LABELS[i]}{LABELS[j]}" for i, j in chosen]
    points = [(LABELS[i], x, y) for i, (x, y) in enumerate(pts)]
    segs = [(LABELS[i], LABELS[j]) for i, j in chosen]
    return dict(skills=[LINE], type="gapfill", prompt="Hình bên có bao nhiêu đoạn thẳng? Trả lời: [ ] đoạn thẳng.",
                answer=[str(len(chosen))], variant=repr((pts, chosen)),
                steps=["Mỗi đoạn thẳng nối hai điểm.", f"Kể tên các đoạn thẳng: {name_list(names)}.", f"Có {len(chosen)} đoạn thẳng."],
                prompt_fig=lambda s: SH.points_segments(s, points, segs))


def collinear_triple(rng: random.Random, extra: int) -> dict:
    while True:
        line = rng.choice(["row", "diag"])
        if line == "row":
            y = rng.choice(GRID_Y)
            trio = [(x, y) for x in sorted(rng.sample(GRID_X, 3))]
        else:
            start = rng.randint(0, 2)
            trio = [(GRID_X[start + i], GRID_Y[i]) for i in range(3)]
        others = [p for p in grid_points(rng, extra + 3) if p not in trio][:extra]
        pts = trio + others
        triples = list(itertools.combinations(range(len(pts)), 3))
        lined = [t for t in triples if cross(pts[t[0]], pts[t[1]], pts[t[2]]) == 0]
        if len(others) == extra and lined == [(0, 1, 2)]:
            break
    order = list(range(len(pts)))
    rng.shuffle(order)  # labels in a random order, so A, B, C is not always the answer
    label = {idx: LABELS[pos] for pos, idx in enumerate(order)}
    def name(t: tuple[int, ...]) -> str:
        return ", ".join(sorted(label[i] for i in t))
    right = name((0, 1, 2))
    wrong = rng.sample([name(t) for t in triples if t != (0, 1, 2)], 3)
    choices = [right] + wrong
    rng.shuffle(choices)
    points = sorted(((label[i], x, y) for i, (x, y) in enumerate(pts)), key=lambda p: p[0])
    return dict(skills=[COLLINEAR], type="multiple_choice", prompt="Ba điểm nào thẳng hàng?", choices=choices,
                answer=choices.index(right), variant=repr(points),
                steps=["Ba điểm thẳng hàng là ba điểm cùng nằm trên một đường thẳng.",
                       f"Đặt thước thẳng qua các điểm: {right} cùng nằm trên một đường thẳng.", f"Vậy ba điểm {right} thẳng hàng."],
                prompt_fig=lambda s: SH.points_segments(s, points, []))


def segments_on_a_line(rng: random.Random) -> dict:
    n = rng.randint(3, 5)
    names = list(LABELS[:n])
    points = [(names[i], 60 + i * 90, 80) for i in range(n)]
    segs = [(names[i], names[i + 1]) for i in range(n - 1)]
    pairs = [a + b for a, b in itertools.combinations(names, 2)]
    return dict(skills=[LINE, COLLINEAR], type="gapfill",
                prompt=f"Các điểm {name_list(names)} cùng nằm trên một đường thẳng như hình. "
                       f"Có bao nhiêu đoạn thẳng có hai đầu là hai trong các điểm đó? Trả lời: [ ] đoạn thẳng.",
                answer=[str(len(pairs))],
                steps=[f"Lần lượt bắt đầu từ từng điểm: {name_list(pairs)}.", f"Có {len(pairs)} đoạn thẳng."],
                prompt_fig=lambda s: SH.points_segments(s, points, segs))


# ── Polylines (Bài 26) ──────────────────────────────────────────────────────
def poly_lengths(rng: random.Random, n: int | None = None, top: int = 25) -> list[int]:
    while True:
        ls = [rng.randint(2, top) for _ in range(n or rng.randint(2, 4))]
        if sum(ls) <= 100:
            return ls


def poly_name(n: int) -> str:
    return LABELS[:n + 1]


def polyline_total(rng: random.Random) -> dict:
    ls = poly_lengths(rng)
    total, name = sum(ls), poly_name(len(ls))
    steps = ["Độ dài đường gấp khúc là tổng độ dài các đoạn thẳng của nó.",
             f"{' + '.join(map(str, ls))} = {total} (cm).", f"Đường gấp khúc {name} dài {total} cm."]
    figs = dict(prompt_fig=lambda s: SH.polyline(s, ls), solution_fig=lambda s: SH.polyline(s, ls, True))
    prompt = f"Đường gấp khúc {name} dài bao nhiêu xăng-ti-mét?"
    if rng.random() < .4 and total > 4:
        choices, ans = mc_numbers(rng, total, [total - ls[-1], total + 1, total - 1], unit="cm")
        return dict(skills=[POLYLINE], type="multiple_choice", prompt=prompt, choices=choices, answer=ans, steps=steps,
                    variant=repr(ls), **figs)
    return dict(skills=[POLYLINE], type="gapfill", prompt=prompt + " Trả lời: [ ] cm.", answer=[str(total)], steps=steps,
                variant=repr(ls), **figs)


def polyline_equal(rng: random.Random) -> dict:
    n, each = rng.randint(2, 4), rng.randint(2, 20)
    ls = [each] * n
    total, name = each * n, poly_name(n)
    return dict(skills=[POLYLINE], type="gapfill",
                prompt=f"Đường gấp khúc {name} gồm {n} đoạn thẳng, mỗi đoạn dài {each} cm. "
                       f"Đường gấp khúc đó dài bao nhiêu xăng-ti-mét? Trả lời: [ ] cm.",
                answer=[str(total)], steps=[f"Cộng độ dài {n} đoạn thẳng: {' + '.join(map(str, ls))} = {total} (cm).",
                                            f"Đường gấp khúc {name} dài {total} cm."],
                prompt_fig=lambda s: SH.polyline(s, ls), solution_fig=lambda s: SH.polyline(s, ls, True))


def polyline_missing(rng: random.Random) -> dict:
    ls = poly_lengths(rng, rng.randint(2, 3))
    total, name = sum(ls), poly_name(len(ls))
    known = ls[:-1]
    last = f"{name[-2]}{name[-1]}"
    given = ", ".join(f"{name[i]}{name[i + 1]} dài {n} cm" for i, n in enumerate(known))
    return dict(skills=[POLYLINE], type="gapfill",
                prompt=f"Đường gấp khúc {name} dài {total} cm, trong đó {given}. Đoạn thẳng {last} dài bao nhiêu xăng-ti-mét? Trả lời: [ ] cm.",
                answer=[str(ls[-1])],
                steps=[f"Các đoạn đã biết dài: {' + '.join(map(str, known))} = {sum(known)} (cm).",
                       f"Đoạn {last} dài: {total} − {sum(known)} = {ls[-1]} (cm).", f"Đáp số: {ls[-1]} cm."],
                solution_fig=lambda s: SH.polyline(s, ls, True))


def polyline_compare(rng: random.Random) -> dict:
    while True:
        a, b = poly_lengths(rng, 2, 40), poly_lengths(rng, 3, 30)
        if sum(a) != sum(b):
            break
    ta, tb = sum(a), sum(b)
    diff = abs(ta - tb)
    longer = "ABC" if ta > tb else "MNPQ"
    return dict(skills=[POLYLINE], type="gapfill",
                prompt=f"Đường gấp khúc ABC gồm hai đoạn dài {a[0]} cm và {a[1]} cm. Đường gấp khúc MNPQ gồm ba đoạn dài "
                       f"{b[0]} cm, {b[1]} cm và {b[2]} cm. Đường gấp khúc dài hơn thì dài hơn bao nhiêu xăng-ti-mét? Trả lời: [ ] cm.",
                answer=[str(diff)],
                steps=[f"ABC dài: {a[0]} + {a[1]} = {ta} (cm).", f"MNPQ dài: {b[0]} + {b[1]} + {b[2]} = {tb} (cm).",
                       f"{longer} dài hơn: {max(ta, tb)} − {min(ta, tb)} = {diff} (cm)."])


# ── Quadrilaterals and counting shapes (Bài 26) ─────────────────────────────
def quad_question(rng: random.Random) -> dict:
    n = rng.randint(4, 5)
    k = rng.randint(1, 3)
    kinds = rng.sample(QUADS, k) + [rng.choice(OTHERS) for _ in range(n - k)]
    rng.shuffle(kinds)
    quads = [f"Hình {i + 1}" for i, kd in enumerate(kinds) if kd.startswith("quad")]
    fig = dict(prompt_fig=lambda s: SH.shapes_row(s, kinds))
    rule = "Hình tứ giác có 4 cạnh và 4 đỉnh."
    if k == 1:
        choices = [f"Hình {i + 1}" for i in range(n)]
        return dict(skills=[QUAD], type="multiple_choice", prompt="Hình nào là hình tứ giác?", choices=choices,
                    answer=choices.index(quads[0]), variant=repr(kinds),
                    steps=[rule, f"Chỉ có {quads[0]} có 4 cạnh.", f"Vậy {quads[0]} là hình tứ giác."], **fig)
    return dict(skills=[QUAD], type="gapfill", prompt="Có bao nhiêu hình tứ giác? Trả lời: [ ] hình.", answer=[str(k)],
                variant=repr(kinds), steps=[rule, f"Các hình tứ giác là: {name_list(quads)}.", f"Có {k} hình tứ giác."], **fig)


def count_shapes(rng: random.Random, small: bool) -> dict:
    k = rng.randint(2, 3) if small else rng.randint(3, 4)
    if rng.random() < .5:
        total = k * (k + 1) // 2
        parts = [f"{k - j} hình ghép từ {j + 1} phần liền nhau" if j else f"{k} hình đơn" for j in range(k)]
        return dict(skills=[COUNT, QUAD], type="gapfill", prompt="Hình bên có bao nhiêu hình tứ giác? Trả lời: [ ] hình.",
                    answer=[str(total)], variant=f"strips{k}",
                    steps=["Đếm cả hình đơn và hình ghép từ các phần liền nhau.", f"Có {'; '.join(parts)}.",
                           f"{' + '.join(str(k - j) for j in range(k))} = {total}. Có {total} hình tứ giác."],
                    prompt_fig=lambda s: SH.strips(s, k))
    m = k - 1
    total = (m + 1) * (m + 2) // 2
    return dict(skills=[COUNT], type="gapfill", prompt="Hình bên có bao nhiêu hình tam giác? Trả lời: [ ] hình.",
                answer=[str(total)], variant=f"fan{m}",
                steps=["Đếm cả hình tam giác đơn và hình tam giác ghép từ các phần liền nhau.",
                       f"Có {m + 1} hình đơn, ghép thêm được {total - m - 1} hình nữa.", f"Có {total} hình tam giác."],
                prompt_fig=lambda s: SH.fan(s, m))


# ── Fold, cut, join; measure with a ruler (Bài 27) ──────────────────────────
SHAPE_CHOICES = ["Hình vuông", "Hình chữ nhật", "Hình tam giác", "Hình tròn"]


def shape_answer(prompt: str, right: str, fig, steps: list[str], variant: str) -> dict:
    return dict(skills=[FOLD], type="multiple_choice", prompt=prompt, choices=SHAPE_CHOICES,
                answer=SHAPE_CHOICES.index(right), steps=steps, prompt_fig=fig, variant=variant)


def fold_cut(rng: random.Random) -> dict:
    pick = rng.randrange(3)
    if pick == 0:
        return shape_answer("Gấp đôi tờ giấy hình vuông sao cho hai góc đối diện chồng khít lên nhau thì được hình gì?",
                            "Hình tam giác", lambda s: SH.shapes_row(s, ["quad-square"]),
                            ["Nếp gấp là đường chéo của hình vuông.", "Phần gấp có 3 cạnh, 3 đỉnh.", "Được một hình tam giác."], "fold-diag")
    if pick == 1:
        return shape_answer("Gấp đôi tờ giấy hình vuông sao cho hai cạnh đối diện chồng khít lên nhau thì được hình gì?",
                            "Hình chữ nhật", lambda s: SH.shapes_row(s, ["quad-square"]),
                            ["Nếp gấp chia hình vuông thành hai phần bằng nhau.", "Mỗi phần có 4 góc vuông, một cạnh dài, một cạnh ngắn.",
                             "Được một hình chữ nhật."], "fold-edge")
    return dict(skills=[FOLD], type="gapfill",
                prompt="Cắt tờ giấy hình vuông theo một đường chéo thì được mấy hình tam giác? Trả lời: [ ] hình.",
                answer=["2"], steps=["Đường chéo nối hai góc đối diện, chia hình vuông thành hai phần.",
                                     "Mỗi phần có 3 cạnh.", "Được 2 hình tam giác."],
                prompt_fig=lambda s: SH.shapes_row(s, ["quad-square"]))


def join_pieces(rng: random.Random) -> dict:
    options = [
        ("triangle", 2, "Ghép hai mảnh hình tam giác bằng nhau theo cạnh dài nhất của chúng thì được hình gì?", "Hình vuông",
         ["Hai cạnh dài nhất ghép khít vào nhau.", "Hình mới có 4 cạnh bằng nhau và 4 góc vuông.", "Được một hình vuông."]),
        ("square", 2, "Ghép hai mảnh hình vuông bằng nhau đặt cạnh nhau thì được hình gì?", "Hình chữ nhật",
         ["Hai hình vuông nằm cạnh nhau thành một hình dài gấp đôi.", "Hình mới có hai cạnh dài, hai cạnh ngắn và 4 góc vuông.",
          "Được một hình chữ nhật."]),
        ("square", 4, "Ghép bốn mảnh hình vuông bằng nhau thành 2 hàng, mỗi hàng 2 mảnh, thì được hình gì?", "Hình vuông",
         ["Mỗi hàng dài bằng 2 cạnh, có 2 hàng nên cũng cao bằng 2 cạnh.", "Hình mới có 4 cạnh bằng nhau.", "Được một hình vuông to."]),
        ("rect", 2, "Mỗi mảnh hình chữ nhật có cạnh dài gấp đôi cạnh ngắn. Ghép hai mảnh bằng nhau theo cạnh dài thì được hình gì?",
         "Hình vuông", ["Ghép theo cạnh dài: hình mới có chiều ngang bằng cạnh dài.", "Chiều cao bằng hai cạnh ngắn, cũng bằng cạnh dài.",
                        "Bốn cạnh bằng nhau nên được hình vuông."]),
        ("rect", 2, "Ghép hai mảnh hình chữ nhật bằng nhau theo cạnh ngắn thì được hình gì?", "Hình chữ nhật",
         ["Hai mảnh nối dài ra theo chiều ngang.", "Hình mới vẫn có 4 góc vuông, hai cạnh dài, hai cạnh ngắn.", "Được một hình chữ nhật."]),
    ]
    piece, count, prompt, right, steps = rng.choice(options)
    return shape_answer(prompt, right, lambda s: SH.pieces(s, piece, count), steps, f"{piece}{count}")


def measure(rng: random.Random, from_zero: bool) -> dict:
    start = 0 if from_zero else rng.randint(1, 6)
    end = rng.randint(start + 2, 12)
    n = end - start
    steps = (["Vạch 0 của thước đặt ở điểm A.", f"Điểm B ở vạch {end}.", f"Đoạn thẳng AB dài {n} cm."] if from_zero else
             [f"Điểm A ở vạch {start}, điểm B ở vạch {end}.", f"Độ dài: {end} − {start} = {n} (cm).", f"Đoạn thẳng AB dài {n} cm."])
    figs = dict(prompt_fig=lambda s: SH.ruler(s, start, end), solution_fig=lambda s: SH.ruler(s, start, end, True))
    if rng.random() < .5:
        wrong = [end, n + 1, n - 1] if start else [n + 1, n - 1, n + 2]  # reading the end mark is the usual slip
        choices, ans = mc_numbers(rng, n, wrong, unit="cm")
        return dict(skills=[DRAW], type="multiple_choice", prompt="Đoạn thẳng AB dài bao nhiêu xăng-ti-mét?",
                    choices=choices, answer=ans, steps=steps, variant=f"{start}-{end}", **figs)
    return dict(skills=[DRAW], type="gapfill", prompt="Đoạn thẳng AB dài bao nhiêu xăng-ti-mét? Trả lời: [ ] cm.",
                answer=[str(n)], steps=steps, variant=f"{start}-{end}", **figs)


def draw_compare(rng: random.Random) -> dict:
    start = rng.randint(0, 4)
    end = rng.randint(start + 3, 12)
    ab = end - start
    d = rng.randint(1, ab - 1)
    longer = rng.random() < .5
    cd = ab + d if longer else ab - d
    word = "dài hơn" if longer else "ngắn hơn"
    return dict(skills=[DRAW], type="gapfill",
                prompt=f"Em vẽ đoạn thẳng CD {word} đoạn thẳng AB {d} cm. Đoạn thẳng CD dài bao nhiêu xăng-ti-mét? Trả lời: [ ] cm.",
                answer=[str(cd)], variant=f"{start}-{end}",
                steps=[f"Đo trên thước: AB dài {end} − {start} = {ab} (cm).",
                       f"CD {word} AB {d} cm: {ab} {'+' if longer else '−'} {d} = {cd} (cm).", f"Vẽ đoạn thẳng CD dài {cd} cm."],
                prompt_fig=lambda s: SH.ruler(s, start, end), solution_fig=lambda s: SH.ruler(s, start, end, True))


# ── Lessons ─────────────────────────────────────────────────────────────────
def mix(*makers):
    return lambda rng: rng.choice(makers)(rng)


B25 = {1: mix(which_line_kind, lambda r: collinear_triple(r, 1)),
       2: mix(count_segments, lambda r: collinear_triple(r, 2)),
       3: mix(segments_on_a_line, count_segments)}
B26 = {1: mix(polyline_total, quad_question),
       2: mix(polyline_equal, quad_question, lambda r: count_shapes(r, True)),
       3: mix(polyline_missing, polyline_compare, lambda r: count_shapes(r, False))}
B27 = {1: mix(lambda r: measure(r, True), fold_cut),
       2: mix(lambda r: measure(r, False), join_pieces),
       3: mix(draw_compare, join_pieces)}
B28 = {lv: mix(B25[lv], B26[lv], B27[lv]) for lv in (1, 2, 3)}

register("g2-math-b25", 1, B25)
register("g2-math-b26", 1, B26)
register("g2-math-b27", 1, B27)
register("g2-math-b28", 1, B28)
