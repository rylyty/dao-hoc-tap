"""Generators for Toán 2, topic 6: Ngày – giờ, giờ – phút, ngày – tháng (Bài 29–32).

Clocks show what grade 2 reads: o'clock, 15, 30 and 45 minutes. Calendars are the real months of 2025–2027 (from
Python's calendar module), so a weekday answer is true. The year shows on the picture but not in the words, so
numbers in the words stay within 100.
A spec's `time` and `weekday_of` record what it asks, for the tests; the package ignores them.
"""
from __future__ import annotations

import calendar
import random

import svg_time as T
from generators import register
from question_kit import mc_numbers

TIME = "time-hour-minute"
CAL = "calendar-day-month"
YEARS = (2025, 2026, 2027)
WEEKDAYS = T.WEEKDAYS
NAMES = ["An", "Bình", "Mai", "Hà", "Nam", "Lan", "Minh", "Hoa"]
ACTIVITIES = [("buổi học", "vào học"), ("trận bóng", "bắt đầu"), ("bộ phim", "bắt đầu"), ("buổi dã ngoại", "khởi hành")]


# ── Clocks (Bài 29) ─────────────────────────────────────────────────────────
def read_clock(rng: random.Random) -> dict:
    h, m = rng.randint(1, 12), rng.choice(T.GRADE2_MINUTES)
    words = T.time_words(h, m)
    nxt = h % 12 + 1
    hour_hand = (f"Kim ngắn chỉ đúng số {h}, vậy là {h} giờ." if m == 0 else
                 f"Kim ngắn nằm giữa số {h} và số {nxt}: đã qua {h} giờ, chưa đến {nxt} giờ.")
    steps = [hour_hand,
             f"Kim dài chỉ phút: chỉ số {T.MINUTE_NUMBER[m]} là {m} phút." if m else "Kim dài chỉ số 12 là giờ đúng.",
             f"Đồng hồ chỉ {words}."]
    figs = dict(prompt_fig=lambda s: T.clock(s, h, m), solution_fig=lambda s: T.clock(s, h, m, True))
    base = dict(skills=[TIME], steps=steps, time=(h, m), variant=f"{h}:{m}", **figs)
    if rng.random() < .4:
        wrong = {T.time_words(h % 12 + 1, m), T.time_words(h, (m + 30) % 60), T.time_words(h, (m + 15) % 60)} - {words}
        if m == 30:  # half past: the classic slip is reading the next hour
            wrong.add(T.time_words(h % 12 + 1, 30))
        choices = [words] + sorted(wrong - {words})[:3]
        rng.shuffle(choices)
        return dict(type="multiple_choice", prompt="Đồng hồ chỉ mấy giờ?", choices=choices, answer=choices.index(words), **base)
    if m == 0:
        return dict(type="gapfill", prompt="Đồng hồ chỉ mấy giờ? Trả lời: [ ] giờ.", answer=[str(h)], **base)
    return dict(type="gapfill", prompt="Đồng hồ chỉ mấy giờ? Trả lời: [ ] giờ [ ] phút.", answer=[str(h), str(m)], **base)


def part_of_day(h: int) -> str:
    """Toán 2 Bài 29: 13–18 giờ chiều, 19–21 giờ tối, 22–24 giờ đêm."""
    return "chiều" if h <= 18 else "tối" if h <= 21 else "đêm"


def day_parts(rng: random.Random) -> dict:
    roll = rng.randrange(4)
    if roll == 0:
        return dict(skills=[TIME], type="gapfill", prompt="Một ngày có [ ] giờ.", answer=["24"],
                    steps=["Một ngày tính từ 12 giờ đêm hôm trước đến 12 giờ đêm hôm sau.", "Một ngày có 24 giờ."])
    if roll == 1:
        return dict(skills=[TIME], type="gapfill", prompt="1 giờ = [ ] phút.", answer=["60"],
                    steps=["Kim dài đi hết một vòng là 1 giờ.", "1 giờ = 60 phút."])
    h = rng.randint(13, 23)
    part = part_of_day(h)
    if roll == 2:
        return dict(skills=[TIME], type="gapfill", prompt=f"{h} giờ còn gọi là [ ] giờ {part}.", answer=[str(h - 12)],
                    steps=[f"Buổi {part}, lấy số giờ trừ đi 12.", f"{h} − 12 = {h - 12}.", f"{h} giờ là {h - 12} giờ {part}."])
    return dict(skills=[TIME], type="gapfill", prompt=f"{h - 12} giờ {part} còn gọi là [ ] giờ.", answer=[str(h)],
                steps=[f"Buổi {part}, cộng thêm 12 vào số giờ.", f"{h - 12} + 12 = {h}.", f"{h - 12} giờ {part} là {h} giờ."])


