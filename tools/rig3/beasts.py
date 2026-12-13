"""rig3 animals, all from separate jointed parts (bible rule 15), flat fill + thin brown ink, no faces.

horse(): body, neck+head, ear, mane (lagging), tail in 2 pieces (lagging), 4 legs x (upper, lower, hoof), saddle.
         modes: gallop (rotary gallop cycle, body pitch/bob), stand (idle weight shift), rear, skid (brakes hard).
vulture(): body, white ruff, neck in 2 pieces, bald head, beak, 2 wings x 3 sections (arm, forearm, hand+feathers),
         2 legs x (thigh, shin, foot), tail fan, red tie (Mr) or flowered hat (Mrs) with spring lag.
         modes: fly (flap cycle), glide, stand, talk, alarm (wings spread), land.
cactus(): trunk, 2 arms x 2 sections, spike clusters (can fire), optional puffed spikes.
Local units: ground y=0, up negative, +x = facing direction.
"""
import math
import numpy as np
from biped import Pen, hexc, shade, rot, ellipse_pts, chain, INK
import engine as E

TAN, TAN_F, MANE, HOOF, SADDLE = hexc("#E2B070"), hexc("#C99A5E"), hexc("#6B3A1A"), hexc("#2A1E1A"), hexc("#9C3B22")
BROWN, BROWN_F, PINK, WHITE, YEL = hexc("#4A2C1E"), hexc("#3A2216"), hexc("#F0B49A"), hexc("#F4F0E6"), hexc("#F0A91E")
GREEN, GREEN_D, RED, HATC, FLOW = hexc("#4E9A3A"), hexc("#3C7F2E"), hexc("#D03A2E"), hexc("#8E5BB8"), hexc("#F2A6C8")

def _M(cam, X, Y, s, flip, r=0.0):
    return cam.mat() @ E.M3(X, Y, r * flip, s * flip, s)

def capsule(p0, p1, w0, w1, n=8):
    """tapered limb polygon between two points"""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = max(1e-6, math.hypot(dx, dy)); a = math.degrees(math.atan2(dy, dx))
    pts = []
    for t in np.linspace(90, 270, n): pts.append(rot((w0 / 2 * math.cos(math.radians(t)), w0 / 2 * math.sin(math.radians(t))), a))
    for t in np.linspace(-90, 90, n): q = rot((L + w1 / 2 * math.cos(math.radians(t)), w1 / 2 * math.sin(math.radians(t))), a); pts.append(q)
    return [(p0[0] + q[0], p0[1] + q[1]) for q in pts]

def T(pts, org, a):
    return [(org[0] + rot(q, a)[0], org[1] + rot(q, a)[1]) for q in pts]

