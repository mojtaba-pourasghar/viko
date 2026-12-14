#!/usr/bin/env python3
"""Episode 1, part 3 «دریا، شب و چهارراه» v2 (rebuild after the user rejected v1: unclear goal, jumps, non-cinematic camera).

Follows docs/19-episode-01-part-03-scenario.md v2 (59 shots + 1 card; size, angle and camera move per shot) and bible
rules 15-26: jointed rig3 characters, the goal said in the first 30 s (Z01/V04) and repeated (V09, V12, V16, V20), one
geography with screen direction left->right and the green island with its tall tree always on the right of the horizon,
no blur, medium shots show the whole figure, close-ups only on a head or a story prop, dialogue as two-shots/OTS.
Reel first (rule 26); VIKO_FMT=yt renders 1920x1080 with its own horizontal framing.
Usage: python3 tools/reel03v2.py out_silent.mp4 [--stills t1,t2,.. outdir] [--shots] [--csv path] [--sheet path] [--jobs N]
Needs TIMING=/tmp/v5/timing.json (tools/voice/build_reel03v2.py)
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
TIM = json.load(open(os.environ.get("TIMING", "/tmp/v5/timing.json")))
VD, ENV = TIM["dur"], TIM["env"]
P3 = "rig3/p3/"


# ------------------------------------------------------------------ speakers / subtitles (no diacritics)
SPK = {"viko": ("ویکو", (60, 141, 224)), "zago": ("زاگو", (170, 40, 120)), "cap": ("ناخدا قلاب", (40, 40, 170)),
       "kp": ("کله‌پا", (80, 140, 60)), "shark": ("کوسه‌ی گرسنه", (150, 110, 70)),
       "boss": ("رئیس میمون‌ها", (40, 100, 170)), "monk": ("میمون‌ها", (40, 110, 160))}
LINES = {
    "V01": ("viko", ["چطوری شد که... من این‌جام؟!"]), "C01": ("cap", ["تخته رو بدید بالا!"]),
    "V02": ("viko", ["آخ! کی گفته فرود باید نرم باشه؟!"]),
    "M01": ("kp", ["ناخدا قلاب!", "دو نفر از آسمون افتادن روی عرشه!"]),
    "C02": ("cap", ["من ناخدا قلابم، ترس هفت دریا!", "هر کی روی کشتی من بیفته، نوکر منه!"]),
    "V03": ("viko", ["اون کاغذ بالای دکله! اون مال منه!"]),
    "Z01": ("zago", ["ویکو، گوش کن. دایره‌ی اول نقشه، همون جزیره‌ی جلوئه.", "جزیره‌ی چهارراه.", "هر کی اول برسه، راه هر بیست دنیا مال اونه."]),
    "V04": ("viko", ["بیست دنیا... پس اولین دنیا اون‌جاست!", "باید برسم!"]),
    "C03": ("cap", ["نقشه‌ی گنج! جزیره‌ی چهارراه!", "کله‌پا، بگیرینشون!"]),
    "C04": ("cap", ["تخته‌ی من دروغ نمی‌گه.", "یه قدم دیگه."]),
    "V05": ("viko", ["صبر کنید! جزیره‌ی چهارراه رو فقط من بلدم!", "بدون من به هیچی نمی‌رسید!"]),
    "Z02": ("zago", ["وقتی همه دعوا می‌کنن،", "کاغذ مال کسیه که بالاتره."]),
    "C05": ("cap", ["کی بشکه انداخت؟!"]), "M03": ("kp", ["ناخدا! شمشیرش چوبی نیست!"]),
    "C07": ("cap", ["کلاه من!", "بدون کلاهم سرما می‌خورم!"]),
    "V06": ("viko", ["من زودتر می‌رسم!"]), "Z03": ("zago", ["بدو بالا، قهرمان."]),
    "V07": ("viko", ["دکل داره می‌شکنه!"]), "V08": ("viko", ["ول نمی‌کنم!"]),
    "V09": ("viko", ["جزیره‌ی چهارراه! دیگه نزدیکه!"]),
    "S01": ("shark", ["سلام. من کوسه‌ی گرسنه‌ام. فقط کلاه می‌خورم.", "آدم‌ها استخون زیاد دارن."]),
    "V10": ("viko", ["کلاه؟ کلاه من نه!", "این مال پدربزرگمه!"]), "Z05": ("zago", ["کلاه من!!! نه نه نه!"]),
    "S02": ("shark", ["...ترش بود. سیاه بود. ولی خوب بود."]), "Z06": ("zago", ["کلاه من... بیست ساله داشتمش."]),
    "V11": ("viko", ["ساحل! رسیدیم!"]), "V12": ("viko", ["سرد... ولی رسیدیم.", "جزیره‌ی چهارراه."]),
    "V13": ("viko", ["دایره‌ی اول تقریباً کامل شده.", "پدربزرگ، رسیدم."]), "Z07": ("zago", ["چرا دنبال این کاغذی؟"]),
    "V14": ("viko", ["پدربزرگم نرفت. من می‌رم."]), "Z08": ("zago", ["من رفتم. هیچی نبود."]),
    "Z09": ("zago", ["ساعت از دوازده گذشته.", "الان فرداست."]), "V15": ("viko", ["کجا رفت؟! کاغذ!"]),
    "V16": ("viko", ["ردپاش به جنگل می‌ره.", "چهارراه باید وسط همین جنگل باشه."]),
    "Z10": ("zago", ["از این طرف، قهرمان!"]), "V17": ("viko", ["وایسا!"]),
    "K01": ("monk", ["قاضی‌های جنگل!", "همه‌ی کلاه‌ها مال ماست!"]),
    "K02": ("boss", ["من رئیس میمون‌هام. کلاه آبی؟", "عالیه! ده تا موز!"]),
    "Z11": ("zago", ["این چیه دور من؟! لیانا؟!"]), "V19": ("viko", ["گرفتمش!"]),
    "V20": ("viko", ["چهارراه... بیست تابلو.", "بیست راه. بیست دنیا!"]), "V21": ("viko", ["این... خودمم؟"]),
    "Z12": ("zago", ["باشه. این دور مال تو."]),
    "V22": ("viko", ["بیست دنیا. بیست تکه. من همه‌شون رو پیدا می‌کنم.", "و وقتی پیدا کردم، می‌فهمم گنج چیه."]),
    "V23": ("viko", ["آچی! اولین راه... برفه؟"]), "V24": ("viko", ["برای دیدن قسمت بعدی،", "فالو کنید!"]),
}
LAYERS = {}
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


# ------------------------------------------------------------------ shot table (docs/19 v2): (fn, size, angle, camera move, scenario s, lines)
TABLE = [
    # SEQ 0 hook
    ("s01", "CU", "low", "static", 2, []), ("s02", "WS", "high", "crane down", 3, [("V01", 0.6)]),
    ("s03", "MS", "OTS", "static", 3, [("C01", 0.3)]), ("s04", "BLACK", "-", "-", 2, []),
    # SEQ 1 pirate ship, the goal
    ("s05", "WS", "high", "pan L>R", 4, []), ("s06", "MS", "low", "static", 3, [("V02", 0.9)]),
    ("s07", "MS", "3/4F", "travel", 3, [("M01", 0.3)]), ("s08", "WS", "profile", "pan", 4, [("C02", 0.4)]),
    ("s09", "MS", "OTS", "static", 3, [("V03", 0.3)]), ("s10", "WS", "low", "tilt up", 3, []),
    ("s11", "MS", "3/4F", "static", 4, [("Z01", 0.3)]), ("s12", "CU", "3/4B", "slow zoom", 3, [("V04", 0.2)]),
    ("s13", "MS", "3/4F", "static", 3, [("C03", 0.3)]),
    # SEQ 2 plank
    ("s14", "WS", "profile", "pan", 3, [("C04", 0.4)]), ("s15", "CU", "3/4F", "static", 3, [("V05", 0.2)]),
    ("s16", "MS", "high", "static", 3, [("Z02", 0.3)]), ("s17", "WS", "3/4F", "static", 3, [("C05", 1.0)]),
    # SEQ 3 brawl
    ("s18", "WS", "high", "shake", 3, []), ("s19", "MS", "3/4B", "static", 3, []),
    ("s20", "CU", "3/4F", "static", 3, [("M03", 0.9)]), ("s21", "MS", "OTS", "static", 3, []),
    ("s22", "CU", "3/4B", "static", 3, [("C07", 0.2)]), ("s23", "WS", "3/4F", "travel", 3, [("V06", 0.4)]),
    # SEQ 4 storm between the ship and the island
    ("s24", "WS", "low", "tilt up", 4, [("Z03", 1.2)]), ("s25", "CU", "profile", "static", 3, [("V08", 1.2)]),
    ("s26", "WS", "high", "shake", 4, [("V07", 0.5)]), ("s27", "WS", "low", "static", 3, []),
    # SEQ 5 broken plank, shark, the island close
    ("s28", "WS", "high", "pan to island", 4, [("V09", 1.2)]), ("s29", "MS", "3/4F", "static", 4, [("S01", 0.5)]),
    ("s30", "MS", "3/4B", "static", 3, [("V10", 0.2)]), ("s31", "CU", "3/4F", "static", 2, [("Z05", 0.3)]),
    ("s32", "MS", "3/4F", "static", 3, [("S02", 0.4)]), ("s33", "MS", "low", "static", 3, [("Z06", 0.3)]),
    ("s34", "WS", "3/4B", "dolly in", 3, [("V11", 1.2)]),
    # SEQ 6 night beach
    ("s35", "WS", "profile", "static", 4, []), ("s36", "MS", "3/4F", "static", 3, [("V12", 0.3)]),
    ("s37", "CU", "3/4B", "static", 3, [("V13", 0.2)]), ("s38", "WS", "3/4F", "static", 3, [("Z07", 0.6)]),
    ("s39", "MS", "profile", "static", 3, [("V14", 0.3)]), ("s40", "CU", "3/4F", "static", 3, [("Z08", 0.3)]),
    ("s41", "WS", "high", "static", 3, []), ("s42", "ECU", "3/4F", "static", 3, [("Z09", 1.0)]),
    ("s43", "MS", "3/4B", "static", 3, [("V15", 0.3)]),
    # SEQ 7 jungle, monkeys
    ("s44", "WS", "low", "travel", 4, [("V16", 0.6)]), ("s45", "MS", "high", "static", 3, [("Z10", 0.3)]),
    ("s46", "MS", "3/4F", "pan", 3, [("V17", 0.2)]), ("s47", "WS", "profile", "static", 3, [("K01", 0.4)]),
    ("s48", "CU", "3/4F", "static", 3, [("K02", 0.2)]), ("s49", "WS", "high", "shake", 3, []),
    ("s50", "MS", "low", "static", 3, [("Z11", 0.4)]), ("s51", "WS", "3/4F", "static", 3, [("V19", 1.0)]),
    # SEQ 8 crossroads, the end
    ("s52", "WS", "low", "tilt down", 4, [("V20", 1.0)]), ("s53", "MS", "3/4F", "static", 3, []),
    ("s54", "CU", "3/4B", "static", 3, [("V21", 1.6)]), ("s55", "WS", "high", "static", 3, [("Z12", 0.4)]),
    ("s56", "MS", "profile", "static", 3, []), ("s57", "CU", "3/4F", "static", 4, [("V22", 0.3)]),
    ("s58", "MS", "3/4F", "static", 3, [("V23", 1.0)]), ("s59", "CU", "3/4F", "static", 3, [("V24", 0.3)]),
    ("s60", "WS", "high", "crane up", 4, []),
]
TAIL, GAP, OVER = 0.25, 0.2, float(os.environ.get("OVER", "0.45"))
SHOTS, LS, META = [], {}, {}
_t = 0.0; _vc = 0.0
def vdur(lid): return VD[lid]
for name, size, ang, mov, mind, lines in TABLE:
    end = 0.0
    for lid, off in lines:
        st = max(_t + (off or 0.1), _vc + GAP)
        LS[lid] = st; _vc = st + vdur(lid)
        end = max(end, st - _t + min(vdur(lid), OVER * vdur(lid) + 0.5) + TAIL)
    d = max(mind * float(os.environ.get("MSCALE", "0.75")), end)
    if name == TABLE[-1][0]: d = max(d, _vc - _t + 1.0)
    SHOTS.append((name, _t, d)); META[name] = (size, ang, mov, [l for l, _ in lines]); _t += d
TOTAL = _t

def amp(T, ids):
    a = 0.0
    for i in ids:
        if i in LS:
            k = int((T - LS[i]) * 30)
            if 0 <= k < len(ENV[i]): a = max(a, ENV[i][k])
    return a

_cur = {"t0": 0.0, "name": "", "rec": None}
def G(t): return _cur["t0"] + t
def A(t, *ids): return amp(G(t), ids)

# ------------------------------------------------------------------ camera
HV, HC, HP, HK, HS, HM = 300, 290, 262, 205, 190, 150
def C(bg, cx, cy, vis, b=0.0, span=None, subj=None, view="q", sh=(0, 0), dx=None):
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
        vis = subj * 1.25 * k; cx, cy = x, y - 0.55 * subj   # whole figure, room above the head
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
    if b is None: b = 0.0     # rule 23/25: no blur without a reason
    f, cam = C(bg, cx, cy, vis, b, subj=subj, view=view, sh=sh)
    if sq and not YT: _cur["sq"] = (cx, sq)
    return f, cam

HMB = 195

# ================================================================== the green island (rule 21/22: always on the horizon, to the RIGHT)
HZ = {"bg-calm-sea": 993, "bg-ship-deck": 1180, "bg-storm-sea": 1150, "bg-mast-top": 1700}
def island(f, cam, x, y, w, t=0.0, dim=0.0):
    """green island with one tall palm; (x, y) = middle of its waterline (scene px), w = width (scene px)"""
    pen = Pen(f, cam.mat(), max(1.2, 0.012 * w * cam.z))
    g1, g2, sand = (70, 160, 80), (50, 120, 60), (150, 215, 240)
    if dim: g1, g2, sand = [tuple(int(c * (1 - dim) + 90 * dim) for c in cc) for cc in (g1, g2, sand)]
    pen.poly([(x - w * 0.5, y), (x - w * 0.42, y - w * 0.05), (x + w * 0.42, y - w * 0.05), (x + w * 0.5, y)], sand)
    hill = [(x - w * 0.42 + w * 0.84 * u, y - w * 0.04 - w * 0.2 * math.sin(math.pi * u) ** 0.8) for u in np.linspace(0, 1, 18)]
    pen.poly(hill, g1)
    hill2 = [(x - w * 0.05 + w * 0.4 * u, y - w * 0.05 - w * 0.12 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 12)]
    pen.poly(hill2, g2, ink=False)
    bx, by = x - w * 0.08, y - w * 0.2
    sw = 0.03 * w * math.sin(t * 1.3)
    tr = [(bx + w * 0.02 * math.sin(u * 2.2) + sw * u * u, by - w * 0.62 * u) for u in np.linspace(0, 1, 10)]
    pen.line(tr, 0.035 * w, (40, 85, 140))
    top = tr[-1]
    for i, a in enumerate((-160, -120, -70, -20, 20, 60)):
        a = math.radians(a + 6 * math.sin(t * 1.7 + i))
        L = w * (0.26 if i % 2 else 0.3)
        tip = (top[0] + L * math.cos(a), top[1] + L * math.sin(a) * 0.55 + L * 0.18)
        mid = ((top[0] + tip[0]) / 2, (top[1] + tip[1]) / 2 - L * 0.12)
        n = (-(tip[1] - top[1]) * 0.12, (tip[0] - top[0]) * 0.12)
        pen.poly([top, (mid[0] + n[0], mid[1] + n[1]), tip, (mid[0] - n[0], mid[1] - n[1])], (60, 180, 90) if not dim else (80, 120, 90))

def isle(f, cam, bg, k=0.2, x=None, t=0.0, dim=0.0, fx=None):
    """island on this background's horizon. x=None: kept at the same place of the frame (right side), far away."""
    y = HZ[bg]
    Mi = np.linalg.inv(cam.mat())
    if x is None:
        sx = (fx or (0.8 if YT else 0.74)) * W
        x = (Mi @ np.array([sx, 0, 1]))[0]
    w = k * W / cam.z * (0.75 if YT else 1.0)
    island(f, cam, x, y + w * 0.02, w, t, dim)

