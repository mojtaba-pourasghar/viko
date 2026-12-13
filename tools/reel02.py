#!/usr/bin/env python3
"""Episode 1, part 2 «ظهر در شهر مرده» — follows docs/17-episode-01-part-02-scenario.md (61 shots + time card).
Fast Kotlas-style cuts (2-3 s), dialogue-driven, faceless flat cut-outs; built on the part-1 v4 pipeline
(depth-of-field backgrounds, per-sequence grade, speaker-tagged subtitles, gestures from the speech envelope).
New pieces: art/rig2/p2 (vultures, cactus, horse, revolver, sheathed sword, clash fx, dust) + code-drawn tie,
flowered hat, steel blade, pocket watch, mirage city.
Usage: python3 tools/reel02.py out_silent.mp4 [--stills t1,t2,.. outdir] [--shots] [--jobs N]
Needs TIMING=/tmp/p2/timing.json (tools/voice/build_reel02.py)
"""

import sys, os, math, subprocess, json
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "rig2"))
import numpy as np, cv2
from PIL import Image, ImageDraw
import engine as E
from engine import W, H, FPS, M3, blit, Cam, clamp, ease, lerp
from puppet import *
import puppet as PP
from bgs import render_bg
import shapes as SH

ART = E.ART
def S(rel): return E.load_rgba(os.path.join(ART, rel))
SC = Cam(W / 2, H / 2, 1.0)

TIM = json.load(open(os.environ.get("TIMING", "/tmp/p2/timing.json")))
VD, ENV = TIM["dur"], TIM["env"]          # seconds, rms envelope @30fps (0..1)


# ------------------------------------------------------------------ speakers / subtitles
SPK = {"viko": ("ویکو", (60, 141, 224)), "mrv": ("آقای کرکس", (180, 60, 50)), "mrsv": ("خانم کرکس", (210, 90, 160)),
       "vv": ("آقا و خانم کرکس", (190, 70, 110)), "cactus": ("کاکتوس پیر", (60, 150, 70)), "mirage": ("شهر سراب", (220, 150, 30))}
LINES = {
    "W01": ("viko", ["یه شمشیر چوبی...", "جلوی یه رولور واقعی.", "این می‌تونه بد تموم بشه."]),
    "W02": ("viko", ["آهای! یه کم یواش‌تر!", "این‌جا صحراست، میدون مسابقه نیست!"]),
    "W03": ("viko", ["خیلی خب! پس مسابقه!"]), "W04": ("viko", ["آب... فقط یه قطره..."]),
    "W05": ("mrv", ["سلام! من آقای کرکسم.", "این هم همسرم. منتظر مشتری‌ایم."]),
    "W06": ("mrsv", ["عزیزم، این یکی افتاد. تازه‌ست!"]), "W07": ("mrv", ["مرده‌ست؟"]), "W08": ("mrsv", ["بو کن."]),
    "W09": ("mrv", ["بوی ماجراجو می‌ده...", "یعنی تازه‌ست!"]), "W10": ("viko", ["تازه نیستم! زنده‌ام!"]),
    "W11": ("vv", ["زنده‌ست! دردسر!"]), "W12": ("mrsv", ["گفتم زنده‌ها دردسرن!"]),
    "W13": ("cactus", ["هی! دست نزن!", "این کاغذ روی من نشسته، یعنی مال منه!"]),
    "W14": ("viko", ["اون مال پدربزرگمه! بده به من!"]), "W15": ("cactus", ["یه قدم دیگه بیای،", "خارهام رو شلیک می‌کنم!"]),
    "W16": ("viko", ["خار؟ تو که فقط یه گیاهی!"]), "W17": ("cactus", ["گیاه؟! من یه سربازم!"]),
    "W18": ("viko", ["حقش بود!"]), "W19": ("cactus", ["خنده‌دار نیست!", "ده سال کاشتمشون!"]),
    "W20": ("viko", ["شهر! آب! سایه!"]), "W21": ("mirage", ["بیا بیا! بهترین آب صحرا!", "فقط پنج دقیقه راه!"]),
    "W22": ("viko", ["صبر کن!"]), "W23": ("mirage", ["نه نه! امروز تعطیلیم!"]),
    "W24": ("mirage", ["...ولی امروز مجانیه!", "بدوید! تخفیف داریم!"]), "W25": ("viko", ["هی! اون کاغذ مال منه!"]),
    "W26": ("viko", ["صبر کن، صبر کن!", "من فقط یه شمشیر چوبی دارم!"]), "W27": ("viko", ["کلاه پدربزرگم!!!"]),
    "W28": ("viko", ["...این چوبی بود! همیشه چوبی بود!", "چرا کسی بهم نگفت؟!"]),
    "W29": ("viko", ["یک! دو! سه! چهار! پنج! شش!"]), "W30": ("viko", ["تموم شد؟"]), "W31": ("viko", ["اون کشتی!"]),
    "W32": ("viko", ["بیا باهم بپریم. فقط امروز."]), "W33": ("viko", ["برای دیدن بخش بعدی،", "فالو کنید!"]),
}

_subc = {}
def sub_sprite(lid):
    if lid in _subc: return _subc[lid]
    spk, lines = LINES[lid]; name, col = SPK[spk]
    f = E.font("Vazirmatn-ExtraBold.ttf", 54); fn = E.font("Vazirmatn-ExtraBold.ttf", 32)
    ws = [f.getbbox(l, direction="rtl", language="fa")[2] - f.getbbox(l, direction="rtl", language="fa")[0] for l in lines]
    bw = min(1000, max(ws) + 90); lh = 80; bh = lh * len(lines) + 50
    im = Image.new("RGBA", (bw + 20, bh + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 30, bw + 10, bh + 30], radius=26, fill=(22, 16, 24, 190))
    y = 30 + 25 + lh // 2
    for l in lines:
        d.text((bw // 2 + 10, y), l, font=f, fill=(255, 255, 255, 255), anchor="mm", direction="rtl", language="fa"); y += lh
    nb = fn.getbbox(name, direction="rtl", language="fa"); nw = nb[2] - nb[0] + 40
    d.rounded_rectangle([bw - nw - 10, 8, bw - 10, 56], radius=20, fill=tuple(col) + (255,))
    d.text((bw - 10 - nw // 2, 31), name, font=fn, fill=(255, 255, 255, 255), anchor="mm", direction="rtl", language="fa")
    _subc[lid] = E._to_pm(im); return _subc[lid]


# ------------------------------------------------------------------ timeline (shot, min seconds, [(line, offset)])
PLAN = [
    ("s01", 1.8, []), ("s02", 1.8, []), ("s03", 1.8, []), ("s04", 2.6, [("W01", 0.3)]), ("card", 1.4, []),
    ("s05", 2.6, []), ("s06", 1.6, []), ("s07", 2.6, [("W02", 0.5)]), ("s08", 2.0, []), ("s09", 1.8, [("W03", 0.3)]),
    ("s10", 2.6, []), ("s11", 2.0, []), ("s12", 2.0, []),
    ("s13", 2.0, [("W04", 0.3)]), ("s14", 2.0, []), ("s15", 2.6, [("W05", 0.5)]), ("s16", 2.0, [("W06", 0.2), ("W07", None), ("W08", None)]),
    ("s17", 2.0, [("W09", 0.3)]), ("s18", 2.0, [("W10", 0.4)]), ("s19", 2.0, [("W11", 0.2)]), ("s20", 2.0, [("W12", 0.3)]), ("s21", 1.8, []),
    ("s22", 2.4, []), ("s23", 2.0, [("W13", 0.3)]), ("s24", 2.0, [("W14", 0.2), ("W15", None), ("W16", None), ("W17", None)]),
    ("s25", 2.0, []), ("s26", 2.8, []), ("s27", 2.0, [("W18", 0.2), ("W19", None)]), ("s28", 2.0, []),
    ("s29", 2.0, [("W20", 0.3)]), ("s30", 2.6, [("W21", 0.4)]), ("s31", 2.0, [("W22", 0.2), ("W23", None)]), ("s32", 2.0, []),
    ("s33", 2.6, [("W24", 0.2)]), ("s34", 2.6, []), ("s35", 1.8, []), ("s36", 2.6, []),
    ("s37", 2.6, []), ("s38", 2.0, [("W25", 0.6)]), ("s39", 2.0, []), ("s40", 2.0, [("W26", 0.3)]), ("s41", 1.2, []),
    ("s42", 1.2, []), ("s43", 1.2, []), ("s44", 2.0, [("W27", 0.7)]), ("s45", 2.0, []), ("s46", 2.0, [("W28", 0.2)]),
    ("s47", 1.6, []), ("s48", 1.6, []), ("s49", 2.6, [("W29", 0.2)]), ("s50", 1.2, [("W30", 0.7)]), ("s51", 2.0, []),
    ("s52", 1.8, []), ("s53", 2.8, []),
    ("s54", 1.8, []), ("s55", 1.8, []), ("s56", 2.6, []), ("s57", 2.0, []), ("s58", 2.4, [("W31", 0.8)]),
    ("s59", 2.0, [("W32", 0.3)]), ("s60", 1.8, []), ("s61", 3.0, [("W33", 0.4)]),
]

TAIL = 0.3
GAP = 0.12
SIL = 0.85   # silent gag shots are cut tighter than their planned minimum
SHOTS, LS = [], {}
_t = 0.0
for name, mind, lines in PLAN:
    end, cur = 0.0, None
    for lid, off in lines:
        if off is None: off = cur + GAP
        LS[lid] = _t + off; cur = off + VD[lid]; end = max(end, cur + TAIL)
    d = max(mind * SIL if not lines else min(mind, 2.0), end, 1.0)
    SHOTS.append((name, _t, d)); _t += d
TOTAL = _t

def amp(t, ids):
    """speech envelope (0..1) of any of ids at absolute time t"""
    a = 0.0
    for i in ids:
        if i in LS:
            k = int((t - LS[i]) * 30)
            if 0 <= k < len(ENV[i]): a = max(a, ENV[i][k])
    return a

def talkpose(t, ids, k=1.0):
    a = amp(t, ids) * k
    return dict(head_rot=5 * a * math.sin(t * 9), head_dy=-4 * a, bob=-3 * a)

# ------------------------------------------------------------------ look: depth of field, grades, light
_vig = None

def vignette(f, s=0.45):
    global _vig
    if _vig is None:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((x - W / 2) / (W * 0.75)) ** 2 + ((y - H / 2) / (H * 0.62)) ** 2)
        _vig = np.clip(r - 0.45, 0, 1)[..., None]
    f[:] = (f * (1 - s * _vig)).astype(np.uint8)

def blur(f, k=4):
    if k <= 0: return f
    sm = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), k)
    return cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)

