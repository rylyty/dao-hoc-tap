"""Build the app content package (app/public/content/grade2/math/) from the lesson generators.

Writes manifest.json (topics → lessons → pools, skills with their creatures, block types),
one pool file per lesson and level in pools/, and question images in img/.
Questions are generated from fixed seeds, so the package is reproducible; bump a generator's
version to change its questions. Pools are validated before anything is written.

Usage: python tools/build_content_package.py [pool_size]
"""
from __future__ import annotations

import hashlib
import json
import random
import shutil
import sys
from pathlib import Path

from content_common import DATA, ROOT, display_path, load_json, write_json
from build_world import WORLD_PATH, write_world
from generators import GENERATORS, LessonGenerator
from question_kit import question
from validate_content import check_answer, check_package

PACKAGE = ROOT / "app" / "public" / "content" / "grade2" / "math"
REVIEW_LEDGER = DATA / "review.json"
APP_LAST_LESSON = 75   # the app teaches all of Toán 2 (topics 1–14)
POOL_SIZE = 50
MIN_POOL = 20          # a pool may come out smaller than asked when its question space is small
MAX_REROLLS = 60
REVIEW_STATUSES = ("reviewed", "needs-fix", "draft")
EXAMS_DIR = DATA / "grade2" / "math" / "exams"
# Big Challenge sets, in order: each opens once its first `gate_topics` topics are mastered.
CHALLENGES = [
    {"id": "mid1", "title": "Thử thách giữa kì 1", "gate_topics": 3, "badge": "badge-mid1"},
    {"id": "end1", "title": "Thử thách cuối kì 1", "gate_topics": 7, "badge": "badge-end1"},
    {"id": "mid2", "title": "Thử thách giữa kì 2", "gate_topics": 10, "badge": "badge-mid2"},
    {"id": "end2", "title": "Thử thách cuối năm", "gate_topics": 14, "badge": "badge-end2"},
]
SOURCE_IMG = DATA / "grade2" / "math"
SOURCE_REF = "Learning Island – original question, aligned to Toán 2 (Kết nối tri thức)"

STARTER_BLOCKS = ["grass", "dirt", "wood"]
BLOCK_TYPES = [
    {"id": "grass", "name": "Cỏ", "color": "#7BC950"},
    {"id": "dirt", "name": "Đất", "color": "#A8744F"},
    {"id": "wood", "name": "Gỗ", "color": "#D9A066"},
    {"id": "stone", "name": "Đá", "color": "#9AA5B1"},
    {"id": "glass", "name": "Kính", "color": "#A8E0F0"},
    {"id": "brick", "name": "Gạch", "color": "#C8553D"},
    {"id": "sand", "name": "Cát", "color": "#E8D27A"},
    {"id": "leaf", "name": "Lá", "color": "#3F9E4D"},
    {"id": "snow", "name": "Tuyết", "color": "#EEF4FA"},
    {"id": "flower", "name": "Hoa", "color": "#E86FA6"},
    {"id": "amethyst", "name": "Thạch anh tím", "color": "#9B6FD1"},
    {"id": "water", "name": "Nước", "color": "#3D8FD9"},
    {"id": "coral", "name": "San hô", "color": "#FF7F6E"},
    {"id": "moss", "name": "Rêu", "color": "#6B7F3A"},
    {"id": "marble", "name": "Cẩm thạch", "color": "#D8D2C8"},
    {"id": "coal", "name": "Than", "color": "#3C3C46"},
    {"id": "crystal", "name": "Pha lê", "color": "#5ED1BF"},
    {"id": "gold", "name": "Vàng", "color": "#F2C230"},
]
TOPIC_BLOCKS = {"g2-math-cd01": "stone", "g2-math-cd02": "glass", "g2-math-cd03": "brick", "g2-math-cd04": "sand",
                "g2-math-cd05": "leaf", "g2-math-cd06": "snow", "g2-math-cd07": "flower", "g2-math-cd08": "amethyst",
                "g2-math-cd09": "water", "g2-math-cd10": "coral", "g2-math-cd11": "moss", "g2-math-cd12": "marble",
                "g2-math-cd13": "coal", "g2-math-cd14": "crystal"}
