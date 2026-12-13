#!/usr/bin/env python3
"""Split art/episode-01/v2/bg-mirage.png into a movable city sprite (art/rig2/p2/mirage-city.png, with its sun glow)
and an empty desert (art/episode-01/backgrounds/bg-mirage-empty.png) so the mirage city can talk, back away and charge (ep1 part 2)."""
import os, cv2, numpy as np
ART = os.path.join(os.path.dirname(__file__), "..", "..", "art")
im = cv2.imread(os.path.join(ART, "episode-01/v2/bg-mirage.png"))
H0 = 466                                   # horizon row
sky = np.array([144, 209, 251])
x0, x1, y0, y1 = 540, 1110, 340, 528
c = im[y0:y1, x0:x1].copy(); h, w = c.shape[:2]
notsky = (np.abs(c.astype(int) - sky).sum(2) > 25).astype(np.uint8)
m = np.zeros((h, w), np.uint8)
m[:H0 - y0] = notsky[:H0 - y0]
# below the horizon keep only the dark brown city base (+ outline)
b = c[H0 - y0:]
m[H0 - y0:] = ((b[..., 2] < 185) & (b[..., 0] < 110)).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
keep = np.zeros_like(m)
for k in range(1, n):
    if st[k, cv2.CC_STAT_AREA] > 400: keep[lab == k] = 1
cs, _ = cv2.findContours(keep, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
cv2.drawContours(keep, cs, -1, 1, -1)       # fill the inside of the city (its walls are sky-coloured in places)
S = 4
big = cv2.resize(c, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
a = cv2.resize(keep.astype(np.float32), None, fx=S, fy=S, interpolation=cv2.INTER_LINEAR)
a = cv2.GaussianBlur(a, (0, 0), 1.5)
rgba = np.dstack([big, (np.clip(a, 0, 1) * 255).astype(np.uint8)])
os.makedirs(os.path.join(ART, "rig2/p2"), exist_ok=True)
cv2.imwrite(os.path.join(ART, "rig2/p2/mirage-city.png"), rgba)
# empty desert: paint the city strip over with the (similar) dunes to its right, feathered at the sides
emp = im.copy(); ya, yb = 330, 540
src = im[ya:yb, 1110:1680].astype(np.float32); dst = emp[ya:yb, 540:1110].astype(np.float32)
wx = np.clip(np.minimum(np.arange(570), 569 - np.arange(570)) / 60, 0, 1)[None, :, None]
wy = np.clip(np.minimum(np.arange(yb - ya), yb - ya - 1 - np.arange(yb - ya)) / 12, 0, 1)[:, None, None]
k = wx * wy; emp[ya:yb, 540:1110] = (src * k + dst * (1 - k)).astype(np.uint8)
cv2.imwrite(os.path.join(ART, "episode-01/backgrounds/bg-mirage-empty.png"), emp)
print("ok", rgba.shape)