def bgb(name, cx, cy, z=1.0, b=3.0, sh=(0, 0)):
    cam = Cam(cx, cy, z, sh); return blur(render_bg(name, cam), b), cam

def flat(col):
    f = np.zeros((H, W, 3), np.uint8); f[:] = col; return f

def desat(f, k, warm=True):
    g = cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR).astype(np.float32)
    if warm: g *= np.array([0.86, 0.95, 1.06], np.float32)
    return np.clip(f * (1 - k) + g * k, 0, 255).astype(np.uint8)

def tint(f, col, k):
    f[:] = np.clip(f * (1 - k) + np.array(col, np.float32) * k, 0, 255).astype(np.uint8)

def grade(f, mode, t=0.0):
    if mode == "dull":       # the still town: tired, grey-orange
        f[:] = desat(f, 0.5); vignette(f, 0.35)
    elif mode == "past":     # flashback: amber, soft
        f[:] = desat(f, 0.55); tint(f, (60, 150, 230), 0.16); vignette(f, 0.6)
    elif mode == "saloon":
        f[:] = desat(f, 0.3); tint(f, (40, 150, 255), 0.08); vignette(f, 0.5)
    elif mode == "dark":     # Zago
        f[:] = desat(f, 0.5, warm=False); tint(f, (70, 30, 40), 0.28); vignette(f, 0.75)
    elif mode == "vivid":
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] = np.clip(hsv[..., 1] * 1.25, 0, 255)
        f[:] = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR); vignette(f, 0.25)
    return f

def glow(f, x, y, r, col=(170, 230, 255), k=0.5):
    """additive soft light pool (screen space)"""
    x0, y0, x1, y1 = max(0, int(x - r)), max(0, int(y - r)), min(W, int(x + r)), min(H, int(y + r))
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    m = np.clip(1 - np.sqrt((xx - x) ** 2 + (yy - y) ** 2) / r, 0, 1) ** 2 * k
    reg = f[y0:y1, x0:x1].astype(np.float32)
    f[y0:y1, x0:x1] = np.clip(reg + m[..., None] * np.array(col, np.float32), 0, 255).astype(np.uint8)

def q(t): return math.floor(t * 12) / 12

def put(f, cam, spr, x, y, h, rot=0, alpha=1.0, anc=(0.5, 0.5), sx=1.0):
    if isinstance(spr, str): spr = S(spr)
    k = h / spr.shape[0]
    blit(f, spr, cam.mat() @ M3(x, y, rot, k * sx, k) @ M3(-spr.shape[1] * anc[0], -spr.shape[0] * anc[1]), alpha)

def mark(f, cam, kind, x, y, size, t, t0, t1=99):
    if t0 <= t <= t1:
        u = t - t0; pop = min(1.0, u / 0.12) * (1 + 0.25 * math.exp(-u * 8) * math.sin(u * 40))
        E.draw_fx(f, cam, kind, x, y - 8 * math.sin(u * 6), size * pop, rot=6 * math.sin(u * 5))

def sweat(f, cam, x, y, t, n=2):
    for i in range(n):
        u = (t * 1.3 + i * 0.5) % 1.0
        E.draw_fx(f, cam, "drop", x + (40 if i else -30), y + 90 * u, 40, alpha=1 - u)

def sparkles(f, cam, x, y, r, t, n=6, size=60):
    for i in range(n):
        a = i / n * 2 * math.pi + t * 1.4
        E.draw_fx(f, cam, "spark", x + r * math.cos(a), y + r * 0.6 * math.sin(a), size * (0.6 + 0.4 * math.sin(t * 8 + i)))

def shake(t, k): return (k * math.sin(t * 61), k * math.cos(t * 47))

# ------------------------------------------------------------------ props drawn in code (flat, ink outline)

def pp(f, cam, D, x, y, s=3.0, tk=None, mo=None, **kw):
    """puppet with a motion-cycle dict (mo) and talk offsets (tk) ADDED to the explicit pose"""
    for extra in (mo, tk):
        for k, v in (extra or {}).items():
            if k in kw and isinstance(v, (int, float)) and isinstance(kw[k], (int, float)): kw[k] = kw[k] + v
            elif k not in kw: kw[k] = v
    puppet(f, cam, D, x, y, s=s, **kw)
def viko(f, cam, x, y, s=3.0, **kw): pp(f, cam, VIKO, x, y, s=s, **kw)
def zago(f, cam, x, y, s=3.0, **kw): pp(f, cam, ZAGO, x, y, s=s, **kw)
def baker(f, cam, x, y, s=3.0, **kw): pp(f, cam, BAKER, x, y, s=s, **kw)
def barber(f, cam, x, y, s=3.0, **kw): pp(f, cam, BARBER, x, y, s=s, **kw)
def grandpa(f, cam, x, y, s=3.0, **kw): pp(f, cam, GRANDPA, x, y, s=s, **kw)
def kid(f, cam, i, x, y, s=3.0, **kw): pp(f, cam, kid_def(i), x, y, s=s, seed=i * 1.7, **kw)

# ------------------------------------------------------------------ part-2 props (sheet cut-outs + flat code-drawn pieces)
P2 = "rig2/p2/"
SHEATHED = P2 + "sword-sheathed.png"
REV = P2 + "revolver.png"

def _flat(key, size, draw):
    return SH.sprite(key, size, draw)

def blade():
    """grandpa's real sword: curved steel blade, gold guard, red grip (flat, ink outline)"""
    def d(g, w, h):
        g.polygon([(w * .44, h * .30), (w * .56, h * .30), (w * .60, h * .62), (w * .52, h * .98), (w * .46, h * .62)], fill=(214, 226, 236, 255))
        g.line([(w * .5, h * .32), (w * .52, h * .9)], fill=(255, 255, 255, 255), width=int(w * .03))
        g.rectangle([w * .2, h * .25, w * .8, h * .31], fill=(235, 180, 40, 255))
        g.rectangle([w * .44, h * .06, w * .56, h * .25], fill=(150, 40, 40, 255))
        g.ellipse([w * .41, h * 0, w * .59, h * .08], fill=(235, 180, 40, 255))
    return _flat("blade", (140, 620), d)

def red_tie():
    def d(g, w, h):
        g.polygon([(w * .3, 0), (w * .7, 0), (w * .6, h * .22), (w * .5, h * .25), (w * .4, h * .22)], fill=(220, 40, 40, 255))
        g.polygon([(w * .42, h * .22), (w * .58, h * .22), (w * .78, h * .85), (w * .5, h), (w * .22, h * .85)], fill=(220, 40, 40, 255))
    return _flat("tie", (90, 200), d)

def flower_hat():
    def d(g, w, h):
        g.ellipse([0, h * .55, w, h * .95], fill=(240, 160, 200, 255))
        g.rounded_rectangle([w * .22, h * .12, w * .78, h * .75], radius=int(w * .2), fill=(240, 160, 200, 255))
        for i, (fx, fy) in enumerate(((.3, .4), (.5, .3), (.7, .42))):
            c = [(255, 230, 60, 255), (255, 255, 255, 255), (250, 110, 60, 255)][i]
            g.ellipse([w * (fx - .09), h * (fy - .12), w * (fx + .09), h * (fy + .12)], fill=c)
    return _flat("flowerhat", (220, 150), d)

def watch_face(h_ang=0.0, m_ang=0.0):
    def d(g, w, h):
        g.ellipse([0, 0, w, h], fill=(235, 180, 40, 255)); g.ellipse([w * .1, h * .1, w * .9, h * .9], fill=(255, 250, 235, 255))
        for k in range(12):
            a = k / 12 * 2 * math.pi; r0, r1 = .33, .38
            g.line([(w * (.5 + r0 * math.sin(a)), h * (.5 - r0 * math.cos(a))), (w * (.5 + r1 * math.sin(a)), h * (.5 - r1 * math.cos(a)))], fill=(58, 35, 20, 255), width=6)
        g.line([(w * .5, h * .5), (w * .5, h * .2)], fill=(58, 35, 20, 255), width=12)
        g.line([(w * .5, h * .5), (w * .5, h * .3)], fill=(58, 35, 20, 255), width=18)
        g.ellipse([w * .46, h * .46, w * .54, h * .54], fill=(58, 35, 20, 255))
        g.rectangle([w * .45, -2, w * .55, h * .06], fill=(235, 180, 40, 255))
    return _flat("watch12", (400, 400), d)

def mirage_city():
    """the talking mirage: a shimmering golden city (domes, towers) on the horizon"""
    def d(g, w, h):
        gold, gold2 = (250, 205, 90, 255), (240, 170, 60, 255)
        g.rectangle([0, h * .55, w, h], fill=gold2)
        for x0, x1, top, dome in ((.02, .18, .35, 1), (.16, .3, .2, 0), (.3, .5, .05, 1), (.5, .62, .25, 0), (.62, .8, .3, 1), (.8, .98, .45, 0)):
            g.rectangle([w * x0, h * top + (h * .08 if dome else 0), w * x1, h], fill=gold)
            if dome: g.pieslice([w * x0, h * top, w * x1, h * top + h * .16], 180, 360, fill=gold)
            else: g.polygon([(w * x0, h * top), (w * (x0 + x1) / 2, h * (top - .12)), (w * x1, h * top)], fill=gold)
        for i in range(9):
            x = .07 + i * .1; g.rectangle([w * x, h * .7, w * (x + .03), h * .8], fill=(255, 245, 200, 255))
    return _flat("mirage", (900, 520), d)

