"""rig3 part-3 cast and props, all from separate jointed parts (bible rule 15), flat fill + thin brown ink, faceless.

shark():  body, white belly, dorsal fin, 2 pectoral fins (flap), tail in 2 pieces (peduncle + forked fin, wags with lag),
          lower jaw as a separate hinged piece (mouth opens, teeth), optional fin-only mode (just the fin above water).
monkey(): head (cream face disc, ears), torso, belly patch, 2 arms x (upper, fore, hand), 2 legs x (thigh, shin, foot),
          tail in 7 segments (follows through with lag). Can wear / hold a loose hat (Viko's, stolen).
liana():  vine in N segments hanging from a pivot, pendulum swing with per-segment lag, leaves on the joints.
props:    loose_hat (any rig3 hat as a separate piece: Zago's black hat that gets swallowed, Viko's hat the monkeys steal),
          plank (the pirates' board), mast (whole or broken in two), banana, eraser (pink), rope coil.
Local units: +x = facing direction, up negative.
"""
import math
import numpy as np
from biped import Pen, hexc, shade, rot, ellipse_pts, chain, INK, draw_hat
from beasts import capsule, T
import engine as E

SHARK, SHARK_D, BELLY, MOUTH, TOOTH = hexc("#5F86A6"), hexc("#4D7090"), hexc("#F4F0E6"), hexc("#5A2430"), (250, 250, 250)
MONK, MONK_D, FACE = hexc("#B7672C"), hexc("#995424"), hexc("#F3CB8E")
WOOD, WOOD_D, VINE, LEAF = hexc("#B97A43"), hexc("#8E5A2E"), hexc("#3F8A3A"), hexc("#5DB04A")


def _M(cam, X, Y, s, flip, r=0.0, sx=1.0):
    return cam.mat() @ E.M3(X, Y, r * flip, s * flip * sx, s)


# ================================================================== SHARK
_U = np.linspace(0, 1, 26)
_TOP = [(-150 + 312 * u, -(7 + 50 * math.sin(math.pi * u ** 0.85) ** 0.9)) for u in _U]
_BOT = [(-150 + 312 * u, 7 + 34 * math.sin(math.pi * u ** 0.78) ** 0.9) for u in _U]
BODY = _TOP + _BOT[::-1]
BELLY_P = [(x, y * 0.25 + 4) for x, y in _BOT[3:-1]] + [(x, y) for x, y in _BOT[3:-1]][::-1]
def shark(f, cam, X, Y, s=1.0, flip=1, t=0.0, mouth=0.0, pitch=0.0, wag=1.0, fin_only=False, view="s", squash=0.0, tint=None):
    """X, Y = body centre. mouth 0..1 opens the separate jaw. pitch = head up (deg, negative = up)."""
    c = (lambda col: col) if tint is None else (lambda col: tuple(int(v * tint) for v in col))
    sx = 0.82 if view == "q" else 1.0
    M = _M(cam, X, Y, s * (1 + 0.06 * squash), flip, pitch, sx) @ E.M3(0, 0, 0, 1, 1 - 0.1 * squash)
    pen = Pen(f, M, 4.0 * s * cam.z)
    ph = t * 5.5
    if fin_only:                                  # dorsal fin cutting the water
        fin = [(-40, 0), (-14, -70), (6, -92), (14, -80), (30, 0)]
        pen.poly(T(fin, (0, 0), 6 * math.sin(ph * 0.5)), c(SHARK))
        pen.poly([(-38, 0), (-14, -66), (-6, -40), (-10, 0)], c(SHARK_D), ink=False)
        return
    a_t = 18 * wag * math.sin(ph)                 # tail swing; fin piece lags the peduncle
    ped = T([(6, -16), (-58, -9), (-58, 9), (6, 16)], (-140, 0), a_t * 0.5)
    root = T([(-62, 0)], (-140, 0), a_t * 0.5)[0]
    fork = T([(14, -10), (-8, -40), (-36, -84), (-4, -74), (24, -32), (28, 0), (24, 24), (-6, 62), (-30, 66), (-6, 30), (14, 8)], root, a_t * 0.6 + 10 * wag * math.sin(ph - 0.9))
    # far pectoral fin (3/4 view)
    flap = 14 * math.sin(ph * 0.8)
    PEC = [(6, -8), (-10, 24), (-44, 60), (-50, 30), (-36, 6), (-22, -8)]
    if view == "q": pen.poly(T(PEC, (64, 24), -14 - flap), c(shade(SHARK, 0.8)))
    pen.poly(fork, c(SHARK)); pen.poly(ped, c(SHARK))
    # dorsal fin (separate, slight lag)
    pen.poly(T([(-36, 0), (-20, -60), (-6, -76), (4, -66), (30, 0)], (10, -48), -4 * math.sin(ph - 0.6)), c(SHARK))
    # body + belly
    pen.poly(BODY, c(SHARK))
    pen.poly(BELLY_P, c(BELLY), ink=False)
    pen.poly([(x, y * 0.25 + 4) for x, y in _BOT[3:-1]], None, closed=False)
    # gill lines (no eyes, no face)
    for k in range(3): pen.poly([(66 - k * 12, -22), (60 - k * 12, 4)], None, closed=False)
    # separate lower jaw, hinged at (96, 20)
    ja = 34 * mouth
    if mouth > 0.02:
        pen.poly([(98, 12), (160, 4), (158, 14), (100, 26)], c(MOUTH), ink=False)
        for k in range(5): pen.poly([(104 + k * 11, 8 - k * 0.6), (110 + k * 11, 18), (116 + k * 11, 8 - k * 0.6)], c(TOOTH))
    jaw = T([(0, 0), (58, -12), (60, -4), (40, 10), (0, 12)], (96, 20), ja)
    pen.poly(jaw, c(BELLY))
    if mouth > 0.02:
        for k in range(4):
            b = T([(10 + k * 11, -2), (16 + k * 11, -12), (22 + k * 11, -3)], (96, 20), ja); pen.poly(b, c(TOOTH))
    # near pectoral fin
    pen.poly(T(PEC, (40, 30), flap), c(SHARK))