def afternoon_clock(rng: random.Random) -> dict:
    h = rng.randint(1, 10)
    part = part_of_day(h + 12)
    return dict(skills=[TIME], type="gapfill", prompt=f"Buổi {part}, đồng hồ chỉ như hình. Lúc đó là [ ] giờ.",
                answer=[str(h + 12)], time=(h, 0), variant=f"{h}",
                steps=[f"Đồng hồ chỉ {h} giờ.", f"Buổi {part} thì cộng thêm 12: {h} + 12 = {h + 12}.", f"Lúc đó là {h + 12} giờ."],
                prompt_fig=lambda s: T.clock(s, h, 0), solution_fig=lambda s: T.clock(s, h, 0, True))


def elapsed_hours(rng: random.Random) -> dict:
    start, length = rng.randint(6, 18), rng.randint(1, 4)
    end = start + length
    thing, verb = rng.choice(ACTIVITIES)
    if rng.random() < .5:
        return dict(skills=[TIME], type="gapfill",
                    prompt=f"Một {thing} {verb} lúc {start} giờ và kéo dài {length} giờ. {thing.capitalize()} kết thúc lúc [ ] giờ.",
                    answer=[str(end)], steps=["Lấy giờ bắt đầu cộng với thời gian kéo dài.", f"{start} + {length} = {end}.",
                                              f"{thing.capitalize()} kết thúc lúc {end} giờ."])
    return dict(skills=[TIME], type="gapfill",
                prompt=f"Một {thing} {verb} lúc {start} giờ và kết thúc lúc {end} giờ. {thing.capitalize()} kéo dài [ ] giờ.",
                answer=[str(length)], steps=["Lấy giờ kết thúc trừ giờ bắt đầu.", f"{end} − {start} = {length}.",
                                             f"{thing.capitalize()} kéo dài {length} giờ."])


def who_earlier(rng: random.Random) -> dict:
    a, b = rng.sample(NAMES, 2)
    hb24 = rng.randint(19, 21)  # said as "7–9 giờ tối"
    ha = rng.choice([h for h in (hb24 - 1, hb24 + 1) if 19 <= h <= 22])
    hb = hb24 - 12
    earlier = a if ha < hb24 else b
    choices = [a, b]
    return dict(skills=[TIME], type="multiple_choice",
                prompt=f"{a} đi ngủ lúc {ha} giờ, {b} đi ngủ lúc {hb} giờ tối. Bạn nào đi ngủ sớm hơn?",
                choices=choices, answer=choices.index(earlier),
                steps=[f"{hb} giờ tối là {hb24} giờ.", f"So sánh {ha} giờ và {hb24} giờ: {min(ha, hb24)} giờ sớm hơn.",
                       f"{earlier} đi ngủ sớm hơn."])


# ── Calendars (Bài 30) ──────────────────────────────────────────────────────
def a_month(rng: random.Random) -> tuple[int, int, int, int]:
    """A real month: year, month, weekday of day 1 (Monday = 0), number of days."""
    year, month = rng.choice(YEARS), rng.randint(1, 12)
    first, days = calendar.monthrange(year, month)
    return year, month, first, days


def weekday_choices(rng: random.Random, right: str) -> tuple[list[str], int]:
    choices = [right] + rng.sample([d for d in WEEKDAYS if d != right], 3)
    choices.sort(key=WEEKDAYS.index)
    return choices, choices.index(right)


def weekday_of(rng: random.Random, picture: bool) -> dict:
    year, month, first, days = a_month(rng)
    day = rng.randint(1, days)
    right = WEEKDAYS[calendar.weekday(year, month, day)]
    choices, ans = weekday_choices(rng, right)
    steps = [f"Tìm ngày {day} trên tờ lịch.", "Nhìn lên đầu cột có ngày đó.", f"Ngày {day} tháng {month} là {right}."]
    spec = dict(skills=[CAL], type="multiple_choice", prompt=f"Xem tờ lịch tháng {month} ở hình bên. Ngày {day} tháng {month} là thứ mấy?",
                choices=choices, answer=ans, steps=steps, weekday_of=(year, month, day), variant=f"{year}")
    if picture:
        spec["prompt_fig"] = lambda s: T.calendar_month(s, year, month)
        spec["solution_fig"] = lambda s: T.calendar_month(s, year, month, ring=day)
    return spec


