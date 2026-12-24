"""Generate original Toán 2 mid-term-1 papers (data/grade2/math/exams/mid1/de-NN.json).

The three practice papers in assets/grade2/math/exercise/ are used only as a model of the paper's
shape: 6 multiple-choice + 4–5 written questions. This generator keeps that shape and improves on it:
  * scope is limited to what is taught by week 9 (Bài 1–18), so nothing untaught (e.g. đề-xi-mét);
  * every question has points (10 in total), a difficulty level (1 know, 2 understand, 3 apply),
    worked steps, and pictures where they help;
  * answers and distractors are computed from the numbers, never typed;
  * each paper comes from a seed, so new papers cost nothing and are reproducible.

Usage: python tools/build_papers_mid1.py [number_of_papers]
"""
from __future__ import annotations

import random
import sys
from dataclasses import dataclass
from typing import Callable

import svgkit as S
from content_common import DATA, display_path, load_json, write_json
from question_kit import mc_numbers, question, sign_of, write_images
from validate_content import check_answer

MATH = DATA / "grade2" / "math"
OUT_DIR = MATH / "exams" / "mid1"
IMG = MATH / "img"
SCOPE_LAST_LESSON = 18
DURATION_MIN = 40
NAMES = ["An", "Bình", "Mai", "Hà", "Nam", "Lan", "Minh", "Hoa", "Khôi", "Ngân"]
THINGS = ["quyển vở", "bông hoa", "quả cam", "viên bi", "cái nhãn vở", "con tem"]
Gen = Callable[[random.Random], dict]


@dataclass(frozen=True)
class Slot:
    format: str
    section: str          # "mcq" | "written"
    level: int
    points: float
    gen: Gen
    about: str


def L(n: int) -> str:
    return f"g2-math-b{n:02d}"


def no_carry_pair(rng: random.Random, op: str) -> tuple[int, int]:
    """Two two-digit numbers whose sum or difference needs no carrying/borrowing."""
    if op == "+":
        ta = rng.randint(1, 8); tb = rng.randint(1, 9 - ta)
        ua = rng.randint(0, 9); ub = rng.randint(0, 9 - ua)
        return 10 * ta + ua, 10 * tb + ub
    ta = rng.randint(3, 9); tb = rng.randint(1, ta - 1)
    ua = rng.randint(1, 9); ub = rng.randint(0, ua)
    return 10 * ta + ua, 10 * tb + ub


# ── Multiple choice ─────────────────────────────────────────────────────────
def g_compose(rng: random.Random) -> dict:
    t = rng.randint(2, 9); u = rng.choice([d for d in range(1, 10) if d != t])
    n = 10 * t + u
    ch, ans = mc_numbers(rng, n, [10 * u + t, 10 * t, n + 10])
    return dict(lesson=L(1), skills=["numbers-to-100"], type="multiple_choice",
                prompt=f"Số gồm {t} chục và {u} đơn vị được viết là:", choices=ch, answer=ans,
                steps=[f"{t} chục là {10 * t}.", f"{10 * t} và {u} đơn vị là {n}.", f"Viết chữ số hàng chục ({t}) trước, hàng đơn vị ({u}) sau: {n}."],
                solution_fig=lambda s: S.place_value(s, t, u))


def g_neighbor(rng: random.Random) -> dict:
    # Half the time pick a number next to a round ten (e.g. 59 → 60, 70 → 69): the step children get wrong.
    n = (rng.randint(2, 8) * 10 + rng.choice([0, 9])) if rng.random() < .5 else rng.randint(21, 98)
    after = rng.random() < .5
    target = n + 1 if after else n - 1
    word = "liền sau" if after else "liền trước"
    ch, ans = mc_numbers(rng, target, [n - 1 if after else n + 1, n + 10 if after else n - 10, n])
    return dict(lesson=L(2), skills=["predecessor-successor", "number-line"], type="multiple_choice",
                prompt=f"Số {word} của số {n} là:", choices=ch, answer=ans,
                steps=[f"Số {word} {'lớn hơn' if after else 'bé hơn'} số đã cho 1 đơn vị.", f"{n} {'+' if after else '−'} 1 = {target}.", f"Số {word} của {n} là {target}."],
                solution_fig=lambda s: S.number_line(s, n, target))


def g_terms(rng: random.Random) -> dict:
    op = rng.choice("+-")
    a, b = no_carry_pair(rng, op)
    if op == "+":
        r = a + b
        prompt, rule = f"Hai số hạng là {a} và {b}. Tổng của hai số đó là:", "Tổng = số hạng + số hạng."
        wrong, line = [a - b if a > b else b - a, r + 10, r - 1], f"{a} + {b} = {r}"
    else:
        r = a - b
        prompt, rule = f"Số bị trừ là {a}, số trừ là {b}. Hiệu là:", "Hiệu = số bị trừ − số trừ."
        wrong, line = [a + b, r + 10, r + 1], f"{a} − {b} = {r}"
    ch, ans = mc_numbers(rng, r, wrong)
    return dict(lesson=L(3), skills=["addition-subtraction-terms"], type="multiple_choice",
                prompt=prompt, choices=ch, answer=ans, steps=[rule, line + "."])