def binoculars(f, cam, x, y, s=1.0, flip=-1):
    pen = Pen(f, cam.mat(), 3 * cam.z)
    for k in (-1, 1):
        cx_, cy_ = X(x) + flip * 4, y + k * 13 * s
        pen.poly([(cx_, cy_ - 10 * s), (cx_ + flip * 34 * s, cy_ - 12 * s), (cx_ + flip * 34 * s, cy_ + 12 * s), (cx_, cy_ + 10 * s)], (40, 40, 50))
        pen.circle((cx_ + flip * 34 * s, cy_), 11 * s, (200, 180, 120))

def plank_set(f, cam, t, bend=0.0, tip=1950):
    hull(f, cam, X(1300), 1150)
    return SEA.plank(f, cam, X(1290), 1150, X(tip) - X(1290), 1.0, bend)

def night_set(f, cam, t, lit=1.0):
    campfire(f, cam, FIRE[0], FIRE[1], 130, t, lit)
    if lit > 0.02: fire_light(f, cam, FIRE[0], FIRE[1] - 60, 520, t, lit)

def card_black(lines, t):
    f = flat((20, 18, 26)); a = clamp(t / 0.2)
    E.draw_card(f, lines, W / 2, H / 2 - (0 if YT else 200), scale=(0.62 if YT else 0.8) * (0.85 + 0.15 * ease(a)), alpha=a, size=100, rot=-3)
    _cur["rec"] = (0, "-"); return f

# ================================================================== SEQ 0 — HOOK (on the plank above the sharks)
def s01(t, d):   # CU low: Viko's shoe trembles at the tip of the plank; water and a shark fin below
    x = 1880; tr = 3 * math.sin(t * 40)
    f, cam = C("bg-calm-sea", x + 20, 1190, 420, subj=640, view="s")      # CU on the story prop: shoe + plank tip + water
    isle(f, cam, "bg-calm-sea", t=t)
    shark(f, cam, x - 120 + 90 * t, 1250, 0.6, 1, t, fin_only=True)
    sea_front(f, cam, 1250, t, amp=8)
    plank_set(f, cam, t, bend=6 + 3 * math.sin(t * 30))
    V(f, cam, x - 30, 1150, 1.0, view="s", flip=1, pose=P(stand(VIKO), tied(), footN=(30, 0), shoeN=-8 + tr, dy=tr * 0.3))
    return look(f, "sea")

def s02(t, d):   # WS high, crane down: the long plank off the ship, Viko tied, sharks circling, pirates on the rail; V01
    u = ease(clamp(t / d))
    f, cam = C("bg-calm-sea", 1580, lerp(1000, 1180, u), lerp(1500, 1250, u), span=1300, subj=HV * 0.8, view="q")
    isle(f, cam, "bg-calm-sea", t=t)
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

def s03(t, d):   # MS OTS: from behind the captain, his hook shakes the plank; C01
    a = A(t, "C01"); rattle = 10 * math.sin(t * 25) * (0.3 + a)
    f, cam = FC("bg-calm-sea", "MS", None, 1800, 1150, 1.0, subj=HV, ox=-40, sq=0.45)
    isle(f, cam, "bg-calm-sea", t=t)
    sea_front(f, cam, 1440, t)
    plank_set(f, cam, t, bend=rattle)
    V(f, cam, 1880, 1150 + rattle, 1.0, view="q", flip=-1, pose=P(stand(VIKO), idle(t, 1.5), tied(), rot=rattle * 0.4))
    ropes(f, cam, 1880, 1150 + rattle, 1.0, -1)
    CAP(f, cam, 1560, 1150 + 260, 1.55, view="b", flip=1, pose=P(stand(CAPTAIN), talk(G(t), a), armN=(70 + rattle, 30)))
    return look(f, "sea")

