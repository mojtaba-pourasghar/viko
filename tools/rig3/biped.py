"""rig3 biped: Viko and Zago built from SEPARATE jointed parts (bible rule 15), drawn flat with thin brown ink.

Parts: head (front / three-quarter / side / back views), neck, chest + pelvis (two pieces, the chest bends at the
waist), each arm = upper arm + forearm + hand, each leg = thigh + shin + shoe, hat (separate, view-dependent, with
spring lag). Legs use 2-bone IK so a planted foot stays planted (no sliding). Everything is vector, drawn straight
into the frame (anti-aliased), so it is sharp at any camera size.

Local units: feet on y=0, up is negative; x positive = the way the character faces. s = scale.
view: 'f' front, 'q' three-quarter front, 's' side, 'b' three-quarter back.
"""
import math
import numpy as np
import cv2

INK = (20, 35, 58)
SH = 16                                   # cv2 sub-pixel shift (4 bits)

def hexc(h):
    h = h.lstrip("#"); return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))

def shade(c, k=0.78):
    return tuple(int(v * k) for v in c)

# ---------------------------------------------------------------- character definitions
VIKO = dict(name="viko", body=hexc("#F2BE1F"), head=hexc("#FBF7F2"), shoe=hexc("#E07B2E"), hat=hexc("#1565C0"),
            band=hexc("#FCD535"), hand=hexc("#FBF7F2"), hat_kind="wide",
            thigh=38, shin=37, hip_y=-74, hip_x=11, body_w=60, body_h=112, body_y=-128, waist=-120,
            sh_y=-160, sh_x=21, up=32, fore=30, hand_r=7.0, limb_w=3.6, head_w=64, head_h=70, neck=7,
            shoe_l=34, shoe_h=15, hat_w=128, hat_h=50, crown_w=58, crown_h=40)
ZAGO = dict(name="zago", body=hexc("#D02E8C"), belt=hexc("#2A2422"), head=hexc("#FBF7F2"), shoe=hexc("#2E2A28"),
            hat=hexc("#2E2A28"), band=None, hand=hexc("#FBF7F2"), hat_kind="cone",
            thigh=24, shin=24, hip_y=-48, hip_x=14, body_w=78, body_h=94, body_y=-92, waist=-96,
            sh_y=-120, sh_x=24, up=27, fore=25, hand_r=7.0, limb_w=4.0, head_w=54, head_h=66, neck=6,
            shoe_l=36, shoe_h=24, hat_w=104, hat_h=86, crown_w=50, crown_h=80)

VIEW_W = {"f": 1.0, "q": 0.9, "s": 0.74, "b": 0.9}

# ---------------------------------------------------------------- geometry helpers
def rot(p, a):
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (p[0] * c - p[1] * s_, p[0] * s_ + p[1] * c)

def egg(cx, cy, w, h, n=48, top=0.42):
    """egg outline (narrower top). returns list of points"""
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = math.sin(a), -math.cos(a)
        k = 1 - top * 0.25 * (1 - y)              # narrower at the top
        k = 1 - 0.16 * max(0, -y)                 # top 16% narrower
        pts.append((cx + x * w / 2 * k, cy + y * h / 2))
    return pts

