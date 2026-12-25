"""Pictures for semester 1, topics 4–7: clocks, calendars, flat shapes and rulers."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import svg_shapes as SH  # noqa: E402
import svg_time as T  # noqa: E402


def desc(doc: str) -> str:
    return re.search(r'<desc id="[^"]+">(.*?)</desc>', doc).group(1)


# ── Clock ───────────────────────────────────────────────────────────────────
def test_clock_hides_the_time_until_solved() -> None:
    doc, w, h = T.clock("c", 8, 30)
    assert doc.count('class="hand-hour"') == 1 and doc.count('class="hand-minute"') == 1
    assert "8 giờ 30" not in doc and "8:30" not in doc
    solved, _, _ = T.clock("c", 8, 30, solved=True)
    assert "8 giờ 30 phút" in solved


@pytest.mark.parametrize("minute, angle", [(0, 0), (15, 90), (30, 180), (45, 270)])
def test_minute_hand_points_at_the_minute(minute: int, angle: int) -> None:
    doc, _, _ = T.clock("c", 3, minute)
    assert f'class="hand-minute" transform="rotate({angle} ' in doc


def test_hour_hand_moves_between_numbers() -> None:
    doc, _, _ = T.clock("c", 3, 30)
    assert 'class="hand-hour" transform="rotate(105.0 ' in doc  # 3 h = 90°, half an hour more = +15°


@pytest.mark.parametrize("hour, minute", [(0, 0), (13, 0), (5, 10), (5, 60)])
def test_clock_refuses_times_a_grade_2_clock_does_not_show(hour: int, minute: int) -> None:
    with pytest.raises(ValueError):
        T.clock("c", hour, minute)


# ── Calendar ────────────────────────────────────────────────────────────────
def test_calendar_lays_out_the_real_month() -> None:
    doc, _, _ = T.calendar_month("k", 2026, 12)
    assert "Tháng 12 năm 2026" in doc
    for head in ("Thứ Hai", "Chủ nhật"):
        assert head in doc
    days = re.findall(r'class="day" data-day="(\d+)" data-col="(\d)"', doc)
    assert [int(d) for d, _ in days] == list(range(1, 32))
    assert days[0][1] == "1"  # 1/12/2026 is a Tuesday: column 1 counting Monday as 0


def test_calendar_can_ring_a_day() -> None:
    doc, _, _ = T.calendar_month("k", 2026, 2, ring=14)
    assert doc.count('class="ring"') == 1
    assert len(re.findall(r'class="day"', doc)) == 28


def test_calendar_refuses_a_bad_month() -> None:
    with pytest.raises(ValueError):
        T.calendar_month("k", 2026, 13)
    with pytest.raises(ValueError):
        T.calendar_month("k", 2026, 4, ring=31)


# ── Points, segments, lines ─────────────────────────────────────────────────
def test_points_and_segments() -> None:
    doc, _, _ = SH.points_segments("p", [("A", 60, 60), ("B", 200, 60), ("C", 130, 150)], [("A", "B"), ("B", "C")])
    assert doc.count('class="point"') == 3 and doc.count('class="segment"') == 2
    for label in "ABC":
        assert f">{label}<" in doc
    with pytest.raises(ValueError):
        SH.points_segments("p", [("A", 0, 0)], [("A", "Z")])


def test_line_kinds_numbers_each_drawing() -> None:
    doc, _, _ = SH.line_kinds("l", ["segment", "curve", "line"])
    assert doc.count('class="kind"') == 3
    assert "(1)" in doc and "(3)" in doc
    assert "đường cong" not in desc(doc)  # the picture asks which is which
    with pytest.raises(ValueError):
        SH.line_kinds("l", ["circle"])


def test_polyline_shows_each_length_but_not_the_total_until_solved() -> None:
    doc, _, _ = SH.polyline("g", [3, 4, 5])
    for s in ("3 cm", "4 cm", "5 cm"):
        assert s in doc
    assert "12 cm" not in doc
    solved, _, _ = SH.polyline("g", [3, 4, 5], solved=True)
    assert "12 cm" in solved
    with pytest.raises(ValueError):
        SH.polyline("g", [3])


# ── Shapes ──────────────────────────────────────────────────────────────────
def test_shapes_row_numbers_each_shape() -> None:
    doc, _, _ = SH.shapes_row("s", ["triangle", "quad-square", "circle", "quad-kite"])
    assert doc.count('class="shape"') == 4 and "Hình 4" in doc
    assert "tứ giác" not in desc(doc)
    with pytest.raises(ValueError):
        SH.shapes_row("s", ["star"])


@pytest.mark.parametrize("k", [1, 2, 3, 4])
def test_strips_draw_k_strips(k: int) -> None:
    doc, _, _ = SH.strips("r", k)
    assert doc.count('class="divider"') == k - 1


@pytest.mark.parametrize("m", [0, 1, 2, 3])
def test_fan_draws_m_inner_lines(m: int) -> None:
    doc, _, _ = SH.fan("f", m)
    assert doc.count('class="divider"') == m


def test_joined_pieces() -> None:
    doc, _, _ = SH.pieces("j", "triangle", 2)
    assert doc.count('class="piece"') == 2
    with pytest.raises(ValueError):
        SH.pieces("j", "hexagon", 2)


# ── Ruler ───────────────────────────────────────────────────────────────────
def test_ruler_hides_the_length_until_solved() -> None:
    doc, _, _ = SH.ruler("u", 2, 9)
    assert doc.count('class="tick-cm"') == 13  # 0 … 12
    assert "7 cm" not in doc
    solved, _, _ = SH.ruler("u", 2, 9, solved=True)
    assert "7 cm" in solved
    with pytest.raises(ValueError):
        SH.ruler("u", 5, 5)
    with pytest.raises(ValueError):
        SH.ruler("u", 3, 13)
