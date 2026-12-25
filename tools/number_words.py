"""Vietnamese words for numbers 0–1000, as Toán 2 reads them ("ba trăm linh năm", "hai mươi mốt", "mười lăm").

A ones digit 4 after "mươi" is read "tư" or "bốn" by different books; `has_two_readings` lets question generators
avoid such numbers instead of picking one reading.
"""
from __future__ import annotations

DIGITS = ("không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín")


def _tens_and_ones(n: int) -> str:
    tens, ones = divmod(n, 10)
    if tens == 0:
        return DIGITS[ones]
    head = "mười" if tens == 1 else f"{DIGITS[tens]} mươi"
    if ones == 0:
        return head
    tail = "lăm" if ones == 5 else "mốt" if ones == 1 and tens >= 2 else DIGITS[ones]
    return f"{head} {tail}"


def number_words(n: int) -> str:
    if not 0 <= n <= 1000:
        raise ValueError(f"number_words covers 0–1000, got {n}")
    if n == 1000:
        return "một nghìn"
    hundreds, rest = divmod(n, 100)
    if hundreds == 0:
        return _tens_and_ones(rest)
    head = f"{DIGITS[hundreds]} trăm"
    if rest == 0:
        return head
    if rest < 10:
        return f"{head} linh {DIGITS[rest]}"
    return f"{head} {_tens_and_ones(rest)}"


def has_two_readings(n: int) -> bool:
    """True when the last two digits are 24, 34, …, 94 ("tư" or "bốn")."""
    return n % 10 == 4 and n // 10 % 10 >= 2
