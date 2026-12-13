#!/usr/bin/env python3
"""Episode 1, part 1 «امروز می‌رم!» (v4) — follows /mnt/project-files/viko-episode-01/scenario-v4.md.

Dialogue-driven, cinematic: big characters, blurred (depth-of-field) backgrounds, per-sequence light/colour
grade, speaker-tagged subtitles. Faceless cut-out puppets (tools/rig2/puppet.py) act with body + gestures
driven by the real speech envelope. Timeline is built from the real voice durations.

Usage: python3 tools/reel01v4.py out_silent.mp4 [--stills t1,t2,.. outdir] [--jobs N]
Needs VO=/tmp/v4/final (wav per line) -> /tmp/v4/timing.json written by tools/voice/build_reel01_v4.py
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
# rule 19: VIKO_FMT=yt renders the same shots at 1920x1080. Every camera keeps the scene height it showed in the reel
# (zoom x ZK) and opens up sideways, so the set is seen wider instead of cropped; screen-space overlays (cards, the map
# close-ups) are laid out in reel coordinates and mapped into the centre of the wide frame (OVM / VX / VY).
YT = W > H
ZK = H / 1920
CK = 0.75 if YT else 1.0                       # cards are scaled less than ZK so they stay readable
OVM = M3(W / 2 - 540 * ZK, 0, 0, ZK)
def VX(x): return W / 2 + (x - 540) * ZK
def VY(y): return y * ZK
def YCam(name, cx, cy, z, sh=(0, 0)):
    from bgs import bg_size
    bw, bh = bg_size(name); bw = bw * 1920 / bh
    z = z * ZK
    if YT: cx = clamp(cx, W / z / 2, bw - W / z / 2)
    return Cam(cx, cy, z, sh)
TIM = json.load(open(os.environ.get("TIMING", "/tmp/v4/timing.json")))
VD, ENV = TIM["dur"], TIM["env"]          # seconds, rms envelope @30fps (0..1)

# ------------------------------------------------------------------ speakers / subtitles
SPK = {"viko": ("ویکو", (60, 141, 224)), "kids": ("بچه‌ها", (236, 85, 133)), "baker": ("خانم نانوا", (200, 70, 60)),
       "grandpa": ("پدربزرگ", (122, 74, 38)), "kid": ("ویکوی کوچک", (60, 141, 224)), "barber": ("سلمانی", (60, 150, 80)),
       "girl": ("دختر کوچک", (139, 79, 180)), "crowd": ("مردم", (200, 120, 40))}
LINES = {  # id: (speaker, subtitle lines (no diacritics))
    "V00": ("viko", ["اگه از این خط رد شم،", "دیگه هیچ‌وقت برنمی‌گردم...", "رد بشم؟"]),
    "V01": ("kids", ["ماجراجوی به‌زودی!", "ماجراجوی به‌زودی!"]), "V02": ("viko", ["دارم تمرکز می‌کنم!"]),
    "V03": ("viko", ["سلام! من ویکو هستم.", "ماجراجو!"]), "V04": ("baker", ["ماجراجوی آینده، عزیزم."]),
    "V05": ("viko", ["...آینده‌ی نزدیک."]), "V06": ("grandpa", ["یه روز می‌رم، ویکو.", "همه‌ی بیست دنیا رو می‌بینم."]),
    "V07": ("kid", ["منم میام! منم میام!"]), "V08": ("grandpa", ["قول؟"]), "V09": ("kid", ["قول!"]),
    "V10": ("grandpa", ["یه روز می‌رم..."]), "V11": ("grandpa", ["یه روز..."]), "V12": ("grandpa", ["...به‌زودی."]),
    "V13": ("viko", ["آماده...؟ من همیشه آماده‌ام."]), "V14": ("viko", ["آخ! ...تقریباً آماده."]),
    "V15": ("barber", ["باز اون کاغذ؟", "ده ساله بازش نکردی، ویکو!"]), "V16": ("viko", ["امروز بازش می‌کنم."]),
    "V17": ("viko", ["بیست دنیا..."]), "V18": ("girl", ["این همون نقشه‌ایه", "که پدربزرگش می‌گفت؟"]),
    "V19": ("barber", ["ویکو... اینو جمع کن.", "این‌جور چیزا آدمای بد رو می‌کشونه این‌جا."]),
    "V20": ("baker", ["زاگو..."]), "V20b": ("barber", ["زاگو! دزد نقشه‌ها!", "هیچ‌وقت یه کلمه حرف نمی‌زنه...", "اومده نقشه‌ی تو رو ببره!"]), "V21": ("viko", ["یه قدم دیگه بیای...", "من... من ماجراجوام!"]),
    "V22": ("kids", ["جوهرش... داره فرار می‌کنه!"]), "V23": ("viko", ["نه، نه، نه!", "اون مال پدربزرگمه!"]),
    "V24": ("grandpa", ["یه روز می‌رم..."]), "V25": ("viko", ["نه پدربزرگ. نه یه روز...", "امروز!"]),
    "V26": ("crowd", ["رفت! واقعاً رفت!"]), "V27": ("baker", ["برو، عزیزم!"]),
    "V28": ("viko", ["برای دیدن بخش بعدی،", "فالو کنید!"]),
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

# ------------------------------------------------------------------ timeline
# (shot fn name, minimum duration, [(line, offset in shot)], grade)
PLAN = [
    # HOOK (flash-forward to the peak, cut off on a question): snatch, ink, chase, the boot over the line
    ("k1", 1.1, []), ("k2", 1.0, []), ("k3", 1.0, []), ("k4", 2.0, [("V00", 0.35)]), ("k5", 1.5, []),
    ("a1", 2.2, [("V01", 0.3)]), ("a2", 3.0, [("V02", 1.6)]), ("a3", 2.6, []),
    ("b1", 2.0, [("V03", 0.3)]), ("b2", 2.0, [("V04", 0.9)]), ("b3", 3.4, [("V05", 0.4)]),
    ("c0", 1.2, []), ("c1", 2.0, [("V06", 0.5)]), ("c2", 1.6, [("V07", 0.6)]), ("c3", 2.4, [("V08", 0.5), ("V09", None)]),
    ("c4", 2.2, [("V10", 0.4)]), ("c5", 2.0, [("V11", 0.4)]), ("c6", 2.2, [("V12", 0.6)]), ("c7", 3.2, []),
    ("d1", 2.6, [("V13", 1.3)]), ("d2", 2.4, [("V14", 1.0)]),
    ("e1", 2.4, [("V15", 0.8)]), ("e2", 1.8, [("V16", 0.2)]), ("e3", 3.4, [("V17", 1.4)]), ("e4", 1.8, [("V18", 0.6)]),
    ("e5", 2.0, [("V19", 0.3)]),
    ("f1", 2.6, []), ("f2", 4.0, []), ("f3", 1.8, [("V20", 0.5)]), ("f3b", 2.0, [("V20b", 0.3)]), ("f4", 2.2, [("V21", 0.6)]), ("f5", 2.6, []),
    ("g1", 2.2, [("V22", 0.9)]), ("g2", 3.0, []), ("g3", 1.6, [("V23", 0.2)]),
    ("h1", 3.0, []), ("h2", 2.2, []), ("h3", 1.6, [("V24", 0.5)]), ("h4", 2.0, [("V25", 0.3)]), ("h5", 3.0, []),
    ("h6", 2.0, [("V26", 0.2), ("V27", None)]),
    ("i1", 4.0, []), ("i2", 2.0, [("V28", 0.3)]),
]
TAIL = 0.45
SHOTS, LS = [], {}
_t = 0.0
for name, mind, lines in PLAN:
    end, cur = 0.0, None
    for lid, off in lines:
        if off is None: off = cur + 0.25
        LS[lid] = _t + off; cur = off + VD[lid]; end = max(end, cur + TAIL)
    d = max(mind, end)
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
    cam = YCam(name, cx, cy, z, sh); return blur(render_bg(name, cam), b), cam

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
def folded_paper():
    def d(g, w, h):
        g.rectangle([0, 0, w, h], fill=(240, 228, 196, 255)); g.line([(w * .5, 0), (w * .5, h)], fill=(200, 185, 150, 255), width=6)
        g.rectangle([0, h * .44, w, h * .56], fill=(200, 40, 40, 255))
    return SH.sprite("foldpaper", (240, 170), d)

def note_paper():
    return E.card_sprite(["بازش نکن،", "مگه وقتی که آماده باشی."], w=900, size=74, rot=2)

def rocking_chair():
    def d(g, w, h):
        g.rectangle([w * .18, 0, w * .3, h * .62], fill=(70, 110, 160, 255))
        g.rectangle([w * .18, h * .45, w * .85, h * .56], fill=(70, 110, 160, 255))
        g.rectangle([w * .74, h * .5, w * .82, h * .82], fill=(70, 110, 160, 255))
        g.rectangle([w * .2, h * .5, w * .28, h * .82], fill=(70, 110, 160, 255))
        g.arc([-w * .1, h * .55, w * 1.1, h * 1.05], 30, 150, fill=(70, 110, 160, 255), width=int(h * .07))
    return SH.sprite("rockchair", (300, 360), d)

def door_shadow(stretch):
    return SH.shadow_hat()

def color_burst(f, cx, cy, r):
    """the colour explosion: rings of saturated colours expanding from the boot"""
    cols = [(40, 60, 230), (40, 170, 250), (60, 200, 250), (90, 190, 90), (224, 141, 60), (200, 90, 150)]
    for i, c in enumerate(cols):
        rr = r - i * 90
        if rr > 0: cv2.circle(f, (int(cx), int(cy)), int(rr), c, 34, cv2.LINE_AA)

# ------------------------------------------------------------------ the cast (scene scale s ~ 3)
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
SWORD = "rig/viko/sword.png"
GROUND_GATE = 1560   # ground line in bg-town-gate-line scene px (just above the white band)

def gate(cx, cy, z, b=2.5, t=0.0):
    f, cam = bgb("bg-town-gate-line", cx, cy, z, b)
    return f, cam

def town_crowd(f, cam, t, x0, y, cheer=0.0, s=2.4):
    baker(f, cam, x0, y, s=s, armR=(20 + 120 * cheer, 30), armL=(20 + 100 * cheer * abs(math.sin(t * 6)), 30), seed=1)
    barber(f, cam, x0 + 260, y + 10, s=s, armR=(30 + 110 * cheer * abs(math.sin(t * 5)), 20), held=("rig2/barber/scissors.png", 40, 30, (0.5, 0.2)), seed=2)
    for i in range(3):
        j = abs(math.sin(q(t) * 7 + i)) * (40 + 60 * cheer)
        kid(f, cam, i, x0 - 200 + i * 150, y + 40, s=s * 0.95, bob=-j, armL=(60 + 80 * cheer, 20), armR=(60 + 80 * cheer, 20))

# ------------------------------------------------------------------ SHOTS
# HOOK
def k1(t, d): return f5(t + 1.25, 2.6)
def k2(t, d): return g1(t + 1.0, 2.2)
def k3(t, d): return h1(t + 1.2, 3.0)
def k4(t, d):
    u = q(t)
    f, cam = gate(1600, 1180 - 30 * t, 1.55 + 0.05 * t, 3)
    tk = talkpose(SHOTS_T(t), ["V00"], 1.0)
    put(f, cam, "rig2/props/paper-ball.png", 2150 + 40 * t, 1250 - 20 * math.sin(t * 3), 45, rot=60 * t)   # the paper, far out in the desert
    viko(f, cam, 1500, 1640, s=3.0, turn=0.6, legR=(55, -20), footR=-20, armL=(60, 30), armR=(60, 30), head_rot=-4, tk=tk, idle=0.6)
    sweat(f, cam, 1500, 1640 - 3.0 * 270, t)
    grade(f, "dull"); tint(f, (40, 60, 120), 0.12); vignette(f, 0.5)
    return f
def k5(t, d):   # freeze + rewind to "this morning"
    f, cam = gate(1600, 1180, 1.55 + 0.4 * ease(clamp(t / 0.5)), 3)
    viko(f, cam, 1500, 1640, s=3.0, turn=0.6, legR=(55, -20), footR=-20, armL=(60, 30), armR=(60, 30), idle=0)
    f[:] = desat(f, 0.9, warm=False)
    for i in range(8):   # rewind streaks
        y = int((i * 263 + t * 2600) % H); cv2.line(f, (0, y), (W, y), (230, 230, 230), 3, cv2.LINE_AA)
    a = clamp((t - 0.2) / 0.25)
    if a > 0: E.draw_card(f, ["امروز صبح"], W / 2, VY(660), scale=CK * 0.8 * (0.85 + 0.15 * ease(a)), alpha=a, size=100, rot=-3)
    return f

# Seq 1 — the boot that never steps
def a1(t, d):
    f, cam = gate(1700, 1500, 2.6, 4)
    u = q(t)
    hover = 40 * math.sin(u * 2.2)
    viko(f, cam, 1560, 1640, s=3.0, turn=1, flip=1, legR=(55, -20), footR=-20, legL=(0, 0), armL=(80, 30), armR=(80, 30),
         lean=-4 + 3 * math.sin(u * 3), bob=hover * 0.1, idle=1.5)
    grade(f, "dull"); return f

def a2(t, d):
    f, cam = gate(1640 - 30 * t, 1150, 1.05, 2)
    u = q(t)
    town_crowd(f, cam, u, 1880, 1470, cheer=0.6, s=2.0)
    tk = talkpose(SHOTS_T(t), ["V02"])
    viko(f, cam, 1450, 1640, s=3.0, turn=1, legR=(55, -20), footR=-20, armL=(80, 30), armR=(80, 30), lean=-4 + 4 * math.sin(u * 3), tk=tk)
    sweat(f, cam, 1450, 1640 - 300 * 3 / 3.0 * 0.0 - 820, t)
    grade(f, "dull"); return f

def a3(t, d):
    f, cam = gate(1700, 1500, 2.6, 4)
    u = q(t)
    down = ease(clamp(u / 0.7)); back = ease(clamp((u - 1.1) / 0.3))
    lift = 55 - 25 * down + 40 * back
    viko(f, cam, 1560 - 30 * back, 1640, s=3.0, turn=1, legR=(lift, -20 + 10 * down), footR=-20, armL=(80 - 40 * back, 30), armR=(80 - 40 * back, 30),
         lean=-4 + 12 * back)
    grade(f, "dull"); return f

# Seq 2 — introduction to camera
def b1(t, d):
    f, cam = bgb("bg-town-street", 1700, 1150, 1.55, 3.5)
    u = q(t); spin = ease(clamp(u / 0.35))
    tk = talkpose(SHOTS_T(t), ["V03"], 1.4)
    pose = amp(SHOTS_T(t), ["V03"])
    viko(f, cam, 1700, 1760, s=3.2, turn=1 - spin, armR=(150, -30) if u > 0.5 else (20, 10), armL=(30 + 40 * pose, 30),
         held=(SWORD, 70, -60, (0.5, 0.85)) if u > 0.5 else None, front=(False, True), tk=tk)
    if u > 0.6: sparkles(f, cam, 1700, 980, 260, t, n=5, size=55)
    grade(f, "dull"); return f

def b2(t, d):
    f, cam = bgb("bg-town-street", 1700, 1150, 1.4, 3.5)
    u = q(t); walk_in = ease(clamp(u / 0.8))
    w = walk(u * 1.6) if walk_in < 1 else {}
    pat = clamp((u - 0.9) / 0.4) * (1 - clamp((u - 1.8) / 0.3))
    tkb = talkpose(SHOTS_T(t), ["V04"])
    viko(f, cam, 1620, 1760, s=3.2, armR=(150, -30), held=(SWORD, 70, -60, (0.5, 0.85)), front=(False, True), hat=(0, 10 * pat, 0, 1.0))
    baker(f, cam, lerp(2350, 1930, walk_in), 1770, s=3.1, flip=-1, armL=(20, 10), armR=(25 + 120 * pat, 40 * pat),
          heldL=("rig2/baker/basket.png", 40, 0, (0.5, 0.2)), mo=w, tk=tkb)
    grade(f, "dull"); return f

def b3(t, d):
    f, cam = bgb("bg-town-street", 1700, 1050, 2.2, 5)
    u = q(t); sag = ease(clamp(u / 0.6))
    tk = talkpose(SHOTS_T(t), ["V05"], 0.6)
    viko(f, cam, 1700, 1700, s=3.2, squash=1 - 0.06 * sag, lean=4 * sag, head_dy=10 * sag, armR=(150 - 140 * sag, -30 + 30 * sag),
         held=(SWORD, 70, -60 + 150 * sag, (0.5, 0.85)), armL=(10, 5), hat=(0, 16 * sag, -6 * sag, 1.0), tk=tk)
    grade(f, "dull")
    # title card (handwritten-style Persian), lands after the line
    a = clamp((u - 1.6) / 0.3)
    if a > 0:
        E.draw_card(f, ["ویکو", "تکه‌ی اول"], W / 2, VY(380) + 40 * YT, scale=CK * 0.75 * (0.8 + 0.2 * ease(a)), alpha=a, size=96)
    return f

# Seq 3 — flashback: grandpa's promise
ROOM_CAM = (2250, 1080)
def room(z, cx=None, cy=None, season=None, t=0.0, b=2.5):
    cx = cx or ROOM_CAM[0]; cy = cy or ROOM_CAM[1]
    cam = YCam("bg-room", cx, cy, z)
    f = render_bg("bg-room", cam)
    if season:
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
        m = ((hsv[..., 0] > 85) & (hsv[..., 0] < 115) & (hsv[..., 1] > 60) & (hsv[..., 2] > 150)).astype(np.uint8)
        col = {"winter": (225, 215, 200), "spring": (215, 200, 250), "autumn": (90, 170, 245)}[season]
        lay = f.copy(); lay[m > 0] = col
        rng = np.random.default_rng(3)
        for i in range(60):
            x = (rng.uniform(0, W) + 40 * math.sin(t * 2 + i)) % W
            y = (rng.uniform(0, H) + t * (120 if season == "winter" else 180)) % H
            c = {"winter": (255, 255, 255), "spring": (200, 170, 250), "autumn": (40, 110, 220)}[season]
            cv2.circle(lay, (int(x), int(y)), 9 if season != "autumn" else 12, c, -1, cv2.LINE_AA)
        f = np.where(m[..., None] > 0, lay, f)
    return blur(f, b), cam

def chair_and_grandpa(f, cam, t, x, y, age=0.0, talk=(), sitting=True, lap=False):
    rock = 3.5 * math.sin(t * 1.8)
    put(f, cam, rocking_chair(), x - 10, y + 10, 330, rot=rock, anc=(0.5, 0.92))
    tk = talkpose(SHOTS_T(t), list(talk)) if talk else {}
    grandpa(f, cam, x + 20, y - 40, s=2.9, flip=-1, sit=1.0, lean=6 + 14 * age + rock * 0.5, head_dy=8 * age,
            armL=(20, 30), armR=(40 if lap else 20, 50 if lap else 30), held=None,
            hat_on=True, idle=1.0 - 0.6 * age, tk=tk)

def c0(t, d):  # transition: amber wipe from the hat
    f = flat((30, 90, 150)); u = ease(clamp(t / d))
    f2, cam = room(1.25, t=t)
    grade(f2, "past")
    m = np.zeros((H, W), np.uint8); cv2.circle(m, (W // 2, H // 2), int(1300 * u), 255, -1, cv2.LINE_AA)
    f = np.where(m[..., None] > 0, f2, f)
    return f

def c1(t, d):
    f, cam = room(1.25 + 0.03 * t, t=t)
    chair_and_grandpa(f, cam, q(t), 2420, 1650, talk=("V06",))
    glow(f, 760, 600, 700, (120, 200, 255), 0.25)
    grade(f, "past"); return f

def c2(t, d):
    f, cam = room(1.2, t=t)
    u = q(t)
    chair_and_grandpa(f, cam, u, 2420, 1650)
    x = lerp(1800, 2170, ease(clamp(u / 0.9)))
    r = run(u * 2.2) if u < 0.9 else {}
    jump = math.sin(clamp((u - 0.9) / 0.5) * math.pi) * 120
    tk = talkpose(SHOTS_T(t), ["V07"], 1.5)
    pp(f, cam, VIKO_KID, x, 1680 - jump, s=3.0, armR=(150, -20), held=(SWORD, 55, -50, (0.5, 0.85)), front=(False, True),
           mo=r, tk=tk)
    grade(f, "past"); return f

def c3(t, d):
    f, cam = room(1.65, 2300, 1250, t=t)
    u = q(t)
    hatmove = ease(clamp((u - 0.2) / 0.7))
    tk = talkpose(SHOTS_T(t), ["V08"])
    put(f, cam, rocking_chair(), 2410, 1660, 330, anc=(0.5, 0.92))
    grandpa(f, cam, 2430, 1610, s=2.9, flip=-1, sit=1.0, lean=6, armL=(60 + 50 * (1 - abs(2 * hatmove - 1)), 60), armR=(40, 50),
            hat_on=hatmove < 0.05, tk=tk)
    tkk = talkpose(SHOTS_T(t), ["V09"], 1.5)
    hx, hy = lerp(2430, 2180, hatmove), lerp(1610 - 3 * 222 + 40, 1520 - 3 * 150 + 20, hatmove) - 80 * math.sin(hatmove * math.pi)
    pp(f, cam, VIKO_KID, 2180, 1560, s=3.0, sit=1.0, hat_on=False, armL=(40, 20), armR=(90 * amp(SHOTS_T(t), ["V09"]) + 30, 20), tk=tkk)
    if hatmove >= 0.05:
        hs = S("rig2/grandpa/hat.png")
        put(f, cam, hs, hx, hy + (60 if hatmove > 0.95 else 0), 3.0 * 150 * hs.shape[0] / hs.shape[1] * 1.15, anc=(0.5, 0.75))
    grade(f, "past"); return f

def _age_shot(t, d, season, age, line, teen_h):
    f, cam = room(1.3, t=t, season=season)
    u = q(t)
    chair_and_grandpa(f, cam, u, 2420, 1650, age=age, talk=(line,))
    pp(f, cam, VIKO_TEEN if teen_h else VIKO_KID, 2020, 1690, s=3.0 * (0.9 + teen_h * 0.15), hat_on=False, armL=(15, 10), armR=(15, 10),
           head_rot=-6, seed=age)
    grade(f, "past"); return f
def c4(t, d): return _age_shot(t, d, "winter", 0.35, "V10", 0.0)
def c5(t, d): return _age_shot(t, d, "autumn", 0.65, "V11", 0.5)
def c6(t, d): return _age_shot(t, d, "spring", 1.0, "V12", 1.0)

def c7(t, d):
    f, cam = room(1.3 + 0.05 * t, t=t, season="spring")
    rock = 3.5 * math.sin(t * 1.8) * math.exp(-t * 0.5)
    put(f, cam, rocking_chair(), 2410, 1660, 330, rot=rock, anc=(0.5, 0.92))
    hs = S("rig2/grandpa/hat.png")
    put(f, cam, hs, 2410, 1540, 120, rot=rock - 8)
    grade(f, "past")
    a = clamp((t - (d - 0.6)) / 0.6)
    if a > 0: f[:] = (f * (1 - a)).astype(np.uint8)
    return f

# Seq 4 — the trunk
def d1(t, d):
    f, cam = room(1.7, 1500, 1350, b=4)
    u = q(t)
    put(f, cam, "rig2/props/trunk-open.png", 1700, 1700, 330, anc=(0.5, 1.0))
    glow(f, *(cam.mat() @ np.array([1700, 1560, 1]))[:2], 420, (120, 210, 255), 0.45 * ease(clamp(u / 0.6)))
    tk = talkpose(SHOTS_T(t), ["V13"])
    viko(f, cam, 1330, 1730, s=3.0, sit=0.55, lean=8, armR=(60, 40), armL=(30, 20), front=(False, True), tk=tk)
    a = clamp((u - 0.3) / 0.3) * (1 - clamp((u - 1.25) / 0.2))
    if a > 0: blit(f, note_paper(), OVM @ M3(540, 520, 0, 0.8) @ M3(-note_paper().shape[1] / 2, -note_paper().shape[0] / 2), a)
    grade(f, "saloon"); return f

def d2(t, d):
    f, cam = room(1.45, 1600, 1250, b=4)
    u = q(t)
    drop = clamp((u - 0.75) / 0.2)
    tk = talkpose(SHOTS_T(t), ["V14"], 1.2)
    hop = math.sin(clamp((u - 0.95) / 0.6) * math.pi) * 60
    viko(f, cam, 1600, 1730 - hop, s=3.0, armR=(150 - 130 * drop, -30), armL=(160 if u < 0.6 else 30, -60 if u < 0.6 else 20),
         held=(SWORD, 70, -60, (0.5, 0.85)) if drop < 1 else None, front=(False, True),
         legR=(30 * (hop > 5), -40 * (hop > 5)), tk=tk)
    if drop >= 1:
        put(f, cam, SWORD, 1650, 1725, 220, rot=85)
        mark(f, cam, "spark", 1660, 1690, 90, u, 0.95, 1.4)
    put(f, cam, folded_paper(), 1600 + 75, 1730 - hop - 3 * 258, 40, rot=-14)  # tucked in the hat band
    grade(f, "saloon"); return f

# Seq 5 — the saloon: the map of twenty worlds
def saloon(z, cx, cy, b=3.5):
    return bgb("bg-saloon-wide", cx, cy, z, b)

def e1(t, d):
    f, cam = saloon(1.1, 1950 + 25 * t, 1150)
    u = q(t)
    tk = talkpose(SHOTS_T(t), ["V15"], 1.3)
    pp(f, cam, crowd_def(2), 2350, 1620, s=2.6, sit=1.0, seed=3)
    barber(f, cam, 2160, 1640, s=2.7, flip=-1, armR=(60 + 25 * math.sin(u * 14), 40), held=("rig2/barber/scissors.png", 45, 20, (0.5, 0.2)),
           armL=(40 + 50 * amp(SHOTS_T(t), ["V15"]), 30), tk=tk)
    for i in range(2):
        kid(f, cam, i + 2, 2700 + 160 * i, 1760, s=2.4, bob=-abs(math.sin(u * 6 + i)) * 50, armL=(70, 30), armR=(70, 30))
    baker(f, cam, 1150, 1500, s=2.3, armR=(40 + 20 * math.sin(u * 8), 40), seed=2)
    viko(f, cam, 1720, 1680, s=2.8, armR=(40, 60), armL=(50, 60), front=(True, True), heldL=(folded_paper(), 26, 0, (0.5, 0.5)))
    glow(f, 980, 260, 520, (90, 200, 255), 0.35); glow(f, 340, 230, 400, (90, 200, 255), 0.25)
    grade(f, "saloon"); return f

def e2(t, d):
    f, cam = bgb("bg-saloon-table", 1700, 1150, 1.9, 5)
    u = q(t)
    tk = talkpose(SHOTS_T(t), ["V16"])
    tug = math.sin(u * 16) * 8 * (u < 1.0)
    viko(f, cam, 1700, 1860, s=3.2, armR=(60 + tug, 80), armL=(60 - tug, 80), front=(True, True), heldL=(folded_paper(), 30, 0, (0.5, 0.5)), tk=tk)
    if u > 1.0: mark(f, cam, "spark", 1700, 1450, 80, u, 1.0, 1.3)
    glow(f, 540, 300, 600, (90, 200, 255), 0.3)
    grade(f, "saloon"); return f

def e3(t, d):
    f = flat((55, 85, 120))
    u = q(t)
    f, cam = bgb("bg-saloon-table", 1700, 1250, 2.6, 7)
    unfold = ease(clamp(u / 0.8))
    spr = S("rig2/props/paper-map.png")
    hgt = 440 * (0.3 + 0.7 * unfold)
    k = hgt / spr.shape[0]
    M = OVM @ M3(540, 820, -3 + 3 * unfold, k * unfold + 0.01, k) @ M3(-spr.shape[1] / 2, -spr.shape[0] / 2)
    glow(f, W / 2, VY(820), 900 * ZK, (120, 210, 255), 0.5 * unfold)
    blit(f, spr, M)
    # glowing circles pulse (first one half drawn)
    if unfold > 0.95:
        for i in range(9):
            x = VX(540 - spr.shape[1] * k / 2 + spr.shape[1] * k * (0.08 + i * 0.104)); y = VY(820 - hgt * 0.26)
            a = 0.5 + 0.5 * math.sin(t * 4 + i * 0.6)
            glow(f, x, y, 40 * ZK, (120, 220, 255), 0.6 * a)
    # Viko's hands holding the edges
    for sx in (-1, 1):
        hx = int(VX(540 + sx * spr.shape[1] * k * unfold / 2))
        cv2.circle(f, (hx, int(VY(880))), int(30 * ZK), E.INK, -1, cv2.LINE_AA)
        cv2.circle(f, (hx, int(VY(880))), int(24 * ZK), (250, 250, 250), -1, cv2.LINE_AA)
        cv2.line(f, (hx, int(VY(905))), (int(VX(540 + sx * 260)), H), E.INK, max(4, int(9 * ZK)), cv2.LINE_AA)
    grade(f, "saloon"); return f

def e4(t, d):
    f, cam = saloon(1.5, 2300, 1300, b=4.5)
    u = q(t)
    turn_ = ease(clamp(u / 0.3))
    barber(f, cam, 2160, 1640, s=2.9, flip=-1, armR=(85, 40), held=("rig2/barber/scissors.png", 45, 20, (0.5, 0.2)), head_rot=-10 * turn_, idle=0.2)
    pp(f, cam, crowd_def(2), 2400, 1640, s=2.7, sit=1.0, head_rot=-10 * turn_, idle=0.2)
    tk = talkpose(SHOTS_T(t), ["V18"], 1.2)
    peek = ease(clamp((u - 0.2) / 0.4))
    kid(f, cam, 1, 1900, 2150 - 260 * peek, s=2.6, armL=(150, 30), armR=(150, 30), tk=tk)
    mark(f, cam, "q", 1900 + 80, 1900 - 2.4 * 210, 90, u, 0.8)
    grade(f, "saloon"); return f

def e5(t, d):
    f, cam = saloon(2.0, 2160, 1180, b=6)
    u = q(t)
    tk = talkpose(SHOTS_T(t), ["V19"], 1.0)
    a = amp(SHOTS_T(t), ["V19"])
    barber(f, cam, 2160, 1700, s=3.0, flip=-1, armR=(25, 10), held=("rig2/barber/scissors.png", 45, 70, (0.5, 0.2)),
           armL=(50 + 60 * a, 70), front=(True, False), lean=-3, tk=tk)
    grade(f, "saloon"); return f

# Seq 6 — Zago
def silhouette(base_fn, char_fn, f_bg_fn, dark=0.78, rim=(80, 120, 255)):
    pass

def f1(t, d):
    f, cam = bgb("bg-saloon-table", 1700, 1250, 1.7, 5)
    u = q(t)
    viko(f, cam, 1700, 1860, s=3.0, sit=0.0, armR=(40, 70), armL=(40, 70), front=(True, True), heldL=(S("rig2/props/paper-map.png"), 60, 0, (0.5, 0.5)), idle=0.4)
    # the long pointed shadow slides over the table and Viko
    x = lerp(-700, 560, ease(clamp(u / 1.6)))
    m = np.zeros((H, W), np.uint8)
    pts = np.array([[x - 380, H], [x + 380, H], [x + 260, 1150], [x + 80, 1050], [x + 140, 300], [x - 60, 1050], [x - 260, 1150]], np.int32)
    cv2.fillPoly(m, [pts], 255, cv2.LINE_AA); m = cv2.GaussianBlur(m, (0, 0), 6)[..., None] / 255.0
    f = (f * (1 - 0.65 * m)).astype(np.uint8)
    if u > 1.7: mark(f, cam, "!", 1700 + 120, 1860 - 3 * 300, 140, u, 1.7)
    grade(f, "dark"); return f

def zago_in_door(t, z, cx, cy, s, x, y, walkph=None, **kw):
    f, cam = saloon(z, cx, cy, b=4)
    base = f.copy()
    w = walk(walkph, 0.8) if walkph is not None else {}
    zago(f, cam, x, y, s=s, mo=w, **kw)
    m = (np.abs(f.astype(int) - base.astype(int)).sum(2) > 6)
    mm = m.astype(np.uint8)
    rimm = (mm - cv2.erode(mm, np.ones((13, 13), np.uint8))).astype(bool)
    dark = (f * 0.16).astype(np.uint8) + np.array([30, 8, 18], np.uint8)
    f = np.where(m[..., None], dark, f); f[rimm] = (120, 200, 255)
    return f, cam

def f2(t, d):  # tilt up from boots to hat, backlit in the doorway
    u = ease(clamp(t / (d - 0.4)))
    cy = lerp(1650, 1150, u)
    f, cam = zago_in_door(t, 2.2, 2780, cy, 3.2, 2780, 1640, idle=0.6)
    glow(f, W / 2, VY(300), 900 * ZK if not YT else 700, (180, 230, 255), 0.35)
    grade(f, "dark")
    a = clamp((t - (d - 1.4)) / 0.25)          # name card: who is he?
    if a > 0: E.draw_card(f, ["زاگو", "دزد نقشه‌ها"], W / 2, VY(330) + 30 * YT, scale=CK * 0.7 * (0.85 + 0.15 * ease(a)), alpha=a, size=96, rot=3)
    return f

def f3(t, d):
    f, cam = saloon(1.45, 1250, 1250, b=4)
    u = q(t)
    dive = ease(clamp(u / 0.5))
    for i, x in enumerate((1350, 1600, 1500)):
        pp(f, cam, crowd_def(i + 3), x, 1650 + 120 * dive, s=2.4, sit=dive, lean=30 * dive, seed=i)
    put(f, cam, SH.tabletop(600), 1480, 1700, 110)
    tk = talkpose(SHOTS_T(t), ["V20"], 0.8)
    baker(f, cam, 950, 1520 + 200 * dive, s=2.4, armL=(120, 60), armR=(120, 60), front=(True, True), tk=tk)
    put(f, cam, SH.tabletop(900), 950, 1560, 160)  # counter
    grade(f, "dark"); return f

def f3b(t, d):  # the barber, crouched behind a table, tells Viko (and us) who this is
    f, cam = saloon(1.9, 1500, 1350, b=6)
    u = q(t)
    tk = talkpose(SHOTS_T(t), ["V20b"], 1.0); a = amp(SHOTS_T(t), ["V20b"])
    barber(f, cam, 1500, 1850, s=3.0, sit=0.7, lean=14, armL=(40 + 70 * a, 70), armR=(30, 20), held=("rig2/barber/scissors.png", 42, 80, (0.5, 0.2)),
           head_rot=-8, tk=tk)
    put(f, cam, SH.tabletop(900), 1500, 1760, 160)
    sweat(f, cam, 1500 + 60, 1850 - 3.0 * 250, t)
    grade(f, "dark"); return f

def f4(t, d):
    u = q(t)
    step = math.floor(u * 1.6)
    f, cam = zago_in_door(t, 1.25, 2200, 1250, 2.9, 2560 - 70 * step - 90 * ease(clamp((u * 1.6) % 1 / 0.4)), 1660)
    tk = talkpose(SHOTS_T(t), ["V21"], 1.2)
    tremble = 4 * math.sin(t * 40)
    viko(f, cam, 1950, 1660, s=2.9, flip=1, turn=0.3, armR=(110, -10), held=(SWORD, 70, -30 + tremble, (0.5, 0.85)), front=(False, True),
         armL=(-20, 40), heldL=(S("rig2/props/paper-map.png"), 40, 0, (0.5, 0.5)), legL=(tremble, 0), legR=(-tremble, 0), tk=tk)
    sweat(f, cam, 1950, 1660 - 2.9 * 260, t)
    grade(f, "dark"); return f

def f5(t, d):
    f, cam = saloon(1.9, 2150, 1250, b=5)
    u = q(t)
    lower = ease(clamp((u - 0.4) / 0.5)); snatch = u > 1.4
    zago(f, cam, 2330, 1700, s=3.0, flip=-1, armR=(80 - 40 * lower, 20) if not snatch else (60, 10),
         held=(S("rig2/props/paper-map.png"), 45, 0, (0.5, 0.5)) if snatch else None, front=(False, True))
    viko(f, cam, 1990, 1700, s=3.0, armR=(110 - 80 * lower, -10), held=(SWORD, 70, -30 + 110 * lower, (0.5, 0.85)), front=(False, True),
         armL=(-20 if not snatch else 60, 40), heldL=(S("rig2/props/paper-map.png"), 40, 0, (0.5, 0.5)) if not snatch else None)
    if snatch:
        mark(f, cam, "!", 1990, 1700 - 3 * 300, 140, u, 1.45)
        for i in range(3): E.draw_fx(f, cam, "dash", 2150 + i * 40, 1350 + i * 40, 80, rot=20, alpha=max(0, 1 - (u - 1.4) * 3))
    grade(f, "dark"); return f

# Seq 7 — the ink runs away
def g1(t, d):
    f = flat((60, 40, 50))
    f, cam = bgb("bg-saloon-table", 1700, 1250, 2.4, 8)
    u = q(t)
    spr = S("rig2/props/paper-map.png"); blank = S("rig2/props/paper-blank.png")
    run_ = clamp((u - 0.3) / 1.4)
    k = 260 / spr.shape[0]
    M = OVM @ M3(540, 760, 4 * math.sin(u * 20) * (u > 0.2), k) @ M3(-spr.shape[1] / 2, -spr.shape[0] / 2)
    blit(f, blank, OVM @ M3(540, 760, 0, 260 / blank.shape[0], 260 / blank.shape[0] * spr.shape[1] / blank.shape[1] * blank.shape[0] / spr.shape[0] * spr.shape[0] / blank.shape[0]) @ M3(-blank.shape[1] / 2, -blank.shape[0] / 2))
    blit(f, spr, M, 1 - run_)
    # Zago's magenta hands
    for sx in (-1, 1):
        x = VX(540 + sx * spr.shape[1] * k / 2)
        cv2.line(f, (int(x), int(VY(800))), (int(x + sx * 120 * ZK), H), E.INK, max(5, int(12 * ZK)), cv2.LINE_AA)
        cv2.circle(f, (int(x), int(VY(790))), int(34 * ZK), E.INK, -1, cv2.LINE_AA); cv2.circle(f, (int(x), int(VY(790))), int(27 * ZK), (250, 250, 250), -1, cv2.LINE_AA)
    rng = np.random.default_rng(1)
    for i in range(60):
        a0 = rng.uniform(0, 1) * 0.7; p = clamp((run_ - a0) / 0.3)
        if p <= 0: continue
        x0 = W / 2 + rng.uniform(-420, 420); y0 = 760 + rng.uniform(-90, 90)
        x = x0 + 50 * math.sin(i + t * 9) * p; y = y0 + p * 700
        # an ink "ant": three dark drops in a row + tiny legs, wiggling as it runs down
        for j in range(3):
            cx_, cy_ = int(x + 4 * math.sin(t * 20 + i + j)), int(y - j * 16)
            cv2.ellipse(f, (cx_, cy_), (9 - j, 7), 90, 0, 360, (30, 25, 35), -1, cv2.LINE_AA)
        for sgn in (-1, 1):
            cv2.line(f, (int(x), int(y - 16)), (int(x + sgn * 14), int(y - 16 + 8 * math.sin(t * 30 + i))), (30, 25, 35), 2, cv2.LINE_AA)
    grade(f, "dark"); return f

def g2(t, d):
    f, cam = saloon(1.7, 2250, 1250, b=5)
    u = q(t)
    fury = ease(clamp(u / 0.8)); crumple = clamp((u - 1.3) / 0.4); throw = clamp((u - 2.0) / 0.3)
    hatsnap = 1 if (u * 6) % 2 < 1 and fury > 0.5 else 0
    zago(f, cam, 2250, 1720, s=3.1, squash=1 + 0.05 * fury, armR=(120 + 40 * throw, 20) if throw > 0 else (60, 70),
         armL=(60, 70), front=(True, True) if throw == 0 else (True, False),
         held=(S("rig2/props/paper-blank.png") if crumple < 0.5 else S("rig2/props/paper-ball.png"), 60 - 25 * crumple, 0, (0.5, 0.5)) if throw < 0.6 else None,
         hat=(0, -10 * hatsnap, 14 * hatsnap, 1.0), bob=4 * math.sin(t * 30) * fury)
    for i in range(3):
        uu = (t * 1.2 + i / 3) % 1
        E.draw_fx(f, cam, "dash", 2250 + (i - 1) * 70, 1720 - 3.1 * 230 - 120 * uu, 60, rot=90, alpha=fury * (1 - uu))
    if throw >= 0.6:
        put(f, cam, "rig2/props/paper-ball.png", lerp(2150, 1200, throw), lerp(1300, 1000, throw), 70, rot=360 * throw)
    grade(f, "dark"); return f

def g3(t, d):
    f, cam = saloon(1.15, 2050, 1200, b=4)
    u = q(t)
    p = clamp(u / 1.2)
    put(f, cam, "rig2/props/paper-ball.png", lerp(1850, 2700, p), 1100 - 250 * math.sin(p * math.pi), 70, rot=720 * p)
    for i in range(4): E.draw_fx(f, cam, "dash", lerp(1750, 2600, p) - i * 60, 1150 + i * 25, 70, alpha=0.7)
    tk = talkpose(SHOTS_T(t), ["V23"], 1.5)
    viko(f, cam, 1800, 1680, s=2.8, armR=(130, 10), armL=(130, 10), lean=-8, tk=tk)
    grade(f, "saloon"); return f

# Seq 8 — the white line (climax)
def h1(t, d):
    f, cam = bgb("bg-town-street", 1300 + 260 * t, 1150, 1.25, 2.5)
    u = q(t)
    put(f, cam, "rig2/props/paper-ball.png", 1600 + 330 * u + 40 * math.sin(u * 5), 1150 - 120 * abs(math.sin(u * 3)), 60, rot=400 * u)
    viko(f, cam, 1150 + 300 * u, 1700, s=2.9, flip=1, turn=1, mo=run(u * 2.6))
    for i in range(3): E.draw_fx(f, cam, "dash", 1000 + 300 * u - i * 40, 1400 + i * 30, 70, alpha=0.8)
    grade(f, "dull"); return f

def h2(t, d):
    f, cam = gate(1600, 1200, 1.15, 2.5)
    u = q(t)
    brake = ease(clamp(u / 0.6))
    put(f, cam, "rig2/props/paper-ball.png", 1500 + 700 * clamp(u / 1.4), 1350 - 100 * math.sin(clamp(u / 1.4) * 3), 50, rot=300 * u)
    viko(f, cam, lerp(900, 1450, brake), 1640, s=2.9, turn=1, lean=18 * (1 - abs(2 * brake - 1)) + 10 * brake, legR=(40 * brake, 0), armL=(60, 30), armR=(60, 30))
    if 0.3 < u < 1.4:
        for i in range(5):
            put(f, cam, SH.cloud(), 1420 + i * 30 - 60 * (u - 0.3), 1640 - 20 * i, 70 + 30 * (u - 0.3), alpha=max(0, 1 - (u - 0.3)))
    grade(f, "dull"); return f

def h3(t, d):  # designed silence, boot hovering; grandpa's echo
    f, cam = gate(1700, 1500, 2.8 + 0.12 * t, 5)
    u = q(t)
    viko(f, cam, 1560, 1640, s=3.0, turn=1, legR=(55, -20), footR=-20, armL=(30, 20), armR=(30, 20), idle=0.3)
    grade(f, "dull")
    tint(f, (60, 120, 200), 0.12 * amp(SHOTS_T(t), ["V24"]))
    return f

def h4(t, d):
    f, cam = gate(1560, 1060, 2.0, 5)
    u = q(t)
    tk = talkpose(SHOTS_T(t), ["V25"], 1.2)
    a = amp(SHOTS_T(t), ["V25"])
    firm = clamp((SHOTS_T(t) - LS["V25"]) / max(0.1, VD["V25"]) - 0.6) * 2.5
    viko(f, cam, 1560, 1640, s=3.0, turn=0.25, armR=(20 + 120 * clamp(firm), -20), armL=(20, 10), hat=(0, -8 * clamp(firm), 0, 1.0), tk=tk)
    grade(f, "dull"); return f

def h5(t, d):  # boot lands -> colour explosion
    u = q(t)
    f, cam = gate(1650, 1350 - 120 * ease(clamp(u / 2.0)), 2.6 - 1.4 * ease(clamp((u - 0.3) / 1.5)), 2, )
    f[:] = blur(f, 0)
    land = ease(clamp(u / 0.25))
    viko(f, cam, 1560, 1640, s=3.0, turn=1, legR=(55 * (1 - land), -20 * (1 - land)), footR=-20 * (1 - land), armL=(60 + 80 * land, 20), armR=(60 + 80 * land, 20),
         bob=-25 * math.sin(clamp((u - 0.25) / 0.4) * math.pi))
    P = cam.mat() @ np.array([1600, 1640, 1])
    r = max(0.0, (u - 0.25)) * 1800
    dull = desat(f, 0.5)
    viv = f.copy(); grade(viv, "vivid")
    m = np.zeros((H, W), np.uint8); cv2.circle(m, (int(P[0]), int(P[1])), int(r), 255, -1, cv2.LINE_AA)
    f = np.where(m[..., None] > 0, viv, dull)
    color_burst(f, P[0], P[1], r)
    if u > 0.3: sparkles(f, SC, P[0], P[1] - 300, 350 + 200 * u, t, n=8, size=70)
    return f

def h6(t, d):
    f, cam = bgb("bg-town-street", 1850, 1200, 1.3, 3)
    u = q(t)
    tkb = talkpose(SHOTS_T(t), ["V27"], 1.0)
    for i in range(3):
        kid(f, cam, i, 1750 + i * 190, 1760, s=2.6, bob=-abs(math.sin(u * 7 + i)) * 90, armL=(150, -20), armR=(150, -20))
    barber(f, cam, 2350, 1740, s=2.8, armR=(150, -10), armL=(140, -10), bob=-abs(math.sin(u * 5)) * 40)
    baker(f, cam, 1500, 1750, s=2.8, armL=(80, 120), armR=(80, 120), front=(True, True), lean=4 * math.sin(u * 3), tk=tkb)
    grade(f, "vivid"); return f

# Seq 9 — the hook and follow
def i1(t, d):
    u = q(t)
    f, cam = gate(1650 + 40 * t, 1250, 1.1, 2)
    # Viko running into the desert, getting smaller
    p = clamp(u / 2.2)
    viko(f, cam, lerp(1700, 2050, p), lerp(1640, 1180, p), s=2.6 * (1 - 0.8 * p), flip=1, mo=run(u * 2.6, 0.9), alpha=1 - clamp((p - 0.85) / 0.15))
    # Zago's black boot enters and crosses
    z = clamp((u - 2.0) / 1.8)
    if z > 0:
        zago(f, cam, lerp(1000, 1900, z), 1640, s=3.0, turn=1, flip=1, mo=walk(u * 1.6, 1.0))
    grade(f, "vivid"); return f

def i2(t, d):
    f, cam = bgb("bg-desert-noon", 1700, 1150, 1.6, 4)
    u = q(t)
    tk = talkpose(SHOTS_T(t), ["V28"], 1.3)
    viko(f, cam, 1700, 1780, s=3.3, armR=(150, -30), held=(SWORD, 70, -60, (0.5, 0.85)), front=(False, True), armL=(80 + 50 * math.sin(u * 8), 20), tk=tk)
    if u > 0.4:
        c = SH.follow_card("بخش بعدی")
        a = clamp((u - 0.4) / 0.25)
        blit(f, c, M3(W / 2 + 180 * (1 + YT), VY(330) + 40 * YT, 0, CK * 0.75 * (0.85 + 0.15 * a)) @ M3(-c.shape[1] / 2, -c.shape[0] / 2), a)
    grade(f, "vivid"); return f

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
                blit(f, sp, M3(W / 2 - sp.shape[1] / 2, (H - 130 if YT else 1330) - sp.shape[0] / 2), al)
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
    N = int(round(TOTAL * FPS)); step = 150; tmp = "/tmp/v4/chunks"; os.makedirs(tmp, exist_ok=True)
    work = [(i, min(N, i + step), f"{tmp}/c{i:06d}.mp4") for i in range(0, N, step)]
    with Pool(jobs) as pool:
        parts = []
        for j, pth in enumerate(pool.imap(render_chunk, work)):
            parts.append(pth); print("chunk", j + 1, "/", len(work), flush=True)
    with open(f"{tmp}/list.txt", "w") as fh:
        for pth in parts: fh.write(f"file '{pth}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt", "-c", "copy", out], check=True)
    print("done", out, round(TOTAL, 2))
