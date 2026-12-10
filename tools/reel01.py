#!/usr/bin/env python3
"""Reel 1 (episode 1, scenes 1-2) - shot by shot, following viko/13-episode-01-shot-sound-sheet.md.
Usage: python3 tools/reel01.py [out_silent.mp4] [--stills t1,t2,...]
"""
import sys, subprocess, math
from multiprocessing import Pool
from engine import *
from engine import _rp, _cache, _to_pm

SHOTS = [(0, 8), (8, 17), (17, 25), (25, 32), (32, 41), (41, 47), (47, 57), (57, 63), (63, 71), (71, 76),
         (76, 88), (88, 94), (94, 102), (102, 112), (112, 118)]
DUR = 118.0

# (start, end, character, lines, emotion)  -- timing follows the shot sheet; text is the exact script text
SUBS = [
    (17.5, 21.0, "ویکو", ["سلام! من ویکو هستم. ماجراجو!"], "پرانرژی، رو به دوربین"),
    (25.4, 28.6, "خانم نانوا", ["ماجراجوی آینده، عزیزم."], "خسته، مهربان، از بیرون کادر"),
    (28.7, 31.9, "ویکو", ["...ماجراجوی به‌زودی."], "کمی شرمنده"),
    (32.1, 38.4, "ویکو", ["ماجراجو یعنی کسی که دنیا رو می‌گرده.", "گنج پیدا می‌کنه، از کوه بالا می‌ره،", "با غول‌ها دوست می‌شه..."], "با ذوق، سرعت می‌گیرد"),
    (41.3, 46.6, "ویکو", ["من... این‌ها رو همه بلدم.", "فقط هنوز نرفتم."], "غرور که می‌شکند"),
    (47.8, 51.7, "ویکو", ["من تمام عمرم این‌جا بودم."], "آرام، رو به دوربین"),
    (52.5, 56.2, "ویکو", ["هنوز ندیدم اون‌طرف این خط چیه."], "آرام، غمگین و کنجکاو"),
    (57.6, 59.4, "ویکو", ["حاضرم!"], "مصمم"),
    (71.3, 73.0, "ویکو", ["اوه! ریسمان!"], "یادآوری ناگهانی"),
    (76.8, 81.95, "ویکو", ["قوری... بله، قوری هم لازمه.", "ماجراجوها چای می‌خورن دیگه."], "زیر لب"),
    (82.0, 88.0, "ویکو", ["آماده شدن مهمه. باید همه‌چیز کامل باشه.", "تو هم اگه جای من بودی همین کار رو می‌کردی."], "رو به دوربین، مدافع"),
    (108.6, 112.0, "ویکو", ["...شاید یه کم زیاد شد."], "آرام و خسته"),
    (113.0, 117.3, "ویکو", ["برای دیدن قسمت بعدی، فالو کنید!"], "پرانرژی، رو به دوربین"),
]
TALK = [(s, e) for s, e, c, l, em in SUBS if c == "ویکو"]

def talking(t):
    for s, e in TALK:
        if s <= t <= e:
            return 3.0 * abs(math.sin((t - s) * 13))
    return 0.0

def shake(t, t0, amp=14, dur=0.55):
    u = t - t0
    if u < 0 or u > dur:
        return (0, 0)
    d = (1 - u / dur) * amp
    return (d * math.sin(u * 70), d * math.cos(u * 83))

def sprite(frame, cam, path, x, y, h, rot=0, flip=1, alpha=1.0, sx=1.0, sy=1.0, anchor=(0.5, 1.0)):
    spr = load_rgba(os.path.join(ART, "rig", path))
    k = h / spr.shape[0]
    M = cam.mat() @ M3(x, y, rot, k * flip * sx, k * sy) @ M3(-spr.shape[1] * anchor[0], -spr.shape[0] * anchor[1])
    blit(frame, spr, M, alpha)

def bag(frame, cam, x, y, hgt, rot=0, side=False, flip=1, sx=1.0, sy=1.0):
    sprite(frame, cam, "props/backpack-side.png" if side else "props/backpack.png", x, y, hgt, rot, flip, sx=sx, sy=sy)

