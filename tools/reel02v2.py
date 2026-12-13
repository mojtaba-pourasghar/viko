#!/usr/bin/env python3
"""Episode 1, part 2 «ظهر در شهر مرده» — v2 rebuild after the user's rejection of v1 (static puppets, wrong animal motion,
every shot close and from the same angle, Afghan-sounding dubbing).

Follows docs/17-episode-01-part-02-scenario.md (69 shots, size + angle per shot) and the bible rules 15-19:
- every character is built from jointed parts (tools/rig3/biped.py: Viko, Zago — head in 4 views, neck, chest, pelvis,
  upper arm + forearm + hand, thigh + shin + shoe, springy hat; tools/rig3/beasts.py: horse 4 legs x 3 + neck/head + mane +
  2-piece tail, vultures with 3-section wings and legs, cactus with 2-section arms and spikes).
  Motion = joint angles over time (planted-foot run/walk cycles, anticipation squats, squash/stretch, hat/tail/mane lag).
- every shot is framed at the size of the scenario table (WS / MS / CU / ECU measured on the main subject) and the vertical
  angle (پایین = low: camera low, verticals converge up; بالا = high: looking down) — the camera itself moves.
- one script for both deliveries (rule 19): VIKO_FMT=yt renders 1920x1080 with its own framing (same subject size per
  shot, wider surroundings), subtitles and cards re-laid for horizontal; no crop, no bars.
Usage: python3 tools/reel02v2.py out_silent.mp4 [--stills t1,t2,.. outdir] [--shots] [--csv path] [--sheet path] [--jobs N]
Needs TIMING=/tmp/v2/timing.json (tools/voice/build_reel02v2.py)
"""
import sys, os, math, subprocess, json
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "rig2"), os.path.join(HERE, "rig3")): sys.path.insert(0, p)
import numpy as np, cv2
from PIL import Image, ImageDraw
import engine as E
from engine import W, H, FPS, M3, blit, Cam, clamp, ease, lerp
from kit import *
import kit as K
from biped import biped, VIKO, ZAGO, idle, talk, run, walk, stand, crouch, Pen, INK, hexc
from beasts import horse, vulture, cactus, ride, capsule
from bgs import render_bg, bg_size
import shapes as SH

YT = W > H
FMT = "yt" if YT else "reel"
TIM = json.load(open(os.environ.get("TIMING", "/tmp/v2/timing.json")))
VD, ENV = TIM["dur"], TIM["env"]

# ------------------------------------------------------------------ speakers / subtitles (no diacritics)
SPK = {"viko": ("ویکو", (60, 141, 224)), "zago": ("زاگو", (170, 40, 120)), "mrv": ("آقای کرکس", (180, 60, 50)),
       "mrsv": ("خانم کرکس", (210, 90, 160)), "vv": ("کرکس‌ها", (190, 70, 110)), "cactus": ("کاکتوس پیر", (60, 150, 70)),
       "mirage": ("شهر سراب", (220, 150, 30))}
LINES = {
    "V01": ("viko", ["یه شمشیر چوبی... جلوی یه رولور واقعی.", "این می‌تونه بد تموم بشه."]), "Z01": ("zago", ["آخرین حرفت؟"]),
    "Z02": ("zago", ["بدو بدو پسرجون.", "تا غروب هم نمی‌رسی."]),
    "V02": ("viko", ["آهای! یه کم یواش‌تر!", "این‌جا صحراست، میدون مسابقه که نیست!"]), "V03": ("viko", ["خیلی خب! پس مسابقه!"]),
    "V04": ("viko", ["آب... فقط یه قطره..."]),
    "W05": ("mrv", ["سلام! من آقای کرکسم،", "این هم خانمم. منتظر مشتری‌ایم."]), "W06": ("mrsv", ["عزیزم، این یکی افتاد. تازه‌ست!"]),
    "W07": ("mrv", ["مرده‌ست؟"]), "W08": ("mrsv", ["بو کن."]), "W09": ("mrv", ["بوی ماجراجو می‌ده...", "یعنی تازه‌ست!"]),
    "W10": ("viko", ["تازه نیستم! زنده‌ام!"]), "W11": ("vv", ["زنده‌ست! دردسر!"]), "W12": ("mrsv", ["گفتم زنده‌ها دردسرن!"]),
    "W13": ("cactus", ["هی! دست نزن!", "این کاغذ روی من نشسته، یعنی مال منه!"]), "W14": ("viko", ["اون مال پدربزرگمه! بده به من!"]),
    "W15": ("cactus", ["یه قدم دیگه بیای،", "خارام رو شلیک می‌کنم!"]), "W16": ("viko", ["خار؟ تو که فقط یه گیاهی!"]),
    "W17": ("cactus", ["گیاه؟! من یه سربازم!"]), "Z03": ("zago", ["آآآی! کی این‌جا کاکتوس کاشته؟!"]), "W18": ("viko", ["حقش بود!"]),
    "W19": ("cactus", ["خنده‌دار نیست!", "ده سال کاشتمشون!"]), "W20": ("viko", ["شهر! آب! سایه!"]),
    "W21": ("mirage", ["بیا بیا! بهترین آب صحرا!", "فقط پنج دقیقه راه!"]), "W22": ("viko", ["وایسا!"]),
    "W23": ("mirage", ["نه نه! امروز تعطیلیم!"]), "Z04": ("zago", ["آب؟... نه. دروغه.", "همیشه همین‌طوره."]),
    "W24": ("mirage", ["...ولی امروز مجانیه!", "بدوید! تخفیف داریم!"]), "W25": ("viko", ["هی! اون کاغذ مال منه!"]),
    "Z05": ("zago", ["شمشیر چوبی؟ جدی؟", "زود تموم می‌شه."]), "W26": ("viko", ["وایسا وایسا!", "من فقط یه شمشیر چوبی دارم!"]),
    "W27": ("viko", ["کلاه پدربزرگم!!!"]), "W28": ("viko", ["...این چوبی بود! همیشه چوبی بود!", "چرا کسی بهم نگفت؟!"]),
    "Z06": ("zago", ["...اون چوبی نبود."]), "W29": ("viko", ["یک! دو! سه! چهار! پنج! شیش!"]), "Z07": ("zago", ["...یه لحظه صبر کن."]),
    "W30": ("viko", ["تموم شد؟"]), "Z08": ("zago", ["من که گفتم اسب رو نگه دار!"]), "W31": ("viko", ["اون کشتی!"]),
    "W32": ("viko", ["بیا با هم بپریم. فقط امروز."]), "Z09": ("zago", ["فقط امروز. فردا دشمنیم."]),
    "W33": ("viko", ["برای دیدن بخش بعدی،", "فالو کنید!"]),
}
SUB_Y = H - 130 if YT else 1500
CARD_Y = 150 if YT else 330
CARD_S = 0.5 if YT else 0.62