def s04(t, d): return card_black(["چند دقیقه قبل"], t)

# ================================================================== SEQ 1 — the pirate ship; the goal is said out loud
def s05(t, d):   # WS high, pan left->right: the ship sails right toward the green island; two dots drop onto the deck
    u = ease(clamp(t / d))
    f, cam = C("bg-calm-sea", lerp(1300, 2100, u), 900, 1500, subj=HV * 0.3, view="f")
    island(f, cam, 2250, HZ["bg-calm-sea"] + 4, 460, t)
    sx = 1400 + 160 * t
    put(f, cam, P3 + "ship-far.png", sx, 1330, 520, anc=(0.5, 0.8))
    sea_front(f, cam, 1400, t, a=0.5, amp=8)
    for k, x0 in enumerate((sx - 50, sx + 40)):
        v = clamp((t - 0.6 - 0.15 * k) / 2.4)
        if 0 < v < 1:
            y = lerp(200, 1180, v ** 1.6)
            put(f, cam, P3 + "star.png", x0, y, 30, rot=t * 400)
            for i in range(3): E.draw_fx(f, cam, "dash", x0, y - 50 - i * 26, 22, rot=90, alpha=0.5)
    return look(f, "sea")

def s06(t, d):   # MS low: both land on barrels (squash), the barrels roll; V02
    land = 0.45
    f, cam = FC("bg-ship-deck", "MS", None, 1790, GS, 1.0, subj=HV, sq=0.5, sh=shake(t, 14 * clamp(1 - (t - land) / 0.4) * (t > land)))
    isle(f, cam, "bg-ship-deck", t=t)
    for k, x in enumerate((1640, 1960)):
        rl = max(0, t - land) * (120 if k == 0 else -110)
        barrel(f, cam, x - rl, GS, 180, roll=rl * 0.6, side=True)
    a = A(t, "V02")
    for k, (fn, x) in enumerate(((V, 1640), (Z, 1960))):
        if t < land:
            y = GS - 180 - 900 * (1 - t / land) ** 2
            fn(f, cam, x, y, 1.0, view="f", pose=dict(armN=(160, 0), armF=(-160, 0), legN=(-20, 20), legF=(20, 20), hat_lag=(0, -12, 0)))
        else:
            u = t - land; sq = 1 - 0.18 * math.exp(-u * 8) * math.cos(u * 18)
            po = P(stand(VIKO if k == 0 else ZAGO), sq=sq, rot=12 * math.sin(u * 7) * math.exp(-u * 2), armN=(100, 40), armF=(-100, 40))
            if k == 0: po = P(po, talk(G(t), a, po))
            fn(f, cam, x + (30 if k == 0 else -30) * min(1, u * 3), GS, 1.0, view="q", flip=1 if k == 0 else -1, pose=po)
    return look(f, "deck")

def s07(t, d):   # MS 3/4 front, travelling: Kalle-pa runs to the captain; card; M01
    po, x = run_at(t, 1450, 1.0, speed=1.5, stride=50, lean=14)
    a = A(t, "M01")
    po = P(po, talk(G(t), a, po), armN=(150 + 20 * math.sin(t * 12), 20))
    f, cam = FC("bg-ship-deck", "MS", None, x + 20, GS, 1.0, subj=HGT.get(KP, 215) if HGT else 215)
    isle(f, cam, "bg-ship-deck", t=t)
    KP(f, cam, x, GS, 1.0, view="q", flip=1, pose=po)
    if t % 0.3 < 0.15: dust(f, cam, x - 50, GS - 10, 40, t, n=1, alpha=0.6)
    name_card(f, ["کله‌پا"], t)
    return look(f, "deck")

def s08(t, d):   # WS profile, pan: Captain Hook struts out onto the deck; card; C02
    po, x = walk_at(t, 1350, 0.8, speed=0.8)
    f, cam = C("bg-ship-deck", x + (60 if YT else 120), GS - 170, 335 * 0.8 * 2.5, span=1300 if YT else None, subj=335 * 0.8, view="s")
    isle(f, cam, "bg-ship-deck", t=t)
    a = A(t, "C02")
    CAP(f, cam, x, GS, 0.8, view="s", flip=1, pose=P(po, talk(G(t), a, po), bend=-6, armN=(40 + 70 * a, 50), sq=1 + 0.03 * a))
    KP(f, cam, x - 210, GS, 0.8, view="s", flip=1, pose=P(walk(t + 0.3, 1.0)[0], armN=(140, 30)))
    V(f, cam, 2150, GS, 0.75, view="q", flip=-1, pose=P(stand(VIKO), idle(t)))
    Z(f, cam, 2320, GS, 0.75, view="q", flip=-1, pose=P(stand(ZAGO), idle(t, 1, 1)))
    name_card(f, ["ناخدا قلاب"], t)
    return look(f, "deck")

def s09(t, d):   # MS OTS: over Zago's shoulder, Viko looks/points up at the top of the mast; V03
    x = 1680; a = A(t, "V03"); pt = ease(clamp((t - 0.2) / 0.3))
    po = P(stand(VIKO), talk(G(t), a), armN=(150 * pt + 10, 10), head=-12 * pt)
    f, cam = FC("bg-ship-deck", "MS", V, x, GS, 1.0, view="q", pose=po, ox=40, sq=0.5)
    isle(f, cam, "bg-ship-deck", t=t)
    V(f, cam, x, GS, 1.0, view="q", flip=1, pose=po)
    Z(f, cam, x + 300, GS + 240, 1.55, view="b", flip=-1, pose=P(stand(ZAGO), idle(t, 0.5)))
    return look(f, "deck")

def s10(t, d):   # WS low, tilt up: the paper stuck on the sail; behind it, far right, the green island with its tall tree
    u = ease(clamp(t / d))
    f, cam = C("bg-mast-top", 1150, lerp(1300, 1000, u), 1700, subj=HV * 0.25, view="f")
    pen = Pen(f, cam.mat(), 3 * cam.z)
    pen.poly([(-200, HZ["bg-mast-top"]), (4000, HZ["bg-mast-top"]), (4000, 2100), (-200, 2100)], (192, 139, 70))
    isle(f, cam, "bg-mast-top", k=0.3, t=t)
    put(f, cam, PAPER_S, SAIL_P[0], SAIL_P[1] + 6 * math.sin(t * 4), 70, rot=8 * math.sin(t * 3))
    sparkles(f, cam, SAIL_P[0], SAIL_P[1], 70, t, n=5, size=36)
    return look(f, "sea")

def s11(t, d):   # MS 3/4 front: Zago at Viko's ear, the island behind them; Z01 (the goal)
    x = 1700; a = A(t, "Z01")
    f, cam = FC("bg-ship-deck", "MS", None, x + 60, GS, 1.0, subj=HV, sq=0.55)
    isle(f, cam, "bg-ship-deck", k=0.24, t=t, fx=0.72 if not YT else 0.82)
    V(f, cam, x - 40, GS, 1.0, view="q", flip=1, pose=P(stand(VIKO), idle(t, 0.5), head=-4))
    Z(f, cam, x + 160, GS, 1.0, view="q", flip=-1, pose=P(stand(ZAGO), talk(G(t), a * 0.7, idle(t, 0.5)), bend=12, armN=(100, 60), armF=(-40, 30)))
    return look(f, "deck")

def s12(t, d):   # CU 3/4 back, slow zoom: Viko's head, he looks at the island; V04
    x = 1700; a = A(t, "V04")
    po = P(stand(VIKO), talk(G(t), a * 0.8, idle(t, 0.5)))
    y = HZ["bg-calm-sea"] + 300                       # at the rail: his head is on the horizon line, the island right of it
    f, cam = FC("bg-calm-sea", "CU", V, x, y, 1.0, view="b", pose=po, k=1.08 - 0.08 * ease(clamp(t / d)), ox=40 if YT else 150, oy=-60)
    isle(f, cam, "bg-calm-sea", k=0.3, t=t, fx=0.72 if not YT else 0.75)
    hull(f, cam, X(2600), y + 60)
    V(f, cam, x, y, 1.0, view="b", flip=1, pose=po)
    return look(f, "deck")

def s13(t, d):   # MS 3/4 front: the captain reads the paper through his binoculars; C03
    x = 1720; a = A(t, "C03"); up = ease(clamp((t - 0.1) / 0.4))
    po = P(stand(CAPTAIN), talk(G(t), a), armF=(60 + 95 * up, 60 - 40 * up), armN=(40, 30), head=-10 * up)
    f, cam = FC("bg-ship-deck", "MS", CAP, x, GS, 1.0, view="q", flip=-1, pose=po)
    isle(f, cam, "bg-ship-deck", t=t, fx=0.2 if not YT else 0.15)
    r = CAP(f, cam, x, GS, 1.0, view="q", flip=-1, pose=po)
    hx, hy = r["head_scene"]
    if up > 0.5: binoculars(f, cam, hx - 18, hy - 6, 1.0, flip=-1)
    if t > 0.9: E.draw_fx(f, cam, "!", hx - 70, hy - 110, 60)
    return look(f, "deck")

