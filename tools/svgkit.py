"""SVG primitives and reusable maths figures for question and explanation images.

Every figure returns (svg_text, width, height). IDs are prefixed with the slug so several
images can be inlined on one page without clashing.
"""
from __future__ import annotations

from html import escape

BG, INK, SUB = "#FFF8EC", "#1F2A44", "#5B6478"
BLUE, BLUE_D = "#3B82F6", "#1D4ED8"
GREEN, GREEN_D = "#22A06B", "#15803D"
HI, FRAME, PANEL = "#E5484D", "#C9B99A", "#E7DCC6"
FONT = "'Be Vietnam Pro', 'Nunito', 'Segoe UI', Arial, sans-serif"
Fill = tuple[str, str]
B, G = (BLUE, BLUE_D), (GREEN, GREEN_D)


def svg(slug: str, w: int, h: int, title: str, desc: str, body: str) -> tuple[str, int, int]:
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
           f'aria-labelledby="{slug}-title {slug}-desc" font-family="{FONT}">\n'
           f'  <title id="{slug}-title">{escape(title)}</title>\n  <desc id="{slug}-desc">{escape(desc)}</desc>\n'
           f'  <rect width="{w}" height="{h}" rx="16" fill="{BG}"/>\n{body}</svg>\n')
    return doc, w, h


def text(x: float, y: float, s: str, size: int = 18, weight: int = 600, fill: str = INK, anchor: str = "middle") -> str:
    return f'  <text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>\n'


def counter(cx: float, cy: float, fill: Fill, r: float = 8, crossed: bool = False) -> str:
    color, dark = fill
    out = (f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" stroke="{dark}" stroke-width="1.5"{" opacity=\"0.35\"" if crossed else ""}/>\n'
           f'  <circle cx="{cx - r * 0.35:.1f}" cy="{cy - r * 0.35:.1f}" r="{r * 0.3:.1f}" fill="#fff" opacity="0.7"/>\n')
    if crossed:
        d = r + 2
        out += (f'  <path d="M{cx - d} {cy - d} L{cx + d} {cy + d} M{cx + d} {cy - d} L{cx - d} {cy + d}" '
                f'stroke="{HI}" stroke-width="2.5" stroke-linecap="round"/>\n')
    return out


