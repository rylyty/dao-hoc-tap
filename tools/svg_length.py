"""Length pictures for Toán 2, topic 11 (Đề-xi-mét. Mét. Ki-lô-mét): a ribbon or object laid along a ruler marked in
one unit (cm, dm, m or km), starting at 0.

Every figure returns (svg_text, width, height), like svgkit. The description names the object and the unit but never
the length; a `solved` picture adds it.
"""
from __future__ import annotations

from svgkit import BLUE, BLUE_D, GREEN_D, INK, PANEL, SUB, svg, text

UNITS = ("cm", "dm", "m", "km")
MAX_LENGTH = 10
STEP = 52
UNIT_SPACE = 48  # room right of the ruler for its unit


def measure(slug: str, length: int, unit: str, item: str, solved: bool = False) -> tuple[str, int, int]:
    """`item` (e.g. "băng giấy") of `length` units on a ruler marked 0–10 in `unit`."""
    if unit not in UNITS or not 1 <= length <= MAX_LENGTH:
        raise ValueError(f"measure takes 1–{MAX_LENGTH} of {UNITS}, got {length} {unit}")
    x0, ruler_y = 40, 110
    ruler_end = x0 + MAX_LENGTH * STEP + 16
    w = ruler_end + UNIT_SPACE
    h = ruler_y + 70
    body = [f'  <rect x="{x0 - 16}" y="{ruler_y}" width="{MAX_LENGTH * STEP + 32}" height="44" rx="6" fill="{PANEL}" '
            f'stroke="{INK}" stroke-width="2"/>\n',
            f'  <rect class="ribbon" x="{x0}" y="{ruler_y - 46}" width="{length * STEP}" height="30" rx="4" fill="{BLUE}" '
            f'stroke="{BLUE_D}" stroke-width="2"/>\n',
            text(x0 + length * STEP / 2, ruler_y - 56, item, 16, 700, SUB)]
    for i in range(MAX_LENGTH + 1):
        x = x0 + i * STEP
        body.append(f'  <line class="tick" x1="{x}" y1="{ruler_y}" x2="{x}" y2="{ruler_y + 16}" stroke="{INK}" stroke-width="2"/>\n')
        body.append(text(x, ruler_y + 36, str(i), 15, 700, INK))
    body.append(text(ruler_end + 10, ruler_y + 36, unit, 15, 800, SUB, anchor="start"))  # past the ruler, clear of "10"
    if solved:
        body.append(text(w / 2, h + 20, f"{item.capitalize()} dài {length} {unit}", 22, 800, GREEN_D))
        h += 36
    return svg(slug, w, h, "Đo độ dài", f"{item.capitalize()} đặt dọc theo thước chia theo {unit}, bắt đầu từ vạch 0.",
               "".join(body))
