"""Render the publication SVGs and motion pictures from the same vector artwork.

Python 3.13 with skia-python 144, numpy, av, Pillow, Segoe UI and Georgia.
Run with --plates and/or --films (optional paper keys). For films, retain the
existing narration and VTT tracks. FFmpeg remuxes audio without re-encoding.
"""

import argparse
import itertools
import json
import re
import subprocess
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
from html import escape
from math import atan2, cos, exp, hypot, pi, sin
from pathlib import Path

import av
import numpy as np
import skia as sk
from PIL import Image
from research_stories import stories

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "assets/media/publications"
FIG = ROOT / "assets/img/research-abstracts"
NOTES = json.loads((ROOT / "_data/publication_science_notes.json").read_text("utf8"))
SOURCE = ROOT / "_data/publication_media.json"
INFO = json.loads(SOURCE.read_text("utf8"))
FPS = 24
W, H = 1280, 720
R = sk.Rect.MakeXYWH
TAU = pi * 2
# Surfaces and edges for the physical models, in light from the upper left.
white, mist, ice, slate, deep = 0xFFF2FBEF, 0xFFC1DFDD, 0xFF87B9C8, 0xFF386484, 0xFF153550
sea, teal, jade, mint = 0xFF14556A, 0xFF198584, 0xFF33B9A8, 0xFF85E4BD
gold, peach, fire, red = 0xFFFFD37B, 0xFFFFAD65, 0xFFEF714E, 0xFFA94239
blue, sky, grape = 0xFF2267A7, 0xFF6CD4FE, 0xFF8D94EA


def theme(dark):
    global ink, quiet, paper, rule, accent, second, third, shade
    if dark:
        ink, quiet, paper, rule = 0xFFEFF8F7, 0xFFB1C9D6, 0xFF0D2037, 0xFF35516B
        accent, second, third, shade = mint, gold, sky, 0xFF183852
    else:
        ink, quiet, paper, rule = 0xFF112F46, 0xFF38556A, 0xFFFAFCFB, 0xFFCBDDDF
        accent, second, third, shade = 0xFF00695F, 0xFFB44920, 0xFF205C9C, 0xFFE7F1F2


def clamp(x):
    return min(1.0, max(0.0, x))


def ease(x):
    u = clamp(x)
    return u * u * (3 - 2 * u)


def blend(a, b, t):
    return 0xFF000000 | sum(round((a >> i & 255) * (1 - t) + (b >> i & 255) * t) << i for i in (0, 8, 16))


def alpha(color, opacity):
    return (int(clamp(opacity) * 255) << 24) | (color & 0xFFFFFF)


@lru_cache(2048)
def paint(col, w=0):
    p = sk.Paint(AntiAlias=True, Color=col)
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeJoin(sk.Paint.kRound_Join)
        p.setStrokeCap(sk.Paint.kRound_Cap)
    return p


def box(x, y, w, h, col, r=0, stroke=0):
    if r:
        c.drawRoundRect(R(x, y, w, h), r, r, paint(col, stroke))
    else:
        c.drawRect(R(x, y, w, h), paint(col, stroke))


def circ(x, y, r, col, w=0):
    c.drawCircle(x, y, r, paint(col, w))


def oval(x, y, w, h, col):
    c.drawOval(R(x - w, y - h, 2 * w, 2 * h), paint(col))


def line(x, y, a, b, col, w=2):
    c.drawLine(x, y, a, b, paint(col, w))


def path(pts, col, w=0):
    q = sk.Path()
    q.moveTo(*pts[0])
    for pt in pts[1:]:
        q.lineTo(*pt)
    if not w:
        q.close()
    c.drawPath(q, paint(col, w))


def shift(x, y, s=1):
    c.save()
    c.translate(x, y)
    c.scale(s, s)


@lru_cache(None)
def font(n, style):
    face = sk.Typeface(
        "Georgia" if style == 2 else "Segoe UI", sk.FontStyle.Bold() if style == 1 else sk.FontStyle.Normal()
    )
    f = sk.Font(face, n)
    f.setSubpixel(True)
    f.setHinting(sk.FontHinting.kNone)
    return f


def txt(x, y, msg, n, col, style=0, align=0, limit=1600):
    f = font(n, style)
    width = f.measureText(msg)
    if width > limit:
        n = int(n * limit / width)
        f = font(n, style)
        width = f.measureText(msg)
    c.drawString(msg, x - width * align, y, f, paint(col))


def headline(x, y, msg, limit, size, col, step=None):
    rows = [""]
    for word in msg.split():
        test = (rows[-1] + " " + word).strip()
        if font(size, 2).measureText(test) > limit:
            rows.append(word)
        else:
            rows[-1] = test
    for i, row in enumerate(rows):
        txt(x, y + i * (step or size * 1.12), row, size, col, 2)
    return len(rows)


def flow(pts, t, col, w=4, speed=65, arrow=True, moving=True):
    lengths = [hypot(u - x, v - y) for (x, y), (u, v) in itertools.pairwise(pts)]
    path(pts, col, w)
    if arrow:
        x, y = pts[-1]
        dx, dy = pts[-2]
        shift(x, y)
        c.rotate(atan2(y - dy, x - dx) * 180 / pi)
        path([(-14, -8), (3, 0), (-14, 8)], col)
        c.restore()
    if moving:
        for j in range(max(1, int(sum(lengths) / 110))):
            d = (t * speed + j * 110) % sum(lengths)
            for (x, y), (a, b), l in zip(pts, pts[1:], lengths):
                if d <= l:
                    X, Y = x + (a - x) * d / l, y + (b - y) * d / l
                    circ(X, Y, w + 5, alpha(col, 0.21))
                    circ(X, Y, w + 1, col)
                    circ(X, Y, w * 0.65, white)
                    break
                d -= l


def block(x, y, w, h, d, front=ice, side=slate, roof=white):
    # Oblique projection. y is the front baseline.
    box(x, y - h, w, h, front)
    path([(x + w, y), (x + w + d, y - d * 0.56), (x + w + d, y - h - d * 0.56), (x + w, y - h)], side)
    path([(x, y - h), (x + w, y - h), (x + w + d, y - h - d * 0.56), (x + d, y - h - d * 0.56)], roof)


def pine(x, y, s):
    line(x, y, x, y - 14 * s, sea, 4 * s)
    for i in range(2):
        a = y - (8 + 14 * i) * s
        path([(x - 14 * s, a), (x, a - 35 * s), (x + 14 * s, a)], jade if i else teal)
        path([(x, a), (x, a - 35 * s), (x + 14 * s, a)], teal if i else sea)


def rotor(x, y, s, t):
    shift(x, y, s)
    path([(-7, 0), (7, 0), (3, -140), (-3, -140)], mist if ink == 0xFF112F46 else white)
    path([(2, 0), (7, 0), (3, -140), (0, -140)], ice)
    oval(0, 0, 8, 2, slate)
    shift(0, -136)
    c.rotate(t * 49 + 21 + x)
    for j in range(3):
        path(
            [(-3, -4), (-8, -24), (-2, -77), (1, -83), (4, -28), (2, -5)],
            slate if ink == 0xFF112F46 else white,
        )
        path([(-8, -24), (-2, -77), (-3, -22), (0, -5)], ice)
        c.rotate(120)
    circ(0, 0, 10, slate)
    circ(-2, -2, 7, white)
    circ(-2, -2, 4, fire)
    c.restore()
    c.restore()


def pv(x, y, s, t):
    shift(x, y, s)
    for a in (-50, 50):
        line(a, -12, a, -75, slate, 7)
        line(a - 10, -12, a + 10, -12, ice, 6)
    block(-95, -34, 163, 7, 35, ice, slate, white)
    path([(-95, -41), (68, -41), (102, -102), (-61, -102)], blue)
    for j in range(4):
        yy = -41 - j * 61 / 3
        line(-95 + j * 34 / 3, yy, 68 + j * 34 / 3, yy, ice, 1.6)
    for j in range(8):
        xx = -95 + j * 163 / 7
        line(xx, -41, xx + 34, -102, ice, 1.6)
    z = ((t / 4) % 1) * 144 - 95
    path([(z, -41), (z + 18, -41), (z + 52, -102), (z + 34, -102)], alpha(white, 0.22))
    c.restore()


def house(x, y, s, t):
    shift(x, y, s)
    for j, (a, h) in enumerate([(-104, 85), (-39, 169), (29, 120)]):
        block(a, y=0, w=52, h=h, d=22, front=[slate, ice, sea][j], side=deep)
        block(a + 9, -h - 3, 23, 11, 10, slate, deep, ice)
        for k in range(3):
            for i in range(int((h - 8) / 18)):
                v = sin(k * 131 + i * 17 + j * 5 + t * 0.82)
                box(a + 7 + k * 14, -h + 9 + 18 * i, 7, 10, gold if v > 0.25 else (slate if j == 1 else ice))
        line(a + 53, -h, a + 53, -3, sky, 1)
    line(-24, -182, -24, -207, ice, 2)
    circ(-24, -208, 3, fire)
    c.restore()


