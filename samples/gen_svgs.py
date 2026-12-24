"""Generate sample question + explanation SVGs for two grade-2 questions.

Usage: python gen_svgs.py <output_dir>
"""
import json
import os
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(os.path.join(OUT, "img"), exist_ok=True)

# ── Shared visual tokens ────────────────────────────────────────────────
BG = "#FFF8EC"
INK = "#1F2A44"
SUB = "#5B6478"
LAN = "#3B82F6"        # Lan's marbles
LAN_D = "#1D4ED8"
NAM = "#22A06B"        # Nam's marbles
NAM_D = "#15803D"
HI = "#E5484D"         # carry / highlight
FRAME = "#C9B99A"
FONT = "'Be Vietnam Pro', 'Nunito', 'Segoe UI', Arial, sans-serif"


def svg(w, h, title, desc, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" '
            f'aria-labelledby="t d" font-family="{FONT}">\n'
            f'  <title id="t">{title}</title>\n  <desc id="d">{desc}</desc>\n'
            f'  <rect width="{w}" height="{h}" rx="16" fill="{BG}"/>\n{body}</svg>\n')


def text(x, y, s, size=18, weight=600, fill=INK, anchor="middle"):
    return f'  <text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>\n'


def marble(cx, cy, color, dark, r=8):
    return (f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" stroke="{dark}" stroke-width="1.5"/>\n'
            f'  <circle cx="{cx - r * 0.35}" cy="{cy - r * 0.35}" r="{r * 0.3}" fill="#fff" opacity="0.7"/>\n')


