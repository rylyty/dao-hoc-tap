"""Generators for semester 1, topics 4–7 (Bài 19–36)."""
from __future__ import annotations

import itertools
import random
import re

import pytest

from generator_checks import LEVELS, SEEDS, check_pool, check_spec

from generators import GENERATORS  # noqa: E402  (path set by generator_checks)

TOPIC4 = [f"g2-math-b{n}" for n in range(19, 25)]
TOPIC5 = [f"g2-math-b{n}" for n in range(25, 29)]
TOPIC6 = [f"g2-math-b{n}" for n in range(29, 33)]
TOPIC7 = [f"g2-math-b{n}" for n in range(33, 37)]
SEM1 = TOPIC4 + TOPIC5 + TOPIC6 + TOPIC7
TYPEABLE = re.compile(r"^(\d{1,3}|[<>=])$")


def specs(lesson: str, level: int, n: int = 40) -> list[dict]:
    return [GENERATORS[lesson].make(random.Random(seed), level) for seed in range(n)]


@pytest.mark.parametrize("lesson", SEM1)
@pytest.mark.parametrize("level", LEVELS)
@pytest.mark.parametrize("seed", SEEDS)
def test_spec_is_well_formed_and_typeable(lesson: str, level: int, seed: int) -> None:
    spec = check_spec(lesson, level, seed)
    if spec["type"] == "gapfill":
        assert all(TYPEABLE.match(a) for a in spec["answer"]), spec["answer"]
    else:
        assert spec["type"] == "multiple_choice" and len(set(spec["choices"])) == len(spec["choices"]) >= 2


@pytest.mark.parametrize("lesson", SEM1)
@pytest.mark.parametrize("level", LEVELS)
def test_pool_is_big_enough_and_level1_has_prompt_pictures(lesson: str, level: int) -> None:
    pool = check_pool(lesson, level)
    if level == 1:
        assert all(q["prompt"]["images"] for q in pool), lesson


# ── Topic 4: carrying and borrowing really happen ───────────────────────────
def carries(a: int, op: str, b: int) -> bool:
    return (a % 10 + b % 10 >= 10) if op == "+" else (a % 10 < b % 10)


@pytest.mark.parametrize("lesson, op, one_digit", [("g2-math-b19", "+", True), ("g2-math-b20", "+", False),
                                                   ("g2-math-b22", "-", True), ("g2-math-b23", "-", False)])
@pytest.mark.parametrize("level", (1, 2))
def test_topic4_facts_carry_or_borrow(lesson: str, op: str, one_digit: bool, level: int) -> None:
    for spec in specs(lesson, level):
        for a, o, b in spec["facts"]:
            assert o == op and carries(a, o, b), (a, o, b)
            assert (b < 10) == one_digit and a >= 10
            assert 0 <= (a + b if o == "+" else a - b) <= 100


@pytest.mark.parametrize("lesson", TOPIC4)
def test_topic4_level1_column_picture_hides_the_result(lesson: str) -> None:
    for spec in specs(lesson, 1, 10):
        doc, _, _ = spec["prompt_fig"]("x")
        assert "stroke-dasharray" in doc  # the blank result box


# ── Topic 6: times and calendars are real ───────────────────────────────────
def test_b30_weekday_answers_match_the_real_calendar() -> None:
    import calendar
    days = ("Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật")
    checked = 0
    for level in LEVELS:
        for spec in specs("g2-math-b30", level, 60):
            ask = spec.get("weekday_of")
            if ask:
                year, month, day = ask
                assert spec["choices"][spec["answer"]] == days[calendar.weekday(year, month, day)]
                checked += 1
    assert checked >= 10


def test_b29_clock_answers_match_the_hands() -> None:
    for spec in specs("g2-math-b29", 1, 40):
        hour, minute = spec["time"]
        if spec["type"] == "gapfill":
            assert spec["answer"][0] == str(hour)
            if len(spec["answer"]) == 2:
                assert spec["answer"][1] == str(minute)
        else:
            assert spec["choices"][spec["answer"]].startswith(f"{hour} giờ")


# ── Topic 7: review lessons draw from what they review ──────────────────────
@pytest.mark.parametrize("lesson, sources", [("g2-math-b33", {"b07", "b08", "b09", "b10", "b11", "b12", "b13", "b14",
                                                               "b19", "b20", "b21", "b22", "b23", "b24"}),
                                             ("g2-math-b34", {"b25", "b26", "b27", "b28"}),
                                             ("g2-math-b35", {"b15", "b16", "b17", "b18", "b29", "b30", "b31", "b32"})])
def test_review_lessons_draw_only_from_reviewed_lessons(lesson: str, sources: set[str]) -> None:
    seen = {spec["from"] for level in LEVELS for spec in specs(lesson, level, 60)}
    assert seen <= sources and len(seen) >= 3, seen


# ── Package scope ───────────────────────────────────────────────────────────
def test_app_scope_is_all_of_semester_1_with_generators() -> None:
    import build_content_package as pkg
    scope = [les["id"] for t in pkg.scope_topics() for les in t["lessons"]]
    assert scope == [f"g2-math-b{n:02d}" for n in range(1, 37)]
    assert [les for les in scope if les not in GENERATORS] == []


# ── Final-review fixes ──────────────────────────────────────────────────────
def test_counted_segments_never_join_into_one_straight_line() -> None:
    """Two drawn segments that share an end and point the same way look like one longer line, whose
    textbook count is 3 (AB, BC, AC); the generator must not draw them, so its count of 2 stays right."""
    import ast

    from generators import cd05
    for seed in range(600):
        spec = cd05.count_segments(random.Random(seed))
        pts, chosen = ast.literal_eval(spec["variant"])
        for (i, j), (k, l) in itertools.combinations(chosen, 2):
            shared = {i, j} & {k, l}
            if shared:
                (s,) = shared
                a, b = ({i, j} - shared).pop(), ({k, l} - shared).pop()
                assert cd05.cross(pts[s], pts[a], pts[b]) != 0, (seed, spec["variant"])


def test_day_parts_follow_the_textbook() -> None:
    """Toán 2 Bài 29: 13–18 giờ is chiều, 19–21 giờ is tối, 22–24 giờ is đêm (SGK p. 114–116)."""
    from generators import cd06
    expected = {h: "chiều" if h <= 18 else "tối" if h <= 21 else "đêm" for h in range(13, 25)}
    assert {h: cd06.part_of_day(h) for h in range(13, 25)} == expected
    for seed in range(400):
        rng = random.Random(seed)
        for spec in (cd06.day_parts(rng), cd06.afternoon_clock(rng), cd06.who_earlier(rng)):
            text = " ".join([spec["prompt"], *spec["steps"]])
            for n, part in re.findall(r"(\d+) giờ (chiều|tối|đêm)", text):
                assert expected[int(n) + 12] == part, (seed, text)
            if "time" in spec and (m := re.search(r"Buổi (chiều|tối|đêm)", spec["prompt"])):
                assert expected[spec["time"][0] + 12] == m.group(1), (seed, spec["prompt"])


def test_column_steps_write_nothing_for_a_zero_tens_digit() -> None:
    """53 − 45 = 8: the tens column gives 0, and the textbook writes nothing there (not "08")."""
    from generators.cd04 import column_steps
    for a in range(10, 100):
        for b in range(1, a):
            if a % 10 < b % 10:
                text = " ".join(column_steps((a, "-", b)))
                assert "viết 0" not in text, (a, b, text)
                assert ("không viết" in text) == (a - b < 10), (a, b, text)
