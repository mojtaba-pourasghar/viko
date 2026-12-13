#!/usr/bin/env python3
"""Episode 1, part 3 «دریا، شب و چهارراه» (the last part of episode 1).

Follows docs/19-episode-01-part-03-scenario.md (86 shots + 1 card, size + angle per shot) and bible rules 13-20:
- every character is built from jointed parts: Viko / Zago / Captain Hook (separate hook) / Kalle-pa / pirates
  (tools/rig3/biped.py), shark with separate tail, fins and hinged jaw, monkeys with 7-piece tail, liana in segments
  (tools/rig3/sea.py). Motion = joint angles over time, anticipation, squash/stretch, hat/tail/vine lag.
- every shot is framed at the size of the scenario table (measured on the main subject) and its angle; the camera moves.
- one script for both deliveries (rule 19): VIKO_FMT=yt renders 1920x1080 with its own horizontal framing.
Usage: python3 tools/reel03.py out_silent.mp4 [--stills t1,t2,.. outdir] [--shots] [--csv path] [--sheet path] [--jobs N]
Needs TIMING=/tmp/v3/timing.json (tools/voice/build_reel03.py)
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
from biped import biped, VIKO, ZAGO, CAPTAIN, KALLEPA, PIRATES, ZAGO_LEAF, idle, talk, run, walk, stand, crouch, Pen, INK, hexc
import sea as SEA
from bgs import render_bg, bg_size

YT = W > H
FMT = "yt" if YT else "reel"
TIM = json.load(open(os.environ.get("TIMING", "/tmp/v3/timing.json")))
VD, ENV = TIM["dur"], TIM["env"]
P3 = "rig3/p3/"

# ------------------------------------------------------------------ speakers / subtitles (no diacritics)
SPK = {"viko": ("ویکو", (60, 141, 224)), "zago": ("زاگو", (170, 40, 120)), "cap": ("ناخدا قلاب", (40, 40, 170)),
       "kp": ("کله‌پا", (80, 140, 60)), "pir": ("دزدان", (60, 60, 150)), "shark": ("کوسه‌ی گرسنه", (150, 110, 70)),
       "boss": ("رئیس میمون‌ها", (40, 100, 170)), "monk": ("میمون‌ها", (40, 110, 160))}
LINES = {
    "V01": ("viko", ["چطوری شد که... من این‌جام؟!"]), "C01": ("cap", ["تخته رو بدید بالا!"]),
    "V02": ("viko", ["آخ! کی گفته فرود باید نرم باشه؟!"]), "P01": ("pir", ["دو تا مزاحم! دو تا مزاحم!"]),
    "M01": ("kp", ["ناخدا قلاب!", "دو نفر از آسمون افتادن روی عرشه!"]),
    "C02": ("cap", ["من ناخدا قلابم، ترس هفت دریا!", "هر کی روی کشتی من بیفته، نوکر منه!"]),
    "V03": ("viko", ["اون کاغذ بالای دکل مال منه!"]), "C03": ("cap", ["کاغذ؟ نقشه‌ی گنج؟", "آها! همین رو می‌خواستم!"]),
    "Z01": ("zago", ["اگه ما رو بگیرن،", "هیچ‌کدوممون کاغذ رو نداریم."]), "V04": ("viko", ["باشه. فقط تا بالای دکل."]),
    "M02": ("kp", ["ناخدا، بندازیمش تو آب؟"]), "C04": ("cap", ["تخته‌ی من دروغ نمی‌گه.", "یه قدم دیگه."]),
    "V05": ("viko", ["صبر کنید! من یه معامله دارم!"]), "C05": ("cap", ["کی بشکه انداخت؟!"]),
    "M03": ("kp", ["ناخدا! شمشیرش چوبی نیست!"]), "C06": ("cap", ["چوبی باشه یا آهنی،", "قلاب من از همه‌ش محکم‌تره!"]),
    "C07": ("cap", ["کلاه من!", "بدون کلاهم سرما می‌خورم!"]), "Z02": ("zago", ["بدو بالا، قهرمان.", "من از این طرف می‌رم."]),
    "V06": ("viko", ["من زودتر می‌رسم!"]), "V07": ("viko", ["دکل داره می‌شکنه!"]), "Z03": ("zago", ["کاغذ رو ول نکن!"]),
    "V08": ("viko", ["ول نمی‌کنم!"]),
    "S01": ("shark", ["سلام. من کوسه‌ی گرسنه‌ام. فقط کلاه می‌خورم.", "آدم‌ها استخون زیاد دارن."]),
    "V09": ("viko", ["کلاه؟ کلاه من نه!", "این مال پدربزرگمه!"]), "Z04": ("zago", ["کلاه من!!! نه نه نه!"]),
    "S02": ("shark", ["...ترش بود. سیاه بود. ولی خوب بود."]), "Z05": ("zago", ["کلاه من... بیست ساله داشتمش."]),
    "V10": ("viko", ["نگاه کن! جزیره!"]), "V11": ("viko", ["سرد... همه‌جا سرده."]),
    "V12": ("viko", ["دایره‌ی اول تقریباً کامل شده.", "پدربزرگ، دارم می‌رم."]), "Z06": ("zago", ["چرا دنبال این کاغذی؟"]),
    "V13": ("viko", ["پدربزرگم نرفت. من می‌رم."]), "Z07": ("zago", ["من رفتم. هیچی نبود."]),
    "Z08": ("zago", ["ساعت از دوازده گذشته.", "الان فرداست."]), "V14": ("viko", ["کجا رفت؟! کاغذ!"]),
    "V15": ("viko", ["ردپاش به جنگل می‌ره."]), "Z09": ("zago", ["از این طرف، قهرمان!"]), "V16": ("viko", ["آآآهای!"]),
    "K01": ("monk", ["قاضی‌های جنگل!", "همه‌ی کلاه‌ها مال ماست!"]),
    "K02": ("boss", ["من رئیس میمون‌هام. کلاه آبی؟", "عالیه! ده تا موز!"]), "V17": ("viko", ["هی! کلاهم رو پس بده!"]),
    "K03": ("boss", ["اول موز بیار!"]), "Z10": ("zago", ["این چیه دور من؟! لیانا؟!"]), "V18": ("viko", ["گرفتمش!"]),
    "V19": ("viko", ["این... خودمم؟"]), "Z11": ("zago", ["باشه. این دور مال تو."]),
    "V20": ("viko", ["بیست دنیا. بیست تکه. من همه‌شون رو پیدا می‌کنم.", "و وقتی پیدا کردم، می‌فهمم گنج چیه."]),
    "V21": ("viko", ["آچی! سرمام شد!"]), "V22": ("viko", ["برای دیدن قسمت دوم،", "فالو کنید!"]),
}
LAYERS = {}     # layered group lines (P01 pirates, K01 monkeys) are mixed into one file by build_reel03.py
SUB_Y = H - 130 if YT else 1500
CARD_Y = 150 if YT else 330
CARD_S = 0.5 if YT else 0.62

_subc = {}
def sub_sprite(lid):
    if lid in _subc: return _subc[lid]
    spk, lines = LINES[lid]; name, col = SPK[spk]
    if YT and len(lines) > 1 and sum(len(l) for l in lines) < 60: lines = [" ".join(lines)]
    fs = 50 if YT else 52
    f = E.font("Vazirmatn-ExtraBold.ttf", fs); fn = E.font("Vazirmatn-ExtraBold.ttf", 30 if YT else 32)
    tw = lambda l: f.getbbox(l, direction="rtl", language="fa")[2] - f.getbbox(l, direction="rtl", language="fa")[0]
    maxw = 1400 if YT else 900; out = []
    for l in lines:                      # wrap long lines on word boundaries
        cur = ""
        for w_ in l.split(" "):
            if cur and tw(cur + " " + w_) > maxw: out.append(cur); cur = w_
            else: cur = (cur + " " + w_).strip()
        out.append(cur)
    lines = out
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
TABLE = [
    ("s01", "ECU", "low", 1.5, []), ("s02", "CU", "3/4F", 1.5, []), ("s03", "WS", "high", 2.5, [("V01", 0.3)]),
    ("s04", "MS", "OTS", 2.5, [("C01", 0.2)]), ("s05", "BLACK", "-", 1.8, []),
    ("s06", "WS", "high", 2.5, []), ("s07", "MS", "low", 2.0, []), ("s08", "CU", "3/4F", 2.0, [("V02", 0.3)]),
    ("s09", "MS", "3/4B", 2.0, [("P01", 0.2)]), ("s10", "MS", "3/4F", 2.5, [("M01", 0.3)]),
    ("s11", "WS", "profile", 3.0, [("C02", 0.3)]), ("s12", "MS", "OTS", 2.0, [("V03", 0.2)]), ("s13", "WS", "low", 2.0, []),
    ("s14", "MS", "3/4F", 2.5, [("C03", 0.2)]), ("s15", "CU", "profile", 2.0, [("Z01", 0.2)]), ("s16", "MS", "3/4B", 2.0, [("V04", 0.2)]),
    ("s17", "WS", "high", 2.0, []), ("s18", "MS", "3/4F", 2.0, [("M02", 0.3)]), ("s19", "WS", "profile", 2.5, [("C04", 0.3)]),
    ("s20", "CU", "low", 1.6, []), ("s21", "MS", "3/4B", 2.0, [("V05", 0.2)]), ("s22", "MS", "high", 1.8, []),
    ("s23", "WS", "3/4F", 2.0, []), ("s24", "CU", "3/4F", 1.8, [("C05", 0.2)]),
    ("s25", "WS", "high", 2.5, []), ("s26", "MS", "3/4B", 2.0, []), ("s27", "CU", "3/4F", 2.0, [("M03", 0.5)]),
    ("s28", "MS", "profile", 2.0, [("C06", 0.2)]), ("s29", "WS", "low", 2.5, []), ("s30", "MS", "OTS", 2.0, []),
    ("s31", "CU", "3/4B", 1.8, [("C07", 0.2)]), ("s32", "WS", "3/4F", 2.0, []), ("s33", "MS", "high", 2.0, [("Z02", 0.2)]),
    ("s34", "MS", "profile", 1.8, [("V06", 0.2)]),
    ("s35", "WS", "low", 3.0, []), ("s36", "MS", "3/4B", 2.0, []), ("s37", "ECU", "3/4F", 1.4, []), ("s38", "WS", "high", 2.0, []),
    ("s39", "MS", "3/4F", 2.0, []), ("s40", "CU", "low", 1.8, []), ("s41", "WS", "profile", 2.5, [("V07", 0.5)]),
    ("s42", "MS", "3/4B", 2.0, [("Z03", 0.2)]), ("s43", "MS", "high", 1.8, [("V08", 0.2)]), ("s44", "WS", "3/4F", 2.5, []),
    ("s45", "WS", "high", 2.5, []), ("s46", "CU", "low", 1.8, []), ("s47", "MS", "3/4F", 3.0, [("S01", 0.4)]),
    ("s48", "MS", "3/4B", 2.0, [("V09", 0.2)]), ("s49", "WS", "profile", 2.2, []), ("s50", "MS", "OTS", 1.8, []),
    ("s51", "ECU", "3/4F", 1.5, [("Z04", 0.25)]), ("s52", "CU", "3/4F", 2.0, [("S02", 0.5)]), ("s53", "MS", "low", 2.0, [("Z05", 0.3)]),
    ("s54", "WS", "high", 2.5, [("V10", 0.6)]),
    ("s55", "WS", "profile", 3.0, []), ("s56", "MS", "3/4F", 2.0, [("V11", 0.2)]), ("s57", "CU", "3/4B", 2.5, [("V12", 0.2)]),
    ("s58", "MS", "OTS", 2.0, []), ("s59", "WS", "3/4F", 2.0, []), ("s60", "MS", "profile", 2.0, [("Z06", 0.5)]),
    ("s61", "CU", "low", 2.0, [("V13", 0.3)]), ("s62", "MS", "3/4F", 2.0, [("Z07", 0.4)]), ("s63", "WS", "high", 2.0, []),
    ("s64", "ECU", "3/4F", 2.4, [("Z08", 0.9)]), ("s65", "MS", "3/4B", 2.0, [("V14", 0.3)]),
    ("s66", "WS", "low", 3.0, [("V15", 0.9)]), ("s67", "MS", "high", 2.0, [("Z09", 0.2)]), ("s68", "MS", "3/4F", 2.0, [("V16", 0.3)]),
    ("s69", "WS", "profile", 1.5, []), ("s70", "MS", "3/4B", 2.0, [("K01", 0.2)]), ("s71", "CU", "3/4F", 2.5, [("K02", 0.2)]),
    ("s72", "MS", "OTS", 2.0, [("V17", 0.2)]), ("s73", "CU", "profile", 1.8, [("K03", 0.2)]), ("s74", "WS", "high", 2.5, []),
    ("s75", "MS", "low", 2.0, [("Z10", 0.3)]), ("s76", "MS", "3/4F", 1.8, []), ("s77", "WS", "3/4B", 2.0, [("V18", 0.8)]),
    ("s78", "WS", "low", 3.0, []), ("s79", "MS", "3/4F", 2.0, []), ("s80", "CU", "3/4B", 2.5, [("V19", 1.0)]),
    ("s81", "WS", "high", 2.0, [("Z11", 0.4)]), ("s82", "MS", "profile", 2.0, []), ("s83", "CU", "3/4F", 3.0, [("V20", 0.3)]),
    ("s84", "MS", "3/4F", 2.0, [("V21", 0.3)]), ("s85", "MS", "3/4B", 2.0, []), ("s86", "MS", "3/4F", 2.5, [("V22", 0.3)]),
    ("s87", "WS", "high", 3.5, []),
]
# Speech runs continuously: a long line may carry over the cut into the next shot (L-cut) - the shot only has to hold its
# speaker for OVER of the line; the next line never starts before the previous one ended (+GAP).
TAIL, GAP, OVER = 0.25, 0.2, float(os.environ.get("OVER", "0.45"))
MSCALE = float(os.environ.get("MSCALE", "0.6"))   # silent-shot minimums scaled to land the part near 188 s
SHOTS, LS, META = [], {}, {}
_t = 0.0; _vc = 0.0
def vdur(lid): return max(VD[x] for x in LAYERS[lid]) if lid in LAYERS else VD[lid]
for name, size, ang, mind, lines in TABLE:
    end = 0.0
    for lid, off in lines:
        st = max(_t + (off or 0.1), _vc + GAP)
        LS[lid] = st; _vc = st + vdur(lid)
        end = max(end, st - _t + min(vdur(lid), OVER * vdur(lid) + 0.5) + TAIL)
    d = max(max(1.2, mind * (min(1.0, MSCALE + 0.25) if size == "WS" else MSCALE)), end)
    if name == TABLE[-1][0]: d = max(d, _vc - _t + 1.0)
    SHOTS.append((name, _t, d)); META[name] = (size, ang, [l for l, _ in lines]); _t += d
TOTAL = _t

def amp(T, ids):
    a = 0.0
    for i in ids:
        if i in LS:
            k = int((T - LS[i]) * 30)
            for e in LAYERS.get(i, [i]):
                if 0 <= k < len(ENV[e]): a = max(a, ENV[e][k])
    return a

_cur = {"t0": 0.0, "name": "", "rec": None}
def G(t): return _cur["t0"] + t
def A(t, *ids): return amp(G(t), ids)

# ------------------------------------------------------------------ camera
HV, HC, HP, HK, HS, HM = 300, 290, 262, 205, 190, 150
def C(bg, cx, cy, vis, b=2.5, span=None, subj=None, view="q", sh=(0, 0), dx=None):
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
    k = 0.07 if YT else 0.09
    if "low" in ang: src = np.float32([[0, 0], [W, 0], [W * (1 - k), H], [W * k, H]])
    elif "high" in ang: src = np.float32([[W * k, 0], [W * (1 - k), 0], [W, H], [0, H]])
    else: return f
    M = cv2.getPerspectiveTransform(src, np.float32([[0, 0], [W, 0], [W, H], [0, H]]))
    return cv2.warpPerspective(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def fg_blur(f, draw, k=7):
    lay = np.zeros_like(f); m = np.zeros(f.shape[:2], np.uint8)
    draw(lay)
    m[(lay.sum(2) > 0)] = 255
    lay = cv2.GaussianBlur(lay, (0, 0), k); mm = cv2.GaussianBlur(m, (0, 0), k).astype(np.float32)[..., None] / 255
    mm = np.minimum(1, mm * 1.3)
    f[:] = (f * (1 - mm) + lay / np.maximum(mm, 1e-3) * mm * (mm > 0.02)).clip(0, 255).astype(np.uint8)

import biped as _BP
def talk(t, a, base=None, seed=0.0):
    p = _BP.talk(t, a, base, seed)
    p["armN"] = (20 + 38 * a + 8 * math.sin(t * 5 + seed), 22 + 22 * a)
    return p
def drops(f, cam, x, y, t, n=2, size=14):
    for i in range(n):
        u = (t * 1.3 + i * 0.5) % 1.0
        E.draw_fx(f, cam, "drop", x + (size if i else -size), y + size * 2.2 * u, size, alpha=1 - u)

DXF = 0.62
def X(x):
    q = _cur.get("sq")
    return x if not q else q[0] + (x - q[0]) * q[1]
def _B(D):
    def fn(f, cam, x, y, s, view="q", flip=1, pose=None, held=None, tint=None):
        return biped(f, cam, D, X(x), y, s=s, flip=flip, view=view, pose=pose, held=held, tint=tint)
    return fn
V, Z, ZL, CAP, KP = _B(VIKO), _B(ZAGO), _B(ZAGO_LEAF), _B(CAPTAIN), _B(KALLEPA)
PIR = [_B(D) for D in PIRATES]
def shark(f, cam, x, *a, **k): return SEA.shark(f, cam, X(x), *a, **k)
def monkey(f, cam, x, *a, **k): return SEA.monkey(f, cam, X(x), *a, **k)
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
WOOD_HELD = lambda h=150: (SWD(), h, 35, (0.12, 0.86))
BLADE_HELD = lambda h=180, r=180: (blade(), h, r, (0.5, 0.18))
MAP_HELD = lambda h=60, r=0: (spr(P3 + "paper-map-open.png"), h, r, (0.5, 0.5))
BALL_HELD = lambda h=46: (spr(PAPER), h, 0, (0.5, 0.5))
SWORD_P = lambda h=120: (blade(), h, 200, (0.5, 0.18))

def run_at(t, x0, s, speed=1.0, stride=60, lean=10, flip=1):
    po, dx = run(t, speed, stride, lean); return po, x0 + dx * s * flip
def walk_at(t, x0, s, speed=1.0, flip=1):
    po, dx = walk(t, speed); return po, x0 + dx * s * flip

def shadow(f, cam, x, y, w, h=None, a=0.28):
    x = X(x); p = cam.mat() @ np.array([x, y, 1]); r = (max(1, int(w * cam.z / 2)), max(1, int((h or w * 0.18) * cam.z / 2)))
    ov = f.copy(); cv2.ellipse(ov, (int(p[0]), int(p[1])), r, 0, 0, 360, (40, 40, 60), -1, cv2.LINE_AA)
    f[:] = cv2.addWeighted(ov, a, f, 1 - a, 0)

def name_card(f, lines, t, t0=0.25):
    a = clamp((t - t0) / 0.2)
    if a > 0: E.draw_card(f, lines, W / 2, CARD_Y, scale=CARD_S * (0.85 + 0.15 * ease(a)), alpha=a, size=92, rot=3)

def ropes(f, cam, x, y, s, flip=1):
    """rope loops around Viko's body (hands tied behind)"""
    pen = Pen(f, cam.mat() @ M3(X(x), y, 0, s * flip, s), 3 * s * cam.z)
    for yy in (-150, -128):
        pen.line([(-34, yy), (-10, yy + 6), (12, yy + 6), (34, yy)], 6, (60, 130, 190))