def month_facts(rng: random.Random) -> dict:
    year, month, first, days = a_month(rng)
    fig = dict(prompt_fig=lambda s: T.calendar_month(s, year, month), variant=f"{year}")
    roll = rng.randrange(3)
    if roll == 0:
        return dict(skills=[CAL], type="gapfill", prompt=f"Xem tờ lịch ở hình bên. Tháng {month} có [ ] ngày.", answer=[str(days)],
                    steps=["Ngày cuối cùng trên tờ lịch cho biết tháng có bao nhiêu ngày.", f"Ngày cuối cùng là ngày {days}.",
                           f"Tháng {month} có {days} ngày."], **fig)
    target = rng.randrange(7)
    dates = [d for d in range(1, days + 1) if calendar.weekday(year, month, d) == target]
    name = WEEKDAYS[target]
    if roll == 1:
        return dict(skills=[CAL], type="gapfill", prompt=f"Xem tờ lịch tháng {month} ở hình bên. {name} đầu tiên của tháng là ngày [ ].",
                    answer=[str(dates[0])], steps=[f"Tìm cột {name}.", f"Ngày đầu tiên trong cột đó là ngày {dates[0]}.",
                                                   f"{name} đầu tiên là ngày {dates[0]} tháng {month}."], **fig)
    return dict(skills=[CAL], type="gapfill", prompt=f"Xem tờ lịch tháng {month} ở hình bên. Tháng {month} có [ ] ngày {name}.",
                answer=[str(len(dates))], steps=[f"Đếm các ngày trong cột {name}: {', '.join(map(str, dates))}.",
                                                 f"Tháng {month} có {len(dates)} ngày {name}."], **fig)


def week_later(rng: random.Random) -> dict:
    year, month, first, days = a_month(rng)
    day = rng.randint(1, days - 7)
    weeks = 1 if day + 14 > days else rng.randint(1, 2)
    later = day + 7 * weeks
    today = WEEKDAYS[calendar.weekday(year, month, day)]
    right = WEEKDAYS[calendar.weekday(year, month, later)]
    choices, ans = weekday_choices(rng, right)
    return dict(skills=[CAL], type="multiple_choice",
                prompt=f"Ngày {day} tháng {month} là {today}. Hỏi ngày {later} tháng {month} là thứ mấy?",
                choices=choices, answer=ans, weekday_of=(year, month, later),
                steps=["Một tuần lễ có 7 ngày; sau 7 ngày lại đến đúng thứ đó.", f"{day} + {7 * weeks} = {later}.",
                       f"Ngày {later} cũng là {right}."])


def days_until(rng: random.Random) -> dict:
    year, month, first, days = a_month(rng)
    today = rng.randint(1, days - 3)
    event = rng.randint(today + 2, days)
    name = rng.choice(NAMES)
    return dict(skills=[CAL], type="gapfill",
                prompt=f"Hôm nay là ngày {today} tháng {month}. Sinh nhật {name} vào ngày {event} tháng {month}. "
                       f"Còn [ ] ngày nữa là đến sinh nhật {name}.",
                answer=[str(event - today)], steps=["Lấy ngày sinh nhật trừ ngày hôm nay.", f"{event} − {today} = {event - today}.",
                                                    f"Còn {event - today} ngày nữa."])


# ── Lessons ─────────────────────────────────────────────────────────────────
def mix(*makers):
    return lambda rng: rng.choice(makers)(rng)


B29 = {1: read_clock, 2: mix(day_parts, afternoon_clock), 3: mix(elapsed_hours, who_earlier)}
B30 = {1: mix(lambda r: weekday_of(r, True), month_facts), 2: mix(week_later, month_facts), 3: mix(days_until, week_later)}
B31 = {lv: mix(B29[lv], B30[lv]) for lv in (1, 2, 3)}
B32 = {1: mix(read_clock, month_facts, lambda r: weekday_of(r, True)), 2: mix(day_parts, afternoon_clock, week_later),
       3: mix(elapsed_hours, days_until, who_earlier)}

register("g2-math-b29", 1, B29)
register("g2-math-b30", 1, B30)
register("g2-math-b31", 1, B31)
register("g2-math-b32", 1, B32)