# ================================================================== SEQ 2 — the plank
def s14(t, d):   # WS profile, pan: Viko on the plank, the captain shakes it with his hook; C04
    f, cam = C("bg-calm-sea", 1500 + 40 * t, 1150, 1200, span=1200, subj=335 * 0.8, view="s")
    isle(f, cam, "bg-calm-sea", t=t)
    sea_front(f, cam, 1450, t)
    a = A(t, "C04"); sh_ = 12 * math.sin(t * 9) * a
    plank_set(f, cam, t, bend=6 + sh_ * 0.4)
    step = ease(clamp((t - 1.0) / 0.5))
    V(f, cam, 1700 + 90 * step, 1150, 0.75, view="s", flip=1, pose=P(stand(VIKO), tied(), rot=4 * math.sin(t * 7)))
    ropes(f, cam, 1700 + 90 * step, 1150, 0.75)
    CAP(f, cam, 1220, 1150, 0.8, view="s", flip=1, pose=P(stand(CAPTAIN), talk(G(t), a), armN=(90 + sh_ * 3, 30)))
    for i in range(2): shark(f, cam, 1950 + 150 * math.sin(t + i * 3), 1440, 0.6, 1 - 2 * i, t, fin_only=True)
    return look(f, "sea")

def s15(t, d):   # CU 3/4 front: Viko pleads; V05
    x = 1850; a = A(t, "V05")
    po = P(stand(VIKO), talk(G(t), a), tied(), bend=-6, head=-6 + 4 * math.sin(t * 8))
    f, cam = FC("bg-calm-sea", "CU", V, x, 1150, 1.0, view="q", flip=-1, pose=po)
    isle(f, cam, "bg-calm-sea", t=t)
    plank_set(f, cam, t, bend=6)
    r = V(f, cam, x, 1150, 1.0, view="q", flip=-1, pose=po)
    ropes(f, cam, x, 1150, 1.0, -1)
    drops(f, cam, r["head_scene"][0] + 22, r["head_scene"][1] - 10, t, n=2, size=12)
    return look(f, "sea")

def s16(t, d):   # MS high: Zago at the top of the mast, holding a barrel; Z02
    a = A(t, "Z02"); lift = ease(clamp(t / 0.6)); y = 900
    po = P(stand(ZAGO), talk(G(t), a * 0.6, {}), armN=(170, -10), armF=(-170, 10), sq=1 - 0.04 * lift, dy=-4 * lift)
    f, cam = FC("bg-mast-top", "MS", None, POLE + 30, y, 1.0, subj=HV * 1.3, oy=-40)
    Z(f, cam, POLE + 30, y, 1.0, view="q", flip=-1, pose=po)
    barrel(f, cam, POLE + 30, y - 260 - 15 * lift, 140)
    return look(f, "sea")

def s17(t, d):   # WS 3/4 front: the barrel falls; pirates fly like bowling pins; C05
    f, cam = C("bg-ship-deck", 1700, 1600, 1050, span=1100, subj=HP * 0.7, view="q", sh=shake(t, 10 * clamp(1 - abs(t - 0.4) / 0.3)))
    hit = 0.4
    by = GS - 1400 * (1 - t / hit) ** 2 if t < hit else GS
    rl = max(0, t - hit) * 500
    barrel(f, cam, 1700 + rl, by, 170, roll=rl * 0.5, side=True)
    for i, x in enumerate((1450, 1580, 1840, 1980)):
        D = PIRATES[i % 3]
        if t < hit + 0.05 * i: PIR[i % 3](f, cam, x, GS, 0.7, view="q", flip=1 if i % 2 else -1, pose=P(stand(D), idle(t, 1, i)))
        else:
            u = t - hit - 0.05 * i; sd = 1 if x > 1700 else -1
            PIR[i % 3](f, cam, x + sd * 500 * u, GS - 500 * u + 900 * u * u, 0.7, view="q", flip=1, pose=dict(rot=sd * 400 * u, armN=(160, 0), armF=(-160, 0), legN=(-40, 20), legF=(40, 20)))
    if hit < t < hit + 0.3: clash(f, cam, 1700, GS - 80, t, hit, 1.2)
    a = A(t, "C05"); p = P(stand(CAPTAIN), talk(G(t), a)); p["hat_off"] = (14, 18, -22)
    CAP(f, cam, 1300, GS + 30, 0.75, view="q", flip=1, pose=p)
    return look(f, "deck")

# ================================================================== SEQ 3 — the brawl
def s18(t, d):   # WS high, shake: dust cloud; a shoe and a hat fly out
    f, cam = C("bg-ship-deck", 1700, 1450, 1250, subj=HV * 0.7, view="q", sh=shake(t, 7))
    isle(f, cam, "bg-ship-deck", t=t)
    dust(f, cam, 1700, GS - 120, 320, t, n=6, alpha=0.95)
    for k, ph in enumerate((0.0, 0.5, 1.0)):
        u = (t - ph) / 0.9
        if 0 <= u <= 1:
            x = 1700 + (k - 1) * 500 * u; y = GS - 250 - 600 * u + 900 * u * u
            if k == 0: barrel(f, cam, x, y, 120, roll=600 * u, side=True)
            elif k == 1: SEA.loose_hat(f, cam, PIRATES[0], X(x), y, 0.8, r=500 * u)
            else: SEA.loose_hat(f, cam, KALLEPA, X(x), y, 0.8, r=-700 * u)
    for i in range(3):
        if 0.3 < (t + i * 0.4) % 1.2 < 0.6: E.draw_fx(f, cam, "spark", 1600 + i * 120, GS - 250 - i * 50, 60)
    return look(f, "deck")

def s19(t, d):   # MS 3/4 back: Viko cuts the rope with the real blade
    x = 1700; cut = 1.0; u = clamp((t - 0.4) / 0.5)
    f, cam = FC("bg-ship-deck", "MS", None, x + 20, GS, 1.0, subj=HV, view="b")
    isle(f, cam, "bg-ship-deck", t=t)
    if t < cut:
        V(f, cam, x, GS, 1.0, view="b", flip=1, pose=P(stand(VIKO), tied(), bend=8, armN=(-60 + 90 * u, -40)), held=BLADE_HELD(150, 120))
        ropes(f, cam, x, GS, 1.0)
    else:
        u2 = clamp((t - cut) / 0.3)
        V(f, cam, x, GS, 1.0, view="b", flip=1, pose=P(stand(VIKO), armN=(150 * u2, 20), armF=(-120 * u2, 20), sq=1 + 0.05 * math.exp(-(t - cut) * 6)), held=BLADE_HELD(170, 190))
        for k in range(2): put(f, cam, P3 + "wind.png", x - 40 + k * 80, GS - 130 + 200 * (t - cut), 34, rot=40 + k * 80, alpha=1 - u2)
    return look(f, "deck")

def s20(t, d):   # CU 3/4 front: the blade comes out of its wooden sheath, shining; M03
    x = 1700; raise_ = ease(clamp(t / 0.6))
    po = P(stand(VIKO), idle(t, 0.4), armN=(60 + 80 * raise_, 30))
    f, cam = FC("bg-ship-deck", "CU", V, x, GS, 1.0, view="q", pose=po, k=1.05, ox=40)
    V(f, cam, x, GS, 1.0, view="q", flip=1, pose=po, held=BLADE_HELD(190, 190))
    sparkles(f, cam, x + 70, GS - 380, 30, t, n=3, size=36)
    return look(f, "deck")

def s21(t, d):   # MS OTS: over the captain's shoulder, Zago lifts his tricorn from behind
    x = 1700; u = ease(clamp((t - 0.6) / 0.6))
    f, cam = FC("bg-ship-deck", "MS", None, x + 120, GS, 1.0, subj=HV, sq=0.5)
    isle(f, cam, "bg-ship-deck", t=t)
    Z(f, cam, x + 200, GS, 1.0, view="q", flip=-1, pose=P(stand(ZAGO), idle(t, 0.5), armN=(150 * u + 20, 20), bend=-6 * u))
    p = P(stand(CAPTAIN), idle(t)); p["no_hat"] = True
    CAP(f, cam, x - 60, GS + 240, 1.5, view="b", flip=1, pose=p)
    SEA.loose_hat(f, cam, CAPTAIN, X(lerp(x - 60, x + 160, u)), lerp(GS + 240 - 470, GS - 520, u), 1.5 - 0.5 * u, r=-10 * u)
    return look(f, "deck")

def s22(t, d):   # CU 3/4 back: the captain without his hat; C07
    x = 1700; a = A(t, "C07")
    po = P(stand(CAPTAIN), talk(G(t), a), armN=(120, 20), armF=(-120, 20), head=-6, no_hat=True)
    f, cam = FC("bg-ship-deck", "CU", CAP, x, GS, 1.0, view="b", pose=po, subj=290)
    r = CAP(f, cam, x, GS, 1.0, view="b", flip=1, pose=po)
    sparkles(f, cam, r["head_scene"][0], r["head_scene"][1] - 20, 40, t * 2, n=4, size=26)
    return look(f, "deck")

def s23(t, d):   # WS 3/4 front, travelling right: Viko and Zago run for the mast; V06
    po, x = run_at(t, 1350, 0.7, speed=1.5); pz, xz = run_at(t + 0.2, 1200, 0.7, speed=1.5)
    f, cam = C("bg-ship-deck", 1450 + 220 * t, 1480, 1150, span=1000, subj=HV * 0.7, view="q")
    isle(f, cam, "bg-ship-deck", t=t)
    a = A(t, "V06")
    V(f, cam, x, GS, 0.7, view="q", flip=1, pose=P(po, talk(G(t), a, po)), held=BLADE_HELD(120, 200))
    Z(f, cam, xz, GS, 0.7, view="q", flip=1, pose=pz)
    CAP(f, cam, 1250 + 60 * t, GS + 80, 0.75, view="q", flip=1, pose=P(stand(CAPTAIN), armN=(170, 10), armF=(-170, 10), no_hat=True, rot=4 * math.sin(t * 9)))
    return look(f, "deck")