def g_more_by(rng: random.Random) -> dict:
    a, b = no_carry_pair(rng, "-")
    x, y = rng.sample(NAMES, 2); thing = rng.choice(THINGS)
    d = a - b
    ch, ans = mc_numbers(rng, d, [a + b, d + 1, d - 1])
    return dict(lesson=L(4), skills=["more-less-by"], type="multiple_choice",
                prompt=f"{x} có {a} {thing}, {y} có {b} {thing}. {x} có nhiều hơn {y} bao nhiêu {thing}?",
                choices=ch, answer=ans,
                steps=["Muốn biết nhiều hơn bao nhiêu, lấy số lớn trừ số bé.", f"{a} − {b} = {d}.", f"{x} có nhiều hơn {y} {d} {thing}."])


def g_mass_cap(rng: random.Random) -> dict:
    a, b = no_carry_pair(rng, "+")
    if rng.random() < .5:
        lesson, skill, unit, word = L(15), "mass-kilogram", "kg", "ki-lô-gam"
        prompt = f"Bao gạo cân nặng {a} kg, bao ngô cân nặng {b} kg. Cả hai bao cân nặng bao nhiêu {word}?"
    else:
        lesson, skill, unit, word = L(16), "capacity-litre", "l", "lít"
        prompt = f"Thùng thứ nhất có {a} l nước, thùng thứ hai có {b} l nước. Cả hai thùng có bao nhiêu {word} nước?"
    r = a + b
    ch, ans = mc_numbers(rng, r, [abs(a - b), r + 10, r - 1], unit)
    return dict(lesson=lesson, skills=[skill], type="multiple_choice", prompt=prompt, choices=ch, answer=ans,
                steps=["Tìm cả hai thì làm phép cộng.", f"{a} + {b} = {r} ({unit}).", f"Đáp số: {r} {unit}."])


def distinct_facts(rng: random.Random, op: str, k: int = 4) -> list[tuple[int, int, int]]:
    """k facts crossing 10 with distinct results: (x, y, result)."""
    out: dict[int, tuple[int, int, int]] = {}
    while len(out) < k:
        if op == "+":
            x, y = rng.randint(2, 9), rng.randint(2, 9)
            if x + y > 10:
                out.setdefault(x + y, (x, y, x + y))
        else:
            x, y = rng.randint(11, 18), rng.randint(2, 9)
            if x - y < 10:
                out.setdefault(x - y, (x, y, x - y))
    facts = list(out.values())
    rng.shuffle(facts)
    return facts


def g_extreme(rng: random.Random) -> dict:
    op = rng.choice("+-")
    facts = distinct_facts(rng, op)
    sym = "+" if op == "+" else "−"
    exprs = [f"{x} {sym} {y}" for x, y, _ in facts]
    results = [r for _, _, r in facts]
    pick = max(results) if op == "+" else min(results)
    return dict(lesson=L(8) if op == "+" else L(12), skills=["addition-facts-to-20" if op == "+" else "subtraction-facts-to-20"],
                type="multiple_choice", prompt=f"Phép tính nào có kết quả {'lớn' if op == '+' else 'bé'} nhất?",
                choices=exprs, answer=results.index(pick),
                steps=[f"{e} = {r}" for e, r in zip(exprs, results)] + [f"Kết quả {'lớn' if op == '+' else 'bé'} nhất là {pick}, của phép tính {exprs[results.index(pick)]}."])


# ── Written ─────────────────────────────────────────────────────────────────
def g_column(rng: random.Random) -> dict:
    items = [(*no_carry_pair(rng, op), op) for op in "++--"]
    items = [(a, op, b) for a, b, op in items]
    labels = [f"{chr(97 + i)}) {a} {'+' if op == '+' else '−'} {b} = [ ]" for i, (a, op, b) in enumerate(items)]
    results = [a + b if op == "+" else a - b for a, op, b in items]
    return dict(lesson=L(5), skills=["add-sub-within-100-no-carry"], type="gapfill",
                prompt="Đặt tính rồi tính. Ghi kết quả: " + "   ".join(labels), answer=[str(r) for r in results],
                steps=["Đặt tính sao cho các chữ số cùng hàng thẳng cột với nhau.", "Cộng hoặc trừ từ phải sang trái: hàng đơn vị trước, hàng chục sau."]
                + [f"{chr(97 + i)}) {a} {'+' if op == '+' else '−'} {b} = {r}" for i, ((a, op, b), r) in enumerate(zip(items, results))],
                solution_fig=lambda s: S.column_arith(s, items))