def spur():
    def d(g, w, h):
        cx, cy = w / 2, h / 2
        pts = []
        for i in range(16):
            r = (w / 2 - 4) if i % 2 == 0 else w * .18
            a = i / 16 * 2 * math.pi; pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        g.polygon(pts, fill=(200, 200, 210, 255))
    return _flat("spur", (160, 160), d)

def gun_piece(part):
    """the revolver cut in three (grip / frame / barrel) after Viko's sword stroke"""
    spr = S(REV); h, w = spr.shape[:2]
    a, b = {"grip": (0.0, 0.42), "frame": (0.42, 0.66), "barrel": (0.66, 1.0)}[part]
    return np.ascontiguousarray(spr[:, int(w * a):int(w * b)])

# vulture: sheet pose + accessory anchor points (fractions of the sprite box: head top, neck) per pose
VPOSE = {"stand": ("vulture-stand", (0.70, 0.12), (0.64, 0.36)), "alarm": ("vulture-alarm", (0.53, 0.06), (0.52, 0.30)),
         "land": ("vulture-land", (0.52, 0.42), (0.50, 0.60)), "fly": ("vulture-fly", (0.88, 0.30), (0.80, 0.52)),
         "flap": ("vulture-flap", (0.62, 0.35), (0.58, 0.52)), "glide": ("vulture-glide", (0.82, 0.25), (0.75, 0.48)),
         "hunch": ("vulture-hunch", (0.82, 0.28), (0.74, 0.47))}

def vulture(f, cam, pose, x, y, h, flip=1, who="mr", talk=(), t=0.0, rot=0.0):
    """(x, y) = feet/bottom-centre. who: 'mr' (red tie) or 'mrs' (flowered hat)."""
    name, head, neck = VPOSE[pose]
    spr = S(P2 + name + ".png"); sh, sw = spr.shape[:2]
    a = amp(SHOTS_T(t), list(talk)) if talk else 0.0
    sq = 1 + 0.06 * a * math.sin(t * 30) + 0.02 * math.sin(t * 4 + x); k = h / sh
    if pose in ("stand", "hunch", "alarm"): rot = rot + 3 * math.sin(t * 2.6 + x * 0.01) + 6 * a * math.sin(t * 14)   # idle sway, nod while talking
    M = cam.mat() @ M3(x, y, rot, k * flip, k * sq) @ M3(-sw / 2, -sh)
    blit(f, spr, M)
    def P(fx, fy): return M @ np.array([fx * sw, fy * sh, 1.0])
    if who == "mr":
        tie = red_tie(); p = P(*neck); kk = h * 0.2 / tie.shape[0] * cam.z
        blit(f, tie, M3(p[0], p[1], rot) @ M3(0, 0, 0, kk) @ M3(-tie.shape[1] / 2, -tie.shape[0] * 0.1))
    else:
        hat = flower_hat(); p = P(*head); kk = h * 0.16 / hat.shape[0] * cam.z
        blit(f, hat, M3(p[0], p[1], rot - 8 * flip + 4 * a) @ M3(0, 0, 0, kk) @ M3(-hat.shape[1] / 2, -hat.shape[0] * 0.8))

def cactus(f, cam, x, y, h, pose="cactus-big", talk=(), t=0.0, rot=0.0):
    spr = S(P2 + pose + ".png"); sh, sw = spr.shape[:2]
    a = amp(SHOTS_T(t), list(talk)) if talk else 0.0
    k = h / sh; sq = 1 + 0.07 * a * abs(math.sin(t * 22))
    blit(f, spr, cam.mat() @ M3(x, y, rot + 3 * a * math.sin(t * 15), k / sq ** 0.5, k * sq) @ M3(-sw / 2, -sh))

def spikes(f, cam, x0, y0, t, n=14, speed=2600, spread=1.0, dirx=-1):
    for i in range(n):
        ang = math.radians(-50 + 100 * (i / (n - 1)) * spread)
        r = speed * t
        x = x0 + dirx * r * math.cos(ang); y = y0 + r * math.sin(ang) * 0.5 - 200 * (i % 3)
        p = cam.mat() @ np.array([x, y, 1]); q2 = cam.mat() @ np.array([x - dirx * 60, y, 1])
        cv2.line(f, (int(q2[0]), int(q2[1])), (int(p[0]), int(p[1])), (60, 90, 40), 6, cv2.LINE_AA)
        cv2.circle(f, (int(p[0]), int(p[1])), 5, (40, 60, 30), -1, cv2.LINE_AA)

def horse(f, cam, x, y, h, flip=1, t=0.0, pose=None, rider=True, rider_kw=None):
    gallop = pose is None; h = h * 1.35
    name = pose or ("horse-gallop")
    spr = S(P2 + name + ".png"); sh, sw = spr.shape[:2]; k = h / sh
    bob = -abs(math.sin(q(t) * 14)) * h * 0.06 if gallop else 0
    tilt = 4 * math.sin(q(t) * 14) if gallop else 0
    M = cam.mat() @ M3(x, y + bob, tilt * flip, k * flip, k) @ M3(-sw / 2, -sh)
    if rider:
        # Zago sits in the saddle (behind the horse's neck), drawn before the horse so the legs hide behind its body
        sx, sy, rr = {"horse-gallop": (0.42, 0.40, 0), "horse-rear": (0.40, 0.52, -20), "horse-stand": (0.45, 0.35, 0)}.get(name, (0.42, 0.30, 0))
        p = M @ np.array([sw * sx, sh * sy, 1.0])
        inv = np.linalg.inv(cam.mat()); sp = inv @ p
        kw = dict(flip=flip, sit=1.0, lean=-6 * flip, idle=0.4, body_rot=rr * flip); kw.update(rider_kw or {})
        zago(f, cam, sp[0], sp[1] + h * 0.10, s=h / 900 * 2.9, **kw)
    blit(f, spr, M)
    if gallop:
        for i in range(3):
            E.draw_fx(f, cam, "dash", x - flip * (sw * k * 0.6 + i * 60), y - h * (0.3 + 0.15 * i), 90, alpha=0.7)

def dust(f, cam, x, y, h, t, n=4, alpha=1.0):
    for i in range(n):
        spr = S(P2 + "dust-" + "abcd"[i % 4] + ".png")
        put(f, cam, spr, x + (i - n / 2) * h * 0.35 + 40 * math.sin(t * 7 + i), y - (i % 2) * h * 0.25, h * (0.8 + 0.15 * math.sin(t * 9 + i)),
            rot=10 * math.sin(t * 5 + i), alpha=alpha)

def wheel_legs(f, cam, x, y, s, t):
    """Kotlas 'wheel' legs: a blurred ring around the running legs"""
    p = cam.mat() @ np.array([x, y - 35 * s, 1]); r = int(40 * s * cam.z)
    for k_ in range(3):
        cv2.ellipse(f, (int(p[0]), int(p[1])), (r, int(r * 0.9)), (t * 900 + k_ * 120) % 360, 0, 250, (70, 70, 80), 4, cv2.LINE_AA)

def hat_hole(f, cam, x, y, s):
    p = cam.mat() @ np.array([x + 10 * s, y - 262 * s, 1]); r = int(6 * s * cam.z)
    cv2.circle(f, (int(p[0]), int(p[1])), r, (25, 20, 30), -1, cv2.LINE_AA)

def name_card(f, lines, t, t0, y=330, rot=3):
    a = clamp((t - t0) / 0.2)
    if a > 0: E.draw_card(f, lines, W / 2, y, scale=0.62 * (0.85 + 0.15 * ease(a)), alpha=a, size=92, rot=rot)

HV, HZ = 274, 246     # puppet height (scene px) per unit of s: Viko, Zago (with hats)

def FR(x, yf, h, frac):
    """framing: subject of scene height h (feet at yf) fills frac of the frame height; feet at y=1450 for full shots,
    head at y=300 for closer shots (keeps the top 150 px and the subtitle band clear)"""
    z = frac * H / h; fs = 1450 if frac * H <= 1150 else 300 + frac * H
    return x, yf - (fs - 960) / z, z

def pick(T_, opts, default):
    """speaker cut: camera of the line that started last (each line in a dialogue shot gets its own angle)"""
    c = default
    for lid, v in opts:
        if lid in LS and T_ >= LS[lid] - 0.08: c = v
    return c

def desert(cx, cy, z, b=3.0): return bgb("bg-desert-dunes", cx, cy, z, b)
def ghost(cx, cy, z, b=3.0): return bgb("bg-ghost-town-street", cx, cy, z, b)
def tower(cx, cy, z, b=3.0): return bgb("bg-dead-town-clocktower", cx, cy, z, b)
def mirage_bg(cx, cy, z, b=3.0): return bgb("bg-mirage-empty", cx, cy, z, b)
def cliff(cx, cy, z, b=3.0): return bgb("bg-cliff-sea", cx, cy, z, b)

def look(f, mode):
    if mode == "desert": grade(f, "vivid")
    elif mode == "noon": f[:] = desat(f, 0.25); tint(f, (200, 230, 255), 0.08); vignette(f, 0.45)
    elif mode == "tense": f[:] = desat(f, 0.45); tint(f, (60, 110, 170), 0.12); vignette(f, 0.7)
    elif mode == "mirage": tint(f, (80, 190, 250), 0.12); vignette(f, 0.35)
    elif mode == "sea": grade(f, "vivid")
    return f

VG = 1720   # ground line used in most desert/town scenes (scene px)

