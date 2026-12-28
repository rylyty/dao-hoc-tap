"""The big world (docs/superpowers/specs/2026-12-28-big-world-design.md): one app-level world.json of 15 areas."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import build_content_package as pkg  # noqa: E402
from build_world import build_world, write_world  # noqa: E402

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "world_terrain.json"
NAMES = ["Rừng xanh", "Đồi đá", "Hồ trong", "Hẻm núi đất đỏ", "Sa mạc", "Rừng rậm", "Đồi tuyết", "Đồng hoa",
         "Rừng thạch anh", "Sông thác", "Bãi san hô", "Đầm rêu", "Phế tích cẩm thạch", "Núi lửa", "Đỉnh pha lê"]
OLD = range(-16, 16)
HOME = range(-4, 4)
LIGHT = re.compile(r"^(flower_\w+|bush|mushroom)$")


@pytest.fixture(scope="module")
def topic_ids() -> list[str]:
    return [t["id"] for t in pkg.scope_topics()]


@pytest.fixture(scope="module")
def world(topic_ids: list[str]) -> dict:
    return build_world(topic_ids)


def cells(world: dict):
    b = world["bounds"]
    for row, (arow, hrow) in enumerate(zip(world["area_rows"], world["height_rows"])):
        for col, (a, h) in enumerate(zip(arow, hrow)):
            yield b["min_x"] + col, b["min_z"] + row, a, h


def area_of(world: dict) -> dict[tuple[int, int], int]:
    return {(x, z): int(a, 36) for x, z, a, _ in cells(world) if a != "."}


def height_of(world: dict) -> dict[tuple[int, int], str]:
    return {(x, z): h for x, z, _, h in cells(world)}


def scenery(world: dict) -> list[tuple[int, int, int, str]]:
    out = []
    for kind, keys in world["scenery"].items():
        for key in keys:
            x, y, z = map(int, key.split(","))
            out.append((x, y, z, kind))
    return out


def test_world_is_byte_identical_between_builds(world: dict, topic_ids: list[str]) -> None:
    assert json.dumps(world, sort_keys=True) == json.dumps(build_world(topic_ids), sort_keys=True)


def test_bounds_are_64_by_64_centred(world: dict) -> None:
    assert world["bounds"] == {"min_x": -32, "min_z": -32, "size_x": 64, "size_z": 64}
    for rows in (world["area_rows"], world["height_rows"]):
        assert len(rows) == 64 and all(len(r) == 64 for r in rows)


def test_every_maths_topic_has_exactly_one_area_and_ids_are_subject_slash_topic(world: dict, topic_ids: list[str]) -> None:
    assert [a["id"] for a in world["areas"]] == ["start"] + [f"math/{t}" for t in topic_ids]
    assert [a["name"] for a in world["areas"]] == NAMES
    assert world["areas"][0]["subject"] is None and world["areas"][0]["topic"] is None
    for area, topic in zip(world["areas"][1:], topic_ids):
        assert area["subject"] == "math" and area["topic"] == topic
    for area in world["areas"]:
        assert re.fullmatch(r"#[0-9A-F]{6}", area["ground"]) and re.fullmatch(r"#[0-9A-F]{6}", area["side"])


def test_every_cell_belongs_to_an_area_and_each_area_is_one_connected_region(world: dict) -> None:
    areas = area_of(world)
    assert len(areas) == 64 * 64
    for index in range(len(world["areas"])):
        mine = {c for c, a in areas.items() if a == index}
        assert mine, f"area {index} has no cells"
        start = next(iter(mine))
        seen, todo = {start}, [start]
        while todo:
            x, z = todo.pop()
            for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if n in mine and n not in seen:
                    seen.add(n)
                    todo.append(n)
        assert seen == mine, f"area {index} is split"


def test_each_topic_area_touches_an_area_that_opens_earlier(world: dict) -> None:
    areas = area_of(world)
    for index in range(1, len(world["areas"])):
        touches = {areas.get(n) for (x, z), a in areas.items() if a == index
                   for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1))}
        assert any(t is not None and t < index for t in touches), f"area {index} touches no earlier area"


def test_old_island_square_is_flat_dry_start_forest(world: dict) -> None:
    areas, heights = area_of(world), height_of(world)
    for x in OLD:
        for z in OLD:
            assert areas[(x, z)] == 0 and heights[(x, z)] == "0", (x, z)


def test_old_square_has_only_low_light_scenery_and_home_patch_is_empty(world: dict) -> None:
    for x, y, z, kind in scenery(world):
        if x in OLD and z in OLD:
            assert LIGHT.match(kind) and y == 0, (x, y, z, kind)
            assert not (x in HOME and z in HOME), (x, y, z, kind)


def test_start_forest_has_trees_outside_the_old_square(world: dict) -> None:
    areas = area_of(world)
    trunks = [(x, z) for x, _, z, kind in scenery(world)
              if kind == "trunk" and areas[(x, z)] == 0 and not (x in OLD and z in OLD)]
    assert len(trunks) >= 8


def test_every_area_has_three_flat_6x6_build_patches(world: dict) -> None:
    """Three non-overlapping 6×6 windows per area: one area, one height, dry, no scenery (any position)."""
    areas, heights = area_of(world), height_of(world)
    filled = {(x, z) for x, _, z, _ in scenery(world)}
    taken: dict[int, set[tuple[int, int]]] = {i: set() for i in range(len(world["areas"]))}
    found = dict.fromkeys(range(len(world["areas"])), 0)
    b = world["bounds"]
    for x0 in range(b["min_x"], b["min_x"] + b["size_x"] - 5):
        for z0 in range(b["min_z"], b["min_z"] + b["size_z"] - 5):
            window = {(x, z) for x in range(x0, x0 + 6) for z in range(z0, z0 + 6)}
            owners = {areas[c] for c in window}
            levels = {heights[c] for c in window}
            if len(owners) != 1 or len(levels) != 1 or levels == {"w"} or filled & window:
                continue
            owner = owners.pop()
            if not taken[owner] & window:
                taken[owner] |= window
                found[owner] += 1
    assert all(n >= 3 for n in found.values()), found


def test_scenery_never_floats_never_sinks_and_stays_out_of_water(world: dict) -> None:
    """Every cube is at or above the ground, joined through other cubes to one standing on the ground."""
    heights = height_of(world)
    cubes = {(x, y, z): kind for x, y, z, kind in scenery(world)}
    for (x, y, z), kind in cubes.items():
        assert (x, z) in heights, (x, y, z)
        h = heights[(x, z)]
        if h == "w":
            assert kind == "lilypad" and y == 0, (x, y, z, kind)
        else:
            assert kind != "lilypad" and y >= int(h), (x, y, z, kind)
    grounded = [c for c in cubes if heights[(c[0], c[2])] in ("w", str(c[1]))]
    seen, todo = set(grounded), list(grounded)
    while todo:
        x, y, z = todo.pop()
        for n in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
            if n in cubes and n not in seen:
                seen.add(n)
                todo.append(n)
    assert set(cubes) == seen, sorted(set(cubes) - seen)[:5]


def test_scenery_keys_are_unique_and_types_are_declared(world: dict) -> None:
    keys = [k for ks in world["scenery"].values() for k in ks]
    assert len(keys) == len(set(keys))
    declared = {t["id"] for t in world["scenery_types"]}
    assert set(world["scenery"]) <= declared
    assert all(re.fullmatch(r"#[0-9A-F]{6}", t["color"]) for t in world["scenery_types"])


def test_outer_edge_stays_open_for_future_areas(world: dict) -> None:
    b = world["bounds"]
    xs, zs = (b["min_x"], b["min_x"] + b["size_x"] - 1), (b["min_z"], b["min_z"] + b["size_z"] - 1)
    for (x, z), h in height_of(world).items():
        if x in xs or z in zs:
            assert h in "01", (x, z, h)


def test_world_file_stays_under_300_kb(world: dict) -> None:
    assert len(json.dumps(world, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) < 300_000


def test_terrain_matches_frozen_snapshot(world: dict) -> None:
    frozen = json.loads(FIXTURE.read_text(encoding="utf-8"))
    ids = [a["id"] for a in world["areas"]]
    now = {(x, z): (ids[int(a, 36)], h) for x, z, a, h in cells(world) if a != "."}
    fb = frozen["bounds"]
    for row, (arow, hrow) in enumerate(zip(frozen["area_rows"], frozen["height_rows"])):
        for col, (a, h) in enumerate(zip(arow, hrow)):
            cell = (fb["min_x"] + col, fb["min_z"] + row)
            assert now[cell] == (frozen["area_ids"][int(a, 36)], h), cell


def test_content_build_writes_world_json(tmp_path: Path, topic_ids: list[str]) -> None:
    path = tmp_path / "world.json"
    write_world(path, topic_ids)
    assert json.loads(path.read_text(encoding="utf-8")) == build_world(topic_ids)
