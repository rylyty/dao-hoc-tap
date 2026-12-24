"""Build data/grade2/english/topic.json from the Tiếng Anh 2 (Global Success) book map.

Source: assets/grade2/english/text-book/, Book map on PDF p.5-6 (printed p.4-5).
Unit titles, phonics, vocabulary, sentence patterns and pages are transcribed. Grouping units
into four blocks (one per Review) and the semester split after Unit 8 are this project's choices.

Usage: python tools/build_topics_en.py [output_path]
"""
from __future__ import annotations

import sys
from pathlib import Path

from content_common import DATA, check_increasing, finish

DEFAULT_OUT = DATA / "grade2" / "english" / "topic.json"
PDF_PAGE_OFFSET = 1
SEMESTER_1_LAST_UNIT = 8

# (unit, title, phonics, vocabulary, sentence patterns, page); "fun" / "review" rows carry (number, page).
BOOK = [
    ("unit", 1, "At my birthday party", "p", ["pasta", "popcorn", "pizza"], ["The popcorn is yummy."], 6),
    ("unit", 2, "In the backyard", "k", ["kite", "bike", "kitten"], ["Is she flying a kite?", "Yes, she is. / No, she isn't."], 9),
    ("fun", 1, 12),
    ("unit", 3, "At the seaside", "s", ["sail", "sand", "sea"], ["Let's look at the sea!"], 14),
    ("unit", 4, "In the countryside", "r", ["rainbow", "river", "road"], ["What can you see?", "I can see a rainbow."], 17),
    ("review", 1, 20),
    ("unit", 5, "In the classroom", "q", ["question", "square", "quiz"], ["What's he doing?", "He's doing a quiz."], 23),
    ("unit", 6, "On the farm", "x", ["box", "fox", "ox"], ["Is there a fox?", "Yes, there is. / No, there isn't."], 26),
    ("fun", 2, 29),
    ("unit", 7, "In the kitchen", "j", ["juice", "jelly", "jam"], ["Pass me the jam, please.", "Here you are."], 31),
    ("unit", 8, "In the village", "v", ["village", "van", "volleyball"], ["Can you draw a van?", "Yes, I can. / No, I can't."], 34),
    ("review", 2, 37),
    ("unit", 9, "In the grocery store", "y", ["yogurt", "yams", "yo-yos"], ["What do you want?", "I want some yams."], 40),
    ("unit", 10, "At the zoo", "z", ["zoo", "zebu", "zebra"], ["Do you like the zoo?", "Yes, I do. / No, I don't."], 43),
    ("fun", 3, 46),
    ("unit", 11, "In the playground", "i", ["sliding", "riding", "driving"], ["They're driving cars."], 48),
    ("unit", 12, "At the café", "a", ["grapes", "cake", "table"], ["The cake is on the table.", "The grapes are on the table."], 51),
    ("review", 3, 54),
    ("unit", 13, "In the maths class", "n", ["eleven", "thirteen", "fourteen", "fifteen"], ["What number is it?", "It's eleven."], 57),
    ("unit", 14, "At home", "er", ["brother", "sister", "grandmother"], ["How old is your brother?", "He's nineteen."], 60),
    ("fun", 4, 63),
    ("unit", 15, "In the clothes shop", "sh", ["shirts", "shoes", "shorts"], ["Where are the shoes?", "Over there."], 65),
    ("unit", 16, "At the campsite", "t", ["tent", "teapot", "blanket"], ["Is the blanket near the tent?", "No, it isn't. It's in the tent."], 68),
    ("review", 4, 71),
]
GLOSSARY_PAGE = 74


def unit_entry(row: tuple) -> dict:
    _, n, title, phonics, vocab, patterns, page = row
    return {
        "id": f"g2-en-u{n:02d}", "number": n, "title": title, "kind": "unit",
        "semester": 1 if n <= SEMESTER_1_LAST_UNIT else 2,
        "page": page, "pdf_page": page + PDF_PAGE_OFFSET,
        "phonics": phonics, "vocabulary": vocab, "sentence_patterns": patterns,
        "skills": [f"phonics-{phonics}", f"vocab-u{n:02d}", f"pattern-u{n:02d}"],
    }


def build() -> dict:
    blocks: list[dict] = [{"lessons": []}]
    for row in BOOK:
        block = blocks[-1]
        if row[0] == "unit":
            block["lessons"].append(unit_entry(row))
            continue
        kind, n, page = row
        units = [les["number"] for les in block["lessons"] if les["kind"] == "unit"]
        covers = units[-2:] if kind == "fun" else units
        block["lessons"].append({
            "id": f"g2-en-{kind}{n}", "number": n, "title": f"{'Fun time' if kind == 'fun' else 'Review'} {n}",
            "kind": "fun-time" if kind == "fun" else "review", "page": page, "pdf_page": page + PDF_PAGE_OFFSET,
            "covers_units": covers,
            "skills": [s for les in block["lessons"] if les.get("kind") == "unit" and les["number"] in covers for s in les["skills"]],
        })
        if kind == "review":
            blocks.append({"lessons": []})
    blocks = [b for b in blocks if b["lessons"]]
    topics = []
    for i, b in enumerate(blocks, 1):
        units = [les for les in b["lessons"] if les["kind"] == "unit"]
        topics.append({
            "id": f"g2-en-block{i}", "number": i, "title": f"Units {units[0]['number']}–{units[-1]['number']}",
            "semester": units[0]["semester"], "page": b["lessons"][0]["page"], "lessons": b["lessons"],
        })
    units = [les for t in topics for les in t["lessons"] if les["kind"] == "unit"]
    skills = [{"id": f"phonics-{u['phonics']}", "strand": "phonics", "name": f"Phonics /{u['phonics']}/"} for u in units]
    skills += [{"id": f"vocab-u{u['number']:02d}", "strand": "vocabulary", "name": ", ".join(u["vocabulary"])} for u in units]
    skills += [{"id": f"pattern-u{u['number']:02d}", "strand": "sentence_patterns", "name": " ".join(u["sentence_patterns"])} for u in units]
    return {
        "schema_version": 1, "subject": "english", "grade": 2, "curriculum": "CTGDPT 2018",
        "book": {"title": "Tiếng Anh 2", "series": "Global Success", "publisher": "Nhà xuất bản Giáo dục Việt Nam",
                 "volumes": [{"volume": 1, "semester": None, "file": "assets/grade2/english/text-book/SGK – Tiếng Anh 2 – Chương trình mới.pdf", "pdf_page_offset": PDF_PAGE_OFFSET}],
                 "glossary_page": GLOSSARY_PAGE},
        "strands": [{"id": "phonics", "name": "Phonics"}, {"id": "vocabulary", "name": "Vocabulary"}, {"id": "sentence_patterns", "name": "Sentence patterns"}],
        "skills": skills,
        "topics": topics,
    }


def validate(data: dict) -> list[str]:
    lessons = [les for t in data["topics"] for les in t["lessons"]]
    units = [les["number"] for les in lessons if les["kind"] == "unit"]
    errors = [] if units == list(range(1, 17)) else [f"units not 1..16: {units}"]
    errors += check_increasing([les["page"] for les in lessons] + [GLOSSARY_PAGE], "pages")
    ids = [s["id"] for s in data["skills"]]
    errors += [f"duplicate skill id: {s}" for s in sorted({s for s in ids if ids.count(s) > 1})]
    return errors


def main() -> int:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    data = build()
    return finish(out, data, validate(data), f"{len(data['topics'])} blocks, 16 units, {len(data['skills'])} skills")


if __name__ == "__main__":
    sys.exit(main())