# ------------------------------------------------------------------ SEQ 0 — HOOK: wood vs. real
def s01(t, d):   # spur on the dust + pocket watch at twelve
    f, cam = tower(1700, 1650, 2.6, 6)
    u = q(t)
    zago(f, cam, 1820, VG, s=3.4, turn=1, flip=-1, idle=0.2, legL=(10, 0), legR=(-10, 0))
    put(f, cam, spur(), 1790, VG - 12, 50, rot=200 * u)
    w = watch_face(); blit(f, w, M3(W / 2 - 250, 420 + 6 * math.sin(t * 3), -8, 0.95) @ M3(-200, -200))
    look(f, "tense"); return f

def s02(t, d):   # Zago's hand on the revolver grip, finger twitching
    f, cam = tower(1800, 1330, 1.7, 7)
    tw = 6 * math.sin(t * 30) * (q(t) > 0.6)
    zago(f, cam, 2000, VG, s=3.4, flip=-1, armR=(100 + tw, -20), held=(REV, 46, 5, (0.3, 0.55)), front=(False, True), idle=0.3)
    look(f, "tense"); return f

def s03(t, d):   # Viko's hand on the sheathed sword, sweat
    f, cam = tower(1620, 1300, 1.6, 7)
    viko(f, cam, 1500, VG, s=3.3, armR=(25, 80), held=(SHEATHED, 120, 60, (0.15, 0.85)), front=(False, True), idle=0.4)
    sweat(f, cam, 1500, VG - 3.3 * 255, t, n=3)
    look(f, "tense"); return f

def s04(t, d):   # wide from behind Viko: the empty noon street, two figures
    f, cam = ghost(1700, 1250, 1.1 + 0.02 * t, 2.5)
    tk = talkpose(SHOTS_T(t), ["W01"], 0.6)
    zago(f, cam, 1720, 1380, s=1.3, flip=-1, held=(REV, 46, 95, (0.2, 0.7)), armR=(20, 70), front=(False, True), idle=0.3)
    viko(f, cam, 1650, 1980, s=3.6, turn=0.0, armR=(25, 80), held=(SHEATHED, 120, 60, (0.15, 0.85)), legL=(4 * math.sin(t * 40), 0), legR=(-4 * math.sin(t * 40), 0), tk=tk)
    tumble = (t * 500) % 2600
    put(f, cam, SH.tumbleweed(), 600 + tumble, 1500 - abs(math.sin(t * 6)) * 60, 120, rot=t * 400)
    look(f, "noon"); return f

def card(t, d):
    f = flat((20, 18, 26))
    a = clamp(t / 0.2)
    E.draw_card(f, ["چند ساعت قبل"], W / 2, H / 2 - 200, scale=0.8 * (0.85 + 0.15 * ease(a)), alpha=a, size=100, rot=-3)
    return f

# ------------------------------------------------------------------ SEQ 1 — desert race
PAPER = "rig2/props/paper-ball.png"
def s05(t, d):
    f, cam = desert(1500 + 400 * t, 1250, 1.2, 2)
    u = q(t)
    put(f, cam, PAPER, 1900 + 420 * t, 1050 - 120 * abs(math.sin(u * 3)), 70, rot=300 * u)
    x = 1300 + 400 * t
    viko(f, cam, x, VG, s=3.0, flip=1, turn=1, mo=run(u * 3.2, 1.2)); wheel_legs(f, cam, x, VG, 3.0, t)
    dust(f, cam, x - 260, VG - 20, 140, t, n=2, alpha=0.8)
    look(f, "desert"); return f

def s06(t, d):   # feet close-up, sand flying
    f, cam = desert(1560, VG - 200, 2.2, 6)
    u = q(t); x = 1600
    viko(f, cam, x, VG, s=3.0, flip=1, turn=1, mo=run(u * 3.4, 1.3)); wheel_legs(f, cam, x, VG, 3.0, t)
    for i in range(10):
        k_ = (t * 3 + i * 0.1) % 1
        p = cam.mat() @ np.array([x - 80 - 500 * k_, VG - 30 - 200 * math.sin(k_ * math.pi) * (0.5 + i % 3 * 0.3), 1])
        cv2.circle(f, (int(p[0]), int(p[1])), 9, (90, 170, 230), -1, cv2.LINE_AA)
    look(f, "desert"); return f

def s07(t, d):   # Zago on horseback overtakes, dust cloud on Viko
    u = q(t)
    f, cam = desert(1700, 1250, 1.15, 2) if u < 1.7 else desert(1620, 1350, 1.9, 5) if u < 4.2 else desert(1700, 1250, 1.45, 3)
    hx = lerp(900, 2900, clamp(u / 1.6))
    tk = talkpose(SHOTS_T(t), ["W02"], 1.2)
    viko(f, cam, 1600, VG, s=2.9, flip=1, turn=0.4, armL=(120 + 30 * math.sin(t * 12), 40), armR=(30, 70), lean=6, tk=tk)
    horse(f, cam, hx, VG + 20, 620, flip=1, t=t)
    if u > 0.6: dust(f, cam, 1600, VG - 120, 300, t, n=4, alpha=clamp(1.6 - u * 0.6))
    look(f, "desert"); return f

def s08(t, d):   # Zago turns on the horse, two-finger mocking hat tip
    f, cam = desert(2100 + 120 * t, 1070, 1.3, 4)
    u = q(t); tip = math.sin(clamp((u - 0.4) / 0.8) * math.pi)
    horse(f, cam, 2100 + 120 * t, VG + 20, 700, flip=1, t=t,
          rider_kw=dict(head_rot=-15, armL=(150, 40), hat=(0, -25 * tip, -12 * tip, 1.0), turn=0.3))
    look(f, "desert"); return f

def s09(t, d):   # Viko pulls his hat down tight
    f, cam = desert(*FR(1600, VG, HV * 3.2, 0.75), 5)
    u = q(t); pull = ease(clamp(u / 0.4))
    tk = talkpose(SHOTS_T(t), ["W03"], 1.2)
    viko(f, cam, 1600, VG, s=3.2, armL=(160, -40), armR=(160, -40), hat=(0, 14 * pull, 0, 1.0), front=(True, True), tk=tk)
    mark(f, cam, "spark", 1600 + 150, VG - 3.2 * 280, 80, u, 0.5)
    look(f, "desert"); return f

def s10(t, d):   # tracking: Viko accelerates, legs a blur, catches up with the horse
    f, cam = desert(1600 + 900 * t, 1250, 1.1, 2)
    u = q(t); x = 1300 + 900 * t + 240 * ease(clamp(u / 2.0))
    horse(f, cam, 1900 + 900 * t, VG + 20, 600, flip=1, t=t)
    viko(f, cam, x, VG, s=2.8, flip=1, turn=1, mo=run(u * 4.5, 1.4), lean=-14); wheel_legs(f, cam, x, VG, 2.8, t * 1.5)
    look(f, "desert"); return f

def s11(t, d):   # side by side; Viko's tongue out (shown as sweat + effort marks)
    f, cam = desert(1700 + 900 * t, 1300, 1.35, 3)
    u = q(t)
    horse(f, cam, 1950 + 900 * t, VG + 20, 640, flip=1, t=t)
    x = 1500 + 900 * t
    viko(f, cam, x, VG, s=2.9, flip=1, turn=1, mo=run(u * 4.5, 1.4), lean=-16); wheel_legs(f, cam, x, VG, 2.9, t * 1.5)
    sweat(f, cam, x, VG - 2.9 * 260, t, n=3)
    look(f, "desert"); return f

def s12(t, d):   # he leaps... and falls flat on the sand
    f, cam = desert(1650, 1300, 1.0, 3)
    u = q(t)
    p = clamp(u / 0.7); fall = clamp((u - 0.7) / 0.25)
    x = lerp(1300, 1850, p); y = VG - 300 * math.sin(p * math.pi) * (1 - fall)
    if fall < 1:
        viko(f, cam, x, y, s=2.9, flip=1, turn=1, lean=-30 - 40 * p, armL=(150, 0), armR=(150, 0), legL=(-40, -30), legR=(40, -40))
    else:
        viko(f, cam, 1900, VG + 10, s=2.9, flip=1, turn=1, body_rot=-88, armL=(150, 0), armR=(150, 0), idle=0)
        dust(f, cam, 1900, VG, 160, t, n=2, alpha=max(0, 1 - (u - 1.0)))
        mark(f, cam, "spark", 1950, VG - 200, 70, u, 0.95, 1.4)
    look(f, "desert"); return f

# ------------------------------------------------------------------ SEQ 2 — the vultures
def lying_viko(f, cam, x, y, s, tk=None, eye=False, **kw):
    base = dict(flip=1, turn=1, body_rot=-88, armL=(160, 0), armR=(150, 0), idle=0.2); base.update(kw)
    viko(f, cam, x, y, s=s, tk=tk, **base)

def s13(t, d):
    f, cam = desert(1300, VG - 250, 1.15, 5)
    tk = talkpose(SHOTS_T(t), ["W04"], 0.6)
    lying_viko(f, cam, 1700, VG + 10, 3.0, tk=tk, armR=(150 + 25 * amp(SHOTS_T(t), ["W04"]), -20))
    look(f, "desert"); return f

def s14(t, d):   # two big shadows, camera tilts up: two vultures circling
    u = ease(clamp(t / d)); f, cam = desert(1350, lerp(1450, 900, u), 1.1, 4)
    lying_viko(f, cam, 1700, VG + 10, 3.0)
    for i in range(2):
        a = t * 2.2 + i * math.pi
        vulture(f, cam, "glide", 1350 + 300 * math.cos(a), 650 + 90 * math.sin(a), 230, flip=1 if math.sin(a) < 0 else -1, who=("mr", "mrs")[i], t=t)
    look(f, "desert"); return f

