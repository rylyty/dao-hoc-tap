"""Shared helpers for building questions: arithmetic, answer lookup, distractors, images."""
from __future__ import annotations

import random
import re
from html import unescape
from pathlib import Path
from typing import Callable

Figure = Callable[[str], tuple[str, int, int]]
SOURCE_REF = "Aligned to Toán 2 (Kết nối tri thức)"


def calc(expr: str) -> int:
    """Evaluate a chain of + and − on whole numbers, e.g. '15 − 5 − 2'."""
    tokens = re.findall(r"\d+|[+\-−]", expr)
    total, sign = int(tokens[0]), 1
    for tok in tokens[1:]:
        if tok.isdigit():
            total += sign * int(tok)
        else:
            sign = 1 if tok == "+" else -1
    return total


def only_index(values: list, target) -> int:
    hits = [i for i, v in enumerate(values) if v == target]
    if len(hits) != 1:
        raise ValueError(f"expected exactly one choice equal to {target!r}, got {hits}")
    return hits[0]


def sign_of(left: int, right: int) -> str:
    return ">" if left > right else "<" if left < right else "="


def mc_numbers(rng: random.Random, correct: int, wrong: list[int], unit: str = "", limit: int = 100) -> tuple[list[str], int]:
    """Four shuffled choices: the correct value plus the most plausible distinct wrong values in 1..limit."""
    pool = [w for w in dict.fromkeys(wrong) if w != correct and 0 < w <= limit]
    for step in (1, 2, 10, 3):
        pool += [v for v in (correct + step, correct - step) if 0 < v <= limit and v != correct and v not in pool]
    values = [correct] + pool[:3]
    rng.shuffle(values)
    label = (lambda v: f"{v} {unit}") if unit else str
    return [label(v) for v in values], values.index(correct)


def image(qid: str, part: str, fig: Figure, written: dict[str, str]) -> dict:
    slug = f"{qid}-{part}"
    doc, w, h = fig(slug)
    written[f"{slug}.svg"] = doc
    alt = unescape(re.search(r'<desc id="[^"]+">(.*?)</desc>', doc).group(1))
    return {"src": f"img/{slug}.svg", "alt": alt, "width": w, "height": h}


def question(qid: str, kind: str, lesson: str, skills: list[str], difficulty: int, prompt: str,
             answer, steps: list[str], written: dict[str, str], *, choices: list[str] | None = None,
             prompt_fig: Figure | None = None, solution_fig: Figure | None = None, source_ref: str = SOURCE_REF) -> dict:
    q = {"id": qid, "type": kind, "grade": 2, "lesson": lesson, "skills": skills, "difficulty": difficulty,
         "prompt": {"text": prompt, "images": [image(qid, "prompt", prompt_fig, written)] if prompt_fig else []}}
    if choices is not None:
        q["choices"] = choices
    q["answer"] = answer
    q["solution"] = {"text": steps[-1], "steps": steps,
                     "images": [image(qid, "solution", solution_fig, written)] if solution_fig else []}
    q["source"] = {"kind": "original", "ref": source_ref}
    q["status"] = "draft"
    return q


def write_images(folder: Path, written: dict[str, str]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, doc in written.items():
        (folder / name).write_text(doc, encoding="utf-8")


def no_carry_pair(rng: random.Random, op: str) -> tuple[int, int]:
    """Two two-digit numbers whose sum or difference needs no carrying/borrowing."""
    if op == "+":
        ta = rng.randint(1, 8); tb = rng.randint(1, 9 - ta)
        ua = rng.randint(0, 9); ub = rng.randint(0, 9 - ua)
        return 10 * ta + ua, 10 * tb + ub
    ta = rng.randint(3, 9); tb = rng.randint(1, ta - 1)
    ua = rng.randint(1, 9); ub = rng.randint(0, ua)
    return 10 * ta + ua, 10 * tb + ub
