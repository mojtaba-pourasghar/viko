#!/usr/bin/env python3
"""Generates the reusable SVG character set for the Viko series.

Run:  python3 tools/make_characters.py
Output: assets/characters/*.svg  (and a combined lineup)

All characters are original designs: flat cut-out shapes, slightly uneven
hand-cut edges, thin stick limbs, saturated flat colors, no gradients.
Colors are defined once here so every episode uses identical designs.
"""
import math
import os
import random

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "characters")

# ---------- locked palette ----------
INK = "#1B1B1F"
SKIN = "#F0BE94"
SKIN_DK = "#D9A074"
CREAM = "#F6EBD0"
VIKO_CAPE = "#F28C28"
VIKO_CAPE_DK = "#D4701A"
VIKO_LINING = "#1F9E9A"
VIKO_HAT = "#2B3A8C"
VIKO_HAT_BAND = "#F4C542"
TROUSER = "#5B3A29"
BOOT = "#C27C3C"
WOOD = "#E3B778"
WOOD_DK = "#B88A4A"
ZAGO_CLOAK = "#3A3A40"
ZAGO_LINING = "#C2185B"
ZAGO_HAT = "#16161A"
APRON = "#F6EBD0"
BAKER_DRESS = "#B3472E"
BARBER_VEST = "#2E7D6B"


def jitter(points, amt=2.2, seed=1):
    rnd = random.Random(seed)
    return [(x + rnd.uniform(-amt, amt), y + rnd.uniform(-amt, amt)) for x, y in points]


def poly(points, fill, seed=1, amt=2.2, stroke=None, sw=0):
    pts = jitter(points, amt, seed)
    s = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    st = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ""
    return f'<polygon points="{s}" fill="{fill}"{st}/>'


def line(p1, p2, w, color, cap="round"):
    return (f'<line x1="{p1[0]}" y1="{p1[1]}" x2="{p2[0]}" y2="{p2[1]}" '
            f'stroke="{color}" stroke-width="{w}" stroke-linecap="{cap}"/>')


