"""Data and chance pictures for Toán 2, topic 13 (Làm quen với yếu tố thống kê, xác suất): scattered shapes to sort
and count, a tally table, a pictograph, and a bag of coloured balls.

Every figure returns (svg_text, width, height), like svgkit. Pictures never write the counts as numbers: counting
is the question. Descriptions name the kinds, not how many.
"""
from __future__ import annotations

import random
from html import escape

from svgkit import BLUE, BLUE_D, FRAME, GREEN, GREEN_D, HI, INK, SUB, svg, text

SHAPE_KINDS = {"circle": "hình tròn", "triangle": "hình tam giác", "square": "hình vuông", "star": "ngôi sao"}
SHAPE_COLOURS = {"circle": (HI, "#9F1D21"), "triangle": (BLUE, BLUE_D), "square": (GREEN, GREEN_D), "star": ("#F5A524", "#B45309")}
BALL_COLOURS = {"đỏ": (HI, "#9F1D21"), "xanh": (BLUE, BLUE_D), "vàng": ("#F5C518", "#A16207"), "trắng": ("#FFFFFF", SUB)}
MIN_GAP = 40


def _shape(kind: str, x: float, y: float) -> str:
    fill, edge = SHAPE_COLOURS[kind]
    head = f'  <g class="shape" data-x="{x:.1f}" data-y="{y:.1f}">'
    if kind == "circle":
        return head + f'<circle cx="{x}" cy="{y}" r="15" fill="{fill}" stroke="{edge}" stroke-width="2"/></g>\n'
    if kind == "triangle":
        return head + f'<path d="M{x} {y - 16} L{x + 17} {y + 13} L{x - 17} {y + 13} Z" fill="{fill}" stroke="{edge}" stroke-width="2"/></g>\n'
    if kind == "square":
        return head + f'<rect x="{x - 14}" y="{y - 14}" width="28" height="28" fill="{fill}" stroke="{edge}" stroke-width="2"/></g>\n'
    pts = " ".join(f"{x + dx:.1f},{y + dy:.1f}" for dx, dy in
                   [(0, -17), (5, -6), (16, -5), (8, 3), (10, 15), (0, 9), (-10, 15), (-8, 3), (-16, -5), (-5, -6)])
    return head + f'<polygon points="{pts}" fill="{fill}" stroke="{edge}" stroke-width="2"/></g>\n'


def scattered(slug: str, counts: list[tuple[str, int]], seed: int) -> tuple[str, int, int]:
    """Shapes of each kind placed at random (seeded), at least MIN_GAP apart, for sorting and counting."""
    if any(k not in SHAPE_KINDS or not 0 < n <= 9 for k, n in counts):
        raise ValueError(f"scattered shapes take kinds {sorted(SHAPE_KINDS)} with 1–9 each, got {counts}")
    rng = random.Random(seed)
    w, h = 480, 260
    spots = [(40 + c * 50, 40 + r * 50) for r in range(4) for c in range(9)]
    total = sum(n for _, n in counts)
    chosen = rng.sample(spots, total)
    kinds = [k for k, n in counts for _ in range(n)]
    rng.shuffle(kinds)
    body = [_shape(k, x + rng.choice((-4, 0, 4)), y + rng.choice((-4, 0, 4))) for k, (x, y) in zip(kinds, chosen)]
    names = ", ".join(SHAPE_KINDS[k] for k, _ in counts)
    return svg(slug, w, h, "Các hình", f"Các hình nằm lẫn lộn: {names}.", "".join(body))


def _tally_marks(x: float, y: float, n: int) -> list[str]:
    out = []
    for i in range(n):
        group, k = divmod(i, 5)
        gx = x + group * 52
        if k < 4:
            out.append(f'  <line class="mark" x1="{gx + k * 9}" y1="{y - 14}" x2="{gx + k * 9}" y2="{y + 14}" stroke="{INK}" stroke-width="3"/>\n')
        else:
            out.append(f'  <g class="five"><line class="mark" x1="{gx - 5}" y1="{y + 10}" x2="{gx + 33}" y2="{y - 10}" '
                       f'stroke="{HI}" stroke-width="3"/></g>\n')
    return out


