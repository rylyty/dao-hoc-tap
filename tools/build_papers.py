"""Generate original Toán 2 Big Challenge practice papers for the later sets (data/grade2/math/exams/<set>/de-NN.json).

Every set has the mid-term papers' shape (6 multiple-choice + written questions, 10 points) and its own template:
  end1  end of semester 1, Bài 1–36, weighted to topics 4–7
  mid2  mid-term of semester 2, Bài 37–54 (multiplying and dividing, solids, numbers to 1000)
  end2  end of the year, Bài 1–75, weighted to semester 2
Questions come from the lesson generators at a chosen level, so they follow the same rules (answers computed,
pictures where they help); the four-part written questions are built here. The mid-term-1 papers keep their own
builder (build_papers_mid1.py).

Usage: python tools/build_papers.py <set> [number_of_papers]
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
from generators import cd04, cd12
from question_kit import question, write_images

MATH = DATA / "grade2" / "math"
IMG = MATH / "img"
DURATION_MIN = 40
MAX_TRIES = 300
Gen = Callable[[random.Random], dict]


def L(n: int) -> str:
    return f"g2-math-b{n:02d}"


STORY_WORDS = 12  # a word problem tells a story; "46 m + 32 m = [ ] m" is not one


def from_lessons(lessons: list[int], level: int, kind: str, story: bool = False) -> Gen:
    """A question from one of these lessons' generators at `level`, rerolled until it has the wanted type (and, for a
    `story` slot, until it is a word problem)."""
    def make(rng: random.Random) -> dict:
        for _ in range(MAX_TRIES):
            lesson = L(rng.choice(lessons))
            spec = GENERATORS[lesson].make(rng, level)
            if spec["type"] == kind and (not story or len(spec["prompt"].split()) >= STORY_WORDS):
                return {**spec, "lesson": lesson}
        raise RuntimeError(f"no {kind} question from lessons {lessons} at level {level}")
    return make


def letter(i: int) -> str:
    return f"{chr(97 + i)})"


def column_four_100(rng: random.Random) -> dict:
    """Four column sums to 100 that carry or borrow (end of semester 1)."""
    facts = [cd04.carry_add(rng, False), cd04.carry_add(rng, True), cd04.borrow_sub(rng, False), cd04.borrow_sub(rng, True)]
    rng.shuffle(facts)
    items = [(a, op, b) for a, op, b in facts]
    blanks = "; ".join(f"{letter(i)} {cd04.show(f)} = [ ]" for i, f in enumerate(facts))
    steps = [f"{letter(i)} {cd04.column_steps(f)[1]} {cd04.column_steps(f)[2]} {cd04.show(f)} = {cd04.result(f)}."
             for i, f in enumerate(facts)]
    return dict(lesson=L(24), skills=["addition-within-100-with-carry", "subtraction-within-100-with-borrow"], type="gapfill",
                prompt=f"Đặt tính rồi tính: {blanks}", answer=[str(cd04.result(f)) for f in facts], steps=steps,
                prompt_fig=lambda s: S.column_arith(s, items, False), solution_fig=lambda s: S.column_arith(s, items, True))


def column_four_1000(rng: random.Random) -> dict:
    """Four column sums to 1000: an addition and a subtraction without carrying, and one of each with (end of year)."""
    facts = [cd12.make_fact(rng, "+", 0), cd12.make_fact(rng, "+", 1), cd12.make_fact(rng, "-", 0), cd12.make_fact(rng, "-", 1)]
    rng.shuffle(facts)
    blanks = "; ".join(f"{letter(i)} {cd12.show(f)} = [ ]" for i, f in enumerate(facts))
    steps = [f"{letter(i)} {' '.join(cd12.column_steps(*f)[1:-1])} {cd12.show(f)} = {cd12.result(f)}." for i, f in enumerate(facts)]
    return dict(lesson=L(63), skills=[cd12.NO_CARRY, cd12.CARRY], type="gapfill", prompt=f"Đặt tính rồi tính: {blanks}",
                answer=[str(cd12.result(f)) for f in facts], steps=steps,
                prompt_fig=lambda s: S.column_arith(s, facts, False), solution_fig=lambda s: S.column_arith(s, facts, True))


def tables_four(rng: random.Random) -> dict:
    """Four facts from the tables of 2 and 5, two multiplying and two dividing (mid-term 2)."""
    k = rng.sample(range(2, 11), 4)
    facts = [(2, "×", k[0], 2 * k[0]), (5, "×", k[1], 5 * k[1]), (2 * k[2], ":", 2, k[2]), (5 * k[3], ":", 5, k[3])]
    rng.shuffle(facts)
    blanks = "; ".join(f"{letter(i)} {a} {op} {b} = [ ]" for i, (a, op, b, _) in enumerate(facts))
    steps = [f"{letter(i)} {a} {op} {b} = {r}" + (f" (vì {b} × {r} = {a})." if op == ":" else ".")
             for i, (a, op, b, r) in enumerate(facts)]
    return dict(lesson=L(45), skills=["times-table-2", "times-table-5", "division-table-2", "division-table-5"],
                type="gapfill", prompt=f"Tính nhẩm: {blanks}", answer=[str(r) for *_, r in facts], steps=steps)


@dataclass(frozen=True)
class Slot:
    section: str          # "mcq" | "written"
    format: str
    level: int
    points: float
    gen: Gen
    about: str


@dataclass(frozen=True)
class PaperSet:
    id: str
    title: str
    first_lesson: int
    last_lesson: int
    scope_note: str
    template: tuple[Slot, ...]


END1 = (
    Slot("mcq", "choose", 1, 0.5, from_lessons([19, 20], 1, "multiple_choice"), "phép cộng có nhớ"),
    Slot("mcq", "choose", 1, 0.5, from_lessons([22, 23], 1, "multiple_choice"), "phép trừ có nhớ"),
    Slot("mcq", "choose", 1, 0.5, from_lessons([29], 1, "multiple_choice"), "xem đồng hồ"),
    Slot("mcq", "choose", 1, 0.5, from_lessons([30], 1, "multiple_choice"), "xem lịch"),
    Slot("mcq", "choose", 1, 0.5, from_lessons([25, 26], 1, "multiple_choice"), "hình phẳng"),
    Slot("mcq", "choose", 1, 0.5, from_lessons([1, 2, 15, 16], 1, "multiple_choice"), "số đến 100, ki-lô-gam, lít"),
    Slot("written", "column", 2, 2.0, column_four_100, "đặt tính rồi tính (cộng, trừ có nhớ)"),
    Slot("written", "fill", 2, 1.0, from_lessons([23, 24], 2, "gapfill"), "tìm số, so sánh"),
    Slot("written", "fill", 1, 1.0, from_lessons([26], 1, "gapfill"), "độ dài đường gấp khúc, hình tứ giác"),
    Slot("written", "fill", 2, 1.0, from_lessons([29, 30], 2, "gapfill"), "giờ trong ngày, xem lịch"),
    Slot("written", "word", 3, 1.5, from_lessons([21, 24], 3, "gapfill"), "bài toán có lời văn"),
    Slot("written", "fill", 3, 0.5, from_lessons([26, 29], 3, "gapfill"), "vận dụng: hình, thời gian"),
)
MID2 = (
    Slot("mcq", "choose", 2, 0.5, from_lessons([39, 40], 2, "multiple_choice"), "bảng nhân 2, bảng nhân 5"),
    Slot("mcq", "choose", 2, 0.5, from_lessons([43, 44], 2, "multiple_choice"), "bảng chia 2, bảng chia 5"),
    Slot("mcq", "choose", 2, 0.5, from_lessons([38, 42], 2, "multiple_choice"), "thừa số, tích; số bị chia, số chia, thương"),
    Slot("mcq", "choose", 1, 0.5, from_lessons([46, 47], 1, "multiple_choice"), "khối trụ, khối cầu"),
    Slot("mcq", "choose", 2, 0.5, from_lessons([51], 2, "multiple_choice"), "đọc số có ba chữ số"),
    Slot("mcq", "choose", 2, 0.5, from_lessons([50, 53], 2, "multiple_choice"), "số lớn nhất, số bé nhất"),
    Slot("written", "fill", 2, 2.0, tables_four, "tính nhẩm (bảng nhân, bảng chia 2 và 5)"),
    Slot("written", "fill", 1, 1.0, from_lessons([52], 1, "gapfill"), "viết số thành tổng trăm, chục, đơn vị"),
    Slot("written", "fill", 2, 1.0, from_lessons([53], 2, "gapfill"), "so sánh các số có ba chữ số"),
    Slot("written", "fill", 1, 1.0, from_lessons([49], 1, "gapfill"), "số tròn chục, tròn trăm trên tia số"),
    Slot("written", "word", 3, 1.5, from_lessons([39, 40, 41, 43, 44], 3, "gapfill", story=True), "bài toán nhân, chia"),
    Slot("written", "fill", 3, 0.5, from_lessons([51, 53], 3, "gapfill"), "vận dụng: số liền trước, liền sau, thứ tự"),
)
END2 = (
    Slot("mcq", "choose", 2, 0.5, from_lessons([51, 53], 2, "multiple_choice"), "số có ba chữ số"),
    Slot("mcq", "choose", 1, 0.5, from_lessons([60, 62], 1, "multiple_choice"), "cộng, trừ có nhớ trong phạm vi 1 000"),
    Slot("mcq", "choose", 2, 0.5, from_lessons([39, 40, 43, 44], 2, "multiple_choice"), "bảng nhân, bảng chia"),
    Slot("mcq", "choose", 2, 0.5, from_lessons([57], 2, "multiple_choice"), "đơn vị đo độ dài"),
    Slot("mcq", "choose", 1, 0.5, from_lessons([66], 1, "multiple_choice"), "chắc chắn, có thể, không thể"),
    Slot("mcq", "choose", 1, 0.5, from_lessons([29, 30], 1, "multiple_choice"), "xem đồng hồ, xem lịch"),
    Slot("written", "column", 2, 2.0, column_four_1000, "đặt tính rồi tính trong phạm vi 1 000"),
    Slot("written", "fill", 2, 1.0, from_lessons([55, 56], 2, "gapfill"), "đổi đơn vị đo độ dài, tiền Việt Nam"),
    Slot("written", "fill", 1, 1.0, from_lessons([64, 65], 1, "gapfill"), "kiểm đếm, biểu đồ tranh"),
    Slot("written", "fill", 2, 1.0, from_lessons([23, 24], 2, "gapfill"), "cộng, trừ có nhớ trong phạm vi 100"),
    Slot("written", "word", 3, 1.5, from_lessons([55, 56, 59, 60, 61, 62], 3, "gapfill", story=True), "bài toán có lời văn"),
    Slot("written", "fill", 3, 0.5, from_lessons([26], 3, "gapfill"), "vận dụng: độ dài đường gấp khúc"),
)
SETS = {
    "end1": PaperSet("end1", "Đề kiểm tra cuối học kì 1 – Toán 2", 1, 36, "all of semester 1", END1),
    "mid2": PaperSet("mid2", "Đề kiểm tra giữa học kì 2 – Toán 2", 37, 54, "the first half of semester 2", MID2),
    "end2": PaperSet("end2", "Đề kiểm tra cuối năm – Toán 2", 1, 75, "the whole year, weighted to semester 2", END2),
}


def build_paper(ps: PaperSet, number: int, written: dict[str, str]) -> dict:
    rng = random.Random(f"g2-math-{ps.id}-{number}")
    pid = f"g2-math-{ps.id}-de{number:02d}"
    sections = {k: [] for k in SECTIONS}
    for n, slot in enumerate(ps.template, 1):
        spec = slot.gen(rng)
        q = question(f"{pid}-q{n:02d}", spec["type"], spec["lesson"], spec["skills"], slot.level, spec["prompt"],
                     spec["answer"], spec["steps"], written, choices=spec.get("choices"),
                     prompt_fig=spec.get("prompt_fig"), solution_fig=spec.get("solution_fig"))
        sections[slot.section].append({**q, "format": slot.format, "points": slot.points})
    return {
        "schema_version": 1, "kind": "exam", "id": pid, "subject": "math", "grade": 2,
        "title": f"{ps.title} – Đề {number}", "duration_min": DURATION_MIN,
        "total_points": sum(s.points for s in ps.template), "seed": f"g2-math-{ps.id}-{number}",
        "template": f"exams/{ps.id}/template.json", "image_root": "data/grade2/math/",
        "scope": {"lessons": [L(i) for i in range(ps.first_lesson, ps.last_lesson + 1)]},
        "sections": [{"kind": k, "title": SECTIONS[k], "questions": qs} for k, qs in sections.items()],
        "status": "draft",
    }


def template_doc(ps: PaperSet) -> dict:
    return {
        "schema_version": 1, "kind": "exam-template", "id": f"g2-math-{ps.id}", "title": ps.title,
        "duration_min": DURATION_MIN, "total_points": sum(s.points for s in ps.template),
        "shape_from": "the mid-term papers (exams/mid1/template.json): 6 multiple-choice + written",
        "scope": f"Bài {ps.first_lesson}–{ps.last_lesson} ({ps.scope_note})",
        "levels": {"1": "nhận biết", "2": "thông hiểu", "3": "vận dụng"},
        "slots": [{"n": i, "section": s.section, "format": s.format, "level": s.level, "points": s.points, "about": s.about}
                  for i, s in enumerate(ps.template, 1)],
    }


def validate(papers: list[dict]) -> list[str]:
    return validate_mid1(papers)


def write_set(ps: PaperSet, count: int) -> int:
    written: dict[str, str] = {}
    papers = [build_paper(ps, i, written) for i in range(1, count + 1)]
    errors = validate(papers)
    if errors:
        sys.stderr.write("\n".join(errors) + "\n")
        return 1
    out = MATH / "exams" / ps.id
    write_images(IMG, written)
    write_json(out / "template.json", template_doc(ps))
    for p in papers:
        write_json(out / f"de-{p['id'][-2:]}.json", p)
    sys.stdout.write(f"wrote {count} papers and template.json to {display_path(out)} - "
                     f"{len(ps.template)} questions each, {len(written)} images\n")
    return 0


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in SETS:
        sys.stderr.write(f"usage: build_papers.py <{'|'.join(SETS)}> [number_of_papers]\n")
        return 2
    return write_set(SETS[argv[0]], int(argv[1]) if len(argv) > 1 else 3)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
