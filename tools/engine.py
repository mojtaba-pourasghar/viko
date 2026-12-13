#!/usr/bin/env python3
"""Small 2D cut-out animation engine for the Viko reels.

- Scene space = background scaled to 1920 px height (so 3413x1920 for a 16:9 bg).
- Camera = (cx, cy, zoom) window of 1080x1920 (portrait) onto that scene.
- Characters are puppets: cut-out sprites (hat, head, body, sword, boot, hand)
  from the approved sheets + jointed ink-line limbs, all flat 2D, no faces.
"""
import math, os, glob
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ART = os.path.join(ROOT, "art")
FONTS = os.path.join(ROOT, "tools", "fonts")
# VIKO_FMT=yt -> YouTube 1920x1080 (bible rule 19); default = Instagram reel 1080x1920
W, H, FPS = (1920, 1080, 30) if os.environ.get("VIKO_FMT") == "yt" else (1080, 1920, 30)
PAD = 700
INK = (20, 35, 58)  # BGR of #3A2314
IDLE_T = 0.0  # set per frame: tiny breathing/sway so a standing character is never frozen

# ------------------------------------------------------------------ helpers
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease(x):  # smoothstep
    x = clamp(x)
    return x * x * (3 - 2 * x)

def lerp(a, b, t):
    return a + (b - a) * t

def kf(t, keys, e=True):
    """Keyframes [(t, v), ...] -> value at t (v may be a number)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / max(1e-9, (t1 - t0))
            return lerp(v0, v1, ease(u) if e else u)
    return keys[-1][1]

def M3(tx=0, ty=0, rot=0, sx=1, sy=None):
    sy = sx if sy is None else sy
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return np.array([[c * sx, -s * sy, tx], [s * sx, c * sy, ty], [0, 0, 1]], np.float64)

# ------------------------------------------------------------------ assets
_cache = {}

def load_rgba(path):
    if path in _cache:
        return _cache[path]
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im.shape[2] == 3:
        im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
    a = im[..., 3:4].astype(np.float32) / 255.0
    pm = np.dstack([im[..., :3].astype(np.float32) * a, im[..., 3:4].astype(np.float32)]).astype(np.uint8)
    _cache[path] = pm  # premultiplied
    return pm

def bg_image(name):
    key = "bg:" + name
    if key in _cache:
        return _cache[key]
    for d in ("episode-01/backgrounds", "episode-01/props"):
        p = os.path.join(ART, d, name + ".png")
        if os.path.exists(p):
            break
    im = cv2.imread(p)
    s = 1920 / im.shape[0]   # scene space is always 1920 tall (reel and YouTube)
    im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    im = cv2.copyMakeBorder(im, PAD, PAD, PAD, PAD, cv2.BORDER_REPLICATE)
    _cache[key] = im
    return im

def render_bg(name, cx, cy, zoom=1.0, shake=(0, 0)):
    im = bg_image(name)
    w, h = W / zoom, H / zoom
    tx = -zoom * (PAD + cx + shake[0] - w / 2)
    ty = -zoom * (PAD + cy + shake[1] - h / 2)
    M = np.array([[zoom, 0, tx], [0, zoom, ty]], np.float64)
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR)

class Cam:
    def __init__(self, cx, cy, zoom=1.0, shake=(0, 0)):
        self.cx, self.cy, self.z, self.sh = cx, cy, zoom, shake
        self.w, self.h = W / zoom, H / zoom
        self.ox = cx + shake[0] - self.w / 2
        self.oy = cy + shake[1] - self.h / 2

    def mat(self):  # scene -> frame
        return np.array([[self.z, 0, -self.z * self.ox], [0, self.z, -self.z * self.oy], [0, 0, 1]], np.float64)

def blit(frame, sprite, M, alpha=1.0):
    """sprite: premultiplied RGBA uint8. M: 3x3 mapping sprite px -> frame px."""
    h, w = sprite.shape[:2]
    pts = np.array([[0, 0, 1], [w, 0, 1], [w, h, 1], [0, h, 1]], np.float64).T
    q = (M @ pts)[:2]
    x0, y0 = int(math.floor(q[0].min())) - 1, int(math.floor(q[1].min())) - 1
    x1, y1 = int(math.ceil(q[0].max())) + 1, int(math.ceil(q[1].max())) + 1
    x0c, y0c, x1c, y1c = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1c <= x0c or y1c <= y0c:
        return
    T = np.array([[1, 0, -x0c], [0, 1, -y0c], [0, 0, 1]], np.float64)
    A = (T @ M)[:2]
    # shrinking a lot: pre-blur via INTER_AREA is not available in warpAffine, so use linear
    wr = cv2.warpAffine(sprite, A, (x1c - x0c, y1c - y0c), flags=cv2.INTER_AREA if abs(np.linalg.det(M[:2, :2])) < 0.25 else cv2.INTER_LINEAR,
                        borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    roi = frame[y0c:y1c, x0c:x1c]
    a = wr[..., 3:4].astype(np.float32) / 255.0 * alpha
    out = wr[..., :3].astype(np.float32) * alpha + roi.astype(np.float32) * (1 - a)
    roi[:] = np.clip(out, 0, 255).astype(np.uint8)

def blit_pivot(frame, sprite, M, pivot, unit):
    """Place sprite so that `pivot` (px) sits at M's origin, scaled by `unit` (units per px)."""
    return blit(frame, sprite, M @ M3(0, 0, 0, unit) @ M3(-pivot[0], -pivot[1]))