def s15(t, d):   # they land; tie straightened, hat straightened; introduction
    f, cam = desert(1300, 1204, 0.95, 4)
    u = q(t); land = ease(clamp(u / 0.6))
    lying_viko(f, cam, 1900, VG + 10, 2.6)
    vulture(f, cam, "land" if land < 1 else "stand", 1000, lerp(1200, VG, land), 420, flip=1, who="mr", talk=("W05",), t=t)
    vulture(f, cam, "land" if land < 1 else "stand", 760, lerp(1100, VG, land), 380, flip=1, who="mrs", t=t)
    name_card(f, ["آقا و خانم کرکس"], t, 0.9)
    look(f, "desert"); return f

def s16(t, d):   # Viko 'dead' (holding his breath); the couple talks over him
    f, cam = desert(*pick(SHOTS_T(t), [("W06", (820, 1462, 1.9)), ("W07", (1080, 1462, 1.9)), ("W08", (850, 1462, 2.1))], (1300, 1204, 0.95)), 5)
    lying_viko(f, cam, 1900, VG + 10, 2.6, squash=1.0 + 0.04 * math.sin(t * 2))
    vulture(f, cam, "stand", 1000, VG, 420, flip=1, who="mr", talk=("W07",), t=t)
    vulture(f, cam, "stand", 760, VG, 380, flip=1, who="mrs", talk=("W06", "W08"), t=t)
    look(f, "desert"); return f

def s17(t, d):   # Mr Vulture sniffs the hat
    f, cam = desert(1180, 1448, 1.8, 6)
    u = q(t); lean = 18 + 10 * math.sin(u * 8)
    lying_viko(f, cam, 1900, VG + 10, 2.6)
    vulture(f, cam, "hunch", 1020, VG, 460, flip=1, who="mr", talk=("W09",), t=t, rot=lean * 0.5)
    for i in range(3): E.draw_fx(f, cam, "dash", 1180 - i * 30, VG - 170 - i * 25, 50, rot=20, alpha=0.7)
    look(f, "desert"); return f

def s18(t, d):   # Viko opens 'one eye' (sits up), nose to beak: "I'm alive!"
    f, cam = desert(1420, 1393, 1.5, 6)
    u = q(t); up = ease(clamp(u / 0.3))
    tk = talkpose(SHOTS_T(t), ["W10"], 1.5)
    viko(f, cam, 1620, VG + 10, s=2.8, flip=-1, turn=0.6, body_rot=88 - 70 * up, sit=up, armL=(150, 0), armR=(150, 20), tk=tk)
    vulture(f, cam, "stand", 1250, VG, 460, flip=1, who="mr", t=t, rot=10)
    mark(f, cam, "!", 1270, VG - 520, 120, u, 0.35)
    look(f, "desert"); return f

def s19(t, d):   # both vultures spread wings and scream, feathers fly
    f, cam = desert(1900, 1350, 1.7, 4)
    shk = shake(t, 10 * clamp(1 - t))
    cam = Cam(1900 + shk[0], 1350 + shk[1], 1.7); f = blur(render_bg("bg-desert-dunes", cam), 4)
    vulture(f, cam, "alarm", 1750, VG, 520, flip=-1, who="mr", talk=("W11",), t=t)
    vulture(f, cam, "alarm", 2150, VG, 470, flip=-1, who="mrs", talk=("W11",), t=t)
    for i in range(10):
        k_ = (t * 1.2 + i * 0.1) % 1
        put(f, cam, SH.leaf((60, 40, 30, 255)), 1950 + (i - 5) * 80 * (1 + k_), VG - 400 - 300 * k_ + 400 * k_ * k_, 50, rot=t * 300 + i * 40, alpha=1 - k_)
    look(f, "desert"); return f

def s20(t, d):   # they flee; Mrs Vulture shouts from above
    f, cam = desert(1700 + 240 * t, 900, 1.3, 3)
    u = q(t)
    vulture(f, cam, "flap", 1500 + 250 * t, 1000 - 120 * t, 300, flip=1, who="mr", t=t)
    vulture(f, cam, "fly", 1850 + 230 * t, 800 - 110 * t, 280, flip=1, who="mrs", talk=("W12",), t=t)
    look(f, "desert"); return f

def s21(t, d):   # Viko gets up, looks at the sky, sighs with relief
    f, cam = desert(*FR(1650, VG, HV * 3.0, 0.6), 5)
    u = q(t); up = ease(clamp(u / 0.5))
    viko(f, cam, 1650, VG, s=3.0, sit=1 - up, head_rot=-12 * up, armL=(40 + 30 * up, 20), armR=(40 + 30 * up, 20), squash=1 - 0.05 * math.sin(clamp((u - 0.8) / 0.6) * math.pi))
    look(f, "desert"); return f

# ------------------------------------------------------------------ SEQ 3 — the old cactus
CAC_X = 2150
def s22(t, d):   # the paper lands on a big cactus; Viko runs in
    f, cam = desert(1900, 1250, 1.15, 2)
    u = q(t)
    p = clamp(u / 1.0)
    put(f, cam, PAPER, lerp(1500, CAC_X + 30, p), lerp(900, 1180, p) - 100 * math.sin(p * math.pi), 60, rot=300 * u)
    cactus(f, cam, CAC_X, VG, 700, t=t)
    x = lerp(1250, 1700, clamp(u / 1.4)); viko(f, cam, x, VG, s=2.8, flip=1, turn=1, mo=run(u * 3, 1.1))
    look(f, "desert"); return f

def s23(t, d):   # Viko reaches out — the cactus snaps at him
    f, cam = desert(1950, 1250, 1.55, 4)
    u = q(t)
    cactus(f, cam, CAC_X, VG, 700, pose="cactus-shake" if u > 0.25 else "cactus-big", talk=("W13",), t=t)
    put(f, cam, PAPER, CAC_X + 30, 1180, 60)
    viko(f, cam, 1750, VG, s=2.9, flip=1, turn=0.5, armR=(110 - 60 * clamp((u - 0.25) / 0.2), 10), lean=-4)
    name_card(f, ["کاکتوس پیر"], t, 0.6)
    look(f, "desert"); return f

def s24(t, d):   # the argument
    u = q(t); T_ = SHOTS_T(t)
    f, cam = desert(*pick(T_, [("W14", FR(1720, VG, HV * 2.9, 0.68)), ("W15", FR(CAC_X, VG, 760, 0.62)), ("W16", FR(1740, VG, HV * 2.9, 0.75)), ("W17", FR(CAC_X - 40, VG, 760, 0.7))], (1950, 1250, 1.55)), 4)
    angry = T_ > LS["W17"] - 0.1
    cactus(f, cam, CAC_X, VG, 700, pose="cactus-angry" if angry else "cactus-big", talk=("W15", "W17"), t=t)
    put(f, cam, PAPER, CAC_X + 30, 1180, 60)
    tk = talkpose(T_, ["W14", "W16"], 1.3); a = amp(T_, ["W14", "W16"])
    viko(f, cam, 1720, VG, s=2.9, flip=1, turn=0.4, armR=(60 + 80 * a, 20), armL=(20, 10), tk=tk)
    mark(f, cam, "!", 1720 + 90, VG - 2.9 * 300, 100, T_, LS["W14"], LS["W14"] + 0.8)
    if angry:
        for i in range(3): E.draw_fx(f, cam, "dash", CAC_X - 80 + i * 80, VG - 760, 60, rot=90, alpha=0.8)
    look(f, "desert"); return f

def s25(t, d):   # all the spikes fire like arrows; Viko dives
    f, cam = desert(1720, 1300, 1.0, 3)
    u = q(t)
    cactus(f, cam, CAC_X, VG, 700, pose="cactus-shoot", t=t)
    spikes(f, cam, CAC_X - 100, 1350, t * 0.8, n=16)
    dive = ease(clamp(u / 0.4))
    viko(f, cam, lerp(1750, 1500, dive), VG - 120 * math.sin(dive * math.pi), s=2.9, flip=-1, turn=1, body_rot=80 * dive, armL=(160, 0), armR=(160, 0))
    look(f, "desert"); return f

def s26(t, d):   # Zago and horse arrive at that moment: spikes stick in Zago's back; he jumps, the horse rears, they bolt
    f, cam = desert(1600, 1250, 1.3, 3)
    u = q(t)
    hx = lerp(2600, 1700, clamp(u / 0.8))
    if u < 1.0:
        horse(f, cam, hx, VG + 20, 620, flip=-1, t=t)
    elif u < 1.8:
        horse(f, cam, 1700, VG + 20, 640, flip=-1, t=t, pose="horse-rear", rider_kw=dict(armL=(160, 0), armR=(160, 0), bob=-60 * abs(math.sin(u * 9))))
        mark(f, cam, "!", 1600, VG - 900, 140, u, 1.0)
    else:
        horse(f, cam, lerp(1700, 300, clamp((u - 1.8) / 0.8)), VG + 20, 620, flip=-1, t=t)
    if u > 0.7:   # spikes stuck in Zago's back: small green lines near the rider
        for i in range(6):
            p = cam.mat() @ np.array([(hx if u < 1.0 else (1700 if u < 1.8 else lerp(1700, 300, clamp((u - 1.8) / 0.8)))) + 60 + i * 12, VG - 560 + i * 14, 1])
            cv2.line(f, (int(p[0]), int(p[1])), (int(p[0] + 30), int(p[1] - 10)), (60, 90, 40), 5, cv2.LINE_AA)
    look(f, "desert"); return f

def s27(t, d):   # Viko peeks from behind a rock; the cactus is not amused
    T_ = SHOTS_T(t); u = q(t)
    f, cam = desert(*pick(T_, [("W18", (1650, 1400, 2.2)), ("W19", (CAC_X, 1250, 1.8))], (1950, 1300, 1.55)), 4)
    cactus(f, cam, CAC_X, VG, 700, pose="cactus-angry", talk=("W19",), t=t)
    tk = talkpose(T_, ["W18"], 1.5)
    viko(f, cam, 1650, VG + 160, s=2.9, flip=1, turn=0.3, armL=(160, -10), armR=(160, -10), tk=tk)
    put(f, cam, SH.cloud(), 1650, VG + 60, 330)     # the 'rock' in front (flat sand-coloured mound)
    look(f, "desert"); return f