def chimney(x, y, h, t):
    for i in range(5):
        p = (t * 0.27 + i / 5) % 1
        circ(x + 44 * p * p, y - h - 48 * p, 6 + 16 * p, alpha(mist, 0.58 * (1 - p)))
    path([(x - 11, y), (x + 11, y), (x + 7, y - h), (x - 7, y - h)], mist)
    for a in (5, 25, 45):
        box(x - 8, y - h + a, 16, 10, fire)
    line(x - 8, y - h, x + 8, y - h, deep, 4)


def factory(kind, t):
    if kind == "coal":
        chimney(68, -34, 139, t)
        chimney(96, -48, 101, t + 1)
        for x, y, s in [(-76, -21, 0.75), (-31, -6, 1)]:
            shift(x, y, s)
            for i in range(7):
                p = (t * 0.31 + i / 7) % 1
                oval(p * p * 54, -134 - 52 * p, 23 + 16 * p, 11 + 10 * p, alpha(mist, 0.48 * (1 - p)))
            pts = [(34 + 16 * ((i - 4) / 5) ** 2, -128 + i * 14) for i in range(10)]
            path(pts + [(-x, y) for x, y in reversed(pts)], ice)
            path([(-x, y) for x, y in pts] + [(0, -2), (0, -128)], mist)
            for a in (0.38, -0.38):
                path([(x * a, y) for x, y in pts], white, 2)
            oval(0, -128, 45, 7, white)
            oval(0, -128, 39, 4, slate)
            box(-51, -10, 102, 12, slate)
            c.restore()
        block(14, 0, 80, 60, 30, teal, sea, mint)
        for i in range(5):
            box(20 + 14 * i, -46, 8, 17, gold)
    elif kind == "chem":
        for j, x in enumerate([-90, -46, 8, 64]):
            h = [89, 154, 117, 65][j]
            box(x, -h, 37, h, ice, 14)
            box(x + 5, -h + 5, 12, h - 12, mist, 6)
            for i in range(h // 37):
                box(x - 2, -26 - i * 35, 41, 6, teal)
            path([(x + 18, -h), (x + 18, -h - 18), (x + 55, -h - 18), (x + 55, -20)], peach, 5)
        flow([(-111, -4), (-110, -39), (117, -39), (117, -8)], t, gold, 4, 50, False)
    else:
        chimney(-84, -46, 116, t)
        chimney(-50, -38, 98, t + 0.3)
        block(-109, -4, 177, 66, 40, slate, sea, ice)
        for x in [-102, -58, -14, 30]:
            path([(x, -68), (x + 41, -91), (x + 41, -68)], mist)
            box(x, -55, 34, 13, gold)
        if kind == "steel":
            path([(8, -8), (9, -64), (-7, -96), (6, -158), (42, -158), (56, -96), (40, -64), (40, -8)], teal)
            for i in range(5):
                box(-4, -140 + i * 20, 56, 6, ice)
            path([(23, -158), (23, -178), (72, -178), (72, -73)], peach, 10)
            box(4, -29, 40, 24, red)
            box(9, -25, 30, 17, blend(gold, fire, 0.5 + 0.4 * sin(3 * t)))
            for i in range(8):
                v = (t + i / 8) % 1
                circ(38 + 65 * v, -13 - 80 * v * (1 - v) + 4 * sin(i * 9), 2, gold)
        else:
            line(-83, -15, 90, -53, deep, 43)
            line(-83, -18, 90, -56, peach, 33)
            for j in range(4):
                x = -50 + 37 * j
                line(x, -5 - (x + 50) * 0.22, x - 7, -42 - (x + 50) * 0.22, slate, 9)
            circ(90, -54, 22, ice)
            circ(90, -54, 16, red)
            circ(90, -54, 12, gold)
            line(90, -54, 90 + 13 * cos(t), -54 + 13 * sin(t), fire, 4)


def auto(x, y, s, t, color):
    shift(x, y, s)
    path(
        [
            (-107, -13),
            (-102, -49),
            (-80, -55),
            (-49, -85),
            (21, -85),
            (64, -53),
            (97, -45),
            (111, -23),
            (107, -11),
            (-93, -11),
        ],
        color,
    )
    path([(-75, -53), (-44, -79), (18, -79), (54, -53)], deep)
    line(-19, -79, -19, -51, color, 5)
    line(-45, -74, -65, -56, ice, 3)
    line(21, -74, 43, -57, ice, 3)
    line(-102, -20, 103, -20, slate, 6)
    line(-7, -46, 4, -46, sea, 3)
    line(-101, -44, -89, -44, fire, 6)
    line(87, -40, 102, -37, white, 6)
    for a in (-67, 68):
        circ(a, -18, 20, deep)
        circ(a, -18, 13, mist)
        circ(a, -18, 7, slate)
        for j in range(3):
            theta = t * 5 + j * TAU / 3
            line(a, -18, a + 10 * cos(theta), -18 + 10 * sin(theta), deep, 2)
    c.restore()


def battery(x, y, s, p):
    shift(x, y, s)
    block(-89, -2, 159, 117, 28, mist, slate, white)
    block(-28, -126, 43, 13, 16, slate, deep, ice)
    box(-78, -101, 137, 78, deep, 6)
    for i in range(6):
        box(-71 + i * 21, -93, 16, 62, blend(slate, mint, clamp(6 * p - i)), 3)
    path([(1, -93), (-26, -55), (-11, -55), (-16, -32), (12, -69), (-3, -69)], white)
    c.restore()


def object_model(kind, t):
    if kind == "wind":
        rotor(78, -18, 0.70, t + 0.1)
        rotor(-90, -7, 0.50, t + 0.3)
        rotor(-14, 3, 1, t)
    elif kind == "solar":
        pv(27, -80, 0.9, t + 0.8)
        pv(-27, 5, 1, t)
    elif kind == "city":
        house(0, 0, 1, t)
    elif kind in ("steel", "coal", "chem", "kiln"):
        factory(kind, t)
    elif kind == "grid":
        for offset in [-13, 12]:
            pts = [(x, offset - 128 - 18 * (x / 128) ** 2) for x in range(-138, 139, 12)]
            path(pts, slate, 3)
            x = t * 74 % 264 - 132
            circ(x, offset - 128 - 18 * (x / 128) ** 2, 6, gold)
        for a in [-1, 1]:
            path([(a * 55, 0), (a * 23, -92), (a * 10, -181), (0, -206)], ice, 7)
            for i in range(4):
                line(a * (50 - 10 * i), -i * 44, -a * (40 - 10 * i), -44 - i * 44, slate, 4)
        for h, w in [(130, 95), (160, 68)]:
            path([(-w, -h), (0, -h - 21), (w, -h), (-w, -h)], mist, 4)
            for m in (-1, 1):
                line(m * w, -h, m * w, -h + 14, peach, 6)
    elif kind in ("car", "fleet"):
        if kind == "fleet":
            for j in range(3):
                auto(-62 + 60 * j, -99 + 19 * j, 0.69, 0, [ice, mint, peach][j])
        else:
            block(-107, -37, 38, 108, 15, teal, sea, mint)
            box(-101, -130, 26, 29, deep, 2)
            box(-97, -125, 18, 7, mint)
            path([(-55, -115), (-37, -115), (-37, -49)], gold, 5)
        auto(12, 0, 0.96, 0, white)
    elif kind == "battery":
        battery(0, 0, 1, 0.54 + 0.45 * sin(1.5 * t))
    elif kind == "farm":
        for i in range(8):
            x = -134 + i * 27
            path([(x, 0), (x + 20, 0), (x + 71, -56), (x + 51, -56)], jade if i % 2 else teal)
        for i in range(5):
            shift(-72 + i * 38, -10 - (i % 2) * 18, 0.7 + 0.25 * (i % 2))
            c.rotate(sin(t * 2 + i * 0.36) * 6)
            line(0, 0, 0, -131, gold, 4)
            for j in range(5):
                y = -70 - j * 13
                for a in (-1, 1):
                    path(
                        [(0, y), (a * 13, y - 10), (a * 16, y - 25), (a * 4, y - 16)],
                        peach if a == 1 else gold,
                    )
            for a in [-1, 1]:
                path([(0, -14), (a * 31, -40), (a * 43, -69), (a * 10, -43)], mint if a == 1 else jade)
            c.restore()
    elif kind == "water":
        for x in (-85, 92):
            pine(x, -19, 1.58)
        for i in range(5):
            pts = [(x, -47 + 11 * i + 4 * sin(x / 20 + t * 2 + i)) for x in range(-115, 117, 5)]
            path(pts + [(115, 4), (-115, 4)], (teal, blue, sea, slate, deep)[i])
            path(pts, sky, 2)
        y = -95 + 6 * sin(t * 1.4)
        circ(0, y, 42, blue)
        path([(-36, y - 21), (0, y - 103), (36, y - 21)], blue)
        path([(-36, y - 21), (0, y - 103), (-14, y - 12), (-6, y + 27), (-28, y + 14)], sky)
        circ(-19, y - 8, 7, white)
    elif kind == "pipe":
        for h in (-133, -32):
            path([(-117, h), (-67, h), (-25, -82), (114, -82)], sea, 26)
            path([(-117, h - 4), (-67, h - 4), (-25, -86), (114, -86)], ice, 13)
            flow([(-117, h), (-67, h), (-25, -82), (114, -82)], t, gold, 4, 68, False)
        for x in (14, 85):
            box(x, -100, 10, 36, slate, 2)
        line(51, -95, 51, -132, slate, 8)
        oval(51, -135, 27, 9, fire)
        oval(51, -135, 17, 5, red)
        line(51 - 23 * cos(t), -135 - 7 * sin(t), 51 + 23 * cos(t), -135 + 7 * sin(t), peach, 4)
        for x in (-85, 30, 94):
            box(x, -62 if x > 0 else -18, 9, 62 if x > 0 else 18, slate)
    elif kind == "sink":
        for i, col in enumerate((jade, slate, ice, sea, teal)):
            pts = [(x, -110 + 22 * i - 12 * cos(x * 0.034)) for x in range(-118, 119, 4)]
            path(pts + [(118, 5), (-118, 5)], col)
        block(-35, -125, 57, 35, 20, mist, slate, white)
        line(-6, -187, -6, -152, peach, 9)
        path([(-92, -182), (-6, -182), (-6, -35)], deep, 14)
        flow([(-92, -182), (-6, -182), (-6, -35)], t, gold, 4, 58, False)
        oval(-6, -35, 47 + 7 * sin(t), 10, peach)
        for j in range(8):
            circ(-42 + j * 10, -34 + sin(t + j) * 4, 3, gold)
    elif kind == "layers":
        for i, col in enumerate((slate, teal, peach, blue)):
            y = -23 - i * (36 + 6 * sin(t))
            block(-113, y, 155, 8, 75, deep, slate, col)
            if i == 3:
                for j in range(6):
                    line(-113 + j * 31, y - 8, -38 + j * 31, y - 50, sky, 1.6)
                for j in range(4):
                    line(-113 + j * 25, y - 8 - j * 14, 42 + j * 25, y - 8 - j * 14, sky, 1.6)
    elif kind == "metals":
        for j, col in enumerate((ice, gold, mint, peach, white, sky)):
            a = j % 3 * 75 - 80 + (j // 3) * 20
            b = -40 - (j // 3) * 62 - 6 * cos(t + j)
            path(
                [
                    (a - 38, b),
                    (a - 22, b - 39),
                    (a + 14, b - 54),
                    (a + 35, b - 17),
                    (a + 28, b + 22),
                    (a - 13, b + 30),
                ],
                col,
            )
            path([(a - 38, b), (a + 7, b - 11), (a + 28, b + 22), (a - 13, b + 30)], blend(col, slate, 0.43))
            path([(a - 22, b - 39), (a + 7, b - 11), (a + 14, b - 54)], white)
            path([(a + 7, b - 11), (a + 35, b - 17), (a + 28, b + 22)], blend(col, deep, 0.56))
    else:
        trace(kind, t)


ABSTRACT = {"fan", "peaks", "samples", "heat", "load", "density", "quant", "mix"}


def trace(kind, t):
    if kind == "samples":
        for i in range(10):
            for j in range(7):
                z = sin(i * 0.47 + j * 1.7 + t)
                circ(
                    -105 + i * 23,
                    -166 + j * 23,
                    5.8 + 1.8 * z,
                    second if (i * 3) % 7 == j else blend(third, accent, 0.5 + 0.5 * z),
                )
        return
    for y in [-166, -126, -86, -46]:
        line(-115, y, 115, y, rule, 1.5)
    path([(-118, -187), (-118, -10), (120, -10)], quiet, 2)

    def wave(u, j):
        if kind == "heat":
            return 0.09 + 0.9 * exp(-4 * u)
        if kind == "load":
            return 0.2 + 0.41 * exp(-60 * (u - 0.30) ** 2) + 0.74 * exp(-80 * (u - 0.79) ** 2)
        if kind == "peaks":
            m = 0.16 + j * 0.19
            return 0.72 + 0.17 * min(1, u / m) - 0.82 * max(0, (u - m) / (1 - m))
        if kind == "fan":
            return 0.83 - 0.50 * u + (j - 3) * 0.095 * (u**1.4)
        return (0.87 - 0.13 * abs(j - 1)) * exp(-(((u - 0.51 - 0.115 * (j - 1)) / (0.23 + j * 0.024)) ** 2))

    ids = {"fan": range(7), "peaks": [0, 1], "mix": [0, 2, 1]}.get(kind, [1])
    for j in ids:
        col = [third, accent, second][j % 3] if len(ids) > 1 else accent
        pts = [(-114 + 228 * i / 60, -11 - 153 * wave(i / 60, j)) for i in range(61)]
        if kind in ("quant", "density"):
            for i in (9, 17, 23, 28, 33, 38, 46, 52):
                x, y = pts[i]
                line(x, -10, x, y, second, 2)
                circ(x, y, 4, second)
        if kind == "quant":
            return
        if len(ids) == 1:
            path(pts + [(114, -10), (-114, -10)], alpha(col, 0.13))
        path(pts, col, 3 if len(ids) > 3 else 5)
        u = (t * 0.13 + 0.12 * j) % 1
        circ(-114 + 228 * u, -11 - 153 * wave(u, j), 5.5, col)
    if kind == "load":
        for i in range(4):
            avg = sum(wave((i * 15 + k) / 60, 1) for k in range(15)) / 15
            y = -11 - 153 * avg
            line(-114 + 57 * i, y, -60 + 57 * i, y, second, 3)


def island(kind, t):
    if kind in ABSTRACT:
        object_model(kind, t)
        return
    # Faceted outcrop with a distinct cross-section below the surface.
    pts = [(-164, -8), (-61, -57), (93, -53), (163, -10), (62, 36), (-76, 32)]
    for i, col in enumerate((deep, slate, sea)):
        x, y = pts[3 + i]
        a, b = pts[(4 + i) % 6]
        path([(x, y), (a, b), (a, b + 17), (x, y + 17)], col)
    path(pts, teal if kind not in ("sink", "pipe", "metals", "layers") else slate)
    path(
        [pts[0], pts[1], pts[2], pts[4], pts[5]],
        jade if kind not in ("sink", "pipe", "metals", "layers") else ice,
    )
    path([pts[3], pts[4], pts[5], pts[0]], mint, 2)
    oval(3, 0, 119, 15, alpha(deep, 0.24))
    if kind in ("car", "fleet"):
        path([(-142, 0), (-104, -19), (144, -19), (99, 4), (-130, 4)], slate)
    if kind in ("wind", "city", "solar", "coal", "grid", "battery"):
        pine(113, -10, 0.91)
        pine(133, -4, 0.67)
        pine(-122, -6, 0.70)
    object_model(kind, t)


def results(story, t=1, progress=1):
    # Local coordinates 850 × 220. All numeric scales have an explicit zero.
    mode, *rows = story.plot.split("|")
    if mode == "coal":
        circ(157, 110, 85, rule, 24)
        arc = sk.Path()
        arc.addArc(R(72, 25, 170, 170), -90, 360 * 0.0147)
        p = sk.Paint(Color=second, AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=24)
        c.drawPath(arc, p)
        txt(157, 106, "Coal CO₂", 26, ink, 1, 0.5)
        txt(157, 142, "2023", 24, quiet, 0, 0.5)
        txt(358, 99, "1.47%", 75, second, 2)
        txt(359, 147, "of China’s coal-power CO₂", 32, ink, 1)
        txt(359, 190, "Low load raises intensity fastest", 27, quiet)
    elif mode == "cycle":
        for j in range(2):
            y = 55 + 110 * j
            txt(0, y + 11, ["Early", "Later"][j], 31, ink, 1)
            for i in range(2):
                x = 174 + i * 392
                night = i == j
                circ(x, y, 22, third if night else second)
                if night:
                    circ(x + 10, y - 8, 19, paper)
                else:
                    for v in range(8):
                        a = v * pi / 4
                        line(x + 28 * cos(a), y + 28 * sin(a), x + 34 * cos(a), y + 34 * sin(a), second, 3)
                txt(x + 52, y - 11, "Night" if night else "Day", 25, quiet)
                txt(x + 52, y + 34, "Discharge" if i else "Charge", 32, ink, 1)
            flow([(392, y), (485, y)], t, accent, 4)
    elif mode == "pair":
        for i, item in enumerate(rows):
            a, b = item.split("/")
            x = i * 424
            txt(x, 107, a, 66, accent if i == 0 else second, 2, 0, 398)
            txt(x, 167, b, 32, ink, 1, 0, 405)
    else:
        for i, row in enumerate(rows):
            label, value = row.rsplit("/", 1)
            y = 110 + (i - (len(rows) - 1) / 2) * (78 if len(rows) == 3 else 105)
            color = [accent, second, third][i]
            if mode == "links":
                txt(0, y + 10, label, 32, ink, 1, 0, 260)
                flow([(277, y), (347, y)], t, color, 4)
                txt(373, y + 10, value, 31, ink, 0, 0, 469)
                continue
            vals = [float(x) for x in value.split(",")]
            a, b = (0, abs(vals[0])) if len(vals) == 1 else vals[:2]
            f = ease((progress - 0.56 * i / max(1, len(rows) - 1)) / 0.32)

            def at(z):
                return 335 + 322 * z / int(mode)

            if mode == "640":
                out = f"{b:g} / 640"
            elif mode == "40000":
                out = f"{int(b):,} km"
            elif len(vals) > 1:
                out = f"{a:g}–{b:g}%"
            else:
                out = ("≈" if mode == "100" and vals[0] > 0 else "") + value.replace("-", "−") + "%"
            txt(0, y + 10, label, 30, ink, 1, 0, 315)
            line(at(0), y, at(int(mode)), y, rule, 14)
            if f > 0:
                line(at(a), y, at(a + (b - a) * f), y, color, 14)
                if len(vals) > 1:
                    for u in (a, a + (b - a) * f):
                        circ(at(u), y, 10, color)
                    if len(vals) == 3:
                        circ(at(vals[2]), y, 7, paper)
                        circ(at(vals[2]), y, 4, ink)
            txt(848, y + 12, out, 35, blend(paper, color, min(1, f * 2)), 1, 1, 166)
            if len(vals) == 3 and f > 0.6:
                txt(at(vals[2]), y - 21, f"≈{vals[2]:g}%", 24, ink, 1, 0.5)


def diagram(key):
    s = stories[key]
    c.clear(paper)
    txt(60, 83, s.method, 51, ink, 2, 0, 1440)
    line(60, 117, 1500, 117, rule)
    for i, (kind, label, context) in enumerate(s.stages):
        x = 280 + 500 * i
        shift(x, 397, 1.08)
        island(kind, 1.36)
        c.restore()
        txt(x, 516, label, 38, ink, 1, 0.5, 459)
        txt(x, 561, context, 29, quiet, 0, 0.5, 456)
    parallel = key in ("RSER2022", "EFC2022", "ICAE2020")
    for i in range(2):
        x = 530 + 500 * i
        feedback = key in ("EST2026", "NC2026", "NS2024", "CCR2026")
        if parallel:
            txt(
                x,
                344,
                "+" if key == "ICAE2020" and i == 0 else ("→" if key == "ICAE2020" else "·"),
                51,
                accent,
                1,
                0.5,
            )
        else:
            flow([(x - 58, 328), (x + 57, 328)], 0, accent, 5, moving=False)
            if feedback:
                flow([(x + 57, 354), (x - 58, 354)], 0, third, 4, moving=False)
    if key == "NC2027":
        txt(1400, 436, "Output factor →", 21, quiet, 0, 1)
    line(60, 600, 1500, 600, rule)
    txt(
        60,
        657,
        "REVIEW" if key == "CCR2026" else ("ESTIMATE" if key == "NC2027" else "FINDING"),
        23,
        accent,
        1,
    )
    headline(58, 717, s.finding, 510, 42, ink, 48)
    shift(620, 617, 1.03)
    results(s)
    c.restore()
    txt(60, 886, s.basis, 27, quiet, 0, 0, 1440)
    if any(n[0] in ABSTRACT for n in s.stages):
        txt(1495, 154, "Schematic", 21, quiet, 0, 1)


def plate(key, dark):
    global c
    theme(dark)
    buf = sk.DynamicMemoryWStream()
    c = sk.SVGCanvas.Make(sk.Rect.MakeWH(1560, 920), buf)
    diagram(key)
    del c
    svg = bytes(buf.detachAsData()).decode()
    svg = svg[svg.index("<svg") :]
    note = NOTES[key]
    svg = svg.replace(
        'height="920">',
        'height="920" viewBox="0 0 1560 920" role="img" aria-labelledby="title desc">\n'
        f'<title id="title">{escape(note["title"])}</title><desc id="desc">{escape(note["desc"])}</desc>',
        1,
    )
    # Skia exports fixed glyph positions for the installed font. Keep only the
    # baseline and origin for browser fallback fonts on macOS and Linux.
    svg = re.sub(r'([xy])="(-?[.\d]+), [^"]*"', r'\1="\2"', svg)
    svg = re.sub(r"(<text [^>]*>)\s+([^<]+?)\s+</text>", r"\1\2</text>", svg)
    return svg.replace('font-family="Segoe UI"', 'font-family="Segoe UI,Arial,sans-serif"').replace(
        'font-family="Georgia"', 'font-family="Georgia,Times New Roman,serif"'
    )


def preview(key, dark=False):
    global c
    theme(dark)
    surface = sk.Surface(1560, 920)
    c = surface.getCanvas()
    diagram(key)
    return Image.fromarray(surface.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType))


# Chapters are timed against the pause between the two narration takes.
def seconds(v):
    h, m, s = map(float, v.split(":"))
    return h * 3600 + m * 60 + s


def cues(key, track):
    text = (MEDIA / f"{key}.{track}.vtt").read_text("utf8")
    return [(seconds(a), seconds(b)) for a, b in re.findall(r"([\d:.]+) --> ([\d:.]+)", text)]


def cuts(key):
    ch = cues(key, "chapters")
    subs = cues(key, "en")
    times = []
    for j, (start, end) in enumerate(ch):
        split = [a for i, (a, b) in enumerate(subs) if start + 1 < a < end - 1 and a - subs[i - 1][1] > 0.18]
        mid = [13.208, 50.292, 90.5, 127.083][j] if key == "NCC2027" else split[0]
        times.extend([start, mid])
    return times + [ch[-1][1]]


@lru_cache(6)
def backdrop(a, b, colors):
    # Cache static gradients. Sample vertical gradients as scanlines.
    vertical = a[0] == b[0]
    surf = sk.Surface(1 if vertical else W, H)
    surf.getCanvas().drawPaint(sk.Paint(Shader=sk.GradientShader.MakeLinear([a, b], colors)))
    if vertical:
        data = surf.toarray(
            colorType=sk.ColorType.kBGRA_8888_ColorType, alphaType=sk.AlphaType.kPremul_AlphaType
        )
        return sk.Image.fromarray(
            np.repeat(data, W, axis=1),
            colorType=sk.ColorType.kBGRA_8888_ColorType,
            alphaType=sk.AlphaType.kPremul_AlphaType,
        )
    return surf.makeImageSnapshot()


render_pixels = None


def gradient(a, b, colors):
    src = backdrop(a, b, tuple(colors))
    top = a[1] if colors[0] >> 24 == 0 else 0
    bottom = b[1] if colors[-1] >> 24 == 0 else H
    if render_pixels is not None and c.getSaveCount() == 1 and colors[0] >> 24 == 255:
        np.copyto(render_pixels, np.asarray(src))
        return
    c.save()
    c.clipRect(R(0, top, W, bottom - top))
    c.drawImage(src, 0, 0)
    c.restore()


def sky_world(t, seed, day):
    # Atmospheric perspective. Each ridge moves on its own depth plane.
    horizon = 0xFF426587
    gradient((0, 0), (0, 546), [0xFF07152C, 0xFF133454, horizon])
    for i in range(37):
        x = (i * 331 + seed * 15) % 1270
        y = (i * 137) % 294
        circ(x, y, 1 + i % 2, alpha(white, (0.35 + 0.2 * cos(t * 0.7 + i)) * (1 - day * 0.8)))
    x = 1000 + 72 * sin(t * 0.12 + seed)
    y = 350 - 151 * day
    for i in range(4, 0, -1):
        circ(x, y, 73 + 24 * i, alpha(gold, 0.045))
    circ(x, y, 72, blend(mist, gold, day))
    if day < 0.42:
        circ(x - 22, y - 18, 66, alpha(0xFF14345A, (0.42 - day) * 2.25))
    for i in range(10):
        xx = (i * 181 + seed * 27 + t * 6) % 1620 - 225
        yy = 136 + (i * 83) % 205
        line(xx, yy, xx + 75 + i * 6, yy, alpha(mist, 0.14), 3 + i % 4)
    for i, col in enumerate((0xFF37648A, 0xFF235270, 0xFF163956)):
        pts = []
        for j in range(-3, 39):
            xx = j * 61 - ((t % 200) * (1 + i)) % 390
            yy = 384 + i * 49 + 35 * sin(j * 1.5 + seed + i) + 16 * cos(j * 2.7 + seed * 3)
            pts.append((xx, yy))
        path(pts + [(1930, H), (-200, H)], blend(col, 0xFF163E57, day * 0.32))
    box(0, 512, 1280, 210, 0xFF122D48)
    for i in range(19):
        x = (i * 97 + seed * 33 - t * 12) % 1600 - 150
        h = 25 + abs(sin(i * 8)) * 39
        box(x, 513 - h, 31 + i % 5 * 9, h, 0xFF1A4461)
        for j in range(3):
            box(x + 6 + j * 9, 524 - h, 4, 7, alpha(gold, 0.46))


OPENING = {
    "NC2027": "wind coal grid",
    "AE2026": "car fleet city",
    "CCR2026-2": "coal wind city",
    "Energy2026": "city solar wind",
    "EST2026": "water farm wind",
    "NC2026": "city battery wind",
    "CCR2026": "coal pipe sink",
    "NC2025": "solar layers metals",
    "JECC2025": "wind grid city",
    "AE2024": "wind grid city",
    "NS2024": "coal wind farm",
    "iScience2023": "steel pipe sink",
    "RSER2022": "kiln steel chem",
    "Engineering2022": "coal solar wind",
    "NC2022": "wind solar city",
    "EST2021": "coal pipe sink",
    "ICAE2020": "car solar battery",
    "AE2020": "city load grid",
    "EFC2022": "city steel car",
    "THESIS2024": "wind farm water",
    "NCC2027": "coal wind city",
}


def landscape(key, t, p, closing=False):
    s = stories[key]
    seed = list(stories).index(key) + 1
    day = 0.5 + 0.49 * cos(p * 3.4 + seed * 0.6)
    if key == "ICAE2020":
        day = ease((p - 0.05) * 2.8) * (1 - ease((p - 0.69) * 3))
    if closing:
        day = 0.13 + 0.85 * ease(p)
    sky_world(t, seed, day)
    kinds = (s.ending if closing else OPENING[key]).split()
    # Dolly from the foreground subject to a connected panorama.
    zoom = 1.43 - 0.47 * ease(p * 1.28) + 0.05 * sin(p * pi)
    shift(865 - 220 * ease(p * 1.4), 522, zoom)
    c.translate(-393 * ease(p * 1.17), 0)
    line(-1100, 0, 2330, 0, jade, 5)
    for i, kind in enumerate(kinds):
        x = i * 382
        if kind not in ABSTRACT:
            for a in [-1, 1]:
                pine(x + 139 * a, 0, 0.94)
                pine(x + 165 * a, -3, 0.54)
        shift(x, 0, 1.24 if i == 0 else 1.14)
        object_model(kind, t)
        c.restore()
    c.restore()
    box(0, 525, 1280, 195, 0xFF0C223B)
    if "pipe" in kinds:
        for j in range(2):
            yy = 553 + 48 * j
            flow([(-25, yy), (345, yy), (397, 578), (1320, 578)], t, teal, 12, 84, False)
        for a in range(44, 1300, 155):
            box(a, 563, 12, 30, ice, 3)
    elif "car" in kinds or "city" in kinds:
        box(0, 548, 1280, 48, deep)
        for j in range(15):
            x = (j * 115 - t * 26) % 1600 - 190
            line(x, 573, x + 48, 573, slate, 3)
        for j in range(2):
            auto((t * 143 + 835 * j) % 1780 - 210, 585, 0.48, t, [peach, mint][j])
    else:
        for j in range(3):
            pts = [(i, 561 + j * 35 + 12 * sin(i / 120 + j + 0.22 * t)) for i in range(-10, 1321, 28)]
            path(pts, alpha(jade, 0.41 - j * 0.08), 2)
        for i in range(12):
            x = (i * 127 - t * 32) % 1660 - 178
            pine(x, 634 + 23 * cos(i * 13), 1 + sin(i * 2) * 0.54)


def type_in(msg, y, p, n=58):
    # A small vertical settle on entry, with the motion in the scene continuing.
    txt(59, y + 16 * (1 - ease(p * 5)), msg, n, ink, 2, 0, 1162)


def lab():
    gradient((0, 0), (1280, 640), [0xFF0B1A33, 0xFF10314A, 0xFF10253E])
    for x in range(0, W, 64):
        line(x, 0, x, 720, 0x223E96AC, 1)
    for y in range(0, H, 64):
        line(0, y, W, y, 0x113E96AC, 1)


def process(key, t, p):
    s = stories[key]
    lab()
    type_in(s.method, 145, p, 49)
    for i in range(2):
        x = 450 + 380 * i
        u = ease((p - 0.18 - 0.29 * i) * 5)
        if key in ("EFC2022", "RSER2022"):
            circ(x, 341, 4, quiet)
        elif u > 0.04:
            if key == "ICAE2020" and not i:
                txt(x, 360, "+", 58, mint, 1, 0.5)
            else:
                flow([(x - 43, 340), (x - 43 + 86 * u, 340)], t, mint, 4)
                if key in ("EST2026", "NS2024", "NC2026"):
                    flow([(x + 43, 365), (x + 43 - 86 * u, 365)], t, sky, 3)
    for i, (kind, label, detail) in enumerate(s.stages):
        x = 260 + 380 * i
        q = ease((p - i * 0.29) * 5.6)
        hot = exp(-(((p - 0.13 - i * 0.31) / 0.19) ** 2))
        shift(x, 424 + 28 * (1 - q), 0.65 + 0.19 * q + 0.16 * hot)
        island(kind, t)
        c.restore()
        txt(x, 525, label, 32, blend(quiet, white, q), 1, 0.5, 347)
        txt(x, 565, detail, 24, blend(quiet, mint, q), 0, 0.5, 358)
    if any(a[0] in ABSTRACT for a in s.stages):
        txt(1214, 208, "Schematic", 20, quiet, 0, 1)
    line(120, 606, 1160, 606, rule, 2)
    line(120, 606, 120 + p * 1040, 606, accent, 3)
    circ(120 + p * 1040, 606, 6, accent)


def linked_network(t, p, key):
    # Build feeder lines from individual facilities to the injection well.
    for i, k in enumerate(["coal", "steel", "chem"]):
        y = 249 + i * 141
        shift(184, y + 50, 0.53)
        island(k if key != "EST2021" else "coal", t)
        c.restore()
        q = ease(p * 4 - i * 0.66)
        pts = [(287, y), (355, y), (479, 390)]
        path(pts, rule, 6)
        if q > 0.02:
            flow([(287, y), (355, y), (355 + 124 * q, y + (390 - y) * q)], t, sky, 5, 86, False)
    shift(1032, 488, 1.04)
    island("sink", t)
    c.restore()
    line(478, 390, 830, 390, rule, 9)
    if p > 0.38:
        flow([(478, 390), (478 + 355 * ease((p - 0.38) * 3.8), 390)], t, mint, 6, 88)
    circ(478, 390, 15, mint)
    circ(478, 390, 8, deep)
    txt(650, 346, "CO₂ transport", 30, ink, 1, 0.5)
    txt(190, 613, "Capture sites", 25, quiet, 1, 0.5)
    txt(1030, 588, "Storage", 25, quiet, 1, 0.5)


def grid_time(key, t, p):
    # A representative day. No clock-hour levels are extracted from the paper.
    x = 117 + 710 * p
    day = sin(pi * p) ** 2
    yy = 448 - 202 * day
    circ(x, yy, 32, blend(ice, gold, day))
    if day < 0.4:
        circ(x - 12, yy - 9, 27, 0xFF10314A)
    for j in range(5):
        line(96, 231 + 73 * j, 855, 231 + 73 * j, rule, 1)

    def demand(u):
        return (
            445
            - 64 * exp(-(((u - 0.29) / 0.13) ** 2))
            - 163 * exp(-(((u - 0.79) / 0.105) ** 2))
            - 53 * exp(-(((u - 0.54) / 0.25) ** 2))
        )

    def adjusted(u):
        if key == "ICAE2020":
            return demand(u) + 85 * sin(pi * u) ** 6 - 72 * cos(pi * u) ** 8
        if key == "NC2026":
            return demand(u) - 47 * exp(-(((u - 0.53) / 0.12) ** 2)) + 71 * exp(-(((u - 0.79) / 0.1) ** 2))
        return 467 - 175 * sin(pi * u) ** 6

    for j, (fn, col) in enumerate(((demand, sky), (adjusted, gold))):
        pts = [(117 + i * 7.1, fn(i / 100)) for i in range(101)]
        path(pts, col, 4)
        circ(x, fn(p), 9, col)
        circ(x, fn(p), 4, deep)
    line(x, 220, x, 523, alpha(white, 0.32), 2)
    for i, msg in enumerate(("Night", "Day", "Night")):
        txt(117 + i * 355, 564, msg, 23, quiet, 0, 0.5)
    shift(1066, 444, 0.97)
    if key == "Energy2026":
        house(0, 0, 1, t)
    else:
        battery(0, 0, 1, clamp(0.47 - 0.40 * sin(p * TAU)))
    c.restore()
    a, b = {
        "ICAE2020": ("Earlier net load", "With EVs + solar"),
        "NC2026": ("Original load", "Shifted load"),
    }.get(key, ("Demand", "Solar supply"))
    for i, msg in enumerate((a, b)):
        circ(947, 517 + i * 41, 6, [sky, gold][i])
        txt(967, 525 + i * 41, msg, 24, ink, 1)
    txt(96, 617, "Illustrative daily profiles", 21, quiet)


def experiment(key, t, p):
    lab()
    s = stories[key]
    if key in ("Energy2026", "NC2026", "ICAE2020"):
        type_in(
            {
                "Energy2026": "Supply and demand can peak at different times",
                "NC2026": "Move flexible demand away from the evening peak",
                "ICAE2020": "Solar deepens the midday low. EVs lift night demand.",
            }[key],
            141,
            p,
            46,
        )
        grid_time(key, t, p)
    elif key in ("iScience2023", "EST2021", "CCR2026"):
        type_in(
            {
                "iScience2023": "Several sources can feed one trunk line",
                "EST2021": "Distance and terrain constrain each connection",
                "CCR2026": "Who will connect the capture sites to storage?",
            }[key],
            141,
            p,
            47,
        )
        linked_network(t, p, key)
    elif key in ("NC2027", "AE2020", "NC2022", "Engineering2022", "NCC2027", "CCR2026-2"):
        kind = {"NC2027": "heat", "AE2020": "mix", "NC2022": "fan", "CCR2026-2": "fan"}.get(key, "peaks")
        label = {
            "heat": "Lower output raises emissions per kWh",
            "mix": "Combine densities with optimized weights",
            "fan": "The same target can leave room for different choices",
            "peaks": "An earlier peak changes the pace of the decline",
        }[kind]
        type_in(label, 141, p, 47)
        shift(287, 483, 1.37)
        island({"heat": "coal", "mix": "quant", "fan": "samples", "peaks": "wind"}[kind], t)
        c.restore()
        flow([(526, 390), (638, 390)], t, mint)
        shift(922, 541, 1.72)
        trace(kind, p * 6.7)
        c.restore()
        txt(
            921,
            594,
            {"heat": "Output factor", "mix": "Electricity load", "fan": "Time", "peaks": "Time"}[kind] + " →",
            25,
            quiet,
            1,
            0.5,
        )
        txt(
            719,
            195,
            {
                "heat": "CO₂ per kWh",
                "mix": "Probability density",
                "fan": "Scenario paths",
                "peaks": "Emissions",
            }[kind],
            23,
            quiet,
            1,
        )
        txt(1180, 592, "Schematic", 19, quiet, 0, 1)
    else:
        type_in(s.method, 141, p, 48)
        kinds = [node[0] for node in s.stages]
        for i, (a, b) in enumerate(((0, 1), (1, 2))):
            if key not in ("RSER2022", "EFC2022"):
                x = 433 + 413 * i
                flow([(x - 46, 388), (x + 46, 388)], t, accent)
                if key in ("EST2026", "THESIS2024", "NS2024", "AE2026"):
                    flow([(x + 46, 416), (x - 46, 416)], t, sky)
        for i, k in enumerate(kinds):
            x = 228 + 413 * i
            scale = 1 + 0.31 * exp(-(((p - 0.16 - i * 0.33) / 0.18) ** 2))
            shift(x, 480, scale)
            object_model(k, t)
            c.restore()
            txt(x, 563, s.stages[i][1], 32, ink, 1, 0.5, 377)


# For each mechanism the two sides name a cause and an effect, or two
# explicitly contrasted choices. The middle object is the link between them.
LENSES = {
    "NC2027": ("coal", "heat", "Fuel per kWh rises", "Total coal use can fall at the same time"),
    "AE2026": ("fleet", "car", "How busy is each car?", "More trips per vehicle can shrink the fleet"),
    "CCR2026-2": (
        "fan",
        "samples",
        "How much do models disagree?",
        "Compare the range as well as the center",
    ),
    "Energy2026": (
        "solar",
        "city",
        "Where is the shortfall?",
        "Generation and demand vary by hour and location",
    ),
    "EST2026": ("farm", "water", "Which constraints matter?", "Fuels and food compete for limited resources"),
    "NC2026": (
        "load",
        "battery",
        "What happens at the evening peak?",
        "Some loads can move to a different hour",
    ),
    "CCR2026": (
        "coal",
        "sink",
        "Beyond the demonstration plant",
        "Storage access can determine project viability",
    ),
    "NC2025": (
        "solar",
        "layers",
        "Look inside a solar panel",
        "Silicon and thin-film designs use different materials",
    ),
    "JECC2025": (
        "wind",
        "city",
        "A national target meets local conditions",
        "Resources and demand are unevenly distributed",
    ),
    "AE2024": (
        "solar",
        "city",
        "An imbalance across regions",
        "Western renewables and eastern demand grow apart",
    ),
    "NS2024": (
        "wind",
        "farm",
        "Which pressures shift elsewhere?",
        "Power reliability and food security both matter",
    ),
    "iScience2023": (
        "steel",
        "sink",
        "From a factory to a reservoir",
        "Where could several industries share a trunk line?",
    ),
    "RSER2022": (
        "kiln",
        "chem",
        "Where do the emissions come from?",
        "Heat, raw materials and chemical reactions all matter",
    ),
    "Engineering2022": (
        "peaks",
        "wind",
        "The peak sets the remaining time",
        "How quickly will clean supply need to grow?",
    ),
    "NC2022": (
        "peaks",
        "fan",
        "Which choices change the outcome?",
        "Budgets, technology and the timing of the peak",
    ),
    "EST2021": (
        "coal",
        "pipe",
        "Where will new pipes be needed?",
        "A larger capture target changes the network",
    ),
    "ICAE2020": (
        "solar",
        "battery",
        "When is electricity plentiful?",
        "Net load is demand minus renewable generation",
    ),
    "AE2020": (
        "quant",
        "density",
        "A few quantiles leave gaps",
        "A density describes the full range of possible loads",
    ),
    "EFC2022": (
        "wind",
        "grid",
        "Electricity needs a clean source",
        "End-use equipment and power supply change together",
    ),
    "THESIS2024": (
        "load",
        "farm",
        "How do short and long cycles interact?",
        "Hourly operation affects long-term resource choices",
    ),
    "NCC2027": (
        "peaks",
        "fan",
        "Two ways to spend 400 Gt of CO₂",
        "Near net zero around 2049 or 2055 in two examples",
    ),
}


def lens(key, t, p):
    a, b, title, detail = LENSES[key]
    lab()
    type_in(title, 149, p, 53)
    u = ease((p - 0.12) / 0.73)
    for i, k in enumerate([a, b]):
        shift(356 + 568 * i, 503, 1.26 + 0.26 * (u if i else 1 - u))
        object_model(k, t)
        c.restore()
    for i in range(15):
        f = (t * 0.25 + i * 0.067) % 1
        x = 574 + f * 130
        y = 360 + sin(f * pi) * sin(i * 9.76) * 44
        circ(x, y, 1.5 + 4 * sin(f * pi), blend(sky, mint, f))
    txt(640, 587, detail, 32, ink, 0, 0.5, 1130)
    if a in ABSTRACT or b in ABSTRACT:
        txt(1214, 207, "Schematic", 20, quiet, 0, 1)


def clock_cycle(t, p):
    lab()
    late = ease((p - 0.44) * 12)
    type_in("When does grid storage charge?", 139, p, 55)
    shift(632, 465, 1.36)
    battery(0, 0, 1, 0.47 - 0.44 * cos(4 * pi * p))
    c.restore()
    for j in range(2):
        x = 227 + j * 814
        day = 1 - late if j else late
        circ(x, 357, 64, blend(sky, gold, day))
        circ(x + 23, 337, 59, alpha(0xFF102E46, 1 - day))
        for i in range(10):
            theta = i * pi / 5 + t * 0.12
            line(
                x + 82 * cos(theta),
                357 + 82 * sin(theta),
                x + 104 * cos(theta),
                357 + 104 * sin(theta),
                alpha(gold, day),
                6,
            )
        txt(x, 528, "Day" if day > 0.5 else "Night", 31, ink, 1, 0.5)
        start = 349 + j * 448
        flow([(start, 362), (start + 134, 362)], t, accent, 5)
        txt(start + 67, 315, "Charge" if not j else "Discharge", 27, accent, 1, 0.5)
    txt(640, 607, "Later in the transition" if late > 0.5 else "Early in the transition", 33, quiet, 0, 0.5)


def focus_result(key, t, p):
    s = stories[key]
    lab()
    if key == "NC2027":
        type_in("How much CO₂ did part-load operation add?", 143, p, 51)
        shift(249, 463, 1.16)
        island("coal", t)
        c.restore()
        txt(487, 303, "102.9 million tonnes", 63, gold, 2)
        txt(491, 359, "Estimated additional CO₂ in 2023", 32, ink, 1)
        u = ease((p - 0.31) * 2)
        line(493, 433, 1158, 433, rule, 19)
        if u > 0:
            box(493, 423, 665 * 0.0147 * u, 20, mint)
            line(498, 443, 498, 473, mint, 2)
        txt(488, 523, "1.47% of China’s coal-power emissions", 33, mint, 1)
        txt(640, 606, "The study compares output factors against a 2011 reference.", 24, quiet, 0, 0.5)
        return
    type_in(s.finding, 143, p, 51)
    artwork = {
        "AE2026": "fleet car metals",
        "CCR2026-2": "wind grid",
        "CCR2026": "coal pipe sink",
        "JECC2025": "wind grid",
        "NS2024": "water wind farm",
        "RSER2022": "steel kiln chem",
        "Engineering2022": "wind city",
        "NC2022": "grid solar",
        "EST2021": "pipe sink coal",
        "ICAE2020": "battery solar",
        "AE2020": "density mix",
        "EFC2022": "city steel car",
        "THESIS2024": "water coal",
        "NCC2027": "samples fan",
    }[key].split()
    # Hand the visual focus from one variable to the next as the narration
    # changes. Zoom each object around its own physical base.
    index = p * len(artwork)
    for i, kind in enumerate(artwork):
        size = ease((index - i + 0.18) * 2.8) if i else 1
        if i < len(artwork) - 1:
            size *= 1 - ease((index - i - 0.82) * 2.8)
        if size < 0.01:
            continue
        shift(222 + (i + 0.5 - index) * 53, 464, 1.1 * size)
        island(kind, t)
        c.restore()
    shift(416, 272, 0.97)
    results(s, t, p * 1.13)
    c.restore()
    txt(640, 591, s.basis, 24, quiet, 0, 0.5, 1140)
    if key == "NCC2027":
        txt(825, 511, "2.81% vs 36.72% of comparisons", 28, mint, 1, 0.5)
    if key == "AE2020":
        txt(227, 538, "Schematic", 20, quiet, 0, 0.5)
    if key in ("NC2022", "CCR2026-2"):
        txt(1053, 540, "100%", 22, quiet, 0, 0.5)
        txt(741, 540, "0%", 22, quiet, 0, 0.5)


def result_scene(key, t, p):
    # Use individual comparisons to avoid implying a shared denominator.
    lab()
    s = stories[key]
    _mode, *rows = s.plot.split("|")
    type_in(s.finding, 137, p, 48)
    for i, item in enumerate(rows):
        a, b = item.split("/")
        x = 334 + 606 * i
        q = ease((p - i * 0.46) * 4)
        hot = exp(-(((p - 0.22 - i * 0.5) / 0.26) ** 2))
        shift(x, 392, 0.81 + 0.21 * hot)
        kind = {
            "Energy2026": ["city", "grid"],
            "NC2026": ["load", "battery"],
            "EST2026": ["samples", "wind"],
            "NC2025": ["metals", "layers"],
            "iScience2023": ["pipe", "sink"],
        }[key][i]
        island(kind, t)
        c.restore()
        if q > 0.01:
            txt(x, 497, a, 58, blend(paper, [mint, gold][i], q), 2, 0.5)
        txt(x, 543, b, 29, ink, 1, 0.5)
    txt(640, 607, s.basis, 24, quiet, 0, 0.5, 1176)


def map_routes(t, p):
    lab()
    type_in("Who could trade electricity in 2060?", 132, p, 52)
    for j, (a, b) in enumerate(
        [("Northwest", "Central China"), ("Sichuan", "Yangtze Delta"), ("Yunnan", "Guangdong")]
    ):
        y = 264 + j * 131
        txt(330, y + 10, a, 32, ink, 1, 1)
        txt(952, y + 10, b, 32, ink, 1)
        pts = [(370, y), (903, y)]
        path(pts, rule, 4)
        q = ease((p - 0.26 * j) * 4)
        if q > 0.015:
            flow([(370, y), (370 + 533 * q, y)], t, (mint, sky, gold)[j], 4, 106)
    if p > 0.19:
        flow([(370, 264), (526, 264), (744, 395), (903, 395)], t, mint, 4, 99)
    txt(640, 613, "Selected modeled exchanges • Schematic endpoints", 24, quiet, 0, 0.5)


def timing_study(t, shot, p):
    lab()
    if shot == 4:
        type_in("Climate protection and cost pull in different directions", 139, p, 47)
        for i, (msg, measure, val) in enumerate(
            [
                ("Climate priority", "Overshoot vs 12.55 °C·yr benchmark", "10.1 °C·yr"),
                ("Affordability priority", "Mitigation cost as a share of global GDP", "2.69%"),
            ]
        ):
            x = 335 + i * 605
            shift(x, 390, 0.9 + 0.15 * cos(t * 0.5 + i * pi))
            object_model(["peaks", "city"][i], t)
            c.restore()
            txt(x, 449, msg, 30, ink, 1, 0.5)
            txt(x, 531, val, 64, [gold, mint][i], 2, 0.5)
            txt(x, 589, measure, 24, quiet, 0, 0.5)
    elif shot == 5:
        type_in("Earlier action brings resource needs forward", 140, p, 48)
        for i, (k, label) in enumerate(
            [("farm", "Biomass"), ("water", "Water and land"), ("sink", "Carbon storage")]
        ):
            x = 250 + 390 * i
            shift(x, 459, 1.0 + 0.24 * sin(p * TAU + 2 * i))
            island(k, t)
            c.restore()
            txt(x, 565, label, 29, ink, 1, 0.5)
    elif shot == 3:
        type_in("GCAM links 32 regions across five systems", 139, p, 48)
        for i, k in enumerate(("wind", "farm", "water", "city", "peaks")):
            theta = i * TAU / 5 + t * 0.16
            x = 640 + 444 * cos(theta)
            y = 390 + 167 * sin(theta)
            flow([(640, 390), (x, y)], t, teal, 3, 63, False)
            shift(x, y + 48, 0.57)
            island(k, t)
            c.restore()
        box(461, 337, 358, 105, paper, 15)
        txt(640, 381, "24 indicators", 32, white, 1, 0.5)
        txt(640, 419, "12 development goals", 24, mint, 1, 0.5)


DEMOS = {
    "AE2026": ("How many journeys does each vehicle serve?", "More trips per vehicle can shrink the fleet"),
    "NC2025": (
        "Change the cell design, change the metal mix",
        "Demand depends on the recipe and the scale of deployment",
    ),
    "JECC2025": (
        "A surplus in one region can serve another",
        "Generation, storage and transmission are planned together",
    ),
    "AE2024": (
        "An exporter can become an importer",
        "Power trade responds to changing demand and generation",
    ),
    "EST2026": (
        "Water availability feeds back into the model",
        "Resource limits can change both land use and energy supply",
    ),
    "THESIS2024": (
        "How sensitive are the outcomes?",
        "Compare technology and policy options across possible futures",
    ),
    "NS2024": (
        "One intervention can affect several systems",
        "Track food production and water demand alongside air quality",
    ),
    "RSER2022": (
        "The process determines the options",
        "Compare hydrogen and carbon capture across industrial processes",
    ),
    "EFC2022": (
        "Where does the electricity go?",
        "Compare electricity as a share of energy within each sector",
    ),
}


def demonstrate(key, t, p):
    title, detail = DEMOS[key]
    lab()
    type_in(title, 142, p, 50)
    if key == "AE2026":
        for i in range(4):
            y = 247 + 85 * i
            line(120, y, 1160, y, rule, 3)
            for x in (145, 470, 798, 1123):
                circ(x, y, 8, sky)
                circ(x, y, 4, deep)
            q = ease((p - 0.23 - 0.073 * i) * 2.6)
            x = (1 - q) * (151 + i * 322) + q * 1400
            if i == 0:
                x = 151 + 969 * ease((p - 0.22) * 1.36)
            auto(x, y, 0.57, t if q < 1 else 0, mint if i == 0 else ice)
        txt(1105, 200, "Illustration", 21, quiet, 0, 1)
    elif key == "NC2025":
        for i, k in enumerate(("solar", "layers", "metals")):
            x = 237 + 403 * i
            shift(x, 466, 1.14 + 0.23 * sin(t * 0.55 + i))
            object_model(k, t)
            c.restore()
            if i < 2:
                flow([(x + 156, 360), (x + 238, 360)], t, sky, 3)
        txt(640, 521, "Capacity × material intensity", 32, mint, 1, 0.5)
    elif key in ("JECC2025", "AE2024"):
        for i, k in enumerate(("wind", "grid", "city")):
            shift(235 + i * 405, 434, 1.04)
            object_model(k, t)
            c.restore()
        reverse = key == "AE2024" and p < 0.44
        flow(
            [(1095, 498), (175, 498)] if reverse else [(175, 498), (1095, 498)],
            t,
            sky if reverse else mint,
            5,
            146,
        )
        txt(640, 550, "Illustrative electricity flow", 23, quiet, 0, 0.5)
    elif key in ("NS2024", "EST2026", "THESIS2024"):
        for i, k in enumerate(("farm", "water", "wind" if key != "THESIS2024" else "samples")):
            x, y = [(256, 430), (1019, 430), (637, 327)][i]
            shift(x, y, 0.84 + 0.1 * cos(i + t))
            island(k, t)
            c.restore()
        for pts in ([(392, 348), (505, 294)], [(757, 296), (876, 349)], [(871, 444), (643, 501), (406, 447)]):
            flow(pts, t, gold if len(pts) == 3 else mint, 4, 87)
        txt(640, 555, "Linked resource constraints", 25, ink, 1, 0.5)
    else:
        source = "wind" if key == "EFC2022" else "sink"
        shift(275, 474, 1.35)
        island(source, t)
        c.restore()
        for i, (kind, label, desc) in enumerate(stories[key].stages):
            y = 238 + 140 * i
            shift(868, y + 57, 0.56)
            object_model(kind, t)
            c.restore()
            txt(973, y + 15, label, 31, ink, 1)
            pts = [(480, 381), (574, 381), (718, y), (763, y)]
            flow(pts if key == "EFC2022" else pts[::-1], t, [mint, gold, sky][i], 4, 82)
    txt(640, 610, detail, 28, quiet, 0, 0.5, 1120)


AFTER = {
    "NC2027": (
        "What if average output falls to 50% by 2060?",
        "An illustrative decline in the output factor, not a forecast",
        "coal",
        "heat",
    ),
    "AE2020": (
        "The score evaluates the entire distribution",
        "Illustrative forecast densities • Test performance on new data",
        "density",
        "mix",
    ),
    "RSER2022": (
        "The best lever differs by industry",
        "Efficiency in the three largest contributors • Electrification elsewhere",
        "steel",
        "grid",
    ),
    "Engineering2022": (
        "Earlier action can cut cumulative emissions",
        "Cleaner air can follow before net zero is reached",
        "coal",
        "wind",
    ),
    "EFC2022": (
        "Each sector has its own constraints",
        "The averages describe scenarios, not a uniform target",
        "steel",
        "car",
    ),
    "EST2021": (
        "Terrain can change which route is feasible",
        "Three independent layouts, not stages of one project",
        "pipe",
        "sink",
    ),
    "JECC2025": (
        "Trading power connects complementary resources",
        "By 2060 all modeled regional power sectors contribute negative emissions",
        "wind",
        "grid",
    ),
    "THESIS2024": (
        "Lower water withdrawals leave other pressures",
        "Energy crops may still compete with food production",
        "water",
        "farm",
    ),
    "NS2024": (
        "Energy and food security can still be at risk",
        "Variable generation needs flexibility • Biomass competes for land",
        "wind",
        "farm",
    ),
    "CCR2026": (
        "Rules and incentives need to work together",
        "The review identifies options without measuring causal impacts",
        "pipe",
        "sink",
    ),
}


def after(key, t, p):
    lab()
    title, detail, a, b = AFTER[key]
    type_in(title, 145, p, 49)
    if key == "NC2027":
        q = ease(p * 1.24)
        txt(114, 242, "Average output factor", 26, quiet, 1)
        for i, (yr, value) in enumerate([("2023", "65%"), ("2060", "50%")]):
            x = 134 + i * 505
            y = 308 + i * 136
            txt(x, y - 19, value, 31, mint, 1, 0.5)
            txt(x, 515, yr, 27, quiet, 1, 0.5)
            line(x, y, x, 470, rule, 2)
        line(134, 308, 639, 444, rule, 4)
        line(134, 308, 134 + 505 * q, 308 + 136 * q, mint, 5)
        circ(134 + 505 * q, 308 + 136 * q, 10, gold)
        txt(939, 340, "513.8 Mt CO₂", 53, gold, 2, 0.5)
        txt(939, 400, "Cumulative addition", 29, ink, 1, 0.5)
        txt(939, 452, "2024–2060", 28, quiet, 0, 0.5)
        txt(640, 596, detail, 29, quiet, 0, 0.5, 1164)
        return
    for i, k in enumerate((a, b)):
        shift(331 + 618 * i, 475, 1.23 + 0.20 * sin(pi * (p + i)))
        island(k, t)
        c.restore()
    txt(640, 596, detail, 29, quiet, 0, 0.5, 1164)
    for i in range(3):
        circ(612 + i * 29, 380, 6 + 2 * sin(t * 2 + i), mint)


def scene(key, shot, t, p):
    s = stories[key]
    if key == "NCC2027" and shot in (3, 4, 5):
        timing_study(t, shot, p)
    elif key == "NCC2027" and shot == 6:
        focus_result(key, t, p)
    elif shot in (0, 7):
        landscape(key, t, p if shot == 0 or key == "NCC2027" else 0.54 + 0.46 * p, shot == 7)
        msg = s.question if not shot else s.close
        headline(59, 153 + 16 * (1 - ease(p * 5)), msg, 780, 55, ink, 64)
    elif shot == 1:
        lens(key, t, p)
    elif shot == 2:
        process(key, t, p)
    elif shot == 3:
        if key in DEMOS:
            demonstrate(key, t, p)
        else:
            experiment(key, t, p)
    elif shot in (4, 5):
        if key == "ICAE2020" and shot == 4:
            clock_cycle(t, p)
        elif key == "AE2024":
            map_routes(t, (shot - 4 + p) * 0.5)
        elif s.plot.startswith("pair"):
            result_scene(key, t, (shot - 4 + p) * 0.5)
        elif shot == 5 and key in AFTER:
            after(key, t, p)
        else:
            focus_result(key, t, (shot - 4 + p) * (0.9 if key in AFTER else 0.5))
    elif shot == 6:
        # Application shot. The objects enter the same landscape as the closing view.
        landscape(key, t, 0.54 * p, True)
        msg = BEATS[key][6]
        headline(58, 158, msg, 745, 57, ink, 64)


def beats():
    out = {}
    for row in (ROOT / "scripts/publication_film_scripts.tsv").read_text("utf8").splitlines():
        if row.startswith("@"):
            k = row[1:].split("|")[0]
            out[k] = []
        elif row and not row.startswith("#"):
            out[k].extend(row.split("|")[1:3])
    return out


BEATS = beats()
JOURNALS = {
    r[1:].split("|")[0]: r.split("|")[2].replace("accepted manuscript", "manuscript")
    for r in (ROOT / "scripts/publication_film_scripts.tsv").read_text("utf8").splitlines()
    if r.startswith("@")
}


def frame(key, t, times):
    idx = max(i for i, a in enumerate(times[:-1]) if t >= a)

    def paint_scene(i):
        p = clamp((t - times[i]) / (times[i + 1] - times[i]))
        scene(key, i, t, p)

    # A travelling edge reveals the new scene without superimposing two titles.
    if (
        idx
        and t - times[idx] < 0.48
        and not (idx == 5 and key not in ("ICAE2020", "NCC2027") and key not in AFTER)
    ):
        paint_scene(idx - 1)
        edge = W * ease((t - times[idx]) / 0.48)
        c.save()
        c.clipRect(R(0, 0, edge, H))
        paint_scene(idx)
        c.restore()
        line(edge, 0, edge, H, alpha(mint, 0.62), 2)
    else:
        paint_scene(idx)
    # Keep the top 90 px clear for two WebVTT lines even when controls are open.
    line(60, 642, 1220, 642, rule, 1)
    line(60, 642, 60 + 1160 * t / times[-1], 642, mint, 3)
    txt(60, 685, JOURNALS[key], 23, mint, 1, 0, 816)
    txt(1221, 685, ["Question", "Method", "Findings", "Implications"][idx // 2], 22, quiet, 1, 1)

    if t > times[-1] - 0.55:
        box(0, 0, W, H, alpha(0xFF061328, ease((t - times[-1] + 0.55) / 0.55)))


def render(key, dest, limit=None):
    global c, render_pixels
    theme(True)
    times = cuts(key)
    pixels = np.zeros((H, W, 4), np.uint8)
    surface = sk.Surface(pixels, colorType=sk.ColorType.kBGRA_8888_ColorType)
    c = surface.getCanvas()
    render_pixels = pixels
    old = MEDIA / f"{key}.mp4"
    out = dest / f"{key}.mp4"
    start = time.perf_counter()
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        stream = Path(tmp) / "motion.mp4"
        with av.open(str(stream), "w") as mux:
            video = mux.add_stream("libx264", rate=FPS)
            video.width = W
            video.height = H
            video.pix_fmt = "yuv420p"
            video.thread_count = 3
            video.options = {"crf": "21", "preset": "veryfast", "g": "48", "tune": "animation"}
            n = round(times[-1] * FPS) if limit is None else limit
            for i in range(n):
                frame(key, i / FPS, times)
                img = av.VideoFrame.from_numpy_buffer(pixels, format="bgra")
                for pkt in video.encode(img):
                    mux.mux(pkt)
            for pkt in video.encode():
                mux.mux(pkt)
        movie = Path(tmp) / "film.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                stream,
                "-i",
                old,
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-c",
                "copy",
                "-movflags",
                "+faststart",
                movie,
            ],
            check=True,
        )
        frame(key, times[1] * 0.81, times)
        poster = Path(tmp) / "poster.webp"
        Image.fromarray(pixels[:, :, [2, 1, 0]]).save(poster, quality=91)
        movie.replace(out)
        poster.replace(dest / f"{key}.poster.webp")
    print(
        f"{key}  {time.perf_counter() - start:.1f}s  {n} frames  {out.stat().st_size / 1e6:.2f} MB",
        flush=True,
    )
    return key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plates", action="store_true")
    parser.add_argument("--films", action="store_true")
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("keys", nargs="*")
    args = parser.parse_args()
    assert set(stories) == set(NOTES) == set(INFO) == set(BEATS)
    keys = args.keys or list(stories)
    if args.plates:
        for k in keys:
            for dark in (False, True):
                file = FIG / f"{k}-mechanism-{'dark' if dark else 'light'}.svg"
                file.write_text(plate(k, dark), encoding="utf8", newline="\n")
    if args.films:
        for key in keys:
            for lang in ("zh", "en"):
                caption = MEDIA / f"{key}.{lang}.vtt"
                text = caption.read_text("utf8")
                positioned = re.sub(r"^([\d:.]+ --> [\d:.]+)$", r"\1 line:0%", text, flags=re.MULTILINE)
                if text != positioned:
                    caption.write_text(positioned, encoding="utf8", newline="\n")
        with ProcessPoolExecutor(args.jobs) as pool:
            for k in pool.map(render, keys, [MEDIA] * len(keys)):
                INFO[k]["film_version"] = sha256((MEDIA / f"{k}.mp4").read_bytes()).hexdigest()[:12]
        SOURCE.write_text(
            json.dumps(INFO, indent=2, ensure_ascii=False) + "\n", encoding="utf8", newline="\n"
        )


if __name__ == "__main__":
    main()
