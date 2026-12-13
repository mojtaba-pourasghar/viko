#!/usr/bin/env python3
"""Post-process art/rig2 sprites so they pass tools/check_sprites.py:
- paper props: close torn (open) outlines, fill the sheet interior with cream paper colour
  (the cut left the paper inside transparent);
- all sprites: peel off near-white pixels connected to the transparent outside (white halo),
  then recolour any remaining pure-white paper pixels cream."""
import cv2, glob, sys, numpy as np
CREAM = np.array([212, 236, 247], np.uint8)  # BGR warm paper

def white(im):
    return (im[..., :3].min(axis=2) > 236) & (im[..., 3] > 40)

def peel(im, it=8):
    for _ in range(it):
        a = im[..., 3] > 40
        ring = cv2.dilate((~a).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        kill = white(im) & ring
        if not kill.any():
            break
        im[kill, 3] = 0
    return im

for p in sorted(glob.glob((sys.argv[1] if len(sys.argv) > 1 else "art/rig2") + "/**/*.png", recursive=True)):
    im = cv2.imread(p, -1)
    paper = "/paper-" in p
    if paper:
        a = (im[..., 3] > 40).astype(np.uint8)
        pad = 20
        a = cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_CONSTANT, 0)
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))
        c = cv2.morphologyEx(a, cv2.MORPH_CLOSE, k)
        ff = c.copy(); m = np.zeros((c.shape[0] + 2, c.shape[1] + 2), np.uint8)
        cv2.floodFill(ff, m, (0, 0), 1)
        filled = (c | (1 - ff))[pad:-pad, pad:-pad].astype(bool)
        inside = filled & (im[..., 3] <= 40)
        im[inside, :3] = CREAM; im[inside, 3] = 255
        w = white(im); im[w, :3] = CREAM
        # thin brown outline around the new paper edge
        edge = filled & ~cv2.erode(filled.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
        im[edge, :3] = (40, 60, 95); im[edge, 3] = 255
    im = peel(im)
    if not paper:
        # leftover enclosed white (e.g. paper inside trunk) -> cream so nothing reads as white bg
        w = white(im)
        ring = cv2.dilate((im[..., 3] <= 40).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        im[w & ring, 3] = 0
    cv2.imwrite(p, im)
print("fixed")
