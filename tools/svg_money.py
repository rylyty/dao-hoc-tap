"""Money pictures for Toán 2, topic 11 (Giới thiệu tiền Việt Nam): plain original note cards of 100, 200, 500 and
1000 đồng. They are deliberately not copies of real banknotes: a coloured card with its value and nothing else.

Every figure returns (svg_text, width, height), like svgkit. The description lists the notes but never the total;
a `solved` picture adds it.
"""
from __future__ import annotations

from svgkit import GREEN_D, INK, svg, text

NOTE_VALUES = (100, 200, 500, 1000)
NOTE_COLOURS = {100: "#D9C9A3", 200: "#E8B4A0", 500: "#A8D5C2", 1000: "#B9C6E8"}
NOTE_W, NOTE_H = 150, 76


def note(x: float, y: float, value: int) -> str:
    return (f'  <g class="note"><rect x="{x}" y="{y}" width="{NOTE_W}" height="{NOTE_H}" rx="8" fill="{NOTE_COLOURS[value]}" '
            f'stroke="{INK}" stroke-width="2"/>'
            f'<rect x="{x + 8}" y="{y + 8}" width="{NOTE_W - 16}" height="{NOTE_H - 16}" rx="5" fill="none" stroke="{INK}" '
            f'stroke-opacity=".35" stroke-dasharray="4 3"/></g>\n'
            + text(x + NOTE_W / 2, y + NOTE_H / 2 + 8, f"{value} đồng", 22, 800, INK))


def notes(slug: str, values: list[int], solved: bool = False) -> tuple[str, int, int]:
    """A row (or two) of notes; up to 8."""
    if not values or len(values) > 8 or any(v not in NOTE_VALUES for v in values):
        raise ValueError(f"notes must be 1–8 of {NOTE_VALUES}, got {values}")
    per_row = min(4, len(values))
    rows = (len(values) + per_row - 1) // per_row
    body = [note(20 + (i % per_row) * (NOTE_W + 12), 20 + (i // per_row) * (NOTE_H + 12), v) for i, v in enumerate(values)]
    w, h = 40 + per_row * (NOTE_W + 12) - 12, 40 + rows * (NOTE_H + 12) - 12
    if solved:
        body.append(text(w / 2, h + 28, f"{' + '.join(map(str, values))} = {sum(values)} đồng", 22, 800, GREEN_D))
        h += 42
    listing = ", ".join(f"{v} đồng" for v in values)
    return svg(slug, w, h, "Tiền Việt Nam", f"Các tờ tiền: {listing}.", "".join(body))
