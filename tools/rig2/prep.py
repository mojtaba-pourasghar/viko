#!/usr/bin/env python3
"""Build art/rig2/: separate transparent parts for episode-1 v3 puppets, cut from the approved sheets.
usage: python3 tools/rig2/prep.py   (needs scipy, pillow)"""
import os, sys, subprocess, json, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); ART = os.path.join(ROOT, "art")
TMP = "/tmp/rig2cut"; OUT = os.path.join(ART, "rig2")
SHEETS = {"zago": "reference/zago-v2/front-pieces-v2.png", "grandpa": "reference/others-v2/grandfather-pieces.png",
          "baker": "reference/characters-others/baker-front.png", "barber": "reference/characters-others/barber-front.png",
          "trunk": "episode-01/v2/prop-trunk.png", "map": "episode-01/v2/prop-map-piece-states.png",
          "pencil": "episode-01/v2/prop-pencil-eraser.png", "boom": "episode-01/v2/fx-explosion.png",
          "ink": "episode-01/v2/prop-ink-running.png", "clouds": "episode-01/v2/fx-clouds.png"}
# (sheet, component k, output name)
PICK = [("zago", 0, "zago/hat"), ("zago", 1, "zago/head"), ("zago", 2, "zago/body"), ("zago", 5, "zago/legboot"),
        ("grandpa", 1, "grandpa/hat"), ("grandpa", 0, "grandpa/head"), ("grandpa", 2, "grandpa/body"), ("grandpa", 5, "grandpa/cane"), ("grandpa", 6, "grandpa/legboot"),
        ("baker", 0, "baker/head"), ("baker", 2, "baker/body"), ("baker", 1, "baker/bread"), ("baker", 5, "baker/basket"), ("baker", 6, "baker/legboot"),
        ("barber", 0, "barber/head"), ("barber", 1, "barber/body"), ("barber", 2, "barber/scissors"), ("barber", 5, "barber/legboot"),
        ("trunk", 0, "props/trunk-open"), ("map", 0, "props/paper-torn"), ("map", 1, "props/paper-map"), ("map", 2, "props/paper-blank"), ("map", 3, "props/paper-ball"),
        ("pencil", 0, "props/pencil"), ("boom", 0, "fx/boom-y"), ("boom", 1, "fx/boom-r"), ("boom", 2, "fx/boom-o"), ("boom", 3, "fx/boom-o2"), ("boom", 4, "fx/boom-r2"), ("boom", 5, "fx/boom-y2")]
PICK += [("ink", k, f"props/ink-{k}") for k in range(8)]

def boot_from(legboot):
    a = np.array(legboot); al = a[..., 3] > 100
    widths = al.sum(1); legw = np.median(widths[widths > 0][: max(1, len(widths) // 3)])
    rows = np.where(widths > legw * 2.2)[0]
    y0 = max(0, rows[0] - 4)
    return Image.fromarray(a[y0:])

if __name__ == "__main__":
    os.makedirs(TMP, exist_ok=True)
    for key, rel in SHEETS.items():
        subprocess.run([sys.executable, os.path.join(HERE, "cut.py"), os.path.join(ART, rel), TMP, key], check=True, stdout=subprocess.DEVNULL)
    for key, k, name in PICK:
        dst = os.path.join(OUT, name + ".png"); os.makedirs(os.path.dirname(dst), exist_ok=True)
        im = Image.open(f"{TMP}/{key}_{k:02d}.png")
        if name.endswith("legboot"):
            boot_from(im).save(dst.replace("legboot", "boot"))
        else:
            im.save(dst)
    import runpy; runpy.run_path(os.path.join(os.path.dirname(__file__), "fix_sprites.py"))
    bo = os.path.join(os.path.dirname(__file__), "..", "..", "art", "rig2", "grandpa", "body-orig.png")
    if os.path.exists(bo): os.remove(bo)   # body.png was just re-cut from the sheet; beard.py splits it again
    runpy.run_path(os.path.join(os.path.dirname(__file__), "beard.py"))
    print("rig2 ok")