def pline(points, w, color, fill="none"):
    s = " ".join(f"{x},{y}" for x, y in points)
    return (f'<polyline points="{s}" fill="{fill}" stroke="{color}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def circle(c, r, fill):
    return f'<circle cx="{c[0]}" cy="{c[1]}" r="{r}" fill="{fill}"/>'


def ellipse(c, rx, ry, fill, rot=0):
    return (f'<ellipse cx="{c[0]}" cy="{c[1]}" rx="{rx}" ry="{ry}" fill="{fill}" '
            f'transform="rotate({rot} {c[0]} {c[1]})"/>')


def path(d, fill="none", stroke=None, sw=0):
    st = f' stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{st}/>'


# ---------- faces ----------
def viko_face(expr, cx=180, cy=165):
    """Dot eyes, tiny nose, line mouth. Expressions: neutral, excited,
    scared, proud, ashamed, resolute, surprised."""
    e = []
    ex1, ex2, ey = cx - 15, cx + 15, cy - 4
    nose = ellipse((cx, cy + 8), 4, 5, SKIN_DK)
    if expr == "neutral":
        e += [circle((ex1, ey), 6.5, INK), circle((ex2, ey), 6.5, INK), nose,
              path(f"M{cx-9} {cy+22} L{cx+9} {cy+22}", stroke=INK, sw=3)]
    elif expr == "excited":
        e += [circle((ex1, ey), 7, INK), circle((ex2, ey), 7, INK),
              circle((ex1 + 2, ey - 2), 2, "#fff"), circle((ex2 + 2, ey - 2), 2, "#fff"), nose,
              path(f"M{cx-13} {cy+18} Q{cx} {cy+38} {cx+13} {cy+18} Z", fill=INK)]
    elif expr == "scared":
        e += [circle((ex1, ey), 8, "#fff"), circle((ex2, ey), 8, "#fff"),
              circle((ex1, ey + 1), 2.8, INK), circle((ex2, ey + 1), 2.8, INK), nose,
              path(f"M{ex1-8} {ey-13} L{ex1+6} {ey-17}", stroke=INK, sw=3),
              path(f"M{ex2-6} {ey-17} L{ex2+8} {ey-13}", stroke=INK, sw=3),
              path(f"M{cx-12} {cy+26} Q{cx-6} {cy+18} {cx} {cy+26} Q{cx+6} {cy+34} {cx+12} {cy+26}", stroke=INK, sw=3)]
    elif expr == "proud":
        e += [path(f"M{ex1-6} {ey} Q{ex1} {ey-6} {ex1+6} {ey}", stroke=INK, sw=3.5),
              path(f"M{ex2-6} {ey} Q{ex2} {ey-6} {ex2+6} {ey}", stroke=INK, sw=3.5), nose,
              path(f"M{cx-11} {cy+20} Q{cx} {cy+30} {cx+11} {cy+20}", stroke=INK, sw=3)]
    elif expr == "ashamed":
        e += [circle((ex1, ey + 3), 5, INK), circle((ex2, ey + 3), 5, INK), nose,
              path(f"M{ex1-8} {ey-8} L{ex1+6} {ey-12}", stroke=INK, sw=3),
              path(f"M{ex2-6} {ey-12} L{ex2+8} {ey-8}", stroke=INK, sw=3),
              path(f"M{cx-9} {cy+26} Q{cx} {cy+18} {cx+9} {cy+26}", stroke=INK, sw=3),
              ellipse((cx - 28, cy + 12), 8, 5, "#E8806A"), ellipse((cx + 28, cy + 12), 8, 5, "#E8806A")]
    elif expr == "resolute":
        e += [circle((ex1, ey), 5.5, INK), circle((ex2, ey), 5.5, INK), nose,
              path(f"M{ex1-8} {ey-10} L{ex1+7} {ey-7}", stroke=INK, sw=3.5),
              path(f"M{ex2-7} {ey-7} L{ex2+8} {ey-10}", stroke=INK, sw=3.5),
              path(f"M{cx-10} {cy+22} L{cx+10} {cy+20}", stroke=INK, sw=3.5)]
    elif expr == "surprised":
        e += [circle((ex1, ey), 7.5, "#fff"), circle((ex2, ey), 7.5, "#fff"),
              circle((ex1, ey), 3, INK), circle((ex2, ey), 3, INK), nose,
              ellipse((cx, cy + 25), 6, 8, INK)]
    return "".join(e)


# ---------- Viko ----------
def viko(expr="neutral", hat_drop=0, sword=True, pose="stand"):
    """Local box ~ 360 x 790. Head centre (180,165). Very tall, very thin."""
    g = []
    # cape back (teal lining visible at the edges)
    g.append(poly([(138, 215), (222, 215), (330, 690), (30, 690)], VIKO_LINING, seed=3))
    # legs (thin sticks)
    g.append(line((172, 430), (160, 708), 15, TROUSER))
    g.append(line((190, 430), (204, 708), 15, TROUSER))
    # boots
    g.append(poly([(142, 700), (170, 696), (172, 728), (118, 732)], BOOT, seed=5))
    g.append(poly([(194, 696), (220, 700), (246, 732), (196, 728)], BOOT, seed=6))
    # shirt / torso between cape panels
    g.append(poly([(160, 215), (200, 215), (196, 440), (164, 440)], CREAM, seed=7, amt=1.5))
    # cape panels (front)
    g.append(poly([(134, 216), (170, 216), (166, 560), (150, 650), (46, 672), (86, 470)],
                  VIKO_CAPE, seed=8))
    g.append(poly([(226, 216), (190, 216), (194, 560), (210, 650), (314, 672), (274, 470)],
                  VIKO_CAPE, seed=9))
    # pleats
    for x1, x2 in [(120, 100), (140, 126), (96, 74), (240, 260), (220, 234), (264, 288)]:
        g.append(line((x1, 300), (x2, 640), 4, VIKO_CAPE_DK))
    # collar clasp
    g.append(circle((180, 222), 7, VIKO_HAT_BAND))
    # arms (thin sticks, skin colored hands)
    g.append(pline([(140, 236), (104, 330), (92, 420)], 11, SKIN_DK))
    g.append(circle((90, 428), 10, SKIN))
    if pose == "stand":
        g.append(pline([(220, 236), (262, 330), (270, 410)], 11, SKIN_DK))
        g.append(circle((271, 418), 10, SKIN))
        if sword:
            # wooden toy sword held low, point down-right
            g.append(poly([(262, 404), (280, 404), (294, 590), (268, 590)], WOOD, seed=11, amt=1.5))
            g.append(line((272, 430), (276, 580), 2, WOOD_DK))
            g.append(line((279, 440), (284, 570), 2, WOOD_DK))
            g.append(poly([(244, 396), (298, 396), (298, 410), (244, 410)], WOOD_DK, seed=12, amt=1.2))
    elif pose == "raise":
        g.append(pline([(220, 236), (270, 190), (300, 120)], 11, SKIN_DK))
        g.append(circle((302, 112), 10, SKIN))
        if sword:
            g.append(poly([(292, 110), (312, 110), (326, -60), (300, -60)], WOOD, seed=13, amt=1.5))
            g.append(poly([(272, 100), (332, 100), (332, 114), (272, 114)], WOOD_DK, seed=14, amt=1.2))
    # neck + head
    g.append(line((180, 195), (180, 220), 12, SKIN_DK))
    g.append(poly([(142, 150), (150, 118), (210, 118), (220, 150), (214, 186), (180, 204), (146, 186)],
                  SKIN, seed=15, amt=1.5))
    g.append(viko_face(expr))
    # hat (huge brim). hat_drop pushes the hat over the eyes.
    d = hat_drop
    g.append(poly([(30, 126 + d), (110, 112 + d), (250, 112 + d), (330, 126 + d),
                   (300, 146 + d), (60, 146 + d)], VIKO_HAT, seed=17, amt=2.5))
    g.append(poly([(112, 118 + d), (126, 30 + d), (234, 30 + d), (250, 118 + d)], VIKO_HAT, seed=18, amt=2))
    g.append(poly([(113, 104 + d), (247, 104 + d), (250, 120 + d), (110, 120 + d)], VIKO_HAT_BAND, seed=19, amt=1.2))
    return "".join(g)


# ---------- Zago ----------
def zago(expr="smirk"):
    """Shorter and wider rival. Local box ~ 340 x 560."""
    g = []
    g.append(poly([(100, 190), (240, 190), (310, 530), (30, 530)], ZAGO_LINING, seed=21))
    g.append(line((150, 400), (142, 520), 22, "#2A2A2E"))
    g.append(line((190, 400), (198, 520), 22, "#2A2A2E"))
    g.append(poly([(116, 510), (156, 506), (158, 546), (92, 548)], "#0F0F12", seed=22))
    g.append(poly([(184, 506), (224, 510), (250, 548), (182, 546)], "#0F0F12", seed=23))
    g.append(poly([(100, 190), (168, 190), (158, 430), (130, 520), (40, 530), (62, 380)], ZAGO_CLOAK, seed=24))
    g.append(poly([(240, 190), (172, 190), (182, 430), (210, 520), (300, 530), (278, 380)], ZAGO_CLOAK, seed=25))
    g.append(line((104, 210), (66, 300), 16, "#2A2A2E"))
    g.append(line((236, 210), (274, 300), 16, "#2A2A2E"))
    g.append(circle((62, 308), 11, SKIN))
    g.append(circle((278, 308), 11, SKIN))
    # head
    g.append(poly([(118, 128), (128, 100), (212, 100), (224, 128), (216, 170), (170, 192), (124, 170)],
                  SKIN, seed=26, amt=1.5))
    # eyes (narrow, sly)
    g.append(path("M138 134 Q150 126 162 134 Q150 138 138 134 Z", fill=INK))
    g.append(path("M178 134 Q190 126 202 134 Q190 138 178 134 Z", fill=INK))
    g.append(path("M134 122 L164 128", stroke=INK, sw=4))
    g.append(path("M176 128 L206 120", stroke=INK, sw=4))
    g.append(ellipse((170, 148), 5, 6, SKIN_DK))
    # mustache + crooked smirk
    g.append(path("M144 158 Q170 150 196 158", stroke=INK, sw=5))
    if expr == "smirk":
        g.append(path("M150 172 Q172 176 198 164", stroke=INK, sw=3.5))
    elif expr == "angry":
        g.append(path("M148 174 L196 170", stroke=INK, sw=4))
    elif expr == "surprised":
        g.append(ellipse((172, 174), 7, 9, INK))
    # black pointed hat with wide brim
    g.append(poly([(40, 112), (110, 98), (230, 98), (300, 112), (270, 128), (70, 128)], ZAGO_HAT, seed=27, amt=2.5))
    g.append(poly([(120, 104), (140, 20), (196, 6), (236, 14), (214, 36), (222, 104)], ZAGO_HAT, seed=28, amt=2))
    g.append(poly([(122, 92), (220, 92), (222, 106), (120, 106)], ZAGO_LINING, seed=29, amt=1.2))
    return "".join(g)


# ---------- supporting cast ----------
def baker():
    g = []
    g.append(poly([(70, 200), (200, 200), (230, 440), (40, 440)], BAKER_DRESS, seed=31))
    g.append(poly([(88, 250), (182, 250), (200, 440), (70, 440)], APRON, seed=32))
    g.append(line((110, 440), (106, 520), 14, SKIN_DK))
    g.append(line((160, 440), (164, 520), 14, SKIN_DK))
    g.append(poly([(88, 516), (122, 514), (126, 540), (76, 542)], TROUSER, seed=33))
    g.append(poly([(148, 514), (182, 516), (194, 542), (144, 540)], TROUSER, seed=34))
    g.append(pline([(78, 224), (50, 300), (66, 340)], 11, SKIN_DK))
    g.append(pline([(192, 224), (236, 280), (270, 250)], 11, SKIN_DK))
    g.append(poly([(236, 236), (330, 222), (336, 246), (244, 262)], "#D9A25F", seed=35, amt=1.5))  # loaf
    g.append(circle((136, 150), 46, SKIN))
    g.append(circle((136, 88), 26, "#5B3A29"))  # bun
    g.append(poly([(92, 130), (136, 96), (182, 130), (180, 112), (136, 84), (94, 112)], "#5B3A29", seed=36))
    g.append(circle((120, 150), 5, INK))
    g.append(circle((152, 150), 5, INK))
    g.append(ellipse((104, 168), 9, 6, "#E8806A"))
    g.append(ellipse((168, 168), 9, 6, "#E8806A"))
    g.append(path("M120 176 Q136 190 152 176", stroke=INK, sw=3))
    return "".join(g)


def barber():
    g = []
    g.append(line((118, 420), (112, 600), 14, TROUSER))
    g.append(line((148, 420), (156, 600), 14, TROUSER))
    g.append(poly([(88, 592), (122, 590), (126, 620), (74, 622)], "#2A2A2E", seed=41))
    g.append(poly([(142, 590), (176, 592), (190, 622), (138, 620)], "#2A2A2E", seed=42))
    g.append(poly([(100, 200), (166, 200), (172, 430), (96, 430)], BARBER_VEST, seed=43))
    for y in range(240, 430, 40):
        g.append(line((102, y), (168, y), 5, CREAM))
    g.append(pline([(98, 216), (66, 320), (62, 380)], 10, SKIN_DK))
    g.append(pline([(168, 216), (200, 300), (230, 280)], 10, SKIN_DK))
    g.append(line((226, 262), (260, 236), 4, "#B9B9C0"))  # scissors
    g.append(line((226, 262), (262, 270), 4, "#B9B9C0"))
    g.append(poly([(100, 120), (112, 92), (156, 92), (168, 120), (162, 176), (133, 196), (106, 176)],
                  SKIN, seed=44, amt=1.5))
    g.append(circle((120, 136), 4.5, INK))
    g.append(circle((148, 136), 4.5, INK))
    g.append(path("M106 158 Q114 150 130 158 Q146 150 158 158", stroke=INK, sw=5))  # mustache
    g.append(path("M120 170 Q134 176 146 170", stroke=INK, sw=3))
    g.append(poly([(98, 104), (110, 84), (158, 84), (170, 104), (160, 98), (110, 98)], "#3A2A22", seed=45))
    return "".join(g)


def kid(color, scarf):
    g = []
    g.append(line((46, 150), (44, 200), 8, TROUSER))
    g.append(line((64, 150), (66, 200), 8, TROUSER))
    g.append(poly([(26, 82), (84, 82), (92, 160), (18, 160)], color, seed=51))
    g.append(poly([(30, 80), (80, 80), (82, 96), (28, 96)], scarf, seed=52, amt=1))
    g.append(line((26, 100), (6, 150), 6, SKIN_DK))
    g.append(line((84, 100), (104, 150), 6, SKIN_DK))
    g.append(circle((55, 52), 28, SKIN))
    g.append(circle((46, 52), 3.8, INK))
    g.append(circle((64, 52), 3.8, INK))
    g.append(path("M46 66 Q55 74 64 66", stroke=INK, sw=2.5))
    g.append(poly([(28, 40), (55, 22), (82, 40), (74, 34), (55, 28), (36, 34)], "#5B3A29", seed=53, amt=1))
    return "".join(g)


def kids():
    parts = []
    for i, (c, s) in enumerate([("#6AA84F", "#E8806A"), ("#4A86C5", "#F4C542"),
                                ("#B66DBF", "#1F9E9A"), ("#E0A030", "#C2185B")]):
        parts.append(f'<g transform="translate({i*120} {(i%2)*10})">{kid(c, s)}</g>')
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


def main():
    BG = "#F6D9A0"
    # individual transparent assets (reusable in every episode)
    write("viko.svg", svg(360, 790, viko("neutral", sword=True)))
    write("viko-raise-sword.svg", svg(360, 880, f'<g transform="translate(0 70)">{viko("excited", pose="raise")}</g>'))
    for ex in ["neutral", "excited", "scared", "proud", "ashamed", "resolute", "surprised"]:
        write(f"viko-face-{ex}.svg", svg(360, 790, viko(ex)))
    write("zago.svg", svg(340, 590, f'<g transform="translate(0 30)">{zago("smirk")}</g>'))
    write("baker.svg", svg(340, 560, baker()))
    write("barber.svg", svg(300, 640, barber()))
    write("town-kids.svg", svg(480, 220, kids()))

    # character sheet: Viko full + 7 expression heads (zoomed)
    heads = []
    exprs = ["neutral", "excited", "scared", "proud", "ashamed", "resolute", "surprised"]
    for i, ex in enumerate(exprs):
        col, row = i % 4, i // 4
        tx, ty = 440 + col * 190, 20 + row * 190
        heads.append(f'<svg x="{tx}" y="{ty}" width="180" height="180" viewBox="96 96 168 168" overflow="hidden">'
                     f'<rect x="96" y="96" width="168" height="168" fill="#FBE9C2"/>{viko(ex, sword=False)}</svg>')
    sheet = (f'<g transform="translate(20 10)">{viko("neutral")}</g>' + "".join(heads) +
             f'<g transform="translate(440 420) scale(0.7)">{zago("smirk")}</g>'
             f'<g transform="translate(720 420) scale(0.62)">{baker()}</g>'
             f'<g transform="translate(920 400) scale(0.62)">{barber()}</g>')
    write("character-sheet.svg", svg(1220, 880, sheet, bg=BG))

    # lineup for height comparison
    line_up = (f'<g transform="translate(20 40)">{viko("neutral")}</g>'
               f'<g transform="translate(400 250)">{zago("smirk")}</g>'
               f'<g transform="translate(750 230)">{baker()}</g>'
               f'<g transform="translate(1040 150)">{barber()}</g>'
               f'<g transform="translate(1320 590)">{kids()}</g>')
    write("lineup.svg", svg(1840, 840, line_up, bg=BG))


if __name__ == "__main__":
    main()
