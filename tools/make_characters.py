#!/usr/bin/env python3
"""Reusable SVG character set for the Viko series (v3: faceless, symbol-based).

Rules (locked):
- NO faces on anyone: not humans, not animals. Heads are blank white ovals.
- Who is who is shown by SYMBOLS only: hat, body color and shape, a prop.
- Emotion is shown by MARKS around the head and body (tears, sweat drops,
  sparks, exclamation mark, motion lines) and by posture, never by a face.
- Thin dark-brown line, ellipse bodies, stick limbs, flat color fills that
  sit slightly off the outline. No shading, no gradients.

Run:  python3 tools/make_characters.py
Output: assets/characters/*.svg
"""
import math
import os
import random

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "characters")

# ---------- locked palette ----------
INK = "#3A2314"          # dark brown line
WHITE = "#FFFFFF"
MUSTARD = "#F2B01E"      # Viko body
BLUE = "#2F4FC4"         # Viko hat
BOOT = "#D2691E"
WOOD = "#EBCB92"
MAGENTA = "#E0245E"      # Zago body
BLACK = "#1A1412"        # Zago hat
BRICK = "#D8472B"        # baker
GREEN = "#5BA03A"        # barber
TEAR = "#3C8DE0"
BG_YELLOW = "#FBE86B"
LINE_W = 3.6