def tied():   # arms behind the back
    return dict(armN=(-35, -25), armF=(-40, -20))

def stars(f, cam, x, y, r, t, n=4, size=40):
    for i in range(n):
        a = i / n * 2 * math.pi + t * 5
        put(f, cam, P3 + "star.png", x + r * math.cos(a), y + r * 0.35 * math.sin(a), size, rot=t * 200)

def barrel(f, cam, x, y, h, roll=0.0, side=False):
    if side: put(f, cam, P3 + "barrel-side.png", x, y - h * 0.5, h, rot=roll)
    else: put(f, cam, P3 + "barrel.png", x, y, h, anc=(0.5, 1.0), rot=roll)

SEA_COL = (196, 140, 64)                 # BGR front water, calm sea
STORM_COL = (110, 72, 38)
def sea_front(f, cam, y, t, col=SEA_COL, a=0.9, amp=14, x0=-200, x1=4000):
    SEA.water_front(f, cam, x0, x1, y, t, col=col, a=a, amp=amp)

def hull(f, cam, x_edge, deck_y, s=1.0, side=1):
    """the pirate ship's side (flat brown hull + rail) occupying x < x_edge (side=1)"""
    pen = Pen(f, cam.mat(), 3.6 * cam.z)
    x0 = x_edge - side * 2400
    pen.poly([(x0, deck_y), (x_edge, deck_y), (x_edge - side * 40, deck_y + 700), (x0, deck_y + 700)], hexc("#7A4A26"))
    for k in range(1, 5): pen.poly([(x0, deck_y + k * 80), (x_edge - side * 8 * k, deck_y + k * 80)], None, closed=False)
    pen.poly([(x0, deck_y - 70), (x_edge, deck_y - 70), (x_edge, deck_y - 52), (x0, deck_y - 52)], hexc("#9C6236"))
    for k in range(12): xx = x_edge - side * (30 + k * 70); pen.poly([(xx - 8, deck_y - 52), (xx + 8, deck_y - 52), (xx + 8, deck_y), (xx - 8, deck_y)], hexc("#9C6236"))

def flash(f, k):
    if k > 0: f[:] = np.clip(f.astype(np.float32) + 160 * k, 0, 255).astype(np.uint8)

def darken(f, k):
    if k > 0: f[:] = (f * (1 - k)).astype(np.uint8)

def look(f, mode, t=0.0):
    if mode == "sea": grade(f, "vivid")
    elif mode == "deck": grade(f, "vivid")
    elif mode == "storm": f[:] = desat(f, 0.35, warm=False); tint(f, (90, 60, 40), 0.18); vignette(f, 0.55)
    elif mode == "night": tint(f, (70, 30, 10), 0.18); vignette(f, 0.6)
    elif mode == "jungle":
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] = np.clip(hsv[..., 1] * 1.3, 0, 255)
        f[:] = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR); vignette(f, 0.35)
    elif mode == "cross": grade(f, "vivid")
    elif mode == "snow": vignette(f, 0.25)
    return f

def fire_light(f, cam, x, y, r, t, k=1.0):
    p = cam.mat() @ np.array([X(x), y, 1])
    glow(f, p[0], p[1], r * cam.z * (1 + 0.05 * math.sin(t * 17)), (40, 140, 255), 0.55 * k)

def campfire(f, cam, x, y, h, t, lit=1.0):
    pen = Pen(f, cam.mat(), 3.2 * cam.z)
    for i in range(7):   # stones
        a = i / 7 * math.pi; sx_ = x + math.cos(a) * h * 0.55; pen.poly(SEA.ellipse_pts(X(sx_), y + 4, h * 0.22, h * 0.13, 14), (90, 100, 112))
    if lit > 0.02:
        put(f, cam, P3 + "campfire.png", x, y + 6, h * (0.95 + 0.06 * math.sin(t * 13)) * lit, anc=(0.5, 1.0), sx=1 + 0.05 * math.sin(t * 9))
    else:
        for i in range(3):   # smoke
            u = (t * 0.5 + i * 0.33) % 1
            put(f, cam, P2 + "dust-" + "abc"[i] + ".png", x + 20 * math.sin(u * 6 + i), y - 30 - 200 * u, 60 * (0.6 + u), alpha=(1 - u) * 0.5)

def map_open(f, cam, x, y, h, r=0.0, ink=0.0, me=0.0, t=0.0):
    """the open map piece: ink flows into the first circle (top right), a tiny Viko appears in it"""
    sp = spr(P3 + "paper-map-open.png"); k = h / sp.shape[0]
    M = cam.mat() @ M3(X(x), y, r, k, k) @ M3(-sp.shape[1] / 2, -sp.shape[0] / 2)
    blit(f, sp, M)
    pen = Pen(f, M, 2.5 * k * cam.z)
    c = (735, 75)
    if ink > 0:
        a1 = 360 * clamp(ink)
        pts = [c] + [(c[0] + 25 * math.cos(math.radians(-90 + a)), c[1] + 25 * math.sin(math.radians(-90 + a))) for a in np.linspace(0, a1, 30)]
        pen.poly(pts, (50, 60, 120), ink=False)
    if me > 0:
        sub = np.array(M) @ M3(c[0], c[1] + 20, 0, 0.13 * clamp(me) + 1e-3, 0.13 * clamp(me) + 1e-3)
        class _C:   # draw Viko through the paper's matrix
            z = cam.z * k * 0.13
            def mat(self_): return sub
        biped(f, _C(), VIKO, 0, 0, s=1.0, view="f", pose=dict(armN=(150, 0), armF=(-150, 0)))

def pencil(f, cam, x, y, h, r=0.0):
    put(f, cam, P3 + "pencil.png", x, y, h, rot=r, anc=(0.97, 0.5))

# grounds per set (scene px)
GS, WL, GN, BR, GJ, GX, GW = 1720, 1460, 1360, 610, 1840, 1720, 1800
SAIL_P = (950, 800)     # paper on the sail in bg-mast-top
POLE = 1160             # mast pole x in bg-mast-top
FIRE = (1668, 1330)     # campfire on bg-night-beach
NIGHT = "bg-night-beach"
PAPER_S = P3 + "paper-scrap.png"
PAPER_HELD = lambda h=40, r=-10: (spr(PAPER_S), h, r, (0.5, 0.5))
HGT = {}
def _hgt():
    HGT.update({V: HV, Z: 275, ZL: 285, CAP: 335, KP: 215, PIR[0]: HP, PIR[1]: HP, PIR[2]: HP})
_DUMMY = np.zeros((2, 2, 3), np.uint8)

def FC(bg, size, who, x, y, s, view="q", flip=1, pose=None, held=None, subj=None, b=None, ox=0.0, oy=0.0, sq=None, sh=(0, 0), focus=None, k=1.0):
    """frame a shot on one character at the scenario size. CU follows the head (dry run of the rig)."""
    if not HGT: _hgt()
    subj = subj or HGT.get(who, HV) * s
    if size == "WS":
        vis = subj / 0.42 * k; cx, cy = x, y - 0.5 * subj - 0.08 * vis
    elif size == "MS":
        vis = subj * 1.08 * k; cx, cy = x, y - 0.5 * subj
        if who is not None:
            hx = who(_DUMMY, Cam(0, 0, 1, (0, 0)), x, y, s, view=view, flip=flip, pose=pose)["head_scene"][0]
            cx = (x + hx) / 2
    elif size == "CU":
        vis = subj * 0.62 * k
        if who is not None:
            hx, hy = who(_DUMMY, Cam(0, 0, 1, (0, 0)), x, y, s, view=view, flip=flip, pose=pose)["head_scene"]
            cx, cy = hx, hy + 0.12 * subj
        else: cx, cy = focus
    else:   # ECU
        vis = subj * 0.27 * k; cx, cy = focus
    cx += ox * (1 if YT else 0.35); cy += oy
    if b is None: b = {"WS": 0.8, "MS": 3, "CU": 6, "ECU": 5}[size]
    f, cam = C(bg, cx, cy, vis, b, subj=subj, view=view, sh=sh)
    if sq and not YT: _cur["sq"] = (cx, sq)
    return f, cam

