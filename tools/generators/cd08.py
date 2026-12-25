"""Generators for Toán 2, topic 8: Phép nhân, phép chia (Bài 37–45).

The textbook's convention: 2 × 3 means "2 được lấy 3 lần" = 2 + 2 + 2; 6 : 2 = 3. Tables of 2 and 5 only, so every
number stays within 50. A spec's `facts` lists (a, op, b, result) with op "×" or ":", for the tests; the package
ignores it.
"""
from __future__ import annotations

import random

import svg_groups as G
from generators import register
from question_kit import mc_numbers, sign_of

CONCEPT_X, TERMS_X = "multiplication-concept", "multiplication-terms"
TABLE_X = {2: "times-table-2", 5: "times-table-5"}
CONCEPT_D, TERMS_D = "division-concept", "division-terms"
TABLE_D = {2: "division-table-2", 5: "division-table-5"}
HOLDERS = [("hộp", "cái bánh"), ("đĩa", "quả cam"), ("bó", "bông hoa"), ("túi", "viên bi"), ("lọ", "cái kẹo")]
SPECIAL = {2: [("con gà", "cái chân"), ("đôi đũa", "chiếc đũa")], 5: [("bàn tay", "ngón tay"), ("ngôi sao", "cánh")]}


def repeated(a: int, b: int) -> str:
    return " + ".join([str(a)] * b)


def groups_fig(a: int, b: int) -> dict:
    return dict(prompt_fig=lambda s: G.equal_groups(s, a, b), solution_fig=lambda s: G.equal_groups(s, a, b, True),
                variant=f"x{a}-{b}")


def share_fig(total: int, b: int) -> dict:
    return dict(prompt_fig=lambda s: G.share(s, total, b), solution_fig=lambda s: G.share(s, total, b, True),
                variant=f"d{total}-{b}")


# ── Multiplication ──────────────────────────────────────────────────────────
def x_fact(rng: random.Random, table: int | None) -> tuple[int, int]:
    """(a, b) for a × b: a is the table number, or 2–5 when learning the idea."""
    return (table, rng.randint(1, 10)) if table else (rng.randint(2, 5), rng.randint(2, 6))


def x_picture(rng: random.Random, table: int | None, skill: str) -> dict:
    a, b = x_fact(rng, table)
    b = max(b, 2)
    r = a * b
    steps = [f"Có {b} đĩa, mỗi đĩa {a} quả: {a} được lấy {b} lần.", f"{a} × {b} = {repeated(a, b)} = {r}."]
    facts = [(a, "×", b, r)]
    roll = rng.randrange(3)
    if roll == 2:
        return dict(skills=[skill], type="gapfill", prompt=f"Nhìn hình rồi tính: {a} × {b} = [ ]", answer=[str(r)],
                    steps=steps, facts=facts, **groups_fig(a, b))
    if roll == 1:
        return dict(skills=[skill], type="gapfill", prompt="Viết phép nhân theo hình: [ ] × [ ] = [ ].",
                    answer=[str(a), str(b), str(r)], steps=steps, facts=facts, **groups_fig(a, b))
    return dict(skills=[skill], type="gapfill", prompt=f"Mỗi đĩa có {a} quả, có {b} đĩa. Có tất cả [ ] quả.",
                answer=[str(r)], steps=steps, facts=facts, **groups_fig(a, b))


