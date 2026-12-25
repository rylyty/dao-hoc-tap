"""Vietnamese number words as Toán 2 reads them."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from number_words import has_two_readings, number_words  # noqa: E402


@pytest.mark.parametrize("n, words", [
    (0, "không"), (7, "bảy"), (10, "mười"), (11, "mười một"), (15, "mười lăm"), (20, "hai mươi"),
    (21, "hai mươi mốt"), (25, "hai mươi lăm"), (55, "năm mươi lăm"), (100, "một trăm"), (105, "một trăm linh năm"),
    (101, "một trăm linh một"), (110, "một trăm mười"), (115, "một trăm mười lăm"), (341, "ba trăm bốn mươi mốt"),
    (999, "chín trăm chín mươi chín"), (1000, "một nghìn")])
def test_reads_numbers_like_the_textbook(n: int, words: str) -> None:
    assert number_words(n) == words


def test_flags_numbers_with_two_accepted_readings() -> None:
    assert has_two_readings(24) and has_two_readings(394)
    assert not has_two_readings(14) and not has_two_readings(304) and not has_two_readings(40)


@pytest.mark.parametrize("n", [-1, 1001])
def test_refuses_numbers_outside_grade_2(n: int) -> None:
    with pytest.raises(ValueError):
        number_words(n)
