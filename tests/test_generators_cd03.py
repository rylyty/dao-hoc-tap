"""Generators for topic 3 (Bài 15–18): Làm quen với khối lượng, dung tích."""
from __future__ import annotations

import pytest

from generator_checks import LEVELS, SEEDS, check_pool, check_spec

import build_content_package as pkg  # noqa: E402  (path set by generator_checks)
import svgkit  # noqa: E402
from generators import GENERATORS  # noqa: E402

LESSONS = [f"g2-math-b{n:02d}" for n in range(15, 19)]


@pytest.mark.parametrize("lesson", LESSONS)
@pytest.mark.parametrize("level", LEVELS)
@pytest.mark.parametrize("seed", SEEDS)
def test_spec_is_well_formed(lesson: str, level: int, seed: int) -> None:
    spec = check_spec(lesson, level, seed)
    assert any(unit in spec["prompt"] for unit in ("kg", "ki-lô-gam", " l", "lít")), spec["prompt"]


@pytest.mark.parametrize("lesson", LESSONS)
@pytest.mark.parametrize("level", LEVELS)
def test_pool_is_big_enough_and_level1_has_pictures(lesson: str, level: int) -> None:
    check_pool(lesson, level)


def test_every_lesson_in_scope_has_a_generator() -> None:
    scope = [les["id"] for t in pkg.scope_topics() for les in t["lessons"]]
    assert len(scope) == 18
    assert [les for les in scope if les not in GENERATORS] == []


def test_scale_figure_shows_each_weight_and_the_total() -> None:
    doc, _, _ = svgkit.scale("s", "Quả bí", [5, 2, 1])
    for word in ("Quả bí", "5 kg", "2 kg", "1 kg"):
        assert word in doc
    assert "8 kg" in doc
    with pytest.raises(ValueError):
        svgkit.scale("s", "Quả bí", [])
    with pytest.raises(ValueError):
        svgkit.scale("s", "Quả bí", [3])


def test_bottles_figure_shows_one_bottle_per_litre() -> None:
    doc, _, _ = svgkit.bottles("b", "Can nước", 7)
    assert doc.count('class="bottle"') == 7 and "7 l" in doc
    with pytest.raises(ValueError):
        svgkit.bottles("b", "Can nước", 0)
    with pytest.raises(ValueError):
        svgkit.bottles("b", "Can nước", 11)