def tally(slug: str, rows: list[tuple[str, int]]) -> tuple[str, int, int]:
    """A two-column table: what was counted, and tally marks (every fifth mark crosses the other four)."""
    if not rows or any(not 0 < n <= 20 for _, n in rows):
        raise ValueError(f"a tally table takes 1–20 marks per row, got {rows}")
    w, row_h = 420, 46
    h = 72 + row_h * len(rows)
    body = [f'  <rect x="20" y="16" width="{w - 40}" height="{h - 32}" rx="8" fill="#fff" stroke="{FRAME}" stroke-width="2"/>\n',
            text(90, 42, "Loại", 18, 800, SUB), text(270, 42, "Kiểm đếm", 18, 800, SUB)]
    for i, (label, n) in enumerate(rows):
        y = 56 + i * row_h + row_h / 2 - 6
        body.append(f'  <line x1="20" y1="{56 + i * row_h - 4}" x2="{w - 20}" y2="{56 + i * row_h - 4}" stroke="{FRAME}"/>\n')
        body.append(text(90, y + 6, label, 20, 700, INK))
        body += _tally_marks(170, y, n)
    body.append(f'  <line x1="160" y1="16" x2="160" y2="{h - 16}" stroke="{FRAME}"/>\n')
    names = ", ".join(escape(label) for label, _ in rows)
    return svg(slug, w, h, "Bảng kiểm đếm", f"Bảng kiểm đếm các loại: {names}.", "".join(body))


def pictograph(slug: str, rows: list[tuple[str, int]]) -> tuple[str, int, int]:
    """A picture chart: one round icon per item in each row."""
    if not rows or any(not 0 < n <= 10 for _, n in rows):
        raise ValueError(f"a pictograph takes 1–10 icons per row, got {rows}")
    w, row_h = 520, 48
    h = 40 + row_h * len(rows)
    body = []
    colours = [(HI, "#9F1D21"), (BLUE, BLUE_D), (GREEN, GREEN_D), ("#F5A524", "#B45309")]
    for i, (label, n) in enumerate(rows):
        y = 40 + i * row_h
        fill, edge = colours[i % len(colours)]
        body.append(text(70, y + 6, label, 20, 700, INK))
        body.append(f'  <line x1="130" y1="{y - 22}" x2="130" y2="{y + 22}" stroke="{FRAME}" stroke-width="2"/>\n')
        body += [f'  <circle class="icon" cx="{156 + k * 36}" cy="{y}" r="14" fill="{fill}" stroke="{edge}" stroke-width="2"/>\n'
                 for k in range(n)]
    names = ", ".join(escape(label) for label, _ in rows)
    return svg(slug, w, h, "Biểu đồ tranh", f"Biểu đồ tranh, mỗi hình tròn là một con vật hoặc đồ vật: {names}.", "".join(body))


def ball_bag(slug: str, balls: dict[str, int]) -> tuple[str, int, int]:
    """A bag holding coloured balls (colours from BALL_COLOURS)."""
    if not balls or any(c not in BALL_COLOURS or not 0 < n <= 6 for c, n in balls.items()):
        raise ValueError(f"a bag takes 1–6 balls of colours {sorted(BALL_COLOURS)}, got {balls}")
    body = ['  <path d="M60 70 Q40 220 150 226 Q260 220 240 70 Z" fill="#E7DCC6" stroke="#8A6D3B" stroke-width="3"/>\n',
            '  <path d="M60 70 Q150 50 240 70" fill="none" stroke="#8A6D3B" stroke-width="3"/>\n']
    i = 0
    for colour, n in balls.items():
        fill, edge = BALL_COLOURS[colour]
        for _ in range(n):
            x, y = 95 + (i % 4) * 36, 110 + (i // 4) * 36
            body.append(f'  <circle class="ball" data-colour="{colour}" cx="{x}" cy="{y}" r="15" fill="{fill}" stroke="{edge}" stroke-width="2"/>\n')
            i += 1
    return svg(slug, 300, 250, "Túi bóng", "Một túi đựng các quả bóng.", "".join(body))