# ================================================================== HORSE
BODY = [(-120, -8), (-116, -50), (-80, -66), (-10, -60), (60, -70), (108, -58), (124, -18), (110, 34), (60, 48), (-20, 46), (-90, 42), (-118, 22)]
NECKHEAD = [(-26, 30), (-34, -20), (-20, -80), (4, -118), (34, -134), (66, -126), (104, -96), (122, -70), (118, -54), (98, -50), (70, -66), (44, -56), (34, 30)]
def horse(f, cam, X, Y, s=1.0, flip=1, t=0.0, mode="gallop", speed=1.0, k=1.0, tint=None):
    """returns rider seat point in scene coords (for Zago)."""
    M = _M(cam, X, Y, s, flip); pen = Pen(f, M, 4.2 * s * cam.z)
    c = (lambda col: col) if tint is None else (lambda col: tuple(int(v * tint) for v in col))
    ph = 2 * math.pi * (t * 2.2 * speed)
    if mode == "gallop":
        bob = -abs(math.sin(ph)) * 10; pitch = 5 * math.sin(ph + 0.6); rear = 0
    elif mode == "rear":
        bob = -30 * k; pitch = -38 * k; rear = k
    elif mode == "skid":
        bob = 8 * k; pitch = 12 * k; rear = 0
    else:
        bob = 1.5 * math.sin(t * 2); pitch = 1.5 * math.sin(t * 1.3); rear = 0
    hip_h = 150                                   # body centre height
    bc = (0, -hip_h - 40 + bob)
    BT = lambda q: T([q], bc, pitch)[0]
    # legs: (shoulder local to body, phase offset, front?, far?)
    legs = [((72, 30), 0.10, True, True), ((-84, 28), 0.62, False, True), ((64, 34), 0.0, True, False), ((-92, 32), 0.52, False, False)]
    def leg(sh, off, front, far):
        S = BT(sh)
        if mode == "gallop":
            u = ph + off * 2 * math.pi
            a1 = 48 * math.sin(u) * (1 if front else 0.9) + pitch
            bend = max(0.0, math.sin(u + 1.4)) * (75 if front else 60)
            a2 = (bend if front else -bend)
        elif mode == "rear":
            if front: a1, a2 = 60 * k + 15 * math.sin(t * 14 + off * 6), 70 * k
            else: a1, a2 = 30 * k + pitch * 0.4, -25 * k
        elif mode == "skid":
            if front: a1, a2 = 35 * k, -5 * k
            else: a1, a2 = 40 * k, -50 * k
        else:
            a1, a2 = (4 if front else -4) + 2 * math.sin(t * 2 + off * 6), (0 if front else -6)
        Lu, Ll = (70, 80) if front else (76, 82)
        kn, ft = chain(S, a1, a2, Lu, Ll)
        col = c(TAN_F if far else TAN)
        pen.poly(capsule(S, kn, 40 if not front else 34, 20), col)
        pen.poly(capsule(kn, ft, 18, 14), col)
        hoof = [(-12, -4), (12, -4), (15, 12), (-15, 12)]
        pen.poly(T(hoof, ft, a1 + a2), c(HOOF if not far else shade(HOOF, 0.9)))
    for lg in legs[:2]: leg(*lg)
    # tail (2 pieces, lagging)
    tb = BT((-118, -30)); ta = 120 + 14 * math.sin(ph * 1.0 - 1.0) + rear * 30
    tm = (tb[0] + 56 * math.sin(math.radians(ta)) * -1 * -1, 0)
    p1 = (tb[0] - 50 * math.cos(math.radians(ta - 90)), tb[1] + 50 * math.sin(math.radians(ta - 90)))
    seg1 = capsule(tb, p1, 22, 18)
    ta2 = ta + 25 + 20 * math.sin(ph - 2.0)
    p2 = (p1[0] - 56 * math.cos(math.radians(ta2 - 90)), p1[1] + 56 * math.sin(math.radians(ta2 - 90)))
    pen.poly(seg1, c(MANE)); pen.poly(capsule(p1, p2, 20, 6), c(MANE))
    pen.poly(T(BODY, bc, pitch), c(TAN))
    pen.poly(T([(-40, -66), (30, -66), (34, -40), (-36, -40)], bc, pitch), c(SADDLE))            # saddle
    for lg in legs[2:]: leg(*lg)
    # neck + head (nods with the gallop)
    nb = BT((86, -40)); na = pitch * 1.1 + (6 * math.sin(ph - 0.5) if mode == "gallop" else 2 * math.sin(t * 1.7)) - rear * 10 + (14 * k if mode == "skid" else 0)
    pen.poly(T(NECKHEAD, nb, na), c(TAN))
    ear = [(-6, 6), (-8, -26), (6, -36), (10, 0)]
    pen.poly(T(T(ear, (30, -128), 8 + 8 * math.sin(ph)), nb, na), c(TAN))
    mane = [(-4, 26), (-30, 6), (-18, -16), (-40, -36), (-20, -56), (-36, -82), (-6, -100), (16, -118), (30, -126), (14, -90), (6, -40), (14, 20)]
    ml = 8 * math.sin(ph - 1.2) if mode == "gallop" else 3 * math.sin(t * 2)
    pen.poly(T(T(mane, (-8, 0), ml), nb, na), c(MANE))
    pen.poly(T([(98, -98), (116, -78), (106, -76)], nb, na), c(shade(TAN, 0.8)), ink=False)      # nostril shadow (not a face)
    seat = BT((-4, -70))
    q = M @ np.array([seat[0], seat[1], 1.0]); inv = np.linalg.inv(cam.mat()); w = inv @ q
    return (w[0], w[1]), pitch * flip