def x_practice(rng: random.Random, table: int | None, skill: str) -> dict:
    a, b = x_fact(rng, table)
    r = a * b
    facts = [(a, "×", b, r)]
    roll = rng.randrange(4)
    if roll == 0 and b >= 2:
        return dict(skills=[skill], type="gapfill", prompt=f"{repeated(a, b)} = [ ] × [ ]", answer=[str(a), str(b)],
                    steps=[f"{a} được lấy {b} lần.", f"{repeated(a, b)} = {a} × {b}."], facts=facts)
    if roll == 1:
        # Only Bài 39–40 teach tables (of 2 and 5); before that the child counts the repeated sum.
        hint = f"Nhẩm bảng nhân {a}: {a} × {b} = {r}." if table else f"{repeated(a, b)} = {r}: có {b} số {a}."
        return dict(skills=[skill], type="gapfill", prompt=f"{a} × [ ] = {r}", answer=[str(b)],
                    steps=[hint, f"Số cần điền là {b}."], facts=facts)
    if roll == 2:
        other = r + rng.choice([-3, -2, -1, 1, 2, 3])
        if other <= 0:
            other = r + 2
        sign = sign_of(r, other)
        return dict(skills=[skill], type="gapfill", prompt=f"Điền dấu >, <, = : {a} × {b} [ ] {other}", answer=[sign],
                    steps=[f"{a} × {b} = {r}.", f"{r} {sign} {other}."], facts=facts)
    choices, answer = mc_numbers(rng, r, [a * (b + 1), a * (b - 1), a + b])
    return dict(skills=[skill], type="multiple_choice", prompt=f"{a} × {b} = ?", choices=choices, answer=answer, steps=[f"{a} × {b} = {repeated(a, b)} = {r}." if b >= 2 else f"{a} × 1 = {a}."],
                facts=facts)


def x_word(rng: random.Random, table: int | None, skill: str) -> dict:
    a, b = x_fact(rng, table)
    b = max(b, 2)
    r = a * b
    holder, item = rng.choice(SPECIAL.get(a, []) + HOLDERS) if a in SPECIAL and rng.random() < .5 else rng.choice(HOLDERS)
    return dict(skills=[skill], type="gapfill",
                prompt=f"Mỗi {holder} có {a} {item}. Hỏi {b} {holder} có tất cả bao nhiêu {item}? Trả lời: [ ] {item}.",
                answer=[str(r)], facts=[(a, "×", b, r)],
                steps=[f"{a} {item} được lấy {b} lần.", f"{a} × {b} = {r}.", f"Đáp số: {r} {item}."])


def x_terms(rng: random.Random, level: int) -> dict:
    a, b = x_fact(rng, rng.choice([2, 5]))
    r = a * b
    facts = [(a, "×", b, r)]
    if level == 1:
        a, b = x_fact(rng, None)
        r = a * b
        steps = [f"Có {b} đĩa, mỗi đĩa {a} quả: {a} × {b} = {r}.", f"Thừa số là {a} và {b}, tích là {r}."]
        if rng.random() < .5:
            return dict(skills=[TERMS_X], type="gapfill", prompt=f"Hình bên có {b} đĩa, mỗi đĩa {a} quả. Tích của {a} và {b} là [ ].",
                        answer=[str(r)], facts=[(a, "×", b, r)], steps=steps, **groups_fig(a, b))
        return dict(skills=[TERMS_X], type="gapfill", prompt=f"Viết phép nhân theo hình: [ ] × [ ] = [ ]. Tích là [ ].",
                    answer=[str(a), str(b), str(r), str(r)], facts=[(a, "×", b, r)], steps=steps, **groups_fig(a, b))
    if level == 2 and rng.random() < .5:
        # only a number with one role: in 5 × 1 = 5 the 5 is both a factor and the product
        roles = [(n, w) for n, w in ((a, "thừa số"), (b, "thừa số"), (r, "tích")) if [a, b, r].count(n) == 1]
        number, role = rng.choice(roles)
        word = (str(number), role)
        choices = ["thừa số", "tích"]
        return dict(skills=[TERMS_X], type="multiple_choice", prompt=f"Trong phép nhân {a} × {b} = {r}, số {word[0]} gọi là gì?",
                    choices=choices, answer=choices.index(word[1]), facts=facts,
                    steps=[f"Trong {a} × {b} = {r}: {a} và {b} là thừa số, {r} là tích.", f"Số {word[0]} là {word[1]}."])
    if level == 2:
        return dict(skills=[TERMS_X], type="gapfill", prompt=f"Hai thừa số là {a} và {b}. Tích là [ ].", answer=[str(r)],
                    facts=facts, steps=[f"Tích = {a} × {b} = {r}."])
    return dict(skills=[TERMS_X], type="gapfill", prompt=f"Tích là {r}, một thừa số là {a}. Thừa số kia là [ ].",
                answer=[str(b)], facts=facts, steps=[f"{a} × [ ] = {r}.", f"Nhẩm bảng nhân {a}: {a} × {b} = {r}.", f"Thừa số kia là {b}."])


