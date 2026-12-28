"""Build the big world (app/public/content/world.json): 15 themed areas on a 64×64 map.

See docs/superpowers/specs/2026-12-28-big-world-design.md. The start forest covers the old island square
[-16, 16)² (flat, dry, light scenery only); the 14 topic areas are wedges around it in topic order, clockwise
from north, so each touches the one before it and the start forest. Deterministic: same input, same bytes.

Ground, water and area borders are frozen once shipped (tests/fixtures/world_terrain.json); only scenery may
change in later versions, because his saved blocks sit on this ground.

Usage: python tools/build_world.py
"""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

from content_common import ROOT, display_path
from world_themes import FLOWERS, LIGHT_KINDS, SCENERY_TYPES, START, TOPIC_THEMES, Theme

WORLD_PATH = ROOT / "app" / "public" / "content" / "world.json"
MIN, SIZE = -32, 64
START_HALF = 20          # the start forest is [-20, 20)²
OLD_HALF = 16            # the old island square [-16, 16)² stays flat, dry and lightly decorated
HOME_HALF = 4            # [-4, 4)² stays empty: where a fresh island's first blocks go
PATCHES_PER_AREA = 3
PATCH = 6
EDGE_DRY = 2             # no water this close to the world's edge, so later areas can join on
B36 = "0123456789abcdefghijklmnopqrstuvwxyz"

Cell = tuple[int, int]
Cube = tuple[int, int, int, str]   # dx, dy, dz, scenery type (dy from the ground under the anchor)


def area_index(x: int, z: int) -> int:
    """0 for the start forest, else 1–14 by angle around the centre, clockwise from north (−z)."""
    if -START_HALF <= x < START_HALF and -START_HALF <= z < START_HALF:
        return 0
    angle = math.atan2(x + 0.5, -(z + 0.5)) % (2 * math.pi)
    return 1 + min(len(TOPIC_THEMES) - 1, int(angle / (2 * math.pi) * len(TOPIC_THEMES)))


def in_old(x: int, z: int) -> bool:
    return -OLD_HALF <= x < OLD_HALF and -OLD_HALF <= z < OLD_HALF


def in_home(x: int, z: int) -> bool:
    return -HOME_HALF <= x < HOME_HALF and -HOME_HALF <= z < HOME_HALF


def near_edge(x: int, z: int, margin: int) -> bool:
    return min(x - MIN, MIN + SIZE - 1 - x, z - MIN, MIN + SIZE - 1 - z) < margin


def hill(theme: Theme, x: int, z: int, salt: int) -> int:
    """Terraced hills: smooth waves rounded to whole heights, so flat ground comes in patches."""
    wave = (math.sin((x + salt) / 4.3) + math.cos((z - salt) / 5.1) + math.sin((x + z + salt) / 7.7)) / 3
    return max(0, min(3, theme.base + round(theme.amp * (wave + 1) / 2)))


def terrain(themes: list[Theme], areas: dict[Cell, int]) -> dict[Cell, str]:
    heights: dict[Cell, str] = {}
    for (x, z), a in areas.items():
        h = 0 if in_old(x, z) else hill(themes[a], x, z, 7 * a)
        if near_edge(x, z, 1):
            h = min(h, 1)
        heights[(x, z)] = str(h)
    return heights


def planned_water(themes: list[Theme], areas: dict[Cell, int]) -> frozenset[Cell]:
    """Where the lakes and rivers would like to be."""
    return frozenset(c for a, theme in enumerate(themes) if theme.water for c in water_cells(theme.water, a, areas))


def water_cells(kind: str, a: int, areas: dict[Cell, int]) -> list[Cell]:
    mine = sorted(c for c, i in areas.items() if i == a and not near_edge(*c, EDGE_DRY + 1))
    mid = (2 * math.pi) * (a - 0.5) / len(TOPIC_THEMES)          # the wedge's middle direction
    ux, uz = math.sin(mid), -math.cos(mid)
    if kind == "lake":
        cx, cz = 30 * ux, 30 * uz
        rx, rz = 5.5, 4.5
        return [(x, z) for x, z in mine if ((x + 0.5 - cx) / rx) ** 2 + ((z + 0.5 - cz) / rz) ** 2 <= 1]
    # river: a strip along the wedge's middle line from the start forest's edge outward
    out = []
    for x, z in mine:
        px, pz = x + 0.5, z + 0.5
        along = px * ux + pz * uz
        across = abs(px * uz - pz * ux)
        if along >= START_HALF + 1 and across <= 1.2:
            out.append((x, z))
    return out


