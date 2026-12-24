"""Publication-specific vector figures. Use research_motion.py --plates.

Coordinates are baseline positions in a 1560-unit artboard. Numerical marks use
paper values. Conceptual curves and network links are described in the research notes.
"""

from functools import lru_cache
from html import escape
from math import cos, exp, log, pi, sin

from atlas_ink import BG, INK, RULE, SUB, WASH, B, Engraving, G, O, T
from PIL import ImageFont

PALETTES = [
    "1f302f 485953 00766c 28579d b84b26 804e8b c5c6b8 fffdf6 f2efe3",
    "eef6fc b9cedd 53dbca 9bbaff ffa580 e0a6dc 495b60 14242a 21343b",
]


@lru_cache(None)
def font(style):
    return ImageFont.truetype(["arial.ttf", "arialbd.ttf", "georgia.ttf"][style], 100)


# Ink, paper and rules stay consistent. Accent pairs follow the subject.
# Colours are paired with explicit labels or different shapes in both modes.
ACCENTS = {
    "AE2020": ("6744a2 224887 b83a55 007574", "d0afff 90bfff ff94b4 69dfcb"),
    "AE2024": ("006962 1a5588 b74420 7c487b", "64dfcb 8acaff ffad80 e2a3fa"),
    "AE2026": ("08757b 375497 9b492e 87568e", "5ae1d8 a9bcff f8b894 dfa2ee"),
    "CCR2026": ("206c65 344978 9d4918 825483", "81d8c0 9cc8fa f6b572 d4a6df"),
    "CCR2026-2": ("006e55 354f81 a53c40 905a2c", "8edbb0 a6bdff ffa39c ffd188"),
    "EFC2022": ("007663 245795 b04d1c 7b4482", "6ee3bd 9cc6fb ffbe7a e3a3fa"),
    "Energy2026": ("006a78 3e448d b04039 753774", "6bdeed bdb9ff ffaa95 e3a3fa"),
    "Engineering2022": ("0b6f4f 2a547d be462a 985482", "6cdec2 8acaff ffab80 e3a3fa"),
    "EST2021": ("146e7d 28528b a64922 6e5067", "68dae5 9ebcf4 ffab88 e6c2e9"),
    "EST2026": ("426a29 155d7d b05024 156f69", "b8de77 92ccff ffad7b 65e3bf"),
    "ICAE2020": ("007170 354a84 9d5300 87568e", "59daca a9bcff ffc660 eca7fe"),
    "iScience2023": ("00685f 175c87 b44d21 875735", "67e3c2 8cc6ff ffa371 e5bc8d"),
    "JECC2025": ("126350 2c5382 ad4126 784581", "8ae1bd 8ecaf5 ffa88c dfadf5"),
    "NC2022": ("006c6b 484e96 ae3920 7a4575", "70e7cc a9c1ff ffad89 e4a4e6"),
    "NC2025": ("0f666a 3c4c84 b34621 80406e", "7de3d2 aabaff ffa58f efb4d5"),
    "NC2026": ("036e71 284e82 ae4c28 79458b", "75dfd4 9fc8ff ffa77c dfacf6"),
    "NC2027": ("385965 31509a b54021 7b5383", "9cdddc 92c5ff ffa987 e3a3fa"),
    "NCC2027": ("067464 24559c b6422e 87568e", "6de4be 92beff ffa27b e3a3fa"),
    "NS2024": ("006845 155c7b a94917 8a407a", "68e3b6 94ccff ffb773 f6aed9"),
    "RSER2022": ("a94d21 215e75 913646 795085", "ffb271 80d6e4 ff978a e3a3fa"),
    "THESIS2024": ("006857 28508c b54221 794680", "85dda3 95c7fe ffad7b e4aff8"),
}


def trace(coords):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in coords)