# ------------------------------------------------------------------ FX sprites (flat, drawn once)
def _ss(draw_fn, size, ss=4):
    im = Image.new("RGBA", (size * ss, size * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    draw_fn(d, size * ss)
    return im.resize((size, size), Image.LANCZOS)

def _to_pm(pil):
    a = np.array(pil)
    rgb = a[..., :3][..., ::-1]
    al = a[..., 3:4]
    return np.dstack([(rgb.astype(np.float32) * al / 255.0).astype(np.uint8), al])

def fx(kind):
    key = "fx:" + kind
    if key in _cache:
        return _cache[key]
    corral, yellow, blue = (232, 80, 91, 255), (255, 205, 40, 255), (60, 141, 224, 255)
    ink = (58, 35, 20, 255)
    if kind in ("q", "!"):
        f = ImageFont.truetype(os.path.join(FONTS, "Vazirmatn-ExtraBold.ttf"), 360)
        im = Image.new("RGBA", (300, 420), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text((150, 210), "?" if kind == "q" else "!", font=f, fill=corral, anchor="mm")
        out = _to_pm(im)
    elif kind == "spark":
        def f(d, s):
            c = s / 2
            pts = []
            for i in range(8):
                r = c * (0.95 if i % 2 == 0 else 0.22)
                a = math.radians(i * 45 - 90)
                pts.append((c + r * math.cos(a), c + r * math.sin(a)))
            d.polygon(pts, fill=yellow)
        out = _to_pm(_ss(f, 160))
    elif kind == "drop":
        def f(d, s):
            d.polygon([(s * .5, s * .05), (s * .85, s * .6), (s * .15, s * .6)], fill=blue)
            d.ellipse([s * .15, s * .38, s * .85, s * .95], fill=blue)
        out = _to_pm(_ss(f, 120))
    elif kind == "dash":
        def f(d, s):
            d.rounded_rectangle([s * .05, s * .4, s * .95, s * .6], radius=s * .1, fill=yellow)
        out = _to_pm(_ss(f, 160))
    elif kind == "arrow":
        im = Image.new("RGBA", (360, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.line([(20, 100), (300, 100)], fill=ink, width=22)
        d.line([(300, 100), (230, 40)], fill=ink, width=22); d.line([(300, 100), (230, 160)], fill=ink, width=22)
        out = _to_pm(im)
    else:
        raise KeyError(kind)
    _cache[key] = out
    return out

def draw_fx(frame, cam, kind, sx, sy, size, rot=0, alpha=1.0, flip=1):
    """sx,sy in scene space; size in scene px (height)."""
    spr = fx(kind)
    k = size / spr.shape[0]
    M = cam.mat() @ M3(sx, sy, rot, k * flip, k) @ M3(-spr.shape[1] / 2, -spr.shape[0] / 2)
    blit(frame, spr, M, alpha)

# ------------------------------------------------------------------ puppet (Viko)
def _rp(name):
    return load_rgba(os.path.join(ART, "rig", "viko", name + ".png"))

U = dict(hip=-72, leg=70, shoulder_y=-165, shoulder_x=24, arm=62, body_c=(0, -127), head_c=-212, head_h=68, body_h=110, hat_w=132, hat_y=-226, boot_w=28, hand_w=15, sword_h=80)

def draw_limb(frame, M, a1, a2, l1, l2, w, color=INK, root=(0, 0)):
    """Two-bone ink limb. angles in degrees from straight down; a2 is relative bend.
    Returns end point (local coords). M maps local units -> frame px."""
    r = math.radians
    p0 = np.array(root, np.float64)
    p1 = p0 + l1 * np.array([math.sin(r(a1)), math.cos(r(a1))])
    p2 = p1 + l2 * np.array([math.sin(r(a1 + a2)), math.cos(r(a1 + a2))])
    def T(p):
        q = M @ np.array([p[0], p[1], 1.0]); return q[0], q[1]
    k = math.sqrt(abs(np.linalg.det(M[:2, :2])))
    th = max(2, int(round(w * k)))
    P = [T(p0), T(p1), T(p2)]
    for A, B in ((P[0], P[1]), (P[1], P[2])):
        cv2.line(frame, (int(A[0] * 16), int(A[1] * 16)), (int(B[0] * 16), int(B[1] * 16)), color, th, cv2.LINE_AA, 4)
    for Pt in P:
        cv2.circle(frame, (int(Pt[0] * 16), int(Pt[1] * 16)), max(1, th // 2), color, -1, cv2.LINE_AA, 4)
    return p2, a1 + a2

def viko(frame, cam, x, y, s=2.9, flip=1, turn=0.0, lean=0.0, bob=0.0, squash=1.0, head_rot=0.0, head_dy=0.0,
         hat=(0, 0, 0, 1.0), hat_on=True, hat_over=False, body=True,
         armL=(8, 6), armR=(-8, -6), legL=(0, 0), legR=(0, 0), footL=0, footR=0,
         sword=None, hand_up=None, alpha=1.0, legs_only=False, leg_spread=1.0):
    """Draw Viko. (x,y) = ground point between the feet in scene space; s = px per unit.
    turn 0 = front, 1 = profile. sword=(rot_deg) hangs from R hand; None = no sword.
    hat=(dx,dy,rot,scale) offsets in units. hat_over draws the hat after everything (covering)."""
    bob = bob + 0.9 * math.sin(IDLE_T * 3.1 + x * 0.01)
    lean = lean + 0.8 * math.sin(IDLE_T * 2.0)
    head_rot = head_rot + 0.9 * math.sin(IDLE_T * 1.7)
    C = cam.mat() @ M3(x, y + bob * s, 0, s * flip * 1.0, s)  # local units -> frame, flipping x
    if flip == -1:
        C = cam.mat() @ M3(x, y + bob * s, 0, -s, s)
    tx = 1.0 - 0.42 * turn  # horizontal squash for profile
    hip_y = U["hip"]
    # whole-body lean/squash about hip
    Cb = C @ M3(0, hip_y, lean, 1, squash) @ M3(0, -hip_y)

    def hat_draw():
        if not hat_on:
            return
        hs = _rp("hat")
        k = U["hat_w"] / hs.shape[1] * hat[3]
        Mh = Cb @ M3(0 + hat[0] + 5 * turn, U["hat_y"] + hat[1] + head_dy, head_rot + hat[2]) @ M3(0, 0, 0, k * (1 - 0.15 * turn), k)
        blit(frame, hs, Mh @ M3(-hs.shape[1] / 2, -hs.shape[0] * 0.85))

    # legs (behind body)
    sh = U["shoulder_x"]
    hips = [(-12 * leg_spread * tx, hip_y), (12 * leg_spread * tx, hip_y)]
    for (hx, hy), a, f in ((hips[1], legR, footR), (hips[0], legL, footL)):
        end, ang = draw_limb(frame, Cb, a[0], a[1], U["leg"] / 2, U["leg"] / 2, 3.0, root=(hx, hy))
        bs = _rp("boot")
        k = U["boot_w"] / bs.shape[1]
        Mb = Cb @ M3(end[0], end[1], f + (0 if turn < 0.5 else 0), 1, 1) @ M3(0, 0, 0, k)
        blit(frame, bs, Mb @ M3(-bs.shape[1] * (0.5 - 0.0), -bs.shape[0] * 0.78) if turn < 0.5 else Mb @ M3(-bs.shape[1] * 0.3, -bs.shape[0] * 0.78))
    if legs_only:
        return hat_draw()
    # arms behind body? draw after body for front; sword with R arm
    def arm(side, a):
        sx_ = (-1 if side == "L" else 1) * sh * tx
        end, ang = draw_limb(frame, Cb, a[0], a[1], U["arm"] / 2, U["arm"] / 2, 2.8, root=(sx_, U["shoulder_y"]))
        return end, ang
    # body
    if body:
        bs = _rp("body")
        k = U["body_h"] / bs.shape[0]
        Mb = Cb @ M3(0, U["body_c"][1], 0, k * tx, k)
        blit(frame, bs, Mb @ M3(-bs.shape[1] / 2, -bs.shape[0] / 2))
        # head
        hs = _rp("head")
        k = U["head_h"] / hs.shape[0]
        Mh = Cb @ M3(0, U["head_c"] + head_dy, head_rot, 1, 1) @ M3(0, 0, 0, k * (1 - 0.18 * turn), k)
        # head sits on a short neck pivot at its bottom
        blit(frame, hs, Mh @ M3(-hs.shape[1] / 2, -hs.shape[0] / 2))
        for side, a in (("L", armL), ("R", armR)):
            end, ang = arm(side, a)
            hd = _rp("hand")
            k = U["hand_w"] / hd.shape[1]
            blit(frame, hd, Cb @ M3(end[0], end[1], 0, 1, 1) @ M3(0, 0, 0, k) @ M3(-hd.shape[1] / 2, -hd.shape[0] * 0.5))
            if side == "R" and sword is not None:
                sw = _rp("sword")
                k = U["sword_h"] / sw.shape[0]
                blit(frame, sw, Cb @ M3(end[0], end[1], ang + sword) @ M3(0, 0, 0, k) @ M3(-sw.shape[1] / 2, -sw.shape[0] * 0.62))
    hat_draw()

# ------------------------------------------------------------------ walk cycle helper
def walk_pose(ph, amp=1.0):
    """ph in cycles. returns dict of leg/arm/foot angles + bob."""
    s = math.sin(2 * math.pi * ph)
    c = math.cos(2 * math.pi * ph)
    def leg(sv, cv):
        hip = 26 * sv * amp
        knee = max(0.0, -cv) * 38 * amp * (1 if sv < 0 else 0.4) + max(0.0, 18 * (1 if sv < 0 else 0))
        knee = (22 + 30 * max(0, -cv)) * amp if sv < 0.0 else 4 * amp
        return (hip, -knee * 0.9 if sv < 0 else knee * 0.0), -hip * 0.3
    (lL, fL), (lR, fR) = leg(s, c), leg(-s, -c)
    return dict(legL=lL, legR=lR, footL=fL, footR=fR, bob=-abs(c) * 4.0 * amp,
                armL=(-22 * s * amp + 6, 10), armR=(22 * s * amp - 6, -4))

# ------------------------------------------------------------------ text / cards
_fonts = {}
def font(name, size):
    k = (name, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(os.path.join(FONTS, name), size)
    return _fonts[k]

def text_sprite(lines, fname="Vazirmatn-ExtraBold.ttf", size=62, fill=(255, 255, 255), stroke=(58, 35, 20), sw=9, gap=14):
    key = ("txt", tuple(lines), fname, size, fill)
    if key in _cache:
        return _cache[key]
    f = font(fname, size)
    ws, hs = [], []
    for ln in lines:
        b = f.getbbox(ln, direction="rtl", language="fa", stroke_width=sw)
        ws.append(b[2] - b[0]); hs.append(size + 30)
    Wt, Ht = max(ws) + 40, sum(hs) + gap * (len(lines) - 1) + 30
    im = Image.new("RGBA", (Wt, Ht), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = 15
    for ln, h in zip(lines, hs):
        d.text((Wt // 2, y + h // 2), ln, font=f, fill=fill + (255,), stroke_width=sw, stroke_fill=stroke + (255,),
               anchor="mm", direction="rtl", language="fa")
        y += h + gap
    out = _to_pm(im)
    _cache[key] = out
    return out

def draw_subtitle(frame, lines, t, t0, t1, ycenter=1230):
    if t < t0 or t > t1:
        return
    a = min(clamp((t - t0) / 0.15), clamp((t1 - t) / 0.15))
    spr = text_sprite(lines)
    blit(frame, spr, M3(W / 2 - spr.shape[1] / 2, ycenter - spr.shape[0] / 2), a)

def card_sprite(lines, w=860, size=104, rot=-3, fname="lalezar-arabic-400-normal.ttf"):
    key = ("card", tuple(lines), w, size, rot)
    if key in _cache:
        return _cache[key]
    f = font(fname, size)
    lh = int(size * 1.45)
    h = lh * len(lines) + 120
    im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 40, w + 40, h + 40], radius=34, fill=(255, 247, 214, 255), outline=(58, 35, 20, 255), width=9)
    d.rounded_rectangle([62, 62, w + 18, h + 18], radius=24, outline=(58, 35, 20, 255), width=3)
    y = 40 + 60 + lh // 2
    for ln in lines:
        d.text(((w + 80) // 2, y), ln, font=f, fill=(58, 35, 20, 255), anchor="mm", direction="rtl", language="fa")
        y += lh
    im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    out = _to_pm(im)
    _cache[key] = out
    return out

def draw_card(frame, lines, cx, cy, scale=1.0, alpha=1.0, w=860, size=104, rot=-3):
    spr = card_sprite(lines, w, size, rot)
    blit(frame, spr, M3(cx, cy, 0, scale) @ M3(-spr.shape[1] / 2, -spr.shape[0] / 2), alpha)