def water_front(f, cam, x0, x1, y, t, col=(150, 96, 40), a=0.92, amp=14, lam=260, depth=500):
    """a band of sea drawn IN FRONT (hides what is below the water line), with a moving wavy top edge and a white crest"""
    import cv2
    xs = np.linspace(x0, x1, 80)
    top = [(x, y + amp * math.sin(x / lam * 2 * math.pi + t * 3)) for x in xs]
    poly = top + [(x1, y + depth), (x0, y + depth)]
    M = cam.mat()
    Q = np.array([(M @ np.array([p[0], p[1], 1]))[:2] for p in poly], np.float32)
    ov = f.copy(); cv2.fillPoly(ov, [np.round(Q * 16).astype(np.int32)], col, cv2.LINE_AA, 4)
    f[:] = cv2.addWeighted(ov, a, f, 1 - a, 0)
    crest = np.array([(M @ np.array([p[0], p[1], 1]))[:2] for p in top], np.float32)
    cv2.polylines(f, [np.round(crest * 16).astype(np.int32)], False, (250, 245, 240), max(2, int(6 * cam.z)), cv2.LINE_AA, 4)


# ================================================================== MONKEY
def monkey(f, cam, X, Y, s=1.0, flip=1, t=0.0, pose=None, boss=False, hat=None, held=None, view="q", tint=None):
    """pose keys: rot, dy, head, armN/armF (shoulder, elbow), legN/legF (hip, knee), tail (curl 0..1), sq, hang (upside down)."""
    p = pose or {}
    c = (lambda col: col) if tint is None else (lambda col: tuple(int(v * tint) for v in col))
    k = 1.25 if boss else 1.0
    sq = p.get("sq", 1.0)
    M = _M(cam, X, Y + p.get("dy", 0) * s, s * k / math.sqrt(sq), flip, p.get("rot", 0)) @ E.M3(0, 0, 0, 1, sq)
    pen = Pen(f, M, 3.6 * s * k * cam.z)
    body = (0, -62)
    hipN, hipF = (8, -40), (-8, -40)
    shN, shF = (10, -86), (-10, -86)
    if view == "b": shN, shF = shF, shN
    # tail: 7 segments, each follows the previous with a delay (secondary motion)
    curl = p.get("tail", 0.6)
    pts = [(-22, -46)]; a = 200.0
    for i in range(7):
        a += (-28 * curl) + 14 * math.sin(t * 4 - i * 0.55)
        q = pts[-1]; pts.append((q[0] + 13 * math.cos(math.radians(a)), q[1] + 13 * math.sin(math.radians(a))))
    pen.line(pts, 7.0, c(INK)); pen.line(pts, 4.4, c(MONK))
    def limb(base, which, far, leg=False):
        a1, a2 = p.get(("leg" if leg else "arm") + which, (6, 20) if leg else ((10, 30) if which == "N" else (-10, 30)))
        L1, L2 = (20, 20) if leg else (24, 22)
        e, w = chain(base, a1, a2, L1, L2)
        col_ = c(MONK_D if far else MONK)
        pen.poly(capsule(base, e, 13, 11), col_); pen.poly(capsule(e, w, 11, 9), col_)
        if leg:
            pen.poly(ellipse_pts(w[0] + 6, w[1] + 2, 22, 10, 16), c(FACE))
        else:
            if held is not None and which == "N" and not far:
                spr, hh, hrot, anc = held; kk = hh / spr.shape[0]
                E.blit(f, spr, M @ E.M3(w[0], w[1], hrot, kk, kk) @ E.M3(-spr.shape[1] * anc[0], -spr.shape[0] * anc[1]))
            pen.circle(w, 7, c(FACE))
        return w
    limb(shF, "F", True); limb(hipF, "F", True, leg=True)
    pen.poly(ellipse_pts(body[0], body[1], 46, 58, 30), c(MONK))
    if view != "b": pen.poly(ellipse_pts(body[0] + 4, body[1] + 6, 26, 36, 24), c(FACE), ink=False)
    limb(hipN, "N", False, leg=True)
    hr = p.get("head", 0)
    hc = (2 + rot((0, -30), hr)[0], -92 + rot((0, -30), hr)[1])
    for sd in (-1, 1):                       # ears
        e_ = (hc[0] + rot((sd * 27, -2), hr)[0], hc[1] + rot((sd * 27, -2), hr)[1])
        pen.poly(ellipse_pts(e_[0], e_[1], 16, 18, 16), c(MONK)); pen.poly(ellipse_pts(e_[0], e_[1], 8, 10, 12), c(FACE), ink=False)
    pen.poly([(hc[0] + rot(q, hr)[0], hc[1] + rot(q, hr)[1]) for q in ellipse_pts(0, 0, 50, 46, 30)], c(MONK))
    if view != "b":
        fx = {"q": 5, "s": 9, "f": 0}.get(view, 5)
        pen.poly([(hc[0] + rot(q, hr)[0], hc[1] + rot(q, hr)[1]) for q in ellipse_pts(fx, 5, 36, 32, 26)], c(FACE))
    if boss:                                 # boss: little tuft
        pen.poly([(hc[0] + rot(q, hr)[0], hc[1] + rot(q, hr)[1]) for q in [(-6, -20), (0, -34), (6, -22), (12, -30), (12, -18)]], c(MONK_D))
    if hat is not None:                      # stolen hat sits on the head (separate piece, springs)
        D, lag = hat
        top = (hc[0] + rot((0, -18), hr)[0], hc[1] + rot((0, -18), hr)[1])
        hp = Pen(f, M @ E.M3(top[0], top[1], 0, 0.62, 0.62), 3.6 * s * k * cam.z)
        draw_hat(hp, D, "q" if view != "b" else "b", (0, 0), hr, lag)
    limb(shN, "N", False)
    return M