RARE_BLOCK = "gold"
CREATURES = [  # original, generic animals; assigned to skills in textbook order
    ("tho", "Thỏ Bông", "#F4A6C0"), ("cu", "Cú Tròn", "#B08968"), ("ech", "Ếch Xanh", "#7BC950"),
    ("meo", "Mèo Mướp", "#F2A541"), ("rua", "Rùa Chậm", "#6FA86B"), ("vit", "Vịt Vàng", "#F2D541"),
    ("nhim", "Nhím Nhỏ", "#8D6E63"), ("soc", "Sóc Nâu", "#C77D4A"), ("cavoi", "Cá Voi Xanh", "#5B9BD5"),
    ("canhcut", "Cánh Cụt", "#4A5568"), ("cao", "Cáo Lửa", "#E8743B"), ("gau", "Gấu Mật", "#A0522D"),
    ("voi", "Voi Con", "#9AA5B1"), ("huou", "Hươu Sao", "#D9A066"), ("khi", "Khỉ Lém", "#B5651D"),
    ("ga", "Gà Con", "#F7D36B"), ("heo", "Heo Hồng", "#F2A7B5"), ("cua", "Cua Đỏ", "#E0533D"),
    ("ong", "Ong Mật", "#F2B705"), ("sutu", "Sư Tử Con", "#D99A3D"), ("haicau", "Hải Cẩu", "#7B8794"),
    ("bachtuoc", "Bạch Tuộc", "#B07CC6"), ("nguavan", "Ngựa Vằn", "#5A5A5A"), ("chimse", "Chim Sẻ", "#A47551"),
    ("bo", "Bò Sữa", "#3D3D3D"), ("chuon", "Chuồn Chuồn", "#4FB3BF"), ("ngua", "Ngựa Non", "#B5835A"),
    ("de", "Dê Râu", "#E0D6C2"), ("cuu", "Cừu Mây", "#F2EEE6"), ("lacda", "Lạc Đà", "#D2A86A"),
    ("hama", "Hà Mã", "#8E7F9E"), ("tegiac", "Tê Giác", "#8C8C8C"), ("casau", "Cá Sấu", "#5E8C4A"),
    ("chuot", "Chuột Nhắt", "#A9A9A9"), ("domdom", "Đom Đóm", "#D4E157"), ("buom", "Bướm Xinh", "#F48FB1"),
    ("ocsen", "Ốc Sên", "#C59D5F"), ("saobien", "Sao Biển", "#FF8A65"), ("cangua", "Cá Ngựa", "#FFB74D"),
    ("ho", "Hổ Con", "#F57C00"), ("cong", "Chim Công", "#2E86AB"), ("vet", "Vẹt Xanh", "#43A047"),
    ("gautruc", "Gấu Trúc", "#2F2F2F"), ("chuottui", "Chuột Túi", "#C49A6C"), ("honghac", "Hồng Hạc", "#F06292"),
    ("caheo", "Cá Heo", "#64B5F6"), ("kinhong", "Kì Nhông", "#9CCC65"),
]


def short(lesson: str) -> str:
    return lesson.rsplit("-", 1)[-1]


def pool_path(lesson: str, level: int) -> str:
    return f"pools/{short(lesson)}-L{level}.json"


def dedupe_key(q: dict) -> str:
    """Two questions are the same when type, prompt and the set of choices match (order ignored). A generator whose
    same words go with different pictures names the picture in the spec's `variant`, which build_pool adds."""
    return f"{q['type']}|{q['prompt']['text']}|{'/'.join(sorted(q.get('choices', [])))}"