def ellipse_pts(cx, cy, w, h, n=40, a0=0, a1=360):
    return [(cx + w / 2 * math.cos(math.radians(a)), cy + h / 2 * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]

class Pen:
    """maps local points through a 3x3 matrix to frame pixels and draws flat shapes with ink"""
    def __init__(self, f, M, ink_px):
        self.f, self.M, self.lw = f, M, max(1, int(round(ink_px)))
    def P(self, pts):
        a = np.array([[x, y, 1.0] for x, y in pts]).T
        q = (self.M @ a)[:2].T
        return np.round(q * SH).astype(np.int32)
    def poly(self, pts, fill, ink=True, closed=True, inkpts=None):
        Q = self.P(pts)
        if fill is not None: cv2.fillPoly(self.f, [Q], fill, cv2.LINE_AA, 4)
        if ink:
            if inkpts is not None: cv2.polylines(self.f, [self.P(inkpts)], False, INK, self.lw, cv2.LINE_AA, 4)
            else: cv2.polylines(self.f, [Q], closed, INK, self.lw, cv2.LINE_AA, 4)
    def line(self, pts, w_local, color=INK):
        Q = self.P(pts); k = math.sqrt(abs(np.linalg.det(self.M[:2, :2])))
        th = max(2, int(round(w_local * k)))
        cv2.polylines(self.f, [Q], False, color, th, cv2.LINE_AA, 4)
        for q in Q: cv2.circle(self.f, (int(q[0]), int(q[1])), max(1, th // 2), color, -1, cv2.LINE_AA, 4)
    def circle(self, c, r, fill):
        self.poly(ellipse_pts(c[0], c[1], 2 * r, 2 * r, 24), fill)

def ik2(hip, foot, a, b, bend=1):
    """2-bone IK in local coords: returns knee point. bend=+1 knee forward (+x)."""
    dx, dy = foot[0] - hip[0], foot[1] - hip[1]
    d = max(1e-6, math.hypot(dx, dy)); d2 = min(d, a + b - 1e-3)
    ca = (a * a + d2 * d2 - b * b) / (2 * a * d2); ca = max(-1, min(1, ca))
    ang = math.atan2(dy, dx); off = math.acos(ca)
    k_ang = ang - bend * off                  # knee to the +x side when bending forward (y down)
    return (hip[0] + a * math.cos(k_ang), hip[1] + a * math.sin(k_ang))

def chain(p0, a1, a2, l1, l2):
    """angles from straight down (deg), +a = toward +x (forward). returns elbow, wrist"""
    r = math.radians
    p1 = (p0[0] + l1 * math.sin(r(a1)), p0[1] + l1 * math.cos(r(a1)))
    p2 = (p1[0] + l2 * math.sin(r(a1 + a2)), p1[1] + l2 * math.cos(r(a1 + a2)))
    return p1, p2

# ---------------------------------------------------------------- hats (3 views + back)
def draw_hat(pen, D, view, base, ang, lag):
    """base = head top point (local). ang = hat rotation. lag = (dx, dy, drot) spring offsets"""
    bx, by = base[0] + lag[0], base[1] + lag[1]
    a = ang + lag[2]
    T = lambda pts: [(bx + rot(p, a)[0], by + rot(p, a)[1]) for p in pts]
    w, h, cw, ch = D["hat_w"], D["hat_h"], D["crown_w"], D["crown_h"]
    if D["hat_kind"] == "wide":                       # Viko: wide brim + rounded crown + yellow band
        bh = {"f": 18, "q": 26, "s": 12, "b": 26}[view]
        bw = {"f": w, "q": w * 0.95, "s": w * 0.9, "b": w * 0.95}[view]
        cxo = {"f": 0, "q": 6, "s": 4, "b": -6}[view]
        cwv = cw * {"f": 1, "q": 0.95, "s": 0.85, "b": 0.95}[view]
        brim = ellipse_pts(0, 6, bw, bh, 40)
        crown = [(cxo - cwv / 2, 6)] + [(cxo + cwv / 2 * math.cos(math.radians(an)) * (0.86 + 0.14 * math.sin(math.radians(an))),
                 -ch * 0.45 - ch * 0.55 * math.sin(math.radians(an))) for an in range(180, -1, -12)] + [(cxo + cwv / 2, 6)]
        if view in ("q", "f", "b"): pen.poly(T(ellipse_pts(0, 6, bw, bh, 40, 180, 360) + [(bw / 2, 6)]), D["hat"])   # back brim
        pen.poly(T(crown), D["hat"])
        band = [(cxo - cwv / 2 + 1, -4), (cxo - cwv / 2 + 2, -14), (cxo + cwv / 2 - 2, -14), (cxo + cwv / 2 - 1, -4)]
        if view != "b": pen.poly(T(band), D["band"])
        else: pen.poly(T(band), shade(D["band"], 0.85))
        front = ellipse_pts(0, 6, bw, bh, 40, 0, 180) if view != "s" else brim
        pen.poly(T(front + ([(-bw / 2, 6)] if view != "s" else [])), D["hat"] if view != "b" else shade(D["hat"], 0.9))
    else:                                             # Zago: black cone with tilted tip + brim
        bh = {"f": 14, "q": 20, "s": 10, "b": 20}[view]
        tip = {"f": 0, "q": 14, "s": 22, "b": -14}[view]
        pen.poly(T(ellipse_pts(0, 4, w, bh, 40)), D["hat"])
        cone = [(-cw / 2, 4), (-cw * 0.12 + tip * 0.4, -ch * 0.7), (tip, -ch), (cw * 0.16 + tip * 0.4, -ch * 0.66), (cw / 2, 4)]
        pen.poly(T(cone), D["hat"])
        pen.poly(T([(-cw / 2 + 2, 2), (-cw / 2 + 5, -9), (cw / 2 - 5, -9), (cw / 2 - 2, 2)]), shade(D["hat"], 1.5))

# ---------------------------------------------------------------- the biped
def biped(f, cam, D, X, Y, s=3.0, flip=1, view="q", pose=None, held=None, tint=None, alpha_far=0.82):
    """pose keys (all optional):
       rot (whole body around the hips), bend (chest at waist), head (head tilt), sq (squash: >1 taller),
       armN/armF = (shoulder, elbow) degrees from down (+ = forward), footN/footF = (x, y) local foot targets or None,
       legN/legF = (hip, knee) angles if no foot target, shoe tilt shoeN/shoeF, hat_lag (dx, dy, drot), hat_off (pop off),
       lie (0..1 lying on back), dy (body lift)"""
    p = pose or {}
    import engine as E
    sq = p.get("sq", 1.0)
    Mw = cam.mat() @ E.M3(X, Y + p.get("dy", 0) * s, p.get("rot", 0) * flip, s * flip / math.sqrt(sq), s * sq)
    pen = Pen(f, Mw, D["limb_w"] * 0.62 * s * cam.z)
    vw = VIEW_W[view]
    col = lambda c: c if tint is None else tuple(int(v * tint) for v in c)
    hipN = (D["hip_x"] * (0.55 if view == "q" else 0.0 if view == "s" else 1.0), D["hip_y"])
    hipF = (-D["hip_x"] * (0.75 if view == "q" else 0.0 if view == "s" else 1.0), D["hip_y"])
    if view == "f": hipN, hipF = (D["hip_x"], D["hip_y"]), (-D["hip_x"], D["hip_y"])
    bend = p.get("bend", 0)
    waist = (0, D["waist"])
    def chestT(pt):                                   # chest-local -> body-local (rotate around waist)
        r = rot((pt[0] - waist[0], pt[1] - waist[1]), bend); return (waist[0] + r[0], waist[1] + r[1])
    sxf = D["body_w"] / 2 - 3 if D["name"] == "viko" else D["sh_x"]
    shN = chestT((sxf * (0.55 if view == "q" else 0.15 if view == "s" else 1.0), D["sh_y"]))
    shF = chestT((-sxf * (0.85 if view == "q" else 0.15 if view == "s" else 1.0), D["sh_y"]))
    if view == "b": shN, shF = shF, shN
    neck = chestT((2 * (vw < 1), D["body_y"] - D["body_h"] / 2 + 6))
    hr = bend + p.get("head", 0)
    head_c = (neck[0] + rot((0, -D["neck"] - D["head_h"] / 2), hr)[0], neck[1] + rot((0, -D["neck"] - D["head_h"] / 2), hr)[1])

    def leg(hip, which, far):
        ft = p.get("foot" + which)
        if ft is None:
            a1, a2 = p.get("leg" + which, (0, 0))
            knee, foot = chain(hip, a1, a2, D["thigh"], D["shin"])
        else:
            foot = ft; knee = ik2(hip, foot, D["thigh"], D["shin"], 1)
        c = col(shade(INK, 1.0))
        pen.line([hip, knee, foot], D["limb_w"], c)
        tilt = p.get("shoe" + which, 0)
        L, Hs = D["shoe_l"], D["shoe_h"]
        if view == "f": L *= 0.62
        if view == "b": L *= 0.7
        fwd = 0.25 if view in ("f", "b") else 0.62
        pts = ellipse_pts(L * (fwd - 0.5) * 0.9, -Hs * 0.45, L, Hs, 28) if D["name"] == "viko" else \
            [(-L * 0.35, 0), (-L * 0.35, -Hs * 1.05), (L * 0.1, -Hs * 1.05), (L * 0.12, -Hs * 0.5), (L * 0.62, -Hs * 0.35), (L * 0.66, 0)]
        sc = D["shoe"] if not far else shade(D["shoe"], alpha_far)
        pen.poly([(foot[0] + rot(q, tilt)[0], foot[1] + 4 + rot(q, tilt)[1]) for q in pts], col(sc))
        if D["name"] == "viko":   # heel tab
            pen.poly([(foot[0] - 4 + rot(q, tilt)[0], foot[1] + 4 + rot(q, tilt)[1]) for q in [(-4, -Hs), (4, -Hs), (4, -Hs - 7), (-4, -Hs - 7)]], col(shade(D["shoe"], 0.6)))

    def arm(shp, which, far):
        a1, a2 = p.get("arm" + which, (8 if which == "N" else -8, 10))
        el, wr = chain(shp, a1 + (bend if False else 0), a2, D["up"], D["fore"])
        pen.line([shp, el, wr], D["limb_w"], col(INK))
        if held is not None and which == "N" and not far:
            spr, hh, hrot, anc = held
            k = hh / spr.shape[0]
            Mh = Mw @ E.M3(wr[0], wr[1], (hrot) * 1, k, k) @ E.M3(-spr.shape[1] * anc[0], -spr.shape[0] * anc[1])
            E.blit(f, spr, Mh)
        pen.circle(wr, D["hand_r"], col(D["hand"] if not far else shade(D["hand"], alpha_far + 0.08)))
        return wr

    # back to front ------------------------------------------------------
    if view != "b": arm(shF, "F", True)
    leg(hipF, "F", True)
    # pelvis (lower egg) and chest (upper egg, bends at the waist)
    bw, bh, by = D["body_w"] * vw, D["body_h"], D["body_y"]
    if D["name"] == "viko":
        full = egg(0, by, bw, bh)
        low = [q for q in full if q[1] >= waist[1] - 10]
        up_ = [q for q in full if q[1] <= waist[1] + 2]
        leg(hipN, "N", False)
        pen.poly(sorted_ring(low), col(D["body"]))
        chest = [chestT(q) for q in sorted_ring(up_)]
        pen.poly(chest, col(D["body"]), inkpts=[chestT(q) for q in arc_only(full, waist[1] + 2)])
        if view in ("q", "s", "b"):   # flat side tone on the far side = reads as a turned body
            sidepts = [chestT(q) for q in egg(-bw * (0.28 if view == "q" else 0.18), by - 4, bw * 0.38, bh * 0.82) if q[0] < -bw * 0.1]
            if len(sidepts) > 3: pen.poly(sidepts, col(shade(D["body"], 0.86)), ink=False)
    else:  # Zago: magenta cone (skirt = pelvis, upper cone = chest) with black belt
        top_w, bot_w = bw * 0.32, bw
        yt, yb = by - bh / 2, by + bh / 2
        mw = top_w + (bot_w - top_w) * 0.45
        leg(hipN, "N", False)
        pen.poly([(-bot_w / 2, yb), (-mw / 2, waist[1] + 8), (mw / 2, waist[1] + 8), (bot_w / 2, yb)], col(D["body"]))
        cw0 = (top_w + (bot_w - top_w) * 0.5)
        chest = [chestT(q) for q in [(-cw0 / 2, waist[1] + 10), (-top_w / 2, yt + 6), (-top_w / 2 + 6, yt), (top_w / 2 - 6, yt), (top_w / 2, yt + 6), (cw0 / 2, waist[1] + 10)]]
        pen.poly(chest, col(D["body"]))
        cv = {"f": 0, "q": 5, "s": 7, "b": -5}[view]
        belt = [chestT(q) for q in [(-cw0 / 2 - 1, waist[1] + 4), (-cw0 / 2 + 3, waist[1] - 8), (0, waist[1] - 8 + cv), (cw0 / 2 - 3, waist[1] - 8), (cw0 / 2 + 1, waist[1] + 4), (0, waist[1] + 4 + cv)]]
        pen.poly(belt, col(D["belt"]))
        if view in ("q", "s", "b"):
            sidepts = [(-bot_w / 2 + 3, yb - 2), (-cw0 / 2 + 2, waist[1] + 10), (-cw0 * 0.15, waist[1] + 10), (-bot_w * 0.22, yb - 2)]
            pen.poly(sidepts, col(shade(D["body"], 0.85)), ink=False)
    # neck + head
    pen.line([neck, (neck[0] + rot((0, -D["neck"]), hr)[0], neck[1] + rot((0, -D["neck"]), hr)[1])], D["limb_w"], col(INK))
    hw = D["head_w"] * {"f": 1.0, "q": 0.94, "s": 0.88, "b": 0.94}[view]
    head = [(head_c[0] + rot(q, hr)[0], head_c[1] + rot(q, hr)[1]) for q in ellipse_pts(0, 0, hw, D["head_h"], 40)]
    pen.poly(head, col(D["head"]))
    # near leg already drawn under the body; near arm on top
    arm(shN, "N", False)
    if view == "b": arm(shF, "F", True)
    if not p.get("no_hat"):
        lag = p.get("hat_lag", (0, 0, 0)); off = p.get("hat_off", (0, 0, 0))
        top = (head_c[0] + rot((0, -D["head_h"] * 0.42), hr)[0] + off[0], head_c[1] + rot((0, -D["head_h"] * 0.42), hr)[1] + off[1])
        draw_hat(pen, D, view, top, hr + off[2], lag)
    return dict(M=Mw, head=head_c, hand=None)

def sorted_ring(pts):
    c = np.mean(np.array(pts), 0)
    return sorted(pts, key=lambda q: math.atan2(q[1] - c[1], q[0] - c[0]))

def arc_only(full, ycut):
    """outline points of the egg above ycut, in ring order (for ink without the waist seam)"""
    idx = [i for i, q in enumerate(full) if q[1] <= ycut]
    if not idx: return full
    # ring order starting after the gap
    n = len(full); start = idx[0]
    for i in idx:
        if (i - 1) % n not in idx: start = i
    out, i = [], start
    while i % n in idx and len(out) < n:
        out.append(full[i % n]); i += 1
    return out

# ---------------------------------------------------------------- motion library (all pure functions of time)
def idle(t, k=1.0, seed=0.0):
    b = math.sin(t * 2.2 + seed)
    return dict(sq=1 + 0.012 * b * k, bend=1.5 * b * k, head=2 * math.sin(t * 1.3 + seed) * k,
                armN=(6 + 3 * b, 12), armF=(-6 - 3 * b, 12), hat_lag=(0, 0, 1.2 * math.sin(t * 2.2 + seed - 0.5) * k))

def talk(t, a, base=None, seed=0.0):
    """a = speech envelope 0..1 at t (from the voice) -> nods and hand gestures"""
    p = dict(base or idle(t, 1, seed))
    p["head"] = p.get("head", 0) + 6 * a * math.sin(t * 9 + seed)
    p["bend"] = p.get("bend", 0) + 3 * a
    p["armN"] = (25 + 45 * a + 10 * math.sin(t * 5 + seed), 40 + 30 * a)
    p["hat_lag"] = (0, -2 * a, 3 * a * math.sin(t * 9 + seed - 0.6))
    return p

def run(t, speed=1.0, stride=60, lean=10):
    """returns (pose, dx): running in place with planted feet; caller adds dx (local units) to X.
    one cycle = 2 steps; feet stay fixed on the ground during contact (dx compensates)."""
    T = 0.42 / speed; ph = (t / T) % 1.0
    v = stride * 2 / T                                # local units per second
    def foot(off):
        u = (ph + off) % 1.0
        if u < 0.45:                                  # stance: foot moves back at body speed
            x = stride * (0.5 - u / 0.45); y = 0
        else:                                         # swing: arc forward
            w = (u - 0.45) / 0.55; x = stride * (-0.5 + w); y = -26 * math.sin(math.pi * w)
        return (x, y)
    fN, fF = foot(0.0), foot(0.5)
    bob = -abs(math.sin(ph * 2 * math.pi)) * 7
    pose = dict(rot=lean, bend=4, footN=(fN[0], fN[1]), footF=(fF[0], fF[1]), dy=bob,
                armN=(-50 * math.sin(ph * 2 * math.pi), 70), armF=(50 * math.sin(ph * 2 * math.pi), 70),
                shoeN=-15 * (fN[1] < -2), shoeF=-15 * (fF[1] < -2), head=-lean * 0.5,
                hat_lag=(-3, 3 * math.sin(ph * 4 * math.pi - 1), -4 - 3 * math.sin(ph * 4 * math.pi - 1.2)), sq=1 + 0.03 * math.sin(ph * 4 * math.pi))
    return pose, v * t

def walk(t, speed=1.0, stride=34):
    T = 0.9 / speed; ph = (t / T) % 1.0
    v = stride * 2 / T
    def foot(off):
        u = (ph + off) % 1.0
        if u < 0.6: x = stride * (0.5 - u / 0.6); y = 0
        else: w = (u - 0.6) / 0.4; x = stride * (-0.5 + w); y = -12 * math.sin(math.pi * w)
        return (x, y)
    fN, fF = foot(0.0), foot(0.5)
    bob = -abs(math.sin(ph * 2 * math.pi)) * 3
    return dict(footN=fN, footF=fF, dy=bob, armN=(-20 * math.sin(ph * 2 * math.pi), 15), armF=(20 * math.sin(ph * 2 * math.pi), 15),
                bend=2, head=2 * math.sin(ph * 4 * math.pi), hat_lag=(0, 1.5 * math.sin(ph * 4 * math.pi - 1), 1.5 * math.sin(ph * 4 * math.pi - 1.3))), v * t

def stand(D, spread=10):
    hy = 0
    return dict(footN=(spread * 0.5 + 4, 0), footF=(-spread * 0.5, 0))

def crouch(D, k):
    """anticipation squat: k 0..1"""
    return dict(dy=12 * k, sq=1 - 0.08 * k, footN=(10, 0), footF=(-8, 0), bend=10 * k, armN=(-40 * k, 30), armF=(-30 * k, 30))
