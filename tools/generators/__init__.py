"""Question generators for the app content package, one per lesson.

A generator turns a seeded random source and a level (1 know · 2 understand · 3 apply) into a question
spec: {skills, type, prompt, answer, steps, choices?, prompt_fig?, solution_fig?}. The package builder
turns specs into full question records with ids, images and status.

Bump a generator's `version` whenever its questions change: the review ledger is keyed by it.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Callable, Protocol

Spec = dict
LevelFn = Callable[[random.Random], Spec]


class LessonGenerator(Protocol):
    lesson: str
    version: int

    def make(self, rng: random.Random, level: int) -> Spec: ...


@dataclass(frozen=True)
class LevelGenerator:
    """A generator made of one function per level."""
    lesson: str
    version: int
    levels: dict[int, LevelFn]

    def make(self, rng: random.Random, level: int) -> Spec:
        if level not in self.levels:
            raise ValueError(f"{self.lesson} has no level {level}")
        return self.levels[level](rng)


GENERATORS: dict[str, LessonGenerator] = {}


def register(lesson: str, version: int, levels: dict[int, LevelFn]) -> LevelGenerator:
    if lesson in GENERATORS:
        raise ValueError(f"duplicate generator for {lesson}")
    if set(levels) != {1, 2, 3}:
        raise ValueError(f"{lesson} must define levels 1, 2 and 3")
    gen = LevelGenerator(lesson, version, levels)
    GENERATORS[lesson] = gen
    return gen


# Importing the topic modules registers their generators.
from generators import cd01, cd02, cd03, cd04, cd05, cd06, cd07, cd08, cd09, cd10, cd11, cd12, cd13, cd14  # noqa: E402,F401