def s28(t, d):   # wind takes the paper; Viko after it
    f, cam = desert(2000 + 300 * t, 1250, 1.2, 2)
    u = q(t)
    put(f, cam, PAPER, CAC_X + 30 + 700 * u, 1180 - 300 * u, 60, rot=400 * u)
    cactus(f, cam, CAC_X, VG, 700, t=t)
    viko(f, cam, 1500 + 700 * u, VG, s=2.8, flip=1, turn=1, mo=run(u * 3.2, 1.2))
    look(f, "desert"); return f

# ------------------------------------------------------------------ SEQ 4 — the mirage
MCITY = (1700, 1000)
def mcity(f, cam, t, x=None, y=None, h=520, talk=(), alpha=1.0, pop=0.0):
    spr = S(P2 + "mirage-city.png")
    x = MCITY[0] if x is None else x; y = MCITY[1] if y is None else y
    a = amp(SHOTS_T(t), list(talk)) if talk else 0.0
    sq = 1 + 0.05 * a * math.sin(t * 25)
    k = h / spr.shape[0] * (1 + pop)
    tmp = f.copy()
    blit(tmp, spr, cam.mat() @ M3(x, y, 0, k * (1 + 0.03 * math.sin(t * 6)), k * sq) @ M3(-spr.shape[1] / 2, -spr.shape[0]), alpha * (1 - pop))
    # heat shimmer: shift rows of the city a little
    m = np.abs(tmp.astype(int) - f.astype(int)).sum(2) > 6
    ys = np.where(m.any(1))[0]
    if len(ys):
        for yy in range(ys.min(), ys.max() + 1, 3):
            dx = int(6 * math.sin(yy * 0.05 + t * 8))
            tmp[yy:yy + 3] = np.roll(tmp[yy:yy + 3], dx, axis=1)
    f[:] = np.where(m[..., None] | (np.abs(tmp.astype(int) - f.astype(int)).sum(2) > 6)[..., None], tmp, f)

def s29(t, d):
    f, cam = mirage_bg(1700, 1150, 1.25, 3)
    mcity(f, cam, t)
    tk = talkpose(SHOTS_T(t), ["W20"], 1.5)
    viko(f, cam, 1350, 1850, s=3.0, flip=1, armL=(150, -20), armR=(150, -20), bob=-abs(math.sin(q(t) * 10)) * 30, tk=tk)
    look(f, "mirage"); return f

def s30(t, d):   # both run towards the city from both sides without seeing each other; the city sells
    f, cam = mirage_bg(1700, 1250, 1.1, 3)
    u = q(t)
    mcity(f, cam, t, talk=("W21",))
    name_card(f, ["شهر سراب"], t, 0.5)
    viko(f, cam, 900 + 250 * t, 1800, s=2.4, flip=1, turn=1, mo=run(u * 3, 1.0))
    zago(f, cam, 2500 - 250 * t, 1800, s=2.4, flip=-1, turn=1, mo=run(u * 3, 1.0))
    look(f, "mirage"); return f

def s31(t, d):   # the city backs away at the same speed
    f, cam = mirage_bg(1700, 1150, 1.25, 3)
    u = q(t); T_ = SHOTS_T(t)
    mcity(f, cam, t, y=1100 - 80 * u, h=520 * (1 - 0.25 * clamp(u / 2)), talk=("W23",))
    tk = talkpose(T_, ["W22"], 1.5)
    viko(f, cam, 1300 + 150 * t, 1850, s=3.0, flip=1, turn=0.5, armR=(150, -20), mo=run(u * 3, 0.9), tk=tk)
    look(f, "mirage"); return f

def s32(t, d):   # both stop — and see each other. Sharp look.
    f, cam = mirage_bg(1700, 1350, 1.6, 4)
    u = q(t); turn_ = ease(clamp(u / 0.3))
    viko(f, cam, 1450, 1850, s=3.0, flip=1, turn=1 - turn_ * 0.6, head_rot=-6)
    zago(f, cam, 1960, 1850, s=3.0, flip=-1, turn=1 - turn_ * 0.6, head_rot=6)
    if u > 0.5:
        for i in range(3): E.draw_fx(f, cam, "dash", 1700, 1300 + i * 40, 60, alpha=0.9)
    look(f, "mirage"); return f

def s33(t, d):   # the city turns around and charges at them
    f, cam = mirage_bg(1700, 1250, 1.2, 3)
    u = q(t); g_ = ease(clamp(u / 2.2))
    mcity(f, cam, t, y=1100 + 700 * g_, h=520 * (1 + 1.4 * g_), talk=("W24",))
    viko(f, cam, 1450, 1850, s=2.6, flip=1, armL=(150, -30), armR=(150, -30))
    zago(f, cam, 1960, 1850, s=2.6, flip=-1, armL=(150, -30), armR=(150, -30))
    mark(f, cam, "!", 1450, 1850 - 2.6 * 300, 110, u, 0.4); mark(f, cam, "!", 1960, 1850 - 2.6 * 300, 110, u, 0.5)
    look(f, "mirage"); return f

def s34(t, d):   # chase: Viko and Zago flee side by side, the city behind
    f, cam = mirage_bg(1500 - 600 * t, 1250, 1.15, 3)
    u = q(t)
    mcity(f, cam, t, x=2300 - 600 * t + 120 * math.sin(t * 3), y=1900, h=900)
    viko(f, cam, 1450 - 600 * t, 1850, s=2.6, flip=-1, turn=1, mo=run(u * 4.2, 1.3)); wheel_legs(f, cam, 1450 - 600 * t, 1850, 2.6, t)
    zago(f, cam, 1150 - 600 * t, 1850, s=2.6, flip=-1, turn=1, mo=run(u * 4.2, 1.3)); wheel_legs(f, cam, 1150 - 600 * t, 1850, 2.6, t + 0.3)
    look(f, "mirage"); return f

def s35(t, d):   # sudden brake — the city pops like a bubble
    f, cam = mirage_bg(1500, 1250, 1.15, 3)
    u = q(t); pop = clamp((u - 0.5) / 0.3)
    if pop < 1: mcity(f, cam, t, x=2300, y=1900, h=900, pop=pop * 0.6)
    if pop > 0: sparkles(f, cam, 2300, 1500, 300 + 500 * pop, t, n=10, size=80)
    viko(f, cam, 1450, 1850, s=2.6, flip=-1, turn=1, lean=20, legR=(40, 0))
    zago(f, cam, 1150, 1850, s=2.6, flip=-1, turn=1, lean=20, legR=(40, 0))
    look(f, "mirage"); return f

def s36(t, d):   # side by side, panting; they look at each other... and quickly step apart
    f, cam = mirage_bg(1650, 1350, 1.6, 4)
    u = q(t); apart = ease(clamp((u - 1.4) / 0.4))
    viko(f, cam, 1550 - 250 * apart, 1850, s=3.0, flip=1, turn=0.3, squash=1 + 0.04 * math.sin(t * 14), head_rot=-8 if u > 0.6 else 0)
    zago(f, cam, 1800 + 250 * apart, 1850, s=3.0, flip=-1, turn=0.3, squash=1 + 0.04 * math.sin(t * 14 + 1), head_rot=8 if u > 0.9 else 0)
    sweat(f, cam, 1550, 1850 - 3 * 260, t)
    look(f, "mirage"); return f

# ------------------------------------------------------------------ SEQ 5 — the dead town at noon
def s37(t, d):   # the paper blows into the empty street and drops
    f, cam = ghost(1700, 1300 + 30 * t, 1.2, 2.5)
    u = q(t); p = clamp(u / 1.6)
    put(f, cam, PAPER, lerp(900, 1700, p), lerp(900, 1600, p) - 200 * math.sin(p * 3), 55, rot=500 * p)
    put(f, cam, SH.tumbleweed(), 400 + 600 * t, 1550 - abs(math.sin(t * 6)) * 50, 110, rot=t * 400)
    look(f, "noon"); return f

def s38(t, d):   # clocktower: both enter from either end, the paper between them
    f, cam = tower(1750, 1350, 1.0, 2.5)
    u = q(t); p = ease(clamp(u / 0.8))
    put(f, cam, PAPER, 1750, VG - 25, 55)
    tk = talkpose(SHOTS_T(t), ["W25"], 1.3)
    viko(f, cam, lerp(900, 1300, p), VG, s=2.4, flip=1, turn=0.3 if p >= 1 else 1, mo=walk(u * 2) if p < 1 else None, armR=(60, 20), tk=tk)
    zago(f, cam, lerp(2600, 2200, p), VG, s=2.4, flip=-1, turn=0.3 if p >= 1 else 1, mo=walk(u * 2) if p < 1 else None)
    look(f, "noon"); return f

def s39(t, d):   # Zago draws the revolver and spins it on his finger
    f, cam = tower(*FR(2200, VG, HZ * 3.2, 0.75), 6)
    u = q(t); spin = 720 * clamp((u - 0.3) / 1.2)
    zago(f, cam, 2200, VG, s=3.2, flip=-1, turn=0.2, armR=(100, -20), held=(REV, 46, 5 + spin, (0.3, 0.55)), front=(False, True))
    look(f, "noon"); return f