# ================================================================== SEQ 0 — HOOK: on the plank above the sharks
def plank_set(f, cam, t, bend=0.0, tip=1950):
    hull(f, cam, X(1300), 1150)
    return SEA.plank(f, cam, X(1290), 1150, X(tip) - X(1290), 1.0, bend)

def s01(t, d):   # ECU low: Viko's shoe trembles at the plank tip; water and a fin below
    x = 1880; tr = 3 * math.sin(t * 40)
    f, cam = FC("bg-calm-sea", "ECU", V, x, 1150, 1.0, view="s", focus=(x + 10 + 6 * t, 1150 + 10))
    shark(f, cam, x - 60 + 90 * t, 1215, 0.45, 1, t, fin_only=True)
    sea_front(f, cam, 1215, t, amp=6)
    plank_set(f, cam, t, bend=6 + 3 * math.sin(t * 30))
    V(f, cam, x - 30, 1150, 1.0, view="s", flip=1, pose=P(stand(VIKO), tied(), footN=(30, 0), shoeN=-8 + tr, dy=tr * 0.3))
    return look(f, "sea")

def s02(t, d):   # CU 3/4 front: Viko, hands tied, sweating
    x = 1850; tr = 2 * math.sin(t * 33)
    po = P(stand(VIKO), idle(t, 0.5), tied(), head=-4 + tr, sq=1 - 0.01 * math.sin(t * 20))
    f, cam = FC("bg-calm-sea", "CU", V, x, 1150, 1.0, view="q", flip=-1, pose=po)
    plank_set(f, cam, t, bend=6)
    r = V(f, cam, x, 1150, 1.0, view="q", flip=-1, pose=po)
    ropes(f, cam, x, 1150, 1.0, -1)
    drops(f, cam, r["head_scene"][0] + 22, r["head_scene"][1] - 10, t, n=2, size=12)
    return look(f, "sea")

def s03(t, d):   # WS high: long plank, Viko above a ring of sharks, pirates on the rail; V01
    f, cam = C("bg-calm-sea", 1560 + 30 * t, 1180, 1150 - 40 * t, b=1.0, span=1300, subj=HV * 0.8, view="q")
    for i in range(3):
        a = t * 1.2 + i * 2.1
        shark(f, cam, 1880 + 240 * math.cos(a), 1440, 0.7, 1 if math.sin(a) < 0 else -1, t + i, fin_only=True)
    sea_front(f, cam, 1450, t, a=0.85)
    plank_set(f, cam, t, bend=8 + 4 * math.sin(t * 20))
    a = A(t, "V01")
    V(f, cam, 1880, 1150, 0.8, view="q", flip=-1, pose=P(stand(VIKO), talk(G(t), a, idle(t, 1.2)), tied()))
    ropes(f, cam, 1880, 1150, 0.8, -1)
    for i, x in enumerate((1020, 1140, 1260)):
        PIR[i](f, cam, x, 1150, 0.75, view="q", flip=1, pose=P(stand(PIRATES[i]), idle(t, 1, i), armN=(80 + 20 * math.sin(t * 6 + i), 60)))
    CAP(f, cam, 890, 1150, 0.8, view="q", flip=1, pose=P(stand(CAPTAIN), idle(t)))
    return look(f, "sea")

def s04(t, d):   # MS OTS: from behind the captain, his hook rattles the plank; C01
    a = A(t, "C01"); rattle = 10 * math.sin(t * 25) * (0.3 + a)
    f, cam = FC("bg-calm-sea", "MS", None, 1840, 1150, 1.0, subj=HV, ox=-60, sq=0.4)
    sea_front(f, cam, 1440, t)
    plank_set(f, cam, t, bend=rattle)
    V(f, cam, 1880, 1150 + rattle, 1.0, view="q", flip=-1, pose=P(stand(VIKO), idle(t, 1.5), tied(), rot=rattle * 0.4))
    ropes(f, cam, 1880, 1150 + rattle, 1.0, -1)
    fg_blur(f, lambda lay: CAP(lay, cam, 1520, 1150 + 230, 1.5, view="b", flip=1, pose=P(stand(CAPTAIN), talk(G(t), a), armN=(70 + rattle, 30))), k=8)
    return look(f, "sea")

def s05(t, d):   # black + handwritten card
    f = flat((20, 18, 26)); a = clamp(t / 0.2)
    E.draw_card(f, ["چند دقیقه قبل"], W / 2, H / 2 - (0 if YT else 200), scale=(0.62 if YT else 0.8) * (0.85 + 0.15 * ease(a)), alpha=a, size=100, rot=-3)
    _cur["rec"] = (0, "-"); return f

# ================================================================== SEQ 1 — landing on the pirate ship
def s06(t, d):   # WS high: two dots fall from the sky toward the ship
    f, cam = C("bg-calm-sea", 1700, 900 + 100 * t, 1700 - 150 * t, b=0.5, subj=HV * 0.35, view="f")
    put(f, cam, P3 + "ship-far.png", 1700, 1330, 520, anc=(0.5, 0.8))
    sea_front(f, cam, 1400, t, a=0.5, amp=8)
    u = clamp(t / d)
    for k, (D, x0) in enumerate(((VIKO, 1560), (ZAGO, 1840))):
        y = lerp(250, 1050, u ** 1.4); s = 0.25 + 0.12 * u
        biped(f, cam, D, X(x0 + (1700 - x0) * u * 0.5), y, s=s, view="f",
              pose=dict(rot=40 * math.sin(t * 6 + k), armN=(160, 0), armF=(-160, 0), legN=(-30, 30), legF=(30, 30), hat_lag=(0, -10, 8 * math.sin(t * 9))))
        for i in range(3): E.draw_fx(f, cam, "dash", x0 + (1700 - x0) * u * 0.5 + (i - 1) * 20, y - 120 - i * 30, 30, rot=90, alpha=0.6)
    return look(f, "sea")

def s07(t, d):   # MS low: both land on barrels; barrels roll away (squash on impact)
    land = 0.35
    f, cam = FC("bg-ship-deck", "MS", None, 1800, GS, 1.0, subj=HV, sq=0.45, sh=shake(t, 14 * clamp(1 - (t - land) / 0.4) * (t > land)))
    for k, x in enumerate((1620, 1980)):
        rl = max(0, t - land) * (220 if k == 0 else -200)
        barrel(f, cam, x - rl, GS, 200, roll=rl * 0.6, side=True)
    for k, (fn, x) in enumerate(((V, 1620), (Z, 1980))):
        if t < land:
            y = GS - 200 - 900 * (1 - t / land) ** 2
            fn(f, cam, x, y, 1.0, view="f", pose=dict(armN=(160, 0), armF=(-160, 0), legN=(-20, 20), legF=(20, 20), hat_lag=(0, -12, 0)))
        else:
            u = t - land; sq = 1 - 0.18 * math.exp(-u * 8) * math.cos(u * 18)
            y = GS - 200 + min(200, 1800 * u * u)
            fn(f, cam, x + (30 if k == 0 else -30) * min(1, u * 3), y, 1.0, view="q", flip=1 if k == 0 else -1,
               pose=P(stand(VIKO if k == 0 else ZAGO), sq=sq, rot=18 * math.sin(u * 7) * math.exp(-u * 2), armN=(100, 40), armF=(-100, 40),
                      hat_lag=(0, 8 * math.exp(-u * 5), 10 * math.sin(u * 14) * math.exp(-u * 3))))
    return look(f, "deck")

def s08(t, d):   # CU 3/4 front: Viko among the barrels, stars around his head; V02
    x = 1600; a = A(t, "V02"); wob = math.sin(t * 5)
    po = P(stand(VIKO), talk(G(t), a), rot=6 * wob, head=12 * wob, armF=(70, 80), hat_lag=(4 * wob, 0, 10 * wob))
    f, cam = FC("bg-ship-deck", "CU", V, x, GS, 1.0, view="q", pose=po)
    barrel(f, cam, x - 120, GS + 40, 260, side=True)
    r = V(f, cam, x, GS, 1.0, view="q", flip=1, pose=po)
    hx, hy = r["head_scene"]; stars(f, cam, hx, hy - 48, 40, t, n=4, size=18)
    return look(f, "deck")

def s09(t, d):   # MS 3/4 back: pirates close a ring with swords; P01
    a = A(t, "P01"); close = ease(clamp(t / 1.2))
    f, cam = FC("bg-ship-deck", "MS", None, 1730, GS + 60, 1.0, subj=HP, view="b", sq=0.4)
    V(f, cam, 1660, GS - 60, 0.7, view="q", flip=1, pose=P(stand(VIKO), idle(t, 1.5), armN=(60, 80), armF=(-60, 80)), tint=0.95)
    Z(f, cam, 1800, GS - 60, 0.7, view="q", flip=-1, pose=P(stand(ZAGO), idle(t, 1.5, 1)), tint=0.95)
    for i, x in enumerate((1380, 2080, 1730)):
        xx = lerp(x, (x + 1730) / 2, close * 0.4) if i < 2 else x
        po = P(stand(PIRATES[i]), talk(G(t) + i, a), armN=(90 + 20 * math.sin(t * 7 + i), 30))
        PIR[i](f, cam, xx, GS + 60 + (i == 2) * 60, 1.0, view="b", flip=1 if i == 0 else -1, pose=po, held=SWORD_P(150))
    return look(f, "deck")

def s10(t, d):   # MS 3/4 front: Kalle-pa runs to the captain; card; M01
    po, x = run_at(t, 1500, 1.0, speed=1.6, stride=50, lean=14)
    a = A(t, "M01")
    po = P(po, talk(G(t), a, po), armN=(150 + 20 * math.sin(t * 12), 20), hat_lag=(-6, 4 * math.sin(t * 14), -8 - 6 * math.sin(t * 14)))
    f, cam = FC("bg-ship-deck", "MS", None, x + 15, GS, 1.0, subj=HGT.get(KP, 215) if HGT else 215)
    KP(f, cam, x, GS, 1.0, view="q", flip=1, pose=po)
    if t % 0.3 < 0.15: dust(f, cam, x - 50, GS - 10, 40, t, n=1, alpha=0.6)
    name_card(f, ["کله‌پا"], t)
    return look(f, "deck")

def s11(t, d):   # WS profile: Captain Hook struts the deck; card; C02
    po, x = walk_at(t, 1480, 0.8, speed=0.8)
    f, cam = C("bg-ship-deck", 1720 + 30 * t, GS - 420, 335 * 0.8 * 2.5, b=1.2, span=1200, subj=335 * 0.8, view="s")
    a = A(t, "C02")
    CAP(f, cam, x, GS, 0.8, view="s", flip=1, pose=P(po, talk(G(t), a, po), bend=-6, armN=(40 + 70 * a, 50), sq=1 + 0.03 * a))
    KP(f, cam, x - 210, GS, 0.8, view="s", flip=1, pose=P(walk(t + 0.3, 1.0)[0], armN=(140, 30)))
    V(f, cam, 2200, GS, 0.75, view="q", flip=-1, pose=P(stand(VIKO), idle(t)), tint=0.95)
    Z(f, cam, 2380, GS, 0.75, view="q", flip=-1, pose=P(stand(ZAGO), idle(t, 1, 1)), tint=0.95)
    name_card(f, ["ناخدا قلاب"], t)
    return look(f, "deck")

def s12(t, d):   # MS OTS: behind a barrel; over Zago's shoulder Viko points up at the mast; V03
    x = 1700; a = A(t, "V03"); pt = ease(clamp((t - 0.2) / 0.3))
    po = P(stand(VIKO), talk(G(t), a), armN=(170 * pt + 10, 10), head=-12 * pt, sq=1 + 0.03 * pt)
    f, cam = FC("bg-ship-deck", "MS", V, x, GS, 1.0, view="q", pose=po, ox=60, sq=0.45)
    V(f, cam, x, GS, 1.0, view="q", flip=1, pose=po)
    barrel(f, cam, x + 30, GS + 170, 280)
    fg_blur(f, lambda lay: Z(lay, cam, x + 330, GS + 250, 1.6, view="b", flip=-1, pose=P(stand(ZAGO), idle(t, 0.5))), k=9)
    return look(f, "deck")

def s13(t, d):   # WS low: the paper on the sail at the top of the mast; black flag flutters
    f, cam = C("bg-mast-top", 1250, 950 - 60 * t, 1600, b=0.5, subj=HV * 0.25, view="f")
    put(f, cam, PAPER_S, SAIL_P[0], SAIL_P[1] + 6 * math.sin(t * 4), 60, rot=8 * math.sin(t * 3))
    sparkles(f, cam, SAIL_P[0], SAIL_P[1], 60, t, n=5, size=36)
    return look(f, "sea")

def s14(t, d):   # MS 3/4 front: the captain hears "paper", his hook goes up; C03
    x = 1700; a = A(t, "C03"); up = ease(clamp((t - 0.3) / 0.4))
    po = P(stand(CAPTAIN), talk(G(t), a), armN=(60 + 100 * up, 40 - 30 * up), head=-8 * up, sq=1 + 0.04 * up, hat_lag=(0, -6 * up, 6 * math.sin(t * 8) * up))
    f, cam = FC("bg-ship-deck", "MS", CAP, x, GS, 1.0, view="q", flip=-1, pose=po)
    r = CAP(f, cam, x, GS, 1.0, view="q", flip=-1, pose=po)
    if t > 0.5: E.draw_fx(f, cam, "!", r["head_scene"][0] - 70, r["head_scene"][1] - 90, 60)
    return look(f, "deck")