# ================================================================== SEQ 4 — the storm between the ship and the island
def s24(t, d):   # WS low, tilt up: black storm clouds roll in between the ship and the island; both climb the mast; Z03
    u = ease(clamp(t / d)); c = math.sin(t * 6)
    f, cam = C("bg-mast-top", 1250, lerp(1250, 950, u), 1650, subj=HV * 0.35, view="q")
    pen = Pen(f, cam.mat(), 3 * cam.z)
    pen.poly([(-200, HZ["bg-mast-top"]), (4000, HZ["bg-mast-top"]), (4000, 2100), (-200, 2100)], (150, 110, 60))
    isle(f, cam, "bg-mast-top", k=0.22, t=t, dim=0.4)
    for i in range(5): put(f, cam, P2 + "dust-" + "abcda"[i] + ".png", 2300 - 500 * u + i * 220, 1450 - 110 * i, 460, alpha=0.9)
    darken(f, 0.35 * u)
    a = A(t, "Z03")
    Z(f, cam, POLE + 30, 1150 - 120 * t, 0.42, view="q", flip=-1, pose=P(talk(G(t), a, {}), armN=(170 + 10 * c, 20), armF=(160, 30), legN=(-40, 60)))
    V(f, cam, POLE - 30, 1260 - 130 * t, 0.42, view="s", flip=1, pose=dict(armN=(160 - 10 * c, 30), armF=(150, 30), legN=(-40, 60)))
    put(f, cam, PAPER_S, SAIL_P[0], SAIL_P[1], 50)
    return look(f, "storm")

def s25(t, d):   # CU profile: Viko's and Zago's fingers on the same paper, pulling; V08
    x, y = SAIL_P; tug = 16 * math.sin(t * 6)
    f, cam = FC("bg-mast-top", "CU", None, x, y, 1.0, subj=HV, view="s", focus=(x, y + 20), sh=shake(t, 4), sq=0.6)
    a = A(t, "V08")
    V(f, cam, x - 120 + tug, y + 230, 1.0, view="s", flip=1, pose=P(talk(G(t), a, {}), armN=(120, 10), bend=-10))
    Z(f, cam, x + 130 + tug, y + 220, 1.0, view="s", flip=-1, pose=dict(armN=(120, 10), bend=-10))
    put(f, cam, PAPER_S, x + tug, y + 10, 50, sx=1 + 0.15 * abs(math.sin(t * 6)))
    darken(f, 0.25)
    return look(f, "storm")

def s26(t, d):   # WS high, shake: lightning hits the mast, it snaps; V07
    hit = 0.9; u = clamp((t - hit) / 1.6)
    f, cam = C("bg-storm-sea", 1750, 1050, 1600, subj=HV * 0.35, view="s", sh=shake(t, 10 * clamp(1 - abs(t - hit) / 0.5) + 3))
    isle(f, cam, "bg-storm-sea", k=0.16, t=t, dim=0.5)
    sea_front(f, cam, 1350, t, col=STORM_COL, amp=40)
    hull(f, cam, X(2200), 1330 + 20 * math.sin(t * 2))
    SEA.mast(f, cam, X(1800), 1270, 800, 1.0, broken=1 if t > hit else 0, fall=-70 * u * u)
    top = (1800 + 400 * u * u, 1270 - 720 + 300 * u * u)
    V(f, cam, top[0] - 30, top[1], 0.35, view="s", flip=1, pose=dict(armN=(170, 0), armF=(160, 0), legN=(-30 + 30 * math.sin(t * 9), 40), rot=40 * u))
    Z(f, cam, top[0] + 30, top[1] + 20, 0.35, view="s", flip=-1, pose=dict(armN=(170, 0), armF=(160, 0), legF=(30, 40), rot=-40 * u))
    if 0 <= t - hit < 0.2: put(f, cam, P3 + "bolt.png", 1780, 250, 600); flash(f, 0.7 * (1 - (t - hit) / 0.2))
    if t > hit and t - hit < 0.4: E.draw_fx(f, cam, "spark", 1800, 1270 - 440, 120)
    return look(f, "storm")

def s27(t, d):   # WS low: both fall into the sea; water jumps up
    f, cam = C("bg-storm-sea", 1700, 1150, 1400, span=1000, subj=HV * 0.5, view="q")
    isle(f, cam, "bg-storm-sea", k=0.16, t=t, dim=0.5)
    hit = 0.8; u = clamp((t - hit) / 0.9)
    for k, (fn, x) in enumerate(((V, 1580), (Z, 1820))):
        if t < hit:
            y = lerp(500, 1350, (t / hit) ** 2)
            fn(f, cam, x, y, 0.5, view="q", flip=1 - 2 * k, pose=dict(armN=(170, 0), armF=(-170, 0), legN=(-20, 20), rot=180 * t / hit), held=PAPER_HELD(26) if k == 0 else None)
    sea_front(f, cam, 1350, t, col=STORM_COL, amp=40)
    if t >= hit:
        for x in (1580, 1820): put(f, cam, P3 + "splash.png", x, 1300 - 120 * math.sin(u * math.pi), 300 * (0.5 + u), alpha=1 - u * 0.8)
    return look(f, "storm")

# ================================================================== SEQ 5 — broken plank, the shark, the island close
def s28(t, d):   # WS high, pan to the island: calm; Viko on a broken plank; the green island ahead (right); V09
    u = ease(clamp(t / d)); bob = 10 * math.sin(t * 2)
    f, cam = C("bg-calm-sea", lerp(1600, 2150, u), 1250, 1450, subj=HV * 0.5, view="q")
    island(f, cam, 2500, HZ["bg-calm-sea"] + 6, 900, t)
    a = A(t, "V09")
    put(f, cam, P3 + "raft.png", 1700, WL + 20 + bob, 220, rot=4 * math.sin(t * 1.5))
    V(f, cam, 1700, WL - 20 + bob, 0.55, view="q", flip=1, pose=P(stand(VIKO), talk(G(t), a, idle(t)), armN=(110 + 40 * a, 0)), held=None)
    put(f, cam, PAPER_S, 1660, WL - 40 + bob, 22)
    sea_front(f, cam, WL + 40, t, a=0.6, amp=10)
    return look(f, "sea")

def s29(t, d):   # MS 3/4 front: the Hungry Shark rises; card; S01
    a = A(t, "S01"); rise = ease(clamp(t / 0.6))
    f, cam = FC("bg-calm-sea", "MS", None, 1720, WL + 20, 1.0, subj=HS * 1.25)
    isle(f, cam, "bg-calm-sea", k=0.32, t=t)
    shark(f, cam, 1760, WL + 140 - 170 * rise, 1.0, -1, t, mouth=0.15 + 0.55 * a, pitch=-28 * rise, view="q", wag=0.5)
    sea_front(f, cam, WL + 20, t, a=0.92, amp=12)
    name_card(f, ["کوسه‌ی گرسنه"], t)
    return look(f, "sea")

def s30(t, d):   # MS 3/4 back: Viko grabs his blue hat with both hands; V10
    a = A(t, "V10"); bob = 8 * math.sin(t * 2)
    p = P(stand(VIKO), talk(G(t), a), armN=(165, 60), armF=(-165, -60), sq=1 - 0.04 * a); p["hat_off"] = (0, 8, 0)
    f, cam = FC("bg-calm-sea", "MS", V, 1700, WL, 1.0, view="b", pose=p)
    isle(f, cam, "bg-calm-sea", k=0.32, t=t)
    put(f, cam, P3 + "raft.png", 1700, WL + 40 + bob, 300)
    V(f, cam, 1700, WL + bob, 1.0, view="b", flip=1, pose=p)
    shark(f, cam, 1820, WL + 30, 0.8, -1, t, fin_only=True)
    sea_front(f, cam, WL + 40, t, a=0.7)
    return look(f, "sea")

def s31(t, d):   # CU 3/4 front: the shark's jaw swallows Zago's black hat; Z05
    gulp = 0.7
    m = clamp(t / 0.35) if t < gulp else max(0, 1 - (t - gulp) / 0.12)
    sx, sy = 1700, WL
    f, cam = C("bg-calm-sea", sx + 60, sy - 90, 460, subj=700, view="q")     # CU on the jaw + the hat
    isle(f, cam, "bg-calm-sea", k=0.32, t=t)
    shark(f, cam, sx, sy, 1.0, 1, t, mouth=m, pitch=-30, view="q", squash=0.6 * (t > gulp) * math.exp(-(t - gulp) * 4))
    if t < gulp + 0.05:
        u = clamp(t / gulp)
        SEA.loose_hat(f, cam, ZAGO, X(lerp(1930, 1805, u)), lerp(sy - 220, sy - 60, u), 0.45, r=-30 + 40 * u)
    sea_front(f, cam, sy + 10, t)
    return look(f, "sea")

def s32(t, d):   # MS 3/4 front: the shark burps; S02
    a = A(t, "S02"); burp = math.exp(-max(0, t - 0.1) * 5) * (t > 0.1)
    f, cam = C("bg-calm-sea", 1660, WL - 60, 560, subj=440, view="q")
    isle(f, cam, "bg-calm-sea", k=0.32, t=t)
    shark(f, cam, 1760, WL + 10, 1.0, -1, t, mouth=0.25 + 0.6 * max(a, burp), pitch=-20, view="q", squash=0.4 * burp, wag=0.3)
    if t > 0.1:
        for i in range(4):
            u = clamp((t - 0.1 - i * 0.05) / 0.8)
            put(f, cam, P2 + "dust-" + "abcd"[i] + ".png", 1610 - 80 * u, WL - 110 - 60 * u + i * 12, 30 + 50 * u, alpha=(1 - u) * 0.8)
    sea_front(f, cam, WL + 40, t)
    return look(f, "sea")

def s33(t, d):   # MS low: Zago on a barrel without his hat; Z06
    a = A(t, "Z06"); bob = 10 * math.sin(t * 2.3)
    po = P(crouch(ZAGO, 0.6), talk(G(t), a, idle(t, 0.3)), head=8, bend=14, armN=(80, 70), no_hat=True)
    f, cam = FC("bg-calm-sea", "MS", None, 2000, WL + 40, 1.0, subj=HV * 1.0)
    isle(f, cam, "bg-calm-sea", k=0.32, t=t)
    barrel(f, cam, 2000, WL + 70 + bob, 220, side=True)
    r = Z(f, cam, 2000, WL + 10 + bob, 1.0, view="q", flip=-1, pose=po)
    sparkles(f, cam, r["head_scene"][0], r["head_scene"][1] - 20, 40, t, n=3, size=20)
    sea_front(f, cam, WL + 50, t, a=0.8)
    return look(f, "sea")

