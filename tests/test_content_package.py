"""Tests for the app content package: generators, pools, manifest and package validation."""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import build_content_package as pkg  # noqa: E402
import validate_content as vc  # noqa: E402
from generators import GENERATORS  # noqa: E402

SMALL = 8


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, dict]:
    out = tmp_path_factory.mktemp("content")
    manifest, errors = pkg.build_package(out, size=SMALL, ledger={})
    assert errors == []
    return out, manifest


def load_pool(out: Path, lesson: str, level: int) -> dict:
    return json.loads((out / pkg.pool_path(lesson, level)).read_text(encoding="utf-8"))


def picture(out: Path, qid: str, src: str) -> str:
    """A picture's drawing, without the question id it carries in its element ids."""
    return (out / src).read_text(encoding="utf-8").replace(qid, "")


def test_pool_has_requested_size_and_unique_prompts(built: tuple[Path, dict]) -> None:
    out, manifest = built
    for topic in manifest["topics"]:
        for lesson in topic["lessons"]:
            for level in (1, 2, 3):
                qs = load_pool(out, lesson["id"], level)["questions"]
                assert len(qs) == SMALL
                # same words may come back over a different picture (a generator's `variant`), never over the same one
                keys = [pkg.dedupe_key(q) + "|" + "|".join(picture(out, q["id"], i["src"]) for i in q["prompt"]["images"])
                        for q in qs]
                assert len(set(keys)) == SMALL


def test_question_ids_are_stable_for_same_seed() -> None:
    gen = GENERATORS["g2-math-b07"]
    first = pkg.build_pool(gen, 2, SMALL, {})
    again = pkg.build_pool(gen, 2, SMALL, {})
    assert [q["id"] for q in first] == [f"g2m-b07-L2-{n:03d}" for n in range(1, SMALL + 1)]
    assert first == again


def test_level1_questions_have_a_prompt_picture(built: tuple[Path, dict]) -> None:
    """Level 1 is where pictures do the work, and the step-back hint shows the prompt picture (never the solution)."""
    out, manifest = built
    missing = [q["id"] for topic in manifest["topics"] for lesson in topic["lessons"]
               for q in load_pool(out, lesson["id"], 1)["questions"] if not q["prompt"]["images"]]
    assert missing == []


def test_question_difficulty_equals_pool_level(built: tuple[Path, dict]) -> None:
    out, manifest = built
    lesson = manifest["topics"][0]["lessons"][0]["id"]
    for level in (1, 2, 3):
        assert {q["difficulty"] for q in load_pool(out, lesson, level)["questions"]} == {level}


def test_manifest_lists_every_lesson_with_three_pools(built: tuple[Path, dict]) -> None:
    out, manifest = built
    assert manifest["schema_version"] == 1 and manifest["content_version"]
    lessons = [les for t in manifest["topics"] for les in t["lessons"]]
    assert lessons, "manifest has no lessons"
    for les in lessons:
        assert set(les["pools"]) == {"1", "2", "3"}
        for path in les["pools"].values():
            assert (out / path).is_file()
    skill_ids = {s["id"] for s in manifest["skills"]}
    assert all(set(les["skills"]) <= skill_ids for les in lessons)
    assert all(s["creature"]["id"] and s["creature"]["name"] for s in manifest["skills"])
    block_ids = {b["id"] for b in manifest["block_types"]}
    assert all(t["block_type"] in block_ids for t in manifest["topics"])


def test_validator_accepts_built_package(built: tuple[Path, dict]) -> None:
    out, _ = built
    errors: list[str] = []
    vc.check_package(out, set(), errors)
    assert errors == []


def test_validator_rejects_package_with_missing_pool(tmp_path: Path) -> None:
    pkg.build_package(tmp_path, size=SMALL, ledger={})
    manifest = json.loads((tmp_path / "manifest.json").read_text(encoding="utf-8"))
    first = manifest["topics"][0]["lessons"][0]
    (tmp_path / first["pools"]["2"]).unlink()
    errors: list[str] = []
    vc.check_package(tmp_path, set(), errors)
    assert any("missing pool" in e for e in errors)


def test_generator_spec_has_answer_consistent_with_type() -> None:
    gen = GENERATORS["g2-math-b07"]
    for seed in range(30):
        for level in (1, 2, 3):
            spec = gen.make(random.Random(seed), level)
            q = {"id": "x", "type": spec["type"], "answer": spec["answer"], "prompt": {"text": spec["prompt"]}}
            if "choices" in spec:
                q["choices"] = spec["choices"]
            errors: list[str] = []
            vc.check_answer(q, errors)
            assert errors == []


# ── Review ledger (Task 5) ───────────────────────────────────────────────────
import review_samples  # noqa: E402
from generators import LevelGenerator  # noqa: E402


def only_b07(version: int = 1) -> dict:
    gen = GENERATORS["g2-math-b07"]
    return {"g2-math-b07": LevelGenerator(gen.lesson, version, gen.levels)}


def test_status_comes_from_ledger_and_survives_rebuild(tmp_path: Path) -> None:
    ledger = {"g2-math-b07@1": {"status": "reviewed", "note": "checked 10 samples"}}
    for _ in range(2):
        manifest, errors = pkg.build_package(tmp_path, size=SMALL, ledger=ledger, generators=only_b07())
        assert errors == []
        assert manifest["topics"][0]["lessons"][0]["status"] == "reviewed"
        assert load_pool(tmp_path, "g2-math-b07", 1)["status"] == "reviewed"


