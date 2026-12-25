"""Prompt pictures shown before he answers must not contain the answer (text or alt description)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import svgkit as S  # noqa: E402


def texts(doc: str) -> list[str]:
    """Visible text nodes plus the title and description."""
    return re.findall(r"<text[^>]*>([^<]*)</text>", doc) + re.findall(r"<(?:title|desc)[^>]*>([^<]*)</", doc)


def test_place_value_hidden_shows_rods_without_the_number() -> None:
    doc, _, _ = S.place_value("t", 5, 5, solved=False)
    assert doc.count("<rect") > 10
    assert not any("55" in t or "chục" in t for t in texts(doc))


def test_number_line_hidden_puts_a_question_mark_on_the_answer() -> None:
    doc, _, _ = S.number_line("t", 41, 42, solved=False)
    shown = texts(doc)
    assert "?" in shown and "41" in shown
    assert not any(re.search(r"\b42\b", t) for t in shown)


def test_column_arith_hidden_leaves_the_result_blank() -> None:
    doc, _, _ = S.column_arith("t", [(34, "+", 25)], solved=False)
    assert not any("59" in t for t in texts(doc))
    assert "34" in texts(doc) and "25" in texts(doc)


def test_term_labels_asking_one_part_hides_every_name() -> None:
    doc, _, _ = S.term_labels("t", 30, "+", 12, ask=2)
    shown = " ".join(texts(doc))
    assert "42" in shown and "?" in shown
    assert not re.search(r"Số hạng|Tổng|số hạng|tổng", shown)
