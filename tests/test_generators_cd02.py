"""Generators for topic 2 (Bài 7–14): Phép cộng, phép trừ trong phạm vi 20."""
from __future__ import annotations

import random
import re

import pytest

from generator_checks import LEVELS, SEEDS, check_pool, check_spec

LESSONS = [f"g2-math-b{n:02d}" for n in range(7, 15)]
ADD_CROSSING = ["g2-math-b07", "g2-math-b08"]
SUB_CROSSING = ["g2-math-b11", "g2-math-b12"]


@pytest.mark.parametrize("lesson", LESSONS)
@pytest.mark.parametrize("level", LEVELS)
@pytest.mark.parametrize("seed", SEEDS)
def test_spec_is_well_formed_and_within_20(lesson: str, level: int, seed: int) -> None:
    check_spec(lesson, level, seed, max_number=20)


@pytest.mark.parametrize("lesson", LESSONS)
@pytest.mark.parametrize("level", LEVELS)
def test_pool_is_big_enough_and_level1_has_pictures(lesson: str, level: int) -> None:
    check_pool(lesson, level)


@pytest.mark.parametrize("lesson", ADD_CROSSING)
@pytest.mark.parametrize("seed", SEEDS)
def test_additions_cross_ten(lesson: str, seed: int) -> None:
    from generators import GENERATORS
    for level in LEVELS:
        spec = GENERATORS[lesson].make(random.Random(seed), level)
        for a, b in re.findall(r"\b(\d) \+ (\d)\b", spec["prompt"] + " " + " ".join(spec.get("choices", []))):
            assert int(a) + int(b) > 10, spec["prompt"]


@pytest.mark.parametrize("lesson", SUB_CROSSING)
@pytest.mark.parametrize("seed", SEEDS)
def test_subtractions_cross_ten(lesson: str, seed: int) -> None:
    from generators import GENERATORS
    for level in LEVELS:
        spec = GENERATORS[lesson].make(random.Random(seed), level)
        for a, b in re.findall(r"\b(1\d) − (\d)\b", spec["prompt"] + " " + " ".join(spec.get("choices", []))):
            assert int(a) - int(b) < 10, spec["prompt"]