def s15(t, d):   # CU profile: Zago whispers in Viko's ear; Z01
    x = 1700; a = A(t, "Z01")
    pz = P(stand(ZAGO), talk(G(t), a * 0.6, idle(t, 0.5)), bend=10, armN=(100, 60))
    f, cam = FC("bg-ship-deck", "CU", None, x, GS, 1.0, subj=HV, view="s", focus=(x + 20, GS - 225), sq=0.55)
    V(f, cam, x + 75, GS, 1.0, view="s", flip=-1, pose=P(stand(VIKO), idle(t, 0.5), head=-6))
    Z(f, cam, x - 50, GS + 25, 1.0, view="s", flip=1, pose=pz)
    return look(f, "deck")

def s16(t, d):   # MS 3/4 back: Viko nods; their hands behind the barrel; V04
    x = 1700; a = A(t, "V04"); nod = math.sin(clamp(t / 0.7) * math.pi * 2)
    f, cam = FC("bg-ship-deck", "MS", None, x + 110, GS, 1.0, subj=HV, view="b", sq=0.5)
    V(f, cam, x, GS, 1.0, view="b", flip=1, pose=P(stand(VIKO), talk(G(t), a), head=10 * nod, armN=(60, 60), hat_lag=(0, 5 * nod, -4 * nod)))
    Z(f, cam, x + 220, GS, 1.0, view="b", flip=1, pose=P(stand(ZAGO), idle(t, 0.6, 1), armN=(60, 60)))
    barrel(f, cam, x + 110, GS + 150, 260)
    return look(f, "deck")

# ================================================================== SEQ 2 — the plank
def s17(t, d):   # WS high: pirates throw a rope and tie Viko up
    f, cam = C("bg-ship-deck", 1700, 1450 + 40 * t, 1300, b=1.0, span=1100, subj=HV * 0.75, view="q")
    u = ease(clamp(t / 1.2))
    V(f, cam, 1700, GS, 0.75, view="q", flip=1, pose=P(stand(VIKO), tied() if u > 0.8 else dict(armN=(60, 60), armF=(-60, 60)), rot=6 * math.sin(t * 9)))
    pen = Pen(f, cam.mat(), 3 * cam.z)
    for k, x in enumerate((1330, 2070)):
        PIR[k](f, cam, x, GS, 0.75, view="q", flip=1 if k == 0 else -1, pose=P(stand(PIRATES[k]), armN=(120 - 60 * u, 20), bend=-8 * u))
        hx = x + (70 if k == 0 else -70)
        ex = lerp(hx, 1700, u)
        pen.line([(X(hx), GS - 120), (X(ex), GS - 130 - 40 * math.sin(u * math.pi))], 5, (60, 130, 190))
    if u > 0.8: ropes(f, cam, 1700, GS, 0.75)
    return look(f, "deck")

def s18(t, d):   # MS 3/4 front: Kalle-pa drags Viko; M02
    po, x = walk_at(t, 1500, 1.0, speed=1.4)
    a = A(t, "M02")
    f, cam = FC("bg-ship-deck", "MS", None, x + 40, GS, 1.0, subj=215, sq=0.5)
    V(f, cam, x - 60 + 8 * math.sin(t * 8), GS, 0.9, view="q", flip=1, pose=P(stand(VIKO), tied(), rot=-14, footN=(40, 0), footF=(10, 0), shoeN=-20), tint=0.97)
    ropes(f, cam, x - 60, GS, 0.9)
    KP(f, cam, x + 130, GS, 1.0, view="q", flip=1, pose=P(po, talk(G(t), a, po), bend=18, armN=(-50, 10), armF=(-45, 10)))
    pen = Pen(f, cam.mat(), 3 * cam.z); pen.line([(X(x + 100), GS - 90), (X(x - 40), GS - 140)], 5, (60, 130, 190))
    return look(f, "deck")

def s19(t, d):   # WS profile: the plank off the side, captain shakes his hook, Viko on the plank; C04
    f, cam = C("bg-calm-sea", 1540 + 20 * t, 1150, 1150, b=1.0, span=1200, subj=335 * 0.8, view="s")
    sea_front(f, cam, 1450, t)
    a = A(t, "C04"); sh_ = 12 * math.sin(t * 9) * a
    plank_set(f, cam, t, bend=6 + sh_ * 0.4)
    step = ease(clamp((t - 1.0) / 0.5))
    V(f, cam, 1700 + 90 * step, 1150, 0.75, view="s", flip=1, pose=P(stand(VIKO), tied(), rot=4 * math.sin(t * 7)))
    ropes(f, cam, 1700 + 90 * step, 1150, 0.75)
    CAP(f, cam, 1220, 1150, 0.8, view="s", flip=1, pose=P(stand(CAPTAIN), talk(G(t), a), armN=(90 + sh_ * 3, 30)))
    for i in range(2): shark(f, cam, 1950 + 150 * math.sin(t + i * 3), 1440, 0.6, 1 - 2 * i, t, fin_only=True)
    return look(f, "sea")

def s20(t, d):   # CU low: Viko's foot on the plank, a wave under it
    x = 1880
    f, cam = FC("bg-calm-sea", "CU", None, x, 1150, 1.0, subj=HV, view="s", focus=(x + 20, 1150 - 10))
    wave = 25 * math.sin(t * 3)
    sea_front(f, cam, 1215 - wave, t, a=0.95, amp=18)
    plank_set(f, cam, t, bend=4)
    V(f, cam, x, 1150, 1.0, view="s", flip=1, pose=P(stand(VIKO), tied(), footN=(30, -6 * abs(math.sin(t * 10))), rot=-3 * math.sin(t * 6)))
    for i in range(3): E.draw_fx(f, cam, "drop", x + 30 + i * 20, 1200 - 60 * ((t * 1.5 + i * 0.3) % 1), 16, alpha=0.8)
    return look(f, "sea")

def s21(t, d):   # MS 3/4 back: Viko turns and pleads; V05
    x = 1850; a = A(t, "V05"); turn = ease(clamp(t / 0.3))
    po = P(stand(VIKO), talk(G(t), a), tied(), bend=-8, head=-6 + 4 * math.sin(t * 8), sq=1 - 0.02 * a)
    f, cam = FC("bg-calm-sea", "MS", V, x, 1150, 1.0, view="b", flip=-1, pose=po)
    sea_front(f, cam, 1440, t)
    plank_set(f, cam, t, bend=6)
    V(f, cam, x, 1150, 1.0, view="b" if turn > 0.5 else "s", flip=-1, pose=po)
    ropes(f, cam, x, 1150, 1.0, -1)
    return look(f, "sea")

def s22(t, d):   # MS high: Zago on top of the mast holding a barrel up
    lift = ease(clamp(t / 0.6)); y = 900
    po = P(stand(ZAGO), armN=(170, -10), armF=(-170, 10), sq=1 - 0.05 * lift + 0.03 * math.sin(t * 9), dy=-4 * lift)
    f, cam = FC("bg-mast-top", "MS", None, POLE + 30, y, 1.0, subj=HV * 1.25, oy=-40)
    Z(f, cam, POLE + 30, y, 1.0, view="q", flip=-1, pose=po)
    barrel(f, cam, POLE + 30, y - 255 - 15 * lift, 140)
    return look(f, "sea")

def s23(t, d):   # WS 3/4 front: the barrel lands, pirates scatter like bowling pins
    f, cam = C("bg-ship-deck", 1700, 1630, 1050, b=1.0, span=1100, subj=HP * 0.7, view="q", sh=shake(t, 10 * clamp(1 - abs(t - 0.4) / 0.3)))
    hit = 0.4
    by = GS - 1400 * (1 - t / hit) ** 2 if t < hit else GS
    rl = max(0, t - hit) * 600
    barrel(f, cam, 1700 + rl, by, 170, roll=rl * 0.5, side=True)
    for i, x in enumerate((1450, 1580, 1720, 1850, 1980)):
        D = PIRATES[i % 3]
        if t < hit + 0.05 * i: PIR[i % 3](f, cam, x, GS, 0.7, view="q", flip=1 if i % 2 else -1, pose=P(stand(D), idle(t, 1, i)))
        else:
            u = t - hit - 0.05 * i; sd = 1 if x > 1700 else -1
            PIR[i % 3](f, cam, x + sd * 500 * u, GS - 500 * u + 900 * u * u, 0.7, view="q", flip=1, pose=dict(rot=sd * 400 * u, armN=(160, 0), armF=(-160, 0), legN=(-40, 20), legF=(40, 20)))
    if hit < t < hit + 0.3: clash(f, cam, 1700, GS - 80, t, hit, 1.2)
    return look(f, "deck")

def s24(t, d):   # CU 3/4 front: the captain, his hat knocked crooked; C05
    x = 1700; a = A(t, "C05")
    p = P(stand(CAPTAIN), talk(G(t), a), sq=1 + 0.03 * a); p["hat_off"] = (14, 18, -22 + 4 * math.sin(t * 7))
    f, cam = FC("bg-ship-deck", "CU", CAP, x, GS, 1.0, view="q", flip=-1, pose=p, oy=-20)
    r = CAP(f, cam, x, GS, 1.0, view="q", flip=-1, pose=p)
    stars(f, cam, r["head_scene"][0], r["head_scene"][1] - 80, 45, t, n=3, size=20)
    return look(f, "deck")

# ================================================================== SEQ 3 — three-way brawl
def s25(t, d):   # WS high: dust cloud; a shoe, a hat and a barrel fly out of it
    f, cam = C("bg-ship-deck", 1700, 1450, 1250, b=1.0, subj=HV * 0.7, view="q")
    dust(f, cam, 1700, GS - 120, 320, t, n=6, alpha=0.95)
    for k, ph in enumerate((0.0, 0.4, 0.8)):
        u = (t - ph) / 0.9
        if 0 <= u <= 1:
            x = 1700 + (k - 1) * 500 * u; y = GS - 250 - 600 * u + 900 * u * u
            if k == 0: barrel(f, cam, x, y, 120, roll=600 * u, side=True)
            elif k == 1: SEA.loose_hat(f, cam, PIRATES[0], X(x), y, 0.8, r=500 * u)
            else: SEA.loose_hat(f, cam, KALLEPA, X(x), y, 0.8, r=-700 * u)
    for i in range(3):
        if 0.3 < (t + i * 0.4) % 1.2 < 0.6: E.draw_fx(f, cam, "spark", 1600 + i * 120, GS - 250 - i * 50, 60)
    V(f, cam, 1650, GS - 60 - 80 * abs(math.sin(t * 7)), 0.7, view="q", pose=dict(rot=30 * math.sin(t * 7), armN=(160, 0), legN=(-40, 30)), held=BLADE_HELD(110, 200))
    dust(f, cam, 1750, GS - 40, 200, t + 1, n=3, alpha=0.9)
    return look(f, "deck")

def s26(t, d):   # MS 3/4 back: Viko cuts the rope with the real blade
    x = 1700; cut = 0.7; u = clamp((t - 0.3) / 0.4)
    f, cam = FC("bg-ship-deck", "MS", None, x + 20, GS, 1.0, subj=HV, view="b")
    if t < cut:
        V(f, cam, x, GS, 1.0, view="b", flip=1, pose=P(stand(VIKO), tied(), bend=8, armN=(-60 + 90 * u, -40)), held=BLADE_HELD(150, 120))
        ropes(f, cam, x, GS, 1.0)
    else:
        u2 = clamp((t - cut) / 0.3)
        V(f, cam, x, GS, 1.0, view="b", flip=1, pose=P(stand(VIKO), armN=(150 * u2, 20), armF=(-120 * u2, 20), sq=1 + 0.05 * math.exp(-(t - cut) * 6)), held=BLADE_HELD(170, 190))
        for k in range(2): put(f, cam, P3 + "wind.png", x - 40 + k * 80, GS - 130 + 200 * (t - cut), 34, rot=40 + k * 80, alpha=1 - u2)
    return look(f, "deck")

def s27(t, d):   # CU 3/4 front: the blade out of its wooden sheath, shining; everybody silent; M03
    x = 1700; raise_ = ease(clamp(t / 0.5))
    po = P(stand(VIKO), idle(t, 0.4), armN=(60 + 100 * raise_, 30))
    f, cam = FC("bg-ship-deck", "CU", V, x, GS, 1.0, view="q", pose=po, k=0.95, ox=40)
    V(f, cam, x, GS, 1.0, view="q", flip=1, pose=po, held=BLADE_HELD(190, 190))
    hx, hy = (cam.mat() @ np.array([X(x + 70), GS - 380, 1]))[:2]
    sparkles(f, cam, x + 70, GS - 380, 30, t, n=3, size=36)
    glow(f, hx, hy, 200 * cam.z, (255, 255, 255), 0.25)
    return look(f, "deck")

def s28(t, d):   # MS profile: the hook and the blade clash, sparks; C06
    a = A(t, "C06"); sw = math.sin(t * 7)
    f, cam = FC("bg-ship-deck", "MS", None, 1720, GS, 1.0, subj=335, view="s", sq=0.5)
    V(f, cam, 1560, GS, 0.95, view="s", flip=1, pose=P(stand(VIKO), armN=(100 + 25 * sw, 10), bend=6 * sw), held=BLADE_HELD(170, 190))
    CAP(f, cam, 1880, GS, 1.0, view="s", flip=-1, pose=P(stand(CAPTAIN), talk(G(t), a), armN=(100 - 25 * sw, 10), bend=-6 * sw))
    for t0 in (0.3, 1.0, 1.7): clash(f, cam, 1720, GS - 230, t, t0, 0.6)
    return look(f, "deck")

