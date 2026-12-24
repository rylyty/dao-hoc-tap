"""Review question generators by sampling, and record the verdict in data/review.json.

  python tools/review_samples.py                      # write data/review/*.preview.html + index.html
  python tools/review_samples.py mark <lesson> <status> [note]
      status: reviewed | needs-fix | draft  (recorded for the lesson's current generator version)

Reviewing a generator means reading ~10 sample questions per level, not every question. The verdict is keyed
by generator version, so changing a generator (and bumping its version) sends it back to draft.
Then rebuild the content package so pools carry the new status.
"""
from __future__ import annotations

import sys
from html import escape
from pathlib import Path

from build_content_package import PACKAGE, REVIEW_LEDGER
from content_common import DATA, display_path, load_json, write_json
from generators import GENERATORS
from preview_questions import CSS, article

STATUSES = ("reviewed", "needs-fix", "draft")
OUT = DATA / "review"


def mark(ledger_path: Path, lesson: str, status: str, note: str) -> dict:
    if status not in STATUSES:
        raise ValueError(f"status must be one of {STATUSES}, got {status!r}")
    if lesson not in GENERATORS:
        raise ValueError(f"no generator for lesson {lesson!r}")
    ledger = load_json(ledger_path) if ledger_path.exists() else {}
    ledger[f"{lesson}@{GENERATORS[lesson].version}"] = {"status": status, "note": note}
    write_json(ledger_path, dict(sorted(ledger.items())))
    return ledger


def page(title: str, meta: str, body: str) -> str:
    return (f"<!doctype html><html lang='vi'><meta charset='utf-8'><title>{escape(title)}</title><style>{CSS}</style>"
            f"<h1>{escape(title)}</h1><p class='meta'>{escape(meta)}</p>{body}</html>\n")


def write_samples(pkg_dir: Path, out_dir: Path, per_pool: int = 10) -> list[Path]:
    """One page of `per_pool` evenly spread samples per lesson and level, plus an index. Returns the pages."""
    manifest = load_json(pkg_dir / "manifest.json")
    out_dir.mkdir(parents=True, exist_ok=True)
    written, rows = [], []
    for topic in manifest["topics"]:
        for les in topic["lessons"]:
            links = []
            for level, rel in sorted(les["pools"].items()):
                pool = load_json(pkg_dir / rel)
                qs = pool["questions"]
                step = max(1, len(qs) // per_pool)
                sample = qs[::step][:per_pool]
                path = out_dir / f"{Path(rel).stem}.preview.html"
                body = "".join(article(q, pkg_dir / pool["image_root"], out_dir) for q in sample)
                path.write_text(page(f"{les['title']} – mức {level}",
                                     f"{les['id']} · {len(sample)} of {len(qs)} questions · {pool['status']}", body),
                                encoding="utf-8")
                written.append(path)
                links.append(f"<a href='{path.name}'>mức {level}</a>")
            rows.append(f"<tr><td>{escape(les['id'])}</td><td>{escape(les['title'])}</td><td>{escape(les['status'])}</td>"
                        f"<td>{' · '.join(links)}</td></tr>")
    howto = ("<p>Đọc các câu mẫu rồi ghi kết quả: <code>python tools/review_samples.py mark &lt;lesson&gt; reviewed|needs-fix "
             "\"ghi chú\"</code>, sau đó chạy lại <code>python tools/build_content_package.py</code>.</p>")
    index = out_dir / "index.html"
    index.write_text(page("Duyệt câu hỏi – Toán 2", f"content {manifest['content_version']}",
                          howto + "<table><tr><th>Bài</th><th>Tên</th><th>Trạng thái</th><th>Mẫu</th></tr>"
                          + "".join(rows) + "</table>"), encoding="utf-8")
    written.append(index)
    return written


def main(argv: list[str]) -> int:
    if argv[:1] == ["mark"]:
        if len(argv) not in (3, 4):
            sys.stderr.write(__doc__)
            return 2
        try:
            mark(REVIEW_LEDGER, argv[1], argv[2], argv[3] if len(argv) == 4 else "")
        except ValueError as exc:
            sys.stderr.write(f"{exc}\n")
            return 1
        sys.stdout.write(f"recorded {argv[1]}: {argv[2]} in {display_path(REVIEW_LEDGER)}; rebuild the package\n")
        return 0
    if not (PACKAGE / "manifest.json").exists():
        sys.stderr.write("no content package; run python tools/build_content_package.py first\n")
        return 1
    pages = write_samples(PACKAGE, OUT)
    sys.stdout.write(f"wrote {len(pages)} pages to {display_path(OUT)}; open index.html\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
