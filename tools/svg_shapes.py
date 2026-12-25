"""Flat-shape pictures for Toán 2, topic 5 (Làm quen với hình phẳng): points, segments, lines and curves,
polylines, numbered shapes, figures to count shapes in, joined pieces, and a centimetre ruler.

Every figure returns (svg_text, width, height), like svgkit. Descriptions name what is drawn but never the answer
(how many, which one, how long); a `solved` picture adds it.
"""
from __future__ import annotations

import math

from svgkit import BLUE, BLUE_D, FRAME, GREEN, GREEN_D, HI, INK, SUB, svg, text

Point = tuple[str, float, float]
LINE_KINDS = ("segment", "line", "curve")
SHAPE_KINDS = ("triangle", "quad-square", "quad-rect", "quad-kite", "quad-trapezoid", "quad-irregular", "circle", "pentagon")
PIECE_KINDS = ("triangle", "square", "rect")
RULER_CM = 12
CM = 40


def _dot(x: float, y: float, label: str, dx: float = 0, dy: float = -14) -> str:
    return (f'  <circle class="point" cx="{x}" cy="{y}" r="5" fill="{INK}"/>\n'
            + text(x + dx, y + dy, label, 20, 800, BLUE_D))


def _label_off(x1: float, y1: float, x2: float, y2: float, gap: float = 26) -> tuple[float, float]:
    """A point beside the middle of a segment, on its upper side, for a length label."""
    dx, dy = x2 - x1, y2 - y1
    size = math.hypot(dx, dy) or 1
    nx, ny = -dy / size, dx / size
    if ny > 0:
        nx, ny = -nx, -ny
    return round((x1 + x2) / 2 + nx * gap, 1), round((y1 + y2) / 2 + ny * gap + 6, 1)


def points_segments(slug: str, points: list[Point], segments: list[tuple[str, str]]) -> tuple[str, int, int]:
    """Labelled points, some joined by segments."""
    where = {name: (x, y) for name, x, y in points}
    for a, b in segments:
        if a not in where or b not in where:
            raise ValueError(f"segment {a}{b} joins a point that is not drawn")
    w = int(max(x for _, x, _ in points)) + 60
    h = int(max(y for _, _, y in points)) + 50
    body = [f'  <line class="segment" x1="{where[a][0]}" y1="{where[a][1]}" x2="{where[b][0]}" y2="{where[b][1]}" '
            f'stroke="{INK}" stroke-width="3"/>\n' for a, b in segments]
    body += [_dot(x, y, name) for name, x, y in points]
    names = ", ".join(name for name, _, _ in points)
    joined = " và một số đoạn thẳng nối các điểm" if segments else ""
    return svg(slug, w, h, "Điểm và đoạn thẳng", f"Các điểm {names}{joined}.", "".join(body))


def line_kinds(slug: str, kinds: list[str]) -> tuple[str, int, int]:
    """Numbered drawings, each a segment (two end points), a straight line (no ends) or a curve."""
    body = []
    for i, kind in enumerate(kinds):
        if kind not in LINE_KINDS:
            raise ValueError(f"unknown line kind {kind}")
        x = 20 + i * 170
        if kind == "segment":
            body.append(f'  <g class="kind"><line x1="{x + 25}" y1="70" x2="{x + 135}" y2="70" stroke="{INK}" stroke-width="3"/>'
                        f'<circle cx="{x + 25}" cy="70" r="5" fill="{INK}"/><circle cx="{x + 135}" cy="70" r="5" fill="{INK}"/></g>\n')
        elif kind == "line":
            body.append(f'  <g class="kind"><line x1="{x + 2}" y1="90" x2="{x + 158}" y2="50" stroke="{INK}" stroke-width="3"/></g>\n')
        else:
            body.append(f'  <g class="kind"><path d="M{x + 15} 95 C{x + 50} 10, {x + 110} 130, {x + 150} 45" fill="none" '
                        f'stroke="{INK}" stroke-width="3"/></g>\n')
        body.append(text(x + 80, 140, f"({i + 1})", 18, 700, SUB))
    n = len(kinds)
    return svg(slug, 20 + n * 170, 160, "Các hình vẽ được đánh số",
               f"{n} hình vẽ được đánh số từ (1) đến ({n}).", "".join(body))