def hat_walker(frame, cam, x, y, s, ph, flip=1, alpha=1.0):
    p = walk_pose(ph, 0.85)
    b = abs(math.sin(2 * math.pi * ph)) * 7
    viko(frame, cam, x, y, s=s, flip=flip, legs_only=True, hat=(0, 131 - b, 4 * math.sin(2 * math.pi * ph), 2.2),
         legL=p["legL"], legR=p["legR"], footL=p["footL"], footR=p["footR"], bob=p["bob"])

def mark(frame, cam, kind, x, y, size, t, t0, t1, rot=0):
    if t < t0 or t > t1:
        return
    u = min(ease((t - t0) / 0.18), clamp((t1 - t) / 0.18))
    pop = 1.0 + 0.25 * max(0, 1 - (t - t0) / 0.25)
    draw_fx(frame, cam, kind, x, y, size * pop * (0.4 + 0.6 * u), rot + 6 * math.sin(t * 7), alpha=u)

def sparks(frame, cam, x, y, t, t0, n=4, r=90, size=60, dur=0.7):
    u = t - t0
    if u < 0 or u > dur:
        return
    for i in range(n):
        a = i * 2 * math.pi / n + 0.6
        rr = r * (0.5 + ease(u / dur))
        draw_fx(frame, cam, "spark", x + rr * math.cos(a), y + rr * math.sin(a), size * (1 - u / dur) + 10, rot=u * 120, alpha=1 - u / dur)