# ── Division ────────────────────────────────────────────────────────────────
def d_fact(rng: random.Random, table: int | None) -> tuple[int, int, int]:
    """(total, divisor, quotient)."""
    if table:
        q = rng.randint(1, 10)
        return table * q, table, q
    b, q = rng.randint(2, 5), rng.randint(2, 5)  # q is also a group size in the grouping story, never 1
    return b * q, b, q


def d_picture(rng: random.Random, table: int | None, skill: str) -> dict:
    total, b, q = d_fact(rng, table)
    facts = [(total, ":", b, q)]
    steps = [f"Chia đều {total} quả vào {b} đĩa.", f"{total} : {b} = {q}, mỗi đĩa {q} quả."]
    if rng.random() < .5:
        return dict(skills=[skill], type="gapfill", prompt=f"Chia đều {total} quả vào {b} đĩa. Mỗi đĩa có [ ] quả.",
                    answer=[str(q)], steps=steps, facts=facts, **share_fig(total, b))
    return dict(skills=[skill], type="gapfill", prompt="Viết phép chia theo hình: [ ] : [ ] = [ ].",
                answer=[str(total), str(b), str(q)], steps=steps, facts=facts, **share_fig(total, b))


def d_practice(rng: random.Random, table: int | None, skill: str) -> dict:
    total, b, q = d_fact(rng, table)
    facts = [(total, ":", b, q)]
    roll = rng.randrange(4)
    if roll == 0:
        return dict(skills=[skill], type="gapfill", prompt=f"Từ {b} × {q} = {total}, ta có {total} : {b} = [ ].",
                    answer=[str(q)], facts=facts,
                    steps=[f"Lấy tích chia cho một thừa số thì được thừa số kia.", f"{total} : {b} = {q}."])
    if roll == 1:
        return dict(skills=[skill], type="gapfill", prompt=f"[ ] : {b} = {q}", answer=[str(total)], facts=facts,
                    steps=[f"Số cần tìm chia cho {b} được {q}.", f"{b} × {q} = {total}, vậy {total} : {b} = {q}."])
    if roll == 2:
        other = q + rng.choice([-2, -1, 1, 2])
        other = other if other > 0 else q + 1
        sign = sign_of(q, other)
        return dict(skills=[skill], type="gapfill", prompt=f"Điền dấu >, <, = : {total} : {b} [ ] {other}", answer=[sign],
                    facts=facts, steps=[f"{total} : {b} = {q}.", f"{q} {sign} {other}."])
    choices, answer = mc_numbers(rng, q, [q + 1, q - 1, total - b])
    return dict(skills=[skill], type="multiple_choice", prompt=f"{total} : {b} = ?", choices=choices, answer=answer, facts=facts, steps=[f"Nhẩm: {b} × {q} = {total}.", f"Vậy {total} : {b} = {q}."])


def d_word(rng: random.Random, table: int | None, skill: str) -> dict:
    total, b, q = d_fact(rng, table)
    holder, item = rng.choice(HOLDERS)
    if rng.random() < .5:
        return dict(skills=[skill], type="gapfill", facts=[(total, ":", b, q)],
                    prompt=f"Có {total} {item} chia đều vào {b} {holder}. Hỏi mỗi {holder} có bao nhiêu {item}? Trả lời: [ ] {item}.",
                    answer=[str(q)], steps=[f"Chia đều {total} {item} thành {b} phần.", f"{total} : {b} = {q}.", f"Đáp số: {q} {item}."])
    return dict(skills=[skill], type="gapfill", facts=[(total, ":", q, b)] if not table else [(total, ":", b, q)],
                **_grouping(total, b, q, holder, item, table))


def _grouping(total: int, b: int, q: int, holder: str, item: str, table: int | None) -> dict:
    """"Put `per` in each holder: how many holders?" — the divisor is the group size."""
    per, count = (b, q) if table else (q, b)
    return dict(prompt=f"Có {total} {item}, xếp mỗi {holder} {per} {item}. Hỏi xếp được bao nhiêu {holder}? Trả lời: [ ] {holder}.",
                answer=[str(count)], steps=[f"Mỗi {holder} {per} {item}.", f"{total} : {per} = {count}.", f"Đáp số: {count} {holder}."])


