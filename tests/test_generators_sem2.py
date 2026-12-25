"""Generators for semester 2, topics 8–14 (Bài 37–75)."""
from __future__ import annotations

import random
import re

import pytest

from generator_checks import LEVELS, SEEDS, check_pool, check_spec

from generators import GENERATORS  # noqa: E402  (path set by generator_checks)

TOPIC8 = [f"g2-math-b{n}" for n in range(37, 46)]
TOPIC9 = ["g2-math-b46", "g2-math-b47"]
TOPIC10 = [f"g2-math-b{n}" for n in range(48, 55)]
TOPIC11 = [f"g2-math-b{n}" for n in range(55, 59)]
TOPIC12 = [f"g2-math-b{n}" for n in range(59, 64)]
TOPIC13_ = [f"g2-math-b{n}" for n in range(64, 68)]
TOPIC14 = [f"g2-math-b{n}" for n in range(68, 76)]
SEM2 = TOPIC8 + TOPIC9 + TOPIC10 + TOPIC11 + TOPIC12 + TOPIC13_ + TOPIC14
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
            assert op == "×" or b >= 2, f"dividing by {b} is not taught in Toán 2: {spec['prompt']}"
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


# ── Topic 10: every answer recomputed from what the question asks ───────────
def expected_answer(check: tuple) -> object:
    from number_words import number_words
    kind, *args = check
    if kind == "value":
        return [str(args[0])]
    if kind == "expanded":
        n = args[0]
        return [str(p) for p in (n // 100 * 100, n // 10 % 10 * 10, n % 10) if p]
    if kind == "sign":
        a, b = args
        return [">" if a > b else "<" if a < b else "="]
    if kind == "order":
        nums, ascending = args
        return [str(v) for v in sorted(nums, reverse=not ascending)]
    if kind == "words":
        return number_words(args[0])
    if kind == "pick":
        nums, rule = args
        return str({"max": max, "min": min}[rule](nums)) if rule in ("max", "min") else \
            str(next(v for v in nums if v % (100 if rule == "round-hundred" else 10) == 0))
    raise AssertionError(f"unknown check {check}")


@pytest.mark.parametrize("lesson", TOPIC10)
@pytest.mark.parametrize("level", LEVELS)
def test_topic10_answers_are_right(lesson: str, level: int) -> None:
    from number_words import has_two_readings
    for spec in specs(lesson, level, 60):
        want = expected_answer(spec["check"])
        got = spec["answer"] if spec["type"] == "gapfill" else spec["choices"][spec["answer"]]
        if spec["type"] != "gapfill" and isinstance(want, list):
            want = want[0]
        assert got == want, (spec["prompt"], got, want)
        if spec["check"][0] == "words":
            assert not has_two_readings(spec["check"][1])
        if spec["check"][0] == "pick" and spec["check"][2] not in ("max", "min"):
            step = 100 if spec["check"][2] == "round-hundred" else 10
            assert sum(int(c) % step == 0 for c in spec["choices"]) == 1, spec["choices"]


# ── Topic 11: lengths and money, recomputed from the question ──────────────
CM = {"cm": 1, "dm": 10, "m": 100, "km": 100_000}
NOTES = (100, 200, 500, 1000)


def topic11_expected(check: tuple) -> str:
    kind, *a = check
    if kind == "measure":
        return str(a[0])
    if kind == "convert":
        amount, frm, to = a
        assert amount * CM[frm] % CM[to] == 0
        return str(amount * CM[frm] // CM[to])
    if kind == "sign":
        x, ux, y, uy = a
        x, y = x * CM.get(ux, 1), y * CM.get(uy, 1)
        return ">" if x > y else "<" if x < y else "="
    if kind == "calc":
        x, op, y = a
        assert op in "+-"
        return str(x + y if op == "+" else x - y)
    if kind == "sum":
        assert all(v in NOTES for v in a[0])
        return str(sum(a[0]))
    if kind == "count":
        total, note = a
        assert note in NOTES and total % note == 0
        return str(total // note)
    if kind == "unit":
        return a[0]
    if kind == "max_note":
        return f"{max(a[0])} đồng"
    raise AssertionError(check)


@pytest.mark.parametrize("lesson", TOPIC11)
@pytest.mark.parametrize("level", LEVELS)
def test_topic11_answers_are_right(lesson: str, level: int) -> None:
    for spec in specs(lesson, level, 60):
        want = topic11_expected(spec["check"])
        if spec["type"] == "gapfill":
            assert spec["answer"] == [want], (spec["prompt"], spec["answer"], want)
        else:
            assert spec["choices"][spec["answer"]] == want, (spec["prompt"], spec["choices"], want)
            assert spec["choices"].count(want) == 1


def test_topic11_unit_questions_offer_every_unit_once() -> None:
    for lesson in ("g2-math-b57", "g2-math-b58"):
        for level in LEVELS:
            for spec in specs(lesson, level, 80):
                if spec["check"][0] == "unit":
                    assert sorted(spec["choices"]) == sorted(CM), spec["choices"]


# ── Topic 12: column sums to 1000, with the carries each lesson promises ───
def carries(a: int, op: str, b: int) -> int:
    """How many columns carry (or borrow) when a op b is worked in columns."""
    count, carry = 0, 0
    for place in range(3):
        da, db = a // 10 ** place % 10, b // 10 ** place % 10
        carry = int(da + db + carry >= 10) if op == "+" else int(da < db + carry)
        count += carry
    return count


TOPIC12_RULES = {"g2-math-b59": ("+", 0), "g2-math-b60": ("+", 1), "g2-math-b61": ("-", 0), "g2-math-b62": ("-", 1)}


@pytest.mark.parametrize("lesson", TOPIC12)
@pytest.mark.parametrize("level", LEVELS)
def test_topic12_answers_and_carries_are_right(lesson: str, level: int) -> None:
    for spec in specs(lesson, level, 60):
        kind, a, op, b, *rest = spec["check"]
        r = a + b if op == "+" else a - b
        assert 0 < r <= 999 and 0 < a <= 999 and 0 < b <= 999, spec["check"]
        assert max(a, b, r) >= 100, spec["check"]  # every fact uses three-digit numbers
        want = {"result": str(r), "a": str(a), "b": str(b)}.get(kind) or (">" if r > rest[0] else "<" if r < rest[0] else "=")
        got = spec["answer"] if spec["type"] == "gapfill" else [spec["choices"][spec["answer"]]]
        assert got == [want], (spec["prompt"], got, want)
        n = carries(a, op, b)
        if lesson in TOPIC12_RULES:
            assert (op, n) == TOPIC12_RULES[lesson], (lesson, spec["check"], n)
        else:
            assert n <= 1, spec["check"]
        assert spec["skills"] == ["add-sub-within-1000-with-carry" if n else "add-sub-within-1000-no-carry"]


@pytest.mark.parametrize("fact, lines", [
    ((356, "+", 427), ["Hàng đơn vị: 6 + 7 = 13, viết 3, nhớ 1.", "Hàng chục: 5 + 2 = 7, thêm 1 bằng 8, viết 8.",
                       "Hàng trăm: 3 + 4 = 7, viết 7."]),
    ((523, "-", 487), ["Hàng đơn vị: 3 không trừ được 7, lấy 13 trừ 7 bằng 6, viết 6, nhớ 1.",
                       "Hàng chục: 8 thêm 1 bằng 9, 2 không trừ được 9, lấy 12 trừ 9 bằng 3, viết 3, nhớ 1.",
                       "Hàng trăm: 4 thêm 1 bằng 5, 5 trừ 5 bằng 0, không viết."]),
    ((745, "-", 32), ["Hàng đơn vị: 5 trừ 2 bằng 3, viết 3.", "Hàng chục: 4 trừ 3 bằng 1, viết 1.", "Hàng trăm: hạ 7."]),
    ((608, "-", 205), ["Hàng chục: 0 trừ 0 bằng 0, viết 0."]),
])
def test_topic12_column_steps_read_like_the_textbook(fact: tuple, lines: list[str]) -> None:
    from generators.cd12 import column_steps
    steps = column_steps(*fact)
    for line in lines:
        assert line in steps, (line, steps)


# ── Topic 13: counts read from the picture, chance from the bag ────────────
CHANCE_WORDS = {"certain": "chắc chắn", "possible": "có thể", "impossible": "không thể"}


def chance_of(event: tuple[str, ...], balls: dict[str, int]) -> str:
    """Drawing one ball: is "its colour is in `event`" certain, possible or impossible?"""
    hits = sum(n for c, n in balls.items() if c in event)
    return "certain" if hits == sum(balls.values()) else "impossible" if hits == 0 else "possible"


def topic13_expected(check: tuple) -> str:
    kind, *a = check
    if kind in ("count", "diff", "total", "most", "least"):
        rows = dict(a[-1])
        if kind == "count":
            return str(rows[a[0]])
        if kind == "diff":
            assert rows[a[0]] > rows[a[1]]
            return str(rows[a[0]] - rows[a[1]])
        if kind == "total":
            return str(sum(rows.values()))
        best = (max if kind == "most" else min)(rows.values())
        assert list(rows.values()).count(best) == 1, rows
        return next(label for label, n in rows.items() if n == best)
    if kind == "chance":
        event, balls = a
        return CHANCE_WORDS[chance_of(event, balls)]
    raise AssertionError(check)


TOPIC13 = [f"g2-math-b{n}" for n in range(64, 68)]


@pytest.mark.parametrize("lesson", TOPIC13)
@pytest.mark.parametrize("level", LEVELS)
def test_topic13_answers_are_right(lesson: str, level: int) -> None:
    for spec in specs(lesson, level, 60):
        if spec["check"][0] == "which":
            _, wanted, balls, events = spec["check"]
            kinds = [chance_of(e, balls) for e in events]
            assert kinds.count(wanted) == 1 and kinds[spec["answer"]] == wanted, (spec["choices"], kinds)
            continue
        want = topic13_expected(spec["check"])
        got = spec["answer"] if spec["type"] == "gapfill" else [spec["choices"][spec["answer"]]]
        assert got == [want], (spec["prompt"], got, want)
        assert spec.get("prompt_fig") or spec["check"][0] == "chance", spec["prompt"]  # data questions show the data


# ── Topic 14: year-end review lessons draw only from what they review ───────
TOPIC14_SOURCES = {
    "g2-math-b68": {49, 50, 51, 52, 53}, "g2-math-b69": {13, 14, 19, 20, 21, 22, 23, 24},
    "g2-math-b70": {59, 60, 61, 62}, "g2-math-b71": {38, 39, 40, 42, 43, 44},
    "g2-math-b72": {26, 28, 46, 47}, "g2-math-b73": {15, 16, 17, 18, 29, 30, 31, 32, 55, 56, 57},
    "g2-math-b74": {64, 65, 66}, "g2-math-b75": {26, 40, 51, 55, 60, 62}}


@pytest.mark.parametrize("lesson", sorted(TOPIC14_SOURCES))
@pytest.mark.parametrize("level", LEVELS)
def test_year_end_review_draws_from_reviewed_lessons_and_skills(lesson: str, level: int) -> None:
    from content_common import DATA, load_json
    topic = load_json(DATA / "grade2" / "math" / "topic.json")
    allowed = next(set(les["skills"]) for t in topic["topics"] for les in t["lessons"] if les["id"] == lesson)
    seen = set()
    for spec in specs(lesson, level, 80):
        src = int(spec["from"][1:])
        assert src in TOPIC14_SOURCES[lesson] and set(spec["skills"]) <= allowed, (lesson, spec["from"], spec["skills"])
        seen.add(src)
    assert len(seen) >= 2, (lesson, seen)


# ── Final-review fixes ──────────────────────────────────────────────────────
def test_term_questions_ask_about_a_number_with_one_role() -> None:
    """In 5 × 1 = 5 the 5 is both a factor and the product: never ask "what is 5 called?" there."""
    for lesson in ("g2-math-b38", "g2-math-b42"):
        for spec in specs(lesson, 2, 300):
            if spec["type"] == "multiple_choice":
                a, _, b, r = spec["facts"][0]
                asked = int(re.search(r"số (\d+) gọi là gì", spec["prompt"]).group(1))
                assert [a, b, r].count(asked) == 1, spec["prompt"]


@pytest.mark.parametrize("lesson", ["g2-math-b37", "g2-math-b38", "g2-math-b41", "g2-math-b42", "g2-math-b45"])
def test_hints_only_name_the_tables_toan_2_teaches(lesson: str) -> None:
    for level in LEVELS:
        for spec in specs(lesson, level, 300):
            text = " ".join(spec["steps"])
            assert not re.search(r"bảng (nhân|chia) [^25]", text), text
            if lesson == "g2-math-b37":  # Bài 37 comes before the tables (Bài 39)
                assert "bảng nhân" not in text, text


PLAUSIBLE_CM = {"cục tẩy": (2, 6), "cái kẹp giấy": (2, 5), "chiếc lá": (3, 9), "quyển sách": (20, 30),
                "tấm bảng con": (20, 40), "cái hộp bút": (20, 30), "sợi dây thừng": (200, 900),
                "tấm vải": (200, 900), "cái thang": (200, 400)}


def test_measured_objects_have_a_believable_size() -> None:
    cm = {"cm": 1, "dm": 10, "m": 100}
    for level in (1,):
        for spec in specs("g2-math-b57", level, 400):
            m = re.match(r"(.+) dài \[ \] (cm|dm|m)\.", spec["prompt"])
            lo, hi = PLAUSIBLE_CM[m.group(1).lower()]
            assert lo <= int(spec["answer"][0]) * cm[m.group(2)] <= hi, spec["prompt"] + spec["answer"][0]


def test_column_steps_never_write_a_leading_zero() -> None:
    from generators.cd12 import column_steps
    steps = column_steps(599, "-", 594)
    assert "Hàng chục: 9 trừ 9 bằng 0, không viết." in steps and "Hàng trăm: 5 trừ 5 bằng 0, không viết." in steps