def build_pool(gen: LessonGenerator, level: int, size: int, written: dict[str, str]) -> list[dict]:
    """Up to `size` questions with distinct prompts, from a seed fixed by lesson, level and version."""
    rng = random.Random(f"{gen.lesson}-L{level}-v{gen.version}")
    pool: list[dict] = []
    keys: set[str] = set()
    for n in range(1, size + 1):
        qid = f"g2m-{short(gen.lesson)}-L{level}-{n:03d}"
        for _ in range(MAX_REROLLS):
            spec = gen.make(rng, level)
            scratch: dict[str, str] = {}
            q = question(qid, spec["type"], gen.lesson, spec["skills"], level, spec["prompt"], spec["answer"],
                         spec["steps"], scratch, choices=spec.get("choices"), prompt_fig=spec.get("prompt_fig"),
                         solution_fig=spec.get("solution_fig"), source_ref=SOURCE_REF)
            key = dedupe_key(q) + (f"|{spec['variant']}" if spec.get("variant") else "")
            if key not in keys:
                keys.add(key)
                written.update(scratch)
                pool.append(q)
                break
        else:
            return pool  # question space exhausted
    return pool


def scope_topics() -> list[dict]:
    topic = load_json(DATA / "grade2" / "math" / "topic.json")
    names = {s["id"]: s["name"] for s in topic["skills"]}
    out = []
    for t in topic["topics"]:
        lessons = [les for les in t["lessons"] if les["number"] <= APP_LAST_LESSON]
        if lessons:
            out.append({**t, "lessons": lessons, "skill_names": names})
    return out


def skills_with_creatures(topics: list[dict], used: set[str]) -> list[dict]:
    order: list[str] = []
    for t in topics:
        for les in t["lessons"]:
            order += [s for s in les["skills"] if s not in order]
    if len(order) > len(CREATURES):
        raise ValueError(f"{len(order)} skills but only {len(CREATURES)} creatures")
    names = topics[0]["skill_names"] if topics else {}
    out = []
    for skill, (cid, cname, color) in zip(order, CREATURES):
        if skill in used:
            out.append({"id": skill, "name": names.get(skill, skill),
                        "creature": {"id": f"creature-{cid}", "name": cname, "color": color}})
    return out


def package_papers() -> tuple[list[dict], dict[str, dict], set[str]]:
    """The Big Challenge papers of every set: manifest refs, files by package path, image paths they use.
    Mid-term papers keep the paths they shipped with (papers/de-NN.json); later sets are prefixed with their id."""
    refs, files, images = [], {}, set()
    for challenge in CHALLENGES:
        set_refs, set_files, set_images = _papers_of(challenge["id"])
        refs, files, images = refs + set_refs, files | set_files, images | set_images
    return refs, files, images


def _papers_of(set_id: str) -> tuple[list[dict], dict[str, dict], set[str]]:
    refs, files, images = [], {}, set()
    for src in sorted((EXAMS_DIR / set_id).glob("de-*.json")):
        paper = {**load_json(src), "image_root": ""}
        path = f"papers/{src.name}" if set_id == "mid1" else f"papers/{set_id}-{src.name}"
        refs.append({"id": paper["id"], "title": paper["title"], "path": path, "total_points": paper["total_points"],
                     "set": set_id})
        files[path] = paper
        images |= {img["src"] for s in paper["sections"] for q in s["questions"]
                   for img in q["prompt"]["images"] + q["solution"]["images"]}
    return refs, files, images


