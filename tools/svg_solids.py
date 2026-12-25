"""Solid-shape pictures for Toán 2, topic 9 (Làm quen với hình khối): cylinders, spheres, cubes and boxes, drawn
plainly and numbered, and everyday objects shaped like them.

Every figure returns (svg_text, width, height), like svgkit. Shape pictures never name the solids (that is the
question); object pictures name the objects, which the question also names.
"""
from __future__ import annotations

from html import escape

from svgkit import BLUE, BLUE_D, GREEN, GREEN_D, HI, INK, SUB, svg, text

SOLID_KINDS = ("cylinder", "sphere", "cube", "box")
OBJECTS = {"lon nước": "cylinder", "hộp bút tròn": "cylinder", "quả bóng": "sphere", "quả cam": "sphere",
           "hộp quà": "cube", "khối rubik": "cube", "hộp sữa": "box", "quyển sách": "box"}
OBJECT_COLOURS = {"lon nước": (HI, "#9F1D21"), "hộp bút tròn": (BLUE, BLUE_D), "quả bóng": (BLUE, BLUE_D),
                  "quả cam": ("#F59E0B", "#B45309"), "hộp quà": ("#EC4899", "#9D174D"), "khối rubik": (GREEN, GREEN_D),
                  "hộp sữa": ("#FFFFFF", BLUE_D), "quyển sách": (GREEN, GREEN_D)}
SLOT = 150


def _solid(kind: str, cx: float, fill: str, edge: str) -> str:
    if kind == "cylinder":
        return (f'<path d="M{cx - 38} 50 v70 a38 12 0 0 0 76 0 v-70" fill="{fill}" stroke="{edge}" stroke-width="2.5"/>'
                f'<ellipse cx="{cx}" cy="50" rx="38" ry="12" fill="#fff" fill-opacity=".55" stroke="{edge}" stroke-width="2.5"/>')
    if kind == "sphere":
        return (f'<circle cx="{cx}" cy="85" r="45" fill="{fill}" stroke="{edge}" stroke-width="2.5"/>'
                f'<ellipse cx="{cx}" cy="85" rx="45" ry="13" fill="none" stroke="{edge}" stroke-dasharray="5 4" stroke-width="1.5"/>'
                f'<circle cx="{cx - 15}" cy="68" r="8" fill="#fff" fill-opacity=".6"/>')
    w, h = (64, 64) if kind == "cube" else (84, 52)
    x, y, d = cx - w / 2 - 8, 120 - h, 18
    return (f'<path d="M{x} {y} l{d} {-d} h{w} l{-d} {d} z" fill="#fff" fill-opacity=".55" stroke="{edge}" stroke-width="2.5"/>'
            f'<path d="M{x + w} {y} l{d} {-d} v{h} l{-d} {d} z" fill="{fill}" fill-opacity=".8" stroke="{edge}" stroke-width="2.5"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{edge}" stroke-width="2.5"/>')


def solids_row(slug: str, kinds: list[str]) -> tuple[str, int, int]:
    """Numbered solids ("Hình 1" …), without their names."""
    if not kinds or any(k not in SOLID_KINDS for k in kinds):
        raise ValueError(f"solids must be some of {SOLID_KINDS}, got {kinds}")
    body = []
    for i, kind in enumerate(kinds):
        cx = 20 + SLOT * i + SLOT / 2
        body.append(f'  <g class="solid">{_solid(kind, cx, BLUE if i % 2 else GREEN, BLUE_D if i % 2 else GREEN_D)}</g>\n')
        body.append(text(cx, 160, f"Hình {i + 1}", 18, 700, SUB))
    return svg(slug, 40 + SLOT * len(kinds), 180, "Các hình khối", f"{len(kinds)} hình khối được đánh số từ 1 đến {len(kinds)}.",
               "".join(body))


def objects_row(slug: str, names: list[str]) -> tuple[str, int, int]:
    """Everyday objects, each drawn as the solid it is shaped like, numbered and named."""
    if not names or any(n not in OBJECTS for n in names):
        raise ValueError(f"objects must be some of {sorted(OBJECTS)}, got {names}")
    body = []
    for i, name in enumerate(names):
        cx = 20 + SLOT * i + SLOT / 2
        fill, edge = OBJECT_COLOURS[name]
        body.append(f'  <g class="object">{_solid(OBJECTS[name], cx, fill, edge)}</g>\n')
        body.append(text(cx, 156, f"{i + 1}. {name}", 16, 700, INK))
    listing = ", ".join(f"{i + 1}. {escape(n)}" for i, n in enumerate(names))
    return svg(slug, 40 + SLOT * len(names), 176, "Đồ vật", f"Các đồ vật: {listing}.", "".join(body))
