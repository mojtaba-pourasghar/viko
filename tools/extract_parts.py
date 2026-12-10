#!/usr/bin/env python3
"""Cut rig parts out of the approved sheets (white background -> transparent)."""
import cv2, numpy as np, os
R = os.path.join(os.path.dirname(__file__), "..", "art")
def cut(src, box, out, pad=6):
    im = cv2.imread(os.path.join(R, src))
    x, y, w, h = box
    x0, y0 = max(0, x-pad), max(0, y-pad)
    c = im[y0:y+h+pad, x0:x+w+pad].copy()
    c = cv2.copyMakeBorder(c, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    mask = (c.min(axis=2) > 246).astype(np.uint8)
    # background = white region connected to the border
    ff = mask.copy(); h2, w2 = ff.shape
    flood = np.zeros((h2+2, w2+2), np.uint8)
    cv2.floodFill(ff, flood, (0, 0), 2)
    bg = (ff == 2).astype(np.uint8)
    bg = cv2.erode(bg, np.ones((3, 3), np.uint8))
    a = 1.0 - cv2.GaussianBlur(bg.astype(np.float32), (0, 0), 0.8)
    rgba = np.dstack([c, (a*255).astype(np.uint8)])
    ys, xs = np.where(rgba[..., 3] > 8)
    rgba = rgba[ys.min():ys.max()+1, xs.min():xs.max()+1]
    os.makedirs(os.path.dirname(os.path.join(R, out)), exist_ok=True)
    cv2.imwrite(os.path.join(R, out), rgba)
    return rgba.shape
S = "reference/viko-sheets/viko-front-pieces.png"
for name, box in {"hat": (62, 23, 889, 390), "head": (992, 23, 443, 453), "body": (1506, 41, 308, 494),
                  "sword": (1579, 561, 156, 445), "boot": (903, 905, 183, 106), "hand": (146, 872, 103, 100)}.items():
    print(name, cut(S, box, f"rig/viko/{name}.png"))

# ---- secondary characters and props (whole sprites) ----
OT = "reference/characters-others/"
for n, (src, box) in {
    "baker-walk": (OT + "baker-poses.png", (737, 23, 357, 493)),
    "baker-idle": (OT + "baker-poses.png", (129, 16, 330, 501)),
    "barber": (OT + "barber-side-poses.png", (82, 146, 256, 607)),
    "kid0": (OT + "town-kids.png", (65, 68, 243, 447)), "kid1": (OT + "town-kids.png", (379, 75, 245, 444)),
    "kid2": (OT + "town-kids.png", (683, 79, 246, 440)), "kid3": (OT + "town-kids.png", (985, 78, 246, 441)),
    "kid4": (OT + "town-kids.png", (1289, 78, 247, 442)), "kid5": (OT + "town-kids.png", (1601, 79, 245, 441)),
}.items():
    cut(src, box, f"rig/others/{n}.png")
P = "episode-01/props/"
for n, (src, box) in {"backpack": (P + "prop-backpack.png", (502, 65, 913, 970)),
                      "backpack-side": (P + "prop-backpack-side.png", (485, 140, 1016, 778)),
                      "rope": (P + "prop-rope-teapot-ladder.png", (54, 354, 523, 516)),
                      "teapot": (P + "prop-rope-teapot-ladder.png", (625, 261, 682, 532)),
                      "ladder": (P + "prop-rope-teapot-ladder.png", (1307, 95, 567, 870))}.items():
    cut(src, box, f"rig/props/{n}.png")

# props: any near-white pixel is a hole (rope centre, ladder gaps, strap loops) -> transparent
import glob
for _p in glob.glob(os.path.join(R, "rig/props/*.png")):
    _im = cv2.imread(_p, -1)
    _w = (_im[..., :3].min(axis=2) >= 243).astype(np.float32)
    _im[..., 3] = (_im[..., 3] / 255.0 * (1 - cv2.GaussianBlur(_w, (0, 0), 0.8)) * 255).astype(np.uint8)
    cv2.imwrite(_p, _im)

# RULE (white background): no sprite may keep any white/near-white pixel connected to the outside.
# Iteratively remove near-white pixels that touch transparency, then soften the edge a little.
def defringe(path):
    im = cv2.imread(path, -1)
    im = cv2.copyMakeBorder(im, 3, 3, 3, 3, cv2.BORDER_CONSTANT, value=(20, 35, 58, 0))
    a = im[..., 3].copy()
    killed = np.zeros(a.shape, bool)
    for _ in range(8):
        outside = cv2.dilate((a < 30).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        near_white = im[..., :3].min(axis=2) > 205
        kill = outside & near_white & (a > 0)
        if not kill.any():
            break
        a[kill] = 0
        killed |= kill
    im[killed | (a < 30), :3] = (20, 35, 58)  # any edge pixel that stays visible is ink-coloured, never white
    a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 0.6)
    a[a < 25] = 0
    im[..., 3] = a.astype(np.uint8)
    cv2.imwrite(path, im)

for _p in glob.glob(os.path.join(R, "rig/**/*.png"), recursive=True):
    defringe(_p)
