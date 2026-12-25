"""Equal-group pictures for Toán 2, topic 8 (Phép nhân, phép chia): plates of fruit to multiply, and fruit to share.

Every figure returns (svg_text, width, height), like svgkit. Descriptions give the group size and the number of
groups (what the question states) but never the total or the share; a `solved` picture adds the sum.
"""
from __future__ import annotations

from svgkit import FRAME, GREEN_D, HI, INK, svg, text

MAX_GROUPS = 10
MAX_SIZE = 10
PLATE_W, PLATE_H = 120, 96
ITEM_R = 9


def _items(cx: float, cy: float, n: int) -> list[str]:
    """n round fruits in rows of up to 5, centred on (cx, cy)."""
    rows = [min(5, n - r * 5) for r in range((n + 4) // 5)]
    out = []
    for r, count in enumerate(rows):
        y = cy + (r - (len(rows) - 1) / 2) * 22
        for c in range(count):
            x = cx + (c - (count - 1) / 2) * 20
            out.append(f'  <circle class="item" cx="{x:.1f}" cy="{y:.1f}" r="{ITEM_R}" fill="{HI}" stroke="#9F1D21" stroke-width="1.5"/>\n')
    return out


def _plate(x: float, y: float) -> str:
    return (f'  <ellipse class="group" cx="{x + PLATE_W / 2}" cy="{y + PLATE_H / 2}" rx="{PLATE_W / 2 - 4}" ry="{PLATE_H / 2 - 4}" '
            f'fill="#fff" stroke="{FRAME}" stroke-width="3"/>\n')


def _layout(groups: int) -> tuple[int, int]:
    per_row = min(groups, 5)
    return per_row, (groups + per_row - 1) // per_row


def _plates(groups: int, fill: list[int]) -> tuple[list[str], int, int]:
    per_row, rows = _layout(groups)
    body = []
    for g in range(groups):
        x, y = 20 + (g % per_row) * (PLATE_W + 14), 20 + (g // per_row) * (PLATE_H + 14)
        body.append(_plate(x, y))
        body += _items(x + PLATE_W / 2, y + PLATE_H / 2, fill[g])
    return body, 40 + per_row * (PLATE_W + 14) - 14, 40 + rows * (PLATE_H + 14) - 14


def _check(size: int, groups: int) -> None:
    if not (1 <= size <= MAX_SIZE and 1 <= groups <= MAX_GROUPS):
        raise ValueError(f"equal groups need 1–{MAX_SIZE} items in 1–{MAX_GROUPS} groups, got {size} × {groups}")


def equal_groups(slug: str, size: int, groups: int, solved: bool = False) -> tuple[str, int, int]:
    """`groups` plates with `size` fruits each: size is taken groups times (size × groups)."""
    _check(size, groups)
    body, w, h = _plates(groups, [size] * groups)
    if solved:
        body.append(text(w / 2, h + 30, f"{size} × {groups} = {size * groups}", 24, 800, GREEN_D))
        h += 44
    return svg(slug, w, h, "Các nhóm bằng nhau", f"Có {groups} đĩa, mỗi đĩa có {size} quả.", "".join(body))


def share(slug: str, total: int, groups: int, solved: bool = False) -> tuple[str, int, int]:
    """`total` fruits to share equally among `groups` plates; the solved picture puts them on the plates."""
    if groups < 1 or total % groups:
        raise ValueError(f"{total} cannot be shared equally into {groups} groups")
    _check(total // groups, groups)
    if solved:
        body, w, h = _plates(groups, [total // groups] * groups)
        body.append(text(w / 2, h + 30, f"{total} : {groups} = {total // groups}", 24, 800, GREEN_D))
        return svg(slug, w, h + 44, "Chia đều", f"{total} quả chia đều vào {groups} đĩa.", "".join(body))
    plates, w, h = _plates(groups, [0] * groups)
    rows = (total + 9) // 10
    top = [f'  <rect x="20" y="16" width="{max(w, 240) - 40}" height="{rows * 24 + 16}" rx="10" fill="#fff" stroke="{INK}" stroke-width="2"/>\n']
    for i in range(total):
        x, y = 44 + (i % 10) * 22, 36 + (i // 10) * 24
        top.append(f'  <circle class="item" cx="{x}" cy="{y}" r="{ITEM_R}" fill="{HI}" stroke="#9F1D21" stroke-width="1.5"/>\n')
    shift = rows * 24 + 40
    body = top + [f'  <g transform="translate(0 {shift})">\n', *plates, '  </g>\n']
    return svg(slug, max(w, 240), h + shift, "Chia đều", f"{total} quả chia đều vào {groups} đĩa còn trống.", "".join(body))
