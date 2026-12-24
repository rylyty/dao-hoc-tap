"""Render a question bank or an exam paper JSON as a static HTML page for teacher review.

Usage: python tools/preview_questions.py data/grade2/math/questions/cd02.json
       python tools/preview_questions.py data/grade2/math/exams/mid1/de-01.json
Writes <file>.preview.html next to the input; open it in a browser.
"""
from __future__ import annotations

import os
import sys
from html import escape
from pathlib import Path

from content_common import ROOT, display_path, load_json

TYPE_LABEL = {"multiple_choice": "Chọn một đáp án", "multiple_response": "Chọn nhiều đáp án", "gapfill": "Điền số"}
CSS = """
body{font-family:'Be Vietnam Pro','Segoe UI',Arial,sans-serif;background:#f4efe4;color:#1F2A44;margin:0;padding:32px}
h1{font-size:26px;margin:0 0 4px} h2{font-size:20px;margin:28px 0 12px} .meta{color:#5B6478;margin:0 0 24px}
article{background:#fff;border:1px solid #E7DCC6;border-radius:10px;padding:20px 24px;margin:0 0 20px;max-width:760px}
.tag{font:600 12px/1 ui-monospace,Consolas,monospace;color:#5B6478;letter-spacing:.02em}
.prompt{font-size:19px;font-weight:600;margin:10px 0}
ol.choices{padding-left:22px} ol.choices li.ok{color:#15803D;font-weight:700}
.answer{background:#ECFDF3;border-radius:6px;padding:6px 10px;display:inline-block;font-weight:700;color:#15803D}
details{margin-top:12px} summary{cursor:pointer;font-weight:700}
img{max-width:100%;height:auto;display:block;margin:10px 0}
.draft{color:#B45309;font-weight:700}
"""


def image_url(target: Path, page_dir: Path) -> str:
    try:
        return Path(os.path.relpath(target, page_dir)).as_posix()
    except ValueError:  # different drive on Windows
        return target.resolve().as_uri()


def images(imgs: list[dict], base: Path, page_dir: Path) -> str:
    return "".join(
        f'<img src="{escape(image_url(base / i["src"], page_dir))}" alt="{escape(i["alt"])}" '
        f'width="{int(i["width"])}" height="{int(i["height"])}">' for i in imgs)


def answer_html(q: dict) -> str:
    if q["type"] == "gapfill":
        return '<span class="answer">' + " · ".join(escape(a) for a in q["answer"]) + "</span>"
    keys = q["answer"] if isinstance(q["answer"], list) else [q["answer"]]
    return '<span class="answer">' + ", ".join(escape(q["choices"][k]) for k in keys) + "</span>"


def article(q: dict, base: Path, page_dir: Path) -> str:
    keys = set(q["answer"] if isinstance(q["answer"], list) else [q["answer"]]) if "choices" in q else set()
    choices = ""
    if "choices" in q:
        choices = "<ol class='choices' type='A'>" + "".join(
            f"<li{' class=ok' if i in keys else ''}>{escape(c)}</li>" for i, c in enumerate(q["choices"])) + "</ol>"
    steps = "".join(f"<li>{escape(s)}</li>" for s in q["solution"]["steps"])
    qid = escape(q["id"])
    points = f" · {q['points']:g} điểm" if "points" in q else ""
    return (f"<article id='{qid}'><div class='tag'>{qid} · {escape(q['lesson'])} · {escape(', '.join(q['skills']))} · "
            f"mức {escape(str(q['difficulty']))} · {escape(TYPE_LABEL.get(q['type'], q['type']))} · <span class='draft'>{escape(q['status'])}</span>{points}</div>"
            f"<p class='prompt'>{escape(q['prompt']['text'])}</p>{images(q['prompt']['images'], base, page_dir)}{choices}"
            f"<details><summary>Đáp án & lời giải</summary><p>Đáp án: {answer_html(q)}</p><ol>{steps}</ol>"
            f"{images(q['solution']['images'], base, page_dir)}</details></article>")


def main() -> int:
    if len(sys.argv) != 2:
        sys.stderr.write(__doc__)
        return 2
    bank_path = Path(sys.argv[1]).resolve()
    bank = load_json(bank_path)
    base = ROOT / bank["image_root"]
    out = bank_path.with_suffix(".preview.html")
    if "sections" in bank:  # exam paper
        title = bank["title"]
        meta = f"Thời gian {bank['duration_min']} phút · {bank['total_points']:g} điểm"
        body = "".join(f"<h2>{escape(s['title'])}</h2>" + "".join(article(q, base, out.parent) for q in s["questions"])
                       for s in bank["sections"])
        count = sum(len(s["questions"]) for s in bank["sections"])
    else:
        title, meta = bank["topic"], ""
        body = "".join(article(q, base, out.parent) for q in bank["questions"])
        count = len(bank["questions"])
    meta = " · ".join(m for m in (meta, f"{count} câu hỏi", "bản nháp, cần giáo viên duyệt") if m)
    out.write_text(f"<!doctype html><html lang='vi'><meta charset='utf-8'><title>{escape(title)} – xem trước</title>"
                   f"<style>{CSS}</style><h1>{escape(title)}</h1><p class='meta'>{escape(meta)}</p>{body}</html>\n", encoding="utf-8")
    sys.stdout.write(f"wrote {display_path(out)}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