def s34(t, d):   # WS 3/4 back, dolly in: both drift onto the island; the beach grows; V11
    u = ease(clamp(t / d)); bob = 8 * math.sin(t * 2)
    f, cam = C("bg-calm-sea", 1850, lerp(1150, 1200, u), lerp(1500, 1050, u), subj=HV * 0.45, view="b")
    island(f, cam, 1950, HZ["bg-calm-sea"] + 60, 1500 + 500 * u, t)
    a = A(t, "V11")
    put(f, cam, P3 + "raft.png", 1720 + 60 * t, WL + 30 + bob, 200)
    V(f, cam, 1720 + 60 * t, WL - 10 + bob, 0.45, view="b", flip=1, pose=P(stand(VIKO), talk(G(t), a, idle(t)), armN=(150 * clamp(t / 1.5), 10)))
    barrel(f, cam, 2050 + 50 * t, WL + 40 + bob, 110, side=True)
    Z(f, cam, 2050 + 50 * t, WL - 10 + bob, 0.42, view="b", flip=1, pose=P(crouch(ZAGO, 0.7), no_hat=True))
    sea_front(f, cam, WL + 50, t, a=0.55, amp=8)
    return look(f, "sea")

# ================================================================== SEQ 6 — night on the island beach
def s35(t, d):   # WS profile: beach, moon; the plank and the barrel wash onto the sand
    f, cam = C(NIGHT, 1900 if YT else 1500, 1150, 1300, subj=HV * 0.35, view="s")
    u = ease(clamp(t / 2.4))
    put(f, cam, P3 + "raft.png", lerp(1100, 1550, u), GN + 10, 110, rot=4 * math.sin(t * 2))
    barrel(f, cam, lerp(900, 1350, u), GN + 15, 70, side=True)
    if u < 1:
        V(f, cam, lerp(1100, 1550, u), GN - 10, 0.35, view="s", flip=1, pose=dict(rot=80, legN=(4, 0), armN=(150, 10)))
    else:
        g = ease(clamp((t - 2.4) / 0.6)); V(f, cam, 1550, GN, 0.35, view="s", flip=1, pose=P(crouch(VIKO, 1 - g), idle(t)))
    Z(f, cam, lerp(900, 1350, u), GN, 0.33, view="s", flip=1, pose=P(crouch(ZAGO, 0.9), no_hat=True))
    campfire(f, cam, FIRE[0], FIRE[1], 130, t, 0.0)
    return look(f, "night")

def s36(t, d):   # MS 3/4 front: a small fire; Viko hugs himself; V12
    a = A(t, "V12"); shv = 3 * math.sin(t * 40)
    po = P(stand(VIKO), talk(G(t), a * 0.6, idle(t, 0.5)), armN=(70, 120), armF=(60, 130), bend=10, sq=0.97, rot=shv * 0.3)
    f, cam = FC(NIGHT, "MS", V, 1830, GN + 20, 1.0, view="q", flip=-1, pose=po, ox=-60)
    night_set(f, cam, t, ease(clamp(t / 0.6)))
    V(f, cam, 1830 + shv, GN + 20, 1.0, view="q", flip=-1, pose=po)
    return look(f, "night")

def s37(t, d):   # CU 3/4 back: the open paper; the first circle is almost full; V13
    a = A(t, "V13"); op = ease(clamp(t / 0.5))
    po = P(stand(VIKO), talk(G(t), a * 0.5, idle(t, 0.4)), armN=(70, 50), armF=(-60, 120), head=8)
    f, cam = FC(NIGHT, "CU", V, 1830, GN + 20, 1.0, view="b", flip=-1, pose=po, ox=-40, k=1.05)
    fire_light(f, cam, FIRE[0], FIRE[1] - 60, 520, t)
    r = V(f, cam, 1830, GN + 20, 1.0, view="b", flip=-1, pose=po)
    hx, hy = r["head_scene"]
    map_open(f, cam, hx - 50, hy + 60, 45 + 30 * op, r=-6, ink=0.85)
    return look(f, "night")

def s38(t, d):   # WS 3/4 front: the two on either side of the fire; Z07
    f, cam = C(NIGHT, FIRE[0], 1180 + 20 * t, 950, span=900, subj=HV * 0.6, view="q")
    night_set(f, cam, t)
    a = A(t, "Z07")
    V(f, cam, FIRE[0] + 260, GN + 10, 0.6, view="q", flip=-1, pose=P(crouch(VIKO, 0.7), idle(t), armN=(70, 120), armF=(60, 130)))
    Z(f, cam, FIRE[0] - 260, GN + 10, 0.6, view="q", flip=1, pose=P(crouch(ZAGO, 0.6), talk(G(t), a * 0.5, idle(t, 0.5, 1)), no_hat=True))
    return look(f, "night")

def s39(t, d):   # MS profile: Viko looks into the fire; V14
    a = A(t, "V14")
    po = P(crouch(VIKO, 0.5), talk(G(t), a * 0.4, idle(t, 0.3)), armN=(70, 120), armF=(60, 130), head=6)
    f, cam = FC(NIGHT, "MS", None, FIRE[0] + 150, GN + 30, 1.0, subj=HV * 0.9, view="s", sq=0.6)
    night_set(f, cam, t)
    V(f, cam, FIRE[0] + 250, GN + 30, 1.0, view="s", flip=-1, pose=po)
    return look(f, "night")

def s40(t, d):   # CU 3/4 front: Zago; Z08
    a = A(t, "Z08")
    po = P(crouch(ZAGO, 0.6), talk(G(t), a * 0.4, idle(t, 0.3)), armN=(80, 60), armF=(70, 70), no_hat=True)
    f, cam = FC(NIGHT, "CU", Z, FIRE[0] - 260, GN + 10, 1.0, view="q", flip=1, pose=po)
    fire_light(f, cam, FIRE[0], FIRE[1] - 60, 600, t, 1.1)
    Z(f, cam, FIRE[0] - 260, GN + 10, 1.0, view="q", flip=1, pose=po)
    return look(f, "night")

def s41(t, d):   # WS high: a big wave; the fire goes out; darkness
    f, cam = C(NIGHT, FIRE[0], 1150, 1150, subj=HV * 0.4, view="q")
    hit = 1.1; lit = 1 - clamp((t - hit) / 0.15)
    campfire(f, cam, FIRE[0], FIRE[1], 130, t, lit)
    if lit > 0: fire_light(f, cam, FIRE[0], FIRE[1] - 60, 520, t, lit)
    V(f, cam, FIRE[0] + 240, GN + 10, 0.4, view="q", flip=-1, pose=P(crouch(VIKO, 0.7), idle(t)))
    Z(f, cam, FIRE[0] - 240, GN + 10, 0.4, view="q", flip=1, pose=P(crouch(ZAGO, 0.7), no_hat=True))
    wx = lerp(3000, 600, clamp((t - 0.4) / 1.2))
    sea_front(f, cam, GN - 60, t, col=(150, 90, 40), a=0.85 * clamp((t - 0.4) / 0.3) * (1 - clamp((t - 1.7) / 0.5)), amp=40, x0=wx, x1=4000)
    darken(f, 0.85 * clamp((t - hit) / 0.4))
    return look(f, "night")

def s42(t, d):   # ECU 3/4 front: a match flares in the dark; Z09
    a = A(t, "Z09")
    po = P(crouch(ZAGO, 0.6), talk(G(t), a * 0.4, {}), no_hat=True)
    r = Z(_DUMMY, Cam(0, 0, 1, (0, 0)), 1420, GN, 1.0, view="q", flip=1, pose=po)
    hx, hy = r["head_scene"]
    f, cam = FC(NIGHT, "ECU", None, 1420, GN, 1.0, subj=275, focus=(hx + 25, hy + 20))
    Z(f, cam, 1420, GN, 1.0, view="q", flip=1, pose=po)
    darken(f, 0.9)
    m = 0.7
    if t > m:
        p = cam.mat() @ np.array([X(hx + 45), hy + 40, 1])
        glow(f, p[0], p[1], 260 * cam.z * (1 + 0.1 * math.sin(t * 20)), (60, 170, 255), 0.7 * clamp((t - m) / 0.1))
        put(f, cam, P3 + "flame.png", hx + 40, hy + 46, 26 * (1 + 0.1 * math.sin(t * 25)), anc=(0.5, 1.0))
    return look(f, "night")

def s43(t, d):   # MS 3/4 back: morning; Zago's place and the paper are empty; footprints lead right to the jungle; V15
    a = A(t, "V15"); turn = math.sin(t * 5) * clamp(t / 0.4)
    po = P(stand(VIKO), talk(G(t), a), head=20 * turn, armN=(60, 60))
    f, cam = FC(NIGHT, "MS", V, 1640, GN + 30, 1.0, view="b", flip=1, pose=po, ox=60)
    campfire(f, cam, FIRE[0] - 120, FIRE[1], 130, t, 0.0)
    pen = Pen(f, cam.mat(), 2 * cam.z)
    for i in range(8): pen.poly(SEA.ellipse_pts(X(1760 + i * 70), GN + 30 - i * 8 + (i % 2) * 12, 26, 12, 12), (90, 150, 190), ink=False)
    V(f, cam, 1640, GN + 30, 1.0, view="b", flip=1, pose=po)
    tint(f, (180, 160, 120), 0.25)
    return look(f, "night")

