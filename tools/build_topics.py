"""Build data/grade2/math/topic.json from the Toán 2 (Kết nối tri thức) tables of contents.

Source: assets/grade2/math/text-book/, Mục lục of Tập 1 (PDF p.5-6) and Tập 2 (PDF p.3-4).
Lesson titles and printed pages are transcribed from those pages; skills, strands and lesson
kinds are this project's own classification.

Usage: python tools/build_topics.py [output_path]
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "data" / "grade2" / "math" / "topic.json"
PDF_PAGE_OFFSET = 1  # verified on Bài 25, 33, 37, 68: PDF page = printed page + 1

VOLUMES = [
    {
        "volume": 1,
        "semester": 1,
        "file": "assets/grade2/math/text-book/1-sgk-toan-2-ket-noi-tri-thuc-tap-1-1763523535048210837133.pdf",
        "pdf_page_offset": PDF_PAGE_OFFSET,
    },
    {
        "volume": 2,
        "semester": 2,
        "file": "assets/grade2/math/text-book/SGK - Toán 2 - Tập 2 - Chương trình mới.pdf",
        "pdf_page_offset": PDF_PAGE_OFFSET,
    },
]

STRANDS = {
    "number": "Số",
    "operations": "Phép tính",
    "measurement": "Đo lường",
    "geometry": "Hình học",
    "statistics_probability": "Thống kê và xác suất",
}

# skill id -> (strand, Vietnamese name)
SKILLS: dict[str, tuple[str, str]] = {
    # Số
    "numbers-to-100": ("number", "Đọc, viết, cấu tạo số đến 100"),
    "compare-numbers-to-100": ("number", "So sánh, sắp xếp các số đến 100"),
    "number-line": ("number", "Tia số"),
    "predecessor-successor": ("number", "Số liền trước, số liền sau"),
    "place-value-hundreds": ("number", "Đơn vị, chục, trăm, nghìn"),
    "round-hundreds-tens": ("number", "Số tròn trăm, tròn chục"),
    "numbers-to-1000": ("number", "Đọc, viết, cấu tạo số có ba chữ số"),
    "expanded-form": ("number", "Viết số thành tổng các trăm, chục, đơn vị"),
    "compare-numbers-to-1000": ("number", "So sánh, sắp xếp các số đến 1 000"),
    # Phép tính
    "addition-subtraction-terms": ("operations", "Số hạng, tổng; số bị trừ, số trừ, hiệu"),
    "more-less-by": ("operations", "Hơn, kém nhau bao nhiêu"),
    "add-sub-within-100-no-carry": ("operations", "Cộng, trừ (không nhớ) trong phạm vi 100"),
    "addition-within-20-bridging-10": ("operations", "Phép cộng qua 10 trong phạm vi 20"),
    "addition-facts-to-20": ("operations", "Bảng cộng qua 10"),
    "subtraction-within-20-bridging-10": ("operations", "Phép trừ qua 10 trong phạm vi 20"),
    "subtraction-facts-to-20": ("operations", "Bảng trừ qua 10"),
    "word-problem-add-take-away": ("operations", "Bài toán về thêm, bớt một số đơn vị"),
    "word-problem-more-less": ("operations", "Bài toán về nhiều hơn, ít hơn một số đơn vị"),
    "addition-within-100-with-carry": ("operations", "Phép cộng có nhớ trong phạm vi 100"),
    "subtraction-within-100-with-borrow": ("operations", "Phép trừ có nhớ trong phạm vi 100"),
    "multiplication-concept": ("operations", "Phép nhân"),
    "multiplication-terms": ("operations", "Thừa số, tích"),
    "times-table-2": ("operations", "Bảng nhân 2"),
    "times-table-5": ("operations", "Bảng nhân 5"),
    "division-concept": ("operations", "Phép chia"),
    "division-terms": ("operations", "Số bị chia, số chia, thương"),
    "division-table-2": ("operations", "Bảng chia 2"),
    "division-table-5": ("operations", "Bảng chia 5"),
    "add-sub-within-1000-no-carry": ("operations", "Cộng, trừ (không nhớ) trong phạm vi 1 000"),
    "add-sub-within-1000-with-carry": ("operations", "Cộng, trừ (có nhớ) trong phạm vi 1 000"),
    # Đo lường
    "mass-kilogram": ("measurement", "Ki-lô-gam"),
    "capacity-litre": ("measurement", "Lít"),
    "time-hour-minute": ("measurement", "Ngày – giờ, giờ – phút; xem đồng hồ"),
    "calendar-day-month": ("measurement", "Ngày – tháng; xem lịch"),
    "length-dm-m-km": ("measurement", "Đề-xi-mét, mét, ki-lô-mét"),
    "vietnamese-money": ("measurement", "Tiền Việt Nam"),
    # Hình học
    "point-segment-line-curve": ("geometry", "Điểm, đoạn thẳng, đường thẳng, đường cong"),
    "collinear-points": ("geometry", "Ba điểm thẳng hàng"),
    "polyline-length": ("geometry", "Đường gấp khúc, độ dài đường gấp khúc"),
    "quadrilateral": ("geometry", "Hình tứ giác"),
    "counting-figures": ("geometry", "Đếm hình (đoạn thẳng, tam giác, tứ giác)"),
    "fold-cut-assemble-shapes": ("geometry", "Gấp, cắt, ghép, xếp hình"),
    "draw-segment": ("geometry", "Vẽ đoạn thẳng"),
    "solids-cylinder-sphere": ("geometry", "Khối trụ, khối cầu"),
    # Thống kê và xác suất
    "collect-classify-count-data": ("statistics_probability", "Thu thập, phân loại, kiểm đếm số liệu"),
    "pictograph": ("statistics_probability", "Biểu đồ tranh"),
    "certain-possible-impossible": ("statistics_probability", "Chắc chắn, có thể, không thể"),
}


@dataclass(frozen=True)
class Lesson:
    number: int
    title: str
    page: int
    skills: tuple[str, ...] = ()  # empty = inherit from the topic's earlier lessons


@dataclass(frozen=True)
class Topic:
    number: int
    title: str
    volume: int
    page: int
    lessons: tuple[Lesson, ...]


L = Lesson
TOPICS: tuple[Topic, ...] = (
    Topic(1, "Ôn tập và bổ sung", 1, 6, (
        L(1, "Ôn tập các số đến 100", 6, ("numbers-to-100", "compare-numbers-to-100")),
        L(2, "Tia số. Số liền trước, số liền sau", 10, ("number-line", "predecessor-successor")),
        L(3, "Các thành phần của phép cộng, phép trừ", 13, ("addition-subtraction-terms",)),
        L(4, "Hơn, kém nhau bao nhiêu", 16, ("more-less-by",)),
        L(5, "Ôn tập phép cộng, phép trừ (không nhớ) trong phạm vi 100", 19, ("add-sub-within-100-no-carry",)),
        L(6, "Luyện tập chung", 23),
    )),
    Topic(2, "Phép cộng, phép trừ trong phạm vi 20", 1, 26, (
        L(7, "Phép cộng (qua 10) trong phạm vi 20", 26, ("addition-within-20-bridging-10",)),
        L(8, "Bảng cộng (qua 10)", 33, ("addition-facts-to-20",)),
        L(9, "Bài toán về thêm, bớt một số đơn vị", 36, ("word-problem-add-take-away",)),
        L(10, "Luyện tập chung", 38),
        L(11, "Phép trừ (qua 10) trong phạm vi 20", 41, ("subtraction-within-20-bridging-10",)),
        L(12, "Bảng trừ (qua 10)", 47, ("subtraction-facts-to-20",)),
        L(13, "Bài toán về nhiều hơn, ít hơn một số đơn vị", 50, ("word-problem-more-less",)),
        L(14, "Luyện tập chung", 53),
    )),
    Topic(3, "Làm quen với khối lượng, dung tích", 1, 57, (
        L(15, "Ki-lô-gam", 57, ("mass-kilogram",)),
        L(16, "Lít", 62, ("capacity-litre",)),
        L(17, "Thực hành và trải nghiệm với các đơn vị ki-lô-gam, lít", 66, ("mass-kilogram", "capacity-litre")),
        L(18, "Luyện tập chung", 70),
    )),
    Topic(4, "Phép cộng, phép trừ (có nhớ) trong phạm vi 100", 1, 72, (
        L(19, "Phép cộng (có nhớ) số có hai chữ số với số có một chữ số", 72, ("addition-within-100-with-carry",)),
        L(20, "Phép cộng (có nhớ) số có hai chữ số với số có hai chữ số", 76, ("addition-within-100-with-carry",)),
        L(21, "Luyện tập chung", 80),
        L(22, "Phép trừ (có nhớ) số có hai chữ số cho số có một chữ số", 83, ("subtraction-within-100-with-borrow",)),
        L(23, "Phép trừ (có nhớ) số có hai chữ số cho số có hai chữ số", 89, ("subtraction-within-100-with-borrow",)),
        L(24, "Luyện tập chung", 95),
    )),
    Topic(5, "Làm quen với hình phẳng", 1, 98, (
        L(25, "Điểm, đoạn thẳng, đường thẳng, đường cong, ba điểm thẳng hàng", 98, ("point-segment-line-curve", "collinear-points")),
        L(26, "Đường gấp khúc. Hình tứ giác", 102, ("polyline-length", "quadrilateral", "counting-figures")),
        L(27, "Thực hành gấp, cắt, ghép, xếp hình. Vẽ đoạn thẳng", 106, ("fold-cut-assemble-shapes", "draw-segment")),
        L(28, "Luyện tập chung", 110),
    )),
    Topic(6, "Ngày – giờ, giờ – phút, ngày – tháng", 1, 112, (
        L(29, "Ngày – giờ, giờ – phút", 112, ("time-hour-minute",)),
        L(30, "Ngày – tháng", 116, ("calendar-day-month",)),
        L(31, "Thực hành và trải nghiệm xem đồng hồ, xem lịch", 119, ("time-hour-minute", "calendar-day-month")),
        L(32, "Luyện tập chung", 122),
    )),
    Topic(7, "Ôn tập học kì 1", 1, 124, (
        L(33, "Ôn tập phép cộng, phép trừ trong phạm vi 20, 100", 124, (
            "addition-within-20-bridging-10", "subtraction-within-20-bridging-10",
            "addition-within-100-with-carry", "subtraction-within-100-with-borrow",
            "word-problem-add-take-away", "word-problem-more-less")),
        L(34, "Ôn tập hình phẳng", 129, ("point-segment-line-curve", "collinear-points", "polyline-length", "quadrilateral", "counting-figures")),
        L(35, "Ôn tập đo lường", 132, ("mass-kilogram", "capacity-litre", "time-hour-minute", "calendar-day-month")),
        L(36, "Ôn tập chung", 135, ("numbers-to-100", "addition-within-100-with-carry", "subtraction-within-100-with-borrow", "quadrilateral", "time-hour-minute")),
    )),
    Topic(8, "Phép nhân, phép chia", 2, 4, (
        L(37, "Phép nhân", 4, ("multiplication-concept",)),
        L(38, "Thừa số, tích", 7, ("multiplication-terms",)),
        L(39, "Bảng nhân 2", 9, ("times-table-2",)),
        L(40, "Bảng nhân 5", 12, ("times-table-5",)),
        L(41, "Phép chia", 15, ("division-concept",)),
        L(42, "Số bị chia, số chia, thương", 18, ("division-terms",)),
        L(43, "Bảng chia 2", 21, ("division-table-2",)),
        L(44, "Bảng chia 5", 24, ("division-table-5",)),
        L(45, "Luyện tập chung", 27),
    )),
    Topic(9, "Làm quen với hình khối", 2, 34, (
        L(46, "Khối trụ, khối cầu", 34, ("solids-cylinder-sphere",)),
        L(47, "Luyện tập chung", 37),
    )),
    Topic(10, "Các số trong phạm vi 1 000", 2, 40, (
        L(48, "Đơn vị, chục, trăm, nghìn", 40, ("place-value-hundreds",)),
        L(49, "Các số tròn trăm, tròn chục", 43, ("round-hundreds-tens",)),
        L(50, "So sánh các số tròn trăm, tròn chục", 47, ("round-hundreds-tens", "compare-numbers-to-1000")),
        L(51, "Số có ba chữ số", 50, ("numbers-to-1000",)),
        L(52, "Viết số thành tổng các trăm, chục, đơn vị", 55, ("expanded-form",)),
        L(53, "So sánh các số có ba chữ số", 58, ("compare-numbers-to-1000",)),
        L(54, "Luyện tập chung", 61),
    )),
    Topic(11, "Độ dài và đơn vị đo độ dài. Tiền Việt Nam", 2, 65, (
        L(55, "Đề-xi-mét. Mét. Ki-lô-mét", 65, ("length-dm-m-km",)),
        L(56, "Giới thiệu tiền Việt Nam", 71, ("vietnamese-money",)),
        L(57, "Thực hành và trải nghiệm đo độ dài", 73, ("length-dm-m-km",)),
        L(58, "Luyện tập chung", 75),
    )),
    Topic(12, "Phép cộng, phép trừ trong phạm vi 1 000", 2, 79, (
        L(59, "Phép cộng (không nhớ) trong phạm vi 1 000", 79, ("add-sub-within-1000-no-carry",)),
        L(60, "Phép cộng (có nhớ) trong phạm vi 1 000", 83, ("add-sub-within-1000-with-carry",)),
        L(61, "Phép trừ (không nhớ) trong phạm vi 1 000", 87, ("add-sub-within-1000-no-carry",)),
        L(62, "Phép trừ (có nhớ) trong phạm vi 1 000", 91, ("add-sub-within-1000-with-carry",)),
        L(63, "Luyện tập chung", 97),
    )),
    Topic(13, "Làm quen với yếu tố thống kê, xác suất", 2, 100, (
        L(64, "Thu thập, phân loại, kiểm đếm số liệu", 100, ("collect-classify-count-data",)),
        L(65, "Biểu đồ tranh", 102, ("pictograph",)),
        L(66, "Chắc chắn, có thể, không thể", 106, ("certain-possible-impossible",)),
        L(67, "Thực hành và trải nghiệm thu thập, phân loại, kiểm đếm số liệu", 108, ("collect-classify-count-data", "pictograph")),
    )),
    Topic(14, "Ôn tập cuối năm", 2, 110, (
        L(68, "Ôn tập các số trong phạm vi 1 000", 110, ("numbers-to-1000", "expanded-form", "compare-numbers-to-1000", "round-hundreds-tens")),
        L(69, "Ôn tập phép cộng, phép trừ trong phạm vi 100", 113, ("addition-within-100-with-carry", "subtraction-within-100-with-borrow", "word-problem-more-less")),
        L(70, "Ôn tập phép cộng, phép trừ trong phạm vi 1 000", 117, ("add-sub-within-1000-no-carry", "add-sub-within-1000-with-carry")),
        L(71, "Ôn tập phép nhân, phép chia", 122, ("times-table-2", "times-table-5", "division-table-2", "division-table-5", "multiplication-terms", "division-terms")),
        L(72, "Ôn tập hình học", 127, ("polyline-length", "quadrilateral", "counting-figures", "solids-cylinder-sphere")),
        L(73, "Ôn tập đo lường", 131, ("length-dm-m-km", "mass-kilogram", "capacity-litre", "time-hour-minute", "calendar-day-month", "vietnamese-money")),
        L(74, "Ôn tập kiểm đếm số liệu và lựa chọn khả năng", 134, ("collect-classify-count-data", "pictograph", "certain-possible-impossible")),
        L(75, "Ôn tập chung", 136, ("numbers-to-1000", "add-sub-within-1000-with-carry", "times-table-5", "polyline-length", "length-dm-m-km")),
    )),
)


def lesson_kind(title: str) -> str:
    if title.startswith("Luyện tập chung"):
        return "practice"
    if title.startswith("Thực hành"):
        return "hands-on"
    if title.startswith("Ôn tập"):
        return "review"
    return "new"


def lesson_id(number: int) -> str:
    return f"g2-math-b{number:02d}"


def build() -> dict:
    topics_out = []
    for topic in TOPICS:
        seen: list[str] = []
        lessons_out = []
        for lesson in topic.lessons:
            # practice lessons with no explicit skills cover everything taught earlier in the topic
            skills = list(lesson.skills) or list(dict.fromkeys(seen))
            seen.extend(lesson.skills)
            lessons_out.append({
                "id": lesson_id(lesson.number),
                "number": lesson.number,
                "title": lesson.title,
                "kind": lesson_kind(lesson.title),
                "page": lesson.page,
                "pdf_page": lesson.page + PDF_PAGE_OFFSET,
                "skills": skills,
            })
        strands = sorted({SKILLS[s][0] for les in lessons_out for s in les["skills"]}, key=list(STRANDS).index)
        topics_out.append({
            "id": f"g2-math-cd{topic.number:02d}",
            "number": topic.number,
            "title": topic.title,
            "volume": topic.volume,
            "semester": VOLUMES[topic.volume - 1]["semester"],
            "page": topic.page,
            "strands": strands,
            "lessons": lessons_out,
        })
    return {
        "schema_version": 1,
        "subject": "math",
        "grade": 2,
        "curriculum": "CTGDPT 2018",
        "book": {
            "title": "Toán 2",
            "series": "Kết nối tri thức với cuộc sống",
            "publisher": "Nhà xuất bản Giáo dục Việt Nam",
            "volumes": VOLUMES,
        },
        "strands": [{"id": k, "name": v} for k, v in STRANDS.items()],
        "skills": [{"id": k, "strand": v[0], "name": v[1]} for k, v in SKILLS.items()],
        "topics": topics_out,
    }


def validate(data: dict) -> list[str]:
    errors: list[str] = []
    lessons = [les for t in data["topics"] for les in t["lessons"]]
    numbers = [les["number"] for les in lessons]
    if numbers != list(range(1, len(numbers) + 1)):
        errors.append(f"lesson numbers not continuous: {numbers}")
    for vol in (1, 2):
        pages = [les["page"] for t in data["topics"] if t["volume"] == vol for les in t["lessons"]]
        if pages != sorted(pages):
            errors.append(f"volume {vol} pages not increasing: {pages}")
    for t in data["topics"]:
        if t["lessons"][0]["page"] != t["page"]:
            errors.append(f"topic {t['number']} page {t['page']} != first lesson page")
    defined = {s["id"] for s in data["skills"]}
    used = {s for les in lessons for s in les["skills"]}
    errors += [f"undefined skill: {s}" for s in sorted(used - defined)]
    errors += [f"unused skill: {s}" for s in sorted(defined - used)]
    errors += [f"lesson {les['number']} has no skills" for les in lessons if not les["skills"]]
    return errors


def main() -> int:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    data = build()
    errors = validate(data)
    if errors:
        sys.stderr.write("\n".join(errors) + "\n")
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    n_lessons = sum(len(t["lessons"]) for t in data["topics"])
    sys.stdout.write(f"wrote {out} - {len(data['topics'])} topics, {n_lessons} lessons, {len(data['skills'])} skills\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