def s29(t, d):   # WS low: ten pirates + Viko + Zago in one big brawl ball
    f, cam = C("bg-ship-deck", 1700 + 60 * math.sin(t), 1450, 1150, b=1.0, subj=HV * 0.7, view="q", sh=shake(t, 6))
    cx, cy = 1700 + 80 * math.sin(t * 2), GS - 200
    dust(f, cam, cx, cy + 40, 280, t, n=6, alpha=0.9)
    for i in range(10):
        a = i / 10 * 2 * math.pi + t * 3
        D = PIRATES[i % 3]
        biped(f, cam, D, X(cx + 170 * math.cos(a)), cy + 80 * math.sin(a) + 120, s=0.5, view="q", flip=1 if math.cos(a) > 0 else -1,
              pose=dict(rot=60 * math.sin(a * 2), armN=(150, 10), armF=(-150, 10), legN=(-40, 30), legF=(40, 30)))
    V(f, cam, cx - 50, cy + 100 - 60 * abs(math.sin(t * 6)), 0.7, view="q", pose=dict(rot=30 * math.sin(t * 6), armN=(160, 0), legN=(-40, 30)), held=BLADE_HELD(130, 190))
    Z(f, cam, cx + 70, cy + 120 - 60 * abs(math.cos(t * 6)), 0.7, view="q", flip=-1, pose=dict(rot=-30 * math.sin(t * 6), armN=(160, 0), legF=(40, 30)))
    for i in range(3):
        if (t * 3 + i) % 1 < 0.2: E.draw_fx(f, cam, "spark", cx - 160 + i * 160, cy - 100, 60)
    return look(f, "deck")

def s30(t, d):   # MS OTS: behind the captain, Zago lifts his tricorn
    x = 1700; u = ease(clamp((t - 0.4) / 0.5))
    f, cam = FC("bg-ship-deck", "MS", None, x + 140, GS, 1.0, subj=HV, sq=0.4)
    Z(f, cam, x + 180, GS, 1.0, view="q", flip=-1, pose=P(stand(ZAGO), idle(t, 0.5), armN=(150 * u + 20, 20), bend=-6 * u))
    p = P(stand(CAPTAIN), idle(t)); p["no_hat"] = True
    fg_blur(f, lambda lay: CAP(lay, cam, x - 80, GS + 260, 1.6, view="b", flip=1, pose=p), k=8)
    SEA.loose_hat(f, cam, CAPTAIN, X(lerp(x + 20, x + 140, u)), lerp(GS - 380, GS - 470, u), 1.0, r=-10 * u)
    return look(f, "deck")

def s31(t, d):   # CU 3/4 back: the captain without his hat, the oval head shines; C07
    x = 1700; a = A(t, "C07")
    po = P(stand(CAPTAIN), talk(G(t), a), armN=(160, 60), armF=(-150, 60), head=-6, no_hat=True)
    f, cam = FC("bg-ship-deck", "CU", CAP, x, GS, 1.0, view="b", pose=po, subj=290)
    r = CAP(f, cam, x, GS, 1.0, view="b", flip=1, pose=po)
    sparkles(f, cam, r["head_scene"][0], r["head_scene"][1] - 20, 40, t * 2, n=4, size=26)
    return look(f, "deck")

def s32(t, d):   # WS 3/4 front: Viko and Zago both dash for the mast
    f, cam = C("bg-ship-deck", 1700, 1480, 1150, b=1.0, span=1000, subj=HV * 0.7, view="q")
    po, x = run_at(t, 1350, 0.7, speed=1.5); pz, xz = run_at(t + 0.2, 2050, 0.7, speed=1.5, flip=-1)
    V(f, cam, min(x, 1640), GS, 0.7, view="q", flip=1, pose=po, held=BLADE_HELD(120, 200))
    Z(f, cam, max(xz, 1760), GS, 0.7, view="q", flip=-1, pose=pz)
    CAP(f, cam, 1500, GS + 80, 0.75, view="q", flip=1, pose=P(stand(CAPTAIN), armN=(170, 10), armF=(-170, 10), no_hat=True, rot=4 * math.sin(t * 9)))
    return look(f, "deck")

def s33(t, d):   # MS high: Zago climbs the mast; Z02
    y = 1250 - 140 * t; a = A(t, "Z02"); c = math.sin(t * 7)
    f, cam = FC("bg-mast-top", "MS", None, POLE + 30, y, 1.0, subj=HV * 1.1)
    Z(f, cam, POLE + 45, y, 1.0, view="q", flip=-1, pose=P(talk(G(t), a, {}), armN=(170 + 10 * c, 20), armF=(160 - 10 * c, 30), legN=(-40 + 20 * c, 60), legF=(-30 - 20 * c, 60), rot=-4))
    return look(f, "sea")

def s34(t, d):   # MS profile: Viko climbs the other side; V06
    y = 1300 - 150 * t; a = A(t, "V06"); c = math.sin(t * 8)
    f, cam = FC("bg-mast-top", "MS", None, POLE - 30, y, 1.0, subj=HV * 1.1, view="s")
    V(f, cam, POLE - 55, y, 1.0, view="s", flip=1, pose=P(talk(G(t), a, {}), armN=(160 + 15 * c, 30), armF=(150 - 15 * c, 30), legN=(-40 + 30 * c, 70), legF=(-30 - 30 * c, 70)))
    return look(f, "sea")

# ================================================================== SEQ 4 — the mast and the storm
def s35(t, d):   # WS low: both near the top; black clouds roll in from the horizon
    f, cam = C("bg-mast-top", 1250, 950, 1500, b=0.5, subj=HV * 0.35, view="q")
    c = math.sin(t * 6)
    Z(f, cam, POLE + 25, 1000 - 40 * t, 0.35, view="q", flip=-1, pose=dict(armN=(170 + 10 * c, 20), armF=(160, 30), legN=(-40, 60)))
    V(f, cam, POLE - 25, 1080 - 50 * t, 0.35, view="s", flip=1, pose=dict(armN=(160 - 10 * c, 30), armF=(150, 30), legN=(-40, 60)))
    put(f, cam, PAPER_S, SAIL_P[0], SAIL_P[1], 50)
    k = clamp(t / d)
    for i in range(4): put(f, cam, P2 + "dust-" + "abcd"[i] + ".png", 2100 - 700 * k + i * 260, 1500 - 120 * i, 420, alpha=0.85)
    darken(f, 0.3 * k)
    return look(f, "sea")

def s36(t, d):   # MS 3/4 back: hand over hand up the ropes
    y = 1000 - 90 * t; c = math.sin(t * 7)
    f, cam = FC("bg-mast-top", "MS", None, POLE + 150, y, 1.0, subj=HV * 1.1, view="b", sq=0.5)
    V(f, cam, POLE + 30, y + 30, 1.0, view="b", flip=1, pose=dict(armN=(170 + 15 * c, 10), armF=(170 - 15 * c, 10), legN=(-20 + 25 * c, 50), legF=(-20 - 25 * c, 50)))
    Z(f, cam, POLE + 270, y - 10, 1.0, view="b", flip=-1, pose=dict(armN=(170 - 15 * c, 10), armF=(170 + 15 * c, 10), legN=(-20 - 25 * c, 50), legF=(-20 + 25 * c, 50)))
    darken(f, 0.3)
    return look(f, "storm")

def s37(t, d):   # ECU 3/4 front: Viko's fingers close on the paper
    x, y = SAIL_P; u = ease(clamp(t / 0.7))
    f, cam = FC("bg-mast-top", "ECU", None, x, y, 1.0, subj=HV, focus=(x - 10, y + 10))
    put(f, cam, PAPER_S, x, y + 4 * math.sin(t * 9), 50, rot=6 * math.sin(t * 5))
    pen = Pen(f, cam.mat(), 4 * cam.z)
    hand = (lerp(x - 70, x - 14, u), lerp(y + 40, y + 8, u))
    pen.line([(hand[0] - 60, hand[1] + 40), hand], 4, INK)
    pen.circle(hand, 9, VIKO["hand"])
    for j in range(3):   # fingers close
        fa = math.radians(-60 + j * 30 + 50 * u)
        pen.line([hand, (hand[0] + 12 * math.cos(fa), hand[1] + 12 * math.sin(fa))], 4, INK)
    darken(f, 0.2)
    return look(f, "storm")

def s38(t, d):   # WS high: lightning; the waves rise
    f, cam = C("bg-storm-sea", 1700 + 60 * t, 1000, 1700, b=0.5, subj=HV * 0.3, view="q", sh=shake(t, 6))
    sea_front(f, cam, 1350 - 80 * clamp(t / d), t, col=STORM_COL, a=0.9, amp=40)
    hull(f, cam, X(2100), 1350 - 60 * math.sin(t * 2))
    SEA.mast(f, cam, X(1800), 1290 - 60 * math.sin(t * 2), 700, 1.0, sway=6 * math.sin(t * 2))
    for t0 in (0.5, 1.4):
        if 0 <= t - t0 < 0.15: put(f, cam, P3 + "bolt.png", 1500, 500, 700); flash(f, 0.6 * (1 - (t - t0) / 0.15))
    return look(f, "storm")

def s39(t, d):   # MS 3/4 front: Zago on the mast, his hand reaching for the paper
    x, y = SAIL_P; reach = ease(clamp(t / 0.9))
    f, cam = FC("bg-mast-top", "MS", None, x + 120, y + 230, 1.0, subj=HV * 1.1, sh=shake(t, 4))
    Z(f, cam, x + 160, y + 230, 1.0, view="q", flip=-1, pose=P(idle(t), armN=(90 + 50 * reach, 10), armF=(170, 20), legN=(-30, 40), rot=-6 * reach, hat_lag=(0, 0, 8 * math.sin(t * 7))))
    put(f, cam, PAPER_S, x + 40, y + 4 * math.sin(t * 9), 50)
    darken(f, 0.25)
    return look(f, "storm")

def s40(t, d):   # CU low: both hands on the same paper, tugging
    x, y = SAIL_P; tug = 16 * math.sin(t * 6)
    f, cam = FC("bg-mast-top", "CU", None, x, y, 1.0, subj=HV, focus=(x, y + 20), sh=shake(t, 5), sq=0.6)
    V(f, cam, x - 120 + tug, y + 230, 1.0, view="q", flip=1, pose=dict(armN=(125, 10), bend=-10), tint=0.95)
    Z(f, cam, x + 130 + tug, y + 220, 1.0, view="q", flip=-1, pose=dict(armN=(125, 10), bend=-10), tint=0.95)
    put(f, cam, PAPER_S, x + tug, y + 10, 50, sx=1 + 0.15 * abs(math.sin(t * 6)))
    darken(f, 0.2)
    return look(f, "storm")

def s41(t, d):   # WS profile: lightning hits the mast; it snaps in the middle; V07
    f, cam = C("bg-storm-sea", 1700, 1050, 1600, b=0.5, subj=HV * 0.35, view="s", sh=shake(t, 12 * clamp(1 - abs(t - 0.5) / 0.4)))
    hit = 0.5; u = clamp((t - hit) / 1.4)
    sea_front(f, cam, 1350, t, col=STORM_COL, amp=40)
    hull(f, cam, X(2200), 1330 + 20 * math.sin(t * 2))
    SEA.mast(f, cam, X(1800), 1270, 800, 1.0, broken=1 if t > hit else 0, fall=-70 * u * u)
    top = (1800 + 400 * u * u, 1270 - 720 + 300 * u * u)
    V(f, cam, top[0] - 30, top[1], 0.35, view="s", flip=1, pose=dict(armN=(170, 0), armF=(160, 0), legN=(-30 + 30 * math.sin(t * 9), 40), rot=40 * u))
    Z(f, cam, top[0] + 30, top[1] + 20, 0.35, view="s", flip=-1, pose=dict(armN=(170, 0), armF=(160, 0), legF=(30, 40), rot=-40 * u))
    if 0 <= t - hit < 0.2: put(f, cam, P3 + "bolt.png", 1780, 250, 600); flash(f, 0.7 * (1 - (t - hit) / 0.2))
    if t > hit and t - hit < 0.4: E.draw_fx(f, cam, "spark", 1800, 1270 - 440, 120)
    return look(f, "storm")

def s42(t, d):   # MS 3/4 back: they fall with the mast; Z03
    a = A(t, "Z03"); y = 900 + 200 * t
    f, cam = FC("bg-storm-sea", "MS", None, 1700, y + 300, 1.0, subj=HV * 1.15, view="b", sh=shake(t, 6), sq=0.5)
    SEA.mast(f, cam, X(1700), y + 420, 380, 1.0, sway=-50 + 5 * math.sin(t * 5))
    V(f, cam, 1580, y + 260, 1.0, view="b", flip=1, pose=dict(armN=(160, 10), armF=(150, 10), legN=(-40, 50), legF=(30, 40), rot=-30 + 10 * math.sin(t * 8), hat_lag=(0, -10, 10)))
    Z(f, cam, 1830, y + 230, 1.0, view="b", flip=-1, pose=P(talk(G(t), a, {}), armN=(170, 0), armF=(-150, 0), legN=(-30, 40), rot=20 + 10 * math.sin(t * 7)))
    for i in range(6): put(f, cam, P3 + "wind.png", 1500 + i * 90, y + 600 - ((t * 900 + i * 150) % 900), 50, rot=90, alpha=0.5)
    return look(f, "storm")

