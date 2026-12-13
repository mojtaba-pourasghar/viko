#!/usr/bin/env python3
"""Small fixed Micro Studio logo for the corner of every clip (bible rule 20): the horizontal logo on a soft white pill
(readable on any background). usage: logo_bug.py out.png width_px"""
import sys, os, cv2, numpy as np
src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "brand", "logo-horizontal-light.png")
out, w = sys.argv[1], int(sys.argv[2])
im = cv2.imread(src, cv2.IMREAD_UNCHANGED)
ys, xs = np.where(im[..., 3] > 10); im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
pad = int(w * 0.07); lw = w - 2 * pad; lh = int(im.shape[0] * lw / im.shape[1])
lg = cv2.resize(im, (lw, lh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
H_ = lh + 2 * pad
bug = np.zeros((H_, w, 4), np.float32)
pill = np.zeros((H_ * 4, w * 4), np.uint8)
cv2.rectangle(pill, (0, 0), (w * 4 - 1, H_ * 4 - 1), 255, -1)
r = H_ * 4 // 3; pill[:] = 0
cv2.rectangle(pill, (r, 0), (w * 4 - r, H_ * 4), 255, -1); cv2.rectangle(pill, (0, r), (w * 4, H_ * 4 - r), 255, -1)
for cx, cy in ((r, r), (w * 4 - r, r), (r, H_ * 4 - r), (w * 4 - r, H_ * 4 - r)): cv2.circle(pill, (cx, cy), r, 255, -1, cv2.LINE_AA)
pa = cv2.resize(pill, (w, H_), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 * 0.86
bug[..., :3] = 1.0; bug[..., 3] = pa
a = lg[..., 3:4]; reg = bug[pad:pad + lh, pad:pad + lw]
reg[..., :3] = lg[..., :3] * a + reg[..., :3] * (1 - a); reg[..., 3:4] = np.maximum(reg[..., 3:4], a)
cv2.imwrite(out, (bug * 255).astype(np.uint8)); print(out, bug.shape)
