"""Shared checks for lesson generators, used by the per-topic generator tests."""
from __future__ import annotations

import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import build_content_package as pkg  # noqa: E402
import validate_content as vc  # noqa: E402
from content_common import DATA, load_json  # noqa: E402
from generators import GENERATORS  # noqa: E402

SEEDS = range(30)
LEVELS = (1, 2, 3)


def lesson_skills() -> dict[str, set[str]]:
    topic = load_json(DATA / "grade2" / "math" / "topic.json")
    return {les["id"]: set(les["skills"]) for t in topic["topics"] for les in t["lessons"]}


def numbers_in(spec: dict) -> list[int]:
    text = " ".join([spec["prompt"], *map(str, spec.get("choices", [])),
                     *(spec["answer"] if isinstance(spec["answer"], list) else []), *spec["steps"]])
    return [int(n) for n in re.findall(r"\d+", text)]


def check_spec(lesson: str, level: int, seed: int, max_number: int = 100) -> dict:
    """Generate one spec and assert it is well formed. Returns the spec for extra checks."""
    spec = GENERATORS[lesson].make(random.Random(seed), level)
    q = {"id": f"{lesson}-{level}-{seed}", "type": spec["type"], "answer": spec["answer"],
         "prompt": {"text": spec["prompt"]}}
    if "choices" in spec:
        q["choices"] = spec["choices"]
    errors: list[str] = []
    vc.check_answer(q, errors)
    assert errors == [], errors
    assert spec["skills"] and set(spec["skills"]) <= lesson_skills()[lesson], spec["skills"]
    assert spec["steps"] and all(isinstance(s, str) and s for s in spec["steps"])
    assert max(numbers_in(spec), default=0) <= max_number, spec
    return spec


def check_pool(lesson: str, level: int) -> list[dict]:
    """A full-size pool reaches the minimum number of distinct questions; level 1 always has a picture."""
    pool = pkg.build_pool(GENERATORS[lesson], level, pkg.POOL_SIZE, {})
    assert len(pool) >= pkg.MIN_POOL, f"{lesson} L{level}: {len(pool)} distinct"
    assert all(q["difficulty"] == level for q in pool)
    if level == 1:
        assert all(q["prompt"]["images"] or q["solution"]["images"] for q in pool)
    return pool