def s43(t, d):   # MS high: Viko holds the paper up high; V08
    a = A(t, "V08"); y = 1150 + 60 * t
    f, cam = FC("bg-storm-sea", "MS", None, 1700, y, 1.0, subj=HV * 1.15, sh=shake(t, 5), oy=-40)
    V(f, cam, 1700, y, 1.0, view="q", flip=1, pose=P(talk(G(t), a, {}), armN=(150, 25), armF=(-140, 20), legN=(-30, 40), legF=(30, 40), rot=6 * math.sin(t * 6)), held=PAPER_HELD(55))
    return look(f, "storm")

def s44(t, d):   # WS 3/4 front: both hit the sea; the water jumps up
    f, cam = C("bg-storm-sea", 1700, 1150, 1400, b=0.5, span=1000, subj=HV * 0.5, view="q")
    hit = 0.6; u = clamp((t - hit) / 0.8)
    for k, (fn, x) in enumerate(((V, 1580), (Z, 1820))):
        if t < hit:
            y = lerp(500, 1350, (t / hit) ** 2)
            fn(f, cam, x, y, 0.5, view="q", flip=1 - 2 * k, pose=dict(armN=(170, 0), armF=(-170, 0), legN=(-20, 20), rot=180 * t / hit))
    sea_front(f, cam, 1350, t, col=STORM_COL, amp=40)
    if t >= hit:
        for x in (1580, 1820): put(f, cam, P3 + "splash.png", x, 1300 - 120 * math.sin(u * math.pi), 300 * (0.5 + u), alpha=1 - u * 0.8)
    return look(f, "storm")

# ================================================================== SEQ 5 — the sea and the shark
def s45(t, d):   # WS high: a broken plank on the water, Viko on it; calmer now
    f, cam = C("bg-calm-sea", 1700, 1300 + 20 * t, 1350 - 40 * t, b=0.5, subj=HV * 0.55, view="q")
    bob = 10 * math.sin(t * 2)
    put(f, cam, P3 + "raft.png", 1700, WL + 20 + bob, 200, rot=4 * math.sin(t * 1.5))
    V(f, cam, 1700, WL - 20 + bob, 0.55, view="q", flip=1, pose=P(crouch(VIKO, 0.8), idle(t), armN=(40, 60)), held=PAPER_HELD(26))
    sea_front(f, cam, WL + 40, t, a=0.6, amp=10)
    return look(f, "sea")

def s46(t, d):   # CU low: the shark's fin glides under the plank
    f, cam = FC("bg-calm-sea", "CU", None, 1700, WL, 1.0, subj=HS, view="s", focus=(1720, WL - 40))
    shark(f, cam, 1660 + 50 * t, WL + 30, 0.8, 1, t, fin_only=True)
    sea_front(f, cam, WL + 30, t, a=0.92, amp=8)
    put(f, cam, P3 + "raft.png", 1600 + 10 * math.sin(t), WL - 25 + 4 * math.sin(t * 2), 70)
    return look(f, "sea")

def s47(t, d):   # MS 3/4 front: the Hungry Shark raises its head; card; S01
    a = A(t, "S01"); rise = ease(clamp(t / 0.6))
    f, cam = FC("bg-calm-sea", "MS", None, 1720, WL + 20, 1.0, subj=HS * 1.2)
    shark(f, cam, 1760, WL + 140 - 170 * rise, 1.0, -1, t, mouth=0.15 + 0.55 * a, pitch=-28 * rise, view="q", wag=0.5)
    sea_front(f, cam, WL + 20, t, a=0.92, amp=12)
    for i in range(3): E.draw_fx(f, cam, "drop", 1660 + i * 40, WL - 40 - 120 * ((t + i * 0.3) % 1), 22, alpha=0.7)
    name_card(f, ["کوسه‌ی گرسنه"], t)
    return look(f, "sea")

def s48(t, d):   # MS 3/4 back: Viko grabs his blue hat with both hands; V09
    a = A(t, "V09"); bob = 8 * math.sin(t * 2)
    p = P(stand(VIKO), talk(G(t), a), armN=(165, 60), armF=(-165, -60), sq=1 - 0.04 * a); p["hat_off"] = (0, 8, 0)
    f, cam = FC("bg-calm-sea", "MS", V, 1700, WL, 1.0, view="b", pose=p)
    put(f, cam, P3 + "raft.png", 1700, WL + 40 + bob, 300)
    V(f, cam, 1700, WL + bob, 1.0, view="b", flip=1, pose=p)
    shark(f, cam, 1800, WL + 30, 0.8, -1, t, fin_only=True)
    sea_front(f, cam, WL + 40, t, a=0.7)
    return look(f, "sea")

def s49(t, d):   # WS profile: Zago far off on a barrel, his black hat soaked
    f, cam = C("bg-calm-sea", 1900 + 30 * t, 1250, 1250, b=0.5, span=900, subj=HV * 0.5, view="s")
    bob = 12 * math.sin(t * 2.3)
    barrel(f, cam, 2100, WL + 40 + bob, 160, roll=8 * math.sin(t * 2), side=True)
    Z(f, cam, 2100, WL - 40 + bob, 0.5, view="s", flip=-1, pose=P(crouch(ZAGO, 0.9), armN=(20, 40), hat_lag=(0, 6, -12), bend=12))
    for i in range(2): E.draw_fx(f, cam, "drop", 2080 + i * 40, WL - 180 + 80 * ((t * 1.3 + i * 0.5) % 1), 20)
    shark(f, cam, 1650 + 100 * t, WL + 30, 0.7, 1, t, fin_only=True)
    sea_front(f, cam, WL + 40, t, a=0.7)
    return look(f, "sea")

def s50(t, d):   # MS OTS: over Viko's shoulder, the shark turns toward Zago
    turn = clamp(t / 1.2)
    f, cam = FC("bg-calm-sea", "MS", None, 1880, WL + 30, 1.0, subj=HS * 1.1, sq=0.45)
    shark(f, cam, 1900 + 80 * turn, WL + 40, 0.9, -1 if turn < 0.5 else 1, t, pitch=-6, view="q" if 0.3 < turn < 0.7 else "s", wag=1.4)
    sea_front(f, cam, WL + 20, t, a=0.9)
    fg_blur(f, lambda lay: V(lay, cam, 1640, WL + 270, 1.4, view="b", flip=1, pose=P(stand(VIKO), armN=(160, 60), armF=(-160, -60))), k=9)
    return look(f, "sea")

def s51(t, d):   # ECU 3/4 front: the jaw swallows the black hat; Z04
    gulp = 0.6
    m = clamp(t / 0.3) if t < gulp else max(0, 1 - (t - gulp) / 0.12)
    sx, sy = 1700, WL
    f, cam = FC("bg-calm-sea", "ECU", None, sx, sy, 1.0, subj=HS, focus=(sx + 125, sy - 80))
    shark(f, cam, sx, sy, 1.0, 1, t, mouth=m, pitch=-30, view="q", squash=0.6 * (t > gulp) * math.exp(-(t - gulp) * 4))
    if t < gulp + 0.05:
        u = clamp(t / gulp)
        SEA.loose_hat(f, cam, ZAGO, X(lerp(1880, 1830, u)), lerp(sy - 170, sy - 105, u), 0.45, r=-30 + 40 * u)
    sea_front(f, cam, sy + 10, t)
    return look(f, "sea")

def s52(t, d):   # CU 3/4 front: the shark burps; S02
    a = A(t, "S02"); burp = math.exp(-max(0, t - 0.1) * 5) * (t > 0.1)
    f, cam = FC("bg-calm-sea", "CU", None, 1700, WL, 1.0, subj=HS, focus=(1620, WL - 60))
    shark(f, cam, 1760, WL + 10, 1.0, -1, t, mouth=0.25 + 0.6 * max(a, burp), pitch=-20, view="q", squash=0.4 * burp, wag=0.3)
    if t > 0.1:
        for i in range(4):
            u = clamp((t - 0.1 - i * 0.05) / 0.8)
            put(f, cam, P2 + "dust-" + "abcd"[i] + ".png", 1610 - 80 * u, WL - 110 - 60 * u + i * 12, 30 + 50 * u, alpha=(1 - u) * 0.8)
    sea_front(f, cam, WL + 40, t)
    return look(f, "sea")

def s53(t, d):   # MS low: Zago without his hat, the bare oval head; Z05
    a = A(t, "Z05"); bob = 10 * math.sin(t * 2.3)
    po = P(crouch(ZAGO, 0.6), talk(G(t), a, idle(t, 0.3)), head=8, bend=14, armN=(150, 70), no_hat=True)
    f, cam = FC("bg-calm-sea", "MS", None, 2000, WL + 40, 1.0, subj=HV * 1.0)
    barrel(f, cam, 2000, WL + 70 + bob, 220, side=True)
    r = Z(f, cam, 2000, WL + 10 + bob, 1.0, view="q", flip=-1, pose=po)
    sparkles(f, cam, r["head_scene"][0], r["head_scene"][1] - 20, 40, t, n=3, size=20)
    sea_front(f, cam, WL + 50, t, a=0.8)
    return look(f, "sea")

def s54(t, d):   # WS high: Viko drifts away; a dark island on the horizon; V10
    f, cam = C("bg-calm-sea", 1800, 1200, 1300, b=0.5, subj=HV * 0.4, view="q")
    a = A(t, "V10"); bob = 8 * math.sin(t * 2)
    pen = Pen(f, cam.mat(), 3 * cam.z)
    pen.poly([(X(1950), 1005), (X(2030), 965), (X(2120), 945), (X(2200), 970), (X(2280), 1005)], (60, 50, 50))
    put(f, cam, P3 + "raft.png", 1650 + 30 * t, WL + 30 + bob, 170)
    V(f, cam, 1650 + 30 * t, WL - 10 + bob, 0.4, view="q", flip=1, pose=P(stand(VIKO), talk(G(t), a), armN=(110 + 40 * a, 0)), held=PAPER_HELD(20))
    sea_front(f, cam, WL + 50, t, a=0.5, amp=8)
    tint(f, (120, 80, 120), 0.12 * clamp(t / d))
    return look(f, "sea")

# ================================================================== SEQ 6 — night on the island
def night_set(f, cam, t, lit=1.0):
    campfire(f, cam, FIRE[0], FIRE[1], 130, t, lit)
    if lit > 0.02: fire_light(f, cam, FIRE[0], FIRE[1] - 60, 520, t, lit)

def s55(t, d):   # WS profile: night beach, moon; Viko and his plank wash up
    f, cam = C(NIGHT, 1900, 1150, 1300, b=0.5, subj=HV * 0.35, view="s")
    u = ease(clamp(t / 2.0))
    put(f, cam, P3 + "raft.png", lerp(2900, 2350, u), GN + 10, 110, rot=4 * math.sin(t * 2))
    if u < 1: V(f, cam, lerp(2900, 2350, u), GN - 10, 0.35, view="s", flip=-1, pose=dict(rot=-80, legN=(4, 0), armN=(150, 10)))
    else:
        g = ease(clamp((t - 2.0) / 0.6))
        V(f, cam, 2350, GN, 0.35, view="s", flip=-1, pose=P(crouch(VIKO, 1 - g), idle(t)))
    campfire(f, cam, FIRE[0], FIRE[1], 130, t, 0.0)
    return look(f, "night")

def s56(t, d):   # MS 3/4 front: a small fire; Viko hugs himself; V11
    a = A(t, "V11"); shv = 3 * math.sin(t * 40)
    po = P(stand(VIKO), talk(G(t), a * 0.6, idle(t, 0.5)), armN=(70, 120), armF=(60, 130), bend=10, sq=0.97, rot=shv * 0.3)
    f, cam = FC(NIGHT, "MS", V, 1820, GN + 20, 1.0, view="q", flip=-1, pose=po, ox=-60)
    night_set(f, cam, t, ease(clamp(t / 0.6)))
    V(f, cam, 1820 + shv, GN + 20, 1.0, view="q", flip=-1, pose=po)
    return look(f, "night")

def s57(t, d):   # CU 3/4 back: Viko opens the paper; the first circle is almost full; V12
    a = A(t, "V12"); op = ease(clamp(t / 0.5))
    po = P(stand(VIKO), talk(G(t), a * 0.5, idle(t, 0.4)), armN=(70, 50), armF=(-60, 120), head=8)
    f, cam = FC(NIGHT, "CU", V, 1820, GN + 20, 1.0, view="b", flip=-1, pose=po, ox=-40, k=1.1)
    fire_light(f, cam, FIRE[0], FIRE[1] - 60, 520, t)
    r = V(f, cam, 1820, GN + 20, 1.0, view="b", flip=-1, pose=po)
    hx, hy = r["head_scene"]
    map_open(f, cam, hx - 45, hy + 40, 40 + 25 * op, r=-6, ink=0.85)
    return look(f, "night")

def s58(t, d):   # MS OTS: through the palms, wet Zago comes closer
    po, x = walk_at(t, 1300, 1.0, speed=0.7)
    f, cam = FC(NIGHT, "MS", None, x + 20, GN, 1.0, subj=275)
    fire_light(f, cam, FIRE[0], FIRE[1] - 60, 520, t)
    Z(f, cam, x, GN, 1.0, view="q", flip=1, pose=P(po, bend=10, no_hat=True, head=8))
    drops(f, cam, x, GN - 230, t, n=2, size=12)
    fg_blur(f, lambda lay: [put(lay, cam, P3 + "leaf-big.png", x - 150 + 20 * math.sin(t), GN - 100, 420, rot=-20 + 3 * math.sin(t * 2)),
                            put(lay, cam, P3 + "plant.png", x + 190, GN - 40, 420, rot=10)], k=9)
    return look(f, "night")