# ================================================================== SEQ 7 — the jungle and the monkeys
def s44(t, d):   # WS low, travelling: edge of the jungle, footprints; Viko walks in (left->right); V16
    po, x = walk_at(t, 1350, 0.55, speed=1.0)
    f, cam = C("bg-jungle-deep", 1450 + 70 * t, 1400, 1150, subj=HV * 0.55, view="q")
    a = A(t, "V16")
    pen = Pen(f, cam.mat(), 2 * cam.z)
    for i in range(10): pen.poly(SEA.ellipse_pts(X(1400 + i * 90), GJ - 50 + (i % 2) * 14, 22, 10, 12), (60, 100, 140), ink=False)
    for i, lx in enumerate((1450, 1850, 2100)): SEA.liana(f, cam, X(lx), 800, 650, t + i, 8 * math.sin(t * 1.2 + i), s=1.1)
    V(f, cam, x, GJ - 60, 0.55, view="q", flip=1, pose=P(po, talk(G(t), a, po), head=10))
    put(f, cam, P3 + "leaf-big.png", 2150, GJ - 80, 420, rot=15 + 3 * math.sin(t * 2))
    return look(f, "jungle")

def s45(t, d):   # MS high: Zago on a branch in a leaf hat with the paper; Z10
    a = A(t, "Z10")
    f, cam = FC("bg-jungle-canopy", "MS", None, 1650, BR + 10, 1.0, subj=285)
    ZL(f, cam, 1650, BR + 10, 1.0, view="q", flip=-1, pose=P(stand(ZAGO), talk(G(t), a), armN=(95, 40)), held=PAPER_HELD(40))
    return look(f, "jungle")

def s46(t, d):   # MS 3/4 front, pan: Viko grabs a liana and swings right; V17
    a = A(t, "V17"); jump = 0.7; u = ease(clamp((t - jump) / 1.6))
    cx = lerp(1640, 1900, u)
    f, cam = FC("bg-jungle-deep", "MS", None, cx, GJ - 140 * u, 1.0, subj=HV * 1.3)
    ax = 1640 + 260 * u
    end = SEA.liana(f, cam, X(ax + 40), GJ - 1000, 520, t, -6 + 6 * u, s=1.3)
    if t < jump:
        V(f, cam, 1620, GJ, 1.0, view="q", flip=1, pose=P(crouch(VIKO, clamp(t / jump)), talk(G(t), a, {}), armN=(160, -10)))
    else:
        q = _cur.get("sq"); ex = end[0] if not q else q[0] + (end[0] - q[0]) / q[1]
        V(f, cam, ex - 20, end[1] + 300, 1.0, view="q", flip=1, pose=P(talk(G(t), a, {}), armN=(152, 12), armF=(-160, -10), legN=(-40, 40), legF=(40, 30), hat_lag=(0, -8, 10 * math.sin(t * 8))))
    return look(f, "jungle")

MPOS = [(1380, 0.9, 1), (1520, 1.0, 1), (1880, 0.95, -1), (2020, 0.9, -1), (1700, 1.05, 1)]
def s47(t, d):   # WS profile: monkeys come from every side; one snatches Viko's hat; card; K01
    a = A(t, "K01")
    f, cam = C("bg-jungle-deep", 1700, 1570, 820, span=900, subj=HV * 0.6, view="s")
    grab = 1.2
    p = P(stand(VIKO), idle(t), armN=(150 * (t > grab), 10))
    if t > grab: p["no_hat"] = True
    V(f, cam, 1700, GJ - 40, 0.95, view="s", flip=1, pose=p)
    for i, (x, s, fl) in enumerate(MPOS[:4]):
        hop = abs(math.sin(t * 7 + i)) * 30 * (0.5 + a)
        xx = lerp(x + (-500 if fl > 0 else 500), x, ease(clamp(t / 0.8)))
        monkey(f, cam, xx, GJ - 40 - hop, 0.85 * s, fl, t + i, view="s",
               pose=dict(armN=(150 + 30 * math.sin(t * 9 + i), 20), armF=(-140, 30), tail=0.6 + 0.3 * math.sin(t * 3 + i)))
    if t > grab:
        u = clamp((t - grab) / 0.6)
        SEA.loose_hat(f, cam, VIKO, X(lerp(1700, 2050, u)), GJ - 40 - 190 * 0.95 - 200 * math.sin(u * math.pi), 0.95, r=200 * u)
    name_card(f, ["میمون‌ها"], t)
    return look(f, "jungle")

def s48(t, d):   # CU 3/4 front: the monkey boss wears Viko's blue hat; card; K02
    a = A(t, "K02")
    f, cam = FC("bg-jungle-deep", "CU", None, 1700, GJ, 1.0, subj=HMB, focus=(1700, GJ - 150))
    monkey(f, cam, 1700, GJ, 1.0, -1, t, boss=True, hat=(VIKO, (0, -4 * a, 6 * math.sin(t * 9) * a)), view="q",
           pose=dict(armN=(120 + 50 * a, 40), armF=(-30, 30), head=6 * math.sin(t * 7) * a, tail=0.8, sq=1 + 0.03 * a))
    if a > 0.2: SEA.banana(f, cam, X(1640), GJ - 120, 40, r=-30)
    name_card(f, ["رئیس میمون‌ها"], t)
    return look(f, "jungle")

def s49(t, d):   # WS high, shake: chaos, a dust cloud
    f, cam = C("bg-jungle-deep", 1700, 1400, 1150, subj=HV * 0.5, view="q", sh=shake(t, 5))
    dust(f, cam, 1700, GJ - 100, 240, t, n=6, alpha=0.9)
    for i in range(8):
        a_ = i / 8 * 2 * math.pi + t * 2.5
        monkey(f, cam, 1700 + 330 * math.cos(a_), GJ - 80 - 150 * abs(math.sin(a_ * 2 + t * 4)), 0.6, 1 if math.sin(a_) > 0 else -1, t + i,
               pose=dict(armN=(160, 10), armF=(-160, 10), legN=(40, 40), tail=0.8))
    V(f, cam, 1620, GJ - 60, 0.5, view="q", flip=1, pose=dict(rot=20 * math.sin(t * 6), armN=(160, 0), armF=(-160, 0), no_hat=True))
    ZL(f, cam, 1800, GJ - 50, 0.5, view="q", flip=-1, pose=dict(rot=-20 * math.sin(t * 6), armN=(160, 0)), held=PAPER_HELD(24))
    return look(f, "jungle")

def s50(t, d):   # MS low: a liana wraps around Zago; the paper drops; Z11
    a = A(t, "Z11"); w_ = ease(clamp(t / 0.8)); drop = 1.6; u = max(0, t - drop)
    f, cam = FC("bg-jungle-deep", "MS", None, 1720, GJ, 1.0, subj=285, ox=30, sq=0.5)
    ZL(f, cam, 1720, GJ, 1.0, view="q", flip=-1, pose=P(stand(ZAGO), talk(G(t), a), armN=(30 + 40 * clamp(u * 3), 10), armF=(-30, 10), rot=6 * math.sin(t * 10) * w_),
       held=PAPER_HELD(40) if t < drop else None)
    SEA.wrap_vine(f, cam, X(1720), GJ, 110, 260 * w_, t, turns=max(1, int(3 * w_ + 0.5)), s=1.1)
    if t >= drop: put(f, cam, PAPER_S, 1680 - 40 * u, GJ - 120 + 400 * u * u, 40, rot=300 * u)
    monkey(f, cam, 1960, GJ - 20, 0.9, -1, t, pose=dict(armN=(80, 10), armF=(60, 20), tail=0.7))
    return look(f, "jungle")

def s51(t, d):   # WS 3/4 front: Viko leaps and catches the paper in mid air; V19
    a = A(t, "V19"); u = clamp(t / 1.2)
    f, cam = C("bg-jungle-deep", 1700, 1560, 840, span=900, subj=HV * 0.55, view="q")
    y = GJ - 450 * math.sin(u * math.pi)
    caught = u > 0.5
    V(f, cam, lerp(1500, 1900, u), y, 0.85, view="q", flip=1, pose=P(talk(G(t), a, {}), armN=(175, 0), armF=(-160, 20), legN=(-40, 40), legF=(30, 30), no_hat=True),
      held=PAPER_HELD(34) if caught else None)
    if not caught: put(f, cam, PAPER_S, 1700, lerp(GJ - 560, GJ - 450, u), 26, rot=400 * t)
    for i in range(4): monkey(f, cam, 1380 + i * 220, GJ - 40, 0.75, 1 if i % 2 else -1, t + i, pose=dict(armN=(170, 0), armF=(-170, 0), tail=0.8))
    return look(f, "jungle")

# ================================================================== SEQ 8 — the crossroads and the end
def s52(t, d):   # WS low, tilt down: a clearing in the middle of the jungle = the crossroads, 20 signs; V20
    u = ease(clamp(t / 1.8))
    po, x = walk_at(t, 1580, 0.42, speed=0.9)
    f, cam = C("bg-crossroads-20", 1700, lerp(850, 1150, u), 1650, subj=HV * 0.42, view="q")
    a = A(t, "V20")
    V(f, cam, x, GX + 60, 0.42, view="q", flip=1, pose=P(po, talk(G(t), a, po), no_hat=True), held=PAPER_HELD(18))
    return look(f, "cross")

def s53(t, d):   # MS 3/4 front: Viko among the signs, the paper in his hand
    look_ = math.sin(t * 2.5)
    po = P(stand(VIKO), idle(t), head=10 * look_, armN=(60, 60), no_hat=True)
    f, cam = FC("bg-crossroads-20", "MS", V, 1720, GX + 40, 1.0, view="q", pose=po, ox=-30)
    V(f, cam, 1720, GX + 40, 1.0, view="q", flip=1 if look_ > 0 else -1, pose=po, held=PAPER_HELD(40))
    return look(f, "cross")

