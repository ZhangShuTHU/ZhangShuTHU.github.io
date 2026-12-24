"""Original pen-and-wash illustrations for the research plates.

Units are local to each drawing. The hatch marks and translucent pigments
are illustrative. Axes, statistical marks and labels stay in research_atlas.
"""

from math import cos, pi, sin
from random import Random

INK, SUB, T, B, O, G, RULE, BG, WASH = range(9)


class Engraving:
    def supplies(self):
        self.pen = Random(self.key)
        for i, c in enumerate(self.c):
            self.add(
                f'<defs><pattern id="etch{i}" height="9" width="13" patternUnits="userSpaceOnUse" patternTransform="rotate(-28)"><path d="M1 0l.3 9M6 0l-.4 9" stroke="{c}" stroke-width="1.1" fill="none"/></pattern><radialGradient id="wash{i}"><stop stop-color="{c}" stop-opacity=".54"/><stop offset=".75" stop-color="{c}" stop-opacity=".28"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient></defs>'
            )

    def g(self, x, y, s=1, a=0):
        self.add(f'<g transform="translate({x:g} {y:g}) rotate({a:g}) scale({s:g})">')

    def done(self):
        self.add("</g>")

    def wash(self, x, y, rx, ry, c=T, op=0.55, a=0):
        # Broad transparent underpainting with an irregular wet edge.
        self.g(x, y, 1, a)
        self.add(f'<ellipse rx="{rx}" ry="{ry}" fill="url(#wash{c})" opacity="{op}"/>')
        for j in range(2):
            pts = []
            for k in range(45):
                t = k * 2 * pi / 45
                h = 0.79 + 0.08 * sin(t * 3 + j) + self.pen.uniform(-0.065, 0.065)
                pts.append(f"{rx * h * cos(t):.1f} {ry * h * sin(t):.1f}")
            self.path("M" + "L".join(pts) + "Z", c, 0.7, fill=c, op=op * 0.115)
        self.done()

    def etch(self, d, c=INK, k=0.43):
        self.add(f'<path d="{d}" fill="url(#etch{c})" opacity="{k}"/>')

    def brush(self, d, c=INK, w=2.4, fill=None, hatch=None):
        # A second light tracing gives edges the character of a proof print.
        self.path(d, c, w, fill=fill)
        self.g(self.pen.uniform(-1.6, 1.6), self.pen.uniform(-1.5, 1.5), 1, self.pen.uniform(-0.42, 0.42))
        self.path(d, c, 1.05, op=0.43)
        self.done()
        if hatch is not None:
            self.etch(d, hatch)

    def scratch(self, x, y, w, c=INK):
        self.path(
            f"M{x - 6:.1f} {y + 2:.1f}q{w * 0.55:.1f} -5 {w + 11:.1f} -1q{-w * 0.5:.1f} 1 {-w - 11:.1f} 1",
            c,
            1.5,
            fill=c,
            op=0.88,
        )
        self.path(f"M{x + 9:.1f} {y + 5:.1f}q{w * 0.5:.1f} -4 {w - 9:.1f} -2", c, 1.25, op=0.43)

    def sun(self, x, y, r=56, c=O):
        self.wash(x, y, r * 1.85, r * 1.85, c, 0.6)
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{self.c[c]}" opacity=".71"/>')
        for j in range(30):
            a = j * pi / 15
            d = r + 9
            u = d + self.pen.uniform(4, 18)
            self.line(x + d * cos(a), y + d * sin(a), x + u * cos(a), y + u * sin(a), c, 1.4)

    def hills(self, x, y, w, h, c=T):
        self.g(x, y)
        for j in range(3):
            amp = h * (1 - 0.25 * j)
            pts = [
                (
                    i * w / 72,
                    -amp
                    * (
                        0.67
                        + 0.14 * cos(i * 0.35 + j)
                        + 0.17 * sin(i * 0.18 - j)
                        + self.pen.uniform(-0.067, 0.067)
                    )
                    * sin(i * pi / 72) ** 0.52,
                )
                for i in range(73)
            ]
            d = "M" + "L".join(f"{u:.1f} {v:.1f}" for u, v in pts) + "Z"
            self.path(d, c, 1.2, fill=BG)
            self.path(d, c, 0.8, fill=c, op=0.085 * (j + 1))
            for u, v in pts[2:-2:2]:
                self.path(
                    f"M{u:.1f} {v:.1f}l{v * 0.22:.1f} {-v * self.pen.uniform(0.24, 0.94):.1f}",
                    c,
                    1.3,
                    op=0.44,
                )
        self.done()

    def trees(self, x, y, w, h, count=8, c=T):
        for j in range(count):
            u = x + (j + 0.5) * w / count
            z = h * self.pen.uniform(0.45, 1.05)
            self.line(u, y, u + 1, y - z, INK, 1.7)
            for i in range(2, 13):
                r = z * i * 0.014
                v = y - z + z * i * 0.066
                self.path(
                    f"M{u - r:.1f} {v + r * 0.51:.1f}l{r:.1f} {-r * 0.9:.1f} {r * 0.92:.1f} {r * self.pen.uniform(0.6, 1.2):.1f}l{-r:.1f} {-r * 0.39:.1f}Z",
                    c,
                    1.2,
                    fill=c,
                    op=0.78,
                )

    def turbine(self, x, y, h, c=T, a=0):
        self.g(x, y, h / 250)
        self.brush("M-7 0L-2 -157H3L6 0Z", INK, 2, BG, c)
        self.path("M-7 0L-2 -157L0 0Z", c, 1, fill=c)
        for j in range(3):
            self.g(0, -157, 1, a + j * 120)
            self.brush("M0 -6C-15 -27 -8 -57 2 -95Q7 -30 3 -8Z", INK, 2, BG)
            self.path("M0 -9Q-12 -29 1 -90L-2 -30Z", c, 2, fill=c)
            self.done()
        self.dot(0, -157, c, 7, True)
        self.done()

    def grid(self, x, y, h, c=B):
        self.g(x, y, h / 280)
        self.brush("M-73 0L-27 -164L-18 -240L0 -280L20 -240L29 -164L71 0M-55 -57H54M-42 -105H43", INK, 3)
        for i, (a, b) in enumerate([(68, 52), (52, 39), (39, 28), (28, 23), (23, 17)]):
            z = -45 * i
            self.path(f"M{-a} {z}L{b} {z - 45}H{-b}L{a} {z}", c, 2.3)
        for j in [0, 1]:
            z = -229 + 56 * j
            self.brush(f"M-105 {z}L0 {z - 18}L105 {z}Z", INK, 2, BG, c)
            for i in [-1, 1]:
                for k in range(6):
                    self.line(i * 97 - 5, z + 3 + 4 * k, i * 97 + 5, z + 3 + 4 * k, c, 2)
        self.done()

    def works(self, x, y, s=1, c=B):
        # Cooling tower, flue stacks and a pen-drawn turbine hall.
        self.g(x, y, s)
        self.wash(-32, -103, 229, 107, c, 0.6, -16)
        for j in [0, 1]:
            self.g(66 + j * 51, 0, 1 - 0.18 * j)
            for k in range(6):
                self.path(
                    f"M{3 * k - 6} -216q-6 {-29 - k} {26 + 3 * k} {-37 - k}t69 -32", SUB, 12 - k, op=0.08
                )
            self.brush("M-14 -3L-6 -215H7L14 -3Z", INK, 2.5, BG)
            for i in range(4):
                self.path(f"M-7 {-208 + i * 23}h15v11h-15Z", O, 1.5, fill=O, op=0.84)
            self.path("M3 -211L7 -211L14 -9H3Z", INK, 1, fill=INK, op=0.5)
            self.done()
        self.brush("M-37 -4V-87L3 -109V-84L47 -105V-80L97 -101V-75L150 -96L151 -4Z", INK, 2.7, BG, c)
        self.path("M-36 -45H150V-5H-36Z", c, 2, fill=c, op=0.54)
        for j in range(11):
            self.path(f"M{-26 + j * 16} -65h9v14h-9Z", INK, 1.4, fill=O if j % 3 else BG)
        for x0, t in [(-112, 0.83), (-55, 1.07)]:
            self.g(x0, 0, t)
            self.brush("M-58 -7Q-21 -105 -47 -162H44Q21 -96 58 -7Z", INK, 2.5, BG)
            self.path("M1 -160H42Q21 -96 56 -9H-3Z", c, 0, fill=c, op=0.36)
            for i in range(-9, 10):
                self.path(f"M{4.9 * i} -159Q{2.5 * i} -98 {6.2 * i} -9", c, 1.2 if i < 4 else 2)
            self.brush("M-48 -163Q1 -171 46 -163Q0 -154 -48 -163Z", INK, 2, BG)
            self.path("M-55 -16H53M-56 -11H54", INK, 2)
            self.done()
        self.scratch(-183, 0, 362)
        self.done()

    def car(self, x, y, s=1, c=B):
        self.g(x, y, s)
        self.wash(0, -19, 190, 35, c, 0.63)
        self.brush(
            "M-157 -39L-152 -72L-126 -77Q-79 -123 4 -111Q43 -110 96 -77Q140 -71 153 -55L158 -29Q143 -22 120 -21H-144Z",
            INK,
            3,
            BG,
        )
        self.path("M-149 -66L112 -63L148 -53L151 -31H-152Z", c, 1, fill=c, op=0.43)
        self.brush("M-111 -77Q-75 -106 -26 -103L-29 -76ZM-16 -103Q28 -107 79 -75L-16 -76Z", INK, 2, BG, c)
        self.path("M-24 -68V-31H55L64 -69M-150 -58L149 -49M-10 -61h19M-81 -61h18", INK, 2)
        self.path("M122 -62L149 -55L146 -48L119 -52Z", O, 2, fill=O)
        self.path("M-150 -71L-122 -66L-124 -58L-152 -60Z", O, 2, fill=O)
        for u in [-99, 94]:
            self.dot(u, -25, INK, 27)
            self.dot(u, -25, INK, 18, True)
            self.dot(u, -25, c, 6)
            for k in range(6):
                self.line(u, -25, u + 16 * cos(k * pi / 3), -25 + 16 * sin(k * pi / 3), c, 2)
        self.scratch(-175, 4, 354)
        self.done()

    def town(self, x, y, w, h, c=B):
        self.g(x, y)
        for j in range(17):
            u = w * j / 17
            z = h * (0.17 + 0.83 * self.pen.random()) * (0.45 + 0.55 * sin(pi * j / 17))
            d = w / 17
            self.brush(f"M{u} 0V{-z}h{d}V0Z", INK, 1.8, BG, c if j % 3 == 0 else None)
            if j % 2:
                self.path(f"M{u} 0V{-z}h{d * 0.4}V0Z", c, 1, fill=c, op=0.48)
            for k in range(1, int(z / 13)):
                self.path(
                    f"M{u + d * 0.22:.1f} {-13 * k}h{d * 0.19:.1f}m{d * 0.16:.1f} 0h{d * 0.17:.1f}",
                    c if k % 4 else O,
                    3,
                    op=0.8,
                )
        self.scratch(0, 1, w)
        self.done()

    def wheat(self, x, y, s=1, c=O, a=0):
        self.g(x, y, s, a)
        self.path("M0 0Q12 -89 -3 -171", INK, 2.3)
        for i in range(8):
            for j in [-1, 1]:
                self.g(4 - i * 0.61, -75 - i * 11, 1, j * (52 - 3 * i))
                self.brush("M0 0Q-11 -10 0 -25Q10 -16 0 0Z", INK, 1.45, c)
                self.line(0, -5, 0, -39, c, 1.5)
                self.done()
        for d in ["M4 -30Q-29 -98 -51 -98Q-14 -39 4 -30", "M5 -11Q31 -66 53 -73Q26 -18 5 -11"]:
            self.brush(d, T, 2, BG, T)
        self.done()
