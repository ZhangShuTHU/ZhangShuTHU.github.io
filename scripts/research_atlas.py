"""Publication-specific vector figures. Use research_motion.py --plates.

Coordinates are baseline positions in a 1560-unit artboard. Numerical marks use
paper values. Conceptual curves and network links are described in the research notes.
"""

import json
from functools import lru_cache
from html import escape
from math import cos, exp, log, pi, sin
from pathlib import Path

from PIL import ImageFont

ROOT = Path(__file__).resolve().parents[1]
ICONS = json.loads((ROOT / "assets/vendor/energy-icons/masters-48.json").read_text("utf8"))["icons"]
INK, SUB, T, B, O, G, RULE, BG, WASH = range(9)
PALETTES = [
    "122d41 466073 00766c 28579d b84b26 804e8b bcccd1 ffffff eef4f5",
    "eef6fc b9cedd 53dbca 9bbaff ffa580 e0a6dc 405a6b 0e202e 172f40",
]


@lru_cache(None)
def font(style):
    return ImageFont.truetype(["arial.ttf", "arialbd.ttf", "georgia.ttf"][style], 100)


class Plate:
    def __init__(self, key, dark, object_svg):
        self.object_svg = object_svg
        self.key = key
        self.dark = dark
        self.h = 1040 if key == "EST2026" else 920
        self.c = ["#" + i for i in PALETTES[dark].split()]
        self.parts = []
        self.add = self.parts.append
        self.rect(0, 0, 1560, self.h, BG)

    def txt(self, x, y, s, n=25, col=INK, b=0, a="start", lim=None):
        s = str(s)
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

    def icon(self, x, y, name, col=T, size=56):
        self.add(
            f'<g transform="translate({x - size / 2} {y - size / 2}) scale({size / 48:.5f})" fill="{self.c[col]}">'
        )
        for d in ICONS[name]["paths"]:
            self.add(f'<path d="{d}"/>')
        self.add("</g>")

    def node(self, x, y, w, s, sub="", c=T):
        h = 84 if sub else 54
        self.rect(x - w / 2, y - h / 2, w, h, c, 5, 0.075 if not self.dark else 0.115)
        self.rect(x - w / 2, y - h / 2, 5, h, c, 2)
        self.mid(x, y - (6 if sub else -8), s, 25, c, 1, w - 22)
        if sub:
            self.mid(x, y + 24, sub, 22, INK, 0, w - 20)

    def axis(self, x, y, w, m, ticks, height=0, suffix=""):
        self.line(x, y, x + w, y, SUB, 1.6)
        for v in ticks:
            z = x + v * w / m
            if height:
                self.line(z, y - 2, z, y - height, RULE, 1.3, False, True)
            self.line(z, y, z, y + 7, SUB)
            self.mid(z, y + 32, f"{v:g}{suffix}", 21, SUB)

    def bar(self, x, y, w, f, label, c=T, h=20):
        self.rect(x, y - h / 2, w, h, RULE, 1, 0.30)
        self.rect(x, y - h / 2, w * f, h, c, 1, 0.87)
        self.rect(x + w * f - 2, y - h / 2 - 2, 3, h + 4, c)
        self.txt(x + w * f + 13, y + 8, label, 24, c, 1)

    def range(self, x, y, w, lo, hi, m, c=T, point=None):
        self.line(x, y, x + w, y, RULE, 2)
        l = x + w * lo / m
        u = x + w * hi / m
        self.line(l, y, u, y, c, 7)
        for a in [l, u]:
            self.line(a, y - 10, a, y + 10, c, 3)
        if point is not None:
            self.dot(x + w * point / m, y, c, 8, True)

    def svg(self, note):
        markers = "".join(
            f'<marker id="m{i}" viewBox="0 0 12 12" markerUnits="userSpaceOnUse" markerWidth="15" markerHeight="15" refX="11" refY="6" orient="auto"><path d="M0 0L12 6L0 12L3 6Z" fill="{c}"/></marker>'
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

    def frame(self, x, y, w, h, c=RULE, dashed=False):
        self.rect(x, y, w, h, c, 6, 0.036 if not self.dark else 0.056)
        attr = ' stroke-dasharray="10 9"' if dashed else ""
        self.add(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="none" stroke="{self.c[c]}" stroke-width="1.65" stroke-opacity=".57"{attr}/>'
        )

    def woods(self, x, y, size, n=4):
        for i in range(n):
            h = size * (0.6 + 0.35 * sin(3.4 * i + 1.2) ** 2)
            u = x + i * size * 0.39
            self.line(u, y, u, y - h * 0.77, SUB, 1.7)
            for j in range(3):
                z = y - h * 0.94 + j * h * 0.18
                d = h * (0.125 + j * 0.045)
                self.path(f"M{u} {z}l{-d} {h * 0.4}h{d * 2}Z", T, 0, fill=T, op=0.68 - 0.1 * (i % 3))
                self.path(f"M{u} {z}v{h * 0.4}h{d}Z", INK, 0, fill=INK, op=0.18)

    def ridge(self, x, y, w, h):
        # Multiple ridgelines; the profile is illustrative, never a spatial data axis.
        for j, c in enumerate((B, T, T)):
            pts = []
            for i in range(41):
                u = i / 40
                amp = (
                    0.6 + 0.16 * sin(u * 16 + j * 4) + 0.11 * sin(25 * u + 2 * j) + 0.04 * cos(90 * u)
                ) * sin(pi * u) ** 0.45
                pts.append(f"{x + u * w:.2f} {y - amp * h * (1 - 0.25 * j):.2f}")
            self.path("M" + "L".join(pts) + "Z", c, 0, fill=c, op=0.10 + 0.04 * j)
        self.line(x, y, x + w, y, SUB, 1.4)

    def strata(self, x, y, w, h, offshore=False):
        # Folded caprock and reservoir layers with an injection well.
        colors = [T, SUB, O, B, T, SUB]
        for j, c in enumerate(colors):
            pts = []
            for i in range(41):
                u = i / 40
                b = y if j == 0 else y + h * (0.16 * j + 0.052 * sin(8 * u + 2) - 0.043 * cos(10 * u))
                pts.append(f"{x + w * u:.2f} {b:.2f}")
            d = "M" + "L".join(pts)
            self.path(d + f"V{y + h}H{x}Z", c, 0, fill=BG)
            self.path(d + f"V{y + h}H{x}Z", c, 0, fill=c, op=[0.34, 0.32, 0.35, 0.63, 0.48, 0.41][j])
            self.path(d, c, 1.6)
        for i in range(20):
            for j in (1, 2, 4):
                u = (i + 0.4) / 20
                b = y + h * (0.16 * j + 0.077 + 0.052 * sin(8 * u + 2) - 0.043 * cos(10 * u))
                self.line(x + w * u - 3, b, x + w * u + 3, b - (j % 2) * 2, SUB, 1.4)
        u = x + w * 0.55
        v = y + h * 0.47
        if offshore:
            self.rect(x, y - 49, w, 49, B, 0, 0.17)
            for i in range(3):
                self.path(
                    f"M{x} {y - 50 + 14 * i}" + f"q{w / 24} -6 {w / 12} 0t{w / 12} 0" * 6, B, 1.4, op=0.77
                )
            self.icon(u, y - 78, "offshore-platform", B, 112)
        else:
            self.ridge(x, y, w, 72)
            self.woods(x + 14, y, 42, 4)
            self.woods(x + w - 59, y, 47, 3)
            self.rect(u - 27, y - 30, 56, 30, SUB)
            self.rect(u - 22, y - 24, 25, 22, WASH)
            self.line(u, y - 49, u, y - 29, INK, 6)
            self.line(u - 13, y - 49, u + 13, y - 49, O, 7)
        for c, width in [(INK, 10), (BG, 5), (O, 2.6)]:
            self.path(f"M{x + 2} {y - 12}H{u}V{v}", c, width)
        self.add(
            f'<ellipse cx="{u}" cy="{v}" rx="{w * 0.157}" ry="{h * 0.058}" fill="{self.c[O]}" opacity=".86"/>'
        )
        for i in range(10):
            self.line(
                u + (i - 5) * w * 0.026,
                v - 2 + sin(i) * 2,
                u + (i - 5) * w * 0.026,
                v + 1 + sin(i) * 2,
                BG,
                1.8,
            )

    def instrument(self, x, y, w, h, c=T):
        self.rect(x, y, w, h, c, 3, 0.08)
        for i in range(1, 9):
            self.line(x + i * w / 9, y, x + i * w / 9, y + h, RULE, 1)
        for i in range(1, 4):
            self.line(x, y + i * h / 4, x + w, y + i * h / 4, RULE, 1)
        self.line(x, y + h, x + w, y + h, SUB, 1.5)

    def art(self, x, y, k, s):
        self.add(f'<g transform="translate({x} {y}) scale({s})">')
        if k in ("wind", "solar", "city", "coal", "chem", "steel", "kiln", "farm", "grid", "water"):
            self.ridge(-153, 2, 306, 106 if k in ("wind", "grid", "water") else 68)
            if k in ("wind", "solar", "farm"):
                self.add(f'<circle cx="82" cy="-132" r="33" fill="{self.c[O]}" opacity=".16"/>')
                for i in range(3):
                    self.path(f"M-144 {-134 + 19 * i}h{58 + 15 * i}q25 0 21 -11q-6 -10 -15 -4", B, 2, op=0.33)
            if k in ("city", "coal", "chem", "steel", "kiln"):
                for i in range(13):
                    h = 22 + (i * 37 % 61)
                    self.rect(-125 + i * 20, -h, 18, h, B, 0, 0.15)
                    for j in range(int(h / 12)):
                        self.rect(-122 + i * 20, -h + j * 11 + 3, 6, 4, B, 0, 0.22)
            self.rect(-145, 3, 290, 7, T, 0, 0.15)
            self.line(-115, 15, 104, 15, SUB, 1.2)
        if k in ("fleet", "car"):
            self.line(-137, 3, 137, 3, SUB, 3)
            for i in range(7):
                self.line(-135 + i * 40, 11, -113 + i * 40, 11, SUB, 2)
        if k == "sink":
            self.strata(-134, -106, 268, 116)
        elif k == "water":
            self.woods(-134, -26, 91, 7)
            self.woods(56, -24, 79, 4)
            self.path("M-134 -23Q-53 -45 20 -31T134 -25L95 4H-103Z", B, 1, fill=B, op=0.56)
            for i in range(7):
                self.line(-70 + i * 11, -22 + i * 3, -23 + i * 14, -22 + i * 3, BG, 1.5)
            self.icon(0, -118, "droplet", B, 108)
        else:
            self.add('<g transform="translate(-175 -260)">')
            self.add(self.object_svg(k, self.dark))
            self.add("</g>")
        if k in ("wind", "city", "coal", "solar", "farm", "steel", "chem", "grid", "kiln"):
            self.woods(-148, 3, 44, 3)
            self.woods(104, 3, 53, 3)
        if k == "grid":
            for i in (-1, 1):
                self.path(f"M{i * 66} -147Q{i * 98} -117 {i * 145} -127", SUB, 1.75)
                self.path(f"M{i * 94} -116Q{i * 114} -96 {i * 145} -106", SUB, 1.75)
        self.add("</g>")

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

    def band(self, x, y, u, v, c, fill=0.12):
        self.rect(x, y, u - x, v - y, c, 0, fill)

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
    p.art(170, 238, "coal", 0.89)
    p.label(176, 295, "108 coal units", B)
    p.line(322, 161, 384, 161, B, 3, True)
    for i, (name, s) in enumerate(
        [("gas-valve", "Fuel input"), ("smart-meter", "Electricity output"), ("calendar", "Operating hours")]
    ):
        y = 75 + i * 90
        p.icon(423, y, name, B, 54)
        p.txt(470, y + 9, s, 24, INK, 1)
        p.link(686, y, 783, 164, B)
    p.node(989, 165, 385, "1,230 unit-months", "Unit and time fixed effects", B)
    p.mid(990, 73, "Output factor", 24, INK, 1)
    p.mid(992, 265, "Energy and CO₂ per kWh", 25, T, 1)
    p.line(1246, 164, 1188, 164, T, 3, True)
    p.mid(1384, 74, "Controls", 24, INK, 1)
    p.icon(1384, 157, "ore", O, 91)
    p.mid(1383, 245, "Fuel properties", 23, SUB)
    p.mid(1383, 279, "and operating time", 23, SUB)
    p.path("M990 286V320H393V362", B, 3, True)
    p.line(1172, 320, 1172, 362, B, 3, True)
    p.line(990, 320, 1172, 320, B, 3)
    p.dot(990, 320, B, 5)
    p.line(991, 83, 991, 112, B, 2.5, True)
    p.line(991, 211, 991, 233, B, 2.5, True)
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
    for j, (x, title, base, lab) in enumerate(
        [(38, "Spline slope per output point", 73.83, "±0.05"), (811, "Load groups vs ≥90%", 214.42, "±0.5")]
    ):
        p.rule(x, 397, 710, title)
        p.end(x + 709, 396, "95% CI", 21, SUB, 1)
        p.band(x + 597, 435, x + 707, 645, O, 0.07)
        for z, txt in [(444, lab[1:]), (540, "0"), (636, "−" + lab[1:])]:
            p.end(x + 64, z + 7, txt, 21, SUB)
            p.line(x + 80, z, x + 705, z, SUB if z == 540 else RULE, 1.5, False, z != 540)
        for i, name in enumerate(["≥90", "80–90", "70–80", "60–70", "50–60", "<50"]):
            u = x + 128 + i * 105
            p.mid(u, 677, name + "%", 21, O if i == 5 else SUB, 1 if i == 5 else 0)
            for k, c in enumerate([B, O]):
                a, b = ci[j][k][i]
                hi, lo = [540 + (q - base) * 96 / 55.2 for q in [a, b]]
                px = u - 11 + k * 22
                p.line(px, hi, px, lo, c, 2.7)
                for py in (hi, lo):
                    p.line(px - 6, py, px + 6, py, c, 2.6)
                p.dot(px, (lo + hi) / 2, c, 5.8, k == 1)
        p.txt(x, 735, "<50%  ·  1 pp drop" if not j else "<50% vs ≥90%", 23, INK, 1)
        for k, c in enumerate([B, O]):
            u = x + 260 + k * 237
            p.dot(u, 727, c, 6, k == 1)
            p.txt(
                u + 17,
                735,
                [["Energy +2.97%", "CO₂ +2.96%"], ["Energy +25.71%", "CO₂ +26.78%"]][j][k],
                23,
                c,
                1,
            )
    p.node(780, 837, 305, "China’s coal fleet", "Counterfactuals", SUB)
    p.node(297, 837, 514, "2023  ·  102.9 Mt CO₂", "Relative to output factors in 2011", T)
    p.node(1261, 837, 514, "2024–2060  ·  513.8 Mt CO₂", "Linear decline from 65% to 50%", O)
    p.line(622, 837, 562, 837, T, 3, True)
    p.line(937, 837, 996, 837, O, 3, True)


def mobility(p):
    p.frame(39, 38, 646, 350, B)
    for x, k, n, v in [
        (193, "car", "Private EV", "15,000 km/yr"),
        (520, "fleet", "Shared autonomous EV", "110,000 km/yr"),
    ]:
        p.art(x, 194, k, 0.82)
        p.label(x, 251, n, B, 301)
        p.mid(x, 298, v, 27, INK, 1)
        p.mid(x, 346, "1.4 occupants  ·  9 yr" if k == "car" else "2.2 occupants  ·  5 yr", 24, SUB)
    p.line(362, 62, 362, 361)
    p.rule(753, 71, 755, "Maximum shared-vehicle share of passenger-km")
    p.txt(753, 143, "NDC", 25, B, 1)
    p.txt(753, 191, "CN60", 25, T, 1)
    p.path("M839 134H860V185H839M860 160H899", SUB, 2.5, True)
    for v in [0, 25, 50]:
        y = 337 - v * 4
        p.end(976, y + 7, f"{v}%", 21, SUB)
        p.line(997, y, 1390, y, RULE, 1.5, False, True)
    for j, (values, c, lab) in enumerate(
        [([12, 30, 45, 50], T, "High"), ([5, 12, 18, 20], B, "Low"), ([0] * 4, SUB, "None")]
    ):
        points = [(1009 + i * 125, 337 - 4 * v) for i, v in enumerate(values)]
        p.path("M" + "L".join(f"{x} {y}" for x, y in points), c, 4)
        for i, (x, y) in enumerate(points):
            p.dot(x, y, c, 5, j == 1)
            if not j:
                p.mid(x, 377, 2030 + 10 * i, 22, SUB)
            if j != 2:
                p.mid(x, y - 12, values[i], 20, c, 1)
        p.txt(1422, y + 7, lab, 23, c, 1)
    p.icon(820, 288, "car-share", T, 94)
    p.path("M361 390V432H1120V395", B, 3)
    p.line(743, 433, 743, 476, B, 4, True)
    p.node(741, 525, 384, "China TIMES 2.0", "Travel demand and fleet size", B)
    p.link(545, 525, 321, 525, B)
    p.node(179, 525, 273, "New sales", "Fleet turnover", B)
    p.line(179, 569, 179, 640, T, 3, True)
    p.art(179, 763, "battery", 0.68)
    p.label(179, 813, "Battery mix", B)
    p.line(287, 716, 378, 716, T, 3, True)
    for i, (sym, z, c) in enumerate([("Li", 3, T), ("Ni", 28, B), ("Co", 27, G), ("Mn", 25, O)]):
        x = 419 + i % 2 * 87
        y = 618 + i // 2 * 78
        p.frame(x, y, 78, 71, c)
        p.txt(x + 7, y + 22, z, 19, c)
        p.mid(x + 42, y + 53, sym, 29, c, 1)
    p.label(505, 813, "Four metals", T)
    p.path("M503 829V870H795V778", T, 3, True, True)
    p.node(796, 721, 277, "Recovery", "30 / 60 / 90%", T)
    p.line(795, 676, 795, 576, T, 3, True, True)
    p.line(942, 525, 992, 525, T, 4, True)
    p.frame(1000, 452, 516, 424, T)
    p.label(1258, 509, "CN60  ·  high vs no uptake", T, 475)
    for i, (s, v) in enumerate(
        [
            ("Fleet  ·  2060", "−80.5%"),
            ("Energy  ·  2060", "−26.5%"),
            ("Metals  ·  2050", "−77.6%"),
            ("Materials CO₂  ·  2050", "−23.9 Mt"),
        ]
    ):
        y = 592 + i * 78
        p.txt(1029, y, s, 24)
        p.end(1486, y, v, 30, T, 1)
        if i < 3:
            p.rect(1029, y + 16, 455, 9, RULE, 1, 0.5)
            p.rect(1029, y + 16, 455 * [0.805, 0.265, 0.776][i], 9, T)


def shared(p):
    for i, (k, s, c) in enumerate([("coal", "Coal power", B), ("steel", "Steel", T), ("kiln", "Cement", O)]):
        y = 139 + i * 293
        p.art(168, y + 50, k, 0.71)
        p.label(169, y + 107, s, c)
        p.link(300, y, 497, 427, c, 5)
    p.dot(511, 427, INK, 10)
    p.art(709, 470, "pipe", 1.12)
    p.path("M521 427H547V417H565", INK, 5)
    p.label(697, 239, "484 emission hubs")
    p.mid(694, 276, "Power, steel, cement and ammonia", 22, SUB)
    p.mid(696, 534, "≈19,000 km of trunk lines", 28, INK, 1)
    p.mid(696, 581, "1.74 Gt CO₂/yr  ·  2050", 28, T, 1)
    for i, d in enumerate([12, 16, 20, 24]):
        x = 483 + i * 83
        p.dot(x, 655, SUB, d, True)
        p.dot(x, 655, T, d - 5, True)
        p.mid(x, 715, f"{d}″", 21, SUB, 1)
    p.mid(902, 649, ">65%", 31, T, 1)
    p.mid(902, 692, "of pipelines", 22, INK)
    p.node(696, 817, 562, "≈50% of route length", "Overlap with oil and gas corridors", SUB)
    for y, c in [(146, G), (583, B)]:
        p.link(834, 378, 1138, y, c, 4)
    p.node(703, 91, 478, "Source–sink matching", "113 candidate storage sites", T)
    p.line(703, 135, 703, 202, T, 3, True)
    p.frame(1082, 36, 435, 372, G)
    p.strata(1144, 158, 309, 125)
    p.label(1300, 334, "Onshore storage", G)
    p.mid(1300, 378, "Inland sedimentary basins", 23)
    p.frame(1082, 448, 435, 435, B)
    p.strata(1144, 595, 309, 87, True)
    p.label(1299, 718, "Offshore storage", B)
    p.mid(1299, 761, "Northern South China Sea", 24)
    p.mid(1299, 826, "0.20 Gt/yr  ·  11.5%", 29, B, 1)


def transmission(p):
    p.art(157, 237, "wind", 0.85)
    p.art(431, 236, "solar", 0.9)
    p.art(780, 229, "grid", 0.94)
    p.art(1119, 234, "battery", 0.94)
    p.art(1394, 229, "city", 0.87)
    for x, l in [(157, "Wind"), (431, "Solar"), (780, "UHV lines"), (1119, "Storage"), (1394, "Demand")]:
        p.label(x, 287, l)
    for x, u in [(568, 625), (932, 996), (1230, 1273)]:
        p.line(x, 151, u, 151, B, 4, True)
    p.node(779, 392, 630, "China TIMES-30PE", "30 provinces  ×  4 seasons  ×  5 daily periods", B)
    for i in range(4):
        for j in range(5):
            p.rect(632 + j * 62, 314 + i * 6, 56, 4, [T, B, G, O][i])

    p.path("M457 392H255V471", T, 3, True)
    p.path("M1102 392H1264V471", B, 3, True)
    p.frame(35, 480, 788, 404, T)
    p.frame(858, 480, 661, 404, B)
    for label, y, c, links in [
        ("Inner Mongolia", 575, B, [0, 1, 2]),
        ("Northwest China", 723, T, [3, 4]),
        ("Sichuan", 787, G, [4]),
        ("Yunnan", 848, O, [5]),
    ]:
        for j in links:
            p.link(279, y, 506, 521 + j * 64, c, 3)
        p.dot(275, y, c, 7)
        p.end(251, y + 8, label, 23, c, 1)
    for i, s in enumerate(
        ["Beijing–Tianjin–Hebei", "Shandong", "Henan", "Central China", "Yangtze River Delta", "Guangdong"]
    ):
        y = 521 + i * 64
        p.dot(520, y, INK, 7, True)
        p.txt(543, y + 8, s, 23, INK, 1, lim=270)
    p.mid(1189, 527, "2060 infrastructure", 27, INK, 1)
    for x, label, c in [(1213, "CN60", B), (1419, "CN50", T)]:
        p.label(x, 578, label, c)
    for i, (lab, u, v) in enumerate(
        [
            ("UHV capacity", "652 GW", "940 GW"),
            ("UHV transfers", "2,855 TWh", "4,215 TWh"),
            ("Storage", "935 GW", "1,147 GW"),
        ]
    ):
        y = 627 + i * 75
        p.txt(885, y, lab, 24, INK, 1)
        p.mid(1213, y, u, 25, B, 1)
        p.mid(1419, y, v, 25, T, 1)
        ratio = [652 / 940, 2855 / 4215, 935 / 1147][i]
        p.rect(1138, y + 13, 150 * ratio, 8, B)
        p.rect(1344, y + 13, 150, 8, T)
    p.line(889, 812, 1482, 812)
    p.txt(885, 854, "UHV share of transfers", 22, INK, 1)
    p.mid(1213, 854, "42.3%", 24, B, 1)
    p.mid(1419, 854, "59.7%", 24, T, 1)


def climate(p):
    # The same three representatives are compared across time, temperature, cost and distribution.
    scenarios = [
        ("Climate", B, 2023, 2049, "0", 10.1, 4.13, 11, 198),
        ("Balanced", T, 2027, 2050, "≈−6", 14.7, 3.21, 16, 18),
        ("Affordability", O, 2029, 2055, "−13.6", 17.1, 2.69, 12, 186),
    ]
    p.frame(34, 31, 1492, 288, B)
    p.txt(58, 78, "400 Gt CO₂ budget", 27, INK, 1)
    p.txt(59, 114, "432 simulated pathways", 23, SUB)
    p.pixels(63, 147, 36, 432, 8, B, 350)
    p.txt(61, 287, "350 uniform   +   82 guided", 22, INK, 1)
    p.line(373, 169, 433, 169, B, 3, True)
    p.node(610, 167, 335, "GCAM  ·  32 regions", "Energy, land, water and climate", B)
    p.node(1054, 167, 350, "24 indicators  ·  12 SDGs", "Evaluate each pathway", T)
    p.line(784, 168, 870, 168, T, 3, True)
    p.path("M1054 120V77H907M752 77H610V119", G, 3, True)
    p.mid(831, 85, "Bayesian loop", 22, G, 1)
    p.mid(832, 268, "LLM coordinates sampling and model runs", 23, SUB)
    p.line(1235, 168, 1285, 168, T, 3, True)
    p.mid(1401, 84, "K-means", 24, INK, 1)
    for i, (_, c, *_) in enumerate(scenarios):
        x = 1328 + i * 72
        p.dot(x, 157, c, 29, True)
        p.path(f"M{x - 12} 157l12 -13 12 13 -12 13Z", c, 2, fill=c)
    p.mid(1401, 237, "TOPSIS", 24, INK, 1)
    p.mid(1401, 276, "3 pathways", 23, T, 1)
    p.line(1400, 320, 1400, 360, T, 3, True)
    p.rule(42, 382, 523, "Cost  ·  % of global GDP")
    p.rule(620, 382, 889, "Timing and SDG outcomes")
    p.end(1507, 382, "32 regions × 20 indicators  ·  3 ties", 22, SUB)
    for v in [2.5, 3, 3.5, 4]:
        y = 793 - (v - 2.5) * 199
        p.end(87, y + 7, f"{v:.1f}", 21, SUB)
        p.line(103, y, 554, y, RULE, 1.6)
    for v in [10, 12, 14, 16, 18]:
        x = 102 + (v - 9) * 50
        p.mid(x, 828, v, 21, SUB)
        p.line(x, 429, x, 793, RULE, 1.3, False, True)
    p.mid(323, 875, "Overshoot (°C·yr)  ·  2020–2100", 23, INK, 1)
    for x, first, second in [
        (869, "Peak", "year"),
        (972, "Net zero", "≈ year"),
        (1095, "2100 CO₂", "Gt/yr"),
        (1240, "Wins vs tax", "of 24"),
        (1416, "Strictly worst", "of 640"),
    ]:
        p.mid(x, 439, first, 22, INK, 1)
        p.mid(x, 468, second, 21, SUB)
    p.mid(708, 454, "Pathway", 23, INK, 1)
    for i, (name, c, peak, zero, end, x, y, worst, bad) in enumerate(
        scenarios + [("Carbon tax", SUB, None, None, None, 12.55, 3.09, None, 235)]
    ):
        u, v = 102 + (x - 9) * 50, 793 - (y - 2.5) * 199
        p.dot(u, v, c, 10, i == 3)
        tx, ty = [(248, 451), (400, 581), (406, 737), (182, 669)][i]
        p.rect(tx - 71, ty - 21, 142, 53, BG, 3, 0.95)
        p.mid(tx, ty, name, 22, c, 1)
        p.mid(tx, ty + 26, f"{x} / {y}%", 20, c)
        z = 526 + i * 101
        if i == 1:
            p.rect(614, z - 42, 901, 86, T, 3, 0.085)
        p.dot(636, z, c, 7, i == 3)
        p.txt(657, z + 7, name, 23, c, 1)
        if peak:
            p.mid(870, z + 8, peak, 23)
            p.mid(972, z + 8, zero, 23)
            p.mid(1095, z + 8, end, 23)
            p.pixels(1183, z - 21, 12, 24, 10, c, worst)
            p.mid(1241, z + 26, f"{worst} / 24", 21, c, 1)
        else:
            p.mid(917, z + 8, "Benchmark", 23, SUB)
            p.mid(1095, z + 8, "−11.2", 23, SUB)
            p.mid(1241, z + 8, "—", 23, SUB)
        p.rect(1334, z + 12, 167, 9, RULE, 1, 0.5)
        p.rect(1334, z + 12, 167 * bad / 640, 9, c)
        p.mid(1415, z - 4, f"{bad}  ({bad / 640:.2%})", 22, c, 1)
        p.line(620, z + 50, 1510, z + 50, RULE, 1.2)


def adequacy(p):
    p.art(180, 208, "city", 0.86)
    p.icon(350, 100, "cloud-rain", B, 95)
    for i in range(4):
        p.line(323 + i * 16, 153, 314 + i * 16, 173, B, 2)
    p.path("M87 294H392", RULE, 1.6)
    p.mid(239, 335, "Weather × economic activity", 21, SUB)
    p.label(239, 261, "Hourly load inputs", B)
    p.line(431, 157, 506, 157, B, 4, True)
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
    p.frame(977, 43, 533, 269, B)
    p.label(1244, 102, "2060 hourly demand", B)
    p.mid(1244, 165, "30 provinces × 8,760 hours", 26)
    p.mid(1244, 222, "23,263 TWh annually", 26, INK, 1)
    p.mid(1244, 271, "3,234 GW summer peak", 25, O, 1)
    p.path("M1244 315V370H784V413", B, 3, True)
    p.node(784, 467, 466, "Dispatch and adequacy", ">300 configurations per pathway", B)
    for x, k, name, lab, l, u, c in [
        (367, "grid", "Zhejiang  ·  transmission 1× → 3×", "Storage fixed at 3 h", 50.56, 75.87, T),
        (1196, "battery", "Zhejiang  ·  storage 0 → 12 h", "Reference transmission", 36.13, 54.60, B),
    ]:
        p.link(547 if x < 700 else 1020, 467, x, 559, c)
        p.frame(x - 327, 570, 654, 306, c)
        p.art(x - 218, 767, k, 0.58)
        p.mid(x + 94, 633, name, 24, c, 1, 462)
        p.mid(x + 94, 680, lab, 24, SUB)
        for v in [30, 80]:
            p.line(x - 63 + 6 * (v - 30), 737, x - 63 + 6 * (v - 30), 763, RULE, 2)
        p.line(x - 63, 751, x + 237, 751, RULE, 3)
        a = x - 63 + (l - 30) * 6
        b = x - 63 + (u - 30) * 6
        p.line(a, 751, b, 751, c, 6)
        for z, v in [(a, l), (b, u)]:
            p.dot(z, 751, c, 10, z == a)
            p.mid(z, 808, f"{v}%", 23, c, 1)
    p.mid(1245, 416, "National adequacy +16.25%", 23, G, 1)
    p.node(253, 466, 419, "Spatial and temporal shortages", "Imports versus local discharge", T)
    p.line(466, 466, 542, 466, T, 3, True)
    p.mid(367, 854, "Imports  +64.72 TWh", 23, T, 1)
    p.mid(1196, 854, "Discharge  +66.22 TWh", 23, B, 1)


def nexus(p):
    p.art(160, 226, "coal", 0.76)
    p.art(403, 226, "wind", 0.71)
    p.art(1167, 225, "farm", 0.74)
    p.ridge(1281, 225, 230, 114)
    p.woods(1314, 223, 132, 4)
    p.woods(1308, 226, 69, 7)
    p.node(305, 323, 516, "China TIMES 2.0", "Energy supply and demand", B)
    p.node(1257, 323, 516, "GLOBIOM–G4M emulator", "84 optimised land pathways", T)
    p.line(568, 294, 991, 294, B, 4, True)
    p.line(991, 355, 569, 355, T, 4, True)
    p.mid(780, 261, "Bioenergy demand", 25, B, 1)
    p.mid(780, 397, "Biomass and carbon sinks", 25, T, 1)
    p.node(780, 112, 505, "4,000+ Latin hypercube cases", "Early or later cuts  ×  SDG measures", G)
    p.line(780, 155, 780, 218, G, 3, True)
    p.art(779, 629, "water", 0.9)
    p.node(780, 699, 415, "CWatM", "Regional water availability", G)
    for x, u, s, c in [(298, 642, "Energy withdrawals", B), (1262, 920, "Irrigation demand", T)]:
        p.path(f"M{x} 367V500H{u}", c, 4, True)
        p.mid((x + u) / 2, 471, s, 24, c, 1)
    p.path("M567 698H86V369", G, 3, True, True)
    p.path("M993 698H1471V369", G, 3, True, True)
    p.mid(315, 657, "Water supply and cost", 25, G, 1)
    p.icon(210, 568, "water-pump", B, 83)
    p.icon(361, 568, "droplet", B, 62)
    p.line(321, 568, 271, 568, B, 3, True)
    for j in range(6):
        p.sprig(1127 + 42 * j, 597, 0.85 + 0.45 * (j % 2))
    p.line(1088, 610, 1383, 610, T, 2)
    for j in range(5):
        a = 1112 + j * 55
        p.path(f"M{a} 557q24 -40 50 0", B, 2, False, True)
    p.mid(1240, 657, "Water supply and cost", 25, G, 1)
    for x in (315, 1240):
        p.line(x, 700, x, 763, SUB, 3, True)
    p.frame(46, 773, 700, 227, B)
    p.label(396, 822, "Early action  ·  primary renewables", B, 634)
    for i, (year, v) in enumerate([(2020, 10), (2035, 25), (2060, 64)]):
        x = 172 + i * 220
        p.ring(x, 898, 45, v / 100, B, f"{v}%")
        p.mid(x, 983, year, 22, INK, 1)
    p.frame(795, 773, 716, 227, T)
    p.label(1153, 822, "Forest sink lost per unit of BECCS removal", T, 654)
    for i, (s, v) in enumerate(
        [
            ("Early  ·  2060", 0.01),
            ("Early  ·  2100", 0.14),
            ("CN60  ·  2060", 0.33),
            ("CN60-SDG  ·  2060", 0.49),
        ]
    ):
        y = 857 + i * 40
        p.txt(834, y + 8, s, 23, INK, 1)
        p.bar(1076, y, 314, v / 0.5, f"{v:.2f}", T if i < 2 else O, 16)


def hourly(p):
    p.rule(42, 70, 707, "China TIMES 2.0  ·  56 representative time slices")
    for i, name in enumerate(["Year", "Season", "Week", "Day", "Hour"]):
        x = 107 + 142 * i
        p.mid(x, 137, name, 23, INK, 1)
        if i:
            p.line(x - 92, 177, x - 48, 177, SUB, 2, True)
        if i < 4:
            n = [1, 4, 7, 12][i]
            for j in range(n):
                p.rect(x - 37 + j * 76 / n, 160, 76 / n - 2, 34, B, 1, 0.3 + 0.6 * (j % 2 == 0))
        else:
            p.dot(x, 176, T, 24, True)
            p.path(f"M{x} 158V176l13 7", T, 3)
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
    for x, k, n in [(947, "wind", "Supply"), (1177, "battery", "Storage"), (1410, "fleet", "V2G")]:
        p.art(x, 169, k, 0.64)
        p.label(x, 229, n, T)
        p.line(x, 239, x, 274, T, 3, True)
    p.line(390, 350, 390, 421, B, 3, True)
    p.line(1179, 368, 1179, 421, T, 3, True)
    p.frame(42, 432, 706, 443, B)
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
    p.frame(818, 432, 700, 443, T)
    p.label(1168, 488, "Active demand response vs hourly CN60", T, 637)
    p.art(976, 659, "water", 0.78)
    p.txt(1122, 575, "Pumped hydro investment", 25, INK, 1)
    p.txt(1122, 646, "−23%", 45, T, 1)
    for i, (name, v, c) in enumerate([("V2G incentives", 4.9, B), ("Investment saved", 14, T)]):
        y = 735 + i * 83
        p.txt(849, y + 8, name, 23, INK, 1)
        p.bar(1067, y, 299, v / 14, f"${v:g} bn", c, 23)


def minerals(p):
    for x, k, lab, c in [(184, "solar", "Solar PV mix", B), (559, "wind", "Turbine mix", T)]:
        p.art(x, 198, k, 0.78)
        p.label(x, 251, lab, c)
        p.path(f"M{x} 272V306H372V342", c, 3, x == 559)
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
    p.line(372, 575, 372, 625, B, 3, True)
    p.mid(372, 664, "19 critical materials", 26, INK, 1)
    for i, (row, c) in enumerate(
        [("V Ni Cu Nb Mo Nd U", T), ("Ga Ge As Se In Te", B), ("Hf Pr Tb Dy Ag Cd", B)]
    ):
        symbols = row.split()
        for j, sym in enumerate(symbols):
            x = 372 + 84 * (j - (len(symbols) - 1) / 2)
            y = 711 + 65 * i
            highlight = sym in ("Ga", "Te", "Nd", "Tb")
            p.rect(x - 37, y - 26, 74, 54, c, 3, 0.17 if highlight else 0.055)
            p.mid(x, y + 9, sym, 26, c, 1 if highlight else 0)
            if highlight:
                p.rect(x - 37, y + 25, 74, 4, c)
    p.path("M627 777H731V204H786", T, 3, True)
    p.line(731, 646, 786, 646, T, 3, True)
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
    for i, (name, v, c) in enumerate([("Ga", 20, B), ("Te", 10, B), ("Nd", 14, T), ("Tb", 23, T)]):
        y = 572 + i * 63
        p.txt(811, y + 8, name, 24, c, 1)
        p.bar(894, y, 485, v / 25, f"{v}%", c, 22)
    p.line(1088, 528, 1088, 789, O, 2.6, False, True)
    p.txt(1105, 537, "10% threshold", 20, O, 1)
    p.node(1160, 854, 710, "Thin-film PV sensitivity", "Gallium demand may grow as much as 56-fold", B)


def review(p):
    p.frame(41, 40, 1479, 236, B)
    p.pixels(59, 102, 9, 54, 18, B, 54)
    p.txt(250, 126, "China  ·  end of 2024", 29, INK, 1)
    p.txt(250, 186, "54 operating projects", 27, B, 1)
    p.link(565, 150, 710, 150, T)
    p.node(900, 149, 358, "+ planned projects", ">100 projects in total", T)
    p.line(1085, 149, 1168, 149, T, 3, True)
    p.txt(727, 235, "Including projects in development", 21, SUB)
    p.mid(1340, 135, ">8.5 Mt/yr", 35, T, 1)
    p.mid(1340, 185, "Capture capacity", 24)
    p.mid(1354, 232, "Operating + planned", 21, SUB)
    p.path("M376 204V321H248V371", B, 3, True)
    p.path("M376 322H1310V371", B, 3, True)
    for i, (k, lab, sub, risk, lever, c) in enumerate(
        [
            ("chem", "Capture", "≈4.4 Mt CO₂/yr", "High capital cost", "Investment incentives", B),
            ("pipe", "Transport", "Qilu–Shengli  ·  109 km", "Fragmented links", "Shared transport hubs", T),
            (
                "sink",
                "Use or injection",
                "≈4.0 Mt CO₂/yr",
                "Long-term storage risk",
                "Monitoring and liability",
                G,
            ),
        ]
    ):
        x = 249 + 530 * i
        p.art(x, 556, k, 0.91)
        p.label(x, 613, lab, c)
        p.mid(x, 661, sub, 26)
        if i == 2:
            p.mid(x, 711, "≈90% above 2023 capacity", 22, G, 1)
        if i == 1:
            p.mid(x, 711, "Pipeline demonstration", 22, T, 1)
        if i == 0:
            p.mid(x, 711, "Operating capacity", 22, B, 1)
        p.line(x, 721, x, 760, c, 3, True)
        p.node(x, 812, 416, risk, lever, c)
        if i:
            p.line(x - 386, 482, x - 149, 482, SUB, 4, True)


def power_capture(p):
    p.art(162, 217, "coal", 0.82)
    p.label(164, 270, "Power plants", B)
    p.line(300, 154, 398, 154, B, 3, True)
    p.node(602, 154, 392, "China TIMES", "2050 sector capture target", B)
    p.line(808, 154, 921, 154, T, 3, True)
    p.art(1020, 197, "pipe", 0.72)
    p.line(1111, 137, 1201, 137, T, 3, True)
    p.strata(1204, 150, 308, 106)
    p.mid(1080, 267, "Source–sink matching", 24, T, 1)
    p.frame(40, 319, 627, 561, B)
    p.rule(70, 375, 566, "ChinaCCUS DSS 2.0  ·  9 scenarios", B)
    p.mid(352, 434, "Maximum transport distance", 24, INK, 1)
    for i, val in enumerate([100, 300, 800]):
        p.mid(286 + 136 * i, 492, f"{val} km", 22, SUB, 1)
    for j, (lab, c) in enumerate([("Low", B), ("Medium", T), ("High", O)]):
        y = 559 + j * 87
        p.txt(78, y + 9, lab, 24, c, 1)
        for i in range(3):
            x = 286 + 136 * i
            p.rect(x - 54, y - 32, 108, 64, c, 4, 0.08)
            p.line(x - 36, y, x + 36, y, c, 2.5)
            p.dot(x - 38, y, c, 6)
            p.dot(x + 38, y, c, 7, True)
            for a in range(j):
                p.path(f"M{x - 33} {y}q31 {(1 if a == 0 else -1) * 33} 65 0", c, 2.3)
    p.mid(354, 832, "Minimise capture + transport + storage costs", 23, INK, 1)
    p.path("M602 200V291H352V312", B, 3, True)
    p.line(673, 587, 747, 587, T, 4, True)
    p.rule(762, 377, 742, "Representative layouts in 2050")
    for x, lab in [(862, "CO₂ captured"), (1121, "Total route length"), (1395, "Annual cost")]:
        p.mid(x, 451, lab, 23, INK, 1)
    for j, (v, u, t, c) in enumerate([(0.4, 5100, 14, B), (1.1, 18000, 52, T), (1.7, 37000, 83, O)]):
        y = 526 + j * 93
        p.mid(862, y + 8, f"{v} Gt/yr", 26, c, 1)
        p.rect(987, y - 22, 267, 13, RULE, 0, 0.35)
        p.rect(987, y - 22, 267 * u / 37000, 13, c)
        p.mid(1121, y + 27, f"{u:,} km", 23, c, 1)
        p.mid(1399, y + 8, f"USD {t} bn", 24, c, 1)
    p.line(762, 774, 1504, 774)
    p.txt(762, 848, "Common pipe diameters", 23, INK, 1)
    for j, d in enumerate([12, 16, 20]):
        x = 1104 + j * 152
        p.dot(x, 840, T, d * 1.24, True)
        p.dot(x, 840, SUB, d * 1.24 - 5, True)
        p.txt(x + 32, 847, f"{d}″", 23, SUB, 1)


def industry(p):
    p.node(200, 138, 330, "GCAM 5.4", "11 industrial subsectors", B)
    p.path("M200 181V357H379", B, 3, True)
    p.path("M200 358H50V720H381", B, 3)
    p.ring(211, 502, 73, 0.81, T, "81%")
    p.mid(213, 626, "2015 CO₂ share", 24, T, 1)
    p.frame(387, 40, 618, 485, T)
    for i, (k, name) in enumerate([("kiln", "Cement"), ("steel", "Steel"), ("chem", "Chemicals")]):
        x = 498 + i * 199
        p.art(x, 211, k, 0.58)
        p.mid(x, 272, name, 24, INK, 1)
        p.path(f"M{x} 296V323H695V361", T, 3, i == 1)
    p.node(696, 415, 508, "Process emissions and heat", "Fuel switching and carbon capture", T)
    p.node(695, 600, 584, "Eight other subsectors", "Efficiency and direct electrification", B)
    for i, lab in enumerate(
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
        x = 417 + i % 2 * 298
        y = 701 + (i // 2) * 51
        p.dot(x, y - 7, B, 4)
        p.txt(x + 21, y, lab, 23, INK)
    p.line(381, 720, 381, 600, B, 3)
    p.line(381, 600, 400, 600, B, 3, True)
    p.line(1006, 277, 1080, 277, T, 4, True)
    p.frame(1090, 40, 429, 484, T)
    p.label(1305, 101, "2015–2050 cuts", T)
    p.mid(1305, 153, "Share from the three sectors", 23)
    for i, (s, v) in enumerate([("S60", 85), ("S55", 84), ("S50", 83)]):
        y = 238 + i * 98
        p.txt(1123, y + 8, s, 24, INK, 1)
        p.bar(1196, y, 214, v / 100, f"{v}%", T, 23)
    p.path("M1021 277V722", B, 3)
    p.node(1305, 646, 425, "Capture >0.3 Gt CO₂/yr", "Around 2035–2040", T)
    p.node(1305, 824, 425, "Hydrogen 5.2–10.4%", "Industrial energy in 2050", B)
    p.path("M1021 722V824H1084", B, 3, True)
    p.line(993, 600, 1021, 600, B, 3)
    p.path("M1021 722V647H1083", B, 3, True)


def consensus(p):
    p.frame(35, 35, 462, 848, B)
    for i in range(22):
        x = 78 + i % 8 * 49
        y = 73 + i // 8 * 68
        p.rect(x, y, 34, 46, B, 2, 0.14)
        for j in range(4):
            p.line(x + 7, y + 9 + j * 9, x + 26 - (6 if j == 3 else 0), y + 9 + j * 9, B, 2)
    p.label(265, 311, "22 energy and climate models", B, 430)
    p.mid(268, 353, "Results published since 2021", 23, SUB)
    p.path("M76 390H453L351 511H185Z", B, 2, fill=WASH)
    p.mid(266, 437, "Align years", 24, B, 1)
    p.mid(266, 475, "and metrics", 23, B, 1)
    p.line(266, 513, 266, 562, B, 3, True)
    p.node(265, 612, 377, "2060 model spread", "10th–90th percentiles", B)
    p.line(264, 655, 264, 702, B, 3, True)
    p.mid(265, 745, "Energy supply investment", 24, INK, 1)
    p.mid(265, 800, "CNY 123–246 trillion", 30, T, 1)
    p.mid(265, 844, "2025–2060", 22, SUB)
    p.path("M458 612H543V163", B, 3)
    p.line(543, 612, 543, 750, B, 3)
    for i, (k, s, l, v, u, c, where) in enumerate(
        [
            ("wind", "Non-fossil primary energy", 77, 80, 97, T, "Coal-equivalent basis"),
            ("grid", "End-use electrification", 56, 62, 77, B, "Share of final energy"),
            ("sink", "Annual CO₂ captured", 0.86, 1.77, 2.79, O, "Scale of CCUS"),
        ]
    ):
        y = 163 + 293 * i
        p.line(543, y, 583, y, c, 3, True)
        p.art(706, y + 66, k, 0.68)
        p.txt(855, y - 91, s, 26, INK, 1)
        p.txt(856, y - 51, where, 22, SUB)
        unit = "%" if i < 2 else " Gt"
        m = 100 if i < 2 else 3
        p.end(1504, y - 50, f"≈{v}{unit}   ({l}–{u}{unit})", 24, c, 1)
        p.rect(861 + 610 * l / m, y - 7, 610 * (u - l) / m, 36, c, 2, 0.13)
        p.range(861, y + 11, 610, l, u, m, c, v)
        p.axis(861, y + 54, 610, m, [0, 25, 50, 75, 100] if i < 2 else [0, 1, 2, 3], suffix=unit)
        if i < 2:
            p.line(595, y + 143, 1516, y + 143)


def province(p):
    p.node(282, 117, 472, "China TIMES-30PE", "30 provincial power systems", B)
    p.line(282, 161, 282, 220, B, 3, True)
    p.node(282, 273, 472, "Comparable national CO₂ budgets", "Generation, dispatch and trade", B)
    for i, (s, n, v, c) in enumerate(
        [("CN60", "National optimum", "5,522 GW", T), ("CN60P", "Provincial limits", "6,393 GW", G)]
    ):
        x = 154 + i * 262
        p.path(f"M283 319V340H{x}V411", c, 3, True)
        p.node(x, 462, 235, s, n, c)
        p.mid(x, 577, v, 30, c, 1)
    p.mid(284, 625, "Wind and solar capacity in 2060", 24, INK, 1)
    p.line(284, 637, 284, 651, B, 3, True)
    p.node(284, 702, 471, "143–159 GW of BECCS", "Power-sector negative emissions", B)
    p.mid(284, 795, "Power and heat investment  ·  2020–60", 23, INK, 1, 506)
    p.mid(284, 846, "CP30  $5.5 tn    →    CN60  $7.4 tn", 25, B, 1)
    p.path("M154 505V528H591V168H652", T, 3, True)
    p.line(591, 456, 652, 456, T, 3, True)
    p.path("M591 454V754H653", T, 3, True)
    for i, (k, s, rows, c) in enumerate(
        [
            ("wind", "Wind + solar", [("Inner Mongolia", 3478), ("Gansu", 1488), ("Xinjiang", 1365)], T),
            ("reactor", "Nuclear", [("Zhejiang", 462), ("Guangdong", 299), ("Jiangsu", 231)], B),
            ("water", "Hydro", [("Sichuan", 310), ("Yunnan", 142)], G),
        ]
    ):
        y = 167 + i * 292
        p.frame(663, y - 126, 853, 252, c)
        if k == "reactor":
            p.ridge(700, y + 38, 192, 75)
            p.path(f"M752 {y + 35}v-65a46 46 0 1 1 92 0v65Z", B, 3, fill=WASH)
            p.rect(761, y + 8, 74, 24, B)
            p.icon(798, y - 32, k, c, 68)
            p.woods(703, y + 39, 46, 3)
            p.woods(850, y + 39, 42, 3)
        else:
            p.art(796, y + 34, k, 0.61)
        p.mid(798, y + 87, s, 24, c, 1)
        p.txt(962, y - 77, "CN60  ·  2060 generation (TWh)", 23, c, 1)
        for j, (lab, v) in enumerate(rows):
            z = y - 24 + j * 55
            p.txt(961, z + 8, lab, 23)
            p.bar(1141, z, 265, v / 3500, f"{v:,}", c, 16)


def sdgs(p):
    p.frame(550, 40, 460, 842, T)
    p.mid(780, 99, "CN60 + SDG measures", 27, T, 1)
    p.mid(780, 148, "Demand and diet shifts", 23)
    p.mid(780, 185, "Irrigation and air controls", 23)
    p.line(780, 213, 780, 274, T, 3, True)
    p.art(780, 468, "city", 0.92)
    p.mid(780, 525, "China TIMES", 28, INK, 1)
    p.mid(780, 565, "Energy and emissions", 24, SUB)
    p.line(780, 591, 780, 658, B, 3, True)
    p.mid(780, 710, "Climate feedback  ·  2060", 24, B, 1)
    for y, n, v, c in [(774, "Heating", "−2.4 to −11%", B), (832, "Cooling", "+8.6 to +45%", O)]:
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
        if i == 3:
            p.icon(x + 87, y + 155, k, c, 115)
            for j in range(36):
                a = j * 2.399
                p.dot(x + 83 + 72 * cos(a), y + 155 + 71 * sin(a), c, 1 + j % 3)
        else:
            p.art(x + 87, y + 222, k, 0.53)
        for j, s in enumerate(
            [
                ["Food waste", "Cropland pressure"],
                ["Agricultural use", "Water supply"],
                ["Fossil fuel phase-out", "Electrification"],
                ["PM₂.₅ exposure", "Ageing population"],
            ][i]
        ):
            p.txt(x + 192, y + 133 + j * 55, s, 22, INK, 1, lim=247)
        u = 546 if not i % 2 else 1017
        v = 485 if not i % 2 else 1070
        z = 220 if i < 2 else 630
        p.line(u, z, v, z, c, 3, True)
        p.line(v, z + 36, u, z + 36, c, 3, True)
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
    p.art(187, 212, "car", 0.94)
    p.label(187, 273, "Night charging", B)
    p.mid(187, 318, "Higher overnight load", 24)
    p.art(187, 668, "solar", 0.92)
    p.label(187, 729, "Distributed PV", T)
    p.mid(187, 774, "Daytime net-load trough", 24)
    p.link(338, 154, 425, 327, B, 3)
    p.link(338, 599, 425, 482, T, 3)
    p.frame(435, 42, 684, 830, B)
    p.label(777, 107, "China TIMES  ·  storage dispatch", B, 627)
    for i, (s, c) in enumerate([("Night", B), ("Day", O), ("Night", B)]):
        x = 478 + 199 * i
        p.band(x, 204, x + 199, 520, c, 0.068)
        p.mid(x + 99, 182, s, 23, c, 1)
        if i == 1:
            p.dot(x + 99, 262, c, 21, True)
            for j in range(12):
                ang = j * pi / 6
                p.line(
                    x + 99 + 30 * cos(ang),
                    262 + 30 * sin(ang),
                    x + 99 + 40 * cos(ang),
                    262 + 40 * sin(ang),
                    c,
                    2.5,
                )
        else:
            p.path(f"M{x + 91} 237a26 26 0 1 0 32 33q-37 3 -32 -33Z", c, 1, fill=c, op=0.7)
    p.path("M479 476C655 509 652 326 777 326S941 493 1074 475", SUB, 4, False, True)
    p.path("M479 357C598 404 640 301 687 406S833 508 882 402S1002 334 1074 381", T, 6)
    p.line(511, 566, 581, 566, SUB, 4, False, True)
    p.txt(596, 573, "Initial", 22, SUB, 1)
    p.line(780, 566, 845, 566, T, 5)
    p.txt(862, 573, "With EVs and PV", 22, T, 1)
    p.line(470, 612, 1084, 612)
    for i, lab in enumerate(["Initial", "With EVs and PV"]):
        y = 679 + 102 * i
        p.mid(776, y, lab, 22, SUB if not i else T, 1)
        for j in range(3):
            x = 577 + 199 * j
            charging = j % 2 == i
            p.rect(x - 88, y + 15, 176, 45, T if charging else O, 4, 0.11)
            p.mid(x, y + 46, "Charge" if charging else "Discharge", 23, T if charging else O, 1)
    p.link(1126, 407, 1210, 407, T)
    p.art(1363, 293, "battery", 1)
    p.label(1362, 351, "Grid storage", T, 303)
    p.mid(1363, 412, "Load balancing", 24)
    p.rule(1194, 535, 318, "ZERO60  ·  2050", B)
    p.ring(1350, 661, 77, 0.85, B, "85%")
    p.mid(1349, 790, "Electric vehicle share", 23, INK, 1)
    p.mid(1350, 838, "≈1,400 PJ of electricity", 22, SUB)


def forecast(p):
    for j, c in enumerate([B, T, G]):
        y = 257 + j * 271
        p.instrument(48, y - 165, 215, 165, c)
        p.instrument(382, y - 165, 232, 165, c)
        mu = 468 + j * 27
        quantiles = [mu + 21 * log((i + 1) / (10 - i)) for i in range(10)]
        for i, u in enumerate(quantiles):
            x = 64 + i * 20
            h = (u - 377) * 0.81
            p.line(x, y, x, y - h, c, 2)
            p.dot(x, y - h, c, 5)
            coords = [(382 + 4 * k, y - 55 * exp(-(((382 + 4 * k - u) / 22) ** 2))) for k in range(59)]
            p.path("M" + "L".join(f"{x} {v:.1f}" for x, v in coords), c, 1.9, op=0.45)

        def density(x, qs=quantiles):
            return sum(exp(-(((x - u) / 22) ** 2)) for u in qs)

        coords = [(382 + 4 * k, y - 35 * density(382 + 4 * k)) for k in range(59)]
        p.path("M" + "L".join(f"{x} {v:.1f}" for x, v in coords), c, 4)
        p.mid(154, y + 41, "Quantiles", 23, c, 1)
        p.mid(498, y + 41, "Kernel estimate", 23, c, 1)
        p.line(277, y - 80, 367, y - 80, c, 3, True)
        p.link(627, y - 80, 748, 447, c, 3)
    p.frame(759, 296, 403, 301, T)
    p.art(963, 506, "mix", 0.99)
    p.label(961, 566, "Weighted densities", T)
    p.node(958, 137, 401, "Perturbation search", "Update forecast weights", G)
    p.line(956, 181, 956, 286, G, 3, True)
    p.node(958, 750, 403, "Minimise CRPS", "Compare CDF with realised load", B)
    p.line(956, 599, 956, 699, B, 3, True)
    p.path("M1160 750H1204V139H1167", B, 3, True, True)
    p.line(1167, 451, 1240, 451, T, 3, True)
    p.frame(1249, 58, 273, 806, T)
    p.mid(1387, 118, "CRPS gain", 27, T, 1)
    p.mid(1387, 158, "vs best individual", 23)
    p.mid(1386, 442, "ISO-NE zones", 21, B, 1)
    for i, (region, val) in enumerate(
        [("Guangdong", 1.54), ("ISO New England", 2.9), ("New Hampshire", 6.24), ("SEMASS", 2.05)]
    ):
        y = [222, 321, 500, 602][i]
        p.mid(1386, y, region, 23, INK, 1)
        p.rect(1277, y + 32, 109, 16, RULE, 0, 0.5)
        p.rect(1277, y + 32, 109 * val / 6.24, 16, T if i < 2 else B)
        p.end(1497, y + 49, f"{val:.2f}%", 24, T if i < 2 else B, 1)
    p.line(1274, 687, 1496, 687)
    p.icon(1387, 748, "smart-meter", B, 80)
    p.mid(1387, 829, "Irish meter test", 23, B, 1)


def peaks(p):
    p.art(178, 202, "peaks", 0.91)
    p.label(178, 253, "China TIMES", B)
    p.mid(178, 301, "10.3–10.4 Gt CO₂ peak", 24, INK, 1)
    p.line(326, 143, 400, 143, B, 3, True)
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
    p.path("M733 390V423H388V467", T, 3, True)
    p.path("M733 423H1168V467", B, 3, True)
    p.frame(42, 475, 721, 404, T)
    p.label(402, 531, "2030 pollutant emissions  ·  P25 vs P30", T, 651)
    for i, (lab, num) in enumerate([("SO₂", 21), ("NOₓ", 12), ("PM₁₀", 15), ("PM₂.₅", 14)]):
        y = 603 + i * 71
        p.txt(89, y + 9, lab, 26, INK, 1)
        p.bar(209, y, 389, num / 25, f"−{num}%", T, 24)
    p.frame(815, 475, 700, 404, B)
    p.label(1166, 531, "Renewable shares in 2050", B, 650)
    for x, k, s, v in [(995, "wind", "Electricity", 90), (1336, "grid", "Total energy", 60)]:
        p.art(x, 689, k, 0.59)
        p.mid(x, 740, s, 25, INK, 1)
        p.mid(x, 797, f"≈{v}%", 33, B, 1)
        p.pixels(x - 109, 825, 10, 10, 22, B, v // 10)


def monte(p):
    p.node(245, 91, 410, "China TIMES–MCA", "3,000 Monte Carlo simulations", B)
    for x, label, c in [(820, "Technology assumptions", T), (1312, "Cumulative CO₂ budgets", O)]:
        p.node(x, 91, 430, label, "Sampled across scenarios", c)
    p.path("M245 134V181H1312V134M820 134V181", SUB, 2.5)
    p.line(245, 181, 245, 222, B, 3, True)
    p.rule(45, 266, 605, "Peak year  ·  1,000 cases per group")
    p.rule(704, 266, 807, "2050 power-sector CO₂ range  ·  Gt")
    for i, (year, l, u, c) in enumerate([(2020, -1.3, 0.1, B), (2025, -1.6, 0.2, T), (2030, -1.6, -0.5, O)]):
        y = 335 + i * 83
        if i == 1:
            p.rect(38, y - 39, 1478, 78, c, 4, 0.07)
        p.txt(51, y + 8, f"PEAK{year % 100}", 24, c, 1)
        for j in range(10):
            p.rect(205 + 40 * j, y - 13, 32, 26, c, 2, 0.83)
        p.line(626, y, 688, y, c, 3, True)
        p.range(730, y, 548, l + 1.8, u + 1.8, 2.2, c)
        p.txt(1305, y + 9, f"{l:g} to {u:g}".replace("-", "−"), 24, c, 1)
    p.line(730 + 548 * 1.8 / 2.2, 297, 730 + 548 * 1.8 / 2.2, 539, SUB, 2, False, True)
    for t in [-1.5, -1, -0.5, 0]:
        x = 730 + 548 * (1.8 + t) / 2.2
        p.mid(x, 569, f"{t:g}".replace("-", "−"), 21, SUB)
    p.path("M38 418H23V622H84", T, 3, True)
    p.txt(102, 632, "PEAK25  ·  2050 technology choices", 27, T, 1)
    p.line(590, 621, 1510, 621, T, 2)
    for j, (lab, val, icon, c) in enumerate(
        [
            ("Electrification", "45–62%", "grid", B),
            ("Primary renewables", "47–78%", "wind", T),
            ("Wind and solar", "5.2–7.9 TW", "solar", B),
            ("Storage use", "1.5–2.7 PWh", "battery", G),
            ("CO₂ removals", "64–1,649 Mt", "sink", O),
        ]
    ):
        x = 181 + j * 298
        p.art(x, 773, icon, 0.52)
        p.mid(x, 824, lab, 23, INK, 1)
        p.mid(x, 877, val, 31, c, 1)
        if j:
            p.line(x - 149, 664, x - 149, 880)


def sectors(p):
    p.art(165, 226, "wind", 0.8)
    p.art(447, 226, "solar", 0.87)
    p.label(310, 289, "Wind and solar", T)
    for i, (year, v) in enumerate([(2030, 35), (2050, 60), (2060, 65)]):
        x = 130 + i * 179
        p.ring(x, 406, 58, v / 100, T, f"≤{v}%")
        p.mid(x, 514, year, 23, INK, 1)
    p.mid(309, 568, "Share of electricity generation", 23, SUB)
    p.line(311, 587, 311, 646, T, 3, True)
    p.node(312, 699, 495, "Seven-model synthesis", "Grid flexibility and electrification", B)
    p.path("M564 699H611V145H672", B, 3, True)
    p.mid(310, 807, "Total end-use electrification", 24, B, 1)
    p.mid(310, 860, "35%   →   55%   →   65%", 30, INK, 1)
    for i, (lab, k, vs, c) in enumerate(
        [
            ("Buildings", "city", [50, 75, 80], B),
            ("Industry", "steel", [30, 50, 65], O),
            ("Passenger", "car", [15, 55, 60], T),
            ("Freight", "pallet", [5, 25, 35], G),
        ]
    ):
        y = 143 + i * 209
        if i:
            p.line(611, y, 672, y, c, 3, True)
        if i == 3:
            p.line(611, 699, 611, y, G, 3)
        if k == "pallet":
            p.icon(789, y - 12, k, c, 114)
            p.line(697, y + 51, 881, y + 51, SUB, 2)
        else:
            p.art(787, y + 39, k, 0.57)
        p.mid(787, y + 93, lab, 24, c, 1)
        pts = []
        for j, v in enumerate(vs):
            x = [969, 1299, 1464][j]
            z = y + 64 - v * 1.19
            if not i:
                p.mid(x, 49, [2030, 2050, 2060][j], 24, INK, 1)
            p.line(x, y - 51, x, y + 64, RULE, 1.5, False, True)
            pts.append((x, z))
        p.line(933, y + 64, 1503, y + 64, RULE, 1.4)
        profile = "M" + "L".join(f"{x} {z}" for x, z in pts)
        p.path(profile + f"V{y + 64}H969Z", c, 0, fill=c, op=0.1)
        p.path(profile, c, 4)
        for (x, z), v in zip(pts, vs):
            p.dot(x, z, c, 7, True)
            p.mid(x, z - 19, f"{v}%", 24, c, 1)
        if i < 3:
            p.line(908, y + 108, 1513, y + 108)


def thesis(p):
    p.node(251, 107, 419, "Carbon budget", "Peak timing and technology", G)
    p.line(467, 106, 554, 106, G, 3, True)
    p.node(777, 107, 426, "Subannual energy model", "Scenarios and Monte Carlo", B)
    p.line(999, 106, 1084, 106, B, 3, True)
    p.node(1305, 107, 416, "Energy supply investment", "CNY 50–69 trillion  ·  2020–60", B)
    p.path("M780 155V198H217V248M780 198H1341V248", B, 3, True)
    for x in [217, 594, 966]:
        p.line(x, 198, x, 248, B, 3, True)
    for i, (lab, k, c) in enumerate(
        [
            ("Power  ·  2060", "wind", B),
            ("Land and food", "farm", T),
            ("Water  ·  2060", "water", G),
            ("Air quality  ·  2050", "city", O),
        ]
    ):
        x = 216 + 376 * i
        p.art(x, 448, k, 0.82)
        p.label(x, 508, lab, c, 365)
        if i:
            p.line(x - 188, 283, x - 188, 878)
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