_subc = {}
def sub_sprite(lid):
    if lid in _subc: return _subc[lid]
    spk, lines = LINES[lid]; name, col = SPK[spk]
    if YT and len(lines) > 1 and sum(len(l) for l in lines) < 60: lines = [" ".join(lines)]
    fs = 50 if YT else 54
    f = E.font("Vazirmatn-ExtraBold.ttf", fs); fn = E.font("Vazirmatn-ExtraBold.ttf", 30 if YT else 32)
    ws = [f.getbbox(l, direction="rtl", language="fa")[2] - f.getbbox(l, direction="rtl", language="fa")[0] for l in lines]
    bw = min(1500 if YT else 1000, max(ws) + 90); lh = int(fs * 1.48); bh = lh * len(lines) + 46
    im = Image.new("RGBA", (bw + 20, bh + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 30, bw + 10, bh + 30], radius=26, fill=(22, 16, 24, 190))
    y = 30 + 23 + lh // 2
    for l in lines:
        d.text((bw // 2 + 10, y), l, font=f, fill=(255, 255, 255, 255), anchor="mm", direction="rtl", language="fa"); y += lh
    nb = fn.getbbox(name, direction="rtl", language="fa"); nw = nb[2] - nb[0] + 40
    d.rounded_rectangle([bw - nw - 10, 8, bw - 10, 56], radius=20, fill=tuple(col) + (255,))
    d.text((bw - 10 - nw // 2, 31), name, font=fn, fill=(255, 255, 255, 255), anchor="mm", direction="rtl", language="fa")
    _subc[lid] = E._to_pm(im); return _subc[lid]

# ------------------------------------------------------------------ shot table: (fn, scenario size, scenario angle, min s, lines)
# lines: [(id, offset)] ; offset None = right after the previous line
TABLE = [
    ("s01", "ECU", "low", 1.2, []), ("s02", "CU", "3/4F", 1.2, []), ("s03", "MS", "OTS", 2.0, []),
    ("s04", "WS", "high", 3.0, [("V01", 0.3), ("Z01", None)]), ("s05", "BLACK", "-", 1.6, []),
    ("s06", "WS", "high", 3.5, []), ("s07", "CU", "low/profile", 1.2, []), ("s08", "MS", "3/4B", 2.5, [("Z02", 0.4)]),
    ("s09", "WS", "profile", 2.0, []), ("s10", "CU", "3/4F", 2.0, [("V02", 0.3)]), ("s11", "MS", "3/4F", 2.0, []),
    ("s12", "MS", "low", 2.0, [("V03", 0.3)]), ("s13", "WS", "high/travel", 3.0, []), ("s14", "MS", "profile", 2.0, []),
    ("s15", "WS", "3/4B", 2.4, []), ("s16", "CU", "low", 2.0, [("V04", 0.3)]),
    ("s17", "WS", "high", 2.0, []), ("s18", "MS", "3/4F", 3.0, [("W05", 0.8)]), ("s19", "CU", "3/4B", 1.5, []),
    ("s20", "MS", "OTS", 2.0, [("W06", 0.2), ("W07", None)]), ("s21", "ECU", "eye", 1.5, [("W08", 0.2)]),
    ("s22", "CU", "profile", 2.0, [("W09", 0.2)]), ("s23", "ECU", "eye", 1.2, []), ("s24", "MS", "low", 2.0, [("W10", 0.2)]),
    ("s25", "WS", "3/4F", 2.0, [("W11", 0.2)]), ("s26", "MS", "high", 2.0, [("W12", 0.2)]), ("s27", "MS", "3/4F", 2.0, []),
    ("s28", "WS", "profile", 3.0, []), ("s29", "MS", "3/4F", 2.0, [("W13", 0.5)]), ("s30", "CU", "3/4F", 2.0, [("W14", 0.2)]),
    ("s31", "MS", "low", 2.0, [("W15", 0.2)]), ("s32", "CU", "eye", 1.5, [("W16", 0.2)]), ("s33", "MS", "3/4F", 2.0, [("W17", 0.2)]),
    ("s34", "WS", "3/4B", 2.5, []), ("s35", "MS", "3/4F", 2.0, [("Z03", 0.5)]), ("s36", "MS", "profile", 2.0, [("W18", 0.2)]),
    ("s37", "CU", "3/4F", 2.0, [("W19", 0.2)]),
    ("s38", "WS", "high", 2.5, []), ("s39", "MS", "3/4B", 2.0, [("W20", 0.3)]), ("s40", "MS", "3/4F", 2.0, [("W21", 0.4)]),
    ("s41", "WS", "profile", 2.0, [("W22", 0.3)]), ("s42", "CU", "eye", 2.0, [("W23", 0.2)]), ("s43", "MS", "eye", 2.0, [("Z04", 0.3)]),
    ("s44", "WS", "low", 3.0, [("W24", 0.2)]), ("s45", "MS", "3/4B", 2.0, []), ("s46", "ECU", "eye", 1.1, []),
    ("s47", "WS", "profile", 3.0, []), ("s48", "WS", "3/4F", 2.5, [("W25", 0.8)]), ("s49", "MS", "3/4F", 2.0, [("Z05", 0.6)]),
    ("s50", "CU", "3/4B", 2.0, [("W26", 0.2)]), ("s51", "WS", "high", 1.2, []), ("s52", "ECU", "eye", 1.2, []),
    ("s53", "MS", "eye", 2.0, []), ("s54", "CU", "eye", 2.0, [("W27", 0.7)]), ("s55", "MS", "low", 2.5, []),
    ("s56", "CU", "eye", 2.0, [("W28", 0.2)]), ("s57", "MS", "3/4F", 2.0, [("Z06", 0.4)]), ("s58", "WS", "profile", 3.0, [("W29", 0.3)]),
    ("s59", "ECU", "eye", 2.0, [("Z07", 0.5), ("W30", None)]), ("s60", "MS", "low", 2.0, []), ("s61", "WS", "eye", 3.0, []),
    ("s62", "WS", "low", 2.0, []), ("s63", "MS", "3/4B", 2.0, []), ("s64", "WS", "profile", 3.0, []),
    ("s65", "MS", "eye", 2.0, [("Z08", 0.9)]), ("s66", "WS", "high", 3.5, [("W31", 0.8)]), ("s67", "MS", "3/4F", 2.0, [("W32", 0.2)]),
    ("s68", "CU", "eye", 2.0, [("Z09", 0.3)]), ("s69", "WS", "low", 4.0, [("W33", 0.8)]),
]
TAIL, GAP = 0.3, 0.15
SHOTS, LS, META = [], {}, {}
_t = 0.0
for name, size, ang, mind, lines in TABLE:
    end, cur = 0.0, None
    for lid, off in lines:
        if off is None: off = cur + GAP
        LS[lid] = _t + off; cur = off + VD[lid]; end = max(end, cur + TAIL)
    d = max(mind, end)
    SHOTS.append((name, _t, d)); META[name] = (size, ang, [l for l, _ in lines]); _t += d
TOTAL = _t

def amp(T, ids):
    a = 0.0
    for i in ids:
        if i in LS:
            k = int((T - LS[i]) * 30)
            if 0 <= k < len(ENV[i]): a = max(a, ENV[i][k])
    return a

_cur = {"t0": 0.0, "name": "", "rec": None}
def G(t): return _cur["t0"] + t                 # absolute time
def A(t, *ids): return amp(G(t), ids)           # speech envelope of these lines now

# ------------------------------------------------------------------ camera: framing by subject size (both formats)
HV = 300   # Viko/Zago full height (with hat) per unit of s
def C(bg, cx, cy, vis, b=2.5, span=None, subj=None, view="q", sh=(0, 0), look=None, dx=None):
    """vis = scene height to show (same subject/frame ratio in reel and YT); span = scene width that must stay in frame.
    subj = main subject full height (scene units) -> measured shot size for shots-part-02.csv"""
    BW, BH = bg_size(bg); s_ = 1920 / BH; BW, BH = BW * s_, 1920
    z = H / vis
    _cur["sq"] = None
    if span:
        if not YT: _cur["sq"] = (cx, dx or DXF); span *= (dx or DXF)
        z = min(z, W / span)
    z = max(z, H / BH, W / BW)
    w, h = W / z, H / z
    cx = clamp(cx, w / 2, BW - w / 2); cy = clamp(cy, h / 2, BH - h / 2)
    cam = Cam(cx, cy, z, sh)
    if subj is not None: _cur["rec"] = (subj * z / H, view)
    f = render_bg(bg, cam)
    return blur(f, b) if b > 0 else f, cam

def size_of(frac):
    return "ECU" if frac > 3.0 else "CU" if frac > 1.45 else "MS" if frac > 0.72 else "WS"

def keystone(f, ang):
    """vertical camera angle on the flat 2D set: low = verticals converge upward, high = converge downward"""
    k = 0.07 if YT else 0.09
    if "low" in ang: src = np.float32([[0, 0], [W, 0], [W * (1 - k), H], [W * k, H]])
    elif "high" in ang: src = np.float32([[W * k, 0], [W * (1 - k), 0], [W, H], [0, H]])
    else: return f
    M = cv2.getPerspectiveTransform(src, np.float32([[0, 0], [W, 0], [W, H], [0, H]]))
    return cv2.warpPerspective(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def fg_blur(f, draw, k=7):
    """draw a foreground element (OTS shoulder) on its own layer and defocus it"""
    lay = np.zeros_like(f); m = np.zeros(f.shape[:2], np.uint8)
    draw(lay)
    m[(lay.sum(2) > 0)] = 255
    lay = cv2.GaussianBlur(lay, (0, 0), k); mm = cv2.GaussianBlur(m, (0, 0), k).astype(np.float32)[..., None] / 255
    mm = np.minimum(1, mm * 1.3)
    f[:] = (f * (1 - mm) + lay / np.maximum(mm, 1e-3) * mm * (mm > 0.02)).clip(0, 255).astype(np.uint8)

# ------------------------------------------------------------------ characters
# reel (9:16) is narrow: in shots that must hold several subjects side by side, horizontal distances from the shot centre
# are compressed (DXF) instead of zooming out, so the subjects keep their planned size in both formats.
DXF = 0.62
def X(x):
    q = _cur.get("sq")
    return x if not q else q[0] + (x - q[0]) * q[1]
def V(f, cam, x, y, s, view="q", flip=1, pose=None, held=None, tint=None):
    return biped(f, cam, VIKO, X(x), y, s=s, flip=flip, view=view, pose=pose, held=held, tint=tint)
def Z(f, cam, x, y, s, view="q", flip=1, pose=None, held=None, tint=None):
    return biped(f, cam, ZAGO, X(x), y, s=s, flip=flip, view=view, pose=pose, held=held, tint=tint)
import beasts as _B
def horse(f, cam, x, *a, **k): return _B.horse(f, cam, X(x), *a, **k)
def vulture(f, cam, x, *a, **k): return _B.vulture(f, cam, X(x), *a, **k)
def cactus(f, cam, x, *a, **k): return _B.cactus(f, cam, X(x), *a, **k)
def put(f, cam, spr_, x, *a, **k): return K.put(f, cam, spr_, X(x), *a, **k)
def dust(f, cam, x, *a, **k): return K.dust(f, cam, X(x), *a, **k)
def P(*ds, **kw):
    o = {}
    for d in ds: o.update(d)
    o.update(kw); return o

_spr = {}
def spr(rel):
    if rel not in _spr: _spr[rel] = S(rel)
    return _spr[rel]
SWD = lambda: spr(SHEATHED)
GUN = lambda: spr(REV)
WOOD_HELD = lambda h=150: (SWD(), h, 35, (0.12, 0.86))          # sheathed sword in the near hand
GUN_HELD = lambda r=0: (GUN(), 46, r, (0.12, 0.72))
BLADE_HELD = lambda h=180, r=180: (blade(), h, r, (0.5, 0.18))

def run_at(t, x0, s, speed=1.0, stride=60, lean=10, flip=1):
    po, dx = run(t, speed, stride, lean); return po, x0 + dx * s * flip
def walk_at(t, x0, s, speed=1.0, flip=1):
    po, dx = walk(t, speed); return po, x0 + dx * s * flip

def lying(f, cam, x, ground, s, flip=1, breath=0.0, pose=None, view="s"):
    """Viko flat on his back (head toward -x*flip)."""
    p = P(dict(rot=-90, legN=(4, 0), legF=(-4, 0), armN=(150, 10), armF=(140, 10), sq=1 + breath, head=-6, hat_lag=(0, 0, 0)), pose or {})
    V(f, cam, x, ground - 34 * s, s, view=view, flip=flip, pose=p)

def shadow(f, cam, x, y, w, h=None, a=0.28):
    x = X(x); p = cam.mat() @ np.array([x, y, 1]); r = (max(1, int(w * cam.z / 2)), max(1, int((h or w * 0.18) * cam.z / 2)))
    ov = f.copy(); cv2.ellipse(ov, (int(p[0]), int(p[1])), r, 0, 0, 360, (40, 40, 60), -1, cv2.LINE_AA)
    f[:] = cv2.addWeighted(ov, a, f, 1 - a, 0)

def paper(f, cam, x, y, h=70, t=0.0, rot=None):
    put(f, cam, spr(PAPER), x, y, h, rot=(300 * t if rot is None else rot))

def name_card(f, lines, t, t0):
    a = clamp((t - t0) / 0.2)
    if a > 0: E.draw_card(f, lines, W / 2, CARD_Y, scale=CARD_S * (0.85 + 0.15 * ease(a)), alpha=a, size=92, rot=3)

def look(f, mode):
    if mode == "desert": grade(f, "vivid")
    elif mode == "noon": f[:] = desat(f, 0.2); tint(f, (200, 230, 255), 0.06); vignette(f, 0.4)
    elif mode == "tense": f[:] = desat(f, 0.4); tint(f, (60, 110, 170), 0.12); vignette(f, 0.65)
    elif mode == "mirage": tint(f, (80, 190, 250), 0.10); vignette(f, 0.3)
    elif mode == "sea": grade(f, "vivid")
    return f

def mirage_city(f, cam, x, y, h, t, a=0.0, wave=1.0, reach=0.0, pop=0.0, alpha=1.0):
    """the talking mirage: golden city + two big jointed arms (upper arm, forearm, glove), shimmering"""
    if pop >= 1: return
    x = X(x)
    sp = spr(P2 + "mirage-city.png"); k = h / sp.shape[0] * (1 + 0.25 * pop)
    sh = 6 * math.sin(t * 7)
    blit(f, sp, cam.mat() @ M3(x + sh, y, 0, k * (1 + 0.02 * math.sin(t * 5)), k * (1 + 0.03 * a)) @ M3(-sp.shape[1] / 2, -sp.shape[0]), alpha * (1 - pop))
    pen = Pen(f, cam.mat() @ M3(x, y, 0, k * 3.2, k * 3.2), 3.2 * k * 3.2 * cam.z)
    for sd in (-1, 1):
        base = (sd * 170, -95)
        a1 = sd * (70 + 40 * wave * math.sin(t * 6 + sd) + 30 * a * math.sin(t * 11)) - sd * 60 * reach
        a2 = sd * (40 + 25 * math.sin(t * 6 + 1 + sd))
        r = math.radians
        el = (base[0] + 60 * math.sin(r(a1)) * 1, base[1] - 60 * math.cos(r(a1)) * 0.2 - 40)
        el = (base[0] + sd * 55 + sd * 30 * reach, base[1] - 45 - 25 * wave * math.sin(t * 6 + sd))
        hand = (el[0] + sd * 40 * math.cos(r(a2)) + sd * 40 * reach, el[1] - 45 * math.sin(r(abs(a2) + 20)))
        gold = (90, 205, 250)
        pen.poly(capsule(base, el, 22, 18), gold); pen.poly(capsule(el, hand, 18, 14), gold)
        pen.circle(hand, 15 + 4 * a, (255, 255, 255))
        for j in range(3):
            fa = math.radians(-90 + sd * (20 + j * 25) + 10 * math.sin(t * 9 + j))
            pen.poly(capsule(hand, (hand[0] + 18 * math.cos(fa), hand[1] + 18 * math.sin(fa)), 7, 6), (255, 255, 255))

def bullet_spark(f, cam, x, y, t, t0):
    if 0 <= t - t0 < 0.25:
        put(f, cam, P2 + "clash-burst.png", x, y, 160 * (1 + (t - t0) * 3), alpha=1 - (t - t0) / 0.25, rot=(t0 * 500) % 360)

# grounds per set (scene px)
GD, GT, GM, GC = 1720, 1600, 1520, 1600

# ================================================================== SEQ 0 — HOOK (noon, dead town)
def s01(t, d):   # ECU low: the spur turns on the dust, pocket watch at twelve swinging
    s = 1.4; x = 2050
    f, cam = C("bg-dead-town-clocktower", x - 10 + 20 * t, GT - 60, 125, b=6, subj=HV * s, view="s")
    tap = abs(math.sin(t * 5)) * 6
    Z(f, cam, x, GT, s, view="s", flip=-1, pose=P(stand(ZAGO), shoeN=-tap, dy=0))
    put(f, cam, spur(), x + 6, GT - 16, 34, rot=260 * t)
    dust(f, cam, x - 60, GT - 10, 50, t, n=2, alpha=0.6)
    sw = 14 * math.sin(t * 4.2)
    put(f, cam, watch_face(), x - 90, GT - 75 + 3 * math.cos(t * 4.2), 50, rot=sw)
    return look(f, "tense")

def s02(t, d):   # CU 3/4 front: fingers over the revolver grip, trembling
    s = 1.5; x = 2000
    f, cam = C("bg-dead-town-clocktower", x - 40, GT - 150 * s, HV * s * 0.62, b=6, subj=HV * s, view="q")
    tr = 4 * math.sin(t * 38) * (0.5 + 0.5 * clamp(t / d))
    Z(f, cam, x, GT, s, view="q", flip=-1, pose=P(stand(ZAGO), idle(t, 0.4), armN=(18 + tr, 26 + tr * 1.5), armF=(-12, 20), head=4), held=GUN_HELD(105))
    return look(f, "tense")

def s03(t, d):   # MS over the shoulder of Zago: Viko faces us, hand on the wooden sword, sweating
    s = 1.3; x = 1540
    f, cam = C("bg-ghost-town-street", x + 40 - 15 * t, GT - 190 * s, HV * s * 0.95, b=4, subj=HV * s, view="q")
    Vp = P(stand(VIKO), idle(t, 1.2), armN=(28, 70), armF=(-14, 18), head=-3 + 2 * math.sin(t * 9), sq=1 - 0.01 * math.sin(t * 14))
    V(f, cam, x, GT, s, view="q", flip=1, pose=Vp, held=WOOD_HELD(150))
    sweat(f, cam, x - 20, GT - 270 * s, t, n=2)
    fg_blur(f, lambda lay: Z(lay, cam, x + 330, GT + 260, s * 1.7, view="b", flip=-1, pose=P(stand(ZAGO), idle(t, 0.5))), k=9)
    return look(f, "tense")

def s04(t, d):   # WS high: empty noon street, two figures face each other, dust dances; V01 (whisper), Z01
    f, cam = C("bg-ghost-town-street", 1800, 1330 + 20 * t, 1250 - 30 * t, b=1.5, span=1100, subj=HV * 0.9, view="q")
    a, az = A(t, "V01"), A(t, "Z01")
    V(f, cam, 1560, GT, 0.9, view="q", flip=1, pose=P(stand(VIKO), talk(G(t), a, idle(t, 1.0)), armF=(-10, 15)), held=WOOD_HELD(150))
    Z(f, cam, 2060, GT, 0.9, view="q", flip=-1, pose=P(stand(ZAGO), talk(G(t), az, idle(t, 0.6, 1.0)), armN=(18, 26)), held=GUN_HELD(100))
    shadow(f, cam, 1560, GT + 4, 70); shadow(f, cam, 2060, GT + 4, 70)
    tw = (t * 420) % 1800
    put(f, cam, SH.tumbleweed(), 1000 + tw, GT - 40 - abs(math.sin(t * 6)) * 40, 80, rot=t * 400)
    dust(f, cam, 1810, GT - 30, 90, t, n=3, alpha=0.5)
    return look(f, "noon")

def s05(t, d):   # black, hand-written time card
    f = flat((20, 18, 26)); a = clamp(t / 0.2)
    E.draw_card(f, ["چند ساعت قبل"], W / 2, H / 2 - (0 if YT else 200), scale=(0.62 if YT else 0.8) * (0.85 + 0.15 * ease(a)), alpha=a, size=100, rot=-3)
    _cur["rec"] = (0, "-"); return f

# ================================================================== SEQ 1 — desert race
def s06(t, d):   # WS high: orange hills, the paper flutters ahead, tiny Viko runs fast behind it
    s = 0.8
    po, x = run_at(t, 1200, s, speed=1.25)
    f, cam = C("bg-desert-dunes", x + 260, 1450, 1250, b=1.0, subj=HV * s, view="s")
    paper(f, cam, x + 380 + 30 * t, GD - 140 - 60 * abs(math.sin(t * 3)), 40, t)
    V(f, cam, x, GD, s, view="s", flip=1, pose=po)
    shadow(f, cam, x, GD + 2, 60)
    if t % 0.2 < 0.1: dust(f, cam, x - 50, GD - 8, 30, t, n=1, alpha=0.6)
    return look(f, "desert")

def s07(t, d):   # CU low, profile: Viko's feet pounding, sand spraying
    s = 1.6
    po, x = run_at(t, 1500, s, speed=1.3, lean=8)
    f, cam = C("bg-desert-dunes", x + 20, GD - 70 * s, HV * s * 0.55, b=5, subj=HV * s, view="s")
    V(f, cam, x, GD, s, view="s", flip=1, pose=po)
    for i in range(14):
        k_ = (t * 3.3 + i * 0.07) % 1
        p = cam.mat() @ np.array([x - 30 * s - 260 * k_ * s, GD - 4 - 90 * s * math.sin(k_ * math.pi) * (0.4 + (i % 3) * 0.3), 1])
        cv2.circle(f, (int(p[0]), int(p[1])), max(2, int(5 * s * cam.z)), (90, 170, 230), -1, cv2.LINE_AA)
    return look(f, "desert")

def s08(t, d):   # MS 3/4 back: Viko from behind; Zago's horse passes him, dust cloud; Z02
    s = 1.25
    po, x = run_at(t, 1500, s, speed=1.05, lean=6)
    f, cam = C("bg-desert-dunes", x + 70, GD - 170 * s, HV * s * 1.0, b=3, subj=HV * s, view="b")
    hx = lerp(x - 700, x + 900, clamp(t / (d * 0.9)))
    seat, pr = horse(f, cam, hx, GD - 70, 1.05, 1, t, "gallop", 1.0, tint=0.92)
    az = A(t, "Z02")
    ride(f, cam, ZAGO, seat, pr, 1.15, 1, pose=P(talk(G(t), az), armF=(40, 50)), view="q")
    V(f, cam, x, GD + 40, s, view="b", flip=1, pose=po)
    if hx > x - 200: dust(f, cam, hx - 200, GD - 60, 260, t, n=4, alpha=clamp((hx - x + 200) / 400) * 0.9)
    return look(f, "desert")

def s09(t, d):   # WS profile: the horse gallops, Viko further back in the dust
    sh_ = 0.75; vx = 720
    hx = 1500 + vx * t
    f, cam = C("bg-desert-dunes", hx - 260, 1400, 1150, b=1.5, span=1400, subj=HV * 0.75, view="s")
    seat, pr = horse(f, cam, hx, GD, sh_, 1, t, "gallop", 1.15)
    ride(f, cam, ZAGO, seat, pr, 0.85, 1, pose=dict(armN=(70, 50)), view="s")
    po, x = run_at(t, hx - 650 - 40 * t, 0.75, speed=1.3, lean=14)
    V(f, cam, x, GD, 0.75, view="s", flip=1, pose=po)
    dust(f, cam, hx - 330, GD - 40, 150, t, n=4, alpha=0.85)
    shadow(f, cam, hx, GD + 2, 220); shadow(f, cam, x, GD + 2, 60)
    return look(f, "desert")

def s10(t, d):   # CU 3/4 front: Viko coughs, his hat full of dust; V02
    s = 1.7; x = 1700
    f, cam = C("bg-desert-dunes", x + 10, GD - 215 * s, HV * s * 0.62, b=6, subj=HV * s, view="q")
    a = A(t, "V02"); c = max(0, math.sin(t * 17)) * clamp(1 - t / 0.9)          # coughing fits first
    p = P(stand(VIKO), talk(G(t), a), bend=14 * c + 4, head=10 * c, sq=1 - 0.03 * c, armF=(60 + 30 * c, 80), armN=(30 + 60 * a, 60 + 30 * a))
    p["hat_lag"] = (0, -8 * c, 6 * c)
    V(f, cam, x, GD, s, view="q", flip=-1, pose=p)
    for i in range(5):
        k_ = (t * 1.4 + i * 0.2) % 1
        put(f, cam, P2 + "dust-" + "abcd"[i % 4] + ".png", x - 30 + 60 * math.sin(i * 2.1) * k_, GD - 300 * s - 120 * k_, 60 * (0.6 + k_), alpha=(1 - k_) * 0.8)
    return look(f, "desert")

def s11(t, d):   # MS 3/4 front: Zago turns in the saddle and taps his hat with two fingers (mock salute)
    hx = 1800 + 500 * t
    f, cam = C("bg-desert-dunes", hx - 30, GD - 430, 420, b=3, subj=HV * 1.25, view="q")
    seat, pr = horse(f, cam, hx, GD + 60, 1.2, -1, t, "gallop", 0.9)
    tip = math.sin(clamp((t - 0.35) / 0.9) * math.pi)
    ride(f, cam, ZAGO, seat, pr, 1.25, -1, pose=dict(head=-8 * tip, armN=(170 * tip + 50 * (1 - tip), 60 * tip + 40 * (1 - tip)),
                                                     hat_lag=(0, -8 * tip, -10 * tip), bend=-6), view="q")
    return look(f, "desert")

def s12(t, d):   # MS low: Viko yanks his hat down tight; V03
    s = 1.45; x = 1650
    f, cam = C("bg-desert-dunes", x, GD - 230 * s, HV * s * 0.92, b=4, subj=HV * s, view="f")
    pull = ease(clamp((t - 0.15) / 0.35)); a = A(t, "V03")
    p = P(stand(VIKO, 18), idle(t), armN=(170 - 20 * pull, -30), armF=(-170 + 20 * pull, 30), sq=1 - 0.04 * pull + 0.02 * a, bend=3 * a)
    p["hat_off"] = (0, 10 * pull, 0)
    V(f, cam, x, GD, s, view="f", flip=1, pose=p)
    if t > 0.5: mark(f, cam, "spark", x + 120 * s, GD - 290 * s, 60, t, 0.5, 1.1)
    return look(f, "desert")

def s13(t, d):   # WS high, travelling: Viko accelerates (legs a blur), catches up with the horse
    s = 0.7
    sp = 1.2 + 0.7 * clamp(t / d)
    po, x = run_at(t, 1100, s, speed=sp, stride=70, lean=16)
    x += 140 * ease(clamp(t / d)) * 3
    hx = 1650 + 600 * t
    f, cam = C("bg-desert-dunes", (x + hx) / 2, 1380, 1250, b=1.0, span=1200, subj=HV * s, view="s")
    seat, pr = horse(f, cam, hx, GD, 0.7, 1, t, "gallop", 1.1)
    ride(f, cam, ZAGO, seat, pr, 0.8, 1, view="s")
    V(f, cam, x, GD, s, view="s", flip=1, pose=po)
    for i in range(3): E.draw_fx(f, cam, "dash", x - 80 - i * 50, GD - 110 - i * 40, 40, rot=90, alpha=0.6)
    shadow(f, cam, hx, GD + 2, 200); shadow(f, cam, x, GD + 2, 60)
    return look(f, "desert")

def s14(t, d):   # MS profile: running beside the horse, out of breath (sweat flying)
    s = 1.15; vx = 820
    hx = 1500 + vx * t
    f, cam = C("bg-desert-dunes", hx + 20, GD - 220, 420, b=3, subj=HV * s, view="s")
    seat, pr = horse(f, cam, hx + 120, GD - 40, 1.0, 1, t, "gallop", 1.2, tint=0.9)
    ride(f, cam, ZAGO, seat, pr, 1.1, 1, view="s")
    po, dx = run(t, 1.55, 66, 10)
    V(f, cam, hx - 60 + 20 * math.sin(t * 3), GD + 30, s, view="s", flip=1, pose=P(po, bend=5, head=6))
    sweat(f, cam, hx - 120, GD - 270 * s, t * 1.5, n=3)
    return look(f, "desert")

def s15(t, d):   # WS 3/4 back: the horse pulls away; Viko leaps for it... and slams flat on the sand
    s = 0.85
    f, cam = C("bg-desert-dunes", 1750 + 120 * t, 1420, 1150, b=1.5, span=1300, subj=HV * s, view="b")
    hx = 2000 + 700 * t
    seat, pr = horse(f, cam, hx, GD - 50, 0.75, 1, t, "gallop", 1.2, tint=0.95)
    ride(f, cam, ZAGO, seat, pr, 0.85, 1, view="b")
    ant, jmp, land = clamp(t / 0.3), clamp((t - 0.3) / 0.55), clamp((t - 0.85) / 0.12)
    if t < 0.3:
        po, x = run_at(t, 1450, s, speed=1.4, lean=12)
        V(f, cam, x, GD, s, view="b", flip=1, pose=P(po, crouch(VIKO, ant * 0.8), rot=12))
        _cur["vx"] = x
    elif land < 1:
        x0 = _cur.get("vx", 1600); x = x0 + 420 * jmp; y = GD - 220 * math.sin(jmp * math.pi * 0.9)
        V(f, cam, x, y, s, view="b", flip=1, pose=dict(rot=20 + 60 * jmp, armN=(170, 0), armF=(160, 0), legN=(-30, 30), legF=(-60, 40), sq=1.08, hat_lag=(-6, -10, -14)))
    else:
        x0 = _cur.get("vx", 1600)
        lying(f, cam, x0 + 470, GD, s, flip=-1, pose=dict(rot=90, armN=(170, 0), armF=(170, 0), sq=1 - 0.12 * math.exp(-(t - 0.97) * 12)))
        dust(f, cam, x0 + 470, GD - 20, 110, t, n=3, alpha=max(0, 1 - (t - 0.97) * 1.2))
    return look(f, "desert")

def s16(t, d):   # CU low: Viko face-down... dusty, on the sand; V04 (weak)
    s = 1.7; x = 1700
    f, cam = C("bg-desert-dunes", x - 205 * s, GD - 50 * s, HV * s * 0.55, b=6, subj=HV * s, view="s")
    a = A(t, "V04")
    lying(f, cam, x, GD, s, flip=-1, pose=dict(rot=90, armN=(170 - 25 * a, 0 + 30 * a), armF=(170, 0), head=-4 + 6 * a, sq=1 + 0.02 * math.sin(t * 3)))
    for i in range(2): E.draw_fx(f, cam, "drop", x - 240 * s + i * 30, GD - 70 * s - 30 * ((t + i * 0.5) % 1), 22, alpha=0.7)
    return look(f, "desert")

# ================================================================== SEQ 2 — the vultures
def s17(t, d):   # WS high: two shadows circle on the sand around tiny Viko
    f, cam = C("bg-desert-dunes", 1700, 1450, 1000 + 120 * t, b=1.5, span=900, subj=HV * 0.8, view="s")
    lying(f, cam, 1700, GD - 120, 0.8, flip=-1, pose=dict(rot=90))
    for i in range(2):
        a = t * 1.6 + i * math.pi
        shadow(f, cam, 1700 + 260 * math.cos(a), GD - 160 + 70 * math.sin(a), 170 + 20 * math.sin(t * 6 + i), 60, a=0.35)
    return look(f, "desert")

def s18(t, d):   # MS 3/4 front: the two vultures land (3-section wings), name cards; W05
    f, cam = C("bg-desert-dunes", 1730, GD - 190, 380, b=3, span=420, dx=0.5, subj=290, view="q")
    a = A(t, "W05")
    for i, (who, x0, fl) in enumerate((("mr", 1560, 1), ("mrs", 1900, -1))):
        u = clamp((t - i * 0.25) / 0.7)
        if u < 1:
            vulture(f, cam, x0 - fl * 200 * (1 - u), GD - 260 * (1 - u) ** 2, 1.0, fl, t, "land" if u > 0.5 else "fly", who)
        else:
            vulture(f, cam, x0, GD, 1.0, fl, t, "talk" if who == "mr" and a > 0.05 else "stand", who, a=a if who == "mr" else 0, look=0.5)
        if u > 0.9: shadow(f, cam, x0, GD + 2, 140)
    T_ = G(t)
    if "W05" in LS:
        t5 = LS["W05"] - _cur["t0"]
        if t >= t5 + 0.1: name_card(f, ["آقای کرکس"], t, t5 + 0.1)
    return look(f, "desert")

def s19(t, d):   # CU 3/4 back: Viko plays dead, breath held (body freezes, hat trembles)
    s = 1.8; x = 1700
    f, cam = C("bg-desert-dunes", x - 215 * s, GD - 50 * s, HV * s * 0.55, b=6, subj=HV * s, view="b")
    hold = clamp(t / 0.3)
    lying(f, cam, x, GD, s, flip=-1, view="b", pose=dict(rot=90, sq=1 + 0.02 * (1 - hold), armN=(170, 0), armF=(170, 0), hat_lag=(0, 0, 1.5 * math.sin(t * 30) * hold)))
    if "W05" in LS and _cur["t0"] < LS["W05"] + 12: name_card(f, ["خانم کرکس"], t, 0.0)
    return look(f, "desert")

def s20(t, d):   # MS over Mr Vulture's shoulder: Mrs Vulture looks at her husband; W06, W07
    f, cam = C("bg-desert-dunes", 1880, GD - 170, 360, b=4, subj=290, view="q")
    a6, a7 = A(t, "W06"), A(t, "W07")
    vulture(f, cam, 1900, GD, 1.05, -1, t, "talk" if a6 > 0.05 else "stand", "mrs", a=a6, look=0.6)
    lying(f, cam, 1690, GD + 40, 0.9, flip=-1, pose=dict(rot=90))
    fg_blur(f, lambda lay: vulture(lay, cam, 1730, GD + 300, 1.7, 1, t, "talk" if a7 > 0.05 else "stand", "mr", a=a7), k=9)
    return look(f, "desert")

def s21(t, d):   # ECU: Mrs Vulture's beak right at Viko's hat; W08
    f, cam = C("bg-desert-dunes", 1325, GD - 62, 115, b=7, subj=HV * 1.2, view="s")
    a = A(t, "W08")
    lying(f, cam, 1700, GD, 1.2, flip=-1, pose=dict(rot=90, hat_lag=(0, 0, 2 * math.sin(t * 25))))
    vulture(f, cam, 1700 - 300 * 1.2 - 120 + 15 * math.sin(t * 2), GD + 230, 1.25, 1, t, "talk", "mrs", a=a)
    return look(f, "desert")

def s22(t, d):   # CU profile: Mr Vulture sniffs (head bobs in, out); W09
    f, cam = C("bg-desert-dunes", 1800, GD - 260, 195, b=6, subj=300, view="s")
    a = A(t, "W09"); sn = max(0, math.sin(t * 14)) * clamp(1 - t / 0.8)
    vulture(f, cam, 1820 + 14 * sn, GD + 60, 1.25, -1, t, "talk", "mr", a=max(a, sn))
    return look(f, "desert")

def s23(t, d):   # ECU: (faceless) Viko's hat brim lifts a crack and his fingers twitch — he peeks
    s = 2.0; x = 1700
    f, cam = C("bg-desert-dunes", x - 250 * s, GD - 40 * s, HV * s * 0.3, b=7, subj=HV * s, view="s")
    peek = ease(clamp((t - 0.3) / 0.3)) * clamp((d - t) / 0.3 + 0.2)
    lying(f, cam, x, GD, s, flip=-1, pose=dict(rot=90, armN=(160, 20 * math.sin(t * 20) * (t > 0.6)), armF=(170, 0), hat_off=(-10 * peek, -14 * peek, -12 * peek)))
    return look(f, "desert")

def s24(t, d):   # MS low: beak to (blank) face — Viko sits up and yells; W10
    s = 1.35; x = 1650
    f, cam = C("bg-desert-dunes", x + 80, GD - 170 * s, HV * s * 0.95, b=4, subj=HV * s, view="q")
    a = A(t, "W10"); up = ease(clamp((t - 0.1) / 0.25))
    p = P(talk(G(t), a), dict(rot=-80 * (1 - up), legN=(80, -10), legF=(70, -5), armN=(60 + 80 * a, 60), armF=(120, 40), sq=1 + 0.06 * a))
    V(f, cam, x, GD - 25 * s, s, view="q", flip=1, pose=p)
    jump = clamp((t - 0.15) / 0.2)
    vulture(f, cam, x + 130 * s + 40 * jump, GD, 1.25, -1, t, "alarm" if jump > 0.3 else "stand", "mr", look=0.3)
    return look(f, "desert")

def s25(t, d):   # WS 3/4 front: both vultures open their wings and flee; W11
    f, cam = C("bg-desert-dunes", 1700, 1300 - 120 * t, 1150, b=1.5, span=1300, subj=HV * 0.7, view="q")
    V(f, cam, 1650, GD, 0.7, view="q", flip=1, pose=P(stand(VIKO), idle(t), armN=(150, 30), armF=(-150, -30)))
    u = clamp((t - 0.15) / 1.4)
    vulture(f, cam, 1850 + 300 * u, GD - 900 * u ** 1.3, 0.75, 1, t, "alarm" if u < 0.15 else "fly", "mr")
    vulture(f, cam, 1450 - 320 * u, GD - 820 * u ** 1.4, 0.75, -1, t + 0.2, "alarm" if u < 0.2 else "fly", "mrs")
    for k_ in range(4): E.draw_fx(f, cam, "drop", 1700 + 180 * math.sin(k_ * 2), GD - 300 - 300 * ((t + k_ * 0.3) % 1), 30, alpha=0.5)
    return look(f, "desert")

def s26(t, d):   # MS high: Mrs Vulture shouts down from the sky as she flies off; W12
    f, cam = C("bg-desert-dunes", 1500 + 300 * t, 640 - 60 * t, 380, b=2, subj=300, view="s")
    a = A(t, "W12")
    vulture(f, cam, 1500 + 300 * t, 760 - 60 * t, 1.1, 1, t, "fly", "mrs", a=a)
    return look(f, "desert")

def s27(t, d):   # MS 3/4 front: Viko gets up and slaps the dust off (squash, hat bounce, dust puffs)
    s = 1.3; x = 1700
    f, cam = C("bg-desert-dunes", x, GD - 180 * s, HV * s * 1.0, b=4, subj=HV * s, view="q")
    up = ease(clamp(t / 0.5)); sl = max(0, math.sin(t * 16)) * (t > 0.5)
    p = P(stand(VIKO), crouch(VIKO, (1 - up) * 1.2), armN=(70 + 60 * sl, 60), armF=(-60 - 50 * sl, 50))
    p["hat_lag"] = (0, -5 * sl, 6 * sl)
    V(f, cam, x, GD, s, view="q", flip=-1, pose=p)
    if t > 0.5: dust(f, cam, x, GD - 140 * s, 90, t, n=3, alpha=0.6 * sl + 0.2)
    return look(f, "desert")

# ================================================================== SEQ 3 — the old cactus
CX = 2100
def s28(t, d):   # WS profile: the paper settles on a big cactus; Viko runs in
    f, cam = C("bg-desert-dunes", 1850 + 60 * t, 1360, 1150, b=1.5, span=1300, subj=HV * 0.8, view="s")
    cactus(f, cam, CX, GD, 1.0, 1, t)
    u = clamp(t / 1.2)
    paper(f, cam, lerp(1500, CX + 60, u), lerp(GD - 700, GD - 400, ease(u)) - 40 * math.sin(u * 7) * (1 - u), 40, t * (1 - u))
    po, x = run_at(t, 1250, 0.8, speed=1.2)
    V(f, cam, x, GD, 0.8, view="s", flip=1, pose=po)
    shadow(f, cam, CX, GD + 2, 150); shadow(f, cam, x, GD + 2, 60)
    return look(f, "desert")

def s29(t, d):   # MS 3/4 front: Viko reaches for the paper; the cactus speaks; name card; W13
    f, cam = C("bg-desert-dunes", 1940, GD - 230, 440, b=3, span=400, dx=0.5, subj=HV * 1.2, view="q")
    a = A(t, "W13"); reach = ease(clamp(t / 0.5))
    cactus(f, cam, CX, GD, 1.25, 1, t, a=a, raise_=0.2 * a)
    paper(f, cam, CX + 75, GD - 460, 36, rot=-8)
    V(f, cam, 1780, GD, 1.2, view="q", flip=1, pose=P(stand(VIKO), idle(t), armN=(40 + 70 * reach, 10), bend=8 * reach))
    if "W13" in LS: name_card(f, ["کاکتوس پیر"], t, LS["W13"] - _cur["t0"] + 0.1)
    return look(f, "desert")

def s30(t, d):   # CU 3/4 front: Viko snatches his hand back; W14
    s = 1.7; x = 1750
    f, cam = C("bg-desert-dunes", x + 30, GD - 212 * s, HV * s * 0.62, b=6, subj=HV * s, view="q")
    a = A(t, "W14"); back = ease(clamp(t / 0.18))
    V(f, cam, x, GD, s, view="q", flip=1, pose=P(stand(VIKO), talk(G(t), a), armN=(110 - 90 * back, 20 + 80 * back), bend=-6 * back + 4 * a, sq=1 + 0.03 * back))
    return look(f, "desert")

def s31(t, d):   # MS low: the cactus raises its arms (threat); W15
    f, cam = C("bg-desert-dunes", CX, GD - 270, 560, b=4, subj=480, view="f")
    a = A(t, "W15")
    cactus(f, cam, CX, GD, 1.15, 1, t, a=a, raise_=ease(clamp(t / 0.6)))
    return look(f, "desert")

def s32(t, d):   # CU: Viko mocks (hands on hips, leaning back, shoulders shaking); W16
    s = 1.7; x = 1700
    f, cam = C("bg-desert-dunes", x - 10, GD - 212 * s, HV * s * 0.62, b=6, subj=HV * s, view="f")
    a = A(t, "W16")
    V(f, cam, x, GD, s, view="f", flip=1, pose=P(stand(VIKO, 18), talk(G(t), a), armN=(30, -110), armF=(-30, 110), bend=-8, head=-6 + 5 * math.sin(t * 12) * a))
    return look(f, "desert")

def s33(t, d):   # MS 3/4 front: the cactus, insulted, puffs every spike; W17
    f, cam = C("bg-desert-dunes", CX + 20, GD - 260, 600, b=4, subj=480, view="q")
    a = A(t, "W17")
    cactus(f, cam, CX, GD, 1.15, -1, t, a=a, raise_=0.6 + 0.3 * a, puff=ease(clamp(t / 0.8)))
    return look(f, "desert")

def s34(t, d):   # WS 3/4 back: spikes fire; Viko dives; Zago's horse crosses behind
    f, cam = C("bg-desert-dunes", 1900, 1380, 1200, b=1.5, span=1500, subj=HV * 0.75, view="b")
    cactus(f, cam, CX + 250, GD - 60, 0.8, -1, t, raise_=1.0, puff=1.0 - clamp((t - 0.3) / 0.4), missing=clamp((t - 0.3) / 0.5))
    for i in range(16):
        u = t - 0.3 - i * 0.04
        if 0 < u < 0.9:
            sx = CX + 250 - 1500 * u; sy = GD - 250 - 60 * math.sin(i * 1.7) + 250 * u * u
            p0 = cam.mat() @ np.array([sx, sy, 1]); p1 = cam.mat() @ np.array([sx + 40, sy - 3, 1])
            cv2.line(f, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), INK, 3, cv2.LINE_AA)
    dv = clamp((t - 0.35) / 0.35)
    V(f, cam, 1650 - 220 * dv, GD - 150 * math.sin(dv * math.pi) * (dv < 1), 0.75, view="b", flip=-1,
      pose=dict(rot=-80 * dv, armN=(170, 0), armF=(170, 0), legN=(-20, 20), legF=(-40, 30), hat_lag=(0, -6 * dv, -10 * dv)))
    hx = lerp(800, 2700, clamp((t - 0.7) / 1.6))
    seat, pr = horse(f, cam, hx, GD - 140, 0.6, 1, t, "gallop", 1.2, tint=0.85)
    ride(f, cam, ZAGO, seat, pr, 0.7, 1, view="s")
    return look(f, "desert")

def s35(t, d):   # MS 3/4 front: spikes land one by one in Zago's back, the horse rears and whinnies; Z03
    f, cam = C("bg-desert-dunes", 1780 + 70 * t, GD - 400, 420, b=3, subj=HV * 1.1, view="q")
    rear = math.sin(clamp((t - 0.4) / 1.2) * math.pi)
    seat, pr = horse(f, cam, 1800 + 80 * t, GD + 40, 1.05, -1, t, "rear" if rear > 0.05 else "gallop", 0.6, k=rear)
    az = A(t, "Z03"); hit = sum(1 for k_ in range(5) if t > 0.15 + k_ * 0.12)
    ride(f, cam, ZAGO, seat, pr, 1.1, -1, pose=P(talk(G(t), az), armN=(160, 20), armF=(150, 20), bend=-12 * min(1, hit / 3), sq=1 + 0.05 * (hit > 0) * math.exp(-((t - 0.15) % 0.12) * 20)), view="q")
    for k_ in range(hit):
        px, py = seat[0] + 30 + k_ * 9, seat[1] - 70 - k_ * 22
        p0 = cam.mat() @ np.array([px, py, 1])
        cv2.line(f, (int(p0[0]), int(p0[1])), (int(p0[0] + 26 * cam.z), int(p0[1] - 6 * cam.z)), INK, 4, cv2.LINE_AA)
    return look(f, "desert")

def s36(t, d):   # MS profile: Viko behind a rock, laughing (doubled over, slapping his knee); W18
    s = 1.3; x = 1700
    f, cam = C("bg-desert-dunes", x + 40, GD - 170 * s, HV * s * 1.0, b=4, subj=HV * s, view="s")
    a = A(t, "W18"); lg = abs(math.sin(t * 13)) * max(a, 0.4)
    V(f, cam, x, GD, s, view="s", flip=1, pose=P(stand(VIKO), bend=16 * lg + 8, head=10 * lg, armN=(40 + 20 * lg, 70), armF=(-20, 60), sq=1 - 0.03 * lg))
    rock = [(-150, 0), (-120, -110), (-40, -150), (60, -140), (140, -90), (160, 0)]
    Pen(f, cam.mat() @ M3(x + 170 * s, GD + 10, 0, s, s), 3.5 * s * cam.z).poly(rock, (110, 140, 170))
    return look(f, "desert")

def s37(t, d):   # CU 3/4 front: the bald cactus grumbles; W19
    f, cam = C("bg-desert-dunes", CX, GD - 330, 260, b=6, subj=480, view="q")
    a = A(t, "W19")
    cactus(f, cam, CX, GD, 1.15, 1, t, a=a, raise_=0.3 + 0.3 * a, missing=1.0)
    return look(f, "desert")

# ================================================================== SEQ 4 — the mirage city
MX = 1900
def s38(t, d):   # WS high: a golden city shimmers on the horizon
    f, cam = C("bg-mirage-empty", MX, 1150 - 40 * t, 1400 - 80 * t, b=1.0, span=1700, subj=300, view="f")
    mirage_city(f, cam, MX, 990, 300, t, wave=0.3)
    glow(f, *(cam.mat() @ np.array([MX, 900, 1]))[:2], 300 * cam.z, (150, 230, 255), 0.25)
    return look(f, "mirage")

def s39(t, d):   # MS 3/4 back: Viko and Zago run at the city from both sides; W20
    f, cam = C("bg-mirage-empty", MX, GM - 170, 420, b=3, span=500, dx=0.38, subj=HV * 1.1, view="b")
    mirage_city(f, cam, MX, 990, 300, t, wave=0.5)
    po, _ = run(t, 1.1, 60, 8)                       # running away from camera into depth: shrink + rise
    a = A(t, "W20"); k = 1 - 0.07 * t
    V(f, cam, 1690 + 25 * t, GM + 60 - 50 * t, 1.1 * k, view="b", flip=1, pose=P(po, armN=(150 * a, 20)) if a > 0.1 else po)
    pz, _ = run(t + 0.2, 1.0, 60, 8)
    Z(f, cam, 2110 - 25 * t, GM + 80 - 50 * t, 1.1 * k, view="b", flip=-1, pose=pz)
    return look(f, "mirage")

def s40(t, d):   # MS 3/4 front: the city waves its big hands at them; name card; W21
    f, cam = C("bg-mirage-empty", MX, 930, 520, b=2, subj=400, view="q")
    a = A(t, "W21")
    mirage_city(f, cam, MX, 1080, 400, t, a=a, wave=1.0)
    if "W21" in LS: name_card(f, ["شهر سراب"], t, LS["W21"] - _cur["t0"] + 0.1)
    return look(f, "mirage")

def s41(t, d):   # WS profile: they run; the city slides back at the same speed; W22
    f, cam = C("bg-mirage-empty", 1700 + 500 * t, GM - 380, 1150, b=1.5, span=1500, subj=HV * 0.75, view="s")
    mirage_city(f, cam, 2350 + 500 * t, 1000, 260, t, a=A(t, "W22"), wave=0.4)
    po, x = run_at(t, 1500, 0.75, speed=1.3, lean=14)
    a = A(t, "W22")
    V(f, cam, x, GM, 0.75, view="s", flip=1, pose=P(po, armN=(150 * (a > 0.1), 20)) if a > 0.1 else po)
    pz, xz = run_at(t + 0.15, 1350, 0.75, speed=1.25)
    Z(f, cam, xz, GM + 20, 0.75, view="s", flip=1, pose=pz)
    return look(f, "mirage")

def s42(t, d):   # CU: the city comes back, hands up (no-no-no); W23
    f, cam = C("bg-mirage-empty", MX, 960, 225, b=2, subj=330, view="f")
    a = A(t, "W23")
    mirage_city(f, cam, MX, 1100, 330, t, a=a, wave=1.4, reach=-0.4)
    return look(f, "mirage")

def s43(t, d):   # MS eye level: Viko and Zago stop and look at each other; Z04
    f, cam = C("bg-mirage-empty", 1800, GM - 170, 420, b=3, span=470, dx=0.4, subj=HV * 1.1, view="s")
    a = A(t, "Z04")
    V(f, cam, 1610, GM, 1.1, view="s", flip=1, pose=P(stand(VIKO), idle(t), bend=-4, armN=(10, 10)))
    Z(f, cam, 1990, GM, 1.1, view="s", flip=-1, pose=P(stand(ZAGO), talk(G(t), a, idle(t, 0.5, 2)), armF=(-10, 10)))
    sweat(f, cam, 1610, GM - 300 * 1.1, t)
    return look(f, "mirage")

def s44(t, d):   # WS low: the city charges at them (grows, hands reaching); W24
    f, cam = C("bg-mirage-empty", MX, GM - 420, 1200, b=1.5, span=1300, subj=HV * 0.85, view="f")
    a = A(t, "W24"); u = clamp(t / d)
    mirage_city(f, cam, MX, 1000 + 400 * u, 300 + 500 * u, t, a=a, wave=1.0, reach=u)
    V(f, cam, 1650, GM + 150, 0.85, view="b", flip=1, pose=P(stand(VIKO), crouch(VIKO, 0.5 * u), armN=(-40, 20)))
    Z(f, cam, 2150, GM + 150, 0.85, view="b", flip=-1, pose=P(stand(ZAGO), crouch(ZAGO, 0.5 * u)))
    return look(f, "mirage")

def s45(t, d):   # MS 3/4 back: both flee into the frame depth (we see their backs pumping)
    f, cam = C("bg-mirage-empty", 1830, GM - 180, 420, b=3, span=420, dx=0.5, subj=HV * 1.1, view="b")
    mirage_city(f, cam, MX, 2600, 1300, t, a=0.5, wave=1.0, reach=1.0, alpha=0.5)
    po, x = run_at(t, 1600, 1.1, speed=1.5, lean=16)
    V(f, cam, 1700, GM + 40 - 100 * t, 1.1 - 0.15 * t, view="b", flip=-1, pose=po)
    pz, xz = run_at(t + 0.1, 2050, 1.1, speed=1.5, lean=16)
    Z(f, cam, 1960, GM + 60 - 100 * t, 1.1 - 0.15 * t, view="b", flip=1, pose=pz)
    return look(f, "mirage")

def s46(t, d):   # ECU: the city pops like a soap bubble
    f, cam = C("bg-mirage-empty", MX, 960, 105, b=2, subj=330, view="f")
    pop = clamp((t - 0.45) / 0.25)
    mirage_city(f, cam, MX, 1100, 330, t, wave=0.5, pop=pop)
    if pop > 0: sparkles(f, cam, MX, 950, 120 * (1 + pop * 2), t, n=10, size=40 * (1 - pop) + 10)
    return look(f, "mirage")

# ================================================================== SEQ 5 — duel in the dead town
TWX = 2120
def s47(t, d):   # WS profile: the paper drifts down onto the empty street
    f, cam = C("bg-ghost-town-street", 1700 + 60 * t, 1350, 1250, b=1.0, span=1500, subj=300, view="s")
    u = clamp(t / d)
    paper(f, cam, lerp(1300, 1800, u), lerp(1100, GT - 30, ease(u)) + 50 * math.sin(u * 9) * (1 - u), 40, t * (1 - u))
    put(f, cam, SH.tumbleweed(), 900 + 600 * t, GT - 40 - abs(math.sin(t * 6)) * 40, 80, rot=t * 400)
    return look(f, "noon")

def s48(t, d):   # WS 3/4 front: clock tower at twelve; Viko enters left, Zago right; W25
    f, cam = C("bg-dead-town-clocktower", TWX, 1100, 1350, b=1.0, span=1500, subj=HV * 0.7, view="q")
    pw, xv = walk_at(t, 1500, 0.7, 1.4)
    pz, xz = walk_at(t, 2750, 0.7, 1.2, flip=-1)
    a = A(t, "W25")
    V(f, cam, min(xv, 1850), GT, 0.7, view="q", flip=1, pose=P(pw, armN=(30 + 120 * a, 20)) if xv < 1850 else P(stand(VIKO), talk(G(t), a)))
    Z(f, cam, max(xz, 2400), GT, 0.7, view="q", flip=-1, pose=pz if xz > 2400 else P(stand(ZAGO), idle(t)))
    return look(f, "noon")

def s49(t, d):   # MS 3/4 front: Zago draws the revolver and spins it on his finger; Z05
    s = 1.3; x = 2100
    f, cam = C("bg-dead-town-clocktower", x, GT - 190 * s, HV * s * 1.0, b=4, subj=HV * s, view="q")
    a = A(t, "Z05"); dr = ease(clamp((t - 0.1) / 0.25)); spin = (t - 0.35) * 1300 if t > 0.35 and t < 1.3 else 0
    Z(f, cam, x, GT, s, view="q", flip=-1, pose=P(stand(ZAGO), talk(G(t), a, idle(t, 0.5)), armN=(18 + 70 * dr, 26 + 20 * dr), sq=1 + 0.03 * dr),
      held=GUN_HELD(105 - 105 * dr + spin))
    return look(f, "tense")

def s50(t, d):   # CU 3/4 back: Viko looks at the revolver, then at his sword; W26
    s = 1.7; x = 1650
    f, cam = C("bg-dead-town-clocktower", x + 40, GT - 212 * s, HV * s * 0.62, b=6, subj=HV * s, view="b")
    a = A(t, "W26"); lk = clamp((t - 0.6) / 0.25)
    V(f, cam, x, GT, s, view="b", flip=1, pose=P(stand(VIKO), talk(G(t), a), head=-14 * lk + 6 * (1 - lk), bend=8 * lk, armN=(28, 70)), held=WOOD_HELD(150))
    return look(f, "tense")

def s51(t, d):   # WS high: the clock strikes — DONG (the tower shivers)
    f, cam = C("bg-dead-town-clocktower", TWX, 900, 1450, b=0.5, span=1500, subj=HV * 0.5, view="f", sh=shake(t, 6 * math.exp(-t * 4)))
    V(f, cam, 1880, GT, 0.5, view="q", flip=1, pose=stand(VIKO), held=WOOD_HELD(150))
    Z(f, cam, 2360, GT, 0.5, view="q", flip=-1, pose=stand(ZAGO), held=GUN_HELD(10))
    p = cam.mat() @ np.array([TWX, 270, 1])
    for k_ in range(3):
        r = int((80 + 160 * ((t * 1.6 + k_ * 0.33) % 1)) * cam.z)
        cv2.circle(f, (int(p[0]), int(p[1])), r, (230, 240, 255), 3, cv2.LINE_AA)
    return look(f, "noon")

def s52(t, d):   # ECU: the finger tightens on the trigger (no music — designed silence)
    s = 1.5; x = 2000
    f, cam = C("bg-dead-town-clocktower", x - 75 * s, GT - 122 * s, HV * s * 0.32, b=7, subj=HV * s, view="q")
    sq = ease(clamp((t - 0.4) / 0.5))
    Z(f, cam, x, GT, s, view="q", flip=-1, pose=P(stand(ZAGO), armN=(88, 0 + 8 * sq), armF=(-10, 20)), held=GUN_HELD(3 * sq))
    return look(f, "tense")

def s53(t, d):   # MS: BANG! — the hat gets a hole; Viko's knees buckle, the hat spins up and lands back
    s = 1.3; x = 1700
    f, cam = C("bg-dead-town-clocktower", x, GT - 190 * s, HV * s * 0.95, b=4, subj=HV * s, view="f", sh=shake(t, 14 * math.exp(-t * 6)))
    u = clamp(t / 0.6)
    p = P(stand(VIKO, 14), crouch(VIKO, 0.7 * math.exp(-t * 3)), armN=(20, 20), armF=(-20, 20))
    p["hat_off"] = (10 * math.sin(u * math.pi), -120 * math.sin(u * math.pi), 360 * u)
    V(f, cam, x, GT, s, view="f", flip=1, pose=p, held=WOOD_HELD(150))
    if t < 0.15: glow(f, W * 0.85, H * 0.4, 500, (200, 240, 255), 0.9)
    hp = cam.mat() @ np.array([x + 12 * s + 10 * math.sin(u * math.pi), GT - 275 * s - 120 * math.sin(u * math.pi), 1])
    if t > 0.05: cv2.circle(f, (int(hp[0]), int(hp[1])), max(3, int(7 * s * cam.z)), (25, 20, 30), -1, cv2.LINE_AA)
    return look(f, "tense")

def s54(t, d):   # CU: Viko clamps both hands over the hole; silence; W27
    s = 1.7; x = 1700
    f, cam = C("bg-dead-town-clocktower", x, GT - 212 * s, HV * s * 0.62, b=6, subj=HV * s, view="q")
    a = A(t, "W27"); cov = ease(clamp(t / 0.3))
    V(f, cam, x, GT, s, view="q", flip=1, pose=P(stand(VIKO), dict(armN=(170 * cov, -20 * cov), armF=(-165 * cov, 20 * cov), sq=1 + 0.05 * a, head=6 * a * math.sin(t * 10)),
                                               hat_lag=(0, 0, 4 * a * math.sin(t * 14))))
    return look(f, "tense")

def s55(t, d):   # MS low: Viko draws: the wooden sheath drops, a steel blade flashes
    s = 1.35; x = 1700
    f, cam = C("bg-dead-town-clocktower", x + 40, GT - 200 * s, HV * s * 1.0, b=4, subj=HV * s, view="q")
    ant = ease(clamp(t / 0.3)); dr = ease(clamp((t - 0.3) / 0.25))
    p = P(stand(VIKO, 18), crouch(VIKO, 0.6 * ant * (1 - dr)), armN=(-30 * ant * (1 - dr) + 150 * dr, 20 + 30 * (1 - dr)), sq=1 + 0.05 * dr)
    V(f, cam, x, GT, s, view="q", flip=1, pose=p, held=BLADE_HELD(190, 180) if dr > 0.5 else WOOD_HELD(150))
    if dr > 0.5:
        fall = clamp((t - 0.55) / 0.5)
        put(f, cam, SWD(), x - 40 - 60 * fall, GT - 150 * s + 150 * s * fall ** 2, 90 * s, rot=35 + 200 * fall)
        if t > 0.75: put(f, cam, P2 + "clash-glint.png", x + 70 * s, GT - 470 * s, 90 * (1 + math.sin(clamp((t - 0.75) / 0.5) * math.pi)), alpha=clamp(1 - (t - 1.2)))
    return look(f, "tense")

def s56(t, d):   # CU: Viko stares at the steel blade (tilts it, head cocks); W28
    s = 1.7; x = 1700
    f, cam = C("bg-dead-town-clocktower", x + 60, GT - 205 * s, HV * s * 0.64, b=6, subj=HV * s, view="q")
    a = A(t, "W28")
    V(f, cam, x, GT, s, view="q", flip=1, pose=P(stand(VIKO), talk(G(t), a), armN=(110, -20 + 10 * math.sin(t * 2)), head=8 + 4 * math.sin(t * 1.5)), held=BLADE_HELD(190, 210 + 10 * math.sin(t * 2)))
    return look(f, "noon")

def s57(t, d):   # MS 3/4 front: Zago's hat rises off his head in fright; Z06
    s = 1.3; x = 2100
    f, cam = C("bg-dead-town-clocktower", x, GT - 200 * s, HV * s * 1.0, b=4, subj=HV * s, view="q")
    a = A(t, "Z06"); up = ease(clamp((t - 0.2) / 0.4))
    p = P(stand(ZAGO), talk(G(t), a, idle(t, 0.3)), sq=1 - 0.04 * up, armN=(30, 40))
    p["hat_off"] = (0, -60 * up + 6 * math.sin(t * 20) * up, 4 * math.sin(t * 17) * up)
    Z(f, cam, x, GT, s, view="q", flip=-1, pose=p, held=GUN_HELD(100))
    return look(f, "noon")

def s58(t, d):   # WS profile: six shots, six sparks — Viko swats each bullet with the blade; W29
    f, cam = C("bg-dead-town-clocktower", 1950, 1350, 1100, b=1.0, span=1300, subj=HV * 0.75, view="s")
    a = A(t, "W29")
    t0 = LS.get("W29", 0) - _cur["t0"]; per = VD.get("W29", 3) / 6
    k_ = int(clamp((t - t0) / per, 0, 5.99)); ph = ((t - t0) / per) % 1 if t > t0 else 0
    sw = math.sin(ph * math.pi) * (1 if k_ % 2 else -1)
    V(f, cam, 1650, GT, 0.75, view="s", flip=1, pose=P(stand(VIKO, 22), talk(G(t), a), armN=(90 + 60 * sw, -20), bend=6 * sw, rot=4 * sw), held=BLADE_HELD(190, 200 + 50 * sw))
    Z(f, cam, 2350, GT, 0.75, view="s", flip=-1, pose=P(stand(ZAGO, 16), armN=(88, 0)), held=GUN_HELD(0))
    for i in range(6):
        ts = t0 + i * per
        if 0 <= t - ts < 0.25: put(f, cam, P2 + "clash-gunfire.png", 2350 - 110 * 0.75, GT - 190 * 0.75, 70, alpha=1 - (t - ts) / 0.25)
        bullet_spark(f, cam, 1650 + 100 * 0.75, GT - (150 + 40 * (i % 3)) * 0.75, t, ts + 0.08)
    return look(f, "noon")

def s59(t, d):   # ECU: the hammer clicks on an empty chamber — click... click; Z07, W30
    s = 1.5; x = 2000
    f, cam = C("bg-dead-town-clocktower", x - 75 * s, GT - 122 * s, HV * s * 0.32, b=7, subj=HV * s, view="q")
    tr = 3 * math.sin(t * 40)
    Z(f, cam, x, GT, s, view="q", flip=-1, pose=P(stand(ZAGO), armN=(88 + tr, 0)), held=GUN_HELD(-4 * (t % 0.6 < 0.08)))
    return look(f, "tense")

def s60(t, d):   # MS low: one slash — the revolver falls apart in three pieces
    s = 1.3; x = 2100
    f, cam = C("bg-dead-town-clocktower", x - 60, GT - 190 * s, HV * s * 1.0, b=4, subj=HV * s, view="q")
    Z(f, cam, x, GT, s, view="q", flip=-1, pose=P(stand(ZAGO), armN=(88, 0), sq=1 - 0.05 * (t > 0.3)), held=None if t > 0.3 else GUN_HELD(0))
    if t > 0.3:
        u = t - 0.3
        hx, hy = x - 90 * s, GT - 165 * s
        for i, pc in enumerate(("grip", "frame", "barrel")):
            put(f, cam, gun_piece(pc), hx - 30 * i - 60 * u * (i - 1), hy + 900 * u * u * (0.8 + i * 0.2), 48 * s, rot=(i - 1) * 120 * u)
    if 0.2 < t < 0.4:
        p0 = cam.mat() @ np.array([x - 260, GT - 330, 1]); p1 = cam.mat() @ np.array([x + 60, GT - 120, 1])
        cv2.line(f, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), (255, 255, 255), max(3, int(10 * cam.z)), cv2.LINE_AA)
    return look(f, "tense")

def s61(t, d):   # WS: brawl dust cloud; shoes, hats, gun pieces fly out of it
    f, cam = C("bg-dead-town-clocktower", TWX - 100, 1350, 1150, b=1.0, span=1300, subj=HV * 0.8, view="f", sh=shake(t, 4))
    dust(f, cam, TWX - 100, GT - 120, 380, t * 2, n=6)
    items = [("hatV", 0.2), ("shoe", 0.6), ("barrel", 1.0), ("hatZ", 1.4), ("grip", 1.9), ("shoe", 2.3)]
    for i, (it, t0) in enumerate(items):
        u = t - t0
        if 0 < u < 1.0:
            dx = (1 if i % 2 else -1) * 700 * u; y = GT - 200 - 900 * u + 1300 * u * u
            if it in ("barrel", "grip"): put(f, cam, gun_piece(it), TWX - 100 + dx, y, 60, rot=500 * u)
            else:
                pen = Pen(f, cam.mat() @ M3(TWX - 100 + dx, y, 400 * u, 0.9, 0.9), 3.5 * cam.z)
                if it == "shoe": pen.poly([(-20, 0), (-20, -16), (10, -16), (24, -6), (24, 0)], hexc("#E07B2E") if i < 3 else hexc("#2E2A28"))
                elif it == "hatV": pen.poly([(-64, 0), (-30, -8), (-26, -40), (26, -40), (30, -8), (64, 0), (0, 8)], hexc("#1565C0"))
                else: pen.poly([(-52, 0), (-14, -8), (0, -80), (14, -8), (52, 0), (0, 8)], hexc("#2E2A28"))
    for k_ in range(5): E.draw_fx(f, cam, "spark", TWX - 100 + 200 * math.sin(t * 9 + k_), GT - 150 + 120 * math.cos(t * 7 + k_ * 2), 50, alpha=0.8)
    return look(f, "noon")

# ================================================================== SEQ 6 — race to the cliff
def s62(t, d):   # WS: the paper shoots out of the brawl cloud and away
    f, cam = C("bg-dead-town-clocktower", TWX - 100 + 200 * t, 1350, 1150, b=1.0, span=1300, subj=300, view="f")
    dust(f, cam, TWX - 100, GT - 120, 380 * (1 - 0.3 * t), t * 2, n=6, alpha=1 - 0.3 * t)
    u = clamp((t - 0.2) / 1.5)
    paper(f, cam, TWX - 100 + 900 * u, GT - 200 - 500 * math.sin(u * 2.5), 50, t)
    return look(f, "noon")

def s63(t, d):   # MS 3/4 back: both run, ragged (bent hats, dust on them)
    f, cam = C("bg-desert-dunes", 1800 + 456 * t, GD - 180, 420, b=3, span=500, dx=0.5, subj=HV * 1.1, view="b")
    po, x = run_at(t, 1600, 1.1, 1.45, lean=14)
    pz, xz = run_at(t + 0.17, 2000, 1.1, 1.45, lean=14)
    V(f, cam, x, GD + 50, 1.1, view="b", flip=1, pose=P(po, hat_off=(4, 4, -14)), tint=0.92)
    Z(f, cam, xz, GD + 30, 1.1, view="b", flip=1, pose=P(pz, hat_off=(0, 0, 18)), tint=0.92)
    dust(f, cam, x - 100, GD - 40, 100, t, n=2, alpha=0.5)
    return look(f, "desert")

def s64(t, d):   # WS profile: Zago back in the saddle; Viko grabs the horse's tail and is dragged along, bouncing
    f, cam = C("bg-cliff-sea", 900 + 380 * t, 1300, 1150, b=1.0, span=1400, subj=HV * 0.7, view="s")
    hx = 1000 + 450 * t
    seat, pr = horse(f, cam, hx, GC - 40, 0.7, 1, t, "gallop", 1.2)
    ride(f, cam, ZAGO, seat, pr, 0.8, 1, view="s")
    gr = clamp(t / 0.5)
    vx = hx - 330 + (1 - gr) * -150
    bounce = abs(math.sin(t * 9)) * 60 * gr
    if gr < 1:
        po, _ = run(t, 1.4, 60, 16); V(f, cam, vx, GC - 40, 0.7, view="s", flip=1, pose=P(po, armN=(120 * gr, 0)))
    else:
        V(f, cam, vx, GC - 40 - bounce, 0.7, view="s", flip=1, pose=dict(rot=70, armN=(180, 0), armF=(175, 0), legN=(-10 + 30 * math.sin(t * 9), 20), legF=(10 - 30 * math.sin(t * 9), 20), hat_lag=(0, 0, -20)))
    dust(f, cam, vx, GC - 50, 90, t, n=2, alpha=0.6)
    return look(f, "sea")

def s65(t, d):   # MS eye level: the horse slams on the brakes at the edge, both riders fly forward; Z08
    f, cam = C("bg-cliff-sea", 2050 + 170 * ease(clamp((t - 0.3) / 0.7)), GC - 180, 390, b=3, span=380, dx=0.55, subj=HV * 1.0, view="s", sh=shake(t, 8 * math.exp(-max(0, t - 0.3) * 5) * (t > 0.3)))
    sk = ease(clamp(t / 0.35))
    hx = 1820 + 250 * sk
    seat, pr = horse(f, cam, hx, GC, 0.95, 1, t, "skid", 0.5, k=sk)
    fl = clamp((t - 0.35) / 0.5)
    az = A(t, "Z08")
    if fl <= 0: ride(f, cam, ZAGO, seat, pr, 1.0, 1, view="s", pose=dict(rot=20 * sk, bend=14 * sk))
    else:
        zx = seat[0] + 260 * fl; zy = seat[1] - 120 * math.sin(fl * math.pi) + 260 * fl * fl
        land = fl >= 1
        zx = lerp(seat[0], hx + 330, fl); zy = seat[1] - 120 * math.sin(fl * math.pi) + (GC - seat[1]) * fl
        wm = 60 * math.sin(t * 14)
        Z(f, cam, zx, GC if land else zy, 1.0, view="q", flip=-1 if land else 1,
          pose=P(talk(G(t), az), stand(ZAGO), armN=(120 + wm, 30), armF=(-120 + wm, -30), rot=-6 * math.sin(t * 7)) if land else dict(rot=60 * fl, armN=(160, 0), armF=(160, 0), legN=(-30, 30), legF=(-50, 20)))
        vx = lerp(hx - 60, hx + 210, fl); vy = GC - 160 * math.sin(fl * math.pi)
        V(f, cam, vx, GC if land else vy, 1.0, view="s", flip=1,
          pose=P(stand(VIKO), idle(t), bend=10, armN=(60, 60)) if land else dict(rot=80 * fl, armN=(170, 0), armF=(170, 0), legN=(-30, 20), legF=(-50, 20)))
    if sk < 1: dust(f, cam, hx - 50, GC - 30, 120, t, n=3, alpha=0.8)
    return look(f, "sea")

def s66(t, d):   # WS high: the sea, a ship; the paper sits on its sail; W31
    f, cam = C("bg-cliff-sea", 1900, 1000 + 60 * t, 1300 - 120 * t, b=1.0, span=1500, subj=HV * 0.6, view="b")
    V(f, cam, 2150, GC - 60, 0.6, view="b", flip=1, pose=P(stand(VIKO), talk(G(t), A(t, "W31")), armN=(120, -10)))
    Z(f, cam, 1960, GC - 50, 0.6, view="b", flip=1, pose=P(stand(ZAGO), idle(t)))
    p = cam.mat() @ np.array([1700, 770, 1])
    put(f, SC_ if False else cam, spr(PAPER), 1700, 770 - 6 * math.sin(t * 3), 22, rot=6 * math.sin(t * 2))
    sparkles(f, cam, 1700, 770, 40, t, n=5, size=26)
    return look(f, "sea")

def s67(t, d):   # MS 3/4 front: they turn to each other; W32
    f, cam = C("bg-cliff-sea", 2040, GC - 170, 420, b=3, span=440, dx=0.5, subj=HV * 1.1, view="q")
    a = A(t, "W32")
    V(f, cam, 2200, GC, 1.1, view="q", flip=-1, pose=P(stand(VIKO), talk(G(t), a)), held=BLADE_HELD(170, 200))
    Z(f, cam, 1880, GC, 1.1, view="q", flip=1, pose=P(stand(ZAGO), idle(t, 0.6, 1)))
    return look(f, "sea")

def s68(t, d):   # CU: Zago nods (hat bobs on its spring); Z09
    s = 1.7; x = 1900
    f, cam = C("bg-cliff-sea", x + 10, GC - 180 * s, HV * s * 0.62, b=6, subj=HV * s, view="q")
    a = A(t, "Z09"); nod = math.sin(clamp(t / 0.6) * math.pi * 2)
    p = P(stand(ZAGO), talk(G(t), a, idle(t, 0.5)), head=10 * nod)
    p["hat_lag"] = (0, 6 * nod, -5 * nod)
    Z(f, cam, x, GC, s, view="q", flip=1, pose=p)
    return look(f, "sea")

def s69(t, d):   # WS low: run-up, both jump off the cliff; mid-air Viko turns to camera; W33
    run_t = 0.9; u = clamp((t - run_t) / 1.2)
    cy = 1200 + 300 * u
    f, cam = C("bg-cliff-sea", 2250, cy, 1150, b=1.0, span=1300, subj=HV * 0.9, view="f")
    a = A(t, "W33")
    if t < run_t:
        po, x = run_at(t, 1900, 0.9, 1.4); pz, xz = run_at(t + 0.2, 1750, 0.9, 1.4)
        V(f, cam, x, GC, 0.9, view="s", flip=1, pose=po, held=BLADE_HELD(170, 200))
        Z(f, cam, xz, GC, 0.9, view="s", flip=1, pose=pz)
    else:
        x = 2300 + 350 * u; y = GC - 260 * math.sin(min(u, 0.5) * math.pi) + 300 * max(0, u - 0.5) ** 2
        V(f, cam, x, y, 0.9, view="f", flip=1, pose=P(talk(G(t), a), dict(armN=(160, -20), armF=(-160, 20), legN=(-20, 30), legF=(20, 30), hat_lag=(0, -8, 6 * math.sin(t * 6)))),
          held=BLADE_HELD(170, 180))
        Z(f, cam, x - 250, y + 40, 0.9, view="q", flip=1, pose=dict(rot=15 * math.sin(t * 3), armN=(170, 0), armF=(-170, 0), legN=(-30, 30), legF=(30, 40)))
    if u > 0.55:
        c = SH.follow_card("بخش بعدی"); al = clamp((u - 0.55) / 0.25)
        blit(f, c, M3(W / 2 + (300 if YT else 180), CARD_Y + 20, 0, (0.6 if YT else 0.75) * (0.85 + 0.15 * al)) @ M3(-c.shape[1] / 2, -c.shape[0] / 2), al)
    return look(f, "sea")

SC_ = None

# ------------------------------------------------------------------ frame
def frame(T):
    for name, t0, d in SHOTS:
        if t0 <= T < t0 + d or name == SHOTS[-1][0]:
            _cur["t0"] = t0; _cur["name"] = name; _cur["sq"] = None
            E.IDLE_T = T
            f = globals()[name](T - t0, d)
            f = keystone(f, META[name][1])
            break
    for lid in LINES:
        if lid in LS:
            a0, a1 = LS[lid] - 0.05, LS[lid] + VD[lid] + 0.3
            if a0 <= T <= a1:
                al = min(clamp((T - a0) / 0.12), clamp((a1 - T) / 0.12))
                sp = sub_sprite(lid)
                blit(f, sp, M3(W / 2 - sp.shape[1] / 2, SUB_Y - sp.shape[0] / 2), al)
    return f

def shot_table():
    """measured size (main subject height / frame height at mid-shot) + angle actually used, per shot"""
    rows = []
    for name, t0, d in SHOTS:
        _cur["rec"] = None; frame(t0 + d / 2)
        rec = _cur["rec"] or (0, "-")
        size, ang, lines = META[name]
        act = "BLACK" if size == "BLACK" else size_of(rec[0])
        vert = "low" if "low" in ang else "high" if "high" in ang else "eye"
        view = {"q": "3/4F", "b": "3/4B", "s": "profile", "f": "front", "-": "-"}[rec[1]]
        if ang == "OTS": view = "OTS"
        rows.append(dict(shot=int(name[1:]), start=round(t0, 2), dur=round(d, 2), plan_size=size, plan_angle=ang, size=act,
                         frac=round(rec[0], 2), angle=f"{vert}/{view}", lines=" ".join(lines)))
    return rows

def render_chunk(args):
    i0, i1, path = args
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); return path

if __name__ == "__main__":
    args = sys.argv[1:]
    if "--stills" in args:
        k = args.index("--stills"); ts = [float(x) for x in args[k + 1].split(",")]; od = args[k + 2]; os.makedirs(od, exist_ok=True)
        for tt in ts: cv2.imwrite(os.path.join(od, f"{FMT}-{tt:07.2f}.png"), frame(tt))
        sys.exit(0)
    if "--sheet" in args:   # contact sheet: mid-frame of every shot
        out = args[args.index("--sheet") + 1]; tw = 270 if not YT else 384; th = int(tw * H / W); cols = 10 if not YT else 7
        tiles = []
        for name, t0, d in SHOTS:
            im = cv2.resize(frame(t0 + d * 0.6), (tw, th), interpolation=cv2.INTER_AREA)
            cv2.putText(im, name, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2); tiles.append(im)
        while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
        cv2.imwrite(out, np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])); sys.exit(0)
    if "--csv" in args:
        import csv
        out = args[args.index("--csv") + 1]; rows = shot_table()
        with open(out, "w", newline="", encoding="utf8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
        bad = [(a["shot"], b["shot"]) for a, b in zip(rows, rows[1:]) if a["size"] == b["size"] and a["angle"] == b["angle"]]
        tot = sum(r["dur"] for r in rows)
        ws = sum(r["dur"] for r in rows if r["size"] == "WS") / tot; cl = sum(r["dur"] for r in rows if r["size"] in ("CU", "ECU")) / tot
        wsn = sum(1 for r in rows if r["size"] == "WS") / len(rows); cln = sum(1 for r in rows if r["size"] in ("CU", "ECU")) / len(rows)
        mism = [r["shot"] for r in rows if r["plan_size"] != r["size"]]
        print(f"{FMT}: rule16 same size+angle back-to-back: {bad or 'none'}; WS {ws:.0%} of time ({wsn:.0%} of shots); "
              f"CU+ECU {cl:.0%} of time ({cln:.0%} of shots); size differs from plan: {mism or 'none'}")
        sys.exit(0)
    if "--shots" in args:
        for n, t0, d in SHOTS: print(f"{n}\t{t0:.2f}\t{d:.2f}\t{META[n][0]}\t{META[n][1]}")
        print("TOTAL", round(TOTAL, 2)); sys.exit(0)
    out = args[0]; jobs = int(args[args.index("--jobs") + 1]) if "--jobs" in args else 4
    N = int(round(TOTAL * FPS)); step = 150; tmp = f"/tmp/v2/chunks-{FMT}"; os.makedirs(tmp, exist_ok=True)
    work = [(i, min(N, i + step), f"{tmp}/c{i:06d}.mp4") for i in range(0, N, step)]
    with Pool(jobs) as pool:
        parts = []
        for j, pth in enumerate(pool.imap(render_chunk, work)):
            parts.append(pth); print("chunk", j + 1, "/", len(work), flush=True)
    with open(f"{tmp}/list.txt", "w") as fh:
        for pth in parts: fh.write(f"file '{pth}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt", "-c", "copy", out], check=True)
    print("done", out, round(TOTAL, 2))
