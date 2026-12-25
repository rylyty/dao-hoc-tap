"""Place-value pictures for Toán 2, topic 10 (Các số trong phạm vi 1 000): hundred squares, ten rods and unit cubes,
and a number line counting in tens or hundreds.

Every figure returns (svg_text, width, height), like svgkit. Descriptions never give the number shown or the blank
value; a `solved` picture adds it.
"""
from __future__ import annotations

from svgkit import BLUE, BLUE_D, GREEN, GREEN_D, HI, INK, SUB, svg, text

CELL = 8
SQUARE = CELL * 10


def _hundred(x: float, y: float) -> str:
    lines = "".join(f'<line x1="{x + i * CELL}" y1="{y}" x2="{x + i * CELL}" y2="{y + SQUARE}" stroke="{BLUE_D}" stroke-width=".6"/>'
                    f'<line x1="{x}" y1="{y + i * CELL}" x2="{x + SQUARE}" y2="{y + i * CELL}" stroke="{BLUE_D}" stroke-width=".6"/>'
                    for i in range(1, 10))
    return (f'  <g class="hundred"><rect x="{x}" y="{y}" width="{SQUARE}" height="{SQUARE}" fill="{BLUE}" '
            f'stroke="{BLUE_D}" stroke-width="2"/>{lines}</g>\n')


def _ten(x: float, y: float) -> str:
    lines = "".join(f'<line x1="{x}" y1="{y + i * CELL}" x2="{x + CELL}" y2="{y + i * CELL}" stroke="{GREEN_D}" stroke-width=".6"/>'
                    for i in range(1, 10))
    return (f'  <g class="ten"><rect x="{x}" y="{y}" width="{CELL}" height="{SQUARE}" fill="{GREEN}" '
            f'stroke="{GREEN_D}" stroke-width="1.5"/>{lines}</g>\n')


def _one(x: float, y: float) -> str:
    return f'  <rect class="one" x="{x}" y="{y}" width="{CELL + 2}" height="{CELL + 2}" fill="#F5A524" stroke="#B45309" stroke-width="1.5"/>\n'


def blocks(slug: str, hundreds: int, tens: int, ones: int, solved: bool = False) -> tuple[str, int, int]:
    """Base-ten blocks for hundreds·100 + tens·10 + ones (up to 1000 as ten hundred squares)."""
    value = hundreds * 100 + tens * 10 + ones
    if not (0 <= hundreds <= 10 and 0 <= tens <= 9 and 0 <= ones <= 9) or not 0 < value <= 1000:
        raise ValueError(f"blocks show 1–1000 as ≤10 hundreds, ≤9 tens, ≤9 ones, got {hundreds}, {tens}, {ones}")
    body, x = [], 20
    per_row = 5
    for i in range(hundreds):
        body.append(_hundred(20 + (i % per_row) * (SQUARE + 10), 20 + (i // per_row) * (SQUARE + 10)))
    if hundreds:
        x = 20 + min(hundreds, per_row) * (SQUARE + 10) + 6
    for i in range(tens):
        body.append(_ten(x + i * (CELL + 6), 20))
    if tens:
        x += tens * (CELL + 6) + 10
    for i in range(ones):
        body.append(_one(x + (i % 3) * (CELL + 6), 20 + (i // 3) * (CELL + 6)))
    if ones:
        x += 3 * (CELL + 6)
    rows = max(1, (hundreds + per_row - 1) // per_row)
    w, h = max(int(x) + 20, 200), 30 + rows * (SQUARE + 10)
    if solved:
        body.append(text(w / 2, h + 26, str(value), 28, 800, HI))
        h += 40
    return svg(slug, w, h, "Trăm, chục, đơn vị", "Các tấm một trăm, thanh một chục và khối một đơn vị.", "".join(body))


def number_line(slug: str, start: int, step: int, count: int, blank: int, solved: bool = False) -> tuple[str, int, int]:
    """A line with `count` marks start, start+step, …; mark `blank` (0-based) is an empty box until solved."""
    if not 0 <= blank < count or count < 3 or start < 0 or start + step * (count - 1) > 1000:
        raise ValueError(f"number line {start}+{step}×{count} with blank {blank} does not fit 0–1000")
    gap = 90
    w = 60 + gap * (count - 1)
    body = [f'  <line x1="20" y1="60" x2="{w - 10}" y2="60" stroke="{INK}" stroke-width="3"/>\n',
            f'  <path d="M{w - 10} 60 l-12 -7 v14 z" fill="{INK}"/>\n']
    for i in range(count):
        x, value = 30 + i * gap, start + i * step
        body.append(f'  <line class="tick" x1="{x}" y1="50" x2="{x}" y2="70" stroke="{INK}" stroke-width="2"/>\n')
        if i == blank and not solved:
            body.append(f'  <rect class="blank" x="{x - 26}" y="80" width="52" height="30" rx="6" fill="#fff" stroke="{HI}" stroke-width="2" stroke-dasharray="5 4"/>\n')
        else:
            body.append(text(x, 102, str(value), 20, 700, HI if i == blank else SUB))
    return svg(slug, w, 130, "Tia số", f"Tia số bắt đầu từ {start}, hai vạch liền nhau cách nhau {step}; một vạch còn trống.",
               "".join(body))
