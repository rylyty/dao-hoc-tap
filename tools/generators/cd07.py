"""Generators for Toán 2, topic 7: Ôn tập học kì 1 (Bài 33–36).

A review lesson asks questions of the lessons it reviews, at the same level, keeping only those whose skills all
belong to the review lesson (Bài 34 reviews flat shapes but not folding, so Bài 27's folding questions are left
out). Its version is the sum of its sources' versions, so it changes whenever one of them does. A spec's `from`
records the source lesson, for the tests; the package ignores it.
"""
from __future__ import annotations

import random

from content_common import DATA, load_json
from generators import GENERATORS, LevelGenerator, register

MAX_TRIES = 200


def lesson_skills() -> dict[str, set[str]]:
    topic = load_json(DATA / "grade2" / "math" / "topic.json")
    return {les["id"]: set(les["skills"]) for t in topic["topics"] for les in t["lessons"]}


SKILLS = lesson_skills()


def L(n: int) -> str:
    return f"g2-math-b{n:02d}"


def review(lesson: str, sources: list[int]) -> LevelGenerator:
    allowed = SKILLS[lesson]
    ids = [L(n) for n in sources]

    def level(lv: int):
        def make(rng: random.Random) -> dict:
            for _ in range(MAX_TRIES):
                src = rng.choice(ids)
                spec = GENERATORS[src].make(rng, lv)
                if set(spec["skills"]) <= allowed:
                    return {**spec, "from": src.rsplit("-", 1)[-1]}
            raise RuntimeError(f"{lesson}: no source question fits its skills")
        return make

    version = sum(GENERATORS[s].version for s in ids)
    return register(lesson, version, {lv: level(lv) for lv in (1, 2, 3)})


review(L(33), [7, 9, 11, 13, 14, 19, 20, 21, 22, 23, 24])
review(L(34), [25, 26, 28])
review(L(35), [15, 16, 17, 18, 29, 30, 31, 32])
review(L(36), [1, 19, 20, 22, 23, 24, 26, 29])
