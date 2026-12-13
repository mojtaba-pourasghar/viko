"""Shared look + prop helpers for rig3 reels (grades, light, flat props drawn in code, fx). Format-agnostic (engine W, H)."""
import math, os
import numpy as np, cv2
import engine as E
from engine import W, H, M3, blit, Cam, clamp, ease, lerp
import shapes as SH
from bgs import render_bg
ART = E.ART
def S(rel): return E.load_rgba(os.path.join(ART, rel))
P2 = "rig2/p2/"
SHEATHED = P2 + "sword-sheathed.png"
REV = P2 + "revolver.png"
PAPER = "rig/props/paper-ball.png" if os.path.exists(os.path.join(ART, "rig/props/paper-ball.png")) else "rig2/props/paper-ball.png"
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


def dust(f, cam, x, y, h, t, n=4, alpha=1.0):
    for i in range(n):
        spr = S(P2 + "dust-" + "abcd"[i % 4] + ".png")
        put(f, cam, spr, x + (i - n / 2) * h * 0.35 + 40 * math.sin(t * 7 + i), y - (i % 2) * h * 0.25, h * (0.8 + 0.15 * math.sin(t * 9 + i)),
            rot=10 * math.sin(t * 5 + i), alpha=alpha)


def clash(f, cam, x, y, t, t0, big=1.0):
    if 0 <= t - t0 < 0.3:
        put(f, cam, P2 + ("clash-burst.png" if int(t0 * 10) % 2 else "clash-star.png"), x, y, 260 * big * (1 + (t - t0) * 2), alpha=1 - (t - t0) / 0.3, rot=(t0 * 300) % 360)