def s59(t, d):   # WS 3/4 front: the two on opposite sides of the fire
    f, cam = C(NIGHT, FIRE[0], 1180 + 20 * t, 950, b=1.0, span=900, subj=HV * 0.6, view="q")
    night_set(f, cam, t)
    V(f, cam, FIRE[0] + 260, GN + 10, 0.6, view="q", flip=-1, pose=P(crouch(VIKO, 0.7), idle(t), armN=(70, 120), armF=(60, 130)))
    Z(f, cam, FIRE[0] - 260, GN + 10, 0.6, view="q", flip=1, pose=P(stand(ZAGO), idle(t, 0.5, 1), no_hat=True))
    return look(f, "night")

def s60(t, d):   # MS profile: Zago slowly sits down; Z06
    a = A(t, "Z06"); sit = ease(clamp(t / 1.0))
    f, cam = FC(NIGHT, "MS", None, 1480, GN, 1.0, subj=275, view="s", sq=0.5)
    fire_light(f, cam, FIRE[0], FIRE[1] - 60, 520, t)
    campfire(f, cam, FIRE[0] - 60, FIRE[1], 130, t)
    Z(f, cam, 1420, GN, 1.0, view="s", flip=1, pose=P(crouch(ZAGO, sit), talk(G(t), a * 0.5, {}), no_hat=True, bend=8 * sit))
    return look(f, "night")

def s61(t, d):   # CU low: Viko stares into the fire; V13
    a = A(t, "V13")
    po = P(crouch(VIKO, 0.5), talk(G(t), a * 0.4, idle(t, 0.3)), armN=(70, 120), armF=(60, 130), head=6)
    f, cam = FC(NIGHT, "CU", V, 1880, GN + 30, 1.0, view="q", flip=-1, pose=po)
    fire_light(f, cam, FIRE[0], FIRE[1] - 60, 600, t, 1.2)
    V(f, cam, 1880, GN + 30, 1.0, view="q", flip=-1, pose=po)
    return look(f, "night")

def s62(t, d):   # MS 3/4 front: Zago warms his hands; Z07
    a = A(t, "Z07"); rub = math.sin(t * 9)
    po = P(crouch(ZAGO, 0.7), talk(G(t), a * 0.4, {}), armN=(80 + 8 * rub, 60), armF=(70 - 8 * rub, 70), no_hat=True)
    f, cam = FC(NIGHT, "MS", None, 1480, GN + 10, 1.0, subj=275, ox=60, sq=0.6)
    night_set(f, cam, t)
    Z(f, cam, 1440, GN + 10, 1.0, view="q", flip=1, pose=po)
    return look(f, "night")

def s63(t, d):   # WS high: a big wave washes the beach; the fire dies; darkness
    f, cam = C(NIGHT, FIRE[0], 1150, 1150, b=0.5, subj=HV * 0.4, view="q")
    hit = 0.8; lit = 1 - clamp((t - hit) / 0.15)
    campfire(f, cam, FIRE[0], FIRE[1], 130, t, lit)
    if lit > 0: fire_light(f, cam, FIRE[0], FIRE[1] - 60, 520, t, lit)
    V(f, cam, FIRE[0] + 240, GN + 10, 0.4, view="q", flip=-1, pose=P(crouch(VIKO, 0.7), idle(t)))
    Z(f, cam, FIRE[0] - 240, GN + 10, 0.4, view="q", flip=1, pose=P(crouch(ZAGO, 0.7), no_hat=True))
    wx = lerp(3000, 600, clamp((t - 0.2) / 1.1))
    sea_front(f, cam, GN - 60, t, col=(150, 90, 40), a=0.85 * clamp((t - 0.2) / 0.3) * (1 - clamp((t - 1.4) / 0.5)), amp=40, x0=wx, x1=4000)
    darken(f, 0.85 * clamp((t - hit) / 0.4))
    return look(f, "night")

def s64(t, d):   # ECU 3/4 front: breaths in the dark; a match flares; Z08
    a = A(t, "Z08")
    po = P(crouch(ZAGO, 0.6), talk(G(t), a * 0.4, {}), no_hat=True)
    r = Z(_DUMMY, Cam(0, 0, 1, (0, 0)), 1420, GN, 1.0, view="q", flip=1, pose=po)
    hx, hy = r["head_scene"]
    f, cam = FC(NIGHT, "ECU", None, 1420, GN, 1.0, subj=275, focus=(hx + 15, hy + 10))
    Z(f, cam, 1420, GN, 1.0, view="q", flip=1, pose=po)
    darken(f, 0.9)
    m = 0.55
    if t > m:
        p = cam.mat() @ np.array([X(hx + 45), hy + 40, 1])
        glow(f, p[0], p[1], 260 * cam.z * (1 + 0.1 * math.sin(t * 20)), (60, 170, 255), 0.7 * clamp((t - m) / 0.1))
        put(f, cam, P3 + "flame.png", hx + 40, hy + 46, 26 * (1 + 0.1 * math.sin(t * 25)), anc=(0.5, 1.0))
    return look(f, "night")

def s65(t, d):   # MS 3/4 back: Zago's place and the paper are gone; footprints to the jungle; V14
    a = A(t, "V14"); turn = math.sin(t * 5) * clamp(t / 0.4)
    po = P(stand(VIKO), talk(G(t), a), head=20 * turn, armN=(60, 60), sq=1 + 0.03 * a)
    f, cam = FC(NIGHT, "MS", V, 1640, GN + 30, 1.0, view="b", flip=-1, pose=po, ox=-80)
    campfire(f, cam, FIRE[0] + 60, FIRE[1], 130, t, 0.0)
    pen = Pen(f, cam.mat(), 2 * cam.z)
    for i in range(7): pen.poly(SEA.ellipse_pts(X(1520 - i * 70), GN + 30 - i * 8 + (i % 2) * 12, 26, 12, 12), (90, 150, 190), ink=False)
    V(f, cam, 1640, GN + 30, 1.0, view="b", flip=-1, pose=po)
    tint(f, (90, 50, 30), 0.15)
    return look(f, "night")

# ================================================================== SEQ 7 — the jungle and the monkeys
def s66(t, d):   # WS low: bright green jungle, lianas, huge leaves; Viko walks in; V15
    po, x = walk_at(t, 1550, 0.55, speed=1.0)
    f, cam = C("bg-jungle-deep", 1650 + 30 * t, 1400, 1150, b=0.5, subj=HV * 0.55, view="q")
    a = A(t, "V15")
    for i, lx in enumerate((1450, 1850, 2000)): SEA.liana(f, cam, X(lx), 800, 650, t + i, 8 * math.sin(t * 1.2 + i), s=1.1)
    V(f, cam, x, GJ - 60, 0.55, view="q", flip=1, pose=P(po, talk(G(t), a, po), head=10))
    put(f, cam, P3 + "leaf-big.png", 2050, GJ - 80, 420, rot=15 + 3 * math.sin(t * 2))
    return look(f, "jungle")

def s67(t, d):   # MS high: Zago in a leaf hat on a branch, the paper in his hand; Z09
    a = A(t, "Z09")
    f, cam = FC("bg-jungle-canopy", "MS", None, 1650, BR + 10, 1.0, subj=285)
    ZL(f, cam, 1650, BR + 10, 1.0, view="q", flip=-1, pose=P(stand(ZAGO), talk(G(t), a), armN=(95, 40)), held=PAPER_HELD(40))
    return look(f, "jungle")

def s68(t, d):   # MS 3/4 front: Viko grabs a liana and jumps; V16
    a = A(t, "V16"); jump = 0.6
    sw = -8 + 8 * ease(clamp((t - jump) / 1.2))
    f, cam = FC("bg-jungle-deep", "MS", None, 1640, GJ - (160 * ease(clamp((t - jump) / 0.6))), 1.0, subj=HV * 1.15)
    end = SEA.liana(f, cam, X(1640), GJ - 900, 560 if t > jump else 540, t, sw if t > jump else -2, s=1.3)
    if t < jump:
        V(f, cam, 1610, GJ, 1.0, view="q", flip=1, pose=P(crouch(VIKO, clamp(t / jump)), armN=(170, -10), armF=(160, 0)))
    else:
        q = _cur.get("sq"); ex = end[0] if not q else q[0] + (end[0] - q[0]) / q[1]   # V() squeezes again
        V(f, cam, ex - 10, end[1] + 290, 1.0, view="q", flip=1, pose=P(talk(G(t), a, {}), armN=(152, 12), armF=(-160, -10), legN=(-40, 40), legF=(40, 30), hat_lag=(0, -8, 10 * math.sin(t * 8))))
    return look(f, "jungle")

def s69(t, d):   # WS profile: on the liana Viko slams into a tree trunk
    f, cam = C("bg-jungle-deep", 1700, 1300, 1150, b=0.5, subj=HV * 0.5, view="s", sh=shake(t, 12 * clamp(1 - abs(t - 0.7) / 0.25)))
    hit = 0.7; u = clamp(t / hit)
    sw = -50 + 95 * ease(u)
    pen = Pen(f, cam.mat(), 3.5 * cam.z)
    tx = X(2000)
    pen.poly([(tx, 300), (tx + 90, 300), (tx + 100, GJ), (tx - 10, GJ)], hexc("#6B4024"))
    end = SEA.liana(f, cam, X(1650), 500, 700, t, sw if t < hit else 45, s=1.0)
    if t < hit:
        V(f, cam, end[0] + 10, end[1] + 160, 0.5, view="s", flip=1, pose=dict(armN=(178, 0), armF=(172, 0), legN=(-30, 30)))
    else:
        sl = min(1, (t - hit) * 1.4)
        V(f, cam, tx - 30, end[1] + 160 + 400 * sl * sl, 0.5, view="s", flip=1, pose=dict(sq=0.75 + 0.25 * sl, armN=(170, 0), armF=(170, 0), rot=-5))
        stars(f, cam, tx - 40, end[1] + 10 + 400 * sl * sl, 40, t, n=3, size=20)
    return look(f, "jungle")

MPOS = [(1480, 0.9, 1), (1600, 1.0, -1), (1860, 0.95, -1), (1980, 0.9, 1), (1730, 1.05, 1)]
def s70(t, d):   # MS 3/4 back: monkeys pour in from every side; card; K01
    a = A(t, "K01")
    f, cam = FC("bg-jungle-deep", "MS", None, 1730, GJ, 1.0, subj=HM * 1.05, view="b", sq=0.6, k=1.25)
    for i, (x, s, fl) in enumerate(MPOS):
        hop = abs(math.sin(t * 7 + i)) * 30 * (0.5 + a)
        monkey(f, cam, x + 30 * math.sin(t * 2 + i), GJ - hop, s, fl, t + i, view="b" if i % 2 else "q",
               pose=dict(armN=(150 + 30 * math.sin(t * 9 + i), 20), armF=(-140, 30), legN=(30, 40) if hop > 10 else (6, 20), tail=0.6 + 0.3 * math.sin(t * 3 + i)))
    name_card(f, ["میمون‌ها"], t)
    return look(f, "jungle")

HMB = 195
def s71(t, d):   # CU 3/4 front: the monkey boss wears Viko's stolen blue hat; card; K02
    a = A(t, "K02")
    f, cam = FC("bg-jungle-deep", "CU", None, 1700, GJ, 1.0, subj=HMB, focus=(1700, GJ - 150))
    monkey(f, cam, 1700, GJ, 1.0, -1, t, boss=True, hat=(VIKO, (0, -4 * a, 6 * math.sin(t * 9) * a)), view="q",
           pose=dict(armN=(120 + 50 * a, 40), armF=(-30, 30), head=6 * math.sin(t * 7) * a, tail=0.8, sq=1 + 0.03 * a))
    name_card(f, ["رئیس میمون‌ها"], t)
    return look(f, "jungle")

def s72(t, d):   # MS OTS: Viko reaches out his hand; V17
    a = A(t, "V17"); r = ease(clamp(t / 0.4))
    po = P(stand(VIKO), talk(G(t), a), armN=(60 + 40 * r, 0), bend=-6 * r, no_hat=True)
    f, cam = FC("bg-jungle-deep", "MS", V, 1640, GJ, 1.0, view="q", pose=po, ox=80, sq=0.45)
    V(f, cam, 1640, GJ, 1.0, view="q", flip=1, pose=po)
    fg_blur(f, lambda lay: monkey(lay, cam, 1980, GJ + 130, 1.8, -1, t, boss=True, hat=(VIKO, (0, 0, 0)), view="b", pose=dict(tail=0.7)), k=9)
    return look(f, "jungle")

def s73(t, d):   # CU profile: the boss waves a banana; K03
    a = A(t, "K03"); w_ = math.sin(t * 8)
    f, cam = FC("bg-jungle-deep", "CU", None, 1700, GJ, 1.0, subj=HMB, view="s", focus=(1680, GJ - 140))
    monkey(f, cam, 1700, GJ, 1.0, -1, t, boss=True, hat=(VIKO, (0, 0, 4 * w_)), view="s", pose=dict(armN=(150 + 15 * w_, 10), tail=0.9, head=5 * w_))
    SEA.banana(f, cam, X(1700 - 30 - 8 * w_), GJ - 150 - 8 * w_, 40, r=-30 + 25 * w_)
    return look(f, "jungle")

def s74(t, d):   # WS high: monkeys everywhere, a dust cloud
    f, cam = C("bg-jungle-deep", 1700, 1400, 1150, b=0.5, subj=HV * 0.5, view="q", sh=shake(t, 5))
    dust(f, cam, 1700, GJ - 100, 240, t, n=6, alpha=0.9)
    for i in range(8):
        a_ = i / 8 * 2 * math.pi + t * 2.5
        monkey(f, cam, 1700 + 330 * math.cos(a_), GJ - 80 - 150 * abs(math.sin(a_ * 2 + t * 4)), 0.6, 1 if math.sin(a_) > 0 else -1, t + i,
               pose=dict(armN=(160, 10), armF=(-160, 10), legN=(40, 40), tail=0.8))
    V(f, cam, 1650, GJ - 60, 0.5, view="q", flip=1, pose=dict(rot=20 * math.sin(t * 6), armN=(160, 0), armF=(-160, 0), no_hat=True))
    Z(f, cam, 1780, GJ - 50, 0.5, view="q", flip=-1, pose=dict(rot=-20 * math.sin(t * 6), armN=(160, 0), no_hat=True), held=PAPER_HELD(24))
    return look(f, "jungle")