def g_chain(rng: random.Random) -> dict:
    start = rng.randint(5, 9)
    add = rng.randint(11 - start, 9)
    mid = start + add
    sub = rng.randint(max(mid - 9, 2), 9)
    end = mid - sub
    return dict(lesson=L(14), skills=["addition-within-20-bridging-10", "subtraction-within-20-bridging-10"], type="gapfill",
                prompt="Tính theo chiều mũi tên. Số ở hình thoi: [ ]. Số ở hình tam giác: [ ].", answer=[str(mid), str(end)],
                steps=[f"{start} + {add} = {mid}, điền {mid} vào hình thoi.", f"{mid} − {sub} = {end}, điền {end} vào hình tam giác."],
                prompt_fig=lambda s: S.operation_chain(s, start, [add, -sub], False),
                solution_fig=lambda s: S.operation_chain(s, start, [add, -sub], True))


def g_compare(rng: random.Random) -> dict:
    (x, y, r), = distinct_facts(rng, "+", 1)
    c = r + rng.choice([-1, 0, 1])
    (p, q, r1), (m, n, r2) = distinct_facts(rng, "-", 2)
    s1, s2 = sign_of(r, c), sign_of(r1, r2)
    return dict(lesson=L(14), skills=["addition-facts-to-20", "subtraction-facts-to-20"], type="gapfill",
                prompt=f"Điền dấu >, <, = vào chỗ trống: a) {x} + {y} [ ] {c}   b) {p} − {q} [ ] {m} − {n}", answer=[s1, s2],
                steps=["Tính kết quả từng vế rồi so sánh.", f"a) {x} + {y} = {r}; {r} {s1} {c}.", f"b) {p} − {q} = {r1}; {m} − {n} = {r2}; {r1} {s2} {r2}."])


def g_more_less(rng: random.Random) -> dict:
    labels, unit, intro = rng.choice([(("Đội múa", "Đội hát"), "bạn", "bạn tham gia"),
                                      (("Cây cam", "Cây bưởi"), "quả", "quả chín")])
    more = rng.random() < .5
    if more:
        base = rng.randint(6, 9); d = rng.randint(11 - base, 9); other = base + d
    else:
        base = rng.randint(11, 18); d = rng.randint(max(base - 9, 2), 9); other = base - d
    word = "nhiều" if more else "ít"
    return dict(lesson=L(13), skills=["word-problem-more-less"], type="gapfill",
                prompt=f"{labels[0]} có {base} {intro}. {labels[1]} có {word} hơn {labels[0].lower()} {d} {unit}. "
                       f"Hỏi {labels[1].lower()} có bao nhiêu {unit}? Trả lời: [ ] {unit}.",
                answer=[str(other)],
                steps=[f"{word.capitalize()} hơn thì làm phép {'cộng' if more else 'trừ'}.",
                       f"{base} {'+' if more else '−'} {d} = {other} ({unit}).", f"{labels[1]} có {other} {unit}."],
                prompt_fig=lambda s: S.bar_model(s, base, d, more, labels, unit, False),
                solution_fig=lambda s: S.bar_model(s, base, d, more, labels, unit, True))


def g_two_step(rng: random.Random) -> dict:
    a = rng.randint(12, 18)
    b = rng.randint(max(a - 9, 2), 9)
    left = a - b
    c = rng.randint(max(11 - left, 2), 9)
    r = left + c
    if rng.random() < .5:
        skill, unit, word = "capacity-litre", "l", "lít"
        prompt = (f"Can to có {a} l nước. Mẹ rót ra {b} l để tưới cây, sau đó đổ thêm {c} l nước vào can. "
                  f"Hỏi lúc này can to có bao nhiêu {word} nước? Trả lời: [ ] l.")
    else:
        skill, unit, word = "mass-kilogram", "kg", "ki-lô-gam"
        prompt = (f"Cửa hàng có {a} kg đường. Buổi sáng bán {b} kg, buổi chiều nhập thêm {c} kg. "
                  f"Hỏi cuối ngày cửa hàng có bao nhiêu {word} đường? Trả lời: [ ] kg.")
    return dict(lesson=L(18), skills=[skill], type="gapfill", prompt=prompt, answer=[str(r)],
                steps=[f"Bước 1 – bớt đi: {a} − {b} = {left} ({unit}).", f"Bước 2 – thêm vào: {left} + {c} = {r} ({unit}).",
                       f"Có thể tính gộp: {a} − {b} + {c} = {r}. Đáp số: {r} {unit}."])


