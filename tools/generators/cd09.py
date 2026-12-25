"""Generators for Toán 2, topic 9: Làm quen với hình khối (Bài 46–47) — cylinders and spheres, next to the cubes
and boxes from grade 1.

A spec's `solids` lists the kind of each drawn solid or object, in order, and `ask` the kind asked about, for the
tests; the package ignores them.
"""
from __future__ import annotations

import random

import svg_solids as SO
from generators import register

SKILL = "solids-cylinder-sphere"
NAMES = {"cylinder": "khối trụ", "sphere": "khối cầu", "cube": "khối lập phương", "box": "khối hộp chữ nhật"}
TARGETS = ("cylinder", "sphere")


def solid_row(rng: random.Random, n: int, ask: str, exactly_one: bool) -> list[str]:
    """n solid kinds containing `ask` (once if exactly_one, else 1–3 times)."""
    while True:
        kinds = [rng.choice(SO.SOLID_KINDS) for _ in range(n)]
        count = kinds.count(ask)
        if count == 1 if exactly_one else 1 <= count <= 3:
            return kinds


def which_solid(rng: random.Random) -> dict:
    ask = rng.choice(TARGETS)
    kinds = solid_row(rng, 4, ask, exactly_one=True)
    choices = [f"Hình {i + 1}" for i in range(4)]
    right = kinds.index(ask)
    return dict(skills=[SKILL], type="multiple_choice", prompt=f"Hình nào là {NAMES[ask]}?", choices=choices, answer=right,
                solids=kinds, ask=ask, variant="".join(k[:2] for k in kinds),
                steps=[f"{NAMES[ask].capitalize()} {'có hai mặt đáy là hình tròn' if ask == 'cylinder' else 'tròn đều mọi phía, lăn được về mọi hướng'}.",
                       f"Hình {right + 1} là {NAMES[ask]}."],
                prompt_fig=lambda s: SO.solids_row(s, kinds))


def count_solids(rng: random.Random) -> dict:
    ask = rng.choice(TARGETS)
    kinds = solid_row(rng, rng.randint(4, 6), ask, exactly_one=False)
    n = kinds.count(ask)
    where = ", ".join(f"Hình {i + 1}" for i, k in enumerate(kinds) if k == ask)
    return dict(skills=[SKILL], type="gapfill", prompt=f"Hình bên có bao nhiêu {NAMES[ask]}? Trả lời: [ ] {NAMES[ask]}.",
                answer=[str(n)], solids=kinds, ask=ask, variant="".join(k[:2] for k in kinds),
                steps=[f"Các {NAMES[ask]}: {where}.", f"Có {n} {NAMES[ask]}."],
                prompt_fig=lambda s: SO.solids_row(s, kinds))


def object_shape(rng: random.Random) -> dict:
    name = rng.choice(sorted(SO.OBJECTS))
    ask = SO.OBJECTS[name]
    choices = [NAMES[k] for k in SO.SOLID_KINDS]
    return dict(skills=[SKILL], type="multiple_choice", prompt=f"{name.capitalize()} có dạng khối gì?", choices=choices,
                answer=choices.index(NAMES[ask]), solids=[ask], ask=ask, variant=name,
                steps=[f"Nhìn hình {name}.", f"{name.capitalize()} có dạng {NAMES[ask]}."],
                prompt_fig=lambda s: SO.objects_row(s, [name]))


def which_object(rng: random.Random) -> dict:
    ask = rng.choice(TARGETS)
    right = rng.choice([n for n, k in SO.OBJECTS.items() if k == ask])
    others = rng.sample([n for n, k in SO.OBJECTS.items() if k != ask], 3)
    choices = [right] + others
    rng.shuffle(choices)
    kinds = [SO.OBJECTS[c] for c in choices]
    return dict(skills=[SKILL], type="multiple_choice", prompt=f"Đồ vật nào có dạng {NAMES[ask]}?", choices=choices,
                answer=choices.index(right), solids=kinds, ask=ask, variant="|".join(choices),
                steps=[f"{right.capitalize()} có dạng {NAMES[ask]}.", f"Các đồ vật còn lại không có dạng {NAMES[ask]}."],
                prompt_fig=lambda s: SO.objects_row(s, choices))


def count_objects(rng: random.Random) -> dict:
    ask = rng.choice(TARGETS)
    while True:
        names = [rng.choice(sorted(SO.OBJECTS)) for _ in range(rng.randint(4, 6))]
        kinds = [SO.OBJECTS[n] for n in names]
        if 1 <= kinds.count(ask) <= 4:
            break
    n = kinds.count(ask)
    those = ", ".join(f"{i + 1}. {nm}" for i, nm in enumerate(names) if SO.OBJECTS[nm] == ask)
    return dict(skills=[SKILL], type="gapfill", prompt=f"Có bao nhiêu đồ vật có dạng {NAMES[ask]}? Trả lời: [ ] đồ vật.",
                answer=[str(n)], solids=kinds, ask=ask, variant="|".join(names),
                steps=[f"Các đồ vật có dạng {NAMES[ask]}: {those}.", f"Có {n} đồ vật."],
                prompt_fig=lambda s: SO.objects_row(s, names))


def either(*makers):
    return lambda rng: rng.choice(makers)(rng)


LEVELS = {1: either(which_solid, count_solids), 2: either(object_shape, which_object), 3: count_objects}
register("g2-math-b46", 1, LEVELS)
register("g2-math-b47", 1, {1: either(which_solid, count_solids, object_shape), 2: either(which_object, count_solids),
                            3: either(count_objects, which_object)})
