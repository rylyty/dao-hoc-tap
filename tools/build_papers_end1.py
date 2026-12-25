"""Generate original Toán 2 end-of-semester-1 practice papers (data/grade2/math/exams/end1/de-NN.json).

Same shape as the mid-term papers (6 multiple-choice + written questions, 10 points). The scope is all of semester 1
(Bài 1–36), with most points on what came after the mid-term: carrying and borrowing to 100, flat shapes, clocks and
calendars. Questions come from the lesson generators at a chosen level, so they follow the same rules (answers
computed, pictures where they help); the "Đặt tính rồi tính" question is built here with four sums.

Usage: python tools/build_papers_end1.py [number_of_papers]
"""
from __future__ import annotations

import random
import sys
from dataclasses import dataclass
from typing import Callable

import svgkit as S
from build_papers_mid1 import SECTIONS, validate as validate_mid1
from content_common import DATA, display_path, write_json
from generators import GENERATORS
from generators.cd04 import borrow_sub, carry_add, column_steps, result, show
from question_kit import question, write_images

MATH = DATA / "grade2" / "math"
OUT_DIR = MATH / "exams" / "end1"
IMG = MATH / "img"
SCOPE_LAST_LESSON = 36
DURATION_MIN = 40
MAX_TRIES = 300
Gen = Callable[[random.Random], dict]


def L(n: int) -> str:
    return f"g2-math-b{n:02d}"


def from_lessons(lessons: list[int], level: int, kind: str) -> Gen:
    """A question from one of these lessons' generators at `level`, rerolled until it has the wanted type."""
    def make(rng: random.Random) -> dict:
        for _ in range(MAX_TRIES):
            lesson = L(rng.choice(lessons))
            spec = GENERATORS[lesson].make(rng, level)
            if spec["type"] == kind:
                return {**spec, "lesson": lesson}
        raise RuntimeError(f"no {kind} question from lessons {lessons} at level {level}")
    return make


def column_four(rng: random.Random) -> dict:
    facts = [carry_add(rng, False), carry_add(rng, True), borrow_sub(rng, False), borrow_sub(rng, True)]
    rng.shuffle(facts)
    items = [(a, op, b) for a, op, b in facts]
    blanks = "; ".join(f"{chr(97 + i)}) {show(f)} = [ ]" for i, f in enumerate(facts))
    steps = [f"{chr(97 + i)}) {column_steps(f)[1]} {column_steps(f)[2]} {show(f)} = {result(f)}." for i, f in enumerate(facts)]
    return dict(lesson=L(24), skills=["addition-within-100-with-carry", "subtraction-within-100-with-borrow"], type="gapfill",
                prompt=f"Đặt tính rồi tính: {blanks}", answer=[str(result(f)) for f in facts], steps=steps,
                prompt_fig=lambda s: S.column_arith(s, items, False), solution_fig=lambda s: S.column_arith(s, items, True))


@dataclass(frozen=True)
class Slot:
    section: str          # "mcq" | "written"
    format: str
    level: int
    points: float
    gen: Gen
    about: str


TEMPLATE = [
    Slot("mcq", "choose", 1, 0.5, from_lessons([19, 20], 1, "multiple_choice"), "phép cộng có nhớ"),
    Slot("mcq", "choose", 1, 0.5, from_lessons([22, 23], 1, "multiple_choice"), "phép trừ có nhớ"),
    Slot("mcq", "choose", 1, 0.5, from_lessons([29], 1, "multiple_choice"), "xem đồng hồ"),
    Slot("mcq", "choose", 1, 0.5, from_lessons([30], 1, "multiple_choice"), "xem lịch"),
    Slot("mcq", "choose", 1, 0.5, from_lessons([25, 26], 1, "multiple_choice"), "hình phẳng"),
    Slot("mcq", "choose", 1, 0.5, from_lessons([1, 2, 15, 16], 1, "multiple_choice"), "số đến 100, ki-lô-gam, lít"),
    Slot("written", "column", 2, 2.0, column_four, "đặt tính rồi tính (cộng, trừ có nhớ)"),
    Slot("written", "fill", 2, 1.0, from_lessons([23, 24], 2, "gapfill"), "tìm số, so sánh"),
    Slot("written", "fill", 1, 1.0, from_lessons([26], 1, "gapfill"), "độ dài đường gấp khúc, hình tứ giác"),
    Slot("written", "fill", 2, 1.0, from_lessons([29, 30], 2, "gapfill"), "giờ trong ngày, xem lịch"),
    Slot("written", "word", 3, 1.5, from_lessons([21, 24], 3, "gapfill"), "bài toán có lời văn"),
    Slot("written", "fill", 3, 0.5, from_lessons([26, 29], 3, "gapfill"), "vận dụng: hình, thời gian"),
]


def build_paper(number: int, written: dict[str, str]) -> dict:
    rng = random.Random(f"g2-math-end1-{number}")
    pid = f"g2-math-end1-de{number:02d}"
    sections = {k: [] for k in SECTIONS}
    for n, slot in enumerate(TEMPLATE, 1):
        spec = slot.gen(rng)
        q = question(f"{pid}-q{n:02d}", spec["type"], spec["lesson"], spec["skills"], slot.level, spec["prompt"],
                     spec["answer"], spec["steps"], written, choices=spec.get("choices"),
                     prompt_fig=spec.get("prompt_fig"), solution_fig=spec.get("solution_fig"))
        sections[slot.section].append({**q, "format": slot.format, "points": slot.points})
    return {
        "schema_version": 1, "kind": "exam", "id": pid, "subject": "math", "grade": 2,
        "title": f"Đề kiểm tra cuối học kì 1 – Toán 2 – Đề {number}", "duration_min": DURATION_MIN,
        "total_points": sum(s.points for s in TEMPLATE), "seed": f"g2-math-end1-{number}",
        "template": "exams/end1/template.json", "image_root": "data/grade2/math/",
        "scope": {"lessons": [L(i) for i in range(1, SCOPE_LAST_LESSON + 1)]},
        "sections": [{"kind": k, "title": SECTIONS[k], "questions": qs} for k, qs in sections.items()],
        "status": "draft",
    }


def template_doc() -> dict:
    return {
        "schema_version": 1, "kind": "exam-template", "id": "g2-math-end1", "title": "Đề kiểm tra cuối học kì 1 – Toán 2",
        "duration_min": DURATION_MIN, "total_points": sum(s.points for s in TEMPLATE),
        "shape_from": "the mid-term papers (exams/mid1/template.json): 6 multiple-choice + written",
        "scope": f"Bài 1–{SCOPE_LAST_LESSON} (all of semester 1)",
        "levels": {"1": "nhận biết", "2": "thông hiểu", "3": "vận dụng"},
        "slots": [{"n": i, "section": s.section, "format": s.format, "level": s.level, "points": s.points, "about": s.about}
                  for i, s in enumerate(TEMPLATE, 1)],
    }


def validate(papers: list[dict]) -> list[str]:
    return validate_mid1(papers)


def main() -> int:
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    written: dict[str, str] = {}
    papers = [build_paper(i, written) for i in range(1, count + 1)]
    errors = validate(papers)
    if errors:
        sys.stderr.write("\n".join(errors) + "\n")
        return 1
    write_images(IMG, written)
    write_json(OUT_DIR / "template.json", template_doc())
    for p in papers:
        write_json(OUT_DIR / f"de-{p['id'][-2:]}.json", p)
    sys.stdout.write(f"wrote {count} papers and template.json to {display_path(OUT_DIR)} - "
                     f"{len(TEMPLATE)} questions each, {len(written)} images\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
