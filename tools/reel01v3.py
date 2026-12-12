#!/usr/bin/env python3
"""Episode 1 v3, reel 1 (54 shots, ~184 s) - follows docs/10-episode-01-shot-sound-sheet-v3.md shot by shot.
Usage: python3 tools/reel01v3.py out_silent.mp4 [--stills t1,t2,.. outdir] [--jobs N]
Characters are cut-out puppets (tools/rig2/puppet.py) animated per frame; motion is quantised to 12 fps
("on twos", Kotlas style) while the camera moves smoothly.
"""
import sys, os, math, subprocess, json
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "rig2"))
import numpy as np, cv2
import engine as E
from engine import W, H, FPS, M3, blit, Cam, clamp, ease, lerp, kf
from puppet import *
import puppet as PP
from bgs import render_bg, bg_size
import shapes as SH

ART = E.ART
def S(rel): return E.load_rgba(os.path.join(ART, rel))
SC = Cam(W / 2, H / 2, 1.0)          # screen-space camera (scene = screen)
PAPER = (222, 244, 252)              # BGR of a warm paper colour
NIGHT = (70, 40, 30)

# ------------------------------------------------------------------ timeline
DUR = [2, 4, 3, 4, 3, 2, 5, 3, 3, 1,  4, 4, 3, 2, 3, 3, 4, 3, 3, 4, 3, 5, 4, 3, 4, 4, 1,
       4, 4, 4, 3, 6, 3, 5, 3, 5, 3, 3, 3, 1,  4, 3, 3, 2, 2, 5, 4, 4, 5, 3, 4, 3, 3, 5]
assert len(DUR) == 54
START = np.concatenate([[0], np.cumsum(DUR)])
TOTAL = float(START[-1])

# spoken lines / reactions: id -> (shot, offset s). Durations come from the voice files (voice_dur.json).
VO = {"L1-01": (12, 1.2), "L1-02": (14, 0.5), "L1-03": (15, 1.0), "R1-02": (19, 1.5), "R1-01": (21, 0.6),
      "L1-04": (28, 0.3), "L1-05": (30, 0.9), "L1-06": (31, 0.8), "L1-07": (32, 0.3), "L1-08": (34, 0.3),
      "L1-09": (37, 0.7), "R1-05": (42, 0.4), "R1-06": (42, 0.9), "R1-07": (43, 0.6), "R1-10": (53, 0.3), "L1-10": (54, 1.1)}
SUB = {"L1-01": ["روزی می‌رم..."], "L1-02": ["کی؟"], "L1-03": ["به‌زودی."], "L1-04": ["سلام! من ویکو هستم.", "ماجراجو!"],
       "L1-05": ["ماجراجوی آینده، عزیزم."], "L1-06": ["...به‌زودی."], "L1-07": ["ماجراجوی به‌زودی!", "ماجراجوی به‌زودی!"],
       "L1-08": ["پدربزرگم همیشه می‌گفت روزی می‌رم.", "هیچ‌وقت نرفت."], "L1-09": ["...بیست دنیا؟"],
       "L1-10": ["برای دیدن بخش بعدی،", "فالو کنید!"]}
VDUR = json.load(open(os.environ.get("VDUR", "/tmp/v3/voice_dur.json"))) if os.path.exists(os.environ.get("VDUR", "/tmp/v3/voice_dur.json")) else {}
def vo_time(i):
    n, off = VO[i]; return START[n - 1] + off
def talking(t, ids):
    for i in ids:
        if i in VO and i in VDUR:
            a = vo_time(i)
            if a <= t <= a + VDUR[i]:
                return abs(math.sin((t - a) * 11)) * 3.0
    return 0.0

# ------------------------------------------------------------------ helpers
def q(t):  # animation on twos
    return math.floor(t * 12) / 12

def bg(name, cx, cy, z=1.0, sh=(0, 0)):
    cam = Cam(cx, cy, z, sh); return render_bg(name, cam), cam

def flat(col):
    f = np.zeros((H, W, 3), np.uint8); f[:] = col; return f

def put(f, cam, spr, x, y, h, rot=0, alpha=1.0, anc=(0.5, 0.5), sx=1.0):
    if isinstance(spr, str): spr = S(spr)
    k = h / spr.shape[0]
    blit(f, spr, cam.mat() @ M3(x, y, rot, k * sx, k) @ M3(-spr.shape[1] * anc[0], -spr.shape[0] * anc[1]), alpha)

def card(name, t, d, spin=40):
    """full-screen pattern card, slowly rotating + scale punch (cards are flat art from art/episode-01/v2)."""
    im = E.bg_image if False else None
    p = os.path.join(ART, "episode-01/v2", name + ".png")
    key = "card:" + name
    if key not in E._cache:
        c = cv2.imread(p); E._cache[key] = c
    c = E._cache[key]
    s = 2300 / min(c.shape[:2]) * (1.06 + 0.06 * math.sin(t * 3))
    ang = spin * (t - d / 2) / max(d, 1)
    M = cv2.getRotationMatrix2D((c.shape[1] / 2, c.shape[0] / 2), ang, s)
    M[0, 2] += W / 2 - c.shape[1] / 2; M[1, 2] += H / 2 - c.shape[0] / 2
    return cv2.warpAffine(c, M, (W, H), borderMode=cv2.BORDER_REFLECT)

def mark(f, cam, kind, x, y, size, t, t0, t1=99):
    if t < t0 or t > t1: return
    u = t - t0
    pop = min(1.0, u / 0.12) * (1 + 0.25 * math.exp(-u * 8) * math.sin(u * 40))
    if kind in ("!", "q", "spark", "drop", "dash"):
        E.draw_fx(f, cam, kind, x, y - 8 * math.sin(u * 6), size * pop, rot=6 * math.sin(u * 5))

def sparks(f, cam, x, y, r, t, n=5, size=60):
    for i in range(n):
        a = i / n * 2 * math.pi + t * 1.5
        E.draw_fx(f, cam, "spark", x + r * math.cos(a), y + r * 0.6 * math.sin(a), size * (0.7 + 0.3 * math.sin(t * 9 + i)))

