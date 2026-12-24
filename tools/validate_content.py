"""Check that everything under data/ is consistent. Run after any builder; exits 1 on errors.

Checks: unique ids; exam papers add up and stay in scope; every lesson / skill / question reference resolves within its subject;
skills belong to the question's lesson; answers fit the question type; every image is a
well-formed SVG inside the image root with the declared size; road-map questions belong to
their problem set's lesson; unlock chains and stage-test sources resolve.

Usage: python tools/validate_content.py
"""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from content_common import DATA, ROOT, load_json

STATUSES = {"draft", "reviewed", "published"}
CHOICE_TYPES = {"multiple_choice", "multiple_response"}
TYPES = CHOICE_TYPES | {"gapfill"}


def check_topics(subject_dir: Path, errors: list[str]) -> dict[str, set[str]]:
    topic = load_json(subject_dir / "topic.json")
    skills = {s["id"] for s in topic["skills"]}
    lessons: dict[str, set[str]] = {}
    for t in topic["topics"]:
        for les in t["lessons"]:
            if les["id"] in lessons:
                errors.append(f"{subject_dir.name}: duplicate lesson id {les['id']}")
            lessons[les["id"]] = set(les["skills"])
            errors += [f"{les['id']}: unknown skill {s}" for s in les["skills"] if s not in skills]
    return lessons


def check_image(img: dict, root: Path, where: str, errors: list[str]) -> None:
    path = (root / img["src"]).resolve()
    if not path.is_relative_to(root.resolve()):
        errors.append(f"{where}: image {img['src']} points outside {root}")
        return
    if not path.is_file():
        errors.append(f"{where}: missing image {img['src']}")
        return
    try:
        svg = ET.parse(path).getroot()
    except ET.ParseError as exc:
        errors.append(f"{where}: {img['src']} is not well-formed SVG ({exc})")
        return
    size = (img["width"], img["height"])
    if svg.get("viewBox") != f"0 0 {size[0]} {size[1]}":
        errors.append(f"{where}: {img['src']} viewBox {svg.get('viewBox')!r} differs from declared {size[0]}x{size[1]}")
    for attr, want in zip(("width", "height"), size):
        if svg.get(attr) not in (None, str(want)):
            errors.append(f"{where}: {img['src']} {attr}={svg.get(attr)} differs from declared {want}")
    if not img.get("alt"):
        errors.append(f"{where}: {img['src']} has no alt text")


def check_answer(q: dict, errors: list[str]) -> None:
    kind, ans = q["type"], q["answer"]
    if kind not in TYPES:
        errors.append(f"{q['id']}: unknown type {kind!r}")
        return
    if kind in CHOICE_TYPES:
        choices = q.get("choices", [])
        if len(choices) < 2 or len(set(choices)) != len(choices):
            errors.append(f"{q['id']}: needs at least 2 distinct choices, got {choices!r}")
        n = len(choices)
        if kind == "multiple_choice" and not (type(ans) is int and 0 <= ans < n):
            errors.append(f"{q['id']}: answer {ans!r} is not a choice index")
        if kind == "multiple_response" and not (isinstance(ans, list) and ans and ans == sorted(set(ans))
                                                and all(type(a) is int and 0 <= a < n for a in ans)):
            errors.append(f"{q['id']}: answer {ans!r} is not a sorted list of choice indexes")
        return
    blanks = q["prompt"]["text"].count("[ ]")
    if not (isinstance(ans, list) and all(isinstance(a, str) and a for a in ans)):
        errors.append(f"{q['id']}: gapfill answer must be a list of non-empty strings, got {ans!r}")
    elif blanks != len(ans):
        errors.append(f"{q['id']}: {len(ans)} answers for {blanks} blanks")


def check_question(q: dict, lessons: dict[str, set[str]], root: Path, errors: list[str]) -> None:
    if q["lesson"] not in lessons:
        errors.append(f"{q['id']}: unknown lesson {q['lesson']}")
    else:
        errors += [f"{q['id']}: skill {s} not taught in {q['lesson']}" for s in q["skills"] if s not in lessons[q["lesson"]]]
    if q["status"] not in STATUSES:
        errors.append(f"{q['id']}: status {q['status']!r}")
    check_answer(q, errors)
    for img in q["prompt"]["images"] + q["solution"]["images"]:
        check_image(img, root, q["id"], errors)


def check_banks(subject_dir: Path, lessons: dict[str, set[str]], seen: set[str], errors: list[str]) -> dict[str, str]:
    """Returns question id -> lesson id for this subject."""
    owned: dict[str, str] = {}
    for bank_path in sorted((subject_dir / "questions").glob("*.json")):
        bank = load_json(bank_path)
        root = ROOT / bank["image_root"]
        for i, q in enumerate(bank["questions"]):
            qid = q.get("id", f"{bank_path.name}[{i}]")
            if qid in seen:
                errors.append(f"duplicate question id {qid}")
            seen.add(qid)
            try:
                check_question(q, lessons, root, errors)
                owned[qid] = q["lesson"]
            except (KeyError, TypeError) as exc:
                errors.append(f"{qid}: malformed question ({exc!r})")
    return owned