def d_terms(rng: random.Random, level: int) -> dict:
    total, b, q = d_fact(rng, rng.choice([2, 5]))
    facts = [(total, ":", b, q)]
    if level == 1:
        return dict(skills=[TERMS_D], type="gapfill", prompt=f"Chia đều {total} quả vào {b} đĩa. Phép chia {total} : {b} có thương là [ ].",
                    answer=[str(q)], facts=facts, steps=[f"{total} : {b} = {q}.", f"Thương là {q}."], **share_fig(total, b))
    if level == 2 and rng.random() < .5:
        names = {str(total): "số bị chia", str(b): "số chia", str(q): "thương"}
        if len(names) < 3:
            return dict(skills=[TERMS_D], type="gapfill", prompt=f"Số bị chia là {total}, số chia là {b}. Thương là [ ].",
                        answer=[str(q)], facts=facts, steps=[f"Thương = {total} : {b} = {q}."])
        number = rng.choice(list(names))
        choices = ["số bị chia", "số chia", "thương"]
        return dict(skills=[TERMS_D], type="multiple_choice", prompt=f"Trong phép chia {total} : {b} = {q}, số {number} gọi là gì?",
                    choices=choices, answer=choices.index(names[number]), facts=facts,
                    steps=[f"Trong {total} : {b} = {q}: {total} là số bị chia, {b} là số chia, {q} là thương.",
                           f"Số {number} là {names[number]}."])
    if level == 2:
        return dict(skills=[TERMS_D], type="gapfill", prompt=f"Số bị chia là {total}, số chia là {b}. Thương là [ ].",
                    answer=[str(q)], facts=facts, steps=[f"Thương = {total} : {b} = {q}."])
    return dict(skills=[TERMS_D], type="gapfill", prompt=f"Thương là {q}, số chia là {b}. Số bị chia là [ ].",
                answer=[str(total)], facts=facts, steps=[f"[ ] : {b} = {q}.", f"{b} × {q} = {total}.", f"Số bị chia là {total}."])


# ── Lessons ─────────────────────────────────────────────────────────────────
def mult_levels(table: int | None, skill: str) -> dict:
    return {1: lambda rng: x_picture(rng, table, skill), 2: lambda rng: x_practice(rng, table, skill),
            3: lambda rng: x_word(rng, table, skill)}


def div_levels(table: int | None, skill: str) -> dict:
    return {1: lambda rng: d_picture(rng, table, skill), 2: lambda rng: d_practice(rng, table, skill),
            3: lambda rng: d_word(rng, table, skill)}


def review_levels() -> dict:
    lessons = [mult_levels(None, CONCEPT_X), mult_levels(2, TABLE_X[2]), mult_levels(5, TABLE_X[5]),
               div_levels(None, CONCEPT_D), div_levels(2, TABLE_D[2]), div_levels(5, TABLE_D[5])]
    terms = [lambda rng, lv: x_terms(rng, lv), lambda rng, lv: d_terms(rng, lv)]

    def pick(level: int):
        def make(rng: random.Random) -> dict:
            if rng.random() < .2:
                return rng.choice(terms)(rng, level)
            return rng.choice(lessons)[level](rng)
        return make
    return {lv: pick(lv) for lv in (1, 2, 3)}


register("g2-math-b37", 1, mult_levels(None, CONCEPT_X))
register("g2-math-b38", 1, {lv: (lambda lv: lambda rng: x_terms(rng, lv))(lv) for lv in (1, 2, 3)})
register("g2-math-b39", 1, mult_levels(2, TABLE_X[2]))
register("g2-math-b40", 1, mult_levels(5, TABLE_X[5]))
register("g2-math-b41", 1, div_levels(None, CONCEPT_D))
register("g2-math-b42", 1, {lv: (lambda lv: lambda rng: d_terms(rng, lv))(lv) for lv in (1, 2, 3)})
register("g2-math-b43", 1, div_levels(2, TABLE_D[2]))
register("g2-math-b44", 1, div_levels(5, TABLE_D[5]))
register("g2-math-b45", 1, review_levels())