def ten_frame(x: float, y: float, fills: list[Fill], cell: int = 30, crossed: frozenset[int] = frozenset()) -> str:
    """Fill cells left→right, top→bottom; `crossed` holds indexes of counters drawn as taken away."""
    out = [f'  <rect x="{x}" y="{y}" width="{cell * 5}" height="{cell * 2}" rx="4" fill="#fff" stroke="{FRAME}" stroke-width="1.5"/>\n']
    out += [f'  <line x1="{x + c * cell}" y1="{y}" x2="{x + c * cell}" y2="{y + cell * 2}" stroke="{FRAME}"/>\n' for c in range(1, 5)]
    out.append(f'  <line x1="{x}" y1="{y + cell}" x2="{x + cell * 5}" y2="{y + cell}" stroke="{FRAME}"/>\n')
    for i, f in enumerate(fills):
        out.append(counter(x + (i % 5) * cell + cell / 2, y + (i // 5) * cell + cell / 2, f, r=cell * 0.36, crossed=i in crossed))
    return "".join(out)


def loose_counters(x: float, y: float, n: int, fill: Fill, per_row: int = 5, gap: int = 30) -> str:
    return "".join(counter(x + (i % per_row) * gap, y + (i // per_row) * gap, fill, r=11) for i in range(n))


def pill(cx: float, cy: float, s: str, w: int = 300, fill: str = INK) -> str:
    return (f'  <rect x="{cx - w / 2}" y="{cy - 22}" width="{w}" height="44" rx="22" fill="{fill}"/>\n'
            + text(cx, cy + 7, s, 20, 700, "#fff"))


# ── Figures ───────────────────────────────────────────────────────────────
def make_ten(slug: str, a: int, b: int, solved: bool) -> tuple[str, int, int]:
    """a + b crossing 10: a in a ten-frame, b beside it; solved moves (10 - a) of b into the frame."""
    if not (0 < a < 10 and 0 < b <= 10 and a + b > 10):
        raise ValueError(f"make_ten needs a sum that crosses 10, got {a} + {b}")
    need, rest = 10 - a, a + b - 10
    body = []
    if not solved:
        body.append(ten_frame(40, 40, [B] * a))
        body.append(text(240, 86, "+", 40, 700, SUB))
        body.append(loose_counters(290, 55, b, G))
        body.append(text(300, 200, f"{a} + {b} = ?", 26, 700))
        return svg(slug, 600, 230, f"{a} + {b}", f"{a} chấm xanh dương trong khung mười ô và {b} chấm xanh lá bên cạnh.", "".join(body))
    body.append(ten_frame(40, 40, [B] * a + [G] * need))
    body.append(ten_frame(250, 40, [G] * rest))
    body.append(text(115, 128, "10", 22, 700, BLUE_D))
    body.append(text(325, 128, str(rest), 22, 700, GREEN_D))
    body.append(text(470, 72, f"Lấy {need} chấm", 17, 600, HI))
    body.append(text(470, 96, "cho đủ 10", 17, 600, HI))
    body.append(pill(300, 190, f"{a} + {b} = 10 + {rest} = {a + b}", 340))
    return svg(slug, 600, 230, f"{a} + {b} = {a + b}", f"Lấy {need} chấm xanh lá điền cho đủ khung mười ô, còn {rest} chấm; 10 + {rest} = {a + b}.", "".join(body))


def take_away(slug: str, total: int, sub: int, solved: bool) -> tuple[str, int, int]:
    """total (11–19) − sub crossing 10: take the ones first, then the rest from the ten."""
    if not (10 < total < 20 and total - 10 < sub <= 10):
        raise ValueError(f"take_away needs 11–19 minus more than its ones, got {total} − {sub}")
    ones = total - 10
    first, second = ones, sub - ones
    crossed_ten = frozenset(range(10 - second, 10)) if solved else frozenset()
    crossed_ones = frozenset(range(ones)) if solved else frozenset()
    body = [ten_frame(40, 40, [B] * 10, crossed=crossed_ten), ten_frame(250, 40, [B] * ones, crossed=crossed_ones)]
    if not solved:
        body.append(text(300, 200, f"{total} − {sub} = ?", 26, 700))
        return svg(slug, 600, 230, f"{total} − {sub}", f"{total} chấm: một khung mười ô đầy và {ones} chấm ở khung thứ hai.", "".join(body))
    body.append(text(325, 128, f"Bước 1: bớt {first}", 16, 600, HI))
    body.append(text(115, 128, f"Bước 2: bớt tiếp {second}", 16, 600, HI))
    body.append(pill(300, 190, f"{total} − {first} − {second} = {total - sub}", 340))
    return svg(slug, 600, 230, f"{total} − {sub} = {total - sub}", f"Gạch {first} chấm lẻ trước, rồi gạch tiếp {second} chấm trong khung mười; còn {total - sub} chấm.", "".join(body))


def bar_model(slug: str, base: int, diff: int, more: bool, labels: tuple[str, str], unit: str, solved: bool) -> tuple[str, int, int]:
    """Two bars: the first is `base`; the second is `diff` more (or less) than it."""
    if base <= 0 or diff <= 0 or (not more and diff >= base):
        raise ValueError(f"bar_model needs positive bars, got base={base}, diff={diff}, more={more}")
    other = base + diff if more else base - diff
    scale = 380 / max(base, other)
    x0, y1, y2, h = 140, 50, 130, 40
    w1, w2 = base * scale, other * scale
    body = [text(x0 - 16, y1 + 27, labels[0], 18, 700, INK, "end"), text(x0 - 16, y2 + 27, labels[1], 18, 700, INK, "end")]
    body.append(f'  <rect x="{x0}" y="{y1}" width="{w1:.0f}" height="{h}" rx="6" fill="{BLUE}"/>\n')
    body.append(text(x0 + w1 / 2, y1 + 27, f"{base} {unit}", 18, 700, "#fff"))
    answer = f"{other} {unit}" if solved else "?"
    # The part that differs is a dashed segment: extra length (more) or the missing length (less).
    solid_w, gap_x, gap_w = (w1, x0 + w1, w2 - w1) if more else (w2, x0 + w2, w1 - w2)
    accent = GREEN_D if more else HI
    body.append(f'  <rect x="{x0}" y="{y2}" width="{solid_w:.0f}" height="{h}" rx="6" fill="{GREEN}"/>\n')
    body.append(f'  <rect x="{gap_x:.0f}" y="{y2}" width="{gap_w:.0f}" height="{h}" rx="6" fill="none" '
                f'stroke="{accent}" stroke-width="2" stroke-dasharray="5 4"/>\n')
    body.append(text(gap_x + gap_w / 2, y2 + 27, str(diff), 18, 700, accent))
    body.append(text(gap_x + gap_w / 2, y2 + h + 26, f"{'nhiều' if more else 'ít'} hơn {diff}", 16, 600, accent))
    if more:  # total length of the second bar is the question: label it past the end
        body.append(text(x0 + w2 + 16, y2 + 27, answer, 20, 700, GREEN_D if solved else HI, "start"))
    else:     # the solid green bar is the question: label it inside
        body.append(text(x0 + w2 / 2, y2 + 27, answer, 18, 700, "#fff"))
    sign = "+" if more else "−"
    if solved:
        body.append(pill(320, 250, f"{base} {sign} {diff} = {other} ({unit})", 320))
    h_total = 290 if solved else 220
    desc = f"Sơ đồ đoạn thẳng: {labels[0]} {base} {unit}; {labels[1]} {'nhiều' if more else 'ít'} hơn {diff} {unit}."
    return svg(slug, 640, h_total, f"{labels[1]}: {base} {sign} {diff}", desc, "".join(body))


def _shape(kind: str, cx: float, cy: float, value: str, color: str) -> str:
    if kind == "circle":
        s = f'  <circle cx="{cx}" cy="{cy}" r="30" fill="#fff" stroke="{INK}" stroke-width="2"/>\n'
    elif kind == "diamond":
        s = f'  <path d="M{cx} {cy - 32} L{cx + 40} {cy} L{cx} {cy + 32} L{cx - 40} {cy} Z" fill="#fff" stroke="{INK}" stroke-width="2"/>\n'
    else:
        s = f'  <path d="M{cx} {cy - 34} L{cx + 40} {cy + 28} L{cx - 40} {cy + 28} Z" fill="#fff" stroke="{INK}" stroke-width="2"/>\n'
    return s + text(cx, cy + (12 if kind == "triangle" else 8), value, 22, 700, color)


def operation_chain(slug: str, start: int, ops: list[int], solved: bool) -> tuple[str, int, int]:
    """start → (+/−op) → ◇ → (+/−op) → △ ; solved fills the shapes in red."""
    kinds, xs, y = ["circle", "diamond", "triangle"], [70, 290, 510], 80
    values, cur = [], start
    for op in ops:
        cur += op
        values.append(cur)
    body = [_shape("circle", xs[0], y, str(start), INK)]
    for i, op in enumerate(ops):
        x1, x2 = xs[i] + 44, xs[i + 1] - 46
        body.append(f'  <line x1="{x1}" y1="{y}" x2="{x2 - 8}" y2="{y}" stroke="{SUB}" stroke-width="2"/>\n')
        body.append(f'  <path d="M{x2 - 10} {y - 6} L{x2} {y} L{x2 - 10} {y + 6} Z" fill="{SUB}"/>\n')
        body.append(text((x1 + x2) / 2, y - 14, f"{'+' if op > 0 else '−'} {abs(op)}", 20, 700, SUB))
        body.append(_shape(kinds[i + 1], xs[i + 1], y, str(values[i]) if solved else "", HI))
    title = f"Bắt đầu từ {start}, " + ", ".join(f"{'cộng' if o > 0 else 'trừ'} {abs(o)}" for o in ops)
    desc = title + (f"; kết quả lần lượt là {', '.join(map(str, values))}." if solved else "; hai ô trống cần điền.")
    return svg(slug, 600, 160, title, desc, "".join(body))


def place_value(slug: str, tens: int, ones: int, solved: bool = True) -> tuple[str, int, int]:
    """Tens as rods of ten squares, ones as single squares; solved adds the counts and the number they make."""
    if not (0 < tens <= 9 and 0 <= ones <= 9):
        raise ValueError(f"place_value needs 1–9 tens and 0–9 ones, got {tens}, {ones}")
    cell, body = 14, []
    for r in range(tens):
        x = 40 + r * 26
        body += [f'  <rect x="{x}" y="{40 + k * cell}" width="{cell}" height="{cell}" fill="{BLUE}" stroke="{BLUE_D}"/>\n' for k in range(10)]
    ox = 40 + tens * 26 + 40
    body += [f'  <rect x="{ox + (k % 3) * 22}" y="{40 + (k // 3) * 22}" width="{cell}" height="{cell}" fill="{GREEN}" stroke="{GREEN_D}"/>\n' for k in range(ones)]
    w = max(420, ox + 140)
    if not solved:
        return svg(slug, int(w), 220, "Đếm thanh mười và ô vuông lẻ",
                   "Các thanh mười ô vuông màu xanh dương và các ô vuông lẻ màu xanh lá. Đếm xem có mấy thanh, mấy ô lẻ.",
                   "".join(body))
    body.append(text(40 + tens * 13, 200, f"{tens} chục", 18, 700, BLUE_D))
    if ones:
        body.append(text(ox + 30, 200, f"{ones} đơn vị", 18, 700, GREEN_D))
    body.append(pill(w / 2, 240, f"{tens} chục {ones} đơn vị: {tens * 10 + ones}", 320))
    return svg(slug, int(w), 280, f"{tens} chục và {ones} đơn vị", f"{tens} thanh mười ô vuông và {ones} ô vuông lẻ tạo thành số {tens * 10 + ones}.", "".join(body))


def number_line(slug: str, given: int, answer: int, solved: bool = True) -> tuple[str, int, int]:
    """A stretch of the number line around `given`, with a hop of one to `answer` (shown as ? unless solved)."""
    lo = min(given, answer) - 2
    xs = {n: 60 + (n - lo) * 86 for n in range(lo, lo + 7)}
    y = 90
    body = [f'  <line x1="30" y1="{y}" x2="610" y2="{y}" stroke="{INK}" stroke-width="2"/>\n',
            f'  <path d="M600 {y - 7} L614 {y} L600 {y + 7} Z" fill="{INK}"/>\n']
    for n, x in xs.items():
        mark = n in (given, answer)
        body.append(f'  <line x1="{x}" y1="{y - 8}" x2="{x}" y2="{y + 8}" stroke="{INK}" stroke-width="2"/>\n')
        if mark:
            color = BLUE if n == given else HI
            body.append(f'  <circle cx="{x}" cy="{y + 32}" r="18" fill="{color}"/>\n')
        label = "?" if n == answer and not solved else str(n)
        body.append(text(x, y + 39, label, 18, 700, "#fff" if mark else INK))
    a, b = xs[given], xs[answer]
    body.append(f'  <path d="M{a} {y - 14} Q{(a + b) / 2} {y - 54} {b} {y - 14}" fill="none" stroke="{HI}" stroke-width="2.5"/>\n')
    body.append(text((a + b) / 2, y - 46, "+1" if answer > given else "−1", 18, 700, HI))
    word = "liền sau" if answer > given else "liền trước"
    if not solved:
        return svg(slug, 640, 160, f"Tìm số {word} của {given}",
                   f"Tia số quanh {given}; từ {given} nhảy một bước tới ô có dấu hỏi.", "".join(body))
    return svg(slug, 640, 160, f"Số {word} của {given}", f"Tia số từ {lo} đến {lo + 6}; từ {given} nhảy một bước được {answer}, là số {word}.", "".join(body))


def column_arith(slug: str, items: list[tuple[int, str, int]], solved: bool = True) -> tuple[str, int, int]:
    """Column additions/subtractions of two-digit numbers, results in red (a blank box unless solved)."""
    body = []
    for i, (a, op, b) in enumerate(items):
        result = a + b if op == "+" else a - b
        x = 50 + i * 150
        for row, value in enumerate((a, b)):
            body.append(text(x + 70, 52 + row * 36, str(value), 26, 700, INK, "end"))
        body.append(text(x + 10, 70, op if op == "+" else "−", 26, 700, SUB))
        body.append(f'  <line x1="{x + 14}" y1="{100}" x2="{x + 76}" y2="{100}" stroke="{INK}" stroke-width="2"/>\n')
        if solved:
            body.append(text(x + 70, 134, str(result), 26, 700, HI, "end"))
        else:
            body.append(f'  <rect x="{x + 20}" y="{108}" width="{56}" height="{36}" rx="6" fill="#fff" stroke="{HI}" stroke-width="2" stroke-dasharray="5 4"/>\n')
        body.append(text(x + 40, 172, f"{chr(97 + i)})", 16, 600, SUB))
    if not solved:
        desc = "; ".join(f"{a} {op} {b}" for a, op, b in items)
        return svg(slug, 50 + 150 * len(items), 196, "Đặt tính rồi tính", f"Đặt tính theo cột: {desc}; kết quả còn trống.", "".join(body))
    desc = "; ".join(f"{a} {op} {b} = {a + b if op == '+' else a - b}" for a, op, b in items)
    return svg(slug, 50 + 150 * len(items), 196, "Đặt tính rồi tính", f"Đặt tính theo cột: {desc}.", "".join(body))


def term_labels(slug: str, a: int, op: str, b: int, ask: int | None = None) -> tuple[str, int, int]:
    """An equation with the name of each part under it (số hạng / tổng, số bị trừ / số trừ / hiệu).
    With `ask` (0, 1 or 2) the names are hidden and that part is circled with a question mark under it."""
    plus = op == "+"
    result = a + b if plus else a - b
    if result < 0:
        raise ValueError(f"term_labels needs a non-negative result, got {a} {op} {b}")
    names = ("Số hạng", "Số hạng", "Tổng") if plus else ("Số bị trừ", "Số trừ", "Hiệu")
    colors = (BLUE_D, GREEN_D, HI)
    xs = (90, 230, 380)
    body = [text(160, 70, "+" if plus else "−", 34, 700, SUB), text(305, 70, "=", 34, 700, SUB)]
    sign = "+" if plus else "−"
    if ask is not None:
        for i, (x, value, color) in enumerate(zip(xs, (a, b, result), colors)):
            body.append(text(x, 70, str(value), 34, 700, color))
        x = xs[ask]
        body.append(f'  <circle cx="{x}" cy="58" r="34" fill="none" stroke="{HI}" stroke-width="3"/>\n')
        body.append(f'  <line x1="{x}" y1="94" x2="{x}" y2="108" stroke="{HI}" stroke-width="2"/>\n')
        body.append(text(x, 132, "?", 22, 700, HI))
        return svg(slug, 470, 150, "Số được khoanh tên là gì?",
                   f"Phép tính {a} {sign} {b} = {result}; số {(a, b, result)[ask]} được khoanh tròn.", "".join(body))
    for x, value, name, color in zip(xs, (a, b, result), names, colors):
        body.append(text(x, 70, str(value), 34, 700, color))
        body.append(f'  <line x1="{x}" y1="84" x2="{x}" y2="104" stroke="{color}" stroke-width="2"/>\n')
        body.append(text(x, 126, name, 17, 700, color))
    desc = f"Phép tính {a} {sign} {b} = {result}: " + ", ".join(f"{v} là {n.lower()}" for v, n in zip((a, b, result), names)) + "."
    return svg(slug, 470, 150, "Tên các thành phần của phép tính", desc, "".join(body))


WEIGHTS = (1, 2, 5)


def scale(slug: str, item: str, weights: list[int], solved: bool = True) -> tuple[str, int, int]:
    """A balanced pan scale: the item on the left, kilogram weights on the right."""
    if not weights or any(w not in WEIGHTS for w in weights):
        raise ValueError(f"scale needs weights from {WEIGHTS}, got {weights}")
    total = sum(weights)
    body = [f'  <path d="M240 200 L220 236 H260 Z" fill="{SUB}"/>\n',
            f'  <line x1="240" y1="200" x2="240" y2="70" stroke="{SUB}" stroke-width="6"/>\n',
            f'  <line x1="90" y1="70" x2="390" y2="70" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>\n']
    for cx in (110, 370):
        body.append(f'  <line x1="{cx}" y1="70" x2="{cx}" y2="150" stroke="{SUB}" stroke-width="2"/>\n')
        body.append(f'  <path d="M{cx - 70} 150 H{cx + 70} Q{cx} 186 {cx - 70} 150 Z" fill="{PANEL}" stroke="{FRAME}" stroke-width="2"/>\n')
    body.append(f'  <ellipse cx="110" cy="122" rx="48" ry="30" fill="{GREEN}" stroke="{GREEN_D}" stroke-width="3"/>\n')
    body.append(text(110, 128, item, 15, 700, "#fff"))
    x = 370 - (len(weights) * 44 - 6) / 2
    for w in weights:
        h = 22 + 6 * w
        body.append(f'  <rect x="{x}" y="{150 - h}" width="38" height="{h}" rx="6" fill="{BLUE}" stroke="{BLUE_D}" stroke-width="2"/>\n')
        body.append(text(x + 19, 146 - h / 2 + 4, f"{w} kg", 12, 700, "#fff"))
        x += 44
    body.append(pill(240, 262, f"{' + '.join(f'{w} kg' for w in weights)} = {total if solved else '?'} kg", 300))
    if not solved:
        desc = f"Cân thăng bằng: bên trái là {item}, bên phải là các quả cân " + ", ".join(f"{w} kg" for w in weights) + "."
        return svg(slug, 480, 290, f"{item} nặng bao nhiêu ki-lô-gam?", desc, "".join(body))
    desc = f"Cân thăng bằng: bên trái là {item}, bên phải là các quả cân " + ", ".join(f"{w} kg" for w in weights) + f"; {item} nặng {total} kg."
    return svg(slug, 480, 290, f"{item} nặng bao nhiêu ki-lô-gam?", desc, "".join(body))


def bottles(slug: str, container: str, litres: int, solved: bool = True) -> tuple[str, int, int]:
    """A container poured into 1-litre bottles, one bottle per litre."""
    if not 1 <= litres <= 10:
        raise ValueError(f"bottles needs 1–10 litres, got {litres}")
    body = [f'  <rect x="30" y="60" width="90" height="120" rx="14" fill="{BLUE}" stroke="{BLUE_D}" stroke-width="3"/>\n',
            text(75, 126, container, 14, 700, "#fff"),
            f'  <path d="M130 120 H170" stroke="{SUB}" stroke-width="3" marker-end="none"/>\n',
            f'  <path d="M166 112 L178 120 L166 128 Z" fill="{SUB}"/>\n']
    for i in range(litres):
        col, row = i % 5, i // 5
        x, y = 196 + col * 50, 48 + row * 86
        body.append(f'  <g class="bottle"><rect x="{x + 12}" y="{y}" width="12" height="12" fill="{FRAME}"/>'
                    f'<rect x="{x}" y="{y + 12}" width="36" height="60" rx="8" fill="#BFE3F7" stroke="{BLUE_D}" stroke-width="2"/>'
                    f'</g>\n')
        body.append(text(x + 18, y + 48, "1 l", 13, 700, BLUE_D))
    body.append(pill(270, 232, f"{litres} chai 1 l: {litres if solved else '?'} l", 240))
    desc = (f"{container} rót đầy được {litres} chai, mỗi chai 1 lít, nên {container} chứa {litres} l." if solved
            else f"{container} rót đầy được {litres} chai, mỗi chai 1 lít.")
    return svg(slug, 470, 260, f"{container} chứa bao nhiêu lít?", desc, "".join(body))