# ================================================================== VULTURE
VBODY = [(-34, -54), (8, -64), (44, -36), (50, 10), (34, 52), (-4, 70), (-40, 48), (-54, 0)]
def vulture(f, cam, X, Y, s=1.0, flip=1, t=0.0, mode="stand", who="mr", a=0.0, k=1.0, tint=None, look=0.0):
    """a = speech envelope (beak + head bob). look = head turn toward camera (0..1)."""
    M = _M(cam, X, Y, s, flip, (48 if mode in ("fly", "glide") else 20 if mode == "land" else 0)); pen = Pen(f, M, 3.6 * s * cam.z)
    c = (lambda col: col) if tint is None else (lambda col: tuple(int(v * tint) for v in col))
    ph = 2 * math.pi * t * (2.6 if mode == "fly" else 1.0)
    flying = mode in ("fly", "glide", "land")
    lift = 0
    if mode == "fly": lift = -10 * math.sin(ph)
    bc = (0, -112 + lift) if not flying else (0, -40 + lift)
    br = (-8 + 4 * math.sin(t * 2.1)) if mode in ("stand", "talk") else (-30 if mode == "alarm" else 10 if flying else 0)
    if mode == "talk": br += 6 * a
    BT = lambda q: T([q], bc, br)[0]
    # wings: shoulder -> elbow -> wrist -> tip
    def wing(far):
        sh = BT((4 + (10 if far else 0), -36 - (8 if far else 0)))
        if mode == "fly":
            fl = math.sin(ph); a1 = -155 - 48 * fl; a2 = 22 * math.sin(ph - 0.9); a3 = 28 * math.sin(ph - 1.7)
        elif mode == "glide": a1, a2, a3 = -160 + 6 * math.sin(t * 3), 8, 10
        elif mode == "land": fl = math.sin(ph * 1.6); a1, a2, a3 = -120 - 40 * fl, 25, 25
        elif mode == "alarm": a1, a2, a3 = -120 + 12 * math.sin(t * 20), 20, 15
        else: a1, a2, a3 = 150 - 10 * a * abs(math.sin(t * 9)) + 2 * math.sin(t * 2), -135, 150   # folded along the body
        if far: a1 -= 12
        r = math.radians
        L1, L2, L3 = 60, 62, 70
        def P(o, ang, L): return (o[0] + L * math.cos(r(ang)), o[1] + L * math.sin(r(ang)))
        e1 = P(sh, a1 + br, L1); e2 = P(e1, a1 + br + a2, L2); e3 = P(e2, a1 + br + a2 + a3, L3)
        col = c(BROWN_F if far else BROWN)
        pen.poly(capsule(sh, e1, 34, 30), col); pen.poly(capsule(e1, e2, 32, 30), col)
        ang3 = math.degrees(math.atan2(e3[1] - e2[1], e3[0] - e2[0]))
        hand = [(0, -16), (40, -22), (74, -16), (92, -6), (78, 0), (90, 8), (72, 12), (82, 20), (60, 22), (30, 20), (0, 16)]
        pen.poly(T(hand, e2, ang3), col)
    tail = [(0, 0), (-40, -14), (-56, 4), (-50, 20), (-30, 24)]
    pen.poly(T(tail, BT((-44, 30)), (20 if flying else 50) + 6 * math.sin(t * 2.5)), c(BROWN_F))
    wing(True)
    # legs (thigh feathers, shin, foot)
    for sd, far in ((-1, True), (1, False)):
        hip = BT((sd * 10, 46))
        if flying:
            kn, ft = chain(hip, -30 + (40 if mode == "land" else 0), 50, 30, 34)
        else:
            ft = (sd * 14 + 4, 0); kn = ((hip[0] + ft[0]) / 2 + 8, (hip[1] + ft[1]) / 2 - 4)
        col = c(BROWN_F if far else BROWN)
        pen.poly(capsule(hip, kn, 26, 18), col)
        pen.line([kn, ft], 7, c(YEL if not far else shade(YEL, 0.85)))
        toes = [(ft, (ft[0] + 22, ft[1] + 2)), (ft, (ft[0] - 12, ft[1] + 2)), (ft, (ft[0] + 10, ft[1] + 6))]
        for p0, p1 in toes: pen.line([p0, p1], 5, c(YEL))
    pen.poly(T(VBODY, bc, br), c(BROWN))
    # ruff, neck (2 pieces), head, beak
    ruff = [(-26, 6), (-14, -12), (0, -4), (12, -16), (26, -2), (34, -14), (40, 6), (20, 18), (-4, 18)]
    pen.poly(T(ruff, BT((6, -50)), br * 0.5), c(WHITE))
    n0 = BT((18, -58))
    nb1 = (-20 if mode in ("stand", "talk") else -60 if flying else -10) + 10 * a * math.sin(t * 9) + 4 * math.sin(t * 1.7)
    if mode == "alarm": nb1 = -5
    r = math.radians
    n1 = (n0[0] + 34 * math.sin(r(nb1 + 40)), n0[1] - 34 * math.cos(r(nb1 + 40)))
    n2 = (n1[0] + 32 * math.sin(r(nb1 + 10)), n1[1] - 32 * math.cos(r(nb1 + 10)))
    pen.poly(capsule(n0, n1, 20, 16), c(PINK)); pen.poly(capsule(n1, n2, 16, 15), c(PINK))
    ha = nb1 * 0.3 + (-12 if mode == "alarm" else 0)
    head = [(-20, 4), (-22, -18), (-6, -32), (14, -30), (26, -16), (24, 4), (6, 12)]
    pen.poly(T(head, n2, ha), c(PINK))
    open_ = 10 * a * (0.5 + 0.5 * math.sin(t * 30)) + (14 if mode == "alarm" else 0)
    upper = [(20, -14), (44, -18), (58, -8), (52, 4), (40, -4), (22, -2)]
    lower = [(22, 0), (40, 2), (46, 8), (24, 8)]
    pen.poly(T(lower, n2, ha + open_), c(shade(YEL, 0.85))); pen.poly(T(upper, n2, ha), c(YEL))
    # accessories (spring lag)
    lag = 6 * math.sin(t * 3 - 1) + 10 * a * math.sin(t * 9 - 0.8)
    if who == "mr":
        tie = [(-6, 0), (6, 0), (9, 14), (4, 40), (0, 48), (-4, 40), (-9, 14)]
        pen.poly(T(tie, BT((16, -42)), br * 0.4 + lag * 0.5 + (40 if mode == "fly" else 0)), c(RED))
    else:
        hat = [(-30, 6), (-26, -8), (-10, -20), (12, -20), (28, -8), (34, 6)]
        hp = T([(0, -30)], n2, ha)[0]
        pen.poly(T(hat, hp, ha - 8 + lag * 0.6), c(HATC))
        for fx_, fy_ in ((-10, -18), (6, -22), (20, -12)):
            q = T([(fx_, fy_)], hp, ha - 8 + lag * 0.6)[0]; pen.circle(q, 6, c(FLOW))
    wing(False)