def motion_lines(f, cam, x, y, length, n=4, ang=0, t=0):
    for i in range(n):
        yy = y + (i - n / 2) * 30
        E.draw_fx(f, cam, "dash", x - (i % 2) * 40, yy, 70, rot=ang, alpha=0.8)

def fly(f, cam, x, y, t):
    for k in range(2):
        px = x + 60 * math.sin(t * 5.3 + k * 2) + 30 * math.sin(t * 11 + k)
        py = y + 40 * math.sin(t * 6.7 + k) + 20 * math.cos(t * 13)
        cv2.circle(f, tuple(map(int, (cam.mat() @ np.array([px, py, 1]))[:2])), 5, (30, 30, 40), -1, cv2.LINE_AA)
        P = (cam.mat() @ np.array([px, py - 8, 1]))[:2]
        w = 9 + 5 * math.sin(t * 60)
        cv2.ellipse(f, (int(P[0]), int(P[1])), (int(w), 4), 0, 0, 360, (235, 235, 235), -1, cv2.LINE_AA)

def clouds(f, cam, t, y=300, speed=25, xs=(400, 1500, 2600), scale=1.0):
    for i, x0 in enumerate(xs):
        put(f, cam, SH.cloud(), x0 + speed * t + 40 * i, y + 60 * (i % 2), 170 * scale)

def subtitle(f, t):
    for i, lines in SUB.items():
        if i in VDUR:
            a = vo_time(i); E.draw_subtitle(f, lines, t, a - 0.05, a + VDUR[i] + 0.35, ycenter=1260)

PIECE_COLS = [(232, 80, 91, 255), (60, 141, 224, 255), (255, 205, 40, 255), (90, 190, 110, 255), (245, 140, 50, 255),
              (150, 90, 200, 255), (60, 200, 210, 255), (240, 120, 180, 255), (200, 60, 60, 255), (120, 200, 80, 255)]

# ------------------------------------------------------------------ shots (t = seconds inside shot, d = shot length)
def s1(t, d): return card("card-burst-rg", t, d, spin=90)

def s2(t, d):
    f, cam = bg("bg-legend-night", 1150 + 30 * t, 900, 1.0 + 0.02 * t)
    for i in range(14):
        x, y = 300 + (i * 397) % 2000, 150 + (i * 173) % 700
        a = 0.5 + 0.5 * math.sin(t * (2 + i % 3) + i)
        put(f, cam, SH.star((255, 240, 180, 255)), x, y, 26 + 14 * a, alpha=0.5 + 0.5 * a)
    put(f, cam, SH.cloud(), 500 + 90 * t, 780, 150, alpha=0.95)
    put(f, cam, SH.cloud(), 1600 - 60 * t, 1050, 110, alpha=0.9)
    return f

def _paper_bg():
    f = flat(PAPER)
    return f

def _drawn_path(t0, t1, t, pts):
    """portion of polyline drawn at time t"""
    u = clamp((t - t0) / (t1 - t0)); n = max(2, int(len(pts) * u))
    return pts[:n]

MOUNT = [(150, 1250), (300, 950), (420, 1100), (560, 820), (720, 1250)]
WAVE = [(130 + i * 25, 1450 + 40 * math.sin(i * 0.8)) for i in range(32)]
CASTLE = [(640, 1250), (640, 900), (690, 900), (690, 860), (740, 860), (740, 900), (800, 900), (800, 860), (850, 860), (850, 900), (900, 900), (900, 1250)]
TREE = [(860, 1250), (920, 1050), (980, 1250), (940, 1250), (940, 1320), (900, 1320), (900, 1250)]

def _poly(f, pts, col=E.INK, th=9, closed=False):
    if len(pts) < 2: return
    P = np.array([[int(x * 16), int(y * 16)] for x, y in pts], np.int32)
    cv2.polylines(f, [P], closed, col, th, cv2.LINE_AA, 4)

def s3(t, d):
    f = _paper_bg()
    pts = [(150 + i * 26, 1150 + 60 * math.sin(i * 0.35)) for i in range(32)]
    drawn = _drawn_path(0.2, 2.8, q(t), pts)
    _poly(f, drawn)
    x, y = drawn[-1]
    put(f, SC, "rig2/props/pencil.png", x, y, 120, rot=-35, anc=(0.98, 0.5))   # pencil tip follows the line
    return f

def s4(t, d):
    f = _paper_bg()
    for k, (shape, t0) in enumerate(((MOUNT, 0.0), (WAVE, 0.8), (CASTLE, 1.6), (TREE, 2.4))):
        if t < t0: continue
        u = clamp((t - t0) / 0.35); pop = ease(u) * (1 + 0.15 * math.exp(-(t - t0) * 6) * math.sin((t - t0) * 30))
        cx = np.mean([p[0] for p in shape]); by = max(p[1] for p in shape)
        lift = -60 * ease(clamp((t - t0 - 0.3) / 1.0))
        P = [(cx + (x - cx) * pop, by + (y - by) * pop + lift) for x, y in shape]
        _poly(f, P, th=10, closed=shape in (CASTLE, TREE))
    return f

def _line_hands(f, cx, cy, sway, spread=330):
    for side in (-1, 1):
        root = (cx + side * 520, 1950); hand = (cx + side * spread, cy + 160)
        mid = ((root[0] + hand[0]) / 2 + side * 80, (root[1] + hand[1]) / 2 + 40)
        _poly(f, [root, mid, hand], th=14)
        cv2.circle(f, (int(hand[0]), int(hand[1] + sway)), 34, E.INK, -1, cv2.LINE_AA)
        cv2.circle(f, (int(hand[0]), int(hand[1] + sway)), 28, (250, 250, 250), -1, cv2.LINE_AA)

def s5(t, d):
    f = flat((90, 50, 40))
    sway = 10 * math.sin(q(t) * 3)
    put(f, SC, "rig2/props/paper-map.png", 540, 900 + sway - 40 * ease(t / d), 290, rot=2 * math.sin(t * 2))
    _line_hands(f, 540, 900 - 40 * ease(t / d), sway, spread=440)
    return f