def ten_frame(x, y, fills, cell=22):
    """fills: list of up to 10 (color, dark) tuples, filled left→right, top→bottom."""
    out = [f'  <rect x="{x}" y="{y}" width="{cell * 5}" height="{cell * 2}" rx="4" fill="#fff" stroke="{FRAME}" stroke-width="1.5"/>\n']
    for c in range(1, 5):
        out.append(f'  <line x1="{x + c * cell}" y1="{y}" x2="{x + c * cell}" y2="{y + cell * 2}" stroke="{FRAME}" stroke-width="1"/>\n')
    out.append(f'  <line x1="{x}" y1="{y + cell}" x2="{x + cell * 5}" y2="{y + cell}" stroke="{FRAME}" stroke-width="1"/>\n')
    for i, (col, dark) in enumerate(fills):
        cx = x + (i % 5) * cell + cell / 2
        cy = y + (i // 5) * cell + cell / 2
        out.append(marble(cx, cy, col, dark))
    return "".join(out)


def frames_for(n, color, dark):
    """Split n marbles into ten-frame fill lists."""
    full, rest = divmod(n, 10)
    lists = [[(color, dark)] * 10 for _ in range(full)]
    if rest:
        lists.append([(color, dark)] * rest)
    return lists


# ═════════════════════════════════════════════════════════════════════════
# Question 1 — 35 + 18 marbles
# ═════════════════════════════════════════════════════════════════════════
def q1_prompt():
    b = []
    # Lan panel
    b.append(f'  <rect x="24" y="24" width="252" height="292" rx="12" fill="#fff" stroke="#E7DCC6"/>\n')
    b.append(text(150, 56, "Lan có", 20))
    for i, fills in enumerate(frames_for(35, LAN, LAN_D)):
        b.append(ten_frame(95, 76 + i * 54, fills))
    b.append(text(150, 302, "35 viên", 18, 700, LAN_D))
    # plus
    b.append(text(320, 182, "+", 44, 700, SUB))
    # Nam panel
    b.append(f'  <rect x="364" y="24" width="252" height="292" rx="12" fill="#fff" stroke="#E7DCC6"/>\n')
    b.append(text(490, 56, "Nam cho thêm", 20))
    for i, fills in enumerate(frames_for(18, NAM, NAM_D)):
        b.append(ten_frame(435, 76 + i * 54, fills))
    b.append(text(490, 302, "18 viên", 18, 700, NAM_D))
    # question strip
    b.append(f'  <rect x="170" y="336" width="300" height="44" rx="22" fill="#fff" stroke="{INK}" stroke-width="1.5" stroke-dasharray="6 4"/>\n')
    b.append(text(320, 365, "Lan có tất cả: ? viên bi", 18, 700))
    return svg(640, 400, "Lan có 35 viên bi, Nam cho thêm 18 viên",
               "Bên trái là 35 viên bi xanh dương của Lan xếp trong 4 khung mười ô; bên phải là 18 viên bi xanh lá Nam cho thêm. Câu hỏi: Lan có tất cả bao nhiêu viên bi?",
               "".join(b))


def q1_solution():
    b = []
    # Step 1: combine ones
    b.append(f'  <circle cx="44" cy="44" r="16" fill="{INK}"/>\n' + text(44, 50, "1", 16, 700, "#fff"))
    b.append(text(72, 50, "Gộp hàng đơn vị: 5 + 8 = 13", 18, 700, INK, "start"))
    mixed = [(LAN, LAN_D)] * 5 + [(NAM, NAM_D)] * 5
    b.append(ten_frame(60, 76, mixed))
    b.append(text(232, 104, "= 10 viên", 16, 600, SUB, "start"))
    b.append(ten_frame(60, 132, [(NAM, NAM_D)] * 3))
    b.append(text(232, 160, "còn 3 viên", 16, 600, SUB, "start"))
    b.append(f'  <rect x="52" y="196" width="296" height="40" rx="10" fill="#FDECEC" stroke="{HI}"/>\n')
    b.append(text(200, 222, "Đủ 10 viên → đổi thành 1 chục, nhớ 1", 15, 700, HI))

    # Step 2: column addition
    b.append(f'  <circle cx="404" cy="44" r="16" fill="{INK}"/>\n' + text(404, 50, "2", 16, 700, "#fff"))
    b.append(text(432, 50, "Đặt tính rồi tính", 18, 700, INK, "start"))
    tx, ox = 492, 532               # tens / ones column x
    b.append(text(tx - 10, 92, "1", 16, 700, HI))                       # carry
    b.append(text(tx, 122, "3", 34, 700, LAN_D) + text(ox, 122, "5", 34, 700, LAN_D))
    b.append(text(452, 166, "+", 34, 700, SUB))
    b.append(text(tx, 166, "1", 34, 700, NAM_D) + text(ox, 166, "8", 34, 700, NAM_D))
    b.append(f'  <line x1="444" y1="182" x2="556" y2="182" stroke="{INK}" stroke-width="2.5"/>\n')
    b.append(text(tx, 222, "5", 34, 700) + text(ox, 222, "3", 34, 700))
    b.append(text(tx, 252, "chục", 12, 600, SUB) + text(ox, 252, "đ.vị", 12, 600, SUB))

    # Step 3: answer strip
    b.append(f'  <circle cx="44" cy="282" r="16" fill="{INK}"/>\n' + text(44, 288, "3", 16, 700, "#fff"))
    b.append(text(72, 288, "Hàng chục: 3 + 1 + 1 (nhớ) = 5", 18, 700, INK, "start"))
    # 3 tens from Lan, 1 ten from Nam, the new mixed ten from step 1, then the 3 left over
    final = [[(LAN, LAN_D)] * 10] * 3 + [[(NAM, NAM_D)] * 10, mixed, [(NAM, NAM_D)] * 3]
    for i, fills in enumerate(final):
        b.append(ten_frame(16 + i * 104, 308, fills, cell=18))
    b.append(f'  <rect x="170" y="364" width="300" height="44" rx="22" fill="{INK}"/>\n')
    b.append(text(320, 393, "Lan có tất cả 53 viên bi", 18, 700, "#fff"))
    return svg(640, 428, "Lời giải: 35 + 18 = 53",
               "Bước 1: gộp 5 và 8 viên được 13, đủ một chục và còn 3. Bước 2: đặt tính cột dọc 35 cộng 18, nhớ 1 sang hàng chục. Bước 3: hàng chục 3 cộng 1 cộng 1 bằng 5, đáp số 53 viên bi.",
               "".join(b))


# ═════════════════════════════════════════════════════════════════════════
# Question 2 — count triangles (apex A, base B D E C)
# ═════════════════════════════════════════════════════════════════════════
A = (0.0, 0.0)
BASE = [(-1.0, 1.0), (-0.3, 1.0), (0.35, 1.0), (1.0, 1.0)]   # B, D, E, C
NAMES = ["B", "D", "E", "C"]
TRI_FILLS = ["#FDE68A", "#BFDBFE", "#BBF7D0"]


def tri_figure(ox, oy, scale, highlight=None, labels=True, stroke=3.0):
    def P(p):
        return (ox + p[0] * scale, oy + p[1] * scale)
    out = []
    if highlight is not None:
        i, j = highlight
        pts = [P(A), P(BASE[i]), P(BASE[j])]
        out.append('  <polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) +
                   f'" fill="{HI}" fill-opacity="0.25" stroke="{HI}" stroke-width="{stroke + 1}" stroke-linejoin="round"/>\n')
    ax, ay = P(A)
    bx, by = P(BASE[0])
    cx, cy = P(BASE[-1])
    out.append(f'  <polygon points="{ax:.1f},{ay:.1f} {bx:.1f},{by:.1f} {cx:.1f},{cy:.1f}" fill="none" stroke="{INK}" stroke-width="{stroke}" stroke-linejoin="round"/>\n')
    for p in BASE[1:-1]:
        x, y = P(p)
        out.append(f'  <line x1="{ax:.1f}" y1="{ay:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="{INK}" stroke-width="{stroke}"/>\n')
    if labels:
        out.append(text(ax, ay - 12, "A", 20, 700))
        for n, p in zip(NAMES, BASE):
            x, y = P(p)
            out.append(text(x, y + 28, n, 20, 700))
    return "".join(out)


def q2_prompt():
    b = [tri_figure(320, 50, 230)]
    return svg(640, 340, "Hình tam giác ABC có hai đoạn thẳng AD và AE",
               "Tam giác lớn ABC, từ đỉnh A kẻ hai đoạn thẳng xuống cạnh BC tại D và E, chia tam giác thành ba phần. Hỏi có bao nhiêu hình tam giác?",
               "".join(b))


def q2_solution():
    groups = [
        ("Tam giác 1 phần", [(0, 1), (1, 2), (2, 3)], TRI_FILLS[0]),
        ("Tam giác 2 phần", [(0, 2), (1, 3)], TRI_FILLS[1]),
        ("Tam giác 3 phần", [(0, 3)], TRI_FILLS[2]),
    ]
    b = []
    y = 24
    for gi, (title, tris, fill) in enumerate(groups):
        b.append(f'  <rect x="20" y="{y}" width="680" height="124" rx="12" fill="#fff" stroke="#E7DCC6"/>\n')
        b.append(f'  <rect x="20" y="{y}" width="150" height="124" rx="12" fill="{fill}"/>\n')
        b.append(text(95, y + 56, title, 15, 700))
        b.append(text(95, y + 84, f"{len(tris)} hình", 22, 700, HI))
        for k, (i, j) in enumerate(tris):
            cx = 250 + k * 170
            b.append(tri_figure(cx, y + 18, 72, highlight=(i, j), labels=False, stroke=2))
            b.append(text(cx, y + 114, "A" + NAMES[i] + NAMES[j], 15, 700, SUB))
        y += 136
    b.append(f'  <rect x="190" y="{y + 4}" width="340" height="44" rx="22" fill="{INK}"/>\n')
    b.append(text(360, y + 33, "3 + 2 + 1 = 6 hình tam giác", 18, 700, "#fff"))
    return svg(720, y + 68, "Lời giải: đếm theo số phần ghép lại",
               "Ba tam giác một phần ABD, ADE, AEC; hai tam giác hai phần ABE, ADC; một tam giác ba phần ABC; tổng cộng 3 cộng 2 cộng 1 bằng 6 hình tam giác.",
               "".join(b))


FILES = {
    "g2-s1-c4-q0041-prompt.svg": q1_prompt(),
    "g2-s1-c4-q0041-solution.svg": q1_solution(),
    "g2-s1-c5-q0007-prompt.svg": q2_prompt(),
    "g2-s1-c5-q0007-solution.svg": q2_solution(),
}
for name, content in FILES.items():
    with open(os.path.join(OUT, "img", name), "w", encoding="utf-8") as f:
        f.write(content)

QUESTIONS = [
    {
        "id": "g2-s1-c4-q0041",
        "type": "multiple_choice",
        "grade": 2,
        "lesson": "g2-math-b20",
        "skills": ["addition-within-100-with-carry"],
        "difficulty": 2,
        "prompt": {
            "text": "Lan có 35 viên bi, Nam cho Lan thêm 18 viên bi. Hỏi Lan có tất cả bao nhiêu viên bi?",
            "images": [{"src": "img/g2-s1-c4-q0041-prompt.svg", "alt": "35 viên bi của Lan và 18 viên bi Nam cho, xếp trong khung mười ô", "width": 640, "height": 400}],
        },
        "choices": ["43", "53", "52", "63"],
        "answer": 1,
        "solution": {
            "text": "35 + 18 = 53. Vậy Lan có tất cả 53 viên bi.",
            "steps": [
                "Gộp hàng đơn vị: 5 + 8 = 13, đủ 10 viên đổi thành 1 chục, còn 3.",
                "Đặt tính cột dọc: viết 3, nhớ 1 sang hàng chục.",
                "Hàng chục: 3 + 1 + 1 = 5. Đáp số: 53 viên bi.",
            ],
            "images": [{"src": "img/g2-s1-c4-q0041-solution.svg", "alt": "Ba bước giải 35 + 18 bằng khung mười ô và đặt tính có nhớ", "width": 640, "height": 428}],
        },
        "source": {"kind": "original", "ref": "Aligned to Toán 2 — Phép cộng có nhớ trong phạm vi 100"},
        "status": "draft",
    },
    {
        "id": "g2-s1-c5-q0007",
        "type": "multiple_choice",
        "grade": 2,
        "lesson": "g2-math-b26",
        "skills": ["counting-figures"],
        "difficulty": 3,
        "prompt": {
            "text": "Trong hình dưới đây có bao nhiêu hình tam giác?",
            "images": [{"src": "img/g2-s1-c5-q0007-prompt.svg", "alt": "Tam giác ABC với hai đoạn thẳng AD và AE", "width": 640, "height": 340}],
        },
        "choices": ["3", "4", "5", "6"],
        "answer": 3,
        "solution": {
            "text": "Đếm theo số phần ghép lại: 3 tam giác một phần, 2 tam giác hai phần, 1 tam giác ba phần. Tổng: 3 + 2 + 1 = 6.",
            "steps": [
                "Tam giác một phần: ABD, ADE, AEC (3 hình).",
                "Tam giác hai phần: ABE, ADC (2 hình).",
                "Tam giác ba phần: ABC (1 hình).",
            ],
            "images": [{"src": "img/g2-s1-c5-q0007-solution.svg", "alt": "Sáu tam giác được tô màu riêng, xếp theo nhóm 1, 2 và 3 phần", "width": 720, "height": 476}],
        },
        "source": {"kind": "original"},
        "status": "draft",
    },
]
with open(os.path.join(OUT, "questions.sample.json"), "w", encoding="utf-8") as f:
    json.dump(QUESTIONS, f, ensure_ascii=False, indent=2)

# preview page
cards = "".join(
    f'<section><h2>{q["id"]} — {q["prompt"]["text"]}</h2>'
    f'<div class="row"><figure><img src="{q["prompt"]["images"][0]["src"]}"><figcaption>Question image</figcaption></figure>'
    f'<figure><img src="{q["solution"]["images"][0]["src"]}"><figcaption>Explanation image</figcaption></figure></div></section>'
    for q in QUESTIONS)
with open(os.path.join(OUT, "preview.html"), "w", encoding="utf-8") as f:
    f.write('<!doctype html><meta charset="utf-8"><title>Question image samples</title>'
            '<style>body{font-family:Segoe UI,Arial,sans-serif;background:#f4f1ea;margin:24px;color:#1F2A44}'
            'h2{font-size:16px}.row{display:flex;gap:24px;align-items:flex-start;flex-wrap:wrap}'
            'figure{margin:0}img{width:520px;display:block}figcaption{font-size:12px;color:#5B6478;margin-top:4px}</style>'
            + cards)
print("ok:", ", ".join(FILES))