def s54(t, d):   # CU 3/4 back: ink fills the first circle; Viko's own picture appears; V21
    a = A(t, "V21")
    po = P(stand(VIKO), talk(G(t), a * 0.4, idle(t, 0.3)), armN=(70, 60), armF=(-70, 60), head=10, no_hat=True)
    f, cam = FC("bg-crossroads-20", "CU", V, 1780, GX + 40, 1.0, view="b", flip=-1, pose=po, ox=-50, k=1.05)
    r = V(f, cam, 1780, GX + 40, 1.0, view="b", flip=-1, pose=po)
    hx, hy = r["head_scene"]
    map_open(f, cam, hx - 60, hy + 70, 70, r=-4, ink=clamp(t / 1.2), me=clamp((t - 1.2) / 0.4), t=t)
    if t > 1.2: sparkles(f, cam, hx - 30, hy + 40, 20, t, n=3, size=16)
    return look(f, "cross")

def s55(t, d):   # WS high: Zago, hatless, on a hill to the right, empty hands; Z12
    f, cam = C("bg-crossroads-20", 1950, 1250, 1300, span=900, subj=HV * 0.45, view="q")
    a = A(t, "Z12")
    pen = Pen(f, cam.mat(), 3 * cam.z)
    pen.poly([(2150 + 300 * math.cos(v), 1260 - 90 * math.sin(v)) for v in np.linspace(0, math.pi, 16)], (90, 160, 200))
    Z(f, cam, 2300, 1185, 0.32, view="q", flip=-1, pose=P(stand(ZAGO), talk(G(t), a), armN=(60, 30), armF=(-60, 30), no_hat=True))
    V(f, cam, 1700, GX + 60, 0.45, view="b", flip=1, pose=P(stand(VIKO), idle(t), no_hat=True), held=PAPER_HELD(18))
    return look(f, "cross")

def s56(t, d):   # MS profile: the boss monkey tosses the blue hat back; Viko catches it and puts it on
    catch, on = 0.9, 1.6
    p = P(stand(VIKO), idle(t))
    if t < catch: p["no_hat"] = True; p["armN"] = (150, 0); p["armF"] = (-60, 30)
    elif t < on: u = (t - catch) / (on - catch); p["hat_off"] = (10, -60 * (1 - u), 0); p["armN"] = (170, -20); p["armF"] = (-170, 20)
    else: u = clamp((t - on) / 0.3); p["sq"] = 1 - 0.05 * math.sin(u * math.pi)
    f, cam = FC("bg-crossroads-20", "MS", V, 1660, GX + 40, 1.0, view="s", pose=p, ox=40, sq=0.5)
    monkey(f, cam, 1960, GX + 40, 0.7, -1, t, boss=True, view="s", pose=dict(armN=(150 * clamp(1 - t / catch), 10), tail=0.8))
    if t < catch:
        u = t / catch
        SEA.loose_hat(f, cam, VIKO, X(lerp(1900, 1680, u)), GX - 200 - 300 * math.sin(u * math.pi), 1.0, r=360 * u)
    V(f, cam, 1660, GX + 40, 1.0, view="s", flip=1, pose=p, held=PAPER_HELD(30))
    return look(f, "cross")

def s57(t, d):   # CU 3/4 front: Viko to the camera; V22
    a = A(t, "V22")
    f, cam = FC("bg-crossroads-20", "CU", V, 1700, GX + 40, 1.0, view="q", pose=P(stand(VIKO), idle(t)), k=1.05 - 0.05 * t / d)
    V(f, cam, 1700, GX + 40, 1.0, view="q", flip=1, pose=P(stand(VIKO), talk(G(t), a)))
    return look(f, "cross")

def snow_sign(f, cam, x, y, h, turn):
    """a crossroads sign that turns round and shows a snowflake"""
    pen = Pen(f, cam.mat(), 3.2 * cam.z)
    pen.poly([(X(x) - 9, y), (X(x) + 9, y), (X(x) + 9, y - h), (X(x) - 9, y - h)], hexc("#8A5A30"))
    w = 150 * abs(math.cos(turn * math.pi))
    pen.poly([(X(x) - w, y - h - 10), (X(x) + w, y - h - 10), (X(x) + w, y - h + 70), (X(x) - w, y - h + 70)], hexc("#E39A4A") if turn < 0.5 else hexc("#EAF3FA"))
    if turn >= 0.5 and w > 30: put(f, cam, P3 + "snowflake.png", x, y - h + 30, 60 * w / 150)

def s58(t, d):   # MS 3/4 front: the snow sign turns; a flake lands on his nose; sneeze; card «قسمت ۲ / آدم‌برفی»; V23
    a = A(t, "V23"); sn = LS["V23"] - _cur["t0"]
    k = math.exp(-max(0, t - sn) * 6) * (t > sn)
    turn = ease(clamp(t / 0.8))
    po = P(stand(VIKO), talk(G(t), a), bend=-10 * (t < sn) + 22 * k, head=-12 * (t < sn) + 15 * k, sq=1 + 0.06 * (t < sn) - 0.1 * k, hat_lag=(0, -20 * k, 10 * k))
    f, cam = FC("bg-crossroads-20", "MS", None, 1740, GX + 40, 1.0, subj=HV * 1.15, sq=0.6)
    snow_sign(f, cam, 1900, GX + 20, 330, turn)
    r = V(f, cam, 1700, GX + 40, 1.0, view="q", flip=1, pose=po, held=PAPER_HELD(36))
    for i in range(10):
        u = (t * 0.3 + i * 0.1) % 1
        put(f, cam, P3 + "snowflake.png", 1780 + i * 25 + 20 * math.sin(t + i), GX - 450 + 420 * u, 14, rot=t * 50, alpha=turn)
    hx, hy = r["head_scene"]
    if t < sn: put(f, cam, P3 + "snowflake.png", hx + 22, lerp(hy - 200, hy + 6, clamp(t / sn)), 16)
    if t > sn + 0.3:
        c = E.card_sprite(["قسمت ۲", "آدم‌برفی"], w=620, size=96, rot=-4); al = clamp((t - sn - 0.3) / 0.25)
        blit(f, c, M3(W / 2, CARD_Y + (60 if YT else 110), 0, (0.5 if YT else 0.62) * (0.85 + 0.15 * al)) @ M3(-c.shape[1] / 2, -c.shape[0] / 2), al)
    return look(f, "cross")

def s59(t, d):   # CU 3/4 front: facing the camera, the closing line; V24
    a = A(t, "V24"); pt = ease(clamp((t - 0.8) / 0.3))
    f, cam = FC("bg-crossroads-20", "CU", V, 1700, GX + 40, 1.0, view="q", pose=P(stand(VIKO)), k=0.95)
    V(f, cam, 1700, GX + 40, 1.0, view="q", flip=1, pose=P(stand(VIKO), talk(G(t), a), armN=(100 * pt + 30, 30 - 20 * pt)))
    for i in range(6):
        u = (t * 0.3 + i * 0.17) % 1
        put(f, cam, P3 + "snowflake.png", 1600 + i * 40, GX - 500 + 400 * u, 12, rot=t * 50)
    return look(f, "cross")

def s60(t, d):   # WS high, crane up: the pencil draws the road ahead; the pink eraser silently wipes the crossroads behind him
    u = ease(clamp(t / d))
    f, cam = C("bg-crossroads-20", 1700, lerp(1350, 1200, u), lerp(1300, 1700, u), subj=HV * 0.3, view="b")
    po, _ = walk(t, 0.6)
    yv = GX + 120 - 70 * t
    road = clamp(t / 2.6)
    pen = Pen(f, cam.mat(), 4 * cam.z)
    y1 = lerp(yv - 20, 900, road)
    pen.poly([(X(1660), yv + 20), (X(1740), yv + 20), (X(1712), y1), (X(1688), y1)], (245, 245, 250))
    V(f, cam, 1700, yv, 0.3, view="b", flip=1, pose=po)
    pencil(f, cam, 1712, y1 - 6, 70, r=-70)
    ey = lerp(1950, yv + 140, clamp((t - 0.2) / 2.8))
    ex = 1700 + 260 * math.sin(t * 5)
    band = int((cam.mat() @ np.array([0, ey, 1]))[1])
    paper_col = np.array([226, 240, 248], np.uint8)
    if band < H:
        f[max(0, band):] = (f[max(0, band):] * 0.08 + paper_col * 0.92).astype(np.uint8)
    SEA.eraser(f, cam, X(ex), ey, 260, r=8 * math.sin(t * 5))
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
        size, ang, mov, lines = META[name]
        act = "BLACK" if size == "BLACK" else size_of(rec[0])
        vert = "low" if "low" in ang else "high" if "high" in ang else "eye"
        view = {"q": "3/4F", "b": "3/4B", "s": "profile", "f": "front", "-": "-"}[rec[1]]
        if ang == "OTS": view = "OTS"
        rows.append(dict(shot=int(name[1:]), start=round(t0, 2), dur=round(d, 2), plan_size=size, plan_angle=ang, move=mov, size=act,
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
        for n, t0, d in SHOTS: print(f"{n}\t{t0:.2f}\t{d:.2f}\t{META[n][0]}\t{META[n][1]}\t{META[n][2]}")
        print("TOTAL", round(TOTAL, 2)); sys.exit(0)
    out = args[0]; jobs = int(args[args.index("--jobs") + 1]) if "--jobs" in args else 4
    N = int(round(TOTAL * FPS)); step = 150; tmp = f"/tmp/v5/chunks-{FMT}"; os.makedirs(tmp, exist_ok=True)
    work = [(i, min(N, i + step), f"{tmp}/c{i:06d}.mp4") for i in range(0, N, step)]
    with Pool(jobs) as pool:
        parts = []
        for j, pth in enumerate(pool.imap(render_chunk, work)):
            parts.append(pth); print("chunk", j + 1, "/", len(work), flush=True)
    with open(f"{tmp}/list.txt", "w") as fh:
        for pth in parts: fh.write(f"file '{pth}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt", "-c", "copy", out], check=True)
    print("done", out, round(TOTAL, 2))