def flat_patches(a: int, areas: dict[Cell, int], heights: dict[Cell, str], avoid: frozenset[Cell] = frozenset()) -> list[set[Cell]]:
    """Pick PATCHES_PER_AREA separate 6×6 windows in the area, flatten each to its lowest height, keep them empty."""
    if a == 0:
        home = {(x, z) for x in range(-HOME_HALF, HOME_HALF) for z in range(-HOME_HALF, HOME_HALF)}
        corners = [(-14, -14), (8, -14), (-14, 8)]
        return [home] + [{(x, z) for x in range(cx, cx + PATCH) for z in range(cz, cz + PATCH)} for cx, cz in corners]
    mine = {c for c, i in areas.items() if i == a}
    candidates = []
    for x0, z0 in sorted(mine):
        window = frozenset((x, z) for x in range(x0, x0 + PATCH) for z in range(z0, z0 + PATCH))
        if window <= mine and not any(heights[c] == "w" for c in window):
            levels = [int(heights[c]) for c in window]
            candidates.append((len(window & avoid), sum(levels) - min(levels) * len(levels), abs(x0) + abs(z0), (x0, z0),
                               window))
    candidates.sort(key=lambda c: c[:4])
    chosen = pick_apart([c[4] for c in candidates], PATCHES_PER_AREA)
    if chosen is None:
        raise ValueError(f"area {a}: fewer than {PATCHES_PER_AREA} flat build patches fit")
    for window in chosen:
        low = min(int(heights[c]) for c in window)
        for c in window:
            heights[c] = str(low)
    return [set(w) for w in chosen]


def pick_apart(windows: list[frozenset[Cell]], n: int) -> list[frozenset[Cell]] | None:
    """The first n windows (in the given order of preference) that do not overlap, found by depth-first search."""
    def search(start: int, picked: list[frozenset[Cell]], used: frozenset[Cell]) -> list[frozenset[Cell]] | None:
        if len(picked) == n:
            return picked
        for i in range(start, len(windows)):
            if not windows[i] & used:
                found = search(i + 1, picked + [windows[i]], used | windows[i])
                if found:
                    return found
        return None
    return search(0, [], frozenset())


def column(kind: str, height: int) -> list[Cube]:
    return [(0, dy, 0, kind) for dy in range(height)]


def plus(dy: int, kind: str) -> list[Cube]:
    return [(0, dy, 0, kind), (1, dy, 0, kind), (-1, dy, 0, kind), (0, dy, 1, kind), (0, dy, -1, kind)]


def square(dy: int, kind: str) -> list[Cube]:
    return [(dx, dy, dz, kind) for dx in (-1, 0, 1) for dz in (-1, 0, 1)]


def shape(kind: str, rng: random.Random) -> list[Cube]:
    """The cubes of one scenery structure, anchored on the ground cell (0, 0)."""
    if kind == "tree":
        return column("trunk", 3) + square(3, "leaves") + [(0, 4, 0, "leaves")]
    if kind == "jungle":
        return column("trunk", 4) + square(4, "jungle_leaves") + plus(5, "jungle_leaves")
    if kind == "palm":
        return column("trunk", 4) + plus(4, "palm_leaves")
    if kind in ("pine", "snowpine"):
        top = [(0, 4, 0, "snow")] if kind == "snowpine" else []
        return column("trunk", 1) + plus(1, "pine") + plus(2, "pine") + [(0, 3, 0, "pine")] + top
    singles = {"flower": rng.choice(FLOWERS), "bush": "bush", "mushroom": "mushroom", "rock": "rock",
               "deadbush": "deadbush", "shell": "shell", "snowpile": "snow", "ice": "ice", "ember": "ember",
               "lilypad": "lilypad"}
    if kind in singles:
        return [(0, 0, 0, singles[kind])]
    columns = {"boulder": ("rock", 2, 2), "cactus": ("cactus", 2, 3), "pillar": ("clay", 2, 3), "reed": ("reed", 2, 2),
               "snowman": ("snow", 2, 2), "coral": (rng.choice(("coral_pink", "coral_orange")), 1, 2),
               "amethyst": ("crystal_purple", 1, 3), "teal": ("crystal_teal", 1, 3), "column": ("marble", 3, 4),
               "basalt": ("basalt", 1, 2)}
    cube, low, high = columns[kind]
    return column(cube, rng.randint(low, high))


