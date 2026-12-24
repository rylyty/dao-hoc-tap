"""Build data/grade2/vietnamese/topic.json from the Tiếng Việt 2 (Kết nối tri thức) tables of contents.

Source: assets/grade2/vietnamese/text-book/, Mục lục of Tập 1 (PDF p.5-9) and Tập 2 (PDF p.4-8).
Titles, weeks and printed pages are transcribed; skills are derived from the lesson wording by
the keyword rules below (this project's classification, not the book's).

Usage: python tools/build_topics_vi.py [output_path]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from content_common import DATA, check_increasing, check_skill_usage, finish

DEFAULT_OUT = DATA / "grade2" / "vietnamese" / "topic.json"
PDF_PAGE_OFFSET = 1  # printed page + 1, checked on the TOC pages of both volumes
VOLUMES = [
    {"volume": 1, "semester": 1, "file": "assets/grade2/vietnamese/text-book/SGK - Tiếng Việt 2 - Tập 1 - Chương trình mới.pdf", "pdf_page_offset": PDF_PAGE_OFFSET},
    {"volume": 2, "semester": 2, "file": "assets/grade2/vietnamese/text-book/SGK - Tiếng Việt 2 - Tập 2 - Chương trình mới.pdf", "pdf_page_offset": PDF_PAGE_OFFSET},
]
STRANDS = {"reading": "Đọc", "writing": "Viết", "speaking_listening": "Nói và nghe", "language": "Kiến thức tiếng Việt"}
SKILLS: dict[str, tuple[str, str]] = {
    "reading-comprehension": ("reading", "Đọc hiểu văn bản"),
    "extended-reading": ("reading", "Đọc mở rộng"),
    "uppercase-handwriting": ("writing", "Viết chữ hoa"),
    "dictation": ("writing", "Nghe – viết"),
    "alphabet": ("writing", "Bảng chữ cái"),
    "spelling-distinction": ("writing", "Phân biệt chính tả"),
    "capitalize-person-names": ("writing", "Viết hoa tên người"),
    "capitalize-place-names": ("writing", "Viết hoa tên riêng địa lí"),
    "write-narrative": ("writing", "Viết đoạn văn kể"),
    "write-description": ("writing", "Viết đoạn văn tả"),
    "write-introduction": ("writing", "Viết đoạn văn giới thiệu"),
    "write-feelings": ("writing", "Viết đoạn văn thể hiện tình cảm"),
    "write-practical-text": ("writing", "Viết văn bản thông thường (thời gian biểu, danh sách, thiệp, tin nhắn, lời xin lỗi, lời cảm ơn)"),
    "storytelling": ("speaking_listening", "Kể chuyện"),
    "speaking-on-topic": ("speaking_listening", "Nói theo chủ đề"),
    "words-things": ("language", "Từ ngữ chỉ sự vật"),
    "words-actions": ("language", "Từ ngữ chỉ hoạt động"),
    "words-qualities": ("language", "Từ ngữ chỉ đặc điểm"),
    "vocabulary-expansion": ("language", "Mở rộng vốn từ theo chủ điểm"),
    "sentence-introduce": ("language", "Câu giới thiệu"),
    "sentence-action": ("language", "Câu nêu hoạt động"),
    "sentence-quality": ("language", "Câu nêu đặc điểm"),
    "punct-period": ("language", "Dấu chấm"),
    "punct-question": ("language", "Dấu chấm hỏi"),
    "punct-exclamation": ("language", "Dấu chấm than"),
    "punct-comma": ("language", "Dấu phẩy"),
}

# Themes: (volume, title, page). Lessons: R = reading + uppercase letters + speaking,
# P = reading + dictation/spelling + language practice + composition. Weeks with review only: V.
T = "theme"
BOOK = [
    (T, 1, "Em lớn lên từng ngày", 9),
    ("R", 1, 1, "Tôi là học sinh lớp 2", 10, "A", "Những ngày hè của em"),
    ("P", 1, 2, "Ngày hôm qua đâu rồi?", 13, None, ("Bảng chữ cái",), "Từ ngữ chỉ sự vật, hoạt động; Câu giới thiệu", "Viết đoạn văn giới thiệu bản thân", 16),
    ("R", 2, 3, "Niềm vui của Bi và Bống", 17, "Ă, Â", "Kể chuyện Niềm vui của Bi và Bống"),
    ("P", 2, 4, "Làm việc thật là vui", 20, None, ("Bảng chữ cái",), "Từ ngữ chỉ sự vật, hoạt động; Câu nêu hoạt động", "Viết đoạn văn kể một việc làm ở nhà", 23),
    ("R", 3, 5, "Em có xinh không?", 24, "B", "Kể chuyện Em có xinh không?"),
    ("P", 3, 6, "Một giờ học", 27, None, ("Bảng chữ cái",), "Từ ngữ chỉ đặc điểm; Câu nêu đặc điểm", "Viết đoạn văn kể việc thường làm", 30),
    ("R", 4, 7, "Cây xấu hổ", 31, "C", "Kể chuyện Chú đỗ con"),
    ("P", 4, 8, "Cầu thủ dự bị", 34, None, ("Viết hoa tên người",), "Mở rộng vốn từ về hoạt động thể thao, vui chơi; Câu nêu hoạt động", "Viết đoạn văn kể về một hoạt động thể thao hoặc trò chơi", 38),
    (T, 1, "Đi học vui sao", 39),
    ("R", 5, 9, "Cô giáo lớp em", 40, "D", "Kể chuyện Cậu bé ham học"),
    ("P", 5, 10, "Thời khoá biểu", 43, None, ("Phân biệt: c/k, ch/tr, v/d",), "Từ ngữ chỉ sự vật, hoạt động; Câu nêu hoạt động", "Viết thời gian biểu", 47),
    ("R", 6, 11, "Cái trống trường em", 48, "Đ", "Ngôi trường của em"),
    ("P", 6, 12, "Danh sách học sinh", 51, "Cái trống trường em", ("Phân biệt: g/gh, s/x, dấu hỏi/dấu ngã",), "Từ ngữ chỉ sự vật, đặc điểm; Câu nêu đặc điểm", "Lập danh sách học sinh (tổ)", 54),
    ("R", 7, 13, "Yêu lắm trường ơi!", 55, "E, Ê", "Kể chuyện Bữa ăn trưa"),
    ("P", 7, 14, "Em học vẽ", 58, None, ("Phân biệt: ng/ngh, r/d/gi, an/ang",), "Mở rộng vốn từ chỉ đồ dùng học tập; Dấu chấm, dấu chấm hỏi", "Viết đoạn văn giới thiệu một đồ vật", 62),
    ("R", 8, 15, "Cuốn sách của em", 63, "G", "Kể chuyện Hoạ mi, vẹt và quạ"),
    ("P", 8, 16, "Khi trang sách mở ra", 66, None, ("Viết hoa tên người", "Phân biệt: l/n, ăn/ăng, ân/âng"), "Từ ngữ chỉ đặc điểm; Câu nêu đặc điểm; Dấu chấm, dấu chấm hỏi", "Viết đoạn văn tả đồ dùng học tập", 70),
    ("V", 1, 9, "Ôn tập giữa học kì 1", 71),
    (T, 1, "Niềm vui tuổi thơ", 78),
    ("R", 10, 17, "Gọi bạn", 79, "H", "Kể chuyện Gọi bạn"),
    ("P", 10, 18, "Tớ nhớ cậu", 82, None, ("Phân biệt: c/k, iêu/ươu, en/eng",), "Mở rộng vốn từ về tình cảm bạn bè; Dấu chấm, dấu chấm hỏi, dấu chấm than", "Viết đoạn văn kể về một hoạt động em tham gia cùng bạn", 85),
    ("R", 11, 19, "Chữ A và những người bạn", 86, "I, K", "Niềm vui của em"),
    ("P", 11, 20, "Nhím nâu kết bạn", 89, None, ("Phân biệt: g/gh, iu/ưu, iên/iêng",), "Từ ngữ chỉ đặc điểm, hoạt động; Câu nêu hoạt động", "Viết đoạn văn kể về một giờ ra chơi", 93),
    ("R", 12, 21, "Thả diều", 94, "L", "Kể chuyện Chúng mình là bạn"),
    ("P", 12, 22, "Tớ là lê-gô", 97, "Đồ chơi yêu thích", ("Phân biệt: ng/ngh, ch/tr, uôn/uông",), "Từ ngữ chỉ sự vật, đặc điểm; Câu nêu đặc điểm", "Viết đoạn văn giới thiệu một đồ chơi", 100),
    ("R", 13, 23, "Rồng rắn lên mây", 101, "M", "Kể chuyện Búp bê biết khóc"),
    ("P", 13, 24, "Nặn đồ chơi", 104, None, ("Phân biệt: d/gi, s/x, ươn/ương",), "Mở rộng vốn từ về đồ chơi; Dấu phẩy", "Viết đoạn văn tả đồ chơi", 107),
    (T, 1, "Mái ấm gia đình", 108),
    ("R", 14, 25, "Sự tích hoa tỉ muội", 109, "N", "Kể chuyện Hai anh em"),
    ("P", 14, 26, "Em mang về yêu thương", 112, None, ("Phân biệt: iên/yên/uyên, r/d/gi, ai/ay",), "Mở rộng vốn từ về gia đình, từ ngữ chỉ đặc điểm; Câu nêu đặc điểm", "Viết đoạn văn kể một việc người thân đã làm cho em", 115),
    ("R", 15, 27, "Mẹ", 116, "O", "Kể chuyện Sự tích cây vú sữa"),
    ("P", 15, 28, "Trò chơi của bố", 119, None, ("Viết hoa tên riêng địa lí", "Phân biệt: l/n, ao/au"), "Mở rộng vốn từ về tình cảm gia đình; Dấu chấm, dấu chấm hỏi, dấu chấm than", "Viết đoạn văn thể hiện tình cảm với người thân", 122),
    ("R", 16, 29, "Cánh cửa nhớ bà", 123, "Ô, Ơ", "Kể chuyện Bà cháu"),
    ("P", 16, 30, "Thương ông", 126, None, ("Phân biệt: ch/tr, ac/at",), "Từ ngữ chỉ sự vật, hoạt động; Câu nêu hoạt động", "Viết đoạn văn kể về việc đã làm cùng người thân", 129),
    ("R", 17, 31, "Ánh sáng của yêu thương", 130, "P", "Kể chuyện Ánh sáng của yêu thương"),
    ("P", 17, 32, "Chơi chong chóng", 133, None, ("Phân biệt: iu/ưu, ăt/ăc, ât/âc",), "Mở rộng vốn từ về tình cảm gia đình; Dấu phẩy", "Viết tin nhắn", 136),
    ("V", 1, 18, "Ôn tập và Đánh giá cuối học kì 1", 137),
    (T, 2, "Vẻ đẹp quanh em", 8),
    ("R", 19, 1, "Chuyện bốn mùa", 9, "Q", "Kể chuyện Chuyện bốn mùa"),
    ("P", 19, 2, "Mùa nước nổi", 12, None, ("Phân biệt: c/k, ch/tr, ac/at",), "Mở rộng vốn từ về các mùa; Dấu chấm, dấu chấm hỏi", "Viết đoạn văn tả một đồ vật", 15),
    ("R", 20, 3, "Hoạ mi hót", 16, "R", "Kể chuyện Hồ nước và mây"),
    ("P", 20, 4, "Tết đến rồi", 19, None, ("Phân biệt: g/gh, s/x, uc/ut",), "Mở rộng vốn từ về ngày Tết; Dấu chấm, dấu chấm hỏi", "Viết thiệp chúc Tết", 22),
    ("R", 21, 5, "Giọt nước và biển lớn", 23, "S", "Kể chuyện Chiếc đèn lồng"),
    ("P", 21, 6, "Mùa vàng", 26, None, ("Phân biệt: ng/ngh, r/d/gi, uc/ưt",), "Mở rộng vốn từ về cây cối", "Viết đoạn văn kể về việc chăm sóc cây cối", 30),
    ("R", 22, 7, "Hạt thóc", 31, "T", "Kể chuyện Sự tích cây khoai lang"),
    ("P", 22, 8, "Luỹ tre", 34, None, ("Phân biệt: uynh/uych, l/n, iêt/iêc",), "Mở rộng vốn từ về thiên nhiên; Câu nêu đặc điểm", "Viết đoạn văn kể lại một sự việc đã chứng kiến hoặc tham gia", 37),
    (T, 2, "Hành tinh xanh của em", 38),
    ("R", 23, 9, "Vè chim", 39, "U, Ư", "Kể chuyện Cảm ơn hoạ mi"),
    ("P", 23, 10, "Khủng long", 42, None, ("Phân biệt: uya/uyu, iêu/ươu, uôt/uôc",), "Mở rộng vốn từ về muông thú; Dấu chấm, dấu chấm hỏi, dấu chấm than", "Viết đoạn văn giới thiệu tranh ảnh về một con vật", 45),
    ("R", 24, 11, "Sự tích cây thì là", 46, "V", "Kể chuyện Sự tích cây thì là"),
    ("P", 24, 12, "Bờ tre đón khách", 49, None, ("Phân biệt: d/gi, iu/ưu, ươc/ươt",), "Mở rộng vốn từ về vật nuôi; Câu nêu đặc điểm của các loài vật", "Viết đoạn văn kể về hoạt động của con vật", 53),
    ("R", 25, 13, "Tiếng chổi tre", 54, "X", "Kể chuyện Hạt giống nhỏ"),
    ("P", 25, 14, "Cỏ non cười rồi", 57, None, ("Phân biệt: ng/ngh, tr/ch, êt/êch",), "Mở rộng vốn từ về bảo vệ môi trường; Dấu phẩy", "Viết lời xin lỗi", 60),
    ("R", 26, 15, "Những con sao biển", 61, "Y", "Bảo vệ môi trường"),
    ("P", 26, 16, "Tạm biệt cánh cam", 64, None, ("Phân biệt: oanh/oach, s/x, dấu hỏi/dấu ngã",), "Mở rộng vốn từ về các loài vật nhỏ bé; Dấu chấm, dấu chấm hỏi", "Viết đoạn văn kể về việc làm để bảo vệ môi trường", 67),
    ("V", 2, 27, "Ôn tập giữa học kì 2", 68),
    (T, 2, "Giao tiếp và kết nối", 76),
    ("R", 28, 17, "Những cách chào độc đáo", 77, "A (kiểu 2)", "Kể chuyện Lớp học viết thư"),
    ("P", 28, 18, "Thư viện biết đi", 80, None, ("Phân biệt: d/gi, ch/tr, dấu hỏi/dấu ngã",), "Luyện tập sử dụng dấu câu: dấu chấm, dấu chấm than, dấu phẩy", "Viết đoạn văn giới thiệu một đồ dùng học tập", 83),
    ("R", 29, 19, "Cảm ơn anh hà mã", 84, "M (kiểu 2)", "Kể chuyện Cảm ơn anh hà mã"),
    ("P", 29, 20, "Từ chú bồ câu đến in-tơ-nét", 87, None, ("Phân biệt: eo/oe, l/n, ên/ênh",), "Mở rộng vốn từ về giao tiếp, kết nối; Dấu chấm, dấu phẩy", "Viết đoạn văn tả một đồ dùng trong gia đình", 90),
    (T, 2, "Con người Việt Nam", 91),
    ("R", 30, 21, "Mai An Tiêm", 92, "N (kiểu 2)", "Kể chuyện Mai An Tiêm"),
    ("P", 30, 22, "Thư gửi bố ngoài đảo", 95, None, ("Phân biệt: d/gi, s/x, ip/iêp",), "Mở rộng vốn từ về nghề nghiệp", "Viết lời cảm ơn các chú bộ đội hải quân", 99),
    ("R", 31, 23, "Bóp nát quả cam", 100, "Q (kiểu 2)", "Kể chuyện Bóp nát quả cam"),
    ("P", 31, 24, "Chiếc rễ đa tròn", 104, None, ("Viết hoa tên người", "Phân biệt: iu/ưu, im/iêm"), "Mở rộng vốn từ về Bác Hồ và nhân dân", "Viết đoạn văn kể một sự việc", 108),
    (T, 2, "Việt Nam quê hương em", 109),
    ("R", 32, 25, "Đất nước chúng mình", 110, "V (kiểu 2)", "Kể chuyện Thánh Gióng"),
    ("P", 32, 26, "Trên các miền đất nước", 113, None, ("Viết hoa tên riêng địa lí", "Phân biệt: ch/tr, iu/iêu"), "Mở rộng vốn từ về sản phẩm truyền thống của đất nước; Câu giới thiệu", "Viết đoạn văn giới thiệu một đồ vật được làm từ tre hoặc gỗ", 118),
    ("R", 33, 27, "Chuyện quả bầu", 119, "Ôn A, M, N (kiểu 2)", "Kể chuyện Chuyện quả bầu"),
    ("P", 33, 28, "Khám phá đáy biển ở Trường Sa", 122, None, ("Phân biệt: it/uyt, ươu/iêu, in/inh",), "Mở rộng vốn từ về các loài vật dưới biển; Dấu chấm, dấu phẩy", "Viết đoạn văn kể về một buổi đi chơi", 125),
    ("R", 34, 29, "Hồ Gươm", 126, "Ôn Q, V (kiểu 2)", "Nói về quê hương, đất nước em"),
    ("P", 34, 30, "Cánh đồng quê em", 129, None, ("Viết hoa tên riêng địa lí", "Phân biệt: r/d/gi, dấu hỏi/dấu ngã"), "Mở rộng vốn từ về nghề nghiệp", "Viết đoạn văn kể về công việc của một người", 132),
    ("V", 2, 35, "Ôn tập và Đánh giá cuối học kì 2", 133),
]
NOTES = {(2, 6): "Spelling pair printed as 'uc/ưt' in the table of contents; check the lesson page."}


def language_skills(text: str) -> list[str]:
    low = text.lower()
    skills = []
    if "mở rộng vốn từ" in low:
        skills.append("vocabulary-expansion")
    for phrase in re.findall(r"từ ngữ chỉ ([^;]+)", low):
        skills += [sid for key, sid in (("sự vật", "words-things"), ("hoạt động", "words-actions"), ("đặc điểm", "words-qualities")) if key in phrase]
    skills += [sid for key, sid in (("câu giới thiệu", "sentence-introduce"), ("câu nêu hoạt động", "sentence-action"), ("câu nêu đặc điểm", "sentence-quality")) if key in low]
    if re.search(r"dấu chấm(?! hỏi| than)", low):
        skills.append("punct-period")
    skills += [sid for key, sid in (("dấu chấm hỏi", "punct-question"), ("dấu chấm than", "punct-exclamation"), ("dấu phẩy", "punct-comma")) if key in low]
    return skills


def composition_skill(text: str) -> str:
    low = text.lower()
    if re.search(r"\bkể\b", low):
        return "write-narrative"
    if re.search(r"\btả\b", low):
        return "write-description"
    if "giới thiệu" in low:
        return "write-introduction"
    if "tình cảm" in low:
        return "write-feelings"
    return "write-practical-text"


def uppercase(spec: str) -> dict:
    review = spec.startswith("Ôn ")
    style = 2 if "kiểu 2" in spec else 1
    letters = re.sub(r"^Ôn |\s*\(kiểu 2\)", "", spec).split(", ")
    return {"letters": letters, "style": style, "review": review}


def reading_lesson(row: tuple, volume: int) -> dict:
    _, week, n, title, page, letters, speaking = row
    is_story = speaking.startswith("Kể chuyện ")
    return {
        "number": n, "title": title, "kind": "reading-speaking", "week": week, "page": page,
        "writing": {"uppercase": uppercase(letters)},
        "speaking": {"kind": "storytelling" if is_story else "topic", "title": speaking.removeprefix("Kể chuyện ")},
        "skills": ["reading-comprehension", "uppercase-handwriting", "storytelling" if is_story else "speaking-on-topic"],
    }


def practice_lesson(row: tuple, volume: int) -> dict:
    _, week, n, title, page, dictation, extras, language, composition, more_page = row
    spelling = [p for e in extras if e.startswith("Phân biệt: ") for p in e.removeprefix("Phân biệt: ").split(", ")]
    skills = ["reading-comprehension", "dictation"]
    skills += [sid for key, sid in (("Bảng chữ cái", "alphabet"), ("Viết hoa tên người", "capitalize-person-names"), ("tên riêng địa lí", "capitalize-place-names")) if any(key in e for e in extras)]
    if spelling:
        skills.append("spelling-distinction")
    skills += language_skills(language) + [composition_skill(composition), "extended-reading"]
    lesson = {
        "number": n, "title": title, "kind": "reading-writing-practice", "week": week, "page": page,
        "writing": {"dictation": dictation or title, "spelling": spelling, "other": [e for e in extras if not e.startswith("Phân biệt: ")]},
        "practice": {"language": language, "composition": composition},
        "extended_reading_page": more_page,
        "skills": list(dict.fromkeys(skills)),
    }
    if (volume, n) in NOTES:
        lesson["note"] = NOTES[(volume, n)]
    return lesson


def build() -> dict:
    topics: list[dict] = []
    for row in BOOK:
        kind = row[0]
        if kind == T:
            _, volume, title, page = row
            topics.append({"kind": "theme", "volume": volume, "title": title, "page": page, "lessons": []})
        elif kind == "V":
            _, volume, week, title, page = row
            topics.append({"kind": "review", "volume": volume, "week": week, "title": title, "page": page, "lessons": []})
        else:
            topic = topics[-1]
            lesson = (reading_lesson if kind == "R" else practice_lesson)(row, topic["volume"])
            lesson["id"] = f"g2-tv-v{topic['volume']}-b{lesson['number']:02d}"
            lesson["pdf_page"] = lesson["page"] + PDF_PAGE_OFFSET
            topic["lessons"].append(dict(sorted(lesson.items(), key=lambda kv: kv[0] != "id")))
    themes = 0
    for t in topics:
        t["semester"] = t["volume"]
        if t["kind"] == "theme":
            themes += 1
            t["id"], t["number"] = f"g2-tv-cd{themes:02d}", themes
            t["strands"] = sorted({SKILLS[s][0] for les in t["lessons"] for s in les["skills"]}, key=list(STRANDS).index)
        else:
            t["id"] = f"g2-tv-review-w{t['week']:02d}"
    return {
        "schema_version": 1, "subject": "vietnamese", "grade": 2, "curriculum": "CTGDPT 2018",
        "book": {"title": "Tiếng Việt 2", "series": "Kết nối tri thức với cuộc sống", "publisher": "Nhà xuất bản Giáo dục Việt Nam", "volumes": VOLUMES},
        "strands": [{"id": k, "name": v} for k, v in STRANDS.items()],
        "skills": [{"id": k, "strand": v[0], "name": v[1]} for k, v in SKILLS.items()],
        "topics": topics,
    }


def validate(data: dict) -> list[str]:
    errors: list[str] = []
    for vol, expected in ((1, 32), (2, 30)):
        lessons = [les for t in data["topics"] if t["volume"] == vol for les in t["lessons"]]
        if [les["number"] for les in lessons] != list(range(1, expected + 1)):
            errors.append(f"volume {vol}: lesson numbers not 1..{expected}")
        pages = [p for t in data["topics"] if t["volume"] == vol for p in [t["page"], *(les["page"] for les in t["lessons"])]]
        errors += check_increasing(pages, f"volume {vol} pages")
    weeks = [w for t in data["topics"] for w in ([t["week"]] if "week" in t else [les["week"] for les in t["lessons"]])]
    if sorted(set(weeks)) != list(range(1, 36)):
        errors.append(f"weeks do not cover 1..35: {sorted(set(weeks))}")
    used = [s for t in data["topics"] for les in t["lessons"] for s in les["skills"]]
    return errors + check_skill_usage(SKILLS, used)


def main() -> int:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    data = build()
    lessons = sum(len(t["lessons"]) for t in data["topics"])
    themes = sum(t["kind"] == "theme" for t in data["topics"])
    return finish(out, data, validate(data), f"{themes} themes, {lessons} lessons, {len(data['skills'])} skills")


if __name__ == "__main__":
    sys.exit(main())