def s40(t, d):   # Viko: revolver... sword... revolver. Backs off.
    f, cam = tower(*FR(1260, VG, HV * 3.1, 0.75), 6)
    u = q(t); T_ = SHOTS_T(t)
    tk = talkpose(T_, ["W26"], 1.3); back = 120 * clamp(u / 2)
    look_dir = 1 if (u * 2.5) % 2 < 1 else -1
    viko(f, cam, 1300 - back, VG, s=3.1, flip=1, turn=0.3, head_rot=8 * look_dir, armR=(30, 70), held=(SHEATHED, 120, 60, (0.15, 0.85)),
         armL=(110, 20), legL=(-15 * math.sin(u * 12), 0), front=(False, True), tk=tk)
    sweat(f, cam, 1300 - back, VG - 3.1 * 260, t, n=3)
    look(f, "noon"); return f

def s41(t, d):   # the clock: DONG. Noon.
    f, cam = bgb("bg-clock-face", 1700, 960, 1.0 + 0.08 * clamp(t / 0.15) - 0.04 * clamp(t / 0.6), 0)
    look(f, "tense"); return f

def s42(t, d):   # finger on the trigger
    f, cam = tower(1950, 1330, 1.8, 8)
    zago(f, cam, 2150, VG, s=3.2, flip=-1, armR=(100, -20), held=(REV, 46, 5, (0.3, 0.55)), front=(False, True), idle=0)
    look(f, "tense"); return f

def s43(t, d):   # BANG! the hat gets a hole, air whistles out
    f, cam = tower(1500, 1170, 2.0, 6)
    sh_ = shake(t, 18 * clamp(1 - t * 2)); cam = Cam(1500 + sh_[0], 1170 + sh_[1], 2.0); f = blur(render_bg("bg-dead-town-clocktower", cam), 6)
    viko(f, cam, 1500, VG, s=3.2, idle=0, hat=(0, -18 * clamp(1 - t * 3), 4, 1.0))
    hat_hole(f, cam, 1500, VG, 3.2)
    for i in range(4):
        E.draw_fx(f, cam, "dash", 1500 + 40 + 40 * i, VG - 3.2 * 262 - 30 - 25 * i, 50, rot=-60, alpha=clamp(1 - t))
    if t < 0.25: f[:] = np.clip(f.astype(int) + 90, 0, 255).astype(np.uint8)   # muzzle flash
    look(f, "noon"); return f

def s44(t, d):   # Viko holds the hat, finger over the hole. Silence. Then:
    f, cam = tower(1500, 1170, 2.0, 6)
    T_ = SHOTS_T(t); tk = talkpose(T_, ["W27"], 1.8)
    viko(f, cam, 1500, VG, s=3.2, armL=(165, -60), armR=(30, 20), squash=1 + 0.06 * amp(T_, ["W27"]), tk=tk)
    hat_hole(f, cam, 1500, VG, 3.2)
    if T_ > LS["W27"]:
        for i in range(3):
            uu = (t * 1.5 + i / 3) % 1
            E.draw_fx(f, cam, "dash", 1500 + (i - 1) * 80, VG - 3.2 * 300 - 120 * uu, 60, rot=90, alpha=1 - uu)
    look(f, "noon"); tint(f, (40, 40, 200), 0.18 * clamp((T_ - LS["W27"]) * 2)); return f

def s45(t, d):   # he draws with both hands: the wooden sheath falls, a steel blade comes out, a glint
    f, cam = tower(*FR(1500, VG, HV * 3.2, 0.6), 6)
    u = q(t); draw = ease(clamp(u / 0.6))
    viko(f, cam, 1500, VG, s=3.2, armL=(60 + 100 * draw, 40), armR=(60 + 100 * draw, 40), front=(True, True),
         held=(blade(), 260, 180 - 10 * draw, (0.5, 0.1)) if draw > 0.5 else (SHEATHED, 120, 60, (0.15, 0.85)))
    if draw > 0.5:
        fall = clamp((u - 0.6) / 0.5)
        put(f, cam, SHEATHED, 1620, lerp(1350, VG - 20, fall * fall), 300, rot=60 + 80 * fall)
        a = clamp((u - 0.7) / 0.2) * (1 - clamp((u - 1.3) / 0.3))
        if a > 0: put(f, cam, P2 + "clash-glint.png", 1500 + 40, VG - 3.2 * 420, 220, alpha=a, rot=20 * u)
    look(f, "noon"); return f

def s46(t, d):   # Viko stares at the blade, then at himself
    f, cam = tower(1500, 1170, 2.0, 7)
    T_ = SHOTS_T(t); tk = talkpose(T_, ["W28"], 1.3)
    viko(f, cam, 1500, VG, s=3.2, armR=(100, 60), held=(blade(), 260, 120, (0.5, 0.1)), front=(False, True), head_rot=10 * math.sin(t * 2), tk=tk)
    mark(f, cam, "q", 1500 + 140, VG - 3.2 * 310, 110, t, 0.2)
    look(f, "noon"); return f

def s47(t, d):   # Zago frozen too; his hat jumps a centimetre
    f, cam = tower(2200, 1263, 2.0, 7)
    u = q(t); jump = math.sin(clamp((u - 0.4) / 0.4) * math.pi)
    zago(f, cam, 2200, VG, s=3.2, flip=-1, armR=(100, -20), held=(REV, 46, 5, (0.3, 0.55)), front=(False, True), hat=(0, -40 * jump, 0, 1.0), idle=0)
    look(f, "noon"); return f

def clash(f, cam, x, y, t, t0, big=1.0):
    if 0 <= t - t0 < 0.3:
        put(f, cam, P2 + ("clash-burst.png" if int(t0 * 10) % 2 else "clash-star.png"), x, y, 260 * big * (1 + (t - t0) * 2), alpha=1 - (t - t0) / 0.3, rot=(t0 * 300) % 360)

def duel(t, d, shots, n_count=False):
    f, cam = tower(1740, 1294, 1.15, 4)
    u = q(t)
    zago(f, cam, 2150, VG, s=2.8, flip=-1, armR=(100, -20), held=(REV, 46, 5, (0.3, 0.55)), front=(False, True),
         body_rot=-3 * any(0 <= t - s_ < 0.1 for s_ in shots))
    sw = 60 + 50 * math.sin(t * 9)
    viko(f, cam, 1470, VG, s=2.9, armR=(sw, 30), held=(blade(), 240, 150 + 40 * math.sin(t * 9), (0.5, 0.1)), front=(False, True),
         armL=(30, 10), lean=-4)
    for s_ in shots:
        clash(f, cam, 1560 + 40 * math.sin(s_ * 7), VG - 700 + 120 * math.cos(s_ * 5), t, s_)
        if 0 <= t - s_ < 0.12: put(f, cam, P2 + "clash-gunfire.png", 1980, VG - 560, 220)
    look(f, "noon"); return f

def s48(t, d): return duel(t, d, [0.3])
def s49(t, d):   # six shots, six sparks — Viko counts them
    base = LS["W29"] - SHOTS_T(0)
    seg = VD["W29"] / 6
    return duel(t, d, [base + 0.1 + i * seg for i in range(6)])

def s50(t, d):   # click. empty. click.
    f, cam = tower(1900, 1343, 1.3, 6)
    u = q(t)
    zago(f, cam, 2150, VG, s=3.0, flip=-1, armR=(100, -20), held=(REV, 46, 5, (0.3, 0.55)), front=(False, True), idle=0,
         head_rot=-10 * math.sin(u * 6))
    tk = talkpose(SHOTS_T(t), ["W30"], 1.0)
    viko(f, cam, 1650, VG, s=3.0, armR=(60, 30), held=(blade(), 240, 160, (0.5, 0.1)), front=(False, True), tk=tk)
    look(f, "noon"); return f

def s51(t, d):   # Viko leaps and cuts the barrel: the gun falls in three pieces
    f, cam = tower(1900, 1343, 1.3, 5)
    u = q(t); p = clamp(u / 0.6); cut = u > 0.6
    zago(f, cam, 2200, VG, s=3.0, flip=-1, armR=(100, -20), held=(gun_piece("grip"), 30, 80, (0.4, 0.6)) if cut else (REV, 46, 5, (0.3, 0.55)), front=(False, True), idle=0)
    viko(f, cam, lerp(1500, 1950, p), VG - 300 * math.sin(p * math.pi), s=3.0, flip=1, turn=0.5,
         armR=(170 - 200 * p, 0), held=(blade(), 240, 220 - 180 * p, (0.5, 0.1)), front=(False, True), legL=(-30 * math.sin(p * math.pi), -40), legR=(30 * math.sin(p * math.pi), -40))
    if cut:
        fall = clamp((u - 0.6) / 0.6)
        put(f, cam, gun_piece("frame"), 2040, lerp(1300, VG - 20, fall * fall), 70, rot=300 * fall)
        put(f, cam, gun_piece("barrel"), 1980, lerp(1280, VG - 20, fall ** 1.5), 60, rot=-400 * fall)
        clash(f, cam, 2050, 1290, u, 0.6, 1.3)
    look(f, "noon"); return f

def s52(t, d):   # Zago close-up: steam from under the hat, the hat straightens and bends again
    f, cam = tower(2200, 1263, 2.0, 7)
    u = q(t); snap = 1 if (u * 6) % 2 < 1 else 0
    zago(f, cam, 2200, VG, s=3.2, flip=-1, armR=(60, 70), held=(gun_piece("grip"), 32, 80, (0.4, 0.6)), front=(False, True), hat=(0, -12 * snap, 16 * snap, 1.0),
         bob=5 * math.sin(t * 30))
    for i in range(3):
        uu = (t * 1.4 + i / 3) % 1
        E.draw_fx(f, cam, "dash", 2200 + (i - 1) * 70, VG - 3.2 * 230 - 140 * uu, 60, rot=90, alpha=1 - uu)
    look(f, "noon"); return f