def check_papers(subject_dir: Path, lessons: dict[str, set[str]], seen: set[str], errors: list[str]) -> set[str]:
    """Generated exam papers (exams/<exam>/de-NN.json). Returns the paper ids."""
    ids: set[str] = set()
    for path in sorted((subject_dir / "exams").glob("*/de-*.json")):
        paper = load_json(path)
        ids.add(paper["id"])
        root = ROOT / paper["image_root"]
        qs = [q for s in paper["sections"] for q in s["questions"]]
        if abs(sum(q["points"] for q in qs) - paper["total_points"]) > 1e-9:
            errors.append(f"{path.name}: points do not add up to {paper['total_points']}")
        for q in qs:
            if q["id"] in seen:
                errors.append(f"duplicate question id {q['id']}")
            seen.add(q["id"])
            if q["lesson"] not in paper["scope"]["lessons"]:
                errors.append(f"{q['id']}: lesson {q['lesson']} is outside the paper's scope")
            try:
                check_question(q, lessons, root, errors)
            except (KeyError, TypeError) as exc:
                errors.append(f"{q['id']}: malformed question ({exc!r})")
    return ids


def check_package(pkg_dir: Path, seen: set[str], errors: list[str]) -> None:
    """App content package: manifest references, pools per lesson and level, questions and images."""
    manifest = load_json(pkg_dir / "manifest.json")
    blocks = {b["id"] for b in manifest["block_types"]}
    skills = {s["id"] for s in manifest["skills"]}
    errors += [f"package: unknown starter block {b}" for b in manifest["starter_blocks"] if b not in blocks]
    lessons = {les["id"]: set(les["skills"]) for t in manifest["topics"] for les in t["lessons"]}
    for t in manifest["topics"]:
        if t["block_type"] not in blocks:
            errors.append(f"package: topic {t['id']} unlocks unknown block {t['block_type']}")
        for les in t["lessons"]:
            errors += [f"package: {les['id']} skill {s} has no creature entry" for s in les["skills"] if s not in skills]
            for level in ("1", "2", "3"):
                rel = les["pools"].get(level)
                if not rel or not (pkg_dir / rel).is_file():
                    errors.append(f"package: {les['id']} missing pool for level {level}")
                    continue
                pool = load_json(pkg_dir / rel)
                if not pool["questions"]:
                    errors.append(f"package: {rel} is empty")
                for q in pool["questions"]:
                    if q["id"] in seen:
                        errors.append(f"package: duplicate question id {q['id']}")
                    seen.add(q["id"])
                    if q["difficulty"] != int(level):
                        errors.append(f"package: {q['id']} difficulty {q['difficulty']} in level {level} pool")
                    try:
                        check_question(q, lessons, pkg_dir / pool["image_root"], errors)
                    except (KeyError, TypeError) as exc:
                        errors.append(f"package: {q['id']} malformed ({exc!r})")


def check_roadmaps(subject_dir: Path, lessons: dict[str, set[str]], owned: dict[str, str], papers: set[str],
                   errors: list[str]) -> None:
    for path in sorted((subject_dir / "roadmaps").glob("*.json")):
        rm = load_json(path)
        previous: str | None = None
        for st in rm["stages"]:
            if st["unlock"]["after"] != previous:
                errors.append(f"{path.name}: stage {st['id']} unlocks after {st['unlock']['after']!r}, expected {previous!r}")
            set_ids = {ps["id"] for ps in st["problem_sets"]}
            errors += [f"{path.name}: stage test of {st['id']} draws from unknown set {i}" for i in st["stage_test"]["draw_from"] if i not in set_ids]
            for ps in st["problem_sets"]:
                if ps["lesson"] not in lessons:
                    errors.append(f"{path.name}: unknown lesson {ps['lesson']}")
                for q in ps["questions"]:
                    if q not in owned:
                        errors.append(f"{path.name}: unknown question {q}")
                    elif owned[q] != ps["lesson"]:
                        errors.append(f"{path.name}: {q} belongs to {owned[q]}, not {ps['lesson']}")
            previous = st["id"]
        mock = rm.get("mock_exam")
        if mock and mock["unlock"]["after"] != previous:
            errors.append(f"{path.name}: mock exam unlocks after {mock['unlock']['after']!r}, expected {previous!r}")
        if mock:
            errors += [f"{path.name}: unknown mock paper {p}" for p in mock["papers"] if p not in papers]


def main() -> int:
    errors: list[str] = []
    seen: set[str] = set()
    counts = []
    for subject_dir in sorted(p.parent for p in DATA.glob("*/*/topic.json")):
        lessons = check_topics(subject_dir, errors)
        owned = check_banks(subject_dir, lessons, seen, errors)
        papers = check_papers(subject_dir, lessons, seen, errors)
        check_roadmaps(subject_dir, lessons, owned, papers, errors)
        counts.append(f"{subject_dir.relative_to(DATA).as_posix()}: {len(lessons)} lessons, {len(owned)} questions, {len(papers)} papers")
    for manifest in sorted(ROOT.glob("app/public/content/*/*/manifest.json")):
        check_package(manifest.parent, seen, errors)
        counts.append(f"package {manifest.parent.relative_to(ROOT).as_posix()}")
    if errors:
        sys.stderr.write("\n".join(errors) + f"\n{len(errors)} problem(s)\n")
        return 1
    sys.stdout.write("ok - " + "; ".join(counts) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
