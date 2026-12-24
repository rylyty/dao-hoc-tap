"""Tests for the content builders and validator in tools/."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import build_questions_cd02 as qb  # noqa: E402
import build_papers_mid1 as papers  # noqa: E402
import build_topics_vi as vi  # noqa: E402
import svgkit  # noqa: E402
import validate_content as vc  # noqa: E402


@pytest.mark.parametrize("expr, value", [("9 + 4", 13), ("15 − 5 − 2", 8), ("6 + 7 − 5", 8), ("16 - 9", 7)])
def test_calc_evaluates_plus_minus_chains(expr: str, value: int) -> None:
    assert qb.calc(expr) == value


def test_only_index_rejects_ambiguous_or_missing_answers() -> None:
    assert qb.only_index([12, 13, 14], 13) == 1
    with pytest.raises(ValueError):
        qb.only_index([13, 13, 14], 13)
    with pytest.raises(ValueError):
        qb.only_index([12, 14], 13)


def test_every_generated_question_has_a_consistent_answer() -> None:
    errors: list[str] = []
    for q in qb.build({}):
        vc.check_answer(q, errors)
    assert errors == []


def test_papers_are_reproducible_distinct_and_valid() -> None:
    first = [papers.build_paper(n, {}) for n in range(1, 6)]
    again = papers.build_paper(1, {})
    assert again == first[0]
    assert papers.validate(first) == []


def test_paper_points_add_up_to_ten() -> None:
    assert sum(slot.points for slot in papers.TEMPLATE) == 10


@pytest.mark.parametrize("seed", range(40))
def test_paper_questions_have_consistent_answers_for_any_seed(seed: int) -> None:
    import random
    for slot in papers.TEMPLATE:
        spec = slot.gen(random.Random(seed))
        q = {"id": slot.format, "type": spec["type"], "answer": spec["answer"],
             "choices": spec.get("choices"), "prompt": {"text": spec["prompt"]}}
        if q["choices"] is None:
            del q["choices"]
        errors: list[str] = []
        vc.check_answer(q, errors)
        assert errors == [], errors


@pytest.mark.parametrize("text, expected", [
    ("Từ ngữ chỉ sự vật, hoạt động; Câu giới thiệu", ["words-things", "words-actions", "sentence-introduce"]),
    ("Mở rộng vốn từ về tình cảm bạn bè; Dấu chấm, dấu chấm hỏi, dấu chấm than",
     ["vocabulary-expansion", "punct-period", "punct-question", "punct-exclamation"]),
    ("Mở rộng vốn từ về đồ chơi; Dấu phẩy", ["vocabulary-expansion", "punct-comma"]),
])
def test_language_skills_from_lesson_wording(text: str, expected: list[str]) -> None:
    assert vi.language_skills(text) == expected


@pytest.mark.parametrize("text, skill", [
    ("Viết đoạn văn kể một việc làm ở nhà", "write-narrative"),
    ("Viết đoạn văn tả đồ chơi", "write-description"),
    ("Viết đoạn văn giới thiệu bản thân", "write-introduction"),
    ("Viết tin nhắn", "write-practical-text"),
])
def test_composition_skill(text: str, skill: str) -> None:
    assert vi.composition_skill(text) == skill


@pytest.fixture
def sample_question() -> dict:
    return copy.deepcopy(qb.build({})[0])


def test_validator_flags_out_of_range_choice(sample_question: dict) -> None:
    sample_question["answer"] = 9
    errors: list[str] = []
    vc.check_answer(sample_question, errors)
    assert errors and "not a choice index" in errors[0]


def test_validator_flags_gapfill_blank_mismatch() -> None:
    q = {"id": "x", "type": "gapfill", "answer": ["1", "2"], "prompt": {"text": "1 + 1 = [ ]"}}
    errors: list[str] = []
    vc.check_answer(q, errors)
    assert errors


def test_validator_flags_missing_and_resized_images(tmp_path: Path) -> None:
    (tmp_path / "a.svg").write_text('<svg viewBox="0 0 100 50"></svg>', encoding="utf-8")
    errors: list[str] = []
    vc.check_image({"src": "a.svg", "alt": "x", "width": 100, "height": 60}, tmp_path, "q", errors)
    vc.check_image({"src": "missing.svg", "alt": "x", "width": 1, "height": 1}, tmp_path, "q", errors)
    assert len(errors) == 2


def test_validator_rejects_gapfill_answer_given_as_a_string() -> None:
    q = {"id": "x", "type": "gapfill", "answer": "8", "prompt": {"text": "16 − 8 = [ ]"}}
    errors: list[str] = []
    vc.check_answer(q, errors)
    assert errors and "list of non-empty strings" in errors[0]


def test_validator_rejects_unknown_type_and_duplicate_choices() -> None:
    errors: list[str] = []
    vc.check_answer({"id": "a", "type": "essay", "answer": 0}, errors)
    vc.check_answer({"id": "b", "type": "multiple_choice", "answer": 0, "choices": ["1", "1"]}, errors)
    assert len(errors) == 2


def test_validator_rejects_malformed_svg_and_paths_outside_root(tmp_path: Path) -> None:
    root = tmp_path / "img"
    root.mkdir()
    (root / "bad.svg").write_text('<svg viewBox="0 0 10 10"', encoding="utf-8")
    (tmp_path / "outside.svg").write_text('<svg viewBox="0 0 10 10"/>', encoding="utf-8")
    errors: list[str] = []
    vc.check_image({"src": "bad.svg", "alt": "x", "width": 10, "height": 10}, root, "q", errors)
    vc.check_image({"src": "../outside.svg", "alt": "x", "width": 10, "height": 10}, root, "q", errors)
    assert "well-formed" in errors[0] and "outside" in errors[1]


def test_roadmap_question_must_belong_to_its_problem_set_lesson(tmp_path: Path) -> None:
    (tmp_path / "roadmaps").mkdir()
    roadmap = {"stages": [{"id": "s1", "unlock": {"after": None}, "stage_test": {"draw_from": ["p1"]},
                           "problem_sets": [{"id": "p1", "lesson": "L1", "questions": ["q1"]}]}]}
    (tmp_path / "roadmaps" / "r.json").write_text(json.dumps(roadmap), encoding="utf-8")
    errors: list[str] = []
    vc.check_roadmaps(tmp_path, {"L1": set(), "L2": set()}, {"q1": "L2"}, set(), errors)
    assert errors and "belongs to L2" in errors[0]


@pytest.mark.parametrize("call", [
    lambda: svgkit.make_ten("s", 3, 4, True),
    lambda: svgkit.take_away("s", 13, 2, True),
    lambda: svgkit.bar_model("s", 5, 7, False, ("a", "b"), "u", True),
])
def test_figures_reject_numbers_they_cannot_draw(call) -> None:
    with pytest.raises(ValueError):
        call()


def test_check_increasing_rejects_repeated_page() -> None:
    from content_common import check_increasing
    assert check_increasing([6, 10, 10, 13], "p")
    assert not check_increasing([6, 10, 13], "p")
