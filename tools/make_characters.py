#!/usr/bin/env python3
"""Reusable SVG character set for the Viko series (v2: ink-line + flat color).

Style target: very minimal. Thin wobbly black ink lines, stick limbs,
bare faces (dots and lines), big flat color fields, the color fill sits
slightly off the outline like hand-registered cut paper. No shading,
no gradients, no extra detail.

Run:  python3 tools/make_characters.py
Output: assets/characters/*.svg
All characters are original designs.
"""
import math
import os
import random

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "characters")

# ---------- locked palette ----------
INK = "#14110F"
PAPER = "#FBF1DC"
MUSTARD = "#F2B01E"      # Viko cape
BLUE = "#1E3A9E"         # Viko hat
BOOT = "#D2691E"
WOOD = "#E9C58A"
MAGENTA = "#D81B60"      # Zago cape
BRICK = "#C8412B"        # baker
GREEN = "#2E8B6E"        # barber
BG_ORANGE = "#BCD6EE"
LINE_W = 5


class Wob:
    """Seeded hand-drawn wobble so every build is identical."""

    def __init__(self, seed):
        self.r = random.Random(seed)

    def pt(self, p, a):
        return (p[0] + self.r.uniform(-a, a), p[1] + self.r.uniform(-a, a))

    def path(self, pts, closed=False, a=2.4):
        pts = [self.pt(p, a * 0.5) for p in pts]
        d = [f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"]
        seq = pts + ([pts[0]] if closed else [])
        for i in range(1, len(seq)):
            x0, y0 = seq[i - 1]
            x1, y1 = seq[i]
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            cx, cy = self.pt((mx, my), a)
            d.append(f"Q{cx:.1f} {cy:.1f} {x1:.1f} {y1:.1f}")
        if closed:
            d.append("Z")
        return " ".join(d)


def circle_pts(c, r, n=10, squash=1.0):
    return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * squash * math.sin(2 * math.pi * i / n))
            for i in range(n)]