class Plate(Engraving):
    def __init__(self, key, dark, object_svg=None):
        self.key = key
        self.dark = dark
        self.h = 1040 if key == "EST2026" else 920
        self.c = ["#" + i for i in PALETTES[dark].split()]
        self.c[T : G + 1] = ["#" + i for i in ACCENTS[key][dark].split()]
        self.parts = []
        self.add = self.parts.append
        self.rect(0, 0, 1560, self.h, BG)
        self.supplies()

    def txt(self, x, y, s, n=25, col=INK, b=0, a="start", lim=None):
        s = str(s)
        if b == 1 and n >= 25 and (len(s) > 4 or n >= 30):
            b = 2
            n += 2
        span = lim if lim else {"start": 1525 - x, "middle": min(x - 25, 1535 - x) * 2, "end": x - 30}[a]
        n = min(n, int(98 * span / max(1, font(b).getlength(s))))
        if n < 19:
            print("Small label", self.key, n, s)
        family = "Georgia,Times New Roman,serif" if b == 2 else "Arial,Liberation Sans,sans-serif"
        self.add(
            f'<text x="{x:g}" y="{y:g}" font-family="{family}" font-size="{n}" font-weight="{700 if b == 1 else 400}" fill="{self.c[col]}" text-anchor="{a}">{escape(s)}</text>'
        )

    def mid(self, x, y, s, n=25, c=INK, b=0, w=None):
        self.txt(x, y, s, n, c, b, "middle", w)

    def end(self, x, y, s, n=25, c=INK, b=0, w=None):
        self.txt(x, y, s, n, c, b, "end", w)

    def rect(self, x, y, w, h, c, r=0, op=1):
        self.add(
            f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{self.c[c]}" opacity="{op}"/>'
        )

    def dot(self, x, y, c=T, r=7, hollow=False):
        self.add(
            f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{self.c[BG if hollow else c]}" stroke="{self.c[c]}" stroke-width="3"/>'
        )

    def path(self, d, c=RULE, w=2, arrow=False, dash=False, fill=None, op=1):
        marker = f' marker-end="url(#m{c})"' if arrow else ""
        dotted = ' stroke-dasharray="7 7"' if dash else ""
        self.add(
            f'<path d="{d}" stroke="{self.c[c]}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" fill="{self.c[fill] if fill is not None else "none"}" opacity="{op}"{marker}{dotted}/>'
        )

    def line(self, x, y, u, v, c=RULE, w=2, arrow=False, dash=False):
        self.path(f"M{x:g} {y:g}L{u:g} {v:g}", c, w, arrow, dash)

    def link(self, x, y, u, v, c=T, w=3, dash=False):
        z = (x + u) / 2
        self.path(f"M{x} {y}C{z} {y} {z} {v} {u} {v}", c, w, True, dash)

    def node(self, x, y, w, s, sub="", c=T):
        self.wash(x, y, w * 0.50, 39 if sub else 27, c, 0.25)
        self.mid(x, y - (6 if sub else -8), s, 25, c, 1, w - 22)
        if sub:
            self.mid(x, y + 24, sub, 22, INK, 0, w - 20)

    def axis(self, x, y, w, m, ticks, height=0, suffix=""):
        self.line(x, y, x + w, y, SUB, 1.6)
        for v in ticks:
            z = x + v * w / m
            if height:
                self.line(z, y - 2, z, y - height, RULE, 1.3, False, True)
            self.dot(z, y, SUB, 1.6)
            self.mid(z, y + 32, f"{v:g}{suffix}", 21, SUB)

    def bar(self, x, y, w, f, label, c=T, h=20):
        self.rect(x, y - h / 2, w, h, RULE, 1, 0.30)
        self.rect(x, y - h / 2, w * f, h, c, 1, 0.87)
        self.txt(x + w * f + 13, y + 8, label, 24, c, 1)

    def range(self, x, y, w, lo, hi, m, c=T, point=None):
        self.line(x, y, x + w, y, RULE, 2)
        l = x + w * lo / m
        u = x + w * hi / m
        self.path(f"M{l} {y}H{u}", c, 17, op=0.16)
        self.line(l, y, u, y, c, 5)
        for a in [l, u]:
            self.dot(a, y, c, 4)
        if point is not None:
            self.dot(x + w * point / m, y, c, 8, True)

    def svg(self, note):
        markers = "".join(
            f'<marker id="m{i}" viewBox="0 0 12 12" markerUnits="userSpaceOnUse" markerWidth="17" markerHeight="17" refX="11" refY="6" orient="auto"><path d="M0 0Q7 2 12 6Q8 9 0 12L3 6Z" fill="{c}"/></marker>'
            for i, c in enumerate(self.c)
        )
        return "\n".join(
            [
                f'<svg xmlns="http://www.w3.org/2000/svg" width="1560" height="{self.h}" viewBox="0 0 1560 {self.h}" role="img" aria-labelledby="title desc">',
                f'<title id="title">{escape(note["title"])}</title><desc id="desc">{escape(note["desc"])}</desc>',
                f"<defs>{markers}</defs>",
                *self.parts,
                "</svg>",
                "",
            ]
        )

    def label(self, x, y, s, c=INK, w=420):
        self.mid(x, y, s, 28, c, 1, w)

    def ring(self, x, y, r, f, c, label):
        a = 6.283185 * r
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{self.c[RULE]}" stroke-width="13"/>')
        self.add(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{self.c[c]}" stroke-width="13" transform="rotate(-90 {x} {y})" stroke-dasharray="{a * f:.3f} {a:.3f}"/>'
        )
        for i in range(20):
            a = i * pi / 10
            self.line(
                x + (r + 10) * cos(a),
                y + (r + 10) * sin(a),
                x + (r + 13) * cos(a),
                y + (r + 13) * sin(a),
                SUB,
                1,
            )
        self.mid(x, y + 10, label, 30, c, 1, 1.72 * r)

    def rule(self, x, y, width, lab, c=INK):
        self.txt(x, y, lab, 24, c, 1, lim=width)
        self.line(x, y + 15, x + width, y + 15, RULE, 1.6)

    def pixels(self, x, y, cols, count, size, ink, filled):
        # One uniform mark per observation. Position encodes count only.
        cells = [[], []]
        for i in range(count):
            a, b = x + i % cols * size, y + (i // cols) * size
            cells[int(i < filled)].append(f"M{a} {b}h{size - 2}v{size - 2}h-{size - 2}Z")
        for j, paths in enumerate(cells):
            if paths:
                self.path(
                    "".join(paths), ink if j else RULE, 0, fill=ink if j else RULE, op=0.96 if j else 0.46
                )

    def sprig(self, x, y, s, c=T):
        self.line(x, y, x, y - 39 * s, c, 1.5)
        for j in range(3):
            for a in [-1, 1]:
                u = y - s * (8 + 10 * j)
                self.path(
                    f"M{x} {u}q{a * 14 * s} 0 {a * 17 * s} {-14 * s}q{-a * 14 * s} 1 {-a * 17 * s} {14 * s}",
                    c,
                    0,
                    fill=c,
                    op=0.72 - j * 0.14,
                )


def coal(p):
    p.works(267, 325, 1.03, B)
    p.txt(63, 386, "108 coal units", 35, INK, 1)
    p.txt(63, 431, "1,230 unit-months", 26, SUB)
    p.txt(63, 505, "Fuel input, electricity output", 25, INK, 1)
    p.txt(63, 543, "and operating hours", 24, INK)
    p.path("M64 572Q186 569 452 574", SUB, 1.5)
    p.txt(63, 619, "Output factor", 32, B, 1)
    p.txt(63, 664, "Unit and time fixed effects", 23, INK)
    p.txt(63, 703, "Fuel properties and operating time", 23, SUB)
    p.path("M470 595C567 536 447 204 563 204", B, 3, True)
    p.path("M469 618C522 625 511 559 563 559", B, 3, True)
    # Fig. 1a–d. Whiskers digitised in PDF points from the supplied vector figure.
    # Upper panels have 0.05 per 55.2 pt, lower panels have 0.5 per 55.2 pt.
    ci = [
        [
            [
                (69.15, 101.76),
                (54.14, 80.66),
                (73.93, 80.13),
                (75.36, 86.92),
                (66.19, 78.51),
                (92.11, 121.15),
            ],
            [(66.15, 95.07), (70.42, 78.93), (74.73, 80.33), (75.13, 81.75), (65.18, 74.59), (91.79, 121.27)],
        ],
        [
            [
                (214.42, 214.42),
                (202.79, 218.59),
                (200.61, 224.27),
                (196.97, 216.62),
                (193.95, 215.18),
                (166.82, 205.25),
            ],
            [
                (214.42, 214.42),
                (199.59, 217.12),
                (196.56, 215.87),
                (192.77, 212.98),
                (190.66, 213.29),
                (165.96, 203.75),
            ],
        ],
    ]
    for j, (title, base, limit) in enumerate(
        [("Spline slope per output point", 73.83, 0.05), ("Load groups vs ≥90%", 214.42, 0.5)]
    ):
        y = 192 + j * 350
        p.txt(584, y - 117, title, 31, INK, 1)
        p.end(1495, y - 117, "95% CI", 22, SUB)
        p.wash(1418, y, 85, 120, O, 0.44)
        for off in [-1, 0, 1]:
            v = y + off * 77
            p.end(646, v + 7, f"{-off * limit:g}".replace("-", "−"), 22, SUB)
            p.line(664, v, 1496, v, SUB if off == 0 else RULE, 1.4, False, off != 0)
        for i, label in enumerate(["≥90", "80–90", "70–80", "60–70", "50–60", "<50"]):
            x = 722 + i * 139
            p.mid(x, y + 114, label + "%", 23, O if i == 5 else SUB, 1)
            for k, c in enumerate([B, O]):
                a, b = ci[j][k][i]
                hi, lo = [y + (q - base) * 77 / 55.2 for q in (a, b)]
                u = x - 12 + 24 * k
                p.path(f"M{u} {hi}V{lo}", c, 13, op=0.22)
                p.line(u, hi, u, lo, c, 2.7)
                p.dot(u, (lo + hi) / 2, c, 6, k == 1)
        p.txt(591, y + 164, "<50%  ·  1 pp drop" if not j else "<50% vs ≥90%", 24, INK, 1)
        for k, c in enumerate([B, O]):
            x = 928 + 265 * k
            p.dot(x, y + 156, c, 7, k == 1)
            p.txt(
                x + 22,
                y + 164,
                [["Energy +2.97%", "CO₂ +2.96%"], ["Energy +25.71%", "CO₂ +26.78%"]][j][k],
                25,
                c,
                1,
            )
    p.txt(64, 807, "China’s coal fleet", 27, INK, 1)
    p.txt(64, 852, "Counterfactuals", 24, SUB)
    p.link(296, 822, 388, 822, T, 3)
    for x, t, n, c in [
        (428, "2023  ·  102.9 Mt CO₂", "Relative to output factors in 2011", T),
        (976, "2024–2060  ·  513.8 Mt CO₂", "Linear decline from 65% to 50%", O),
    ]:
        p.scratch(x, 869, 414, c)
        p.txt(x, 807, t, 32, c, 1)
        p.txt(x, 850, n, 23, INK)


def mobility(p):
    # Two modes feed a closed material cycle, with utilisation kept separate from occupancy.
    for j, (label, distance, occ, c) in enumerate(
        [
            ("Private EV", "15,000 km/yr", "1.4 occupants  ·  9 yr", B),
            ("Shared autonomous EV", "110,000 km/yr", "2.2 occupants  ·  5 yr", T),
        ]
    ):
        x = 237 + 430 * j
        if j:
            p.car(x + 72, 149, 0.77, B)
            p.car(x - 87, 177, 0.71, O)
        p.car(x, 207, 1.02, c)
        p.mid(x, 261, label, 28, c, 1)
        p.mid(x, 305, distance, 26, INK, 1)
        p.mid(x, 342, occ, 23, SUB)
        p.path(f"M{x} 365Q{x} 414 {389 + j * 100} 445", c, 3, True)
    p.wash(447, 631, 276, 218, T, 0.31)
    p.mid(440, 493, "China TIMES 2.0", 30, INK, 1)
    p.mid(440, 532, "Travel demand and fleet size", 23, SUB)
    p.path("M244 495C85 484 70 639 189 711", B, 4, True)
    p.txt(48, 466, "Fleet turnover", 24, B, 1)
    p.mid(284, 772, "New batteries", 25, INK, 1)
    for j in range(5):
        p.brush(f"M{213 + 26 * j} 714v-77h20v77Z", INK, 2, BG, B)
        p.rect(218 + 26 * j, 631, 10, 6, B)
        p.rect(216 + 26 * j, 669, 14, 42, B, 1, 0.45)
    p.link(371, 681, 451, 681, T)
    for j, (sym, num, c) in enumerate([("Li", 3, T), ("Ni", 28, B), ("Co", 27, G), ("Mn", 25, O)]):
        x = 514 + (j % 2) * 93
        y = 641 + (j // 2) * 91
        p.dot(x, y, c, 42, True)
        p.mid(x, y - 10, num, 19, SUB)
        p.mid(x, y + 22, sym, 29, c, 1)
    p.path("M675 711C799 671 823 499 649 493", T, 4, True, True)
    p.mid(441, 854, "Metal recovery   30 / 60 / 90%", 27, T, 1)
    p.path("M537 783Q537 800 490 816", T, 2.6, True)
    p.txt(907, 77, "Shared travel  ·  NDC and CN60", 29, INK, 1)
    p.txt(907, 118, "Maximum share of passenger-km", 23, SUB)
    for j, (vals, c, lab) in enumerate(
        [([12, 30, 45, 50], T, "High"), ([5, 12, 18, 20], B, "Low"), ([0] * 4, SUB, "None")]
    ):
        pts = [(962 + i * 138, 393 - v * 4.1) for i, v in enumerate(vals)]
        p.path(trace(pts), c, 4)
        for i, (x, y) in enumerate(pts):
            p.dot(x, y, c, 6, j == 1)
            if j < 2:
                p.mid(
                    x - (33 if j == 1 and i == 0 else 0),
                    y - (0 if j == 1 and i == 0 else 14),
                    f"{vals[i]}%",
                    21,
                    c,
                    1,
                )
            else:
                p.mid(x, y + 38, 2030 + 10 * i, 22, SUB)
        p.txt(1412, y + 7, lab, 23, c, 1)
    p.txt(905, 525, "CN60  ·  high vs no uptake", 30, INK, 1)
    for i, (name, v, k) in enumerate(
        [
            ("Fleet  ·  2060", "−80.5%", 0.805),
            ("Energy  ·  2060", "−26.5%", 0.265),
            ("Metals  ·  2050", "−77.6%", 0.776),
            ("Materials CO₂  ·  2050", "−23.9 Mt", 0),
        ]
    ):
        y = 604 + i * 82
        p.txt(906, y, name, 24, INK)
        if k:
            p.line(1103, y - 9, 1348, y - 9, RULE, 3)
            p.line(1348 - k * 245, y - 9, 1348, y - 9, T, 10)
            p.dot(1348 - k * 245, y - 9, T, 7)
        p.end(1492, y, v, 31, T, 1)


def shared(p):
    # Conceptual source-to-sink section. Do not scale depth or infer site locations.
    p.txt(59, 72, "484 emission hubs", 32, INK, 1)
    p.txt(59, 113, "Power, steel, cement and ammonia", 24, SUB)
    p.link(458, 94, 553, 94, T)
    p.mid(778, 77, "Source–sink matching", 30, T, 1)
    p.mid(778, 118, "113 candidate storage sites", 24, SUB)
    p.link(990, 94, 1083, 94, T)
    p.mid(1295, 76, "1.74 Gt CO₂/yr", 34, T, 1)
    p.mid(1295, 119, "Shared network  ·  2050", 25, INK)
    p.works(192, 368, 0.74)
    p.hills(336, 368, 566, 76, T)
    p.trees(434, 368, 193, 73, 10)
    p.trees(772, 368, 116, 44, 6)
    p.g(387, 368, 0.73)
    for j in range(3):
        p.brush(f"M{55 * j} -1v-116q19 -34 39 0V0Z", INK, 2, BG, G)
    p.path("M-12 -15V-157H109V-85H174V-4", INK, 6)
    p.path("M-12 -15V-157H109V-85H174V-4", O, 3)
    p.done()
    p.path("M52 369H894C1030 369 1040 459 1200 459H1509V696H52Z", G, 2, fill=G, op=0.13)
    p.path("M896 369H1509V459H1200C1040 459 1030 369 896 369Z", B, 2, fill=B, op=0.21)
    for i in range(8):
        p.path(trace((1175 + j * 5, 380 + i * 9 + 3 * sin(j * 0.42 + i)) for j in range(67)), B, 1.7, op=0.43)

    def layer(x, r):
        return (
            392
            + 90 / (1 + exp(-(x - 1000) / 46))
            + r * (0.85 + 0.16 * cos(x / 95))
            - 53 * exp(-(((x - 711) / 102) ** 2))
            - 46 * exp(-(((x - 1320) / 90) ** 2))
        )

    for r, c in [(51, G), (107, T), (158, G), (184, T)]:
        xs = range(52, 1510, 6)
        p.path(
            trace([(x, layer(x, r)) for x in xs] + [(x, layer(x, r + 24)) for x in reversed(xs)]) + "Z",
            c,
            1.6,
            fill=c,
            op=0.32,
        )
    for r in (52, 157):
        p.etch(
            trace([(x, layer(x, r)) for x in xs] + [(x, layer(x, r + 24)) for x in reversed(xs)]) + "Z",
            G,
            0.6,
        )
    for i in range(28):
        p.path(trace((x, layer(x, 37 + i * 6)) for x in range(52, 1510, 6)), G, 1.2, op=0.43)
    for x, y in [(711, layer(711, 118)), (1320, layer(1320, 118))]:
        p.path(f"M{x - 72} {y + 12}q70 -49 144 0q-72 -14 -144 0Z", T, 2, fill=T, op=0.87)
        for i in range(17):
            p.dot(x + 49 * sin(i * 2.4), y + 15 + 11 * cos(i * 1.7), T, 1.4)
        p.path(f"M{x} 331V{y - 12}", BG, 17)
        p.path(f"M{x} 331V{y - 12}", T, 5, True)
        p.path(f"M{x - 40} 353h80M{x - 34} 365l21 -90h26l21 90M{x - 28} 344l44 -52m-33 0l45 52", INK, 4)
        p.rect(x - 26, 267, 52, 10, O, 2)
    d = "M123 391H913C1034 391 1052 479 1190 479H1320"
    p.path(d, INK, 19)
    p.path(d, BG, 11)
    p.path(d, T, 6)
    for x in [201, 415, 711, 1320]:
        p.dot(x, 391 if x < 900 else 479, T, 10, True)
    for x, y in [(316, 391), (549, 391), (873, 391), (1266, 479)]:
        p.line(x - 30, y, x, y, T, 5, True)
    p.mid(710, 206, "Onshore reservoirs", 27, G, 1)
    p.mid(710, 241, "Inland sedimentary basins", 22, SUB)
    p.mid(1287, 206, "Offshore  ·  11.5%", 28, B, 1)
    p.mid(1287, 241, "Northern South China Sea  ·  0.20 Gt/yr", 23, B)
    p.txt(58, 756, "≈19,000 km of trunk lines", 29, INK, 1)
    p.txt(58, 803, "≈50% of route length overlaps", 24, SUB)
    p.txt(58, 844, "oil and gas corridors", 24, SUB)
    for i, d in enumerate([12, 16, 20, 24]):
        x = 671 + i * 110
        p.dot(x, 772, INK, d * 1.47, True)
        p.dot(x, 772, T, d * 1.47 - 6, True)
        p.mid(x, 856, f"{d}″", 25, INK, 1)
    p.txt(1131, 780, ">65% of pipelines", 30, T, 1)
    p.txt(1131, 827, "12–24 inch diameters", 24, SUB)


def transmission(p):
    # Diagrammatic transmission corridor. Links carry no quantitative line weight.
    p.wash(660, 216, 565, 170, B, 0.22)
    p.hills(58, 366, 1452, 159, B)
    p.sun(1082, 173, 59, O)
    for j in range(4):
        a, b = 96 + 29 * j, 98 + 29 * j
        p.path(
            f"M52 {a + 35}Q138 {a + 78} 227 {a}Q506 {355 + j * 21} 804 {a + 99}Q1068 {391 + j * 17} 1335 {b}Q1417 {b + 78} 1512 {b + 48}",
            INK,
            1.85,
        )
    for x, h in [(223, 319), (805, 190), (1332, 316)]:
        p.grid(x, 367, h, B)
    p.trees(337, 365, 172, 71, 9)
    p.trees(1138, 365, 109, 68, 6)
    p.txt(403, 88, "China TIMES-30PE", 26, B, 1)
    p.txt(403, 129, "30 provinces   ×   4 seasons   ×   5 daily periods", 22, INK)
    p.scratch(64, 373, 1427)
    p.txt(57, 432, "Sending regions", 27, INK, 1)
    p.txt(550, 432, "UHV destinations", 27, INK, 1)
    for lab, y, c, links in [
        ("Inner Mongolia", 553, B, [0, 1, 2]),
        ("Northwest China", 688, T, [3, 4]),
        ("Sichuan", 780, G, [4]),
        ("Yunnan", 845, O, [5]),
    ]:
        for j in links:
            z = 489 + j * 71
            p.link(277, y, 512, z, c, 3.7)
        p.dot(267, y, c, 10, True)
        p.end(239, y + 8, lab, 23, c, 1)
    for j, lab in enumerate(
        ["Beijing–Tianjin–Hebei", "Shandong", "Henan", "Central China", "Yangtze River Delta", "Guangdong"]
    ):
        y = 489 + j * 71
        p.dot(531, y, INK, 7, True)
        p.txt(557, y + 8, lab, 23, INK, 1)
    p.txt(877, 434, "2060 infrastructure", 26, INK, 1)
    p.mid(1236, 434, "CN60", 25, B, 1)
    p.mid(1421, 434, "CN50", 25, T, 1)
    for i, (s, a, b, unit) in enumerate(
        [
            ("UHV capacity", 652, 940, " GW"),
            ("UHV transfers", 2855, 4215, " TWh"),
            ("Storage", 935, 1147, " GW"),
            ("UHV share of transfers", 42.3, 59.7, "%"),
        ]
    ):
        y = 506 + i * 104
        p.txt(877, y, s, 23, INK, 1)
        for x, v, c in [(1236, a, B), (1421, b, T)]:
            p.mid(x, y, f"{v:,}{unit}", 24, c, 1)
            width = 149 * v / b
            p.rect(x - 74, y + 14, 149, 13, RULE, 1, 0.45)
            p.etch(f"M{x - 74} {y + 14}h{width}v13h{-width}Z", c, 0.9)
            p.line(x - 74, y + 28, x - 74 + width, y + 28, c, 2)


def climate(p):
    # The same three representatives are compared across time, temperature, cost and distribution.
    scenarios = [
        ("Climate", B, 2023, 2049, "0", 10.1, 4.13, 11, 198),
        ("Balanced", T, 2027, 2050, "≈−6", 14.7, 3.21, 16, 18),
        ("Affordability", O, 2029, 2055, "−13.6", 17.1, 2.69, 12, 186),
    ]
    # The globe represents the 32-region model, not regional measurements.
    p.wash(270, 270, 218, 226, T, 0.65)
    p.dot(268, 259, B, 171, True)
    p.wash(255, 259, 179, 170, B, 0.55)
    p.g(268, 259, 1, -18)
    for i in range(-4, 5):
        r = 171 * cos(i * pi / 10)
        z = 171 * sin(i * pi / 10)
        p.path(f"M{-r} {z}q{r} {r * 0.29} {2 * r} 0", B, 1.3, op=0.67)
        p.path(f"M0 -171Q{z * 2} 0 0 171", B, 1.4, op=0.72)
    for j, c in enumerate([T, B, O]):
        p.path(f"M-155 {-34 + 46 * j}Q-70 {37 + 47 * j} 35 {-43 + 44 * j}T145 {-51 + 42 * j}", c, 11, op=0.26)
        p.path(f"M-155 {-34 + 46 * j}Q-70 {37 + 47 * j} 35 {-43 + 44 * j}T145 {-51 + 42 * j}", c, 2.5)
    for j in range(32):
        r = 151 * ((j + 0.5) / 32) ** 0.5
        p.dot(r * cos(j * 2.4), r * sin(j * 2.4), [T, B, G][j % 3], 4.2)
    p.done()
    p.path("M73 212C-10 417 544 239 465 132", O, 4, True)
    p.path("M99 188Q207 21 434 94", O, 2, False, True)
    p.mid(269, 488, "400 Gt CO₂ budget", 32, INK, 1)
    p.mid(269, 531, "432 simulated pathways", 25, SUB)
    p.mid(269, 570, "350 uniform  +  82 Bayesian", 23, G, 1)
    p.mid(273, 608, "LLM-coordinated sampling", 22, SUB)
    p.line(269, 619, 269, 650, B, 3, True)
    p.mid(269, 690, "GCAM  ·  32 regions", 28, B, 1)
    p.mid(269, 735, "Energy, land, water and climate", 22, SUB)
    p.mid(269, 793, "24 indicators  ·  12 SDGs", 26, T, 1)
    p.mid(269, 841, "K-means  →  TOPSIS", 24, INK)
    p.path("M437 825Q533 815 531 740", T, 3, True)
    p.txt(550, 71, "Peak and net-zero years", 31, INK, 1)
    p.txt(1120, 71, "2100 CO₂", 23, INK, 1)
    p.end(1491, 71, "Wins vs tax", 23, INK, 1)
    for i, (name, c, peak, zero, end, x, y, wins, bad) in enumerate(scenarios):
        z = 153 + i * 94
        p.txt(550, z + 7, name, 24, c, 1)
        u, v = 729 + (peak - 2020) * 9.6, 729 + (zero - 2020) * 9.6
        p.line(u, z, v, z, c, 4)
        p.dot(u, z, c, 8)
        p.dot(v, z, c, 9, True)
        p.mid(u, z - 20, peak, 22, c, 1)
        p.mid(v, z - 20, "≈" + str(zero), 22, c, 1)
        p.txt(1120, z + 8, end + " Gt/yr", 23, INK)
        p.pixels(1336, z - 12, 12, 24, 8, c, wins)
        p.end(1516, z + 7, f"{wins}/24", 21, c, 1)
    p.txt(552, 412, "Cost as a share of global GDP", 26, INK, 1)
    for v in [2.5, 3, 3.5, 4]:
        y = 792 - (v - 2.5) * 186
        p.end(591, y + 7, f"{v:g}%", 21, SUB)
        p.line(602, y, 1031, y, RULE, 1.5)
    for v in [10, 12, 14, 16, 18]:
        x = 606 + (v - 9) * 46
        p.mid(x, 827, v, 21, SUB)
        p.line(x, 455, x, 793, RULE, 1.2, False, True)
    p.mid(813, 873, "Overshoot (°C·yr)  ·  2020–2100", 23, INK, 1)
    p.txt(1098, 412, "Strictly worst outcomes", 26, INK, 1)
    p.txt(1098, 451, "32 regions × 20 indicators", 22, SUB)
    for i, (name, c, _, _, _, x, y, _, bad) in enumerate(
        scenarios + [("Carbon tax", SUB, None, None, None, 12.55, 3.09, None, 235)]
    ):
        u, v = 606 + (x - 9) * 46, 792 - (y - 2.5) * 186
        p.wash(u, v, 43, 42, c, 0.7)
        p.dot(u, v, c, 11, i == 3)
        a, b = [(749, 474), (869, 608), (894, 714), (688, 644)][i]
        p.rect(a - 74, b - 23, 148, 56, BG, 0, 0.96)
        p.mid(a, b, name, 22, c, 1)
        p.mid(a, b + 27, f"{x} / {y}%", 21, c)
        z = 520 + i * 88
        p.txt(1098, z, name, 23, c, 1)
        p.end(1490, z, f"{bad} / 640", 22, INK, 1)
        p.rect(1098, z + 14, 392, 13, RULE, 1, 0.4)
        p.rect(1098, z + 14, 392 * bad / 640, 13, c)
    p.txt(1098, 867, "3 ties  ·  Tax in 2100  −11.2 Gt/yr", 22, SUB)


def adequacy(p):
    p.wash(232, 177, 227, 146, B, 0.56, -10)
    p.sun(338, 111, 42, O)
    p.brush("M68 115Q54 90 88 80Q99 43 130 60Q185 14 222 79Q267 66 269 115Z", B, 2.6, BG, B)
    for i in range(10):
        p.line(90 + i * 18, 125, 66 + i * 18, 172 - 8 * (i % 3), B, 2)
    p.town(58, 259, 348, 120, B)
    p.mid(231, 312, "Hourly load inputs", 28, B, 1)
    p.mid(231, 348, "Weather × economic activity", 23, SUB)
    p.link(431, 172, 511, 156, B)
    for j, n in enumerate([3, 5, 4, 2]):
        for i in range(n):
            x = 556 + j * 92
            y = 156 + 40 * (i - (n - 1) / 2)
            if j < 3:
                m = [5, 4, 2][j]
                for k in range(m):
                    p.line(x, y, x + 92, 156 + 40 * (k - (m - 1) / 2), RULE, 1.6)
    for j, n in enumerate([3, 5, 4, 2]):
        for i in range(n):
            p.dot(556 + j * 92, 156 + 40 * (i - (n - 1) / 2), [B, T, T, O][j], 9)
    p.label(699, 303, "HELM  ·  test R² > 0.96", T)
    p.line(878, 157, 959, 157, B, 4, True)
    p.wash(1237, 175, 282, 154, O, 0.19)
    p.scratch(1083, 293, 319, O)
    p.label(1244, 102, "2060 hourly demand", B)
    p.mid(1244, 165, "30 provinces × 8,760 hours", 26)
    p.mid(1244, 222, "23,263 TWh annually", 26, INK, 1)
    p.mid(1244, 271, "3,234 GW summer peak", 25, O, 1)
    p.path("M1244 326C1244 399 784 324 784 413", B, 3, True)
    p.node(784, 467, 466, "Dispatch and adequacy", ">300 configurations per pathway", B)
    p.mid(1253, 475, "National adequacy +16.25%", 25, G, 1)
    p.mid(265, 462, "Spatial and temporal shortages", 24, T, 1)
    p.mid(265, 500, "Imports versus local discharge", 23, SUB)
    p.line(470, 467, 538, 467, T, 3, True)
    p.path("M784 518V567", B, 3, True)
    p.txt(63, 615, "Zhejiang adequacy", 27, INK, 1)
    p.grid(457, 730, 120, T)
    for j in range(3):
        p.brush(f"M{415 + 33 * j} 863v-69h27v69Z", B, 2, BG, B)
        p.rect(422 + j * 33, 789, 14, 5, B)
    # Both interventions share the same adequacy axis.
    for x, v in [(555, 30), (700, 40), (845, 50), (990, 60), (1135, 70), (1280, 80)]:
        p.mid(x, 624, f"{v}%", 21, SUB)
        p.line(x, 641, x, 869, RULE, 1.5, False, True)
    for j, (name, lab, l, u, c, delta) in enumerate(
        [
            (
                "Transmission 1× → 3×",
                "Storage fixed at 3 h",
                50.56,
                75.87,
                T,
                "Imports  +64.72 TWh",
            ),
            (
                "Storage 0 → 12 h",
                "Reference transmission",
                36.13,
                54.60,
                B,
                "Discharge  +66.22 TWh",
            ),
        ]
    ):
        y = 691 + j * 147
        p.txt(63, y - 2, name, 25, c, 1)
        p.txt(63, y + 38, lab, 23, SUB)
        a, b = [555 + (v - 30) * 14.5 for v in (l, u)]
        p.line(555, y, 1280, y, RULE, 2)
        p.path(f"M{a} {y}H{b}", c, 30, op=0.14)
        p.line(a, y, b, y, c, 5)
        for z, v in [(a, l), (b, u)]:
            p.dot(z, y, c, 11, z == a)
            p.mid(z, y - 27, f"{v:.2f}%", 23, c, 1)
        p.rect((a + b) / 2 - 151, y + 22, 302, 34, BG)
        p.mid((a + b) / 2, y + 46, delta, 23, INK, 1)
        p.end(1503, y + 11, f"+{u - l:.2f} pp", 30, c, 1)


def nexus(p):
    # Water availability is the common constraint, so show both banks on one cutaway.
    p.txt(55, 74, "4,000+ Latin hypercube cases", 30, INK, 1, lim=422)
    p.txt(55, 117, "Early or later cuts  ×  SDG measures", 23, SUB)
    p.path("M493 86Q555 78 570 119", G, 3, True)
    p.mid(802, 83, "Bioenergy demand", 25, B, 1)
    p.path("M544 152Q788 68 1087 151", B, 3, True)
    p.path("M1088 184Q802 273 547 185", T, 3, True)
    p.mid(808, 269, "Biomass and carbon sinks", 25, T, 1)
    p.mid(280, 206, "China TIMES 2.0", 30, B, 1)
    p.mid(298, 247, "Energy supply and demand", 23, INK)
    p.mid(1312, 174, "GLOBIOM–G4M emulator", 27, T, 1)
    p.mid(1312, 216, "84 optimised land pathways", 23, INK)
    p.hills(209, 482, 1190, 201, T)
    p.brush("M57 491L624 489Q745 588 925 489L1501 485L1500 620Q1166 596 885 628T57 614Z", G, 2, BG)
    for i in range(9):
        y = 504 + 12 * i
        p.path(f"M59 {y}Q350 {y - 28} 633 {y + 4}T1502 {y - 4}", G, 1.2, op=0.62)
    p.etch("M58 560Q639 620 1499 557V614Q1140 610 862 631T58 614Z", G, 0.35)
    p.works(257, 491, 0.75, B)
    p.turbine(475, 488, 189, T, -7)
    p.turbine(573, 488, 110, T, 21)
    p.trees(1208, 487, 279, 212, 15)
    for j in range(7):
        p.wheat(962 + 40 * j, 491, 0.8 + 0.21 * cos(2 * j), O, 5 * j - 16)
    d = "M737 337C835 350 855 385 783 407Q740 429 843 450Q918 471 916 491L798 585L686 585L626 490Q637 467 734 452C611 413 933 377 737 337Z"
    p.brush(d, B, 2.4, BG)
    p.path(d, B, 2, fill=B, op=0.37)
    for i in range(9):
        p.path(f"M{646 + i * 6} {496 + i * 9}q99 -8 {245 - i * 16} 0", B, 1.65)
    p.path("M712 534C524 527 354 585 162 523", B, 4, True)
    p.path("M838 541C998 565 1214 565 1437 512", B, 4, True)
    p.mid(357, 669, "Energy withdrawals", 25, B, 1)
    p.mid(1205, 669, "Irrigation demand", 25, T, 1)
    p.mid(779, 687, "CWatM", 31, B, 1)
    p.mid(779, 727, "Regional water availability", 23, INK)
    p.path("M587 693C75 772 37 695 48 398Q52 294 140 264", G, 3, True, True)
    p.path("M968 694C1482 761 1526 706 1517 428Q1516 256 1441 240", G, 3, True, True)
    for x in (344, 1216):
        p.mid(x, 757, "Water supply and cost", 23, G, 1)
    p.txt(65, 836, "Early action  ·  primary renewables", 27, B, 1)
    for j, (year, value) in enumerate([(2020, 10), (2035, 25), (2060, 64)]):
        x = 140 + 210 * j
        p.mid(x, 916, f"{value}%", 36, B, 1)
        p.mid(x, 976, year, 23, INK)
        if j < 2:
            p.line(x + 73, 909, x + 139, 909, B, 3, True)
    p.txt(802, 822, "Forest sink lost per unit of BECCS removal", 25, T, 1)
    for j, (label, v) in enumerate(
        [
            ("Early  ·  2060", 0.01),
            ("Early  ·  2100", 0.14),
            ("CN60  ·  2060", 0.33),
            ("CN60-SDG  ·  2060", 0.49),
        ]
    ):
        y = 864 + 42 * j
        p.txt(806, y + 7, label, 23, INK, 1)
        p.bar(1065, y, 322, v / 0.5, f"{v:.2f}", T if j < 2 else O, 16)


def hourly(p):
    # Resolution is nested: one year, seasons, weekdays and intraday slices.
    for k, (n, c, r) in enumerate([(4, T, 103), (7, B, 78), (24, G, 53)]):
        for j in range(n):
            p.path(
                trace(
                    (
                        176 + r * cos((j + (i + 0.55) / 21) * 2 * pi / n),
                        149 + r * sin((j + (i + 0.55) / 21) * 2 * pi / n),
                    )
                    for i in range(20)
                ),
                c,
                13 if k < 2 else 6,
                op=0.5 + 0.45 * (j % 2),
            )
    p.path("M176 119V149l20 14", T, 4)
    p.dot(176, 149, B, 4)
    p.txt(345, 94, "China TIMES 2.0", 31, B, 1)
    p.txt(345, 147, "56 representative time slices", 25, INK, 1)
    p.txt(345, 193, "Season → week → day → hour", 23, SUB)
    p.line(390, 211, 390, 257, B, 3, True)
    p.node(
        390,
        307,
        584,
        "Capacity and dispatch optimisation",
        "Seasonal limits and hourly supply–demand balance",
        B,
    )
    p.line(691, 306, 833, 306, B, 3, True)
    p.line(831, 342, 694, 342, T, 3, True)
    p.node(
        1179, 324, 672, "State of charge across hours", "Stored energy + charging − discharge and losses", T
    )
    # The hydraulic head separates energy stored in the upper and lower reservoirs.
    p.hills(818, 217, 675, 154, T)
    p.brush("M817 123H1010L1132 207H1485V235H817Z", INK, 2, BG, T)
    p.brush("M818 94H985L1010 123H818Z M1106 181H1485V207H1132Z", B, 2, B)
    p.trees(1297, 180, 151, 78, 8)
    p.turbine(922, 93, 72, B)
    p.path("M948 120C1020 130 1093 219 1207 201", BG, 14)
    p.path("M948 120C1020 130 1093 219 1207 201", B, 5, True)
    p.path("M1207 164Q1126 156 1046 82", T, 3, True)
    p.dot(1079, 177, INK, 22, True)
    p.path("M1072 165L1092 177L1072 189Z", T, 2, fill=T)
    p.mid(1284, 74, "Pumped hydro", 26, T, 1)
    p.line(390, 350, 390, 421, B, 3, True)
    p.line(1179, 368, 1179, 421, T, 3, True)
    p.label(395, 488, "2055 thermal capacity vs annual model", B, 656)
    for i, (s, l, u) in enumerate([("Day/night or noHour", 16, 21), ("Hourly", 30, 34)]):
        y = 572 + i * 75
        p.txt(69, y + 8, s, 23)
        p.range(316, y, 270, l, u, 40, B)
        p.end(720, y + 8, f"+{l}–{u}%", 24, B, 1)
    p.axis(316, 685, 270, 40, [0, 10, 20, 30, 40], suffix="%")
    p.line(67, 750, 722, 750)
    p.mid(395, 794, "2060  ·  hourly vs coarse model", 23, SUB)
    p.mid(395, 842, "Abatement cost >9% higher   ·   Final energy ≈3% lower", 23, B, 1, 654)
    p.label(1168, 488, "Active demand response vs hourly CN60", T, 637)
    p.car(962, 644, 0.78, T)
    p.txt(1122, 575, "Pumped hydro investment", 25, INK, 1)
    p.txt(1122, 646, "−23%", 48, T, 1)
    p.mid(959, 682, "Vehicle to grid", 22, T, 1)
    for i, (name, v, c) in enumerate([("V2G incentives", 4.9, B), ("Investment saved", 14, T)]):
        y = 735 + i * 83
        p.txt(849, y + 8, name, 23, INK, 1)
        p.bar(1067, y, 299, v / 14, f"${v:g} bn", c, 23)


def minerals(p):
    for x, k, lab, c in [(184, "solar", "Solar PV mix", B), (559, "wind", "Turbine mix", T)]:
        if k == "solar":
            # Exploded layers of a photovoltaic module.
            for j in range(4):
                y = 140 - 31 * j
                p.path(f"M55 {y + 35}l128 -37 129 37 -129 38Z", c, 2, fill=WASH)
                p.path(f"M55 {y + 35}l128 -37 129 37 -129 38Z", c, 2, fill=c, op=0.18 + j * 0.15)
                for i in range(1, 6):
                    p.line(55 + 21.4 * i, y + 35 - 6.16 * i, 184 + 21.4 * i, y + 73 - 6.16 * i, BG, 1.5)
                    p.line(55 + 21.4 * i, y + 35 + 6.33 * i, 183 + 21.4 * i, y - 2 + 6.33 * i, BG, 1.5)
        else:
            for j in range(3):
                p.add(f'<g transform="translate(553 131) rotate({120 * j + 14})">')
                p.path("M0 -6C-23 -34 -8 -71 2 -98Q12 -39 10 -6Z", T, 2, fill=T, op=0.75)
                p.path("M1 -13L2 -93", BG, 2)
                p.add("</g>")
            p.dot(553, 131, T, 12, True)
            for r in [86, 101]:
                p.path(
                    trace((553 + r * cos(i * 0.06), 131 + 0.8 * r * sin(i * 0.06)) for i in range(106)),
                    T,
                    1.5,
                    False,
                    True,
                    op=0.55,
                )
        p.label(x, 251, lab, c)
        p.path(
            f"M{x} 272C{x} 317 {354 if k == 'solar' else 390} 285 {354 if k == 'solar' else 390} 340",
            c,
            3,
            True,
        )
    p.node(372, 392, 599, "Subtechnology shares", "Conservative  /  moderate  /  progressive", G)
    p.line(372, 434, 372, 480, G, 3, True)
    p.node(
        372,
        531,
        600,
        "New and replacement capacity × kg/MW",
        "Plant lifetime and technology-specific material intensity",
        B,
    )
    p.path("M372 575Q372 611 284 635", B, 3, True)
    p.txt(74, 676, "19 critical materials", 29, INK, 1)
    for j, (x, y, h, a, c) in enumerate(
        [
            (551, 864, 181, 26, B),
            (414, 859, 203, -31, T),
            (550, 864, 151, 58, G),
            (488, 879, 276, 4, B),
            (411, 875, 154, -59, G),
            (474, 876, 171, -18, O),
            (549, 879, 128, 14, T),
        ]
    ):
        p.g(x + 28, y - 7, 0.94, a)
        p.brush(f"M-35 0L-42 {-h + 62}L-4 {-h}L43 {-h + 58}L37 0Z", INK, 2, BG)
        p.path(f"M-35 0L-42 {-h + 62}L-4 {-h + 85}L2 0Z", c, 2, fill=c, op=0.52)
        p.etch(f"M-4 {-h + 85}L43 {-h + 58}L37 0H2Z", c, 0.8)
        p.path(f"M-42 {-h + 62}L-4 {-h + 85}L43 {-h + 58}M-4 {-h + 85}V{-h}", INK, 1.7)
        for k in range(5):
            p.line(-31, -24 - 8 * k, -3, -8 - 8 * k, c, 1.6)
        p.done()
    for j, group in enumerate(
        ["V   Ni   Cu   Ga   Ge", "As   Se   Nb   Mo   Ag", "Cd   In   Te   Pr   Nd", "Tb   Dy   Hf   U"]
    ):
        p.txt(75, 742 + j * 43, group, 23, SUB, 1)
    p.path("M660 610Q683 579 784 564", T, 3, True)
    p.path("M674 514C747 514 708 295 783 238", B, 3, True)
    p.rule(805, 70, 705, "Cumulative material demand  ·  2021–2060")
    # Fig. 1c,d: combine the kt and t subtotals before converting to Mt.
    for i, (scenario, solar, wind, total) in enumerate(
        [("BAU_MOD", 8.58, 8.05, 19.3), ("CNT_MOD", 34.97, 14.8, 52.2)]
    ):
        y = 159 + i * 105
        p.txt(805, y + 8, scenario, 22, INK, 1)
        start = 953
        for val, c in [(solar, B), (wind, T), (total - solar - wind, SUB)]:
            p.rect(start, y - 19, val * 8.46, 38, c, 1, 0.9)
            start += val * 8.46
        p.txt(start + 12, y + 8, f"{total} Mt", 24, INK, 1)
        p.txt(954, y + 54, f"PV {solar:g} Mt     Wind {wind:g} Mt", 22, SUB)
    for i, (lab, c) in enumerate([("Solar PV", B), ("Wind", T), ("Other generation and CCS", SUB)]):
        x = [806, 990, 1136][i]
        p.rect(x, 360, 18, 18, c)
        p.txt(x + 30, 376, lab, 22)
    p.rule(805, 452, 704, "Power share of economy-wide demand  ·  CNT_CON")
    p.txt(808, 509, "2060  ·  conservative net-zero mix", 23, SUB)
    for i, (sym, z, v, c) in enumerate(
        [("Ga", 31, 20, B), ("Te", 52, 10, B), ("Nd", 60, 14, T), ("Tb", 65, 23, T)]
    ):
        x = 912 + i * 161
        p.brush(f"M{x - 59} 706h118v91H{x - 59}Z", c, 2.5)
        p.txt(x - 49, 733, z, 20, SUB)
        p.mid(x, 775, sym, 40, c, 1)
        p.rect(x - 42, 694 - v * 5.45, 84, v * 5.45, c, 1, 0.26)
        p.etch(f"M{x - 42} 694v{-v * 5.45}h84V694Z", c, 0.94)
        p.mid(x, 678 - v * 5.45, f"{v}%", 24, c, 1)
    p.line(818, 639.5, 1504, 639.5, O, 2.2, False, True)
    p.end(1492, 518, "10% threshold", 21, O, 1)
    p.node(1160, 854, 710, "Thin-film PV sensitivity", "Gallium demand may grow as much as 56-fold", B)


def review(p):
    # Follow CO2 through a single station drawing, left to right.
    p.txt(64, 81, "China  ·  end of 2024", 32, INK, 1)
    p.txt(64, 130, "54 operating projects", 26, B, 1)
    p.pixels(64, 163, 18, 54, 14, B, 54)
    p.link(387, 125, 515, 125, B)
    p.mid(775, 97, "More than 100 projects", 31, T, 1)
    p.mid(775, 148, "Including those in development", 23, SUB)
    p.link(1016, 125, 1131, 125, T)
    p.mid(1338, 94, ">8.5 Mt/yr", 36, T, 1)
    p.mid(1338, 144, "Operating + planned capture", 22, INK)
    p.wash(300, 404, 272, 177, B, 0.54)
    p.hills(522, 479, 979, 175, G)
    p.trees(921, 480, 197, 83, 10, T)
    for i, h in enumerate([176, 264, 218]):
        x = 119 + 105 * i
        p.g(x, 516 - h)
        p.brush(f"M0 {h}V0Q34 -48 68 0V{h}Z", INK, 3, BG, B)
        for k in range(5):
            p.path(f"M0 {14 + 33 * k}q34 7 68 0", B, 2)
        p.path(f"M48 0V{h}H67V0Z", B, 1, fill=B, op=0.41)
        p.done()
    p.brush("M74 512V418Q74 398 101 398H211V315H436V508", INK, 9)
    p.path("M74 512V418Q74 398 101 398H211V315H436V508", O, 4)
    p.scratch(57, 523, 435)
    for c, w in [(INK, 31), (BG, 25), (T, 15)]:
        p.path("M399 464L556 465Q578 465 620 411H867L929 465H1285", c, w)
    for x in [522, 659, 840, 991]:
        y = 411 if 560 < x < 910 else 465
        p.brush(f"M{x} {y - 22}h10v45h-10Z", INK, 2, BG)
        p.line(x + 21, y, x + 69, y, BG, 3, True)
    p.path("M752 397V336", INK, 9)
    p.brush("M693 331Q746 309 812 331Q754 355 693 331Z", O, 4, BG, O)
    for j in range(6):
        y = 483 + 17 * j
        p.path(
            f"M1084 {y}q89 18 175 -2t239 2v18q-140 -23 -239 -3t-175 3Z",
            [G, B, T][j % 3],
            1.4,
            fill=[G, B, T][j % 3],
            op=0.31,
        )
    p.brush("M1210 478L1261 251H1309L1356 478M1226 423L1324 343L1254 291H1313L1243 343L1344 423Z", INK, 4)
    p.line(1285, 325, 1285, 569, INK, 13)
    p.line(1285, 325, 1285, 569, T, 6, True)
    p.path("M1198 579Q1281 533 1376 579Q1284 555 1198 579Z", T, 2, fill=T)
    for x, n, v, k, r, l, c in [
        (
            268,
            "Capture",
            "≈4.4 Mt CO₂/yr",
            "Operating capacity",
            "High capital cost",
            "Investment incentives",
            B,
        ),
        (
            780,
            "Transport",
            "Qilu–Shengli  ·  109 km",
            "Pipeline demonstration",
            "Fragmented links",
            "Shared transport hubs",
            T,
        ),
        (
            1288,
            "Use or injection",
            "≈4.0 Mt CO₂/yr",
            "≈90% above 2023 capacity",
            "Long-term storage risk",
            "Monitoring and liability",
            G,
        ),
    ]:
        p.mid(x, 644, n, 31, c, 1)
        p.mid(x, 688, v, 26, INK, 1)
        p.mid(x, 728, k, 22, SUB)
        p.scratch(x - 151, 758, 302, c)
        p.mid(x, 810, r, 24, INK, 1)
        p.mid(x, 850, l, 24, c)


def power_capture(p):
    # Emitters and candidate reservoirs are abstract network symbols, not a map.
    p.txt(58, 79, "China TIMES", 32, B, 1)
    p.txt(58, 128, "Power plant capture", 26, INK, 1)
    p.txt(58, 173, "2050 sector target", 24, SUB)
    p.path("M328 139H418", B, 3, True)
    p.wash(750, 178, 376, 143, T, 0.29)
    for cx, cy in [(571, 166), (910, 127)]:
        for i in range(10):
            r = 19 + i * 10
            p.path(
                trace(
                    (
                        cx + r * 1.4 * cos(a * 0.1) + 13 * sin(a * 0.4 + i * 0.1),
                        cy + r * 0.74 * sin(a * 0.1) + 12 * cos(a * 0.3 + i * 0.1),
                    )
                    for a in range(64)
                ),
                T,
                1.25,
                op=0.46,
            )
    sinks = [(688, 97), (836, 213), (1035, 127)]
    for i, (x, y) in enumerate([(458, 96), (517, 235), (622, 172), (811, 69), (965, 254), (740, 271)]):
        u, v = sinks[[0, 1, 0, 2, 2, 1][i]]
        p.path(f"M{x} {y}Q{x + 33} {v - 38} {u} {v}", INK, 5)
        p.path(f"M{x} {y}Q{x + 33} {v - 38} {u} {v}", O, 2)
        p.rect(x - 9, y - 9, 18, 18, B)
    for x, y in sinks:
        p.dot(x, y, T, 14, True)
        p.dot(x, y, T, 6)
    p.txt(1136, 99, "Source–sink matching", 27, T, 1)
    p.txt(1136, 149, "Power plants", 23, B, 1)
    p.rect(1100, 131, 18, 18, B, 2)
    p.txt(1136, 199, "Storage sites", 23, T, 1)
    p.dot(1109, 190, T, 10, True)
    p.path("M225 202Q225 265 343 295", B, 3, True)
    p.line(49, 316, 1509, 316)
    p.rule(70, 375, 566, "ChinaCCUS DSS 2.0  ·  9 scenarios", B)
    p.mid(352, 434, "Maximum transport distance", 24, INK, 1)
    for i, val in enumerate([100, 300, 800]):
        p.mid(286 + 136 * i, 492, f"{val} km", 22, SUB, 1)
    for j, (lab, c) in enumerate([("Low", B), ("Medium", T), ("High", O)]):
        y = 559 + j * 87
        p.txt(78, y + 9, lab, 24, c, 1)
        for i in range(3):
            x = 286 + 136 * i
            p.rect(x - 54, y - 32, 108, 64, c, 4, 0.075 + i * 0.049)
            p.line(x - 36, y, x + 36, y, c, 2.5)
            p.dot(x - 38, y, c, 6)
            p.dot(x + 38, y, c, 7, True)
            for a in range(j):
                p.path(f"M{x - 33} {y}q31 {(1 if a == 0 else -1) * 33} 65 0", c, 2.3)
    p.mid(354, 832, "Minimise capture + transport + storage costs", 23, INK, 1)
    p.line(656, 587, 720, 587, T, 3, True)
    p.txt(753, 382, "Representative layouts in 2050", 29, INK, 1)
    p.txt(753, 445, "Annual cost", 22, SUB)
    p.txt(1178, 445, "Captured CO₂", 22, SUB)
    for i, (v, u, t, c) in enumerate([(0.4, 5100, 14, B), (1.1, 18000, 52, T), (1.7, 37000, 83, O)]):
        y = 517 + i * 98
        p.txt(753, y + 8, f"USD {t} bn", 24, c, 1)
        p.txt(1184, y + 8, f"{v} Gt/yr", 24, c, 1)
        p.end(1504, y + 8, f"{u:,} km", 24, c, 1)
        a = 941
        end = a + 207 * u / 37000
        p.path(f"M{a} {y}H{end}", INK, 19)
        p.line(a, y, end, y, c, 14)
        p.line(a, y - 4, end, y - 4, BG, 2)
        p.dot(end, y, c, 9, True)
    p.end(1504, 445, "Pipeline length", 22, SUB)
    p.line(762, 774, 1504, 774)
    p.txt(762, 848, "Common pipe diameters", 23, INK, 1)
    for j, d in enumerate([12, 16, 20]):
        x = 1104 + j * 152
        p.dot(x, 840, T, d * 1.24, True)
        p.dot(x, 840, SUB, d * 1.24 - 5, True)
        p.txt(x + 32, 847, f"{d}″", 23, SUB, 1)


def industry(p):
    p.txt(63, 84, "GCAM 5.4", 32, INK, 1)
    p.txt(63, 128, "11 industrial subsectors", 25, SUB)
    p.txt(63, 195, "Industrial CO₂  ·  2015", 25, INK, 1)
    # Two proportional bands. The cuts use their own denominator.
    for y, h, end, c, share in [(261, 324, 91, T, 81), (585, 76, 594, B, 19)]:
        p.path(
            f"M65 {y}H140 C277 {y} 293 {end} 470 {end}H493v{h}H470 C293 {end + h} 277 {y + h} 140 {y + h}H65Z",
            c,
            0,
            fill=c,
            op=0.21,
        )
        for i in range(0, h, 12):
            p.path(f"M66 {y + i}H140 C277 {y + i} 293 {end + i} 470 {end + i}H492", c, 1.25, op=0.38)
        p.rect(59, y, 16, h, c, 3)
        p.rect(487, end, 12, h, c, 3)
        p.mid(153, y + h / 2 + 11, f"{share}%", 37, c, 1)
    # Three materials shown as physical specimens.
    for j in range(3):
        p.g(552 + j * 28, 180 - j * 9, 0.88)
        p.brush("M0 0L27 -28H91L61 0Z", INK, 2, BG, T)
        p.brush("M0 0V37H61V0Z", INK, 2, BG, T)
        p.brush("M61 0L91 -28V9L61 37Z", INK, 2, T)
        p.done()
    for j in range(3):
        p.g(716 + 8 * j, 175 - 35 * j)
        p.brush("M0 0L68 -28H116L49 0V31H0Z", INK, 2, BG, B)
        p.brush("M49 0L116 -28V3L49 31Z", INK, 2, BG, B)
        p.path("M3 5H46M4 26H46M23 5V24", INK, 4)
        p.done()
    p.brush(
        "M914 68H960V86H952V130L1001 203Q1005 214 991 215H880Q869 213 877 199L924 130V85H914Z", INK, 3, BG
    )
    p.path("M908 160Q929 170 966 158L994 206H882Z", T, 2, fill=T, op=0.6)
    for j in range(7):
        p.dot(933 + 17 * cos(2.4 * j), 144 + j * 8, T, 2 + j % 3, True)
    for j, lab in enumerate(["Cement", "Steel", "Chemicals"]):
        p.mid(606 + 169 * j, 260, lab, 24, T, 1)
    p.mid(769, 341, "Process emissions and heat", 27, T, 1)
    p.mid(769, 386, "Fuel switching and carbon capture", 24, INK)
    p.path("M1010 333Q1080 333 1080 215Q1080 193 1118 193", T, 4, True)
    p.txt(1131, 90, "2015–2050 cuts", 29, T, 1)
    p.txt(1131, 133, "Share from the three sectors", 23, SUB)
    for j, (lab, v) in enumerate([("S60", 85), ("S55", 84), ("S50", 83)]):
        y = 194 + 83 * j
        p.txt(1131, y + 8, lab, 25, INK, 1)
        for i in range(20):
            p.rect(1204 + i * 12, y - 16, 9, 32, RULE, 1, 0.48)
            p.rect(1204 + i * 12, y - 16, 9 * min(1, max(0, v / 5 - i)), 32, T, 1)
        p.end(1519, y + 9, f"{v}%", 24, T, 1)
    p.txt(528, 526, "Eight other subsectors", 28, B, 1)
    p.txt(528, 570, "Efficiency and direct electrification", 24, SUB)
    for j, lab in enumerate(
        [
            "Non-ferrous metals",
            "Machinery",
            "Textiles",
            "Food",
            "Paper",
            "Agriculture",
            "Construction",
            "Mining",
        ]
    ):
        x = 538 + (j % 2) * 278
        y = 639 + j // 2 * 63
        p.dot(x, y - 8, B, 4)
        p.txt(x + 17, y, lab, 23, INK)
    p.line(1094, 496, 1094, 852)
    for y, v, note, c in [
        (570, ">0.3 Gt CO₂/yr", "Capture  ·  2035–2040", T),
        (744, "5.2–10.4%", "Hydrogen in industry  ·  2050", B),
    ]:
        p.txt(1130, y, v, 36, c, 1)
        p.txt(1130, y + 51, note, 24, INK)


def consensus(p):
    p.wash(284, 263, 264, 183, B, 0.41)
    # A gently splayed sheaf, one leaf for each model.
    for i in range(22):
        p.g(265, 390, 1, -34 + i * 3.1)
        p.brush("M-80 -3L-81 -303L78 -309L82 -4Q-13 2 -80 -3Z", INK, 1.45, BG)
        p.path("M-72 -291V-14H-61V-291Z", [B, T, O][i % 3], 1, fill=[B, T, O][i % 3], op=0.54)
        if i == 21:
            p.path("M-44 -264H53M-44 -250H36", B, 5)
            for j in range(6):
                p.line(-46, -222 + j * 11, 57 - j % 2 * 24, -222 + j * 11, INK, 1.8)
            p.etch("M-42 -128H53V-61H-42Z", B)
            p.brush("M-41 -62L-21 -92L12 -86L48 -134", T, 3)
        p.done()
    p.mid(285, 484, "22 energy and climate models", 30, B, 1)
    p.mid(285, 529, "Results published since 2021", 24, SUB)
    p.mid(285, 606, "Align years and metrics", 26, INK, 1)
    p.line(286, 627, 286, 669, B, 3, True)
    p.mid(285, 724, "2060 model spread", 33, T, 1)
    p.mid(285, 768, "10th–90th percentiles", 24, SUB)
    p.path("M459 722C650 702 466 194 641 192", B, 3, True)
    p.txt(659, 76, "Energy supply investment", 30, INK, 1)
    p.txt(659, 118, "2025–2060", 24, SUB)
    p.end(1488, 95, "CNY 123–246 trillion", 31, T, 1)
    for i, (label, l, v, u, c, where) in enumerate(
        [
            ("Non-fossil primary energy", 77, 80, 97, T, "Coal-equivalent basis"),
            ("End-use electrification", 56, 62, 77, B, "Share of final energy"),
            ("Annual CO₂ captured", 0.86, 1.77, 2.79, O, "Scale of CCUS"),
        ]
    ):
        y = 232 + i * 239
        unit = "%" if i < 2 else " Gt"
        m = 100 if i < 2 else 3
        p.txt(661, y - 32, label, 29, c, 1)
        p.txt(662, y + 9, where, 23, SUB)
        p.end(1491, y - 24, f"≈{v}{unit}   ({l}–{u}{unit})", 25, c, 1)
        a, b = 685 + 784 * l / m, 685 + 784 * u / m
        p.etch(f"M{a} {y + 42}H{b}v43H{a}Z", c, 0.86)
        p.range(685, y + 64, 784, l, u, m, c, v)
        p.axis(685, y + 104, 784, m, [0, 25, 50, 75, 100] if i != 2 else [0, 1, 2, 3], suffix=unit)


def province(p):
    # Area encodes annual generation on a common scale, including across technologies.
    p.txt(57, 85, "China TIMES-30PE", 32, B, 1)
    p.txt(57, 129, "30 provincial power systems", 24, SUB)
    p.txt(57, 174, "Comparable national CO₂ budgets", 24, INK, 1)
    p.mid(298, 244, "Wind and solar capacity  ·  2060", 25, INK, 1)
    for j, (lab, n, v, c, r) in enumerate(
        [("CN60P", "Provincial limits", 6393, G, 212), ("CN60", "National optimum", 5522, T, 167)]
    ):

        def gauge(f, r=r):
            return trace(
                (295 - r * cos(f * pi * k / 100), 505 - r * sin(f * pi * k / 100)) for k in range(101)
            )

        p.path(gauge(1), RULE, 9)
        p.path(gauge(v / 7000), c, 12)
        p.mid(295, 396 + j * 78, f"{lab}  ·  {v:,} GW", 24, c, 1)
        p.mid(295, 429 + j * 78, n, 21, SUB)
    p.txt(63, 548, "0", 21, SUB)
    p.end(554, 548, "7,000 GW", 21, SUB)
    p.txt(57, 617, "143–159 GW of BECCS", 30, B, 1)
    p.txt(57, 659, "Power-sector negative emissions", 23, INK)
    p.txt(57, 771, "Power and heat investment  ·  2020–60", 23, INK, 1)
    p.txt(57, 826, "CP30  $5.5 tn    →    CN60  $7.4 tn", 26, B, 1)
    p.line(584, 51, 584, 854)
    p.txt(638, 84, "CN60 generation  ·  2060", 31, T, 1)
    p.end(1503, 83, "Circle area in TWh", 23, SUB)
    for x, lab, c in [(664, "Wind + solar", T), (994, "Nuclear", B), (1279, "Hydro", G)]:
        p.dot(x, 139, c, 9)
        p.txt(x + 24, 148, lab, 24, c, 1)
    for x, y, name, value, c in [
        (848, 423, "Inner Mongolia", 3478, T),
        (1264, 350, "Gansu", 1488, T),
        (1300, 700, "Xinjiang", 1365, T),
        (709, 724, "Zhejiang", 462, B),
        (900, 754, "Guangdong", 299, B),
        (1051, 742, "Jiangsu", 231, B),
        (1113, 515, "Sichuan", 310, G),
        (1462, 486, "Yunnan", 142, G),
    ]:
        r = 3.65 * value**0.5
        p.dot(x, y, c, r, True)
        p.path(f"M{x - r} {y}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0", c, 0, fill=c, op=0.095)
        if r > 100:
            p.wash(x, y, r * 0.94, r * 0.94, c, 0.44)
            p.turbine(x - 18, y - 36, r * 0.48, c, 18)
            p.turbine(x + 29, y - 36, r * 0.31, c, -15)
            for f in [0.9, 0.96]:
                p.path(
                    f"M{x - r * f} {y}a{r * f} {r * f} 0 1 0 {2 * r * f} 0a{r * f} {r * f} 0 1 0 {-2 * r * f} 0",
                    c,
                    1.6,
                    op=0.48,
                )
            p.mid(x, y + 4, name, 26, c, 1)
            p.mid(x, y + 57, f"{value:,}", 44, c, 1)
        else:
            p.mid(x, y + 11, value, 31, c, 1)
            p.mid(x - (26 if name == "Sichuan" else 0), y + r + 32, name, 22, INK, 1)


def sdgs(p):
    # Four interacting models around the energy system.
    for j, c in enumerate((T, B, G, O)):
        a = (j + 2) * pi / 2

        def arc(r, angle):
            return 780 + r * cos(angle), 447 + r * sin(angle)

        p.path(trace(arc(253, a + 0.058 + i * 0.036) for i in range(41)), c, 18, op=0.23)
        p.path(trace(arc(253, a + 0.058 + i * 0.036) for i in range(41)), c, 3, True)
        for i in range(7):
            p.dot(*arc(282, a + 0.18 + i * 0.2), c, 3.4)
    p.mid(780, 68, "CN60 + SDG measures", 30, T, 1)
    p.mid(780, 109, "Diet, irrigation and air controls", 23, SUB)
    p.line(780, 127, 780, 173, T, 3, True)
    # An interdependent canopy, drawn branch by branch.
    p.wash(786, 347, 209, 151, T, 0.41)
    p.town(673, 507, 211, 86, B)

    def branch(x, y, r, a, n):
        u, v = x + cos(a) * r, y + sin(a) * r
        p.path(
            f"M{x:.1f} {y:.1f}q{(u - x) * 0.27 + 2:.1f} {(v - y) * 0.6:.1f} {u - x:.1f} {v - y:.1f}",
            INK,
            max(1.1, n**1.55 * 0.73),
            op=0.93,
        )
        if n:
            for delta in [-0.55, 0.57]:
                branch(u, v, r * p.pen.uniform(0.66, 0.81), a + delta + p.pen.uniform(-0.29, 0.29), n - 1)
        else:
            for j in range(2):
                p.g(u, v, p.pen.uniform(0.73, 1.21), p.pen.randint(-150, 150))
                p.path("M0 0Q-10 -14 2 -23Q12 -11 0 0Z", INK, 1, fill=p.pen.choice([T, T, T, O]), op=0.7)
                p.done()

    for a in [-2.43, -1.66, -0.69]:
        branch(780, 445, 61, a, 5)
    p.mid(780, 554, "China TIMES", 30, INK, 1)
    p.mid(780, 598, "Energy and emissions", 24, SUB)
    p.mid(780, 780, "Climate feedback  ·  2060", 26, B, 1)
    for y, n, v, c in [(818, "Heating", "−2.4 to −11%", B), (865, "Cooling", "+8.6 to +45%", O)]:
        p.txt(582, y, n, 23, INK, 1)
        p.end(975, y, v, 23, c, 1)
    for i, (lab, k, c) in enumerate(
        [
            ("GLOBIOM–G4M", "farm", T),
            ("CWatM", "water", B),
            ("Power supply  ·  2060", "wind", B),
            ("GAINS", "air-quality", G),
        ]
    ):
        x = 38 if not i % 2 else 1081
        y = 49 if i < 2 else 484
        p.rule(x, y + 30, 439, lab, c)
        if i == 0:
            for j in range(3):
                p.wheat(x + 53 + 41 * j, y + 233, 0.85, T if j == 1 else O, (-1 + j) * 14)
        elif i == 1:
            p.wash(x + 83, y + 173, 90, 85, B, 0.6)
            p.brush(
                "M1165 125C1125 187 1080 229 1127 263C1160 291 1220 265 1218 224Q1216 198 1165 125Z",
                B,
                3,
                BG,
                B,
            )
            p.path("M1133 219Q1124 245 1152 252", B, 4)
        elif i == 2:
            p.turbine(x + 73, y + 239, 173, B, 15)
            p.turbine(x + 144, y + 239, 97, T, -24)
        else:
            p.wash(x + 82, y + 149, 101, 90, G, 0.44)
            for j in range(4):
                p.path(f"M{x + 12} {y + 101 + 31 * j}q165 -34 134 4q-13 11 -26 -1", G, 3)
            for j in range(19):
                p.dot(x + 31 + j * 6, y + 132 + 55 * sin(j * 2.7), G, 1 + j % 3)
        for j, s in enumerate(
            [
                ["Food waste", "Cropland pressure"],
                ["Agricultural use", "Water supply"],
                ["Fossil fuel phase-out", "Electrification"],
                ["PM₂.₅ exposure", "Ageing population"],
            ][i]
        ):
            p.txt(x + 192, y + 133 + j * 55, s, 22, INK, 1, lim=247)
        u, v = (479, 578) if not i % 2 else (1081, 982)
        z = 225 if i < 2 else 662
        q = 309 if i < 2 else 589
        p.link(u, z, v, q, c, 3)
        p.link(v, q + (34 if i < 2 else -34), u, z + (38 if i < 2 else -38), c, 2.5, True)
    p.node(256, 387, 433, "2060 food price index", "Rise limited to 10% vs 2020", T)
    p.node(1304, 387, 446, "2060 water withdrawals", "20% lower than CN60", B)
    for i, (lab, v) in enumerate([("Primary renewables", 66), ("End-use electricity", 59)]):
        y = 779 + i * 73
        p.txt(38, y + 8, lab, 22, INK, 1)
        p.bar(259, y, 164, v / 100, f"{v}%", B, 17)
    p.txt(1082, 761, "2050 premature deaths  ·  millions/yr", 22, INK, 1)
    for i, (lab, v, c) in enumerate([("CN60", 1.8, O), ("CN60–SDG", 0.7, T)]):
        y = 808 + i * 54
        p.txt(1082, y + 8, lab, 22, c, 1)
        p.bar(1223, y, 229, v / 2, str(v), c, 18)


def charging(p):
    # A continuous day/night panorama above the dispatch curves.
    p.wash(536, 302, 493, 292, B, 0.32)
    p.wash(557, 255, 220, 227, O, 0.42)
    p.path("M75 346Q530 -226 1018 346", INK, 1.8, False, True)
    p.sun(545, 137, 51, O)
    for x in [204, 888]:
        p.brush(f"M{x} 167a35 35 0 1 0 36 42q-48 0 -36 -42Z", B, 2, B)
        for i in range(13):
            p.dot(x - 54 + 9 * i, 114 + 32 * sin(i * 14.3), B, 1 + (i % 3) * 0.5)
    p.town(61, 382, 307, 114, B)
    p.town(738, 382, 306, 120, B)
    p.car(228, 402, 0.66, B)
    p.car(884, 402, 0.66, T)
    p.brush("M380 379V298L551 222L700 298V379Z", INK, 2, BG, O)
    p.brush("M381 290L422 221H681L642 290Z", INK, 2, BG, B)
    for i in range(8):
        p.line(423 + 36 * i, 221, 383 + 36 * i, 290, B, 2.4)
    p.line(400, 256, 661, 256, B, 2)
    p.brush("M425 379V318H493V379H425ZM573 319H645V364H573Z", INK, 2, BG, B)
    p.line(609, 319, 609, 364, INK, 2)
    p.line(573, 342, 645, 342, INK, 2)
    p.scratch(371, 383, 352)
    for x, s, c in [(204, "Night charging", B), (548, "Distributed PV", T), (889, "Night charging", B)]:
        p.mid(x, 458, s, 26, c, 1)
    p.path("M66 620C270 640 386 506 548 505S803 651 1038 617", SUB, 4, False, True)
    p.path("M66 512C282 498 318 511 402 592S624 669 701 580S880 494 1038 518", T, 6)
    for i, (lab, c) in enumerate([("Initial", SUB), ("With EVs and PV", T)]):
        y = 738 + 84 * i
        p.line(64, y - 8, 129, y - 8, c, 4, False, not i)
        p.txt(150, y, lab, 23, c, 1)
        for j in range(3):
            charge = j % 2 == i
            x = 470 + j * 227
            col = T if charge else O
            p.mid(x, y, "Charge" if charge else "Discharge", 25, col, 1)
            p.scratch(x - 76, y + 14, 152, col)
    p.txt(1125, 92, "China TIMES", 32, INK, 1)
    p.txt(1125, 138, "Grid storage dispatch", 26, T, 1)
    p.txt(1125, 218, "Rising night demand", 24, B, 1)
    p.txt(1125, 261, "Lower daytime net load", 24, T, 1)
    p.path("M1126 297Q1063 380 1042 490", T, 3, True)
    for j in range(4):
        x = 1195 + 61 * j
        p.brush(f"M{x} 467v-111h44v111Z", INK, 2, BG, T)
        p.rect(x + 10, 349, 24, 8, INK)
        p.rect(x + 5, 461 - 22 * (j + 1), 34, 22 * (j + 1), T, 2, 0.7)
    p.mid(1313, 540, "ZERO60  ·  2050", 27, INK, 1)
    p.mid(1313, 666, "85%", 81, B, 2)
    p.mid(1313, 721, "Electric vehicle share", 25, INK, 1)
    p.mid(1313, 802, "≈1,400 PJ of electricity", 24, SUB)


def forecast(p):
    # Illustrative kernel surface, not a reconstruction of the meter observations.
    p.mid(196, 79, "Load quantiles", 31, B, 1)
    p.mid(196, 119, "Individual forecasts", 23, SUB)
    for j, c in enumerate([G, T, B]):
        r = 156 - 34 * j

        def at(t, radius):
            a = (t * 1.6 + 0.2) * pi
            return 221 + radius * cos(a), 357 + radius * sin(a)

        p.path(trace(at(k / 70, r) for k in range(71)), c, 2.5)
        for i in range(11):
            t = i / 10
            x, y = at(t, r)
            u, v = at(t, r + 15 + 4 * log((i + 1) / (11 - i)))
            p.line(x, y, u, v, c, 2)
            p.dot(u, v, c, 4)
        p.path(f"M225 {341 + j * 16} Q310 {344 + j * 14} 403 {331 + j * 23}", c, 2.5, True)
    p.brush("M191 325V379H239V325Z", INK, 2, BG, B)
    p.dot(215, 352, T, 13, True)
    p.line(216, 351, 223, 344, T, 2)
    p.mid(728, 76, "Kernel density estimation", 32, T, 1)
    p.mid(728, 112, "Weighted mixture of load forecasts", 24, SUB)

    p.wash(760, 410, 350, 231, B, 0.38, -18)

    def surface(i, j):
        t = i / 80
        f = j / 24
        a = exp(-(((t - 0.32 - 0.23 * f) / 0.149) ** 2))
        b = exp(-(((t - 0.71 + 0.08 * f) / 0.114) ** 2))
        return (
            402 + 507 * t + 187 * f,
            475 + 138 * t - 172 * f - 207 * (a * (0.8 + 0.2 * f) + b * (0.52 - 0.32 * f)),
        )

    for j in reversed(range(25)):
        c = [B, T, G][min(j // 9, 2)]
        d = trace(surface(i, j) for i in range(81))
        p.path(
            d + f"L{909 + 187 * j / 24} {613 - 172 * j / 24}L{402 + 187 * j / 24} {475 - 172 * j / 24}Z",
            BG,
            0,
            fill=BG,
        )
        p.path(
            d + f"L{909 + 187 * j / 24} {613 - 172 * j / 24}L{402 + 187 * j / 24} {475 - 172 * j / 24}Z",
            c,
            0,
            fill=c,
            op=0.12,
        )
        p.path(d, c, 3.8 if j % 8 == 0 else 1.55, op=0.95 if j % 8 == 0 else 0.75)
    for i in range(0, 81, 4):
        p.path(trace(surface(i, j) for j in range(25)), T, 1.4, op=0.47)
    p.path("M411 579Q375 723 479 723", B, 3, True)
    p.scratch(112, 688, 254, B)
    p.mid(244, 636, "Perturbation search", 26, B, 1)
    p.mid(244, 674, "Update mixture weights", 23, SUB)
    p.mid(724, 723, "Minimise CRPS", 30, T, 1)
    p.mid(724, 765, "Compare the CDF with realised load", 24, INK)
    p.path("M710 789C710 901 239 901 239 704", G, 3, True, True)
    p.path("M958 727Q1104 727 1123 623", T, 3, True)
    p.mid(1328, 85, "CRPS improvement", 29, T, 1)
    p.mid(1328, 124, "vs best individual forecast", 23)
    for i, (region, val) in enumerate(
        [("Guangdong", 1.54), ("ISO New England", 2.90), ("New Hampshire", 6.24), ("SEMASS", 2.05)]
    ):
        y = [211, 317, 501, 607][i]
        c = T if i < 2 else B
        p.txt(1161, y, region, 24, INK, 1)
        p.bar(1161, y + 37, 245, val / 6.24, f"{val:.2f}%", c, 15)
    p.txt(1161, 427, "ISO-NE zones", 23, B, 1)
    p.line(1161, 444, 1488, 444)
    p.g(1202, 779, 0.87, -9)
    p.brush("M-65 -83H63L69 88H-62Z", INK, 3, BG, B)
    p.brush("M-50 -68H49V-25H-50Z", INK, 2, BG)
    for i in range(5):
        p.rect(-41 + 17 * i, -56, 11, 22, B)
    p.dot(0, 27, INK, 38, True)
    p.path("M-26 29Q0 -20 26 29M0 32L17 12", B, 3)
    p.done()
    p.txt(1281, 785, "Irish meter test", 25, B, 1)


def peaks(p):
    p.sun(276, 101, 40, O)
    p.hills(56, 209, 276, 181, B)
    p.trees(59, 209, 155, 76, 8)
    p.mid(197, 263, "China TIMES", 29, INK, 1)
    p.mid(197, 312, "10.3–10.4 Gt CO₂ peak", 24, INK, 1)
    p.link(340, 154, 396, 154, B)
    p.rule(415, 65, 612, "Peak to net zero  ·  four scenarios")
    for j, year in enumerate([2025, 2030, 2055, 2060]):
        x = 521 + 13 * (year - 2025)
        p.mid(x, 120, year, 20, SUB)
        p.line(x, 133, x, 382, RULE, 1.3, False, True)
    for i, (start, finish, c) in enumerate(
        [(2025, 2055, T), (2025, 2060, T), (2030, 2055, O), (2030, 2060, O)]
    ):
        y = 161 + i * 65
        x = 521 + (start - 2025) * 13
        u = 521 + (finish - 2025) * 13
        p.txt(419, y + 8, f"P{start - 2000}", 23, c, 1)
        p.line(x, y, u, y, c, 3)
        p.dot(x, y, c, 7)
        p.dot(u, y, c, 7, True)
        p.rect(669, y - 18, 123, 36, BG)
        p.mid(730, y + 7, f"{finish - start} yr", 22, c, 1)
    p.rule(1098, 65, 411, "2030 CO₂ intensity vs 2005")
    for i, (label, v, c) in enumerate([("P25", 75, T), ("P30", 67, O)]):
        x = 1198 + 202 * i
        p.ring(x, 225, 78, v / 100, c, f"−{v}%")
        p.mid(x, 359, label, 26, c, 1)
    p.path("M721 388C701 444 388 395 388 467", T, 3, True)
    p.path("M745 388C785 444 1168 395 1168 467", B, 3, True)
    p.txt(57, 518, "2030 pollutant emissions  ·  P25 vs P30", 27, T, 1)
    # Each column of dots is a percentage point.
    for i, (lab, n) in enumerate([("SO₂", 21), ("NOₓ", 12), ("PM₁₀", 15), ("PM₂.₅", 14)]):
        y = 598 + i * 80
        p.txt(61, y + 9, lab, 26, INK, 1)
        for j in range(21):
            for k in range(2):
                p.dot(201 + 19 * j, y - 7 + k * 15, T if j < n else RULE, 4.3, j >= n)
        p.txt(646, y + 9, f"−{n}%", 26, T, 1)
    p.txt(875, 518, "Renewable shares in 2050", 30, B, 1)
    p.hills(809, 742, 671, 161, T)
    p.turbine(983, 742, 188, T, 12)
    p.turbine(872, 742, 103, T, 29)
    p.grid(1345, 742, 181, B)
    p.trees(1080, 742, 142, 87, 9)
    p.scratch(808, 745, 661)
    for x, lab, v in [(975, "Electricity", 90), (1349, "Total energy", 60)]:
        p.mid(x, 809, f"≈{v}%", 36, B, 1)
        p.mid(x, 855, lab, 24, INK, 1)


def monte(p):
    p.txt(56, 81, "China TIMES–MCA", 32, INK, 1)
    p.txt(56, 124, "3,000 Monte Carlo simulations", 24, SUB)
    # A faceted splitter separates the inputs from the three peak-year ensembles.
    p.wash(400, 405, 163, 251, G, 0.35)
    p.brush("M298 413L422 182L510 413L420 623Z", INK, 2.4, BG)
    p.path("M298 413L420 391L422 182Z", B, 2, fill=B, op=0.25)
    p.path("M298 413L420 391V623Z", O, 2, fill=O, op=0.2)
    p.etch("M420 391L510 413L420 623Z", G, 0.44)
    p.txt(56, 299, "Technology", 26, B, 1)
    p.txt(56, 336, "assumptions", 26, B, 1)
    p.txt(56, 509, "Cumulative", 26, O, 1)
    p.txt(56, 546, "CO₂ budgets", 26, O, 1)
    p.mid(580, 88, "Peak year", 25, INK, 1)
    p.mid(580, 129, "1,000 cases each", 22, SUB)
    p.txt(778, 86, "2050 power-sector emissions", 29, INK, 1)
    p.end(1494, 86, "Gt CO₂", 25, SUB)
    for j, (year, lo, hi, c) in enumerate(
        [(2020, -1.3, 0.1, B), (2025, -1.6, 0.2, T), (2030, -1.6, -0.5, O)]
    ):
        y = 242 + j * 159
        # Bundled threads show sampling, not simulated trajectories.
        for i in range(24):
            start = 287 + (i % 12) * 6 + (i // 12) * 210
            end = y + (i - 11.5) * 3.2
            p.path(f"M231 {start} Q305 {start} 395 {392 + i * 1.35} Q450 {end} 518 {end}", c, 1.8, op=0.45)
        p.mid(579, y + 10, year, 34, c, 1)
        p.line(645, y, 682, y, c, 3, True)
        p.range(775, y, 525, lo + 1.8, hi + 1.8, 2.2, c)
        p.end(1506, y + 9, f"{lo:g} to {hi:g}".replace("-", "−"), 25, c, 1)
    for t in [-1.5, -1, -0.5, 0]:
        x = 775 + 525 * (1.8 + t) / 2.2
        p.mid(x, 155, f"{t:g}".replace("-", "−"), 23, SUB)
        p.line(x, 177, x, 603, SUB if t == 0 else RULE, 1.8, False, True)
    p.path("M656 424C763 448 769 666 520 666", T, 3, True)
    p.txt(55, 675, "2025 peak  ·  2050 technology mix", 27, T, 1)
    for j, (lab, lo, hi, unit, m, c) in enumerate(
        [
            ("Electrification", 45, 62, "%", 100, T),
            ("Primary renewables", 47, 78, "%", 100, T),
            ("Wind and solar", 5.2, 7.9, " TW", 10, B),
            ("Storage use", 1.5, 2.7, " PWh", 3, G),
            ("CO₂ removals", 64, 1649, " Mt", 2000, O),
        ]
    ):
        x = 178 + 300 * j
        p.mid(x, 745, lab, 24, INK, 1)
        p.range(x - 112, 790, 224, lo, hi, m, c)
        p.mid(x, 852, f"{lo:,}–{hi:,}{unit}", 28, c, 1)


def sectors(p):
    # A single common scale reveals the crossover in passenger transport.
    p.txt(62, 81, "Seven-model synthesis", 31, INK, 1)
    p.txt(62, 127, "Grid flexibility and electrification", 23, SUB)
    p.sun(336, 236, 46, O)
    p.hills(57, 380, 482, 114, T)
    p.turbine(144, 380, 196, T, 21)
    p.turbine(222, 380, 116, T, -21)
    p.town(280, 381, 241, 137, B)
    p.car(381, 398, 0.56, O)
    for i, (lab, vs, c) in enumerate(
        [("Wind and solar generation", [35, 60, 65], T), ("End-use electrification", [35, 55, 65], B)]
    ):
        y = 469 + i * 215
        p.txt(63, y, lab, 27, c, 1)
        for j, v in enumerate(vs):
            x = 118 + 166 * j
            p.mid(x, y + 75, ("≤" if not i else "") + str(v) + "%", 35, c, 1)
            p.scratch(x - 49, y + 95, 96, c)
            p.mid(x, y + 139, [2030, 2050, 2060][j], 22, SUB)
    p.txt(619, 81, "Electricity share by end use", 32, INK, 1)
    for i in range(0, 91, 10):
        y = 811 - 7 * i
        p.line(667, y, 1254, y, RULE, 1.5, False, True)
        p.end(640, y + 8, f"{i}%", 22, SUB)
    xs = [695, 1045, 1220]
    for x, yr in zip(xs, [2030, 2050, 2060]):
        p.mid(x, 875, yr, 25, INK, 1)
    for lab, vs, c in [
        ("Buildings", [50, 75, 80], B),
        ("Industry", [30, 50, 65], O),
        ("Passenger", [15, 55, 60], T),
        ("Freight", [5, 25, 35], G),
    ]:
        pts = [(x, 811 - v * 7) for x, v in zip(xs, vs)]
        p.path(trace(pts), BG, 15)
        p.path(trace(pts), c, 6)
        for j, (x, y) in enumerate(pts):
            p.dot(x, y, c, 10, True)
            if j == 2:
                p.txt(1268, y + 9, f"{vs[j]}%   {lab}", 24, c, 1)
            else:
                p.mid(x, y + (38 if (j and c == O) or (not j and c == G) else -21), f"{vs[j]}%", 23, c, 1)


def thesis(p):
    p.node(251, 107, 419, "Carbon budget", "Peak timing and technology", G)
    p.line(467, 106, 554, 106, G, 3, True)
    p.node(777, 107, 426, "Subannual energy model", "Scenarios and Monte Carlo", B)
    p.line(999, 106, 1084, 106, B, 3, True)
    p.node(1305, 107, 416, "Energy supply investment", "CNY 50–69 trillion  ·  2020–60", B)
    # The four domains share one landscape and one horizon.
    p.sun(1000, 270, 54, O)
    p.hills(48, 431, 1464, 218, T)
    p.turbine(160, 428, 230, B, -12)
    p.turbine(275, 429, 168, B, 14)
    p.turbine(371, 430, 109, B, -26)
    p.trees(373, 428, 132, 96, 9)
    for j in range(8):
        p.wheat(511 + 35 * j, 427, 0.69 + 0.25 * sin(j * 1.2), O, -14 + 4 * j)
    p.trees(793, 426, 127, 159, 10)
    p.path(
        "M938 308Q1021 338 969 352Q908 371 1043 397L1121 431H859Q878 401 934 386Q973 383 932 368Q897 350 953 341Z",
        B,
        2,
        fill=B,
        op=0.57,
    )
    for j in range(10):
        p.line(924 + j * 6, 393 + 3 * j, 968 + 6 * j, 393 + 3 * j, BG, 2)
    p.town(1144, 433, 359, 175, INK)
    p.scratch(53, 436, 1440)
    for i, (lab, c) in enumerate(
        [("Power  ·  2060", B), ("Land and food", T), ("Water  ·  2060", G), ("Air quality  ·  2050", O)]
    ):
        x = 216 + 376 * i
        p.mid(x, 511, lab, 28, c, 1)
        if i:
            p.line(x - 188, 514, x - 188, 851, RULE, 1.5, False, True)
    p.mid(217, 574, "Wind 2.6–3.5 TW", 24, B, 1)
    p.mid(217, 613, "PV 5.6–6.8 TW", 24, B, 1)
    p.ring(217, 725, 62, 0.63, B, "63%")
    p.mid(217, 846, "Primary renewables", 23, INK, 1)
    p.mid(593, 574, "Land competition", 24, T, 1)
    for x, label in [(511, "Energy"), (671, "Food")]:
        for j in range(4):
            p.sprig(x - 54 + j * 34, 675, 0.95 + (j % 2) * 0.35, T if x < 600 else O)
        p.mid(x, 719, label + " crops", 22)
    p.line(595, 753, 595, 786, T, 3, True)
    p.mid(591, 830, "Diet shifts and", 23, T, 1)
    p.mid(591, 864, "less food waste", 23, T, 1)
    p.mid(969, 574, "Withdrawals vs 2019", 24, G, 1)
    for j, (lab, v) in enumerate([("Total", 28), ("Power sector", 78), ("Total with SDGs", 38)]):
        y = 641 + j * 92
        p.txt(823, y, lab, 22)
        p.end(1116, y, f"−{v}%", 24, G, 1)
        p.rect(825, y + 20, 292, 14, WASH)
        p.rect(825, y + 20, 2.92 * v, 14, G)
    p.mid(1343, 574, "Grade II standard", 24, O, 1)
    p.pixels(1201, 623, 13, 26, 22, O, 26)
    p.mid(1344, 718, "26 provinces", 26, INK, 1)
    p.line(1343, 745, 1343, 790, O, 3, True)
    p.mid(1343, 830, "All provinces with", 23, O, 1)
    p.mid(1343, 864, "stronger controls", 23, O, 1)


DRAW = {
    "NC2027": coal,
    "NCC2027": climate,
    "AE2026": mobility,
    "Energy2026": adequacy,
    "EST2026": nexus,
    "NC2026": hourly,
    "CCR2026-2": consensus,
    "CCR2026": review,
    "NC2025": minerals,
    "JECC2025": province,
    "AE2024": transmission,
    "iScience2023": shared,
    "EST2021": power_capture,
    "RSER2022": industry,
    "NS2024": sdgs,
    "ICAE2020": charging,
    "AE2020": forecast,
    "Engineering2022": peaks,
    "NC2022": monte,
    "EFC2022": sectors,
    "THESIS2024": thesis,
}