def build_package(out: Path, size: int = POOL_SIZE, ledger: dict | None = None,
                  generators: dict[str, LessonGenerator] | None = None) -> tuple[dict, list[str]]:
    """Generate, validate and (if valid) write the package to `out`. Returns (manifest, errors)."""
    gens = GENERATORS if generators is None else generators
    ledger = {} if ledger is None else ledger
    errors: list[str] = []
    written: dict[str, str] = {}
    pools: dict[str, dict] = {}
    topics_out, used_skills, missing = [], set(), []
    min_pool = min(MIN_POOL, size)
    errors += [f"review ledger: {key} has unknown status {entry.get('status')!r}" for key, entry in ledger.items()
               if entry.get("status") not in REVIEW_STATUSES]
    topics = scope_topics()
    for t in topics:
        lessons_out = []
        for les in t["lessons"]:
            gen = gens.get(les["id"])
            if gen is None:
                missing.append(les["id"])
                continue
            status = ledger.get(f"{les['id']}@{gen.version}", {}).get("status", "draft")
            paths = {}
            for level in (1, 2, 3):
                try:
                    qs = build_pool(gen, level, size, written)
                except (ValueError, KeyError, TypeError) as exc:
                    errors.append(f"{les['id']} L{level}: generator failed ({exc})")
                    continue
                if len(qs) < min_pool:
                    errors.append(f"{les['id']} L{level}: only {len(qs)} distinct questions (need {min_pool})")
                path = pool_path(les["id"], level)
                paths[str(level)] = path
                pools[path] = {"schema_version": 1, "lesson": les["id"], "level": level,
                               "generator_version": gen.version, "status": status, "image_root": "",
                               "questions": qs}
            used_skills.update(les["skills"])
            lessons_out.append({"id": les["id"], "number": les["number"], "title": les["title"], "kind": les["kind"],
                                "skills": les["skills"], "generator_version": gen.version, "status": status,
                                "pools": paths})
        if lessons_out:
            topics_out.append({"id": t["id"], "number": t["number"], "title": t["title"],
                               "block_type": TOPIC_BLOCKS.get(t["id"], RARE_BLOCK), "lessons": lessons_out})
    skills = skills_with_creatures(topics, used_skills)
    paper_refs, paper_files, paper_images = package_papers()
    digest = hashlib.sha256(json.dumps(pools, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:12]
    manifest = {"schema_version": 1, "content_version": digest, "subject": "math", "grade": 2,
                "title": "Toán 2", "starter_blocks": STARTER_BLOCKS, "rare_block": RARE_BLOCK,
                "block_types": BLOCK_TYPES, "skills": skills, "topics": topics_out, "papers": paper_refs, "challenges": CHALLENGES,
                "missing_lessons": missing}
    lesson_skills = {les["id"]: set(les["skills"]) for t in topics_out for les in t["lessons"]}
    for pool in pools.values():
        for q in pool["questions"]:
            check_answer(q, errors)
            errors += [f"{q['id']}: skill {s} not taught in {q['lesson']}" for s in q["skills"]
                       if s not in lesson_skills[q["lesson"]]]
    if errors:
        return manifest, errors
    if out.exists():
        for sub in ("pools", "img", "papers"):
            shutil.rmtree(out / sub, ignore_errors=True)
    (out / "img").mkdir(parents=True, exist_ok=True)
    for name, doc in written.items():
        (out / "img" / name).write_text(doc, encoding="utf-8")
    for src in paper_images:
        shutil.copyfile(SOURCE_IMG / src, out / src)
    for path, doc in {**pools, **paper_files}.items():
        write_json(out / path, doc)
    write_json(out / "manifest.json", manifest)
    check_package(out, set(), errors)  # images and references, now that files exist
    return manifest, errors


def main() -> int:
    size = int(sys.argv[1]) if len(sys.argv) > 1 else POOL_SIZE
    ledger = load_json(REVIEW_LEDGER) if REVIEW_LEDGER.exists() else {}
    manifest, errors = build_package(PACKAGE, size, ledger)
    if errors:
        sys.stderr.write("\n".join(errors) + "\nnothing written\n")
        return 1
    lessons = sum(len(t["lessons"]) for t in manifest["topics"])
    note = f"; no generator yet for {len(manifest['missing_lessons'])} lessons" if manifest["missing_lessons"] else ""
    sys.stdout.write(f"wrote {display_path(PACKAGE)} - {len(manifest['topics'])} topics, {lessons} lessons, "
                     f"content {manifest['content_version']}{note}\n")
    world = write_world(WORLD_PATH, [t["id"] for t in manifest["topics"]])
    sys.stdout.write(f"wrote {display_path(WORLD_PATH)} - {len(world['areas'])} areas, "
                     f"{WORLD_PATH.stat().st_size // 1024} KB\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