def shape(w, pts, fill, closed=True, off=(3, 3), a=2.4, lw=LINE_W, outline=True):
    """Flat color shape, slightly offset, plus a wobbly ink outline."""
    out = []
    if fill:
        shifted = [(x + off[0], y + off[1]) for x, y in pts]
        out.append(f'<path d="{w.path(shifted, closed, a)}" fill="{fill}"/>')
    if outline:
        out.append(f'<path d="{w.path(pts, closed, a)}" fill="none" stroke="{INK}" stroke-width="{lw}" '
                   f'stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(out)


def ink(w, pts, lw=LINE_W, color=INK, a=2.0):
    return (f'<path d="{w.path(pts, False, a)}" fill="none" stroke="{color}" stroke-width="{lw}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def dot(c, r=5, color=INK):
    return f'<circle cx="{c[0]}" cy="{c[1]}" r="{r}" fill="{color}"/>'


# ---------- faces: dots and lines only ----------
def viko_face(w, expr, cx=180, cy=170):
    ex1, ex2, ey = cx - 12, cx + 12, cy - 4
    o = []
    if expr == "neutral":
        o += [dot((ex1, ey), 4), dot((ex2, ey), 4), ink(w, [(cx - 7, cy + 14), (cx + 7, cy + 14)], 3)]
    elif expr == "excited":
        o += [dot((ex1, ey), 5), dot((ex2, ey), 5),
              ink(w, [(cx - 10, cy + 10), (cx, cy + 24), (cx + 10, cy + 10)], 3)]
    elif expr == "scared":
        o += [f'<circle cx="{ex1}" cy="{ey}" r="8" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>',
              f'<circle cx="{ex2}" cy="{ey}" r="8" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>',
              dot((ex1, ey + 1), 2.5), dot((ex2, ey + 1), 2.5),
              ink(w, [(cx - 11, cy + 20), (cx - 5, cy + 14), (cx + 1, cy + 20), (cx + 6, cy + 14), (cx + 11, cy + 20)], 3),
              ink(w, [(ex1 - 8, ey - 14), (ex1 + 5, ey - 18)], 3), ink(w, [(ex2 - 5, ey - 18), (ex2 + 8, ey - 14)], 3)]
    elif expr == "proud":
        o += [ink(w, [(ex1 - 6, ey), (ex1, ey - 5), (ex1 + 6, ey)], 3),
              ink(w, [(ex2 - 6, ey), (ex2, ey - 5), (ex2 + 6, ey)], 3),
              ink(w, [(cx - 9, cy + 12), (cx, cy + 20), (cx + 9, cy + 12)], 3)]
    elif expr == "ashamed":
        o += [dot((ex1, ey + 3), 4), dot((ex2, ey + 3), 4),
              ink(w, [(ex1 - 8, ey - 8), (ex1 + 6, ey - 12)], 3), ink(w, [(ex2 - 6, ey - 12), (ex2 + 8, ey - 8)], 3),
              ink(w, [(cx - 8, cy + 20), (cx, cy + 14), (cx + 8, cy + 20)], 3),
              ink(w, [(cx - 26, cy + 8), (cx - 18, cy + 8)], 4, "#E8503A"),
              ink(w, [(cx + 18, cy + 8), (cx + 26, cy + 8)], 4, "#E8503A")]
    elif expr == "resolute":
        o += [dot((ex1, ey), 4), dot((ex2, ey), 4),
              ink(w, [(ex1 - 8, ey - 9), (ex1 + 6, ey - 6)], 3.5), ink(w, [(ex2 - 6, ey - 6), (ex2 + 8, ey - 9)], 3.5),
              ink(w, [(cx - 8, cy + 14), (cx + 8, cy + 12)], 3.5)]
    elif expr == "surprised":
        o += [f'<circle cx="{ex1}" cy="{ey}" r="7" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>',
              f'<circle cx="{ex2}" cy="{ey}" r="7" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>',
              dot((ex1, ey), 2.5), dot((ex2, ey), 2.5),
              f'<ellipse cx="{cx}" cy="{cy+18}" rx="5" ry="7" fill="{INK}"/>']
    elif expr == "crying":
        o += [ink(w, [(ex1 - 6, ey + 1), (ex1, ey - 3), (ex1 + 6, ey + 1)], 3),
              ink(w, [(ex2 - 6, ey + 1), (ex2, ey - 3), (ex2 + 6, ey + 1)], 3),
              ink(w, [(ex1, ey + 6), (ex1 - 3, ey + 28)], 3, "#2E7BD6"),
              ink(w, [(ex2, ey + 6), (ex2 + 3, ey + 28)], 3, "#2E7BD6"),
              ink(w, [(cx - 9, cy + 24), (cx, cy + 14), (cx + 9, cy + 24)], 3)]
    return "".join(o)


# ---------- Viko: very tall, very thin, huge hat, wooden sword ----------
def viko(expr="neutral", hat_drop=0, sword=True, pose="stand", seed=100):
    w = Wob(seed)
    d = hat_drop
    o = []
    # legs (thin, slightly bent) + boots
    o.append(ink(w, [(172, 640), (162, 710), (156, 778)], 5))
    o.append(ink(w, [(194, 640), (204, 710), (212, 778)], 5))
    o.append(shape(w, [(156, 778), (126, 782), (126, 792), (160, 792)], BOOT, lw=4))
    o.append(shape(w, [(212, 778), (240, 782), (244, 792), (210, 792)], BOOT, lw=4))
    # sword (behind cape)
    if pose == "stand" and sword:
        o.append(shape(w, [(262, 410), (276, 404), (292, 600), (276, 606)], WOOD, lw=4, a=1.6))
        o.append(ink(w, [(250, 420), (292, 408)], 6, INK, 1.2))
    # cape: the whole body is one tall narrow shape
    cape = [(150, 232), (212, 232), (240, 420), (254, 640), (222, 654), (196, 636), (170, 656), (144, 640), (120, 420)]
    o.append(shape(w, cape, MUSTARD, a=2.2))
    o.append(ink(w, [(172, 260), (168, 420), (160, 620)], 3, INK, 1.6))
    o.append(ink(w, [(196, 260), (204, 420), (214, 624)], 3, INK, 1.6))
    # arms: thin lines from the shoulders
    o.append(ink(w, [(152, 244), (112, 340), (98, 430)], 5))
    o.append(f'<circle cx="97" cy="436" r="7" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/>')
    if pose == "stand":
        o.append(ink(w, [(210, 244), (250, 330), (264, 412)], 5))
        o.append(f'<circle cx="266" cy="418" r="7" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/>')
    else:  # raised sword
        o.append(ink(w, [(210, 244), (262, 200), (292, 130)], 5))
        o.append(f'<circle cx="294" cy="122" r="7" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/>')
        if sword:
            o.append(shape(w, [(286, 120), (302, 120), (316, -90), (296, -90)], WOOD, lw=4, a=1.6))
            o.append(ink(w, [(268, 110), (318, 108)], 6, INK, 1.2))
    # neck + head (bare paper-colored circle, face is dots and lines)
    o.append(ink(w, [(180, 206), (180, 232)], 4))
    o.append(shape(w, circle_pts((180, 172), 36, 11, 1.08), PAPER, lw=5, a=1.8, off=(2, 2)))
    o.append(viko_face(w, expr))
    # huge hat: wide flat brim + crown, color sits off the line
    brim = [(38, 134 + d), (110, 120 + d), (180, 116 + d), (250, 120 + d), (322, 134 + d), (250, 146 + d), (110, 146 + d)]
    crown = [(116, 126 + d), (130, 44 + d), (152, 36 + d), (210, 36 + d), (232, 46 + d), (246, 126 + d)]
    o.append(shape(w, crown, BLUE, a=2.2))
    o.append(shape(w, brim, BLUE, a=2.2))
    o.append(ink(w, [(118, 108 + d), (180, 102 + d), (244, 108 + d)], 6, MUSTARD, 1.2))
    return "".join(o)


# ---------- Zago: shorter, wider rival; black hat, magenta cape ----------
def zago(expr="smirk", seed=200):
    w = Wob(seed)
    o = []
    o.append(ink(w, [(150, 480), (146, 520), (138, 556)], 6))
    o.append(ink(w, [(196, 480), (200, 520), (210, 556)], 6))
    o.append(shape(w, [(138, 556), (108, 558), (108, 570), (142, 570)], INK, lw=3))
    o.append(shape(w, [(210, 556), (242, 558), (244, 570), (208, 570)], INK, lw=3))
    o.append(shape(w, [(160, 186), (190, 186), (310, 486), (190, 500), (150, 482), (30, 486)], MAGENTA, a=2.6))
    o.append(ink(w, [(172, 210), (166, 380), (140, 470)], 3, INK, 1.6))
    o.append(ink(w, [(182, 210), (186, 380), (212, 470)], 3, INK, 1.6))
    o.append(ink(w, [(150, 214), (100, 280), (84, 340)], 6))
    o.append(ink(w, [(198, 214), (250, 270), (270, 330)], 6))
    o.append(f'<circle cx="82" cy="346" r="8" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>')
    o.append(f'<circle cx="272" cy="336" r="8" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>')
    o.append(shape(w, circle_pts((174, 150), 34, 10, 0.95), PAPER, lw=5, a=1.8, off=(2, 2)))
    if expr == "smirk":
        o.append(ink(w, [(152, 146), (166, 150)], 4))
        o.append(ink(w, [(182, 150), (196, 144)], 4))
        o.append(ink(w, [(156, 168), (176, 172), (194, 162)], 3.5))
    elif expr == "angry":
        o.append(ink(w, [(150, 142), (166, 150)], 4.5))
        o.append(ink(w, [(182, 150), (198, 142)], 4.5))
        o.append(ink(w, [(158, 170), (190, 170)], 4))
    elif expr == "surprised":
        o.append(dot((160, 148), 4.5)); o.append(dot((190, 148), 4.5))
        o.append(f'<ellipse cx="175" cy="170" rx="5" ry="7" fill="{INK}"/>')
    o.append(ink(w, [(160, 160), (175, 156), (190, 160)], 3))  # mustache
    o.append(shape(w, [(124, 124), (140, 52), (174, 28), (216, 24), (206, 48), (222, 124)], INK, a=2.0))
    o.append(shape(w, [(66, 128), (124, 114), (174, 112), (232, 116), (284, 130), (230, 140), (110, 140)], INK, a=2.0))
    o.append(ink(w, [(126, 110), (176, 106), (222, 110)], 6, MAGENTA, 1.2))
    return "".join(o)


# ---------- supporting cast (same line + color language) ----------
def baker(seed=300):
    w = Wob(seed)
    o = []
    o.append(ink(w, [(124, 440), (120, 500)], 5)); o.append(ink(w, [(168, 440), (172, 500)], 5))
    o.append(shape(w, [(120, 500), (96, 504), (98, 514), (126, 514)], INK, lw=3))
    o.append(shape(w, [(172, 500), (198, 504), (196, 514), (168, 514)], INK, lw=3))
    o.append(shape(w, [(110, 212), (182, 212), (232, 330), (222, 440), (70, 440), (60, 330)], BRICK, a=2.6))
    o.append(shape(w, [(116, 270), (176, 270), (196, 440), (96, 440)], PAPER, lw=4, a=2))
    o.append(ink(w, [(112, 230), (72, 300), (82, 350)], 5))
    o.append(ink(w, [(182, 230), (230, 290), (264, 262)], 5))
    o.append(shape(w, circle_pts((290, 248), 34, 8, 0.32), "#D9A25F", lw=4, a=1.4))  # loaf
    o.append(shape(w, circle_pts((146, 160), 40, 11, 1.0), PAPER, lw=5, a=1.8, off=(2, 2)))
    o.append(shape(w, circle_pts((146, 108), 20, 8, 1.0), "#5B3A29", lw=4, a=1.4))  # bun
    o.append(dot((132, 158), 4)); o.append(dot((160, 158), 4))
    o.append(ink(w, [(132, 176), (146, 186), (160, 176)], 3))
    o.append(ink(w, [(112, 168), (120, 168)], 4, "#E8503A")); o.append(ink(w, [(172, 168), (180, 168)], 4, "#E8503A"))
    return "".join(o)


def barber(seed=400):
    w = Wob(seed)
    o = []
    o.append(ink(w, [(122, 440), (118, 600)], 5)); o.append(ink(w, [(150, 440), (156, 600)], 5))
    o.append(shape(w, [(118, 600), (92, 604), (94, 614), (124, 614)], INK, lw=3))
    o.append(shape(w, [(156, 600), (184, 604), (186, 614), (152, 614)], INK, lw=3))
    o.append(shape(w, [(104, 224), (168, 224), (176, 440), (98, 440)], GREEN, a=2.2))
    for y in (270, 320, 370, 420):
        o.append(ink(w, [(104, y), (170, y)], 4, PAPER, 1.2))
    o.append(ink(w, [(106, 238), (72, 330), (68, 396)], 5))
    o.append(ink(w, [(170, 238), (204, 310), (232, 290)], 5))
    o.append(ink(w, [(232, 290), (262, 262)], 3.5)); o.append(ink(w, [(232, 290), (264, 296)], 3.5))
    o.append(shape(w, circle_pts((136, 172), 32, 10, 1.1), PAPER, lw=5, a=1.8, off=(2, 2)))
    o.append(dot((124, 168), 3.8)); o.append(dot((148, 168), 3.8))
    o.append(ink(w, [(114, 184), (126, 178), (136, 184), (146, 178), (158, 184)], 4))
    o.append(ink(w, [(112, 146), (136, 134), (160, 146)], 6))
    return "".join(o)


def kid(color, seed):
    w = Wob(seed)
    o = []
    o.append(ink(w, [(46, 150), (44, 196)], 4)); o.append(ink(w, [(64, 150), (66, 196)], 4))
    o.append(shape(w, [(55, 80), (86, 160), (24, 160)], color, a=1.6, lw=4))
    o.append(ink(w, [(40, 112), (14, 150)], 4)); o.append(ink(w, [(70, 112), (98, 150)], 4))
    o.append(shape(w, circle_pts((55, 54), 24, 9, 1.0), PAPER, lw=4, a=1.4, off=(2, 2)))
    o.append(dot((47, 52), 3)); o.append(dot((63, 52), 3))
    o.append(ink(w, [(47, 64), (55, 70), (63, 64)], 2.6))
    return "".join(o)


def kids():
    parts = []
    for i, c in enumerate(["#4CAF50", "#2E7BD6", "#B04FC0", "#E8503A"]):
        parts.append(f'<g transform="translate({i*120} {(i%2)*10})">{kid(c, 500+i)}</g>')
    return "".join(parts)


# ---------- file writers ----------
def svg(width, height, body, bg=None):
    bgr = f'<rect width="{width}" height="{height}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}">{bgr}{body}</svg>')


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


EXPRS = ["neutral", "excited", "scared", "proud", "ashamed", "resolute", "surprised", "crying"]


def main():
    write("viko.svg", svg(360, 810, viko("neutral")))
    write("viko-raise-sword.svg", svg(360, 900, f'<g transform="translate(0 100)">{viko("excited", pose="raise")}</g>'))
    for ex in EXPRS:
        write(f"viko-face-{ex}.svg", svg(360, 810, viko(ex)))
    write("zago.svg", svg(340, 600, f'<g transform="translate(0 10)">{zago("smirk")}</g>'))
    write("baker.svg", svg(340, 540, baker()))
    write("barber.svg", svg(300, 640, barber()))
    write("town-kids.svg", svg(480, 220, kids()))

    heads = []
    for i, ex in enumerate(EXPRS):
        col, row = i % 4, i // 4
        tx, ty = 440 + col * 190, 20 + row * 190
        heads.append(f'<svg x="{tx}" y="{ty}" width="180" height="180" viewBox="86 76 188 188" overflow="hidden">'
                     f'<rect x="86" y="76" width="188" height="188" fill="#FBE0A0"/>{viko(ex, sword=False)}</svg>')
    sheet = (f'<g transform="translate(20 10)">{viko("neutral")}</g>' + "".join(heads) +
             f'<g transform="translate(450 410) scale(0.72)">{zago("smirk")}</g>'
             f'<g transform="translate(730 410) scale(0.66)">{baker()}</g>'
             f'<g transform="translate(960 400) scale(0.62)">{barber()}</g>')
    write("character-sheet.svg", svg(1230, 880, sheet, bg=BG_ORANGE))

    line_up = (f'<g transform="translate(20 20)">{viko("neutral")}</g>'
               f'<g transform="translate(400 230)">{zago("smirk")}</g>'
               f'<g transform="translate(750 270)">{baker()}</g>'
               f'<g transform="translate(1060 170)">{barber()}</g>'
               f'<g transform="translate(1340 590)">{kids()}</g>')
    write("lineup.svg", svg(1840, 840, line_up, bg=BG_ORANGE))


if __name__ == "__main__":
    main()
