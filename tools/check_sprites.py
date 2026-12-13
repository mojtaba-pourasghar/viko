#!/usr/bin/env python3
"""Rule check: every cut-out sprite must have NO white background (transparent corners/border,
no near-white opaque pixel connected to the outside)."""
import cv2, glob, numpy as np, sys
bad = 0
for p in sorted((glob.glob("art/rig/**/*.png", recursive=True) + glob.glob("art/rig2/**/*.png", recursive=True) + glob.glob("art/rig3/**/*.png", recursive=True))):
    im = cv2.imread(p, -1)
    a = im[..., 3] > 40
    white = (im[..., :3].min(axis=2) > 246) & a
    b = np.zeros_like(a); b[:3] = b[-3:] = True; b[:, :3] = b[:, -3:] = True
    border_opaque_white = (white & b).sum()
    # white opaque pixels that touch transparent area (= leftover background halo)
    ring = cv2.dilate((~a).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    halo = (white & ring).sum()
    ok = border_opaque_white == 0 and halo < 0.0015 * a.size
    bad += (not ok)
    print(("OK  " if ok else "FAIL"), p, "halo", int(halo), "border", int(border_opaque_white))
sys.exit(1 if bad else 0)