def calendar(size=240):
    key = ("cal", size)
    if key in _cache:
        return _cache[key]
    im = Image.new("RGBA", (size, int(size * 1.15)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    h = int(size * 1.15)
    d.rounded_rectangle([6, 6, size - 6, h - 6], 16, fill=(255, 252, 240, 255), outline=(58, 35, 20, 255), width=6)
    d.rectangle([9, 9, size - 9, int(h * 0.26)], fill=(224, 70, 60, 255))
    d.line([(9, int(h * 0.26)), (size - 9, int(h * 0.26))], fill=(58, 35, 20, 255), width=5)
    for i in (0.3, 0.7):
        d.ellipse([size * i - 9, 0, size * i + 9, 24], fill=(58, 35, 20, 255))
    for r in range(3):
        for c in range(4):
            d.rounded_rectangle([30 + c * 46, int(h * 0.36) + r * 52, 52 + c * 46, int(h * 0.36) + 22 + r * 52], 4,
                                fill=(60, 141, 224, 255) if (r + c) % 3 else (255, 205, 40, 255))
    _cache[key] = _to_pm(im)
    return _cache[key]

def season_overlay(frame, cam, season, t):
    """flat colour panel + particles inside the room window (scene rect)."""
    x0, y0, x1, y1 = 1240, 280, 1835, 880
    cols = {"winter": (245, 235, 225), "spring": (150, 205, 120), "summer": (95, 200, 245), "autumn": (60, 140, 225)}
    A = cam.mat()
    def P(x, y):
        q = A @ np.array([x, y, 1.0]); return (int(q[0]), int(q[1]))
    cv2.rectangle(frame, P(x0, y0), P(x1, y1), cols[season], -1, cv2.LINE_AA)
    rnd = np.random.RandomState(7)
    for i in range(34):
        px = x0 + rnd.rand() * (x1 - x0)
        sp = 70 + rnd.rand() * 90
        py = y0 + ((rnd.rand() * (y1 - y0) + t * sp) % (y1 - y0))
        px += math.sin(t * 2 + i) * 18
        if season == "winter":
            cv2.circle(frame, P(px, py), int(7 * cam.z), (255, 255, 255), -1, cv2.LINE_AA)
        elif season == "spring":
            cv2.circle(frame, P(px, py), int(8 * cam.z), (190, 150, 240), -1, cv2.LINE_AA)
        elif season == "summer":
            if i < 1:
                cv2.circle(frame, P((x0 + x1) / 2 + 150, y0 + 120), int(70 * cam.z), (40, 205, 255), -1, cv2.LINE_AA)
        else:
            cv2.circle(frame, P(px, py), int(9 * cam.z), (30, 120, 235) if i % 2 else (40, 70, 200), -1, cv2.LINE_AA)
    cv2.rectangle(frame, P(x0, y0), P(x1, y1), INK, int(6 * cam.z), cv2.LINE_AA)
    cv2.line(frame, P((x0 + x1) / 2, y0), P((x0 + x1) / 2, y1), INK, int(6 * cam.z), cv2.LINE_AA)
    cv2.line(frame, P(x0, (y0 + y1) / 2), P(x1, (y0 + y1) / 2), INK, int(6 * cam.z), cv2.LINE_AA)

def kids(frame, cam, xs, y, h, t, laugh=False, alpha=1.0, idxs=(0, 3, 4, 5)):
    for j, (x, k) in enumerate(zip(xs, idxs)):
        if laugh:
            ph = t * 7 + j * 1.3
            up = abs(math.sin(ph)) * h * 0.22
            sprite(frame, cam, f"others/kid{k}.png", x, y - up, h, rot=math.sin(ph) * 7, sy=1 + 0.06 * math.sin(ph * 2), alpha=alpha)
        else:
            sprite(frame, cam, f"others/kid{k}.png", x, y, h, rot=math.sin(t * 1.3 + j) * 1.2, alpha=alpha)

# =====================================================================================
def shot1(f, t):  # 0-8 hat walks in
    cam = Cam(1700, 1481)
    x = lerp(900, 2580, t / 8.0)
    hat_walker(f, cam, x, 1840, 2.2, t * 1.75)
    return cam

def shot2(f, t):  # 8-17 top view, follow hat
    z = 1.35
    x = lerp(520, 2950, t / 9.0)
    y = 1500 + 28 * math.sin(t * 0.9)
    cam = Cam(clamp(x, 450, 2960), 1180, z)
    bg = "bg-square-top"
    sprite(f, cam, "others/baker-idle.png", 330, 1330, 190, alpha=0.5)
    sprite(f, cam, "others/barber.png", 2790, 930, 200, alpha=0.5)
    for j, k in enumerate((0, 3, 4, 5)):
        sprite(f, cam, f"others/kid{k}.png", 2380 + j * 70, 1350 + (j % 2) * 24, 120, alpha=0.5)
    hat_walker(f, cam, x, y, 0.85, t * 1.9)
    return cam

def shot3(f, t):  # 17-25 low angle, reveal Viko
    zoom = lerp(1.0, 1.1, t / 8)
    cam = Cam(1707, lerp(960, 1080, t / 8), zoom)
    gy, s = 1650, 3.3
    if t < 1.8:
        x = lerp(700, 1707, ease(t / 1.8))
        hat_walker(f, cam, x, gy, s, t * 1.8)
        return cam
    u = ease((t - 2.0) / 1.4)
    c = 1 - u
    legs = dict(legL=(-34 * c, 68 * c), legR=(34 * c, -68 * c), bob=11 * c)
    wave = 0.0 if t < 3.6 else 1.0
    head_dy = -talking(t) * 0.4
    armR = (lerp(10, 158, u), -8 * u)
    armL = (lerp(-8, -128, ease((t - 3.4) / 0.6)) + wave * 22 * math.sin(t * 9), 10)
    puff = 1 + 0.035 * max(0, math.sin((t - 4.6) * 3)) if t > 4.6 else 1
    hat_ = (lerp(0, 56, u), lerp(131, -6, u) + (4 * math.sin(t * 6) if t > 3.6 else 0), lerp(0, 16, u), lerp(2.2, 1.0, u))
    viko(f, cam, 1707, gy, s=s, hat=hat_, armR=armR, armL=armL, squash=puff, head_dy=head_dy, **legs)
    sparks(f, cam, 1707 + 30, gy - 300 * s * 0.9, t, 4.9, n=3, r=130, size=70)
    return cam

def shot4(f, t):  # 25-32 close, head turns toward the baker's voice
    cam = Cam(1707, 1000, 1.9, shake=(0, 0))
    gy, s = 1650, 3.3
    turn = ease((t - 0.6) / 1.2) * 0.55 - ease((t - 3.2) / 1.0) * 0.55
    hrot = -9 * ease((t - 0.6) / 1.2) + 9 * ease((t - 3.2) / 1.0)
    hat_dy = 16 * ease((t - 3.7) / 0.6)
    pull = ease((t - 3.4) / 0.4) - ease((t - 4.4) / 0.4)
    lean = 3 * ease((t - 4.5) / 1.2)
    viko(f, cam, 1707, gy, s=s, flip=-1, turn=turn, head_rot=hrot, head_dy=-talking(t + 25) * 0.4 + 5 * ease((t - 4.5) / 1.0),
         hat=(0, hat_dy, 0, 1.0), armR=(lerp(8, 152, pull), 0), armL=(-8, -6), lean=lean)
    mark(f, cam, "q", 1707 - 30, gy - 330 * s * 0.88, 150, t, 1.0, 3.0)
    return cam

def shot5(f, t):  # 32-41 profile walk, hat slides, hits the pole
    tw = 6.3
    xv = lerp(1350, 3205, ease(clamp((t - 0.8) / (tw - 0.8))) * 0.0 + clamp((t - 0.8) / (tw - 0.8)))
    walking = 0.8 <= t < tw
    hit = max(0.0, t - tw)
    xv -= 34 * ease(hit / 0.35)
    cam = Cam(clamp(xv + 160, 1500, 2873), 960, 1.0, shake=shake(t, tw, 16))
    # background kids
    kids(f, cam, [2450, 2590, 2730, 2870], 1450, 360, t, laugh=t > tw + 0.1, idxs=(0, 3, 4, 5))
    # baker crosses in front (right -> left)
    if t < 3.4:
        bx = lerp(2300, 520, t / 3.4)
        ph = t * 3.4
        sprite(f, cam, "others/baker-walk.png", bx, 1585 - abs(math.sin(ph * math.pi)) * 14, 500, rot=3 * math.sin(ph * math.pi), flip=-1)
    wp = walk_pose(t * 1.8, 1.0) if walking else walk_pose(0, 0.0)
    if walking:
        wp["armL"] = (-60 + 18 * math.sin(t * 5 + 1), 10)
        wp["armR"] = (118 + 22 * math.sin(t * 5), -12)
    else:
        wp["armL"], wp["armR"] = (-30, 10), (60, -10)
    slide = ease((t - 1.0) / 4.0)
    rec = ease((t - 7.4) / 1.0)
    hat_dy = 50 * slide * (1 - rec) + 6 * rec
    lean = -9 * ease(hit / 0.2) * (1 - ease((hit - 0.5) / 0.7))
    viko(f, cam, xv, 1500, s=3.1, flip=1, turn=0.92, hat=(0, hat_dy, 4 * slide, 1.0), lean=lean,
         head_dy=-talking(t + 32) * 0.4, **wp)
    if t > tw:
        sparks(f, cam, xv + 105, 1500 - 260 * 3.1, t, tw, n=5, r=110, size=64)
        mark(f, cam, "!", xv + 70, 1500 - 360 * 3.1 * 0.85, 120, t, tw + 0.15, tw + 1.6)
    return cam

def shot6(f, t):  # 41-47 view of the blank sign + white line, Viko's hand at the edge
    z = 1.0
    cam = Cam(lerp(1150, 2050, ease(t / 6)), 960, shake=(2 * math.sin(t * 2.1), 1.5 * math.cos(t * 1.7)))
    hx, hy = 250 + 9 * math.sin(t * 2.3), 1360 + 7 * math.cos(t * 2.9) - 30 * ease((t - 4.4) / 0.8)
    for A, B in (((-60, 1990), (110, 1760)), ((110, 1760), (int(hx - 6), int(hy + 40)))):
        cv2.line(f, A, B, INK, 16, cv2.LINE_AA)
    hd = _rp("hand")
    blit(f, hd, M3(hx, hy, 0, 100.0 / hd.shape[1]) @ M3(-hd.shape[1] / 2, -hd.shape[0] / 2))
    return cam

def shot7(f, t):  # 47-57 Viko small, from behind, toe to the line and back
    cam = Cam(1707, 1130, lerp(1.0, 1.12, t / 10))
    kids(f, cam, [470, 560, 650], 1500, 120, t, laugh=False, alpha=0.9, idxs=(0, 4, 5))
    step = ease((t - 1.5) / 1.5) - ease((t - 4.6) / 1.4)
    gy = 1650 - 95 * step
    lift = math.sin(clamp((t - 1.5) / 1.5) * math.pi) if t < 3.0 else (math.sin(clamp((t - 4.6) / 1.4) * math.pi) if 4.6 < t < 6.0 else 0)
    sway = math.sin(t * 1.3) * 1.2
    viko(f, cam, 1707, gy, s=2.5, legR=(-30 * lift, 40 * lift), footR=-20 * lift, bob=-3 * lift, lean=sway,
         head_dy=3 * ease((t - 6.5) / 1.0) - talking(t + 47) * 0.35, armL=(6, 4), armR=(-6, -4))
    if 2.9 < t < 3.5 or 5.8 < t < 6.3:
        draw_fx(f, cam, "dash", 1707 + (30 if t < 4 else -10), gy + 10, 55, rot=-10, alpha=0.7)
    return cam

def shot8(f, t):  # 57-63 room: Viko arrives, "ready!"
    cam = Cam(lerp(2800, 2330, ease(t / 6)), 960, 1.0)
    walk_end = 2.4
    if t < walk_end:
        x = lerp(3550, 2300, t / walk_end)
        wp = walk_pose(t * 1.9)
        viko(f, cam, x, 1650, s=3.2, flip=-1, turn=0.92, **wp)
        return cam
    u = ease((t - walk_end) / 0.5)
    pump = ease((t - 3.1) / 0.25) - ease((t - 3.5) / 0.4)
    viko(f, cam, 2300, 1650, s=3.2, flip=-1, turn=0.92 * (1 - u), bob=-4 * pump,
         armL=(lerp(-8, -55, u), lerp(0, 112, u)), armR=(lerp(8, 55, u), lerp(0, -112, u)),
         legL=(-12 * u, 0), legR=(12 * u, 0), squash=1 + 0.05 * pump, head_dy=-talking(t + 57) * 0.4)
    sparks(f, cam, 2300, 1650 - 300 * 3.2, t, 3.2, n=4, r=120, size=60)
    return cam

def shot9(f, t):  # 63-71 pack the bag, walk to the door
    cam = Cam(lerp(1950, 2750, ease((t - 3.5) / 4.0)), 1000, 1.0)
    # bag on the table until picked up
    pick = ease((t - 2.4) / 1.4)
    carried = t >= 3.8
    if not carried:
        bx, by = lerp(1680, 2150 - 55, pick), lerp(1100, 1500, pick)
        bag(f, cam, bx, by, lerp(300, 330, pick))
    x = 2150 if t < 3.6 else lerp(2150, 3050, ease((t - 3.6) / 4.2))
    flip = -1 if t < 3.6 else 1
    wp = walk_pose(t * 1.9) if t >= 3.6 else dict(legL=(0, 0), legR=(0, 0))
    if t < 3.6:
        wp.update(armR=(lerp(8, 110, pick), -10), armL=(10, 10))
    if carried:
        bag(f, cam, x - 70, 1650 - 70 * 3.2, 330, side=True)
    viko(f, cam, x, 1650, s=3.2, flip=flip, turn=0.92, **wp)
    return cam

def shot10(f, t):  # 71-76 hand on the handle, remembers the rope
    cam = Cam(3028, 1100, 1.4)
    s, gx, gy = 4.2, 3100, 1700
    up = ease(t / 0.9) - ease((t - 3.2) / 0.8)
    bag(f, cam, gx - 10, gy - 70 * s, 320 * 1.0 * 1.1)
    viko(f, cam, gx, gy, s=s, armR=(lerp(8, 165, up), 0), head_dy=-talking(t + 71) * 0.4,
         hat=(0, 0, 0, 1.0), lean=2 * math.sin(t * 3) * (1 - up))
    mark(f, cam, "!", gx - 10, gy - 330 * s * 0.9, 190, t, 1.6, 3.6)
    return cam

TRIPS = [("rope.png", 2480, 150, 1.0), ("teapot.png", 2150, 170, 1.25), ("ladder.png", 1850, 330, 1.6)]
def shot11(f, t):  # 76-88 back and forth, the bag grows
    door = 3050
    seg = 3.9
    i = min(2, int(t // seg))
    tt = t - i * seg
    item, ix, ih, _ = TRIPS[i]
    b = [1.0, 1.25, 1.55][i]
    if tt < 1.3:
        x, fl, ph = lerp(door, ix + 60, ease(tt / 1.3)), -1, tt * 2.2
        moving = True
    elif tt < 1.7:
        x, fl, ph, moving = ix + 60, -1, 0, False
    elif tt < 3.1:
        x, fl, ph, moving = lerp(ix + 60, door, ease((tt - 1.7) / 1.4)), 1, tt * 2.2, True
    else:
        x, fl, ph, moving = door, 1, 0, False
    cam = Cam(clamp(x - 150 * (1 if fl == 1 else -1), 700, 2873), 960, 1.0)
    for j, (it, xx, hh, _) in enumerate(TRIPS):
        if j > i or (j == i and tt < 1.7):
            sprite(f, cam, f"props/{it}", xx, 1730, hh)
        elif j == i and 1.7 <= tt < 2.7:
            u = (tt - 1.7) / 1.0
            sprite(f, cam, f"props/{it}", lerp(xx, door - 50, ease(u)), 1730 - 520 * math.sin(u * math.pi) * 0.9 - 250 * ease(u), hh * (1 - 0.5 * ease(u)))
    bag(f, cam, x - 70 * (1 if fl == 1 else -1) * 1.0, 1650 - 70 * 3.2, 330 * b, side=True, flip=1 if fl == 1 else -1)
    wp = walk_pose(ph) if moving else dict(legL=(0, 0), legR=(0, 0))
    viko(f, cam, x, 1650, s=3.2, flip=fl, turn=0.92, head_dy=-talking(t + 76) * 0.4, **wp)
    if tt >= 2.75 and tt < 3.1:
        draw_fx(f, cam, "dash", door - 40, 1500, 60, rot=0, alpha=0.8)
    return cam

def shot12(f, t):  # 88-94 top view, bag bigger than Viko
    cam = Cam(1707, 960, 1.0)
    wob = math.sin(t * 9) * 2.5
    bag(f, cam, 1850, 1560, 960, rot=wob, sx=1 + 0.02 * math.sin(t * 17), sy=1 + 0.03 * math.sin(t * 13))
    viko(f, cam, 1200, 1300, s=1.9, armL=(18, 8), armR=(-18, -8), head_dy=2 * math.sin(t * 5))
    if int(t * 3) % 2 == 0:
        draw_fx(f, cam, "dash", 1450, 800, 70, rot=-60, alpha=0.8)
    return cam

def shot13(f, t):  # 94-102 time passes: calendars fly, seasons change
    cam = Cam(lerp(1750, 2450, ease(t / 8)), 960, 1.0)
    season = ["winter", "spring", "summer", "autumn"][min(3, int(t // 2))]
    season_overlay(f, cam, season, t)
    # redraw frame parts of bg over window? the panel replaces the glass only
    for i in range(7):
        t0 = 0.3 + i * 0.9
        if t >= t0:
            u = (t - t0) / 3.2
            cx_ = lerp(1000 + i * 60, 3100, ease(u))
            cy_ = 520 + 160 * math.sin(u * 5 + i) - 220 * u
            spr = calendar()
            k = 0.62
            blit(f, spr, cam.mat() @ M3(cx_, cy_, 25 * math.sin(u * 8 + i), k) @ M3(-spr.shape[1] / 2, -spr.shape[0] / 2), alpha=clamp(1.2 - u))
    bag(f, cam, 2880 - 60, 1650 - 70 * 3.2, 330 * 1.55, side=True)
    viko(f, cam, 2880, 1650, s=3.2, flip=1, turn=0.92, armL=(-8, -4), armR=(6, 4), lean=1.5 * math.sin(t * 2),
         legL=(0, 0), legR=(0, 0))
    return cam

def shot14(f, t):  # 102-112 dragged along the floor, hits the door frame
    hit = 6.0
    cam = Cam(clamp((900 if t < 1.2 else (lerp(900, 2860, ((t - 1.2) / (hit - 1.2)) ** 1.6) if t < hit else 2824)) - 100, 600, 2873), 960, 1.0, shake=shake(t, hit, 20))
    if t < 1.2:
        x = 900
    elif t < hit:
        u = (t - 1.2) / (hit - 1.2)
        x = lerp(900, 2860, u * u * (3 - 2 * u * 0.0) * 0.0 + u ** 1.6)
    else:
        x = 2860 - 36 * ease((t - hit) / 0.3) + 0
    claw = abs(math.sin(t * 7)) if 1.2 <= t < hit else 0
    ly = 1180
    bagx = x + 30
    bag(f, cam, bagx, ly + 230, 600, rot=-3 * math.sin(t * 8) * (1 if t < hit else 0), sx=1.0)
    droop = ease((t - 7.4) / 1.2)
    viko(f, cam, x - 110, ly, s=3.0, lean=lerp(78, 86, droop), armL=(172 - 15 * claw, 6), armR=(168 + 14 * claw, -6),
         legL=(8, 0), legR=(-8, 0), head_dy=0, hat=(0, 0, 0, 1.0))
    if 1.2 < t < hit and int(t * 8) % 2 == 0:
        draw_fx(f, cam, "dash", x - 560, ly + 40, 90, rot=0, alpha=0.7)
    if t > hit:
        sparks(f, cam, x + 360, ly - 120, t, hit, n=5, r=130, size=80)
        mark(f, cam, "!", x + 90, ly - 480, 170, t, hit + 0.1, hit + 1.4)
    if t > 8.2:
        draw_fx(f, cam, "drop", x - 380 + 8 * math.sin(t * 3), ly - 360 + 20 * ((t * 1.4) % 1), 70, alpha=0.9)
    return cam

def shot15(f, t):  # 112-118 closing card
    cam = Cam(1707, 960, 1.0)
    gy, s = 1650, 3.0
    wave = math.sin(t * 9)
    pop = ease(t / 0.5)
    bag(f, cam, 1707, gy - 100 * s, 330 * 1.55 * 1.0)
    viko(f, cam, 1707, gy, s=s, armL=(-132 + 20 * wave, 8), armR=(8, 0), squash=1 + 0.02 * math.sin(t * 5),
         hat=(0, 8, 3 * math.sin(t * 4), 1.0), legL=(-6, 0), legR=(6, 0), head_dy=-talking(t + 112) * 0.5, lean=-2)
    draw_card(f, ["قسمت بعد"], 560, 470, scale=0.85 * pop, alpha=pop, w=760, size=112, rot=-3)
    draw_fx(f, cam, "arrow", 1707 + 20, 640 + 8 * math.sin(t * 5), 130 * pop, rot=90, alpha=pop)
    if t > 0.5:
        sparks(f, cam, 1707 + 40, gy - 300 * s * 0.88, t, 0.5 + 1.0 * int(t / 1.0) , n=3, r=130, size=60)
    return cam

SHOT_FN = [shot1, shot2, shot3, shot4, shot5, shot6, shot7, shot8, shot9, shot10, shot11, shot12, shot13, shot14, shot15]
SHOT_BG = ["bg-orange", "bg-square-top", "bg-square-low", "bg-square-wide", "bg-square-wide", "bg-signboard", "bg-signboard",
           "bg-room", "bg-room", "bg-room", "bg-room", "bg-room-top", "bg-room", "bg-room-top", "plain-yellow"]

def probe_cam(i, t):
    # camera is decided inside each shot; draw bg first by running the shot on a scratch frame
    scratch = np.zeros((H, W, 3), np.uint8)
    return SHOT_FN[i](scratch, t)

def render(i):
    t = i / FPS
    import engine
    engine.IDLE_T = t
    k = next(n for n, (a, b) in enumerate(SHOTS) if a <= t < b) if t < DUR else len(SHOTS) - 1
    tl = t - SHOTS[k][0]
    cam = probe_cam(k, tl)
    f = render_bg(SHOT_BG[k], cam.cx, cam.cy, cam.z, cam.sh)
    SHOT_FN[k](f, tl)
    for s, e, ch, lines, em in SUBS:
        draw_subtitle(f, lines, t, s, e)
    return f

def render_chunk(args):
    a, b = args
    return b"".join(render(i).tobytes() for i in range(a, b))

if __name__ == "__main__":
    args = sys.argv[1:]
    if "--stills" in args:
        j = args.index("--stills")
        ts = [float(x) for x in args[j + 1].split(",")]
        outdir = args[j + 2] if len(args) > j + 2 else "/tmp/work/stills"
        os.makedirs(outdir, exist_ok=True)
        for t in ts:
            cv2.imwrite(f"{outdir}/s{t:06.2f}.png", render(int(round(t * FPS))))
        sys.exit(0)
    out = args[0] if args else "/tmp/work/reel01_silent.mp4"
    n = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    chunks = [(a, min(n, a + 30)) for a in range(0, n, 30)]
    with Pool(4) as pool:
        for k, data in enumerate(pool.imap(render_chunk, chunks)):
            p.stdin.write(data)
            if k % 10 == 0:
                print("chunk", k, "/", len(chunks), flush=True)
    p.stdin.close(); p.wait()
    print("done", out)
