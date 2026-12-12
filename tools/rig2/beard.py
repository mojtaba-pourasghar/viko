#!/usr/bin/env python3
"""Move grandpa's beard from his body sprite onto his face: cut the white beard (with its ink outline)
out of art/rig2/grandpa/body.png into grandpa/beard.png and repaint that spot of the body with the vest green.
Idempotent: works from body-orig.png (the cut from the sheet) if it exists."""
import os, cv2, numpy as np
D = os.path.join(os.path.dirname(__file__), "..", "..", "art", "rig2", "grandpa")
src = os.path.join(D, "body-orig.png")
if not os.path.exists(src): os.rename(os.path.join(D, "body.png"), src)
im = cv2.imread(src, -1)
h, w = im.shape[:2]
white = ((im[..., :3].min(2) > 215) & (im[..., 3] > 200)).astype(np.uint8)
white[int(h * 0.45):] = 0
n, lab, st, _ = cv2.connectedComponentsWithStats(white)
k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
m = (lab == k).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
ring = cv2.dilate(m, np.ones((9, 9), np.uint8))           # beard + its ink outline
x, y, bw, bh = cv2.boundingRect(ring)
beard = np.zeros((bh, bw, 4), np.uint8)
sub = im[y:y + bh, x:x + bw].copy(); r = ring[y:y + bh, x:x + bw] > 0
beard[r] = sub[r]
beard = cv2.copyMakeBorder(beard, 6, 6, 6, 6, cv2.BORDER_CONSTANT, 0)
a = (beard[..., 3] > 40).astype(np.uint8)
edge = (cv2.dilate(a, np.ones((5, 5), np.uint8)) - cv2.erode(a, np.ones((3, 3), np.uint8))) > 0
beard[edge] = (20, 35, 58, 255)          # closed ink outline all round (same ink as the sheets)
cv2.imwrite(os.path.join(D, "beard.png"), beard)
body = im.copy()
green = np.median(im[int(h * 0.6):int(h * 0.7), int(w * 0.45):int(w * 0.55), :3].reshape(-1, 3), axis=0).astype(np.uint8)
body[ring > 0, :3] = green
cv2.imwrite(os.path.join(D, "body.png"), body)
print("beard", beard.shape, "green", green)
