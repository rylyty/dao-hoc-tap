"""Pictures for semester 2, topics 8–13: equal groups, place-value blocks, number lines, solids, money and data."""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import svg_data as D  # noqa: E402
import svg_groups as G  # noqa: E402
import svg_money as M  # noqa: E402
import svg_place as P  # noqa: E402
import svg_solids as SO  # noqa: E402


def desc(doc: str) -> str:
    return re.search(r'<desc id="[^"]+">(.*?)</desc>', doc).group(1)


def parses(doc: str) -> None:
    ET.fromstring(doc)


# ── Equal groups and sharing ────────────────────────────────────────────────
def test_equal_groups_draws_each_group_and_hides_the_total() -> None:
    doc, w, h = G.equal_groups("g", 5, 3)
    parses(doc)
    assert doc.count('class="group"') == 3 and doc.count('class="item"') == 15
    assert "15" not in doc and w > 0 and h > 0
    solved, _, _ = G.equal_groups("g", 5, 3, solved=True)
    assert "5 × 3 = 15" in solved


def test_sharing_shows_the_items_and_empty_groups_until_solved() -> None:
    doc, _, _ = G.share("s", 10, 2)
    parses(doc)
    assert doc.count('class="item"') == 10 and doc.count('class="group"') == 2
    assert "10 : 2" not in doc and desc(doc).count("5") == 0
    solved, _, _ = G.share("s", 10, 2, solved=True)
    assert "10 : 2 = 5" in solved and solved.count('class="item"') == 10


@pytest.mark.parametrize("size, groups", [(0, 3), (3, 0), (11, 2), (2, 11)])
def test_groups_refuse_sizes_a_picture_cannot_show(size: int, groups: int) -> None:
    with pytest.raises(ValueError):
        G.equal_groups("g", size, groups)


def test_sharing_refuses_an_uneven_share() -> None:
    with pytest.raises(ValueError):
        G.share("s", 7, 2)


# ── Place value ─────────────────────────────────────────────────────────────
def test_blocks_count_hundreds_tens_and_ones_without_the_number() -> None:
    doc, _, _ = P.blocks("b", 3, 4, 5)
    parses(doc)
    assert (doc.count('class="hundred"'), doc.count('class="ten"'), doc.count('class="one"')) == (3, 4, 5)
    assert "345" not in doc
    assert "345" in P.blocks("b", 3, 4, 5, solved=True)[0]


def test_ten_hundred_squares_make_a_thousand() -> None:
    doc, _, _ = P.blocks("b", 10, 0, 0, solved=True)
    assert doc.count('class="hundred"') == 10 and "1000" in doc


@pytest.mark.parametrize("h, t, o", [(11, 0, 0), (0, 10, 0), (0, 0, 10), (0, 0, 0), (10, 1, 0)])
def test_blocks_refuse_impossible_counts(h: int, t: int, o: int) -> None:
    with pytest.raises(ValueError):
        P.blocks("b", h, t, o)


def test_number_line_leaves_one_mark_blank() -> None:
    doc, _, _ = P.number_line("n", 300, 100, 6, blank=2)
    parses(doc)
    assert doc.count('class="tick"') == 6 and doc.count('class="blank"') == 1
    assert ">500<" not in doc and ">300<" in doc and ">800<" in doc
    assert ">500<" in P.number_line("n", 300, 100, 6, blank=2, solved=True)[0]


def test_number_line_refuses_a_blank_off_the_line() -> None:
    with pytest.raises(ValueError):
        P.number_line("n", 10, 10, 5, blank=5)


# ── Solids ──────────────────────────────────────────────────────────────────
def test_solids_are_numbered_and_unnamed() -> None:
    doc, _, _ = SO.solids_row("k", ["cylinder", "sphere", "cube", "box"])
    parses(doc)
    assert doc.count('class="solid"') == 4 and "Hình 4" in doc
    for name in ("trụ", "cầu", "lập phương", "hộp chữ nhật"):
        assert name not in doc


def test_objects_are_drawn_by_name() -> None:
    doc, _, _ = SO.objects_row("o", ["lon nước", "quả bóng"])
    parses(doc)
    assert doc.count('class="object"') == 2 and "lon nước" in desc(doc)
    assert set(SO.OBJECTS.values()) == set(SO.SOLID_KINDS)