TEMPLATE: list[Slot] = [
    Slot("compose-number", "mcq", 1, 0.5, g_compose, "Viết số từ số chục và số đơn vị"),
    Slot("neighbour-number", "mcq", 1, 0.5, g_neighbor, "Số liền trước, liền sau (có qua chục)"),
    Slot("operation-terms", "mcq", 1, 0.5, g_terms, "Tổng / hiệu khi biết tên các thành phần"),
    Slot("more-by", "mcq", 2, 0.5, g_more_by, "Hơn, kém nhau bao nhiêu"),
    Slot("mass-or-capacity", "mcq", 2, 0.5, g_mass_cap, "Bài toán kg hoặc lít"),
    Slot("largest-or-smallest", "mcq", 2, 0.5, g_extreme, "So sánh kết quả các phép tính qua 10"),
    Slot("column-arithmetic", "written", 1, 2.0, g_column, "Đặt tính rồi tính (không nhớ, phạm vi 100)"),
    Slot("operation-chain", "written", 2, 1.0, g_chain, "Tính theo chiều mũi tên (qua 10)"),
    Slot("compare-signs", "written", 2, 1.0, g_compare, "Điền dấu >, <, ="),
    Slot("more-less-word-problem", "written", 2, 1.5, g_more_less, "Bài toán nhiều hơn, ít hơn"),
    Slot("two-step-word-problem", "written", 3, 1.5, g_two_step, "Bài toán hai bước với kg hoặc lít"),
]
SECTIONS = {"mcq": "I. Trắc nghiệm", "written": "II. Tự luận"}


def build_paper(number: int, written: dict[str, str]) -> dict:
    rng = random.Random(f"g2-math-mid1-{number}")
    pid = f"g2-math-mid1-de{number:02d}"
    sections = {k: [] for k in SECTIONS}
    for n, slot in enumerate(TEMPLATE, 1):
        spec = slot.gen(rng)
        q = question(f"{pid}-q{n:02d}", spec["type"], spec["lesson"], spec["skills"], slot.level, spec["prompt"],
                     spec["answer"], spec["steps"], written, choices=spec.get("choices"),
                     prompt_fig=spec.get("prompt_fig"), solution_fig=spec.get("solution_fig"))
        sections[slot.section].append({**q, "format": slot.format, "points": slot.points})
    return {
        "schema_version": 1, "kind": "exam", "id": pid, "subject": "math", "grade": 2,
        "title": f"Đề kiểm tra giữa học kì 1 – Toán 2 – Đề {number}", "duration_min": DURATION_MIN,
        "total_points": sum(s.points for s in TEMPLATE), "seed": f"g2-math-mid1-{number}",
        "template": "exams/mid1/template.json", "image_root": "data/grade2/math/",
        "scope": {"lessons": [L(i) for i in range(1, SCOPE_LAST_LESSON + 1)]},
        "sections": [{"kind": k, "title": SECTIONS[k], "questions": qs} for k, qs in sections.items()],
        "status": "draft",
    }


def template_doc() -> dict:
    return {
        "schema_version": 1, "kind": "exam-template", "id": "g2-math-mid1", "title": "Đề kiểm tra giữa học kì 1 – Toán 2",
        "duration_min": DURATION_MIN, "total_points": sum(s.points for s in TEMPLATE),
        "shape_from": "assets/grade2/math/exercise/ (three practice papers: 6 multiple-choice + 4–5 written)",
        "scope": f"Bài 1–{SCOPE_LAST_LESSON} (taught by week 9)",
        "levels": {"1": "nhận biết", "2": "thông hiểu", "3": "vận dụng"},
        "slots": [{"n": i, "section": s.section, "format": s.format, "level": s.level, "points": s.points, "about": s.about}
                  for i, s in enumerate(TEMPLATE, 1)],
    }


def validate(papers: list[dict]) -> list[str]:
    topic = load_json(MATH / "topic.json")
    skills_of = {les["id"]: set(les["skills"]) for t in topic["topics"] for les in t["lessons"]}
    errors: list[str] = []
    prompt_sets = []
    for p in papers:
        qs = [q for s in p["sections"] for q in s["questions"]]
        prompt_sets.append(frozenset(q["prompt"]["text"] for q in qs))
        if abs(sum(q["points"] for q in qs) - p["total_points"]) > 1e-9:
            errors.append(f"{p['id']}: points do not add up to {p['total_points']}")
        for q in qs:
            check_answer(q, errors)
            if q["lesson"] not in p["scope"]["lessons"]:
                errors.append(f"{q['id']}: {q['lesson']} is outside the paper scope")
            errors += [f"{q['id']}: skill {s} not in {q['lesson']}" for s in q["skills"] if s not in skills_of[q["lesson"]]]
    if len(set(prompt_sets)) != len(prompt_sets):
        errors.append("two papers came out identical")
    return errors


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
