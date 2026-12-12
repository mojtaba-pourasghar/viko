#!/usr/bin/env python3
"""Cut separate parts out of a reference sheet (white or transparent background).
Silhouette = non-white ink/colour with holes filled (keeps white heads/hands), 1px eroded edge
so no white halo is left (series rule 11).
usage: cut.py sheet.png outdir prefix [--list]   -> writes prefix_NN.png for every component + index.json
"""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

def silhouettes(path, minarea=150):
    im = Image.open(path).convert("RGBA"); a = np.array(im).astype(np.int16)
    rgb, al = a[..., :3], a[..., 3]
    white = (rgb.min(2) > 225) & (rgb.max(2) - rgb.min(2) < 25)
    if (al < 250).mean() > 0.05:      # transparent sheet: trust alpha (keeps white paper)
        solid = al > 40
    else:
        solid = (al > 40) & ~white
    solid = nd.binary_closing(solid, iterations=2)
    filled = nd.binary_fill_holes(solid)
    lab, n = nd.label(filled)
    out = []
    for i, sl in enumerate(nd.find_objects(lab), 1):
        m = lab[sl] == i
        if m.sum() < minarea: continue
        out.append((sl, m))
    return np.array(im), out

if __name__ == "__main__":
    src, od, pre = sys.argv[1:4]
    os.makedirs(od, exist_ok=True)
    arr, comps = silhouettes(src)
    idx = []
    for k, (sl, m) in enumerate(comps):
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        pad = 3
        y0p, x0p = max(0, y0 - pad), max(0, x0 - pad)
        y1p, x1p = min(arr.shape[0], y1 + pad), min(arr.shape[1], x1 + pad)
        mm = np.zeros((y1p - y0p, x1p - x0p), bool); mm[y0 - y0p:y1 - y0p, x0 - x0p:x1 - x0p] = m
        mm = nd.binary_erosion(mm, iterations=1)
        alpha = (nd.gaussian_filter(mm.astype(np.float32), 0.6) * 255).astype(np.uint8)
        crop = arr[y0p:y1p, x0p:x1p].copy(); crop[..., 3] = np.minimum(alpha, np.where(crop[..., 3] > 0, 255, 0))
        Image.fromarray(crop).save(f"{od}/{pre}_{k:02d}.png")
        idx.append(dict(k=k, x=int(x0), y=int(y0), w=int(x1 - x0), h=int(y1 - y0)))
    json.dump(idx, open(f"{od}/{pre}_index.json", "w"))
    # labelled preview
    pv = Image.fromarray(arr).convert("RGB"); d = ImageDraw.Draw(pv)
    for e in idx:
        d.rectangle([e["x"], e["y"], e["x"] + e["w"], e["y"] + e["h"]], outline=(255, 0, 0), width=2)
        d.text((e["x"] + 2, e["y"] + 2), str(e["k"]), fill=(255, 0, 0))
    pv.thumbnail((1400, 1400)); pv.save(f"{od}/{pre}_preview.jpg")
    print(len(idx), "parts")
