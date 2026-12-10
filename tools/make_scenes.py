#!/usr/bin/env python3
"""Original scene illustrations for the Viko series, built from the locked
character set. Same language: thin brown line, flat color, faceless figures.

Run:  python3 tools/make_scenes.py
Output: assets/scenes/*.svg
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import make_characters as mc  # noqa: E402
from make_characters import Wob, ink, shape, ell_pts, INK  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "scenes")


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}" height="{h}">{body}</svg>')


def place(inner, x, y, s=1.0):
    return f'<g transform="translate({x} {y}) scale({s})">{inner}</g>'


def house(w, x, ground, wd, ht, wall, roof, seed_off=0):
    o = []
    top = ground - ht
    o.append(shape(w, [(x, ground), (x + wd, ground), (x + wd, top), (x, top)], wall, a=1.6, crisp=True))
    o.append(shape(w, [(x - 10, top), (x + wd / 2, top - wd * 0.42), (x + wd + 10, top)], roof, a=1.6, crisp=True))
    # door and two windows
    o.append(shape(w, [(x + wd * 0.42, ground), (x + wd * 0.42, ground - ht * 0.38),
                       (x + wd * 0.62, ground - ht * 0.38), (x + wd * 0.62, ground)], "#9C6B45", a=1.0, lw=3, crisp=True))
    for wx in (x + wd * 0.12, x + wd * 0.72):
        o.append(shape(w, [(wx, top + ht * 0.28), (wx + wd * 0.16, top + ht * 0.28),
                           (wx + wd * 0.16, top + ht * 0.5), (wx, top + ht * 0.5)], "#F3E3C0", a=0.8, lw=3, crisp=True))
    return "".join(o)


def clock_tower(w, x, ground):
    o = []
    o.append(shape(w, [(x, ground), (x + 110, ground), (x + 100, ground - 360), (x + 10, ground - 360)],
                   "#E2BC8A", a=1.6, crisp=True))
    o.append(shape(w, [(x - 10, ground - 360), (x + 55, ground - 450), (x + 120, ground - 360)],
                   "#B9795A", a=1.6, crisp=True))
    cx, cy = x + 55, ground - 290
    o.append(shape(w, ell_pts((cx, cy), 36, 36, 20), "#FFFFFF", a=1.2))
    # stopped hands (the clock never moves)
    o.append(ink(w, [(cx, cy), (cx, cy - 24)], 3.6))
    o.append(ink(w, [(cx, cy), (cx + 16, cy + 2)], 3.6))
    return "".join(o)


def town_square():
    W, H = 1280, 720
    w = Wob(900)
    o = []
    # dull, desaturated sky and ground (the town has no color yet)
    o.append(f'<rect width="{W}" height="{H}" fill="#E9C99B"/>')
    o.append(f'<rect y="560" width="{W}" height="{H-560}" fill="#D3A56F"/>')
    o.append(ink(w, [(0, 560), (400, 556), (800, 562), (1280, 558)], 3.6))
    # identical houses, clock tower in the middle-left
    walls = ["#EBD2A8", "#E7CCA0", "#EBD2A8", "#E7CCA0"]
    for i, hx in enumerate((40, 330, 860, 1100)):
        o.append(house(w, hx, 556, 150, 150, walls[i], "#C4896A"))
    o.append(clock_tower(w, 560, 556))
    # the white line on the ground at the right edge (end of town)
    o.append(ink(w, [(1210, 600), (1210, 700)], 6, "#FFFFFF", 1.0))
    # characters on the square
    o.append(place(mc.baker(), 250, 330, 0.62))
    o.append(place(mc.barber(), 440, 330, 0.5))
    o.append(place(mc.kids(), 820, 480, 0.55))
    o.append(place(mc.viko("neutral", sword=True), 690, 180, 0.52))
    return svg(W, H, "".join(o))


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


def main():
    write("scene-01-town-square.svg", town_square())


if __name__ == "__main__":
    main()
