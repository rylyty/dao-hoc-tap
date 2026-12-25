"""Big Challenge papers for semester 2 (mid-term 2: Bài 37–54; end of year: Bài 1–75), from the shared paper builder."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import build_papers as bp  # noqa: E402

TYPEABLE = re.compile(r"^(\d{1,3}|[<>=])$")


def questions(paper: dict) -> list[dict]:
    return [q for s in paper["sections"] for q in s["questions"]]


@pytest.fixture(scope="module", params=["mid2", "end2"])
def papers(request: pytest.FixtureRequest) -> tuple[str, list[dict]]:
    written: dict[str, str] = {}
    return request.param, [bp.build_paper(bp.SETS[request.param], n, written) for n in (1, 2, 3)]


def test_papers_pass_the_paper_checks(papers: tuple[str, list[dict]]) -> None:
    assert bp.validate(papers[1]) == []


def test_ten_points_with_six_multiple_choice_first(papers: tuple[str, list[dict]]) -> None:
    for p in papers[1]:
        assert p["total_points"] == pytest.approx(10.0) and sum(q["points"] for q in questions(p)) == pytest.approx(10.0)
        mcq = p["sections"][0]["questions"]
        assert len(mcq) == 6 and all(q["type"] == "multiple_choice" for q in mcq)


def test_answers_are_typeable_on_the_pad(papers: tuple[str, list[dict]]) -> None:
    for p in papers[1]:
        for q in questions(p):
            if q["type"] == "gapfill":
                assert all(TYPEABLE.match(a) for a in q["answer"]), (q["id"], q["answer"])


def test_ids_and_titles_name_their_set(papers: tuple[str, list[dict]]) -> None:
    set_id, ps = papers
    assert [p["id"] for p in ps] == [f"g2-math-{set_id}-de0{n}" for n in (1, 2, 3)]
    words = {"mid2": "giữa học kì 2", "end2": "cuối năm"}[set_id]
    assert all(words in p["title"] for p in ps)


def test_mid_term_2_covers_bai_37_to_54() -> None:
    written: dict[str, str] = {}
    for n in (1, 2, 3):
        lessons = [int(q["lesson"][-2:]) for q in questions(bp.build_paper(bp.SETS["mid2"], n, written))]
        assert all(37 <= x <= 54 for x in lessons)
        assert {x // 1 for x in lessons} & set(range(37, 46)) and {x for x in lessons} & set(range(48, 55))


def test_end_of_year_spans_the_year_weighted_to_semester_2() -> None:
    written: dict[str, str] = {}
    for n in (1, 2, 3):
        qs = questions(bp.build_paper(bp.SETS["end2"], n, written))
        assert all(1 <= int(q["lesson"][-2:]) <= 75 for q in qs)
        assert any(int(q["lesson"][-2:]) <= 36 for q in qs), "nothing from semester 1"
        assert sum(q["points"] for q in qs if int(q["lesson"][-2:]) >= 37) >= 6


def test_the_shared_builder_reproduces_the_shipped_end1_papers() -> None:
    written: dict[str, str] = {}
    for n in (1, 2, 3):
        shipped = json.loads((ROOT / "data/grade2/math/exams/end1" / f"de-0{n}.json").read_text(encoding="utf-8"))
        assert bp.build_paper(bp.SETS["end1"], n, written) == shipped


def test_word_problem_slots_tell_a_story(papers: tuple[str, list[dict]]) -> None:
    for p in papers[1]:
        for q in questions(p):
            if q["format"] == "word":
                assert len(q["prompt"]["text"].split()) >= bp.STORY_WORDS, q["prompt"]["text"]
