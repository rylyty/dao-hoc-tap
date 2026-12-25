"""Generators for Toán 2, topic 14: Ôn tập cuối năm (Bài 68–75).

Each lesson reviews earlier lessons through topic 7's `review`: it asks their questions at the same level and keeps
only those whose skills all belong to the review lesson. The sources are the lessons that teach those skills.
"""
from __future__ import annotations

from generators.cd07 import L, review

review(L(68), [49, 50, 51, 52, 53])
review(L(69), [13, 14, 19, 20, 21, 22, 23, 24])
review(L(70), [59, 60, 61, 62])
review(L(71), [38, 39, 40, 42, 43, 44])
review(L(72), [26, 28, 46, 47])
review(L(73), [15, 16, 17, 18, 29, 30, 31, 32, 55, 56, 57])
review(L(74), [64, 65, 66])
review(L(75), [26, 40, 51, 55, 60, 62])