# ================================================================== CACTUS
def cactus(f, cam, X, Y, s=1.0, flip=1, t=0.0, mode="stand", a=0.0, k=1.0, puff=0.0, raise_=0.0, missing=0.0, tint=None):
    """raise_ 0..1 lifts the arms (threat); puff 0..1 puffs the spikes; missing 0..1 = spikes already shot."""
    M = _M(cam, X, Y, s, flip, 2 * a * math.sin(t * 12)); pen = Pen(f, M, 4.2 * s * cam.z)
    c = (lambda col: col) if tint is None else (lambda col: tuple(int(v * tint) for v in col))
    sq = 1 + 0.05 * a * math.sin(t * 20) + 0.08 * puff
    H_, W_ = 420 * (1 + 0.04 * puff), 92 * (1 + 0.15 * puff)
    trunk = [(-W_ / 2, 0)] + [(W_ / 2 * math.cos(math.radians(an)), -H_ + W_ / 2 - W_ / 2 * math.sin(math.radians(an))) for an in range(180, -1, -10)] + [(W_ / 2, 0)]
    def arm(sd, y0, far):
        base = (sd * W_ / 2 - sd * 6, y0)
        a1 = 90 * sd - sd * 20 * raise_ + 4 * math.sin(t * 2 + sd)
        r = math.radians
        el = (base[0] + sd * 70, base[1] - 10 - 40 * raise_)
        up_a = -90 - sd * (10 * raise_ + 5 * a * math.sin(t * 8))
        tip = (el[0] + 110 * math.cos(r(up_a)) * 0.2 * sd, el[1] - 110 - 30 * raise_)
        col = c(GREEN_D if far else GREEN)
        pen.poly(capsule(base, el, 50, 46), col); pen.poly(capsule(el, tip, 46, 42), col)
        return [base, el, tip]
    armL = arm(-1, -170, True)
    pen.poly(trunk, c(GREEN))
    for xo in (-W_ * 0.22, 0, W_ * 0.22):
        pen.line([(xo, -20), (xo * 1.05, -H_ + W_ * 0.7)], 3, c(GREEN_D))          # ribs
    armR = arm(1, -230, False)
    # spike clusters (ticks), stand out when puffed
    rng = np.random.RandomState(4)
    n = int(26 * (1 - missing))
    for i in range(n):
        yy = -30 - rng.rand() * (H_ - 60); side = 1 if rng.rand() > 0.5 else -1
        x0 = side * W_ / 2 * (0.95 if yy > -H_ + W_ / 2 else 0.6); L = 14 + 10 * puff
        pen.line([(x0, yy), (x0 + side * L, yy - 4)], 2.4, INK)
    return dict(top=(0, -H_), arms=(armL, armR), w=W_, h=H_)

def ride(f, cam, D, seat, pitch, s, flip=1, pose=None, view="s"):
    """seat a biped (Zago) in the saddle: hips on the seat point, near leg down the horse's side."""
    import biped as B
    p = dict(rot=pitch * 0.6, legN=(70, -75), legF=(60, -70), armN=(55, 40), armF=(50, 40), bend=-4)
    p.update(pose or {})
    B.biped(f, cam, D, seat[0], seat[1] - D["hip_y"] * s, s=s, flip=flip, view=view, pose=p)