# ================================================================== LIANA
def liana(f, cam, X, Y, length, t=0.0, swing=0.0, n=9, s=1.0, grab=None, leaves=True):
    """hangs from (X, Y). swing = pendulum angle (deg) of the whole vine; each segment lags (whip). returns end point (scene)."""
    seg = length / n
    pts = [(X, Y)]; a = 90.0
    for i in range(n):
        lagged = swing * (1 + 0.08 * i) + 3 * math.sin(t * 2.2 - i * 0.5)
        a = 90 - lagged
        q = pts[-1]; pts.append((q[0] + seg * math.cos(math.radians(a)), q[1] + seg * math.sin(math.radians(a))))
    pen = Pen(f, cam.mat(), 3.4 * s * cam.z)
    pen.line(pts, 11 * s, INK); pen.line(pts, 7 * s, VINE)
    if leaves:
        for i in range(1, n, 2):
            q = pts[i]; sd = 1 if i % 4 == 1 else -1
            lf = [(0, 0), (sd * 14, -8), (sd * 30, -2), (sd * 16, 8)]
            pen.poly([(q[0] + v[0] * s, q[1] + v[1] * s) for v in lf], LEAF)
    return pts[-1]


def wrap_vine(f, cam, X, Y, w, h, t, turns=3, s=1.0):
    """liana coiled around a character: front strands (draw after the character)"""
    pen = Pen(f, cam.mat(), 3.4 * s * cam.z)
    for k in range(turns):
        yy = Y - h * (0.18 + 0.16 * k) + 3 * math.sin(t * 6 + k)
        pts = [(X + w / 2 * math.cos(math.radians(an)), yy + 10 * math.sin(math.radians(an)) + (an - 90) * 0.08) for an in range(0, 181, 15)]
        pen.line(pts, 11 * s, INK); pen.line(pts, 7 * s, VINE)
        q = pts[len(pts) // 2]; pen.poly([(q[0], q[1]), (q[0] + 14 * s, q[1] - 10 * s), (q[0] + 28 * s, q[1] - 2 * s), (q[0] + 14 * s, q[1] + 6 * s)], LEAF)


# ================================================================== PROPS
def loose_hat(f, cam, D, X, Y, s, r=0.0, view="q", flip=1, lag=(0, 0, 0)):
    """a rig3 hat as its own piece (not on a head): Zago's black hat, Viko's blue hat. (X, Y) = hat base centre."""
    pen = Pen(f, _M(cam, X, Y, s, flip), D["limb_w"] * 0.62 * s * cam.z)
    draw_hat(pen, D, view, (0, 0), r, lag)


def plank(f, cam, X, Y, L, s=1.0, bend=0.0, r=0.0):
    """the pirates' board: from (X, Y) out to +x, flexes at the tip (bend px)"""
    pen = Pen(f, cam.mat() @ E.M3(X, Y, r, 1, 1), 3.4 * s * cam.z)
    n = 10; th = 22 * s
    top = [(L * i / n, bend * (i / n) ** 2) for i in range(n + 1)]
    pts = top + [(x, y + th) for x, y in top[::-1]]
    pen.poly(pts, WOOD)
    pen.poly([(x, y + th * 0.45) for x, y in top[1:-1]], None, closed=False)
    for i in range(1, 4): pen.poly([(L * i / 4, bend * (i / 4) ** 2), (L * i / 4, bend * (i / 4) ** 2 + th)], None, closed=False)
    return (L, bend)


def mast(f, cam, X, Y, Hh, s=1.0, broken=0.0, fall=0.0, sway=0.0):
    """mast pole from (X, Y) up Hh. broken>0: snaps at 55% with a jagged edge; the top piece tips by fall (deg)."""
    pen = Pen(f, cam.mat(), 3.6 * s * cam.z)
    w = 34 * s; br = Hh * 0.55
    if broken <= 0:
        pen.poly(T([(-w / 2, 0), (-w / 2 * 0.8, -Hh), (w / 2 * 0.8, -Hh), (w / 2, 0)], (X, Y), sway), WOOD)
        return
    jag = [(-w * 0.4, -br), (-w * 0.15, -br - 14), (0, -br - 2), (w * 0.2, -br - 16), (w * 0.4, -br - 4)]
    pen.poly(T([(-w / 2, 0)] + jag + [(w / 2, 0)], (X, Y), sway), WOOD)
    piv = T([(w * 0.4, -br)], (X, Y), sway)[0]
    topp = [(0, 0), (-w * 0.2, 8), (-w * 0.4, -4), (-w * 0.6, 12), (-w * 0.78, 2), (-w * 0.7, -(Hh - br)), (w * 0.0, -(Hh - br))]
    pen.poly(T(topp, piv, sway + fall), WOOD)


def banana(f, cam, X, Y, h, r=0.0, peel=0.0):
    pen = Pen(f, cam.mat() @ E.M3(X, Y, r, h / 100, h / 100), 3.4 * h / 100 * cam.z)
    pts = [(0, -50), (16, -30), (22, 0), (14, 34), (-4, 52), (2, 30), (6, 0), (-2, -30)]
    pen.poly(pts, hexc("#F5CE33"))
    pen.poly([(-3, -58), (3, -58), (2, -48), (-2, -48)], hexc("#6B4A22"))


def eraser(f, cam, X, Y, w, r=0.0, sq=1.0):
    """the pink eraser (separate block, soft corners, worn edge)"""
    pen = Pen(f, cam.mat() @ E.M3(X, Y, r, w / 100, w / 100 * sq), 3.0 * w / 100 * cam.z)
    pts = [(-50, -30), (46, -30), (50, -26), (50, 26), (46, 30), (-46, 30), (-50, 26)]
    pen.poly(pts, hexc("#F27DB6"))
    pen.poly([(-50, 10), (50, 10), (50, 26), (46, 30), (-46, 30), (-50, 26)], hexc("#D9649B"), ink=False)