def test_bumping_generator_version_resets_status_to_draft(tmp_path: Path) -> None:
    ledger = {"g2-math-b07@1": {"status": "reviewed", "note": ""}}
    manifest, errors = pkg.build_package(tmp_path, size=SMALL, ledger=ledger, generators=only_b07(version=2))
    assert errors == []
    assert manifest["topics"][0]["lessons"][0]["status"] == "draft"


def test_unknown_ledger_status_is_an_error(tmp_path: Path) -> None:
    _, errors = pkg.build_package(tmp_path, size=SMALL, ledger={"g2-math-b07@1": {"status": "ok"}}, generators=only_b07())
    assert any("status" in e for e in errors)


def test_review_samples_writes_one_page_per_pool(tmp_path: Path) -> None:
    content = tmp_path / "content"
    pkg.build_package(content, size=12, ledger={}, generators=only_b07())
    pages = review_samples.write_samples(content, tmp_path / "review", per_pool=10)
    names = sorted(p.name for p in pages)
    assert names == ["b07-L1.preview.html", "b07-L2.preview.html", "b07-L3.preview.html", "index.html"]
    page = (tmp_path / "review" / "b07-L1.preview.html").read_text(encoding="utf-8")
    assert page.count("<article") == 10
    assert "g2-math-b07" in (tmp_path / "review" / "index.html").read_text(encoding="utf-8")


def test_mark_records_status_for_current_generator_version(tmp_path: Path) -> None:
    ledger_path = tmp_path / "review.json"
    review_samples.mark(ledger_path, "g2-math-b07", "needs-fix", "level 3 names repeat")
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    assert ledger == {"g2-math-b07@1": {"status": "needs-fix", "note": "level 3 names repeat"}}


def test_mark_rejects_unknown_status_and_lesson(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        review_samples.mark(tmp_path / "r.json", "g2-math-b07", "great", "")
    with pytest.raises(ValueError):
        review_samples.mark(tmp_path / "r.json", "g2-math-b99", "reviewed", "")


def test_package_lists_four_challenges_each_with_its_papers(built: tuple[Path, dict]) -> None:
    _, manifest = built
    assert manifest["challenges"] == [
        {"id": "mid1", "title": "Thử thách giữa kì 1", "gate_topics": 3, "badge": "badge-mid1"},
        {"id": "end1", "title": "Thử thách cuối kì 1", "gate_topics": 7, "badge": "badge-end1"},
        {"id": "mid2", "title": "Thử thách giữa kì 2", "gate_topics": 10, "badge": "badge-mid2"},
        {"id": "end2", "title": "Thử thách cuối năm", "gate_topics": 14, "badge": "badge-end2"},
    ]
    by_set = {c["id"]: [p["id"] for p in manifest["papers"] if p["set"] == c["id"]] for c in manifest["challenges"]}
    assert by_set == {s: [f"g2-math-{s}-de0{n}" for n in (1, 2, 3)] for s in ("mid1", "end1", "mid2", "end2")}
    # the mid-term papers keep their package paths, so a device that cached them keeps working
    assert [p["path"] for p in manifest["papers"] if p["set"] == "mid1"] == [f"papers/de-0{n}.json" for n in (1, 2, 3)]


def test_package_carries_papers_with_their_images(built: tuple[Path, dict]) -> None:
    out, manifest = built
    for ref in manifest["papers"]:
        paper = json.loads((out / ref["path"]).read_text(encoding="utf-8"))
        assert paper["image_root"] == ""
        assert ref["title"] == paper["title"] and ref["total_points"] == 10.0
        points = sum(q["points"] for s in paper["sections"] for q in s["questions"])
        assert points == pytest.approx(10.0)
        for s in paper["sections"]:
            for q in s["questions"]:
                for img in q["prompt"]["images"] + q["solution"]["images"]:
                    assert (out / img["src"]).is_file(), img["src"]


def test_a_picture_variant_keeps_same_worded_questions_apart() -> None:
    """Same words over different pictures ("how many quadrilaterals?") are different questions when the generator
    names the picture in `variant`; without it, same words are still one question."""
    def ask(rng: random.Random) -> dict:
        k = rng.randint(1, 30)
        return dict(skills=["numbers-to-100"], type="gapfill", prompt="Có bao nhiêu hình?", answer=[str(k)],
                    steps=[f"Có {k} hình."], variant=f"k{k}")
    with_variant = LevelGenerator("g2-math-b01", 1, {1: ask, 2: ask, 3: ask})
    assert len(pkg.build_pool(with_variant, 1, 25, {})) >= 20

    def plain(rng: random.Random) -> dict:
        return {k: v for k, v in ask(rng).items() if k != "variant"}
    assert len(pkg.build_pool(LevelGenerator("g2-math-b01", 1, {1: plain, 2: plain, 3: plain}), 1, 25, {})) == 1


def test_each_topic_unlocks_its_own_block_type(built: tuple[Path, dict]) -> None:
    _, manifest = built
    known = {b["id"] for b in manifest["block_types"]}
    blocks = [t["block_type"] for t in manifest["topics"]]
    assert len(manifest["topics"]) == 14
    assert [les["number"] for t in manifest["topics"] for les in t["lessons"]] == list(range(1, 76))
    assert len(set(blocks)) == len(blocks) and set(blocks) <= known
    assert manifest["rare_block"] not in blocks and not set(manifest["starter_blocks"]) & set(blocks)


def test_every_skill_has_its_own_friend(built: tuple[Path, dict]) -> None:
    _, manifest = built
    used = {s for t in manifest["topics"] for les in t["lessons"] for s in les["skills"]}
    friends = [s["creature"]["id"] for s in manifest["skills"]]
    assert {s["id"] for s in manifest["skills"]} == used
    assert len(set(friends)) == len(friends) == len(used)