def place_scenery(a: int, theme: Theme, areas: dict[Cell, int], heights: dict[Cell, str],
                  reserved: set[Cell], used: set[Cell], cubes: dict[str, str], rng: random.Random) -> None:
    mine = sorted(c for c, i in areas.items() if i == a)
    for kind, tries in theme.recipe:
        for _ in range(tries):
            for _attempt in range(30):
                x, z = rng.choice(mine)
                if try_place(kind, (x, z), a, areas, heights, reserved, used, cubes, rng):
                    break


def try_place(kind: str, at: Cell, a: int, areas: dict[Cell, int], heights: dict[Cell, str],
              reserved: set[Cell], used: set[Cell], cubes: dict[str, str], rng: random.Random) -> bool:
    x, z = at
    parts = shape(kind, rng)
    foot = {(x + dx, z + dz) for dx, _, dz, _ in parts}
    on_water = kind == "lilypad"
    if heights[at] == "w" and not on_water or heights[at] != "w" and on_water:
        return False
    if any(areas.get(c) != a or c in reserved or c in used for c in foot):
        return False
    if any(heights[c] == "w" for c in foot) and not on_water:
        return False
    if any(in_old(*c) for c in foot) and (kind not in LIGHT_KINDS or len(parts) != 1):
        return False
    if any(in_home(*c) for c in foot):
        return False
    base = 0 if on_water else int(heights[at])
    placed = [(x + dx, base + dy, z + dz, t) for dx, dy, dz, t in parts]
    if any(heights[(px, pz)] != "w" and py < int(heights[(px, pz)]) for px, py, pz, _ in placed):
        return False
    used |= foot
    for px, py, pz, t in placed:
        cubes[f"{px},{py},{pz}"] = t
    return True


def shaped_ground(themes: list[Theme], areas: dict[Cell, int]) -> tuple[dict[Cell, str], set[Cell]]:
    """Hills; then build patches, kept away from the planned water; then the water, except on a patch."""
    heights = terrain(themes, areas)
    water = planned_water(themes, areas)
    reserved: set[Cell] = set()
    for a in range(len(themes)):
        for window in flat_patches(a, areas, heights, water):
            reserved |= window
    for cell in sorted(water - reserved):
        heights[cell] = "w"
    return heights, reserved


def build_world(topic_ids: list[str]) -> dict:
    if len(topic_ids) != len(TOPIC_THEMES):
        raise ValueError(f"{len(topic_ids)} topics but {len(TOPIC_THEMES)} topic themes")
    themes = [START, *TOPIC_THEMES]
    areas = {(x, z): area_index(x, z) for x in range(MIN, MIN + SIZE) for z in range(MIN, MIN + SIZE)}
    heights, reserved = shaped_ground(themes, areas)
    cubes: dict[str, str] = {}
    used: set[Cell] = set()
    for a, theme in enumerate(themes):
        place_scenery(a, theme, areas, heights, reserved, used, cubes, random.Random(f"world-area-{a}"))
    rows = range(MIN, MIN + SIZE)
    area_list = [{"id": "start", "subject": None, "topic": None, "name": START.name,
                  "ground": START.ground, "side": START.side}]
    area_list += [{"id": f"math/{t}", "subject": "math", "topic": t, "name": th.name, "ground": th.ground, "side": th.side}
                  for t, th in zip(topic_ids, TOPIC_THEMES)]
    by_type: dict[str, list[str]] = {}
    for key in sorted(cubes, key=lambda k: tuple(map(int, k.split(",")))):
        by_type.setdefault(cubes[key], []).append(key)
    return {
        "schema_version": 1,
        "bounds": {"min_x": MIN, "min_z": MIN, "size_x": SIZE, "size_z": SIZE},
        "areas": area_list,
        "area_rows": ["".join(B36[areas[(x, z)]] for x in rows) for z in rows],
        "height_rows": ["".join(heights[(x, z)] for x in rows) for z in rows],
        "scenery_types": [{"id": i, "color": c} for i, c in SCENERY_TYPES],
        "scenery": {t: by_type[t] for t, _ in SCENERY_TYPES if t in by_type},
    }


def write_world(path: Path, topic_ids: list[str]) -> dict:
    world = build_world(topic_ids)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(world, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    return world


def main() -> int:
    from build_content_package import scope_topics
    world = write_world(WORLD_PATH, [t["id"] for t in scope_topics()])
    cubes = sum(len(v) for v in world["scenery"].values())
    sys.stdout.write(f"wrote {display_path(WORLD_PATH)} - {len(world['areas'])} areas, {cubes} scenery cubes, "
                     f"{WORLD_PATH.stat().st_size // 1024} KB\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
