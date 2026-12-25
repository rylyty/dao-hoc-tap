"""Generators for semester 2, topics 8–14 (Bài 37–75)."""
from __future__ import annotations

import random
import re

import pytest

from generator_checks import LEVELS, SEEDS, check_pool, check_spec

from generators import GENERATORS  # noqa: E402  (path set by generator_checks)

TOPIC8 = [f"g2-math-b{n}" for n in range(37, 46)]
TOPIC9 = ["g2-math-b46", "g2-math-b47"]
SEM2 = TOPIC8 + TOPIC9
TYPEABLE = re.compile(r"^(\d{1,3}|[<>=])$")


def max_number(lesson: str) -> int:
    """Numbers stay within 100 up to Bài 47 and within 1000 from Bài 48 (numbers to 1000)."""
    return 100 if int(lesson[-2:]) <= 47 else 1000


def specs(lesson: str, level: int, n: int = 40) -> list[dict]:
    return [GENERATORS[lesson].make(random.Random(seed), level) for seed in range(n)]


@pytest.mark.parametrize("lesson", SEM2)
@pytest.mark.parametrize("level", LEVELS)
@pytest.mark.parametrize("seed", SEEDS)
def test_spec_is_well_formed_and_typeable(lesson: str, level: int, seed: int) -> None:
    spec = check_spec(lesson, level, seed, max_number(lesson))
    if spec["type"] == "gapfill":
        assert all(TYPEABLE.match(a) for a in spec["answer"]), spec["answer"]
    else:
        assert spec["type"] == "multiple_choice" and len(set(spec["choices"])) == len(spec["choices"]) >= 2


@pytest.mark.parametrize("lesson", SEM2)
@pytest.mark.parametrize("level", LEVELS)
def test_pool_is_big_enough_and_level1_has_prompt_pictures(lesson: str, level: int) -> None:
    pool = check_pool(lesson, level)
    if level == 1:
        assert all(q["prompt"]["images"] for q in pool), lesson


# ── Topic 8: products and quotients are right, and stay in the lesson's table ─
TABLE = {"g2-math-b39": 2, "g2-math-b40": 5, "g2-math-b43": 2, "g2-math-b44": 5}


@pytest.mark.parametrize("lesson", TOPIC8)
@pytest.mark.parametrize("level", LEVELS)
def test_topic8_facts_are_right_and_in_the_table(lesson: str, level: int) -> None:
    for spec in specs(lesson, level):
        assert spec["facts"], spec
        for a, op, b, r in spec["facts"]:
            assert (a * b == r) if op == "×" else (b * r == a and a % b == 0), spec["facts"]
            assert 0 < r <= 50 and 0 < a <= 50 and 0 < b <= 10
            if lesson in TABLE:
                # tables of 2 and 5: the table number is the first factor, or the divisor
                assert (a if op == "×" else b) == TABLE[lesson], (lesson, spec["facts"])


def test_topic8_writes_products_the_textbook_way() -> None:
    """2 × 3 is "2 được lấy 3 lần" = 2 + 2 + 2, never 3 + 3."""
    for lesson in ("g2-math-b37", "g2-math-b39", "g2-math-b40"):
        for spec in specs(lesson, 2, 60):
            for a, op, b, r in spec["facts"]:
                for m in re.finditer(r"(\d+)( \+ \1)+ = (\d+) × (\d+)|(\d+) × (\d+) = (\d+)( \+ \5)+", " ".join([spec["prompt"], *spec["steps"]])):
                    if m.group(1):
                        assert m.group(3) == m.group(1) and int(m.group(4)) == m.group(0).count("+") + 1, m.group(0)
                    else:
                        assert m.group(7) == m.group(5) and int(m.group(6)) == m.group(0).count("+") + 1, m.group(0)


# ── Topic 9: the answer matches the solids drawn ────────────────────────────
@pytest.mark.parametrize("lesson", TOPIC9)
@pytest.mark.parametrize("level", LEVELS)
def test_topic9_answers_match_the_picture(lesson: str, level: int) -> None:
    import svg_solids as SO
    for spec in specs(lesson, level, 60):
        kinds, ask = spec["solids"], spec["ask"]
        assert all(k in SO.SOLID_KINDS for k in kinds) and ask in SO.SOLID_KINDS
        if spec["type"] == "gapfill":
            assert spec["answer"] == [str(kinds.count(ask))], spec
            continue
        right = spec["choices"][spec["answer"]]
        if right.startswith("Hình "):
            assert kinds[int(right.split()[1]) - 1] == ask
            assert sum(kinds[int(c.split()[1]) - 1] == ask for c in spec["choices"]) == 1, spec
        elif right in SO.OBJECTS:
            assert SO.OBJECTS[right] == ask and sum(SO.OBJECTS[c] == ask for c in spec["choices"]) == 1, spec
        else:
            assert right == SOLID_NAMES[ask], spec


SOLID_NAMES = {"cylinder": "khối trụ", "sphere": "khối cầu", "cube": "khối lập phương", "box": "khối hộp chữ nhật"}