def s53(t, d):   # Zago throws the grip and jumps at Viko: DUST CLOUD; out fly a boot, hat, gun parts, the wooden sheath
    f, cam = tower(1750, 1300, 1.5, 4)
    u = q(t)
    if u < 0.4:
        zago(f, cam, lerp(2200, 1850, u / 0.4), VG - 200 * math.sin(u / 0.4 * math.pi), s=2.9, flip=-1, turn=1, armL=(160, 0), armR=(160, 0))
        viko(f, cam, 1450, VG, s=2.9, held=(blade(), 240, 160, (0.5, 0.1)), armR=(60, 30), front=(False, True))
    else:
        dust(f, cam, 1650, VG - 80, 520, t, n=5)
        items = [("rig/viko/boot.png", 80), (VIKO["hat"], 130), (gun_piece("barrel"), 60), (SHEATHED, 200), ("rig2/zago/boot.png", 80), (gun_piece("frame"), 70)]
        for i, (spr, hgt) in enumerate(items):
            ph = ((u - 0.4) * 1.3 + i / len(items)) % 1
            a = i / len(items) * 2 * math.pi
            put(f, cam, spr, 1650 + 600 * ph * math.cos(a), VG - 300 - 500 * ph * abs(math.sin(a)) + 300 * ph * ph, hgt, rot=500 * ph + i * 60)
        for i in range(4):
            E.draw_fx(f, cam, "spark", 1650 + 300 * math.cos(t * 9 + i), VG - 400 + 200 * math.sin(t * 7 + i), 90)
    look(f, "noon"); return f

# ------------------------------------------------------------------ SEQ 6 — the cliff
def s54(t, d):   # the paper shoots out of the cloud and rises
    f, cam = tower(1700, 1200, 1.4, 4)
    u = q(t)
    dust(f, cam, 1650, VG - 80, 520, t, n=5)
    put(f, cam, PAPER, 1650 + 300 * u, VG - 300 - 600 * u, 70, rot=500 * u)
    look(f, "noon"); return f

def s55(t, d):   # both tumble out of the cloud, dishevelled, and sprint
    f, cam = tower(1700, 1300, 1.4, 4)
    u = q(t)
    dust(f, cam, 1500, VG - 80, 480, t, n=4, alpha=clamp(1 - u * 0.5))
    viko(f, cam, 1650 + 500 * u, VG, s=2.8, flip=1, turn=1, mo=run(u * 3.5, 1.2), hat=(0, 0, 25, 1.0), held=(blade(), 220, 200, (0.5, 0.1)))
    zago(f, cam, 1500 + 450 * u, VG, s=2.8, flip=1, turn=1, mo=run(u * 3.5, 1.2), hat=(0, 0, -20, 1.0))
    look(f, "noon"); return f

def s56(t, d):   # Zago jumps on the horse; Viko grabs its tail and is dragged along
    f, cam = desert(1700 + 700 * t, 1300, 1.2, 2)
    u = q(t); hx = 1900 + 700 * t
    viko(f, cam, hx - 520, VG - 30, s=2.6, flip=1, turn=1, body_rot=-70, armR=(170, 0), armL=(170, 0), legL=(10 * math.sin(t * 30), 0), legR=(-10 * math.sin(t * 30), 0))
    dust(f, cam, hx - 700, VG, 150, t, n=2, alpha=0.8)
    horse(f, cam, hx, VG + 20, 620, flip=1, t=t)
    look(f, "desert"); return f

def s57(t, d):   # cliff edge: the horse stops dead, Zago is thrown — and Viko too
    f, cam = cliff(1300, 1250, 1.15, 3)
    u = q(t); stop = u > 0.6; p = clamp((u - 0.6) / 1.0)
    edge = 1650
    horse(f, cam, min(edge, 900 + 1000 * u), 1500, 600, flip=1, t=t if not stop else 0.0, pose=None if not stop else "horse-stand", rider=not stop)
    if stop:
        zago(f, cam, edge + 500 * p, 1300 - 400 * math.sin(p * 2.0) + 300 * p * p, s=2.6, flip=1, turn=1, body_rot=200 * p, armL=(160, 0), armR=(160, 0))
        viko(f, cam, edge - 200 + 650 * p, 1350 - 450 * math.sin(p * 2.0) + 250 * p * p, s=2.6, flip=1, turn=1, body_rot=-160 * p, armL=(160, 0), armR=(160, 0))
    look(f, "sea"); return f

def s58(t, d):   # the sea below; on the horizon a ship, the paper on its sail
    f, cam = cliff(1620, 1250, 1.0, 3)
    u = q(t)
    p = cam.mat() @ np.array([2050, 1010, 1])
    put(f, SC, PAPER, p[0] + 40, p[1] - 160 - 10 * math.sin(t * 3), 50, rot=10 * math.sin(t * 2))
    sparkles(f, SC, p[0] + 40, p[1] - 160, 70, t, n=4, size=40)
    tk = talkpose(SHOTS_T(t), ["W31"], 1.4)
    viko(f, cam, 1420, 1560, s=2.5, flip=1, turn=0.3, armR=(150, -10), held=(blade(), 200, 200, (0.5, 0.1)), tk=tk)
    zago(f, cam, 1200, 1560, s=2.5, flip=1, turn=0.3)
    look(f, "sea"); return f

def s59(t, d):   # they turn and look at each other: "let's jump together. just today."
    f, cam = cliff(*FR(1330, 1560, HV * 2.7, 0.6), 5)
    tk = talkpose(SHOTS_T(t), ["W32"], 1.0)
    viko(f, cam, 1450, 1560, s=2.7, flip=-1, turn=0.3, armR=(60, 50), held=(blade(), 200, 200, (0.5, 0.1)), armL=(70 + 30 * amp(SHOTS_T(t), ["W32"]), 30), tk=tk)
    zago(f, cam, 1200, 1560, s=2.7, flip=1, turn=0.3)
    look(f, "sea"); return f

def s60(t, d):   # Zago nods (hat bobs) — both jump
    f, cam = cliff(1350, 1183, 1.3, 4)
    u = q(t); nod = math.sin(clamp(u / 0.5) * math.pi * 2); jump = clamp((u - 0.8) / 0.9)
    y = 1560 - 500 * math.sin(jump * math.pi * 0.6)
    zago(f, cam, 1200 + 600 * jump, y, s=2.7, flip=1, turn=0.3, head_dy=10 * nod, hat=(0, 8 * nod, 0, 1.0), armL=(150 * (jump > 0), 0), armR=(150 * (jump > 0), 0))
    viko(f, cam, 1450 + 600 * jump, y, s=2.7, flip=1, turn=0.3, armL=(150 * (jump > 0), 0), armR=(150 * (jump > 0), 0), held=(blade(), 200, 200, (0.5, 0.1)))
    look(f, "sea"); return f

def s61(t, d):   # mid-air, Viko to camera
    u = q(t); fall = t * 60
    f, cam = cliff(1850, 1000 + fall, 1.2, 6)
    tk = talkpose(SHOTS_T(t), ["W33"], 1.4)
    zago(f, cam, 2200, 1100 + fall, s=2.6, flip=1, body_rot=20 * math.sin(t * 3), armL=(160, 0), armR=(160, 0))
    viko(f, cam, 1750, 1250 + fall, s=3.2, armR=(150, -30), held=(blade(), 240, 200, (0.5, 0.1)), armL=(160, -10), legL=(-20, -40), legR=(20, -30), tk=tk)
    for i in range(4): E.draw_fx(f, cam, "dash", 1500 + i * 150, 900 + fall + (i % 2) * 120, 80, rot=90, alpha=0.6)
    if u > 0.6:
        c = SH.follow_card("بخش بعدی"); a = clamp((u - 0.6) / 0.25)
        blit(f, c, M3(W / 2 + 180, 330, 0, 0.75 * (0.85 + 0.15 * a)) @ M3(-c.shape[1] / 2, -c.shape[0] / 2), a)
    look(f, "sea"); return f


# ------------------------------------------------------------------ frame
_cur = {"t0": 0.0}
def SHOTS_T(t): return _cur["t0"] + t

def frame(T):
    for name, t0, d in SHOTS:
        if t0 <= T < t0 + d or name == SHOTS[-1][0]:
            _cur["t0"] = t0
            E.IDLE_T = T
            f = globals()[name](T - t0, d)
            break
    for lid in LINES:
        if lid in LS:
            a0, a1 = LS[lid] - 0.05, LS[lid] + VD[lid] + 0.35
            if a0 <= T <= a1:
                al = min(clamp((T - a0) / 0.12), clamp((a1 - T) / 0.12))
                sp = sub_sprite(lid)
                blit(f, sp, M3(W / 2 - sp.shape[1] / 2, 1500 - sp.shape[0] / 2), al)
    return f

def render_chunk(args):
    i0, i1, path = args
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); return path

if __name__ == "__main__":
    args = sys.argv[1:]
    if "--stills" in args:
        k = args.index("--stills"); ts = [float(x) for x in args[k + 1].split(",")]; od = args[k + 2]; os.makedirs(od, exist_ok=True)
        for tt in ts: cv2.imwrite(os.path.join(od, f"s{tt:07.2f}.png"), frame(tt))
        sys.exit(0)
    if "--shots" in args:
        for n, t0, d in SHOTS: print(f"{n}\t{t0:.2f}\t{d:.2f}")
        print("TOTAL", round(TOTAL, 2)); sys.exit(0)
    out = args[0]; jobs = int(args[args.index("--jobs") + 1]) if "--jobs" in args else 4
    N = int(round(TOTAL * FPS)); step = 150; tmp = "/tmp/p2/chunks"; os.makedirs(tmp, exist_ok=True)
    work = [(i, min(N, i + step), f"{tmp}/c{i:06d}.mp4") for i in range(0, N, step)]
    with Pool(jobs) as pool:
        parts = []
        for j, pth in enumerate(pool.imap(render_chunk, work)):
            parts.append(pth); print("chunk", j + 1, "/", len(work), flush=True)
    with open(f"{tmp}/list.txt", "w") as fh:
        for pth in parts: fh.write(f"file '{pth}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt", "-c", "copy", out], check=True)
    print("done", out, round(TOTAL, 2))

