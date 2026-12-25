"""Clock faces and month calendars for Toán 2, topic 6 (Ngày – giờ, giờ – phút, ngày – tháng).

Every figure returns (svg_text, width, height), like svgkit. A clock shows only the hands until `solved`, so the
picture asks the question; the solved version adds the time in words.
"""
from __future__ import annotations

import calendar
import math
from html import escape

from svgkit import BLUE_D, FRAME, HI, INK, SUB, svg, text

GRADE2_MINUTES = (0, 15, 30, 45)
WEEKDAYS = ("Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật")
MINUTE_NUMBER = {0: 12, 15: 3, 30: 6, 45: 9}
CX = CY = 130
FACE_R = 112


def time_words(hour: int, minute: int) -> str:
    return f"{hour} giờ" if minute == 0 else f"{hour} giờ {minute} phút"


def hand_desc(hour: int, minute: int) -> str:
    nxt = hour % 12 + 1
    short = f"chỉ đúng số {hour}" if minute == 0 else f"nằm giữa số {hour} và số {nxt}"
    return f"Kim ngắn {short}, kim dài chỉ số {MINUTE_NUMBER[minute]}."


def clock(slug: str, hour: int, minute: int, solved: bool = False) -> tuple[str, int, int]:
    """An analogue clock at hour:minute, minute being 0, 15, 30 or 45 (what grade 2 reads)."""
    if not 1 <= hour <= 12 or minute not in GRADE2_MINUTES:
        raise ValueError(f"a grade-2 clock shows 1–12 h and 0/15/30/45 min, got {hour}:{minute}")
    body = [f'  <circle cx="{CX}" cy="{CY}" r="{FACE_R}" fill="#fff" stroke="{INK}" stroke-width="5"/>\n']
    for i in range(60):
        long = i % 5 == 0
        body.append(f'  <line x1="{CX}" y1="{CY - FACE_R + 6}" x2="{CX}" y2="{CY - FACE_R + (16 if long else 11)}" '
                    f'stroke="{INK if long else FRAME}" stroke-width="{3 if long else 1.5}" transform="rotate({i * 6} {CX} {CY})"/>\n')
    for n in range(1, 13):
        a = math.radians(n * 30)
        body.append(text(round(CX + 80 * math.sin(a), 1), round(CY - 80 * math.cos(a) + 8, 1), str(n), 22, 700, INK))
    hour_angle = (hour % 12) * 30 + minute * 0.5
    body.append(f'  <line class="hand-hour" transform="rotate({hour_angle:.1f} {CX} {CY})" x1="{CX}" y1="{CY + 10}" '
                f'x2="{CX}" y2="{CY - 55}" stroke="{BLUE_D}" stroke-width="9" stroke-linecap="round"/>\n')
    body.append(f'  <line class="hand-minute" transform="rotate({minute * 6} {CX} {CY})" x1="{CX}" y1="{CY + 14}" '
                f'x2="{CX}" y2="{CY - 88}" stroke="{HI}" stroke-width="5" stroke-linecap="round"/>\n')
    body.append(f'  <circle cx="{CX}" cy="{CY}" r="7" fill="{INK}"/>\n')
    if not solved:
        return svg(slug, 260, 260, "Đồng hồ chỉ mấy giờ?", f"Mặt đồng hồ. {hand_desc(hour, minute)}", "".join(body))
    words = time_words(hour, minute)
    body.append(f'  <rect x="40" y="262" width="180" height="40" rx="20" fill="{INK}"/>\n')
    body.append(text(130, 289, words, 20, 700, "#fff"))
    return svg(slug, 260, 316, f"Đồng hồ chỉ {words}", f"Mặt đồng hồ. {hand_desc(hour, minute)} Đồng hồ chỉ {words}.", "".join(body))


def calendar_month(slug: str, year: int, month: int, ring: int | None = None) -> tuple[str, int, int]:
    """A month page, Monday first (as Vietnamese calendars print it); `ring` circles one day."""
    if not 1 <= month <= 12:
        raise ValueError(f"no month {month}")
    first, days = calendar.monthrange(year, month)
    if ring is not None and not 1 <= ring <= days:
        raise ValueError(f"month {month}/{year} has no day {ring}")
    col_w, row_h, top = 76, 44, 104
    rows = (first + days + 6) // 7
    w, h = 40 + 7 * col_w, top + rows * row_h + 20
    body = [text(w / 2, 40, f"Tháng {month} năm {year}", 24, 800, INK)]
    for c, name in enumerate(WEEKDAYS):
        body.append(text(20 + c * col_w + col_w / 2, 80, name, 14, 700, HI if c == 6 else SUB))
    body.append(f'  <line x1="20" y1="{top - 14}" x2="{w - 20}" y2="{top - 14}" stroke="{FRAME}" stroke-width="2"/>\n')
    for d in range(1, days + 1):
        cell = first + d - 1
        col, row = cell % 7, cell // 7
        x, y = 20 + col * col_w + col_w / 2, top + row * row_h + 18
        if d == ring:
            body.append(f'  <circle class="ring" cx="{x}" cy="{y - 7}" r="18" fill="none" stroke="{HI}" stroke-width="3"/>\n')
        body.append(f'  <text class="day" data-day="{d}" data-col="{col}" x="{x}" y="{y}" font-size="19" font-weight="700" '
                    f'fill="{HI if col == 6 else INK}" text-anchor="middle">{escape(str(d))}</text>\n')
    note = f" Ngày {ring} được khoanh tròn." if ring is not None else ""
    return svg(slug, w, h, f"Tờ lịch tháng {month} năm {year}",
               f"Tờ lịch tháng {month} năm {year}, các cột từ Thứ Hai đến Chủ nhật.{note}", "".join(body))