def s75(t, d):   # MS low: the monkeys' liana wraps around Zago; Z10
    a = A(t, "Z10"); w_ = ease(clamp(t / 0.8))
    f, cam = FC("bg-jungle-deep", "MS", None, 1720, GJ, 1.0, subj=275, ox=50, sq=0.5)
    Z(f, cam, 1720, GJ, 1.0, view="q", flip=-1, pose=P(stand(ZAGO), talk(G(t), a), armN=(30, 10), armF=(-30, 10), rot=6 * math.sin(t * 10) * w_, no_hat=True), held=PAPER_HELD(40))
    SEA.wrap_vine(f, cam, X(1720), GJ, 110, 260 * w_, t, turns=max(1, int(3 * w_ + 0.5)), s=1.1)
    monkey(f, cam, 1960, GJ - 20, 0.9, -1, t, pose=dict(armN=(80, 10), armF=(60, 20), tail=0.7))
    return look(f, "jungle")

def s76(t, d):   # MS 3/4 front: the paper slips out of Zago's hand
    drop = 0.4; u = max(0, t - drop)
    f, cam = FC("bg-jungle-deep", "MS", None, 1720, GJ, 1.0, subj=275)
    Z(f, cam, 1720, GJ, 1.0, view="q", flip=-1, pose=P(stand(ZAGO), armN=(30 + 40 * clamp(u * 3), 10), armF=(-30, 10), rot=4 * math.sin(t * 10), no_hat=True),
      held=PAPER_HELD(40) if t < drop else None)
    SEA.wrap_vine(f, cam, X(1720), GJ, 110, 260, t, turns=3, s=1.1)
    if t >= drop: put(f, cam, PAPER_S, 1680 - 40 * u, GJ - 120 + 400 * u * u, 40, rot=300 * u)
    return look(f, "jungle")

def s77(t, d):   # WS 3/4 back: Viko leaps and catches the paper in mid air; V18
    a = A(t, "V18"); u = clamp(t / 1.0)
    f, cam = C("bg-jungle-deep", 1700, 1450, 1100, b=0.5, span=900, subj=HV * 0.55, view="b")
    y = GJ - 450 * math.sin(u * math.pi)
    caught = u > 0.5
    V(f, cam, lerp(1500, 1900, u), y, 0.55, view="b", flip=1, pose=P(talk(G(t), a, {}), armN=(175, 0), armF=(-160, 20), legN=(-40, 40), legF=(30, 30), no_hat=True),
      held=PAPER_HELD(24) if caught else None)
    if not caught: put(f, cam, PAPER_S, 1700, lerp(GJ - 560, GJ - 450, u), 26, rot=400 * t)
    for i in range(4): monkey(f, cam, 1400 + i * 200, GJ - 40, 0.5, 1 if i % 2 else -1, t + i, pose=dict(armN=(170, 0), armF=(-170, 0), tail=0.8))
    return look(f, "jungle")

# ================================================================== SEQ 8 — the crossroads and the end
def s78(t, d):   # WS low: the crossroads with 20 wooden signs
    po, x = walk_at(t, 1620, 0.42, speed=0.9)
    f, cam = C("bg-crossroads-20", 1700, 1150 - 30 * t, 1600 - 60 * t, b=0.5, subj=HV * 0.42, view="q")
    V(f, cam, x, GX + 60, 0.42, view="q", flip=1, pose=P(po, no_hat=True), held=PAPER_HELD(18))
    return look(f, "cross")

def s79(t, d):   # MS 3/4 front: Viko among the signs, paper in hand
    look_ = math.sin(t * 2.5)
    po = P(stand(VIKO), idle(t), head=10 * look_, armN=(60, 60), no_hat=True)
    f, cam = FC("bg-crossroads-20", "MS", V, 1720, GX + 40, 1.0, view="q", pose=po, ox=-40 * t)
    V(f, cam, 1720, GX + 40, 1.0, view="q", flip=1 if look_ > 0 else -1, pose=po, held=PAPER_HELD(40))
    return look(f, "cross")

def s80(t, d):   # CU 3/4 back: ink fills the first circle; Viko's own picture appears on the paper; V19
    a = A(t, "V19")
    po = P(stand(VIKO), talk(G(t), a * 0.4, idle(t, 0.3)), armN=(70, 60), armF=(-70, 60), head=10, no_hat=True)
    f, cam = FC("bg-crossroads-20", "CU", V, 1780, GX + 40, 1.0, view="b", flip=-1, pose=po, ox=-50, k=1.1)
    r = V(f, cam, 1780, GX + 40, 1.0, view="b", flip=-1, pose=po)
    hx, hy = r["head_scene"]
    map_open(f, cam, hx - 60, hy + 55, 62, r=-4, ink=clamp(t / 1.0), me=clamp((t - 1.0) / 0.4), t=t)
    if t > 1.0: sparkles(f, cam, hx - 60 + 30, hy + 30, 20, t, n=3, size=16)
    return look(f, "cross")

def s81(t, d):   # WS high: Zago, hatless, on a far hill, empty hands; Z11
    f, cam = C("bg-crossroads-20", 1950, 1250, 1300, b=0.5, span=900, subj=HV * 0.45, view="q")
    a = A(t, "Z11")
    Z(f, cam, 2300, 1180, 0.3, view="q", flip=-1, pose=P(stand(ZAGO), talk(G(t), a), armN=(60, 30), armF=(-60, 30), no_hat=True))
    V(f, cam, 1700, GX + 60, 0.45, view="b", flip=1, pose=P(stand(VIKO), idle(t), no_hat=True), held=PAPER_HELD(18))
    return look(f, "cross")

def s82(t, d):   # MS profile: Viko's hat drops back from a branch; he catches it and puts it on
    catch, on = 0.6, 1.2
    p = P(stand(VIKO), idle(t))
    if t < catch:
        p["no_hat"] = True; p["armN"] = (160, 0); p["armF"] = (-60, 30)
    elif t < on:
        u = (t - catch) / (on - catch); p["hat_off"] = (10, -60 * (1 - u), 0); p["armN"] = (170, -20); p["armF"] = (-170, 20)
    else:
        u = clamp((t - on) / 0.3); p["sq"] = 1 - 0.05 * math.sin(u * math.pi); p["hat_lag"] = (0, 6 * math.sin(u * 9) * (1 - u), 0)
    f, cam = FC("bg-crossroads-20", "MS", V, 1700, GX + 40, 1.0, view="s", pose=p, oy=-20)
    if t < catch: SEA.loose_hat(f, cam, VIKO, X(1720), lerp(GX - 700, GX - 380, (t / catch) ** 2), 1.0, r=40 * math.sin(t * 9))
    V(f, cam, 1700, GX + 40, 1.0, view="s", flip=1, pose=p)
    return look(f, "cross")

def s83(t, d):   # CU 3/4 front: facing the camera; V20
    a = A(t, "V20")
    po = P(stand(VIKO), talk(G(t), a))
    f, cam = FC("bg-crossroads-20", "CU", V, 1700, GX + 40, 1.0, view="q", pose=P(stand(VIKO), idle(t)), k=1.05 - 0.03 * t / d)
    V(f, cam, 1700, GX + 40, 1.0, view="q", flip=1, pose=po)
    return look(f, "cross")

def s84(t, d):   # MS 3/4 front: a snowflake on his nose; sneeze; card «قسمت ۲ / آدم‌برفی»; V21
    a = A(t, "V21"); sn = LS["V21"] - _cur["t0"]
    k = math.exp(-max(0, t - sn) * 6) * (t > sn)
    po = P(stand(VIKO), talk(G(t), a), bend=-10 * (t < sn) + 22 * k, head=-12 * (t < sn) + 15 * k, sq=1 + 0.06 * (t < sn) - 0.1 * k, hat_lag=(0, -20 * k, 10 * k))
    f, cam = FC("bg-snow-road", "MS", V, 1650, GW, 1.0, view="q", pose=P(stand(VIKO)))
    r = V(f, cam, 1650, GW, 1.0, view="q", flip=1, pose=po, held=PAPER_HELD(36))
    for i in range(10):
        u = (t * 0.3 + i * 0.1) % 1
        put(f, cam, P3 + "snowflake.png", 1500 + i * 30 + 20 * math.sin(t + i), GW - 400 + 420 * u, 14, rot=t * 50)
    hx, hy = r["head_scene"]
    if t < sn: put(f, cam, P3 + "snowflake.png", hx + 22, lerp(hy - 200, hy + 6, clamp(t / sn)), 16)
    if t > sn + 0.3:
        c = E.card_sprite(["قسمت ۲", "آدم‌برفی"], w=620, size=96, rot=-4); al = clamp((t - sn - 0.3) / 0.25)
        blit(f, c, M3(W / 2, CARD_Y + (60 if YT else 110), 0, (0.5 if YT else 0.62) * (0.85 + 0.15 * al)) @ M3(-c.shape[1] / 2, -c.shape[0] / 2), al)
    return look(f, "snow")

def s85(t, d):   # MS 3/4 back: Viko sets off down the white road
    po, x = walk(t, 0.9)
    f, cam = FC("bg-snow-road", "MS", None, 1650, GW - 8 * t, 1.0, subj=HV, view="b")
    V(f, cam, 1650 + 15 * math.sin(t), GW - 8 * t, 1.0, view="b", flip=1, pose=po, held=PAPER_HELD(36))
    for i in range(8):
        u = (t * 0.3 + i * 0.13) % 1
        put(f, cam, P3 + "snowflake.png", 1520 + i * 35, GW - 400 + 420 * u, 14, rot=t * 50)
    return look(f, "snow")

def s86(t, d):   # MS 3/4 front: Viko to the camera; V22
    a = A(t, "V22"); pt = ease(clamp((t - 1.2) / 0.3))
    po = P(stand(VIKO), talk(G(t), a), armN=(140 * pt + 30, -20 * pt))
    f, cam = FC("bg-snow-road", "MS", V, 1680, GW, 1.0, view="q", pose=P(stand(VIKO)))
    V(f, cam, 1680, GW, 1.0, view="q", flip=1, pose=po, held=PAPER_HELD(36) if pt < 0.5 else None)
    return look(f, "snow")

def s87(t, d):   # WS high: the pencil draws the road ahead of Viko; behind him the pink eraser silently wipes the crossroads
    f, cam = C("bg-crossroads-20", 1700, 1250, 1500, b=0.5, subj=HV * 0.3, view="b")
    po, _ = walk(t, 0.6)
    yv = GX + 120 - 70 * t
    road = clamp(t / 2.6)
    pen = Pen(f, cam.mat(), 4 * cam.z)
    y1 = lerp(yv - 20, 900, road)
    pen.poly([(1660, yv + 20), (1740, yv + 20), (1712, y1), (1688, y1)], (245, 245, 250))
    V(f, cam, 1700, yv, 0.3, view="b", flip=1, pose=po)
    pencil(f, cam, 1712, y1 - 6, 70, r=-70)
    ey = lerp(1900, yv + 140, clamp((t - 0.2) / 2.8))
    ex = 1700 + 260 * math.sin(t * 5)
    band = int((cam.mat() @ np.array([0, ey, 1]))[1])
    paper_col = np.array([226, 240, 248], np.uint8)
    if band < H:
        f[max(0, band):] = (f[max(0, band):] * 0.08 + paper_col * 0.92).astype(np.uint8)
        for i in range(10):
            u = (t * 1.7 + i * 0.1) % 1
            E.draw_fx(f, cam, "dash", ex + 200 * math.sin(i * 1.7), ey + 30 + 160 * u, 16, rot=90, alpha=0.3 * (1 - u))
    SEA.eraser(f, cam, ex, ey, 260, r=8 * math.sin(t * 5))
    return look(f, "cross")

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
            a0, a1 = LS[lid] - 0.05, LS[lid] + vdur(lid) + 0.3
            if a0 <= T <= a1:
                al = min(clamp((T - a0) / 0.12), clamp((a1 - T) / 0.12))
                sp = sub_sprite(lid)
                blit(f, sp, M3(W / 2 - sp.shape[1] / 2, SUB_Y - sp.shape[0] / 2), al)
    return f

def shot_table():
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
    if "--sheet" in args:
        out = args[args.index("--sheet") + 1]; tw = 270 if not YT else 384; th = int(tw * H / W); cols = 10 if not YT else 7
        only = args[args.index("--only") + 1].split(",") if "--only" in args else None
        tiles = []
        for name, t0, d in SHOTS:
            if only and name not in only: continue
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
    N = int(round(TOTAL * FPS)); step = 150; tmp = f"/tmp/v3/chunks-{FMT}"; os.makedirs(tmp, exist_ok=True)
    work = [(i, min(N, i + step), f"{tmp}/c{i:06d}.mp4") for i in range(0, N, step)]
    with Pool(jobs) as pool:
        parts = []
        for j, pth in enumerate(pool.imap(render_chunk, work)):
            parts.append(pth); print("chunk", j + 1, "/", len(work), flush=True)
    with open(f"{tmp}/list.txt", "w") as fh:
        for pth in parts: fh.write(f"file '{pth}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt", "-c", "copy", out], check=True)
    print("done", out, round(TOTAL, 2))