def polyline(slug: str, lengths: list[int], solved: bool = False) -> tuple[str, int, int]:
    """A polyline A–B–C… with each segment's length in cm; `solved` adds the total."""
    if not 2 <= len(lengths) <= 4:
        raise ValueError("a polyline here has 2 to 4 segments")
    labels = "ABCDE"[:len(lengths) + 1]
    pts = [(40 + i * 130, 150 if i % 2 == 0 else 50) for i in range(len(labels))]
    body = []
    for i, n in enumerate(lengths):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        body.append(f'  <line class="segment" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{BLUE}" stroke-width="4"/>\n')
        lx, ly = _label_off(x1, y1, x2, y2)
        body.append(text(lx, ly, f"{n} cm", 17, 700, GREEN_D))
    body += [_dot(x, y, name, dy=(26 if y > 100 else -14)) for name, (x, y) in zip(labels, pts)]
    w, h = 80 + 130 * len(lengths), 200
    each = ", ".join(f"{n} cm" for n in lengths)
    if not solved:
        return svg(slug, w, h, f"Đường gấp khúc {labels}", f"Đường gấp khúc {labels} gồm các đoạn thẳng dài {each}.", "".join(body))
    total = sum(lengths)
    body.append(f'  <rect x="{w / 2 - 150}" y="200" width="300" height="40" rx="20" fill="{INK}"/>\n')
    body.append(text(w / 2, 227, f"{' + '.join(map(str, lengths))} = {total} cm", 19, 700, "#fff"))
    return svg(slug, w, 256, f"Đường gấp khúc {labels} dài {total} cm",
               f"Đường gấp khúc {labels} gồm các đoạn thẳng dài {each}; tổng là {total} cm.", "".join(body))


def _shape_svg(kind: str, cx: float, cy: float) -> str:
    style = f'fill="#DCEBFF" stroke="{BLUE_D}" stroke-width="3"'
    pts = {
        "triangle": [(0, -45), (45, 35), (-45, 35)],
        "quad-square": [(-38, -38), (38, -38), (38, 38), (-38, 38)],
        "quad-rect": [(-50, -30), (50, -30), (50, 30), (-50, 30)],
        "quad-kite": [(0, -48), (34, -6), (0, 45), (-34, -6)],
        "quad-trapezoid": [(-25, -32), (25, -32), (50, 32), (-50, 32)],
        "quad-irregular": [(-40, -25), (30, -42), (48, 30), (-30, 38)],
        "pentagon": [(0, -45), (43, -14), (27, 37), (-27, 37), (-43, -14)],
    }
    if kind == "circle":
        return f'  <circle class="shape" cx="{cx}" cy="{cy}" r="42" {style}/>\n'
    d = " ".join(f"{cx + x},{cy + y}" for x, y in pts[kind])
    return f'  <polygon class="shape" points="{d}" {style}/>\n'


def shapes_row(slug: str, kinds: list[str]) -> tuple[str, int, int]:
    """Numbered shapes in a row (Hình 1, Hình 2, …)."""
    body = []
    for i, kind in enumerate(kinds):
        if kind not in SHAPE_KINDS:
            raise ValueError(f"unknown shape {kind}")
        cx = 80 + i * 140
        body.append(_shape_svg(kind, cx, 70))
        body.append(text(cx, 150, f"Hình {i + 1}", 17, 700, SUB))
    n = len(kinds)
    return svg(slug, 20 + n * 140, 172, "Các hình được đánh số", f"{n} hình phẳng được đánh số từ Hình 1 đến Hình {n}.", "".join(body))


def strips(slug: str, k: int) -> tuple[str, int, int]:
    """A rectangle cut into k strips by vertical lines (count the quadrilaterals in it)."""
    if not 1 <= k <= 5:
        raise ValueError("1 to 5 strips")
    x0, y0, w, h = 40, 30, 360, 130
    body = [f'  <rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="#FFF3D6" stroke="{INK}" stroke-width="3"/>\n']
    for i in range(1, k):
        x = x0 + w * i / k
        body.append(f'  <line class="divider" x1="{x:.1f}" y1="{y0}" x2="{x:.1f}" y2="{y0 + h}" stroke="{INK}" stroke-width="3"/>\n')
    return svg(slug, 440, 190, "Đếm các hình tứ giác", "Một hình chữ nhật được chia bởi các đoạn thẳng dọc.", "".join(body))


