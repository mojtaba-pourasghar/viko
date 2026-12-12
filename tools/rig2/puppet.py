"""Generic flat cut-out puppet for the episode-1 v3 reels (all characters).

A puppet = separate sprites (head, body, hat, boot, held props) cut from the approved sheets
+ two-bone ink limbs drawn per frame + white round hands. Units: ground = 0, up = negative.
Every puppet breathes/sways a little on its own (engine.IDLE_T) so nobody is ever frozen.
"""
import math, os
import numpy as np
import cv2
import engine as E
from engine import M3, blit, load_rgba, draw_limb, ART

def _spr(rel):
    return load_rgba(os.path.join(ART, rel))

def _hex(h):
    h = h.lstrip("#"); return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))

# ---------------------------------------------------------------- procedural flat parts (same style as the sheets)
_proc = {}
def oval_sprite(w, h, fill, ink="#3A2314", lw=6, key=None):
    k = ("oval", w, h, fill, ink, lw)
    if k in _proc: return _proc[k]
    ss = 3; im = np.zeros((h * ss + 20, w * ss + 20, 4), np.uint8)
    c = (im.shape[1] // 2, im.shape[0] // 2); ax = (w * ss // 2, h * ss // 2)
    cv2.ellipse(im, c, ax, 0, 0, 360, _hex(ink) + (255,), -1, cv2.LINE_AA)
    cv2.ellipse(im, c, (ax[0] - lw * ss, ax[1] - lw * ss), 0, 0, 360, _hex(fill) + (255,), -1, cv2.LINE_AA)
    im = cv2.resize(im, (im.shape[1] // ss, im.shape[0] // ss), interpolation=cv2.INTER_AREA)
    a = im[..., 3:4].astype(np.float32) / 255
    out = np.dstack([(im[..., :3] * a).astype(np.uint8), im[..., 3:4]])
    _proc[k] = out; return out

def poly_sprite(pts, w, h, fill, ink="#3A2314", lw=5):
    """pts in 0..1 box -> flat filled polygon with ink outline"""
    k = ("poly", tuple(map(tuple, pts)), w, h, fill, ink, lw)
    if k in _proc: return _proc[k]
    ss = 3; pad = 10
    im = np.zeros((h * ss + 2 * pad * ss, w * ss + 2 * pad * ss, 4), np.uint8)
    P = np.array([[pad * ss + x * w * ss, pad * ss + y * h * ss] for x, y in pts], np.int32)
    cv2.fillPoly(im, [P], _hex(fill) + (255,), cv2.LINE_AA)
    cv2.polylines(im, [P], True, _hex(ink) + (255,), lw * ss, cv2.LINE_AA)
    im = cv2.resize(im, (im.shape[1] // ss, im.shape[0] // ss), interpolation=cv2.INTER_AREA)
    a = im[..., 3:4].astype(np.float32) / 255
    out = np.dstack([(im[..., :3] * a).astype(np.uint8), im[..., 3:4]])
    _proc[k] = out; return out

# ---------------------------------------------------------------- character definitions
VIKO = dict(head="rig/viko/head.png", body="rig/viko/body.png", hat="rig/viko/hat.png", boot="rig/viko/boot.png",
            limb=E.INK, lw=3.0, leg=70, hip=-72, hip_x=12, body_h=110, body_c=-127, head_h=68, head_c=-212,
            sh_y=-165, sh_x=24, arm=62, hand_r=7.5, boot_w=28, hat_w=132, hat_y=-226, hat_anchor=0.85)
VIKO_TEEN = dict(VIKO, leg=58, hip=-60, body_h=96, body_c=-106, head_h=64, head_c=-182, sh_y=-140, sh_x=21, arm=54, hat_w=128, hat_y=-196)
VIKO_KID = dict(VIKO, leg=40, hip=-42, hip_x=10, body_h=72, body_c=-76, head_h=62, head_c=-140, sh_y=-100, sh_x=17, arm=42,
                hand_r=6.5, boot_w=24, hat_w=150, hat_y=-150, hat_anchor=0.8)
GRANDPA = dict(head="rig2/grandpa/head.png", beard="rig2/grandpa/beard.png", body="rig2/grandpa/body.png", hat="rig2/grandpa/hat.png", boot="rig2/grandpa/boot.png",
               limb=(38, 74, 122), lw=4.2, leg=62, hip=-64, hip_x=13, body_h=118, body_c=-118, head_h=64, head_c=-205,
               sh_y=-160, sh_x=24, arm=66, hand_r=7.5, boot_w=36, hat_w=150, hat_y=-222, hat_anchor=0.8)
ZAGO = dict(head="rig2/zago/head.png", body="rig2/zago/body.png", hat="rig2/zago/hat.png", boot="rig2/zago/boot.png",
            limb=E.INK, lw=3.6, leg=44, hip=-46, hip_x=17, body_h=84, body_c=-86, head_h=62, head_c=-160,
            sh_y=-112, sh_x=30, arm=50, hand_r=7.5, boot_w=34, hat_w=96, hat_y=-178, hat_anchor=0.93)
BAKER = dict(head="rig2/baker/head.png", body="rig2/baker/body.png", hat=None, boot="rig2/baker/boot.png",
             limb=E.INK, lw=3.6, leg=46, hip=-50, hip_x=20, body_h=104, body_c=-100, head_h=60, head_c=-180,
             sh_y=-128, sh_x=46, arm=58, hand_r=7.5, boot_w=36)
BARBER = dict(head="rig2/barber/head.png", body="rig2/barber/body.png", hat=None, boot="rig2/barber/boot.png",
              limb=E.INK, lw=3.4, leg=58, hip=-60, hip_x=12, body_h=124, body_c=-122, head_h=62, head_c=-215,
              sh_y=-165, sh_x=22, arm=62, hand_r=7.5, boot_w=30)
KID_COLORS = ["#8B4FB4", "#2F7FCB", "#EC5585", "#14A3AA", "#F5862A", "#F6C928"]
def kid_def(i):
    return dict(head="rig/viko/head.png", body=("oval", 40, 66, KID_COLORS[i % 6]), hat=None, boot=("oval", 22, 11, KID_COLORS[i % 6]),
                limb=E.INK, lw=2.6, leg=34, hip=-36, hip_x=8, body_h=66, body_c=-66, head_h=50, head_c=-122,
                sh_y=-88, sh_x=15, arm=38, hand_r=5.5, boot_w=22)
CROWD_COLORS = ["#C0504D", "#4F81BD", "#9BBB59", "#8064A2", "#F79646", "#4BACC6", "#D9A441"]
def crowd_def(i):
    return dict(head="rig/viko/head.png", body=("oval", 52, 100, CROWD_COLORS[i % 7]), hat=None, boot=("oval", 26, 12, "#5A3A22"),
                limb=E.INK, lw=3.0, leg=60, hip=-62, hip_x=10, body_h=100, body_c=-110, head_h=60, head_c=-194,
                sh_y=-150, sh_x=20, arm=58, hand_r=7, boot_w=26)

def _part(spec):
    if isinstance(spec, tuple):
        return oval_sprite(spec[1] * 4, spec[2] * 4, spec[3], lw=7)
    return _spr(spec)

# ---------------------------------------------------------------- draw
def puppet(frame, cam, D, x, y, s=2.9, flip=1, turn=0.0, lean=0.0, bob=0.0, squash=1.0, head_rot=0.0, head_dy=0.0,
           armL=(12, 8), armR=(12, 8), legL=(0, 0), legR=(0, 0), footL=0, footR=0,
           hat=(0, 0, 0, 1.0), hat_on=True, held=None, heldL=None, alpha=1.0, idle=1.0, seed=0.0, body_rot=0.0, sit=0.0,
           front=(False, False)):
    """(x,y) = ground point between feet (scene px). turn: 0 front .. 1 profile (horizontal squash).
    held=(sprite_rel_or_array, height_units, rot, (ax, ay)) in right hand; heldL in left hand."""
    t = E.IDLE_T + seed
    bob += idle * 1.0 * math.sin(t * 3.1)
    lean += idle * 0.9 * math.sin(t * 2.0 + 0.7)
    head_rot += idle * 1.2 * math.sin(t * 1.7 + 1.3)
    C = cam.mat() @ M3(x, y + bob * s, 0, s * flip, s)
    tx = 1.0 - 0.45 * turn
    hip = D["hip"]
    Cb = C @ M3(0, hip, lean + body_rot, 1, squash) @ M3(0, -hip)
    col = D["limb"]
    # legs
    hips = [(-D["hip_x"] * tx, hip), (D["hip_x"] * tx, hip)]
    bs = _part(D["boot"])
    for (hx, hy), a, f, side in ((hips[1], legR, footR, 1), (hips[0], legL, footL, -1)):
        if sit:
            a = (a[0] - 80 * sit, a[1] + 85 * sit)
        end, ang = draw_limb(frame, Cb, a[0], a[1], D["leg"] / 2, D["leg"] / 2, D["lw"], col, root=(hx, hy))
        k = D["boot_w"] / bs.shape[1]
        fx_ = side if turn < 0.5 else 1
        Mb = Cb @ M3(end[0], end[1], f, k * fx_, k)
        blit(frame, bs, Mb @ M3(-bs.shape[1] * (0.5 if turn < 0.5 else 0.3), -bs.shape[0] * 0.62), alpha)
    # arms: angle convention for BOTH arms: a1 > 0 = outward/up from the body side, a2 > 0 = elbow bends outward.
    # arms are drawn behind the body unless front[i] (L, R) is set (e.g. holding something in front).
    b = _part(D["body"]); k = D["body_h"] / b.shape[0]
    def body():
        blit(frame, b, Cb @ M3(0, D["body_c"], 0, k * tx, k) @ M3(-b.shape[1] / 2, -b.shape[0] / 2), alpha)
    order = [(i, side, a, hp) for i, (side, a, hp) in enumerate((("L", armL, heldL), ("R", armR, held)))]
    drawn_body = False
    for i, side, a, hp in sorted(order, key=lambda o: front[o[0]]):
        if front[i] and not drawn_body:
            body(); drawn_body = True
        sx_ = (-1 if side == "L" else 1) * D["sh_x"] * tx
        aa = (a[0], a[1]) if side == "R" else (-a[0], -a[1])  # local x+ = screen right; L outward = -x
        end, ang = draw_limb(frame, Cb, aa[0], aa[1], D["arm"] / 2, D["arm"] / 2, D["lw"] * 0.93, col, root=(sx_, D["sh_y"]))
        if hp is not None:
            spr, hgt, rot, anc = hp
            sp = _spr(spr) if isinstance(spr, str) else spr
            kk = hgt / sp.shape[0]
            blit(frame, sp, Cb @ M3(end[0], end[1], rot) @ M3(0, 0, 0, kk) @ M3(-sp.shape[1] * anc[0], -sp.shape[0] * anc[1]), alpha)
        P = Cb @ np.array([end[0], end[1], 1.0]); r = D["hand_r"] * math.sqrt(abs(np.linalg.det(Cb[:2, :2])))
        c = (int(P[0] * 16), int(P[1] * 16))
        cv2.circle(frame, c, int(r * 16), col, -1, cv2.LINE_AA, 4)
        cv2.circle(frame, c, int(max(1, r - max(1.5, D["lw"] * 0.45 * r / D["hand_r"])) * 16), (250, 250, 250), -1, cv2.LINE_AA, 4)
    if not drawn_body:
        body()
    # head
    hd = _part(D["head"]); k = D["head_h"] / hd.shape[0]
    Mh = Cb @ M3(0, D["head_c"] + head_dy, head_rot) @ M3(0, 0, 0, k * (1 - 0.15 * turn), k)
    blit(frame, hd, Mh @ M3(-hd.shape[1] / 2, -hd.shape[0] / 2), alpha)
    if D.get("beard"):   # beard on the face (grandpa): hangs from the lower half of the head
        bd = _spr(D["beard"]); kb = D["head_h"] * D.get("beard_h", 0.78) / bd.shape[0]
        Mb_ = Cb @ M3(0, D["head_c"] + head_dy + D["head_h"] * D.get("beard_y", 0.05), head_rot) @ M3(0, 0, 0, kb * (1 - 0.15 * turn), kb)
        blit(frame, bd, Mb_ @ M3(-bd.shape[1] / 2, 0), alpha)
    if D.get("hat") and hat_on:
        hs = _spr(D["hat"]); k = D["hat_w"] / hs.shape[1] * hat[3]
        Mh = Cb @ M3(hat[0] + 4 * turn, D["hat_y"] + hat[1] + head_dy, head_rot + hat[2]) @ M3(0, 0, 0, k * (1 - 0.12 * turn), k)
        blit(frame, hs, Mh @ M3(-hs.shape[1] / 2, -hs.shape[0] * D.get("hat_anchor", 0.85)), alpha)

# ---------------------------------------------------------------- motion cycles
def walk(ph, amp=1.0):
    s, c = math.sin(2 * math.pi * ph), math.cos(2 * math.pi * ph)
    def leg(sv, cv):
        hip = 26 * sv * amp
        knee = (22 + 30 * max(0, -cv)) * amp if sv < 0 else 4 * amp
        return (hip, -knee * 0.9 if sv < 0 else 0.0), -hip * 0.3
    (lL, fL), (lR, fR) = leg(s, c), leg(-s, -c)
    return dict(legL=lL, legR=lR, footL=fL, footR=fR, bob=-abs(c) * 4.0 * amp,
                armL=(10 + 22 * s * amp, 12), armR=(10 - 22 * s * amp, 12))

def run(ph, amp=1.0):
    s, c = math.sin(2 * math.pi * ph), math.cos(2 * math.pi * ph)
    def leg(sv, cv):
        hip = 42 * sv * amp
        knee = (40 + 45 * max(0, -cv)) * amp if sv < 0 else 10 * amp
        return (hip, -knee if sv < 0 else -10 * amp), -hip * 0.4
    (lL, fL), (lR, fR) = leg(s, c), leg(-s, -c)
    return dict(legL=lL, legR=lR, footL=fL, footR=fR, bob=-abs(c) * 9.0 * amp - 4, lean=-10 * amp,
                armL=(25 + 45 * s * amp, 60), armR=(25 - 45 * s * amp, 60))

def stepped(t, fps_anim=12):
    """Kotlas-like 'on twos/threes': quantise animation time."""
    return math.floor(t * fps_anim) / fps_anim
