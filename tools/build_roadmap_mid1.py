"""Build the Semester Prep road map for the Toán 2 mid-term 1 (data/grade2/math/roadmaps/mid1.json).

One stage per topic taught by the mid-term (Bài 1–SCOPE_LAST_LESSON), one problem set per lesson
filled from every bank in questions/, a stage test, then the generated mock papers in exams/mid1/.
A problem set with fewer questions than TARGET_PER_SET is reported as a gap, not hidden.

Usage: python tools/build_roadmap_mid1.py
"""
from __future__ import annotations

import sys
from collections import defaultdict

from build_papers_mid1 import SCOPE_LAST_LESSON
from content_common import DATA, finish, load_json

MATH = DATA / "grade2" / "math"
OUT = MATH / "roadmaps" / "mid1.json"
PAPERS = MATH / "exams" / "mid1"
TARGET_PER_SET = 6
STAGE_TEST_SIZE = 5


def build() -> tuple[dict, list[str]]:
    topic = load_json(MATH / "topic.json")
    by_lesson: dict[str, list[str]] = defaultdict(list)
    for bank in sorted((MATH / "questions").glob("*.json")):
        for q in load_json(bank)["questions"]:
            by_lesson[q["lesson"]].append(q["id"])

    stages, gaps = [], []
    for t in topic["topics"]:
        lessons = [les for les in t["lessons"] if les["number"] <= SCOPE_LAST_LESSON]
        if not lessons:
            continue
        sets = []
        for les in lessons:
            qids = by_lesson.get(les["id"], [])
            sets.append({"id": f"mid1-{les['id']}", "lesson": les["id"], "title": les["title"], "kind": les["kind"],
                         "target": TARGET_PER_SET, "questions": qids})
            if len(qids) < TARGET_PER_SET:
                gaps.append({"lesson": les["id"], "have": len(qids), "need": TARGET_PER_SET - len(qids)})
        pool = sum(len(s["questions"]) for s in sets)
        stages.append({
            "id": f"mid1-{t['id']}", "name": f"Chủ đề {t['number']}: {t['title']}", "topic": t["id"],
            "unlock": {"after": stages[-1]["id"] if stages else None},
            "problem_sets": sets,
            "stage_test": {"size": STAGE_TEST_SIZE, "draw_from": [s["id"] for s in sets], "ready": pool >= STAGE_TEST_SIZE},
        })
    papers = [load_json(p)["id"] for p in sorted(PAPERS.glob("de-*.json"))]
    errors = [] if stages else ["no topic has lessons in scope"]
    errors += [] if papers else [f"no mock papers in {PAPERS}; run tools/build_papers_mid1.py first"]
    if errors:
        return {}, errors
    return {
        "schema_version": 1, "id": "g2-math-mid1", "subject": "math", "grade": 2, "semester": 1,
        "title": "Ôn thi giữa học kì 1 – Toán 2",
        "scope": f"Bài 1–{SCOPE_LAST_LESSON}",
        "stages": stages,
        "mock_exam": {"papers": papers, "unlock": {"after": stages[-1]["id"]}},
        "gaps": gaps,
    }, []


def main() -> int:
    roadmap, errors = build()
    if errors:
        return finish(OUT, roadmap, errors, "")
    have = sum(len(s["questions"]) for st in roadmap["stages"] for s in st["problem_sets"])
    need = sum(g["need"] for g in roadmap["gaps"])
    return finish(OUT, roadmap, errors, f"{len(roadmap['stages'])} stages, {have} practice questions placed, "
                                        f"{need} still to write, {len(roadmap['mock_exam']['papers'])} mock papers")


if __name__ == "__main__":
    sys.exit(main())