def s6(t, d):
    f = flat((90, 50, 40))
    spr = S("rig2/props/paper-map.png"); h, w = spr.shape[:2]
    rip = clamp((t - 0.35) / 0.5)
    for side in (0, 1):
        half = spr[:, :w // 2] if side == 0 else spr[:, w // 2:]
        dx = (-1 if side == 0 else 1) * 260 * ease(rip); rot = (-1 if side == 0 else 1) * 25 * ease(rip)
        put(f, SC, half, 540 + (-1 if side == 0 else 1) * 240 + dx, 880 + 120 * ease(rip), 290, rot=rot)
    if 0.3 < t < 1.2:
        put(f, SC, "rig2/fx/boom-y.png", 540, 880, 520 * (0.6 + 0.4 * clamp((t - 0.3) / 0.2)), alpha=1 - clamp((t - 0.9) / 0.3))
    return f

def s7(t, d):
    f, cam = bg("bg-legend-night", 1200, 900, 1.25 - 0.1 * t / d)
    for i in range(20):
        a = i / 20 * 2 * math.pi + 0.3
        r = 80 + 900 * ease(clamp(t / 4.0)) * (0.6 + 0.4 * ((i * 7) % 5) / 4)
        x, y = 1200 + r * math.cos(a), 900 + r * 0.75 * math.sin(a)
        put(f, cam, SH.torn_piece(PIECE_COLS[i % 10], i), x, y, 70 + 10 * (i % 3), rot=q(t) * (200 + 30 * i) * (1 if i % 2 else -1))
    return f

def s8(t, d):
    f = flat((95, 52, 32))
    for i in range(10):
        a = 0.5 + 0.5 * math.sin(t * 3 + i)
        put(f, SC, SH.star((255, 240, 180, 255)), 80 + i * 103, 200 + (i * 331) % 1100, 26, alpha=0.4 + 0.5 * a)
    y = 300 + 900 * ease(t / d)
    put(f, SC, SH.torn_piece(PIECE_COLS[3], 3), 540 + 120 * math.sin(t * 2.2), y, 260, rot=q(t) * 90)
    return f

def s9(t, d):
    f, cam = bg("bg-town-street-top", 1350, 1100, 1.1)
    u = clamp(t / 1.8)
    x, y = lerp(1100, 1220, u) + 60 * math.sin(t * 3) * (1 - u), lerp(300, 1350, ease(u))
    put(f, cam, SH.torn_piece(PIECE_COLS[3], 3), x, y, 80, rot=(1 - u) * q(t) * 160)
    if t > 1.8:
        for k in range(5):
            u2 = clamp((t - 1.8) / 0.6)
            put(f, cam, SH.cloud(), x + (k - 2) * 50 * u2, y + 10 - 20 * u2, 40, alpha=1 - u2)
    clouds(f, cam, t, y=150, speed=30, scale=0.6)
    return f

def s10(t, d): return card("card-zigzag-yb", t, d, spin=20)

def s11(t, d):
    f, cam = bg("bg-town-street", 1700, 1050, 0.62)
    clouds(f, cam, t, y=250, speed=30)
    tq = q(t)
    puppet(f, cam, BAKER, 1050, 1600, s=2.6, idle=1.5, seed=1, heldL=("rig2/baker/basket.png", 50, 0, (0.5, 0.1)), front=(True, False), armL=(-15, -40))
    puppet(f, cam, BARBER, 2350, 1600, s=2.6, idle=1.5, seed=2, held=("rig2/barber/scissors.png", 45, 15 * math.sin(tq * 9), (0.5, 0.15)), front=(False, True), armR=(-10, -30))
    fly(f, cam, 1500, 1150, t)
    return f

def _room(cx, cy, z, sh=(0, 0)):
    return bg("bg-room", cx, cy, z, sh)

def _grandpa_chair(f, cam, x, y, t, s=3.2, head_down=0.0, breath=1.0):
    rock = 2.5 * math.sin(t * 1.4)
    put(f, cam, SH.chair(), x + 10, y + 15, 125 * s, rot=rock, anc=(0.5, 0.9))
    puppet(f, cam, GRANDPA, x, y - 20 * s, s=s, sit=1.0, lean=rock, squash=1.0 + 0.012 * breath * math.sin(t * 2.4),
           head_rot=-6 * head_down, head_dy=6 * head_down, held=("rig2/grandpa/cane.png", 130, 4, (0.3, 0.06)),
           armR=(8, -30), front=(False, True), idle=0.6)

def s12(t, d):
    f, cam = _room(2350, 1000, 1.15 + 0.03 * t)
    _grandpa_chair(f, cam, 2250, 1560, t, head_down=0.0)
    return f

def s13(t, d):
    f, cam = _room(2150, 1050, 0.95)
    _grandpa_chair(f, cam, 2350, 1560, t)
    tq = q(t)
    puppet(f, cam, VIKO_KID, 1850, 1600, s=3.0, head_rot=8, lean=4, armL=(10, 10), armR=(14, 6), seed=3,
           bob=-1.5 * abs(math.sin(tq * 4)))
    return f

def s14(t, d):
    f, cam = _room(2050, 1150, 1.25)
    tq = q(t)
    jump = abs(math.sin(tq * 7)) * 14
    puppet(f, cam, VIKO_KID, 1950, 1600, s=3.2, bob=-jump, head_rot=10, armL=(60, 30), armR=(60, 30), squash=1 + 0.05 * math.sin(tq * 14))
    mark(f, cam, "q", 2060, 1060 - jump * 3, 90, t, 0.4)
    return f

def s15(t, d):
    f, cam = _room(2300, 1150, 1.3)
    _grandpa_chair(f, cam, 2250, 1560, t, head_down=ease(clamp((t - 0.5) / 1.5)))
    return f

def s16(t, d):
    f = card("card-checker", t, d, spin=10)
    for i in range(9):
        x = (i * 137 + 300 * t * (1 + i % 3)) % 1300 - 100
        y = 1700 - ((i * 211 + 380 * t) % 1900)
        put(f, SC, SH.page() if i % 2 == 0 else SH.leaf(), x, y, 150 if i % 2 == 0 else 70, rot=q(t) * 120 * (1 if i % 2 else -1) + i * 20)
    return f

def _gate(cx, cy, z, sh=(0, 0)):
    return bg("bg-town-gate-line", cx, cy, z, sh)

def s17(t, d):
    f, cam = _gate(1700, 1250, 1.15)
    tq = q(t)
    u = clamp(tq / 2.2)
    y = lerp(1820, 1640, ease(u))
    p = walk(tq * 2.0, 0.8) if u < 1 else {}
    foot = 0 if u < 1 else ease(clamp((tq - 2.3) / 0.4))
    if u >= 1: p = dict(legR=(-25 * foot, 5), footR=10 * foot)
    puppet(f, cam, VIKO_KID, 1650, y, s=2.8, **p)
    if t > 2.6:   # butterfly lands on the toe
        bu = clamp((t - 2.6) / 0.9)
        bx, by = lerp(2100, 1720, ease(bu)), lerp(1250, 1610, ease(bu)) - 40 * math.sin(bu * 6)
        put(f, cam, SH.butterfly(0.3 + 0.7 * abs(math.sin(t * (14 if bu < 1 else 3)))), bx, by, 60)
    return f

def s18(t, d):
    f, cam = _gate(1700, 1500, 1.7)
    tq = q(t)
    back = ease(clamp((tq - 1.6) / 0.6))
    puppet(f, cam, VIKO_KID, 1650, 1640, s=2.8, legR=(-25 * (1 - back), 5), footR=10 * (1 - back), head_rot=-4)
    bu = clamp((t - 0.6) / 1.2)
    put(f, cam, SH.butterfly(0.3 + 0.7 * abs(math.sin(t * (3 if bu == 0 else 14)))), 1720 + 500 * ease(bu), 1610 - 450 * ease(bu), 60)
    return f

def s19(t, d):
    f = card("card-diamonds", t, d, spin=10)
    tq = q(t)
    fall = ease(clamp((tq - 1.3) / 0.35))
    x = 300 + 260 * min(tq, 1.3)
    p = walk(tq * 2.2) if fall == 0 else dict(legL=(40, -30), legR=(60, -20), armL=(120, 20), armR=(120, 20))
    puppet(f, SC, VIKO_TEEN, x + 120 * fall, 1500 + 60 * fall, s=3.4, body_rot=-82 * fall, flip=-1 if False else 1, idle=0.5, **p)
    # untied shoelace
    if tq < 1.4:
        L = (cam_pt := None)
    if fall > 0.9:
        mark(f, SC, "spark", x + 120, 1270, 70, t, 1.65, 2.6)
        put(f, SC, SH.cloud(), x + 200, 1540, 90, alpha=1 - clamp((t - 1.65) / 0.8))
    return f

def s20(t, d):
    f, cam = _gate(1700, 1250, 1.05)
    tq = q(t)
    if tq < 1.8:
        u = tq / 1.8; puppet(f, cam, VIKO_TEEN, 1700, lerp(1850, 1660, u), s=2.6, **walk(tq * 2.0, 0.9))
    elif tq < 2.6:
        puppet(f, cam, VIKO_TEEN, 1700, 1660, s=2.6, head_rot=-8 + 6 * math.sin(tq * 3))
    else:
        u = (tq - 2.6) / 1.4; puppet(f, cam, VIKO_TEEN, 1700 + 60 * u, lerp(1660, 1900, u), s=2.6 + 0.4 * u, turn=0.6, flip=-1, **walk(tq * 2.0, 0.9))
    return f

def s21(t, d):
    f = card("card-circles", t, d, spin=6)
    put(f, SC, SH.bed(), 540, 1150, 380 * 1.3)
    breath = max(0.0, 1 - t / 2.0)
    b = S("rig2/grandpa/head.png")
    put(f, SC, b, 420, 1040 - 6 * breath * math.sin(t * 3), 95, rot=-80)
    put(f, SC, "rig2/grandpa/hat.png", 360, 1050, 85, rot=-80)
    put(f, SC, SH.bed() if False else SH.cloud(), 540, 1110 - 4 * breath * math.sin(t * 3), 1, alpha=0)  # (blanket rise is in the bed sprite)
    return f

def s22(t, d):
    f = flat((170, 205, 230))
    put(f, SC, SH.tabletop(1400), 540, 1500, 520)
    u = clamp(t / 0.6)
    boing = 1 + 0.12 * math.exp(-t * 3) * math.sin(t * 22)
    put(f, SC, "rig2/props/trunk-open.png", 540, 1260, 640 * ease(u) * boing, anc=(0.5, 0.85))
    if t > 1.2:
        sparks(f, SC, 540, 1000, 300, t, n=6, size=50)
    if t > 2.0:
        pu = ease(clamp((t - 2.0) / 0.8))
        put(f, SC, "rig2/props/paper-torn.png", 700, 1050 - 180 * pu, 160, rot=-10 + 10 * pu, alpha=pu)
    return f

def s23(t, d):
    f, cam = _room(2600, 1050, 1.0)
    put(f, cam, "rig2/props/trunk-open.png", 2700, 1265, 260, anc=(0.5, 0.85))
    tq = q(t)
    reach = ease(clamp(tq / 1.0)); lift = ease(clamp((tq - 1.2) / 1.2))
    hat_y = lerp(-20, 0, lift)
    if lift < 1:
        armR = (lerp(20, 60, reach) + 90 * lift, lerp(10, 40, reach) - 40 * lift)
        hx = lerp(2690, 2400, lift); hy = lerp(1190, 1650 - 226 * 2.9 - 40, lift) - 120 * math.sin(math.pi * lift)
        puppet(f, cam, VIKO, 2380, 1650, s=2.9, hat_on=False, armR=armR, front=(False, True), head_rot=6)
        put(f, cam, "rig/viko/hat.png", hx, hy, 120 * 1.0)
    else:
        puppet(f, cam, VIKO, 2380, 1650, s=2.9, armR=(150 - 40 * clamp(tq - 2.4), 30), hat=(0, -12 * math.exp(-(tq - 2.4) * 6), 0, 1))
        if tq < 3.2: sparks(f, cam, 2380, 950, 160, t, n=4, size=45)
    return f

def s24(t, d):
    f, cam = _room(2380, 980, 2.6)
    tq = q(t)
    u = ease(clamp(tq / 1.4))
    puppet(f, cam, VIKO, 2380, 1650, s=2.9, hat=(0, -60 * (1 - ease(clamp((tq - 1.6) / 0.5))), 0, 1), armR=(160, 40), idle=0.3)
    put(f, cam, "rig2/props/paper-torn.png", lerp(2560, 2440, u), lerp(980, 1000, u), 48, rot=-12)
    return f

def s25(t, d):
    f, cam = _gate(1700, 1300, 1.1)
    tq = q(t)
    season = int(t / 1.0) % 4
    tint = [(255, 255, 255), (200, 240, 255), (180, 220, 255), (210, 230, 250)][season]
    if season == 0:   # snow
        for i in range(40):
            x = (i * 97 + 30 * t) % 3400; y = (i * 151 + 300 * t) % 1900
            cv2.circle(f, tuple(map(int, (cam.mat() @ np.array([x, y, 1]))[:2])), 7, (255, 255, 255), -1, cv2.LINE_AA)
    if season == 3:   # leaves
        for i in range(10):
            put(f, cam, SH.leaf(), (i * 211 + 200 * t) % 3000 + 200, (i * 173 + 350 * t) % 1700, 50, rot=t * 200 + i * 40)
    step = math.sin(tq * math.pi * 2)    # one step forward, one back, every second
    puppet(f, cam, VIKO, 1700, 1650 - 60 * max(0, step), s=2.6, legR=(-20 * max(0, step), 10), legL=(20 * max(0, -step), 0))
    return f

def _kids(f, cam, xs, y, s, t, laugh=True, run=False, circle=None):
    for i, x in enumerate(xs):
        if circle:
            cx, cy, r, sp = circle; a = t * sp + i * 2 * math.pi / len(xs)
            x, yy = cx + r * math.cos(a), cy + r * 0.25 * math.sin(a)
            puppet(f, cam, kid_def(i), x, yy, s=s, flip=1 if math.sin(a) < 0 else -1, turn=0.7, seed=i, **PP.run(q(t) * 2.5 + i * 0.3, 0.8))
        else:
            j = abs(math.sin(q(t) * 6 + i)) * 10 if laugh else 0
            puppet(f, cam, kid_def(i), x, y, s=s, bob=-j, lean=8 * math.sin(q(t) * 8 + i), armL=(40, 40), armR=(40, 40), seed=i)

def _crow(f, cam, x, y, h, t, laughing=False):
    flap = abs(math.sin(q(t) * (9 if laughing else 1.5)))
    put(f, cam, SH.crow(flap if laughing else 0.0), x, y - (8 * flap if laughing else 0), h, anc=(0.5, 1.0), rot=6 * math.sin(q(t) * 8) if laughing else 0)

def s26(t, d):
    f, cam = bg("bg-town-street", 1750, 1150, 0.75)
    _kids(f, cam, [1820, 1960, 2100, 2240], 1600, 2.4, t)
    put(f, cam, SH.fence(800), 2030, 1640, 280, anc=(0.5, 1.0))
    _crow(f, cam, 2300, 1385, 140, t, laughing=True)
    puppet(f, cam, VIKO, 1300, 1720, s=2.7, head_rot=-6, armL=(5, 0), armR=(5, 0))
    mark(f, cam, "spark", 1310, 950, 110, t, 1.0)
    return f

def s27(t, d): return card("card-stripes-ob", t, d, spin=20)

def s28(t, d):
    f, cam = bg("bg-town-street", 1700, 900, 1.45)   # low angle: horizon low, Viko big
    tq = q(t)
    tk = talking(START[27] + t, ["L1-04"])
    chest = ease(clamp((tq - 2.0) / 0.4))
    puppet(f, cam, VIKO, 1700, 1720, s=3.6, head_dy=-tk, squash=1 + 0.04 * chest, lean=-4 * chest,
           armR=(150, 20) if tq < 1.6 else (60 - 40 * chest, -100 * chest), armL=(30 + 20 * chest, -100 * chest),
           hat=(0, -25 * ease(clamp((tq - 0.3) / 0.3)) * (1 - ease(clamp((tq - 1.4) / 0.3))), 0, 1))
    if t > 2.3: sparks(f, cam, 1700, 900, 240, t, n=5, size=55)
    return f

def s29(t, d):
    f, cam = bg("bg-town-street", 1500 + 60 * t, 1150, 0.8)
    x = -200 + 900 * t
    put(f, cam, SH.tumbleweed(), x + 800, 1650 - abs(math.sin(t * 5)) * 50, 130, rot=t * 300)
    puppet(f, cam, VIKO, 2050, 1700, s=2.3, armL=(70, 10), armR=(70, 10), head_rot=10 * math.sin(q(t) * 2))
    clouds(f, cam, t, y=250, speed=20)
    return f

def s30(t, d):
    f, cam = bg("bg-town-street", 1700, 1150, 1.0)
    tq = q(t)
    puppet(f, cam, VIKO, 1450, 1720, s=2.9, head_rot=8, armL=(15, 10), armR=(15, 10))
    bx = lerp(2400, 1050, tq / d)
    puppet(f, cam, BAKER, bx, 1760, s=3.0, turn=0.8, flip=-1, front=(True, True), armL=(-20, -60), armR=(-20, -60),
           held=("rig2/baker/basket.png", 60, 0, (0.5, 0.15)), **{k: v for k, v in walk(tq * 1.6, 0.7).items() if k.startswith("leg") or k in ("bob", "footL", "footR")})
    return f

def s31(t, d):
    f, cam = bg("bg-town-street", 1450, 1000, 2.1)
    tq = q(t)
    hand = ease(clamp((tq - 0.4) / 0.6))
    puppet(f, cam, VIKO, 1450, 1720, s=2.9, head_rot=-14 * hand, head_dy=4 * hand, lean=3 * hand,
           armR=(lerp(10, 150, hand), lerp(5, 40, hand)), hat=(0, 6 * hand, -6 * hand, 1), squash=1 - 0.03 * hand)
    return f

def s32(t, d):
    f, cam = bg("bg-town-street", 1750, 1150, 0.78)
    tq = q(t)
    snip = 18 * math.sin(tq * 14)
    puppet(f, cam, BARBER, 2600, 1620, s=2.6, held=("rig2/barber/scissors.png", 50, snip, (0.5, 0.15)), front=(False, True), armR=(30 + 10 * math.sin(tq * 14), -30))
    puppet(f, cam, VIKO, 1700, 1700, s=2.7, head_rot=-10, armL=(5, 0), armR=(5, 0), squash=0.97)
    _kids(f, cam, [0, 0, 0, 0], 0, 2.3, t, circle=(1700, 1720, 420, 2.4))
    return f

def _saloon(cx, cy, z, sh=(0, 0)):
    return bg("bg-saloon-wide", cx, cy, z, sh)

def _crowd(f, cam, t, under=0.0, idx=range(5)):
    spots = [(700, 1700), (1100, 1640), (2900, 1650), (3150, 1720), (2600, 1760)]
    for i in idx:
        x, y = spots[i]
        u = clamp(under * 5 - i * 0.6)
        puppet(f, cam, crowd_def(i), x, y + 160 * ease(u), s=2.1, squash=1 - 0.3 * ease(u), seed=i, armL=(20 + 60 * u, 30), armR=(20 + 60 * u, 30))

def s33(t, d):
    f, cam = _saloon(1700, 1150, 0.78)
    _crowd(f, cam, t)
    tq = q(t)
    if tq < 1.6:
        puppet(f, cam, VIKO, lerp(1300, 1700, tq / 1.6), 1700, s=2.6, turn=0.7, **walk(tq * 1.8))
    else:
        sit = ease(clamp((tq - 1.6) / 0.5))
        puppet(f, cam, VIKO, 1700, 1700 - 10 * sit, s=2.6, sit=sit * 0.9, squash=1 - 0.05 * math.sin(clamp(tq - 2.1) * math.pi))
    return f

def s34(t, d):
    f, cam = bg("bg-saloon-table", 1706, 900, 1.25)
    tk = talking(START[33] + t, ["L1-08"])
    puppet(f, cam, VIKO, 1706, 1380, s=2.9, head_dy=-tk, head_rot=3 * math.sin(t * 1.3), armL=(40, 60), armR=(40, 60), idle=0.8)
    put(f, cam, SH.tabletop(1400), 1706, 1400, 360, anc=(0.5, 0.15))
    return f

def s35(t, d):
    f, cam = bg("bg-saloon-table", 1706, 860, 3.0)
    tq = q(t)
    u = ease(clamp((tq - 0.4) / 1.4))
    puppet(f, cam, VIKO, 1706, 1380, s=2.9, idle=0.4)
    put(f, cam, "rig2/props/paper-torn.png", lerp(1760, 1900, u), lerp(745, 860, u), 48, rot=-12 + 20 * u)
    P = cam.mat() @ np.array([lerp(1790, 1930, u), lerp(760, 875, u), 1])
    cv2.circle(f, (int(P[0]), int(P[1])), 50, E.INK, -1, cv2.LINE_AA); cv2.circle(f, (int(P[0]), int(P[1])), 42, (250, 250, 250), -1, cv2.LINE_AA)
    return f

MAP_CIRCLES = [(0.13 + i * 0.083, 0.23) for i in range(10)] + [(0.13 + i * 0.083, 0.75) for i in range(10)]
def s36(t, d):
    f = flat((60, 90, 140))
    spr = S("rig2/props/paper-map.png"); h, w = spr.shape[:2]
    u = ease(clamp(t / 0.8))
    H_ = 300; W_ = H_ * w / h
    put(f, SC, spr, 540, 900, H_, sx=max(0.05, u), rot=-90 if False else 0)
    # the map is wide: rotate the whole close-up 90 degrees so it fills the vertical frame
    f = cv2.rotate(f, cv2.ROTATE_90_CLOCKWISE) if False else f
    if t > 0.9:
        for i, (cx, cy) in enumerate(MAP_CIRCLES):
            ti = 0.9 + i * 0.18
            if t < ti: continue
            a = clamp((t - ti) / 0.25)
            x = 540 + (cx - 0.5) * W_; y = 900 + (cy - 0.5) * H_
            cv2.circle(f, (int(x), int(y)), int(10 + 14 * a), (60, 205, 255), 4, cv2.LINE_AA)
    return f

def s37(t, d):
    f, cam = bg("bg-saloon-table", 1706, 950, 1.6)
    tk = talking(START[36] + t, ["L1-09"])
    puppet(f, cam, VIKO, 1706, 1380, s=2.9, head_dy=-tk - 6 * ease(clamp(t / 0.3)), lean=-3, armL=(50, 70), armR=(50, 70),
           heldL=("rig2/props/paper-map.png", 40, 0, (0.5, 0.5)), idle=0.6)
    put(f, cam, SH.tabletop(1400), 1706, 1400, 360, anc=(0.5, 0.15))
    mark(f, cam, "!", 1706, 620, 140, t, 0.3)
    return f

def s38(t, d):
    sh = (10 * math.sin(t * 40) * math.exp(-t * 1.2), 6 * math.cos(t * 37) * math.exp(-t * 1.2))
    f, cam = _saloon(2300, 1100, 0.85, sh)
    _crowd(f, cam, t)
    puppet(f, cam, VIKO, 1700, 1700, s=2.6, sit=0.9, head_rot=-20, idle=0.4)
    # flat dark shadow spreading in from the door (no gradient: one flat colour, semi-transparent)
    u = ease(clamp(t / 1.8))
    door = cam.mat() @ np.array([2730, 700, 1]); fl = cam.mat() @ np.array([2730, 1900, 1])
    P = np.array([[door[0] - 120, door[1]], [door[0] + 120, door[1]], [fl[0] + 900 * u, fl[1]], [fl[0] - 900 * u, fl[1]]], np.int32)
    ov = f.copy(); cv2.fillPoly(ov, [P], (40, 25, 30)); f[:] = cv2.addWeighted(ov, 0.55 * u, f, 1 - 0.55 * u, 0)
    return f

def s39(t, d):
    f, cam = _saloon(2730, 520, 2.2)
    u = ease(clamp(t / 1.0))
    put(f, cam, SH.shadow_hat(), 2730, 560 + 60 * (1 - u), 240, alpha=0.75 * u)
    return f

def s40(t, d): return card("card-swirl-bo", t, d, spin=60)

def _zago(f, cam, x, y, s, t, walking=True, angry=0.0, **kw):
    tq = q(t)
    p = walk(tq * 1.3, 1.0) if walking else {}
    p.update(kw)
    puppet(f, cam, ZAGO, x, y, s=s, lean=p.pop("lean", 0) + 4 * angry * math.sin(tq * 20), **p)

def s41(t, d):
    f, cam = _saloon(2500, 900, 1.15 - 0.05 * t)   # low angle
    tq = q(t)
    x = lerp(2900, 2400, tq / d)
    _zago(f, cam, x, 1780, 4.2, t, bob=-3 * abs(math.sin(tq * 4)))
    return f

def s42(t, d):
    f, cam = _saloon(1500, 1250, 1.1)
    _crowd(f, cam, t, under=t / 1.5, idx=(0, 1))
    put(f, cam, SH.tabletop(900), 900, 1850, 320, anc=(0.5, 0.2))
    return f

def s43(t, d):
    f = flat((70, 45, 40))
    put(f, SC, SH.tabletop(1600), 540, 120, 700, anc=(0.5, 0.75))
    shiver = 3 * math.sin(t * 40)
    puppet(f, SC, VIKO, 540 + shiver, 1650, s=3.4, sit=1.0, squash=0.92, head_rot=-8, armL=(70, 90), armR=(70, 90),
           heldL=("rig2/props/paper-map.png", 50, 0, (0.5, 0.5)), front=(True, True), idle=0.4)
    mark(f, SC, "drop", 760, 820, 70, t, 0.5)
    return f

def s44(t, d):
    f = flat((70, 45, 40))
    put(f, SC, "rig2/props/paper-map.png", 420, 1150, 160, rot=-8)
    u = ease(clamp(t / d))
    hx, hy = lerp(1250, 640, u), lerp(700, 1020, u)
    _poly(f, [(1300, 500), (lerp(1300, 900, u), lerp(650, 850, u)), (hx, hy)], th=22)
    cv2.circle(f, (int(hx), int(hy)), 60, E.INK, -1, cv2.LINE_AA); cv2.circle(f, (int(hx), int(hy)), 51, (250, 250, 250), -1, cv2.LINE_AA)
    return f

def s45(t, d):
    f = flat((70, 45, 40))
    u = ease(clamp(t / 0.35))
    hx, hy = lerp(520, 1250, u), lerp(1130, 500, u)
    put(f, SC, "rig2/props/paper-map.png", hx - 60, hy, 160, rot=-8 - 30 * u)
    _poly(f, [(1300, 300), (lerp(900, 1300, u), lerp(850, 450, u)), (hx, hy)], th=22)
    cv2.circle(f, (int(hx), int(hy)), 60, E.INK, -1, cv2.LINE_AA); cv2.circle(f, (int(hx), int(hy)), 51, (250, 250, 250), -1, cv2.LINE_AA)
    if 0.1 < t < 1.2:
        for i in range(4):
            E.draw_fx(f, SC, "dash", 700 + i * 60, 1000 - i * 90, 120, rot=-40, alpha=1 - clamp((t - 0.6) / 0.6))
    return f

def s46(t, d):
    f = flat((200, 220, 235))
    k = min(7, int(q(t) / (d / 8)))
    put(f, SC, "rig2/props/ink-%d.png" % k, 540, 950, 860, rot=-3)
    for side, (hx, hy) in ((1, (300, 1220)),):   # Zago's hand holding the corner
        cv2.circle(f, (hx, hy), 60, E.INK, -1, cv2.LINE_AA); cv2.circle(f, (hx, hy), 51, (250, 250, 250), -1, cv2.LINE_AA)
        _poly(f, [(hx, hy), (150, 1500), (-50, 1700)], th=22)
    return f

def s47(t, d):
    f, cam = _saloon(2300, 1150, 1.1, (6 * math.sin(t * 30), 0))
    tq = q(t)
    crumple = ease(clamp((tq - 0.6) / 1.0))
    held = ("rig2/props/paper-blank.png", 50, 0, (0.5, 0.5)) if crumple < 0.5 else ("rig2/props/paper-ball.png", 40, 0, (0.5, 0.5))
    _zago(f, cam, 2300, 1750, 3.6, t, walking=False, angry=1.0, armL=(70 + 20 * math.sin(tq * 16), 60), armR=(70 - 20 * math.sin(tq * 16), 60),
          held=held, front=(True, True), squash=1 + 0.04 * math.sin(tq * 16))
    for i in range(3):
        mark(f, cam, "spark", 2150 + i * 160, 960 - 40 * (i % 2), 80, t, 0.4 + i * 0.2)
    return f

def s48(t, d):
    f, cam = bg("bg-town-street", 1300 + 120 * t, 1150, 0.9)
    u = clamp(t / 0.8)
    x = lerp(700, 1150, u) + max(0, t - 0.8) * 500
    y = lerp(1450, 1500, u) - 160 * max(0, t - 0.8) - 60 * math.sin(t * 6) * max(0, t - 0.8)
    if t < 1.4:
        put(f, cam, "rig2/props/paper-ball.png", x, y, 60, rot=t * 400)
    else:
        put(f, cam, "rig2/props/paper-blank.png", x, y, 90, rot=20 * math.sin(t * 9), sx=0.6 + 0.4 * abs(math.sin(t * 7)))
        E.draw_fx(f, cam, "dash", x - 120, y + 20, 90, alpha=0.8)
    return f

def s49(t, d):
    tq = q(t)
    vx = lerp(800, 2400, tq / d)
    f, cam = bg("bg-town-street", vx + 200, 1150, 0.95)
    _kids(f, cam, [2700, 2830, 2960], 1580, 2.2, t, laugh=False)
    _crow(f, cam, 3050, 1380, 120, t, laughing=False)
    puppet(f, cam, VIKO, vx, 1720, s=2.7, turn=0.75, **PP.run(tq * 2.4))
    E.draw_fx(f, cam, "dash", vx - 200, 1500, 90, alpha=0.8); E.draw_fx(f, cam, "dash", vx - 240, 1560, 70, alpha=0.8)
    put(f, cam, "rig2/props/paper-blank.png", vx + 500 + 60 * math.sin(t * 3), 1100 - 60 * math.sin(t * 2), 80, rot=20 * math.sin(t * 6))
    return f

def s50(t, d):
    f, cam = _gate(1700, 1250, 1.0)
    u = t / d
    put(f, cam, "rig2/props/paper-blank.png", lerp(1550, 1850, u), lerp(1700, 1100, u) - 80 * math.sin(u * 6), 80, rot=30 * math.sin(t * 7), sx=0.6 + 0.4 * abs(math.sin(t * 6)))
    return f

def s51(t, d):
    f, cam = _gate(1700, 1450, 3.0)
    tq = q(t)
    tap = 0 if tq < 1.6 else abs(math.sin((tq - 1.6) * 6)) * 8
    puppet(f, cam, VIKO, 1700, 1520, s=2.9, legR=(-10, 6), footR=-tap, idle=0.3)
    return f

def s52(t, d):
    f, cam = _gate(1450 + 180 * t, 1250, 1.0)
    tq = q(t)
    jump = clamp((tq - 0.5) / 1.4)
    y = 1700 - 300 * math.sin(math.pi * jump) - 240 * jump
    puppet(f, cam, VIKO, lerp(1550, 2100, jump), y, s=2.6 * (1 - 0.15 * jump), legL=(40 * math.sin(math.pi * jump), -60 * math.sin(math.pi * jump)),
           legR=(-30 * math.sin(math.pi * jump), -50 * math.sin(math.pi * jump)), armL=(150 * math.sin(math.pi * jump), 0), armR=(150 * math.sin(math.pi * jump), 0))
    return f

def s53(t, d):
    f = card("card-swirl-rainbow", t, d, spin=180)
    for i, nm in enumerate(["boom-y", "boom-r", "boom-o", "boom-y2", "boom-r2", "boom-o2"]):
        u = clamp((t - i * 0.12) / 0.4)
        if u <= 0: continue
        a = i * 1.05
        put(f, SC, "rig2/fx/%s.png" % nm, 540 + 330 * math.cos(a) * u, 960 + 450 * math.sin(a) * u, 300 * (0.3 + u) * (1 - 0.3 * clamp(t - 1.5)), rot=t * 40)
    z = 1.4 - 0.7 * ease(clamp(t / 1.0))
    puppet(f, SC, VIKO, 540, 1150, s=2.9 * z, body_rot=q(t) * 360, armL=(150, 0), armR=(150, 0), legL=(30, -40), legR=(-30, -40))
    return f

def s54(t, d):
    f, cam = bg("bg-desert-noon", 1706 + 40 * t, 1000, 1.0)
    clouds(f, cam, t, y=500, speed=60)
    tq = q(t)
    tk = talking(START[53] + t, ["L1-10"])
    z = 0.8 + 0.25 * ease(clamp(t / 1.2))
    puppet(f, cam, VIKO, 1706 + 40 * t, 1560 + 30 * math.sin(t * 2), s=3.0 * z, head_dy=-tk, body_rot=12 * math.sin(tq * 3),
           armL=(150 + 20 * math.sin(tq * 9), 10), armR=(130 + 30 * math.sin(tq * 9 + 1), -60), legL=(40, -60), legR=(-20, -40))
    E.draw_fx(f, cam, "dash", 1706 + 40 * t - 300, 1300, 100, rot=90, alpha=0.7)
    if t > 0.9:
        u = ease(clamp((t - 0.9) / 0.4))
        c = SH.follow_card("بخش بعدی")
        blit(f, c, M3(560, 420, 0, 0.9 * u * (1 + 0.04 * math.sin(t * 6))) @ M3(-c.shape[1] / 2, -c.shape[0] / 2))
        E.draw_fx(f, SC, "arrow", 820 + 15 * math.sin(t * 8), 560, 90, rot=30)
    return f

SHOTS = [globals()["s%d" % (i + 1)] for i in range(54)]

def render(i):
    t = i / FPS
    E.IDLE_T = t
    k = int(np.searchsorted(START, t, side="right") - 1); k = min(k, 53)
    tl = t - START[k]
    f = SHOTS[k](tl, DUR[k])
    if f.shape != (H, W, 3): f = cv2.resize(f, (W, H))
    subtitle(f, t)
    return f

def render_chunk(ab):
    a, b = ab
    return b"".join(render(i).tobytes() for i in range(a, b))

if __name__ == "__main__":
    args = sys.argv[1:]
    if "--stills" in args:
        j = args.index("--stills"); ts = [float(x) for x in args[j + 1].split(",")]
        od = args[j + 2]; os.makedirs(od, exist_ok=True)
        for t in ts:
            cv2.imwrite(f"{od}/s{t:07.2f}.png", render(int(round(t * FPS))))
        sys.exit(0)
    out = args[0]
    n = int(TOTAL * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    chunks = [(a, min(n, a + 30)) for a in range(0, n, 30)]
    with Pool(4) as pool:
        for k, data in enumerate(pool.imap(render_chunk, chunks)):
            p.stdin.write(data)
            if k % 20 == 0: print("chunk", k, "/", len(chunks), flush=True)
    p.stdin.close(); p.wait(); print("done", out, TOTAL)
