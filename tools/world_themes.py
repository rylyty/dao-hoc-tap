"""Theme data for the big world: one entry per area (start forest + one per maths topic) and the scenery cubes.

Original art only: plain coloured cubes, generic nature names. Read by build_world.py.
"""
from __future__ import annotations

from dataclasses import dataclass

# Scenery cube types and their colours (#RRGGBB). Order is the order they appear in world.json.
SCENERY_TYPES: list[tuple[str, str]] = [
    ("trunk", "#8B5A2B"), ("leaves", "#3E9B3A"), ("jungle_leaves", "#2E7D32"), ("palm_leaves", "#58B55A"),
    ("pine", "#2F6E3B"), ("bush", "#4FA347"), ("flower_red", "#E8434B"), ("flower_yellow", "#F5D33D"),
    ("flower_white", "#F2F2F2"), ("flower_purple", "#A46AD8"), ("mushroom", "#D8553F"), ("rock", "#8E959C"),
    ("cactus", "#3E8E41"), ("deadbush", "#A0814F"), ("clay", "#B4583A"), ("snow", "#F7FAFF"), ("ice", "#BEE6F7"),
    ("crystal_purple", "#9B6FD1"), ("coral_pink", "#FF7F6E"), ("coral_orange", "#FF9F43"), ("shell", "#F3D9C4"),
    ("reed", "#7D9B3A"), ("lilypad", "#4C9A4A"), ("marble", "#E5E0D6"), ("basalt", "#45454F"),
    ("ember", "#FF6A2C"), ("crystal_teal", "#5ED1BF"),
]

FLOWERS = ("flower_red", "flower_yellow", "flower_white", "flower_purple")
# Kinds allowed inside the old-island square: low, light things he can build around.
LIGHT_KINDS = ("flower", "bush", "mushroom")


@dataclass(frozen=True)
class Theme:
    name: str
    ground: str
    side: str
    base: int                      # lowest ground height
    amp: int                       # how far hills rise above base (0–3 total)
    recipe: tuple[tuple[str, int], ...]   # (structure kind, how many to try)
    water: str = ""                # "" | "lake" | "river"


START = Theme("Rừng xanh", "#7BC950", "#A8744F", 0, 1,
              (("tree", 40), ("flower", 40), ("bush", 14), ("mushroom", 8), ("rock", 4)))

# One theme per maths topic, in topic order (cd01 … cd14), themed on the block that topic unlocks.
TOPIC_THEMES: list[Theme] = [
    Theme("Đồi đá", "#9AA5B1", "#6F7882", 1, 2, (("rock", 24), ("boulder", 10), ("pine", 4), ("flower", 4))),
    Theme("Hồ trong", "#8FD16A", "#A8744F", 0, 1,
          (("tree", 5), ("reed", 10), ("lilypad", 10), ("flower", 8)), water="lake"),
    Theme("Hẻm núi đất đỏ", "#C8553D", "#8E3A28", 1, 2, (("pillar", 10), ("rock", 8), ("deadbush", 6))),
    Theme("Sa mạc", "#E8D27A", "#C9AE5A", 0, 1, (("cactus", 12), ("deadbush", 8), ("rock", 4))),
    Theme("Rừng rậm", "#3F9E4D", "#6B4A2F", 0, 1, (("jungle", 8), ("bush", 14), ("flower", 6))),
    Theme("Đồi tuyết", "#EEF4FA", "#B9C7D6", 1, 2, (("snowpine", 8), ("snowpile", 12), ("ice", 6), ("snowman", 3))),
    Theme("Đồng hoa", "#A6DA6B", "#8C6A45", 0, 1, (("flower", 60), ("bush", 6), ("tree", 3))),
    Theme("Rừng thạch anh", "#B9A3E3", "#7E62B5", 1, 1, (("amethyst", 14), ("rock", 6), ("mushroom", 4))),
    Theme("Sông thác", "#6CC04A", "#8A6A4A", 0, 1,
          (("tree", 5), ("reed", 10), ("rock", 6), ("lilypad", 4)), water="river"),
    Theme("Bãi san hô", "#F2DFA7", "#D8C285", 0, 0, (("palm", 6), ("coral", 12), ("shell", 10))),
    Theme("Đầm rêu", "#6B7F3A", "#4F5E2B", 0, 0, (("reed", 16), ("mushroom", 10), ("bush", 8))),
    Theme("Phế tích cẩm thạch", "#D8D2C8", "#A9A297", 1, 1, (("column", 12), ("rock", 6), ("bush", 4))),
    Theme("Núi lửa", "#3C3C46", "#2A2A31", 2, 1, (("basalt", 14), ("ember", 10), ("rock", 6))),
    Theme("Đỉnh pha lê", "#9FE8DC", "#5ED1BF", 2, 1, (("teal", 16), ("ice", 6), ("rock", 4))),
]
