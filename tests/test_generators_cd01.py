"""Generators for topic 1 (Bài 1–6): Ôn tập và bổ sung."""
from __future__ import annotations

import pytest

from generator_checks import LEVELS, SEEDS, check_pool, check_spec

import svgkit  # noqa: E402  (path set by generator_checks)

LESSONS = [f"g2-math-b{n:02d}" for n in range(1, 7)]


@pytest.mark.parametrize("lesson", LESSONS)
@pytest.mark.parametrize("level", LEVELS)
@pytest.mark.parametrize("seed", SEEDS)
def test_spec_is_well_formed(lesson: str, level: int, seed: int) -> None:
    check_spec(lesson, level, seed)


@pytest.mark.parametrize("lesson", LESSONS)
@pytest.mark.parametrize("level", LEVELS)
def test_pool_is_big_enough_and_level1_has_pictures(lesson: str, level: int) -> None:
    check_pool(lesson, level)


@pytest.mark.parametrize("seed", SEEDS)
def test_no_carry_lesson_never_needs_carrying(seed: int) -> None:
    import random
    import re
    from generators import GENERATORS
    for level in LEVELS:
        spec = GENERATORS["g2-math-b05"].make(random.Random(seed), level)
        for a, op, b in re.findall(r"(\d+) ([+−]) (\d+)", " ".join(spec["steps"])):
            a, b = int(a), int(b)
            if op == "+":
                assert a % 10 + b % 10 < 10, spec["steps"]
            else:
                assert a % 10 >= b % 10, spec["steps"]


def test_term_labels_figure_names_every_part() -> None:
    doc, w, h = svgkit.term_labels("t", 35, "+", 12)
    for word in ("Số hạng", "Tổng", "47"):
        assert word in doc
    doc, _, _ = svgkit.term_labels("t", 58, "-", 23)
    for word in ("Số bị trừ", "Số trừ", "Hiệu", "35"):
        assert word in doc
    with pytest.raises(ValueError):
        svgkit.term_labels("t", 5, "-", 9)