def fan(slug: str, m: int) -> tuple[str, int, int]:
    """A triangle with m lines from the top corner down to the base (count the triangles in it)."""
    if not 0 <= m <= 4:
        raise ValueError("0 to 4 inner lines")
    top, left, right, base = (220, 25), 40, 400, 175
    body = [f'  <polygon points="{top[0]},{top[1]} {right},{base} {left},{base}" fill="#E3F6E9" stroke="{INK}" stroke-width="3"/>\n']
    for i in range(1, m + 1):
        x = left + (right - left) * i / (m + 1)
        body.append(f'  <line class="divider" x1="{top[0]}" y1="{top[1]}" x2="{x:.1f}" y2="{base}" stroke="{INK}" stroke-width="3"/>\n')
    return svg(slug, 440, 200, "Đếm các hình tam giác", "Một hình tam giác có các đoạn thẳng nối đỉnh trên với cạnh đáy.", "".join(body))


def pieces(slug: str, piece: str, count: int) -> tuple[str, int, int]:
    """Equal paper pieces laid apart, to be joined into a new shape."""
    if piece not in PIECE_KINDS or not 2 <= count <= 4:
        raise ValueError(f"cannot draw {count} {piece} pieces")
    shapes = {"triangle": "0,0 80,80 0,80", "square": "0,0 70,0 70,70 0,70", "rect": "0,0 100,0 100,50 0,50"}
    colors = (BLUE, GREEN, "#F2A541", HI)
    body = [f'  <polygon class="piece" points="{shapes[piece]}" transform="translate({30 + i * 130} 40)" '
            f'fill="{colors[i]}" fill-opacity="0.75" stroke="{INK}" stroke-width="2.5"/>\n' for i in range(count)]
    names = {"triangle": "hình tam giác", "square": "hình vuông", "rect": "hình chữ nhật"}
    return svg(slug, 40 + count * 130, 160, "Các mảnh giấy để ghép hình",
               f"{count} mảnh giấy {names[piece]} bằng nhau.", "".join(body))


def ruler(slug: str, start: int, end: int, solved: bool = False) -> tuple[str, int, int]:
    """Segment AB lying on a 0–12 cm ruler from mark `start` to mark `end`; `solved` adds its length."""
    if not 0 <= start < end <= RULER_CM:
        raise ValueError(f"segment {start}→{end} does not fit a {RULER_CM} cm ruler")
    x0, y0 = 40, 90
    body = [f'  <rect x="{x0 - 16}" y="{y0}" width="{RULER_CM * CM + 32}" height="62" rx="6" fill="#FFE8A3" stroke="{FRAME}" stroke-width="2"/>\n']
    for c in range(RULER_CM + 1):
        x = x0 + c * CM
        body.append(f'  <line class="tick-cm" x1="{x}" y1="{y0}" x2="{x}" y2="{y0 + 24}" stroke="{INK}" stroke-width="2"/>\n')
        body.append(text(x, y0 + 46, str(c), 15, 700, INK))
        if c < RULER_CM:
            body.append(f'  <line x1="{x + CM / 2}" y1="{y0}" x2="{x + CM / 2}" y2="{y0 + 14}" stroke="{SUB}" stroke-width="1.5"/>\n')
    xa, xb = x0 + start * CM, x0 + end * CM
    body.append(f'  <line class="segment" x1="{xa}" y1="66" x2="{xb}" y2="66" stroke="{HI}" stroke-width="5"/>\n')
    body += [_dot(xa, 66, "A"), _dot(xb, 66, "B")]
    w = RULER_CM * CM + 80
    where = f"Đoạn thẳng AB đặt trên thước có vạch từ 0 đến {RULER_CM} cm: điểm A ở vạch {start}, điểm B ở vạch {end}."
    if not solved:
        return svg(slug, w, 172, "Đoạn thẳng AB dài mấy xăng-ti-mét?", where, "".join(body))
    n = end - start
    body.append(text((xa + xb) / 2, 34, f"{end} − {start} = {n} cm", 18, 800, HI))
    return svg(slug, w, 172, f"Đoạn thẳng AB dài {n} cm", f"{where} AB dài {end} − {start} = {n} cm.", "".join(body))
