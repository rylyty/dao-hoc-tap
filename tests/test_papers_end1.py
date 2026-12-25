"""End-of-semester-1 practice papers (Bài 1–36) built from the lesson generators."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import build_papers as bp  # noqa: E402

TYPEABLE = re.compile(r"^(\d{1,3}|[<>=])$")


@pytest.fixture(scope="module")
def papers() -> list[dict]:
    written: dict[str, str] = {}
    return [bp.build_paper(bp.SETS["end1"], n, written) for n in (1, 2, 3)]


def questions(paper: dict) -> list[dict]:
    return [q for s in paper["sections"] for q in s["questions"]]


def test_papers_pass_the_paper_checks(papers: list[dict]) -> None:
    assert bp.validate(papers) == []


def test_ten_points_with_six_multiple_choice_first(papers: list[dict]) -> None:
    for p in papers:
        assert p["total_points"] == pytest.approx(10.0)
        assert sum(q["points"] for q in questions(p)) == pytest.approx(10.0)
        mcq = p["sections"][0]["questions"]
        assert len(mcq) == 6 and all(q["type"] == "multiple_choice" for q in mcq)


def test_scope_is_semester_1_weighted_to_topics_4_to_7(papers: list[dict]) -> None:
    for p in papers:
        lessons = [int(q["lesson"][-2:]) for q in questions(p)]
        assert all(1 <= n <= 36 for n in lessons)
        new = sum(q["points"] for q in questions(p) if int(q["lesson"][-2:]) >= 19)
        assert new >= 6, f"{p['id']}: only {new} points on topics 4–7"


def test_answers_are_typeable_on_the_pad(papers: list[dict]) -> None:
    for p in papers:
        for q in questions(p):
            if q["type"] == "gapfill":
                assert all(TYPEABLE.match(a) for a in q["answer"]), (q["id"], q["answer"])


def test_paper_ids_never_clash_with_mid_term_ones(papers: list[dict]) -> None:
    assert [p["id"] for p in papers] == ["g2-math-end1-de01", "g2-math-end1-de02", "g2-math-end1-de03"]