@pytest.mark.parametrize("bad", [["pyramid"], []])
def test_solids_refuse_unknown_kinds(bad: list[str]) -> None:
    with pytest.raises(ValueError):
        SO.solids_row("k", bad)


# ── Money ───────────────────────────────────────────────────────────────────
def test_notes_show_each_value_and_hide_the_total() -> None:
    doc, _, _ = M.notes("m", [500, 200, 200])
    parses(doc)
    assert doc.count('class="note"') == 3 and doc.count(">200 đồng<") == 2
    assert "900" not in doc
    assert "900 đồng" in M.notes("m", [500, 200, 200], solved=True)[0]


def test_notes_refuse_values_grade_2_does_not_use() -> None:
    with pytest.raises(ValueError):
        M.notes("m", [300])


# ── Data ────────────────────────────────────────────────────────────────────
def test_tally_marks_group_in_fives_without_numbers() -> None:
    doc, _, _ = D.tally("t", [("Táo", 7), ("Cam", 3)])
    parses(doc)
    assert doc.count('class="mark"') == 10 and doc.count('class="five"') == 1
    assert ">7<" not in doc and ">3<" not in doc


def test_pictograph_draws_one_icon_per_item() -> None:
    doc, _, _ = D.pictograph("p", [("Thỏ", 4), ("Gà", 6), ("Vịt", 2)])
    parses(doc)
    assert doc.count('class="icon"') == 12 and "Thỏ" in doc
    assert ">4<" not in doc


def test_scattered_shapes_are_laid_out_without_overlap() -> None:
    doc, _, _ = D.scattered("s", [("circle", 4), ("triangle", 3), ("square", 5)], seed=7)
    parses(doc)
    xs = [(float(a), float(b)) for a, b in re.findall(r'class="shape" data-x="([\d.]+)" data-y="([\d.]+)"', doc)]
    assert len(xs) == 12
    assert all(abs(a[0] - b[0]) >= 40 or abs(a[1] - b[1]) >= 40 for i, a in enumerate(xs) for b in xs[i + 1:])


def test_ball_bag_holds_the_given_balls() -> None:
    doc, _, _ = D.ball_bag("b", {"đỏ": 3, "xanh": 2})
    parses(doc)
    assert doc.count('class="ball"') == 5 and doc.count('data-colour="đỏ"') == 3


# ── Lengths on a ruler (topic 11) ───────────────────────────────────────────
import svg_length as L  # noqa: E402


def test_ruler_marks_every_unit_and_hides_the_length() -> None:
    doc, w, h = L.measure("r", 7, "dm", "băng giấy")
    parses(doc)
    assert doc.count('class="tick"') == 11  # 0 to 10, one past the ribbon at least
    assert 'class="ribbon"' in doc and "băng giấy" in desc(doc).lower() and "7" not in desc(doc)
    assert w > 0 and h > 0
    solved, _, _ = L.measure("r", 7, "dm", "băng giấy", solved=True)
    assert "7 dm" in solved


def test_ruler_ribbon_ends_at_the_length_mark() -> None:
    doc, _, _ = L.measure("r", 4, "cm", "bút chì")
    ticks = [float(x) for x in re.findall(r'class="tick" x1="([\d.]+)"', doc)]
    ribbon = re.search(r'class="ribbon" x="([\d.]+)" y="[\d.]+" width="([\d.]+)"', doc)
    assert float(ribbon.group(1)) == ticks[0] and float(ribbon.group(1)) + float(ribbon.group(2)) == ticks[4]


@pytest.mark.parametrize("length, unit", [(0, "dm"), (11, "dm"), (3, "mm")])
def test_ruler_refuses_lengths_and_units_it_cannot_draw(length: int, unit: str) -> None:
    with pytest.raises(ValueError):
        L.measure("r", length, unit, "băng giấy")


def test_ruler_unit_label_stands_clear_of_the_last_number() -> None:
    for unit in L.UNITS:
        doc, w, _ = L.measure("r", 3, unit, "băng giấy")
        ten = float(re.search(r'<text x="([\d.]+)"[^>]*>10</text>', doc).group(1))
        label = re.search(rf'<text x="([\d.]+)"[^>]*text-anchor="start"[^>]*>{unit}</text>', doc)
        assert label and float(label.group(1)) >= ten + 24, unit  # "10" is about 18 px wide at 15 px
        assert float(label.group(1)) + 12 * len(unit) <= w, unit