class Wob:
    def __init__(self, seed):
        self.r = random.Random(seed)

    def pt(self, p, a):
        return (p[0] + self.r.uniform(-a, a), p[1] + self.r.uniform(-a, a))

    def path(self, pts, closed=False, a=1.6):
        """Smooth curve through the points (Catmull-Rom as cubic Bezier)
        with a very small hand-drawn wobble. No straight jagged segments."""
        pts = [self.pt(p, a * 0.3) for p in pts]
        n = len(pts)
        if closed:
            P = lambda i: pts[i % n]
        else:
            P = lambda i: pts[max(0, min(n - 1, i))]
        d = [f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"]
        for i in range(n if closed else n - 1):
            p0, p1, p2, p3 = P(i - 1), P(i), P(i + 1), P(i + 2)
            c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
            c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
            d.append(f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}")
        if closed:
            d.append("Z")
        return " ".join(d)


def _poly(self, pts, a=1.2):
    """Straight edges with real corners (hats, sword, apron), tiny wobble."""
    pts = [self.pt(p, a * 0.3) for p in pts]
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"


Wob.poly = _poly


def ell_pts(c, rx, ry, n=20, rot=0.0):
    out = []
    cr, sr = math.cos(rot), math.sin(rot)
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        out.append((c[0] + x * cr - y * sr, c[1] + x * sr + y * cr))
    return out


def shape(w, pts, fill, off=(2.5, 2.5), a=1.6, lw=LINE_W, crisp=False):
    shifted = [(x + off[0], y + off[1]) for x, y in pts]
    P = (lambda q, aa: w.poly(q, aa)) if crisp else (lambda q, aa: w.path(q, True, aa))
    s = ""
    if fill:
        s += f'<path d="{P(shifted, a)}" fill="{fill}"/>'
    s += (f'<path d="{P(pts, a)}" fill="none" stroke="{INK}" stroke-width="{lw}" '
          f'stroke-linecap="round" stroke-linejoin="round"/>')
    return s


def ink(w, pts, lw=LINE_W, color=INK, a=1.4):
    return (f'<path d="{w.path(pts, False, a)}" fill="none" stroke="{color}" stroke-width="{lw}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def head(w, c, rx=22, ry=26):
    """Blank white oval head. No face, ever."""
    return shape(w, ell_pts(c, rx, ry, 16), WHITE, off=(1.5, 1.5), a=1.2)


# ---------- emotion marks (drawn around the head, no face) ----------
def marks(w, expr, cx, cy, r=30):
    o = []
    if expr == "excited":      # sparks + exclamation
        for ang in (-150, -110, -70, -30):
            a = math.radians(ang)
            o.append(ink(w, [(cx + (r + 8) * math.cos(a), cy + (r + 8) * math.sin(a)),
                             (cx + (r + 24) * math.cos(a), cy + (r + 24) * math.sin(a))], 3))
        o.append(ink(w, [(cx + r + 14, cy - r - 4), (cx + r + 14, cy - r + 18)], 4))
        o.append(f'<circle cx="{cx + r + 14}" cy="{cy - r + 28}" r="2.6" fill="{INK}"/>')
    elif expr == "scared":     # sweat drops + shake lines
        for dx, dy in ((-r - 6, -6), (r + 8, -14), (-r - 10, 14)):
            o.append(f'<path d="M{cx+dx} {cy+dy} q-6 10 0 14 q6 -4 0 -14z" fill="{TEAR}" stroke="{INK}" stroke-width="2"/>')
        o.append(ink(w, [(cx - r - 18, cy - 24), (cx - r - 8, cy - 28)], 3))
        o.append(ink(w, [(cx + r + 8, cy - 28), (cx + r + 18, cy - 24)], 3))
    elif expr == "crying":     # tears flying out
        for dx, dy, rot in ((-r - 8, -8, -30), (-r - 22, 8, 10), (r + 8, -8, 30), (r + 22, 8, -10), (-r - 2, 24, 0), (r + 2, 24, 0)):
            o.append(f'<ellipse cx="{cx+dx}" cy="{cy+dy}" rx="3.4" ry="8" fill="{TEAR}" stroke="{INK}" stroke-width="2" transform="rotate({rot} {cx+dx} {cy+dy})"/>')
    elif expr == "surprised":  # exclamation mark above
        o.append(ink(w, [(cx, cy - r - 30), (cx, cy - r - 8)], 5))
        o.append(f'<circle cx="{cx}" cy="{cy - r + 2}" r="3" fill="{INK}"/>')
    elif expr == "proud":      # sparkle
        o.append(ink(w, [(cx + r + 8, cy - r), (cx + r + 20, cy - r - 12)], 3))
        o.append(ink(w, [(cx + r + 20, cy - r), (cx + r + 8, cy - r - 12)], 3))
    elif expr == "ashamed":    # blush strokes
        o.append(ink(w, [(cx - r - 4, cy + 2), (cx - r + 6, cy + 2)], 4, "#E8503A"))
        o.append(ink(w, [(cx + r - 6, cy + 2), (cx + r + 4, cy + 2)], 4, "#E8503A"))
        o.append(ink(w, [(cx - 14, cy - r - 14), (cx - 4, cy - r - 8)], 3))
    elif expr == "resolute":   # determination lines
        for dy in (-6, 6):
            o.append(ink(w, [(cx - r - 28, cy + dy), (cx - r - 10, cy + dy)], 3))
    elif expr == "question":
        o.append(f'<path d="M{cx-6} {cy-r-26} q12 -8 12 4 q0 8 -8 10 v6" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
        o.append(f'<circle cx="{cx-2}" cy="{cy - r + 4}" r="2.8" fill="{INK}"/>')
    return "".join(o)


# ---------- Viko: huge blue wide-brim hat, tall mustard oval body, wooden sword ----------
def viko(expr="neutral", sword=True, pose="stand", hat_drop=0, seed=100):
    w = Wob(seed)
    o = []
    hx, hy = 180, 150
    o.append(ink(w, [(176, 560), (166, 650), (160, 730)]))
    o.append(ink(w, [(190, 560), (200, 650), (208, 730)]))
    o.append(ink(w, [(160, 730), (138, 734)], 5, BOOT))
    o.append(ink(w, [(208, 730), (232, 734)], 5, BOOT))
    if sword and pose == "stand":
        o.append(shape(w, [(262, 360), (274, 356), (292, 560), (278, 566)], WOOD, lw=3, crisp=True))
        o.append(ink(w, [(250, 372), (290, 360)], 5))
    o.append(shape(w, ell_pts((184, 380), 54, 190, 28), MUSTARD, a=2.0))
    o.append(ink(w, [(140, 270), (104, 360), (96, 430)]))
    if pose == "stand":
        o.append(ink(w, [(228, 270), (258, 350), (268, 372)]))
    else:
        o.append(ink(w, [(228, 270), (270, 214), (296, 140)]))
        if sword:
            o.append(shape(w, [(288, 134), (302, 134), (314, -60), (296, -60)], WOOD, lw=3, crisp=True))
            o.append(ink(w, [(270, 128), (316, 124)], 5))
    o.append(ink(w, [(182, 178), (182, 196)], 3))
    o.append(head(w, (hx + 2, hy + 18), 21, 26))
    d = hat_drop
    o.append(shape(w, [(120, 112 + d), (132, 52 + d), (190, 42 + d), (236, 54 + d), (240, 112 + d)], BLUE, a=1.8, crisp=True))
    o.append(shape(w, [(66, 124 + d), (130, 110 + d), (200, 108 + d), (270, 114 + d), (316, 126 + d), (250, 136 + d), (120, 136 + d)], BLUE, a=1.8, crisp=True))
    o.append(ink(w, [(124, 104 + d), (182, 98 + d), (238, 104 + d)], 5, MUSTARD, 1.0))
    o.append(marks(w, expr, hx + 2, hy + 18, 26))
    return "".join(o)


# ---------- Zago: shorter, wider; black pointed hat; magenta cone body ----------
def zago(expr="neutral", seed=200):
    w = Wob(seed)
    o = []
    o.append(ink(w, [(150, 400), (146, 450), (138, 490)], 4.2))
    o.append(ink(w, [(196, 400), (200, 450), (208, 490)], 4.2))
    o.append(ink(w, [(138, 490), (112, 494)], 5, BLACK)); o.append(ink(w, [(208, 490), (236, 494)], 5, BLACK))
    o.append(shape(w, [(172, 200), (230, 400), (172, 412), (114, 400)], MAGENTA, a=2.0))
    o.append(ink(w, [(124, 238), (96, 300), (88, 346)]))
    o.append(ink(w, [(222, 238), (252, 296), (262, 340)]))
    o.append(ink(w, [(172, 184), (172, 204)], 3))
    o.append(head(w, (172, 160), 24, 28))
    o.append(shape(w, [(128, 124), (146, 70), (176, 44), (212, 36), (204, 62), (222, 124)], BLACK, a=1.6, crisp=True))
    o.append(shape(w, [(86, 128), (130, 116), (176, 114), (224, 118), (262, 130), (216, 142), (130, 142)], BLACK, a=1.6, crisp=True))
    o.append(ink(w, [(132, 110), (176, 106), (218, 110)], 5, MAGENTA, 1.0))
    o.append(marks(w, expr, 172, 160, 28))
    return "".join(o)


# ---------- supporting cast ----------
def baker(seed=300):
    """Symbols: round red body with a white apron half, bun on top, a loaf."""
    w = Wob(seed)
    o = []
    o.append(ink(w, [(150, 360), (146, 420)])); o.append(ink(w, [(190, 360), (194, 420)]))
    o.append(shape(w, ell_pts((170, 300), 70, 78, 24), BRICK, a=2.0))
    o.append(shape(w, [(120, 310), (220, 310), (214, 370), (126, 370)], WHITE, a=1.4, crisp=True))
    o.append(ink(w, [(110, 250), (68, 300), (74, 340)]))
    o.append(ink(w, [(230, 250), (270, 276), (300, 262)]))
    o.append(shape(w, ell_pts((318, 254), 30, 11, 10, -0.25), "#D9A25F", a=1.0, lw=3))
    o.append(head(w, (170, 188), 22, 25))
    o.append(shape(w, ell_pts((170, 152), 13, 11, 8), "#6B4026", a=1.0, lw=3))
    return "".join(o)


def barber(seed=400):
    """Symbols: tall green striped oval body, scissors."""
    w = Wob(seed)
    o = []
    o.append(ink(w, [(150, 470), (146, 560)])); o.append(ink(w, [(176, 470), (182, 560)]))
    o.append(shape(w, ell_pts((164, 330), 42, 150, 26), GREEN, a=1.8))
    for y in (230, 280, 330, 380):
        o.append(ink(w, [(128, y), (200, y)], 3.2, WHITE, 0.8))
    o.append(ink(w, [(128, 220), (96, 300), (94, 366)]))
    o.append(ink(w, [(198, 220), (230, 290), (258, 270)]))
    o.append(ink(w, [(258, 270), (290, 244)], 3)); o.append(ink(w, [(258, 270), (292, 276)], 3))
    o.append(ink(w, [(164, 162), (164, 182)], 3))
    o.append(head(w, (164, 138), 20, 24))
    o.append(ink(w, [(148, 110), (164, 100), (180, 110)], 4))
    return "".join(o)


def kid(color, seed):
    w = Wob(seed)
    o = []
    o.append(ink(w, [(48, 130), (44, 176)], 3)); o.append(ink(w, [(62, 130), (66, 176)], 3))
    o.append(shape(w, ell_pts((55, 100), 20, 38, 18), color, a=1.2, lw=3))
    o.append(ink(w, [(38, 84), (12, 124)], 3)); o.append(ink(w, [(72, 84), (98, 124)], 3))
    o.append(head(w, (55, 48), 16, 19))
    return "".join(o)


def kids():
    parts = []
    for i, c in enumerate(["#5BA03A", "#3C8DE0", "#A655C9", "#E8503A"]):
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


EXPRS = ["neutral", "excited", "scared", "proud", "ashamed", "resolute", "surprised", "crying", "question"]


def main():
    write("viko.svg", svg(360, 760, viko("neutral")))
    write("viko-raise-sword.svg", svg(360, 840, f'<g transform="translate(0 90)">{viko("excited", pose="raise")}</g>'))
    for ex in EXPRS:
        write(f"viko-mark-{ex}.svg", svg(360, 760, viko(ex)))
    write("zago.svg", svg(340, 520, zago()))
    write("baker.svg", svg(380, 440, baker()))
    write("barber.svg", svg(320, 580, barber()))
    write("town-kids.svg", svg(480, 220, kids()))

    cells = []
    for i, ex in enumerate(EXPRS):
        col, row = i % 3, i // 3
        tx, ty = 420 + col * 230, 20 + row * 220
        cells.append(f'<svg x="{tx}" y="{ty}" width="210" height="200" viewBox="60 20 240 220" overflow="hidden">'
                     f'<rect x="60" y="20" width="240" height="220" fill="#FFF6B8"/>{viko(ex, sword=False)}</svg>')
    sheet = (f'<g transform="translate(20 20)">{viko("neutral")}</g>' + "".join(cells) +
             f'<g transform="translate(420 700) scale(0.9)">{zago()}</g>'
             f'<g transform="translate(700 720) scale(0.8)">{baker()}</g>'
             f'<g transform="translate(980 700) scale(0.7)">{barber()}</g>')
    write("character-sheet.svg", svg(1220, 1180, sheet, bg=BG_YELLOW))

    line_up = (f'<g transform="translate(20 20)">{viko("neutral")}</g>'
               f'<g transform="translate(400 240)">{zago()}</g>'
               f'<g transform="translate(750 320)">{baker()}</g>'
               f'<g transform="translate(1100 180)">{barber()}</g>'
               f'<g transform="translate(1380 520)">{kids()}</g>')
    write("lineup.svg", svg(1880, 800, line_up, bg=BG_YELLOW))


if __name__ == "__main__":
    main()
