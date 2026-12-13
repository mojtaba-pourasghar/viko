#!/usr/bin/env python3
"""NFP reel 01 renderer (vertical). Run from repo root.
usage: render.py NFP/reel-01/voice OUTDIR [--stills t1,t2,...]"""
import sys, math, wave, json, subprocess, random, functools
import numpy as np, cv2, cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SR = 1080, 1920, 30, 24000
VD, OUT = sys.argv[1], sys.argv[2]
B = 'NFP/reel-01/backgrounds/'
RED, YEL, WHITE = (255, 84, 74), (255, 214, 92), (255, 255, 255)
F = lambda s: ImageFont.truetype('tools/fonts/Vazirmatn-ExtraBold.ttf', s)

# ---------------- voices ----------------
def load(f):
    w = wave.open(f)
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
CLIPS = {}
for s, ids in (('N', [f'n{i}' for i in range(1, 14)]), ('C', ['c1', 'c2'])):
    a = load(f'{VD}/{s}.wav'); segs = json.load(open(f'{VD}/{s}.json'))
    assert len(segs) == len(ids), (s, len(segs))
    for i, (x, y) in zip(ids, segs):
        CLIPS[i] = a[max(0, int((x - .06) * SR)):int((y + .12) * SR)]
dur = lambda i: len(CLIPS[i]) / SR

# ---------------- timeline ----------------
TXT = {
 'n1': ['ساعت ۹ شبه.', 'طوفان، قایقِ تو رو\nبا خودش می‌بره!'],
 'n2': ['چشمات رو که باز می‌کنی،', 'وسط یه جزیره‌ی خالی هستی.'],
 'n3': ['یه بطری پیدا می‌کنی.\nتوش نوشته:'],
 'n4': ['اگه صندوق تق‌تق کرد،\nاول خوب بشمار!'],
 'n5': ['ببین چی داری:', 'شیش جرعه آب،\nکه یکی‌ش رو خوردی.', 'سه تا نارگیل.\nو یه چراغ‌قوه.'],
 'n6': ['بارون می‌گیره!', 'تو آب بارون رو\nبا چی جمع می‌کنی؟'],
 'n7': ['با یه برگ بزرگ\nو یه پوسته‌ی نارگیل!'],
 'n8': ['با سنگا، بزرگ می‌نویسی: کمک!', 'که از آسمون دیده بشه.'],
 'n9': ['شب که می‌شه، یه عالمه\nردِ پای کوچیک برق می‌زنه.'],
 'c1': ['«اینا دیگه ردِ پای کیه؟»'],
 'n10': ['ردِ پاها می‌رسن\nبه یه صندوق قدیمی.'],
 'c2': ['«کسی اون توئه؟»'],
 'n11': ['یادت باشه... بشمار!'],
}
COL = {'n4': RED, 'n9': RED, 'n11': RED, 'c1': YEL, 'c2': YEL}

class Shot:
    def __init__(s, kind, day, voices=(), pre=.25, post=.5, extra=0, gap=.35, hud=None, card=False):
        s.kind, s.day, s.hud, s.card = kind, day, hud, card
        t = (1.5 if card else 0) + pre
        s.v = []
        for v in voices:
            if isinstance(v, (int, float)): t += v; continue
            s.v.append((v, t)); t += dur(v) + gap
        s.d = t - (gap if s.v else 0) + post + extra
    def at(s, i): return next(t for v, t in s.v if v == i)

MAIN = [
 Shot('storm', 1, ['n1'], pre=.3, post=.6),
 Shot('wake', 1, ['n2'], pre=.6, post=.8, hud=(6, 3, 100)),
 Shot('note', 1, ['n3', 'n4'], post=1.0),
 Shot('supplies', 2, ['n5'], card=True, post=1.0, hud=(5, 3, 90)),
 Shot('rain', 3, ['n6', 3.0, 'n7'], card=True, post=1.2, hud=(4, 3, 80)),
 Shot('stones', 4, ['n8'], card=True, post=1.6, hud=(5, 2, 60)),
 Shot('jungle', 5, ['n9', .6, 'c1'], card=True, pre=.5, post=1.2, hud=(3, 1, 40)),
 Shot('chest', 6, ['n10', .5, 'c2'], card=True, pre=.5, post=1.4, hud=(1, 1, 15)),
 Shot('knock', 7, ['n11'], card=True, post=7 * .85 + 1.6, hud=(1, 0, 5)),
]
END = {'instagram': Shot('end', 0, ['n12'], post=3.0), 'youtube': Shot('end', 0, ['n13'], post=3.0)}
ENDTXT = {'instagram': 'جوابت رو کامنت کن!', 'youtube': 'جوابت رو بلند بگو\nو از خونواده‌ت هم بپرس!'}
KNOCKS = [MAIN[8].at('n11') + dur('n11') + .9 + i * .85 for i in range(7)]

# ---------------- drawing helpers ----------------
def premul(img):
    a = np.array(img).astype(np.uint16)
    al = a[..., 3:4]
    return np.dstack([(a[..., 2::-1] * al // 255), al]).astype(np.uint8)

def blit(dst, src, x=0, y=0, op=1.0):
    """premultiplied BGRA over BGR"""
    h, w = src.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]
    if op < 1: s = cv2.convertScaleAbs(s, alpha=max(op, 0))
    inv = cv2.cvtColor(255 - s[..., 3], cv2.COLOR_GRAY2BGR)
    roi = dst[y0:y1, x0:x1]
    dst[y0:y1, x0:x1] = cv2.add(s[..., :3], cv2.multiply(roi, inv, scale=1 / 255))

def layer(draw):
    im = Image.new('RGBA', (W, H)); draw(ImageDraw.Draw(im), im)
    box = im.getbbox()
    return premul(im.crop(box)), box[0], box[1]

@functools.lru_cache(None)
def textl(s, y, size, col=WHITE):
    def d(dr, im):
        for i, l in enumerate(s.split('\n')):
            sz = size
            while F(sz).getlength(l, direction='rtl') > 960: sz -= 2
            dr.text((W / 2, y + i * size * 1.5), l, font=F(sz), fill=col, anchor='mm', direction='rtl',
                    stroke_width=7, stroke_fill=(0, 0, 0))
    return layer(d)

def _logo(dr, im):  # repo rule 20
    l = Image.open('art/brand/logo-horizontal-light.png').convert('RGBA'); l = l.crop(l.getbbox())
    l = l.resize((220, round(220 * l.height / l.width)), Image.LANCZOS)
    dr.rounded_rectangle((40, 165, 300, 201 + l.height), 36, fill=(255, 255, 255, 215)); im.alpha_composite(l, (60, 183))
LOGO = layer(_logo)

FA = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
@functools.lru_cache(None)
def hudl(day, water, nut, lamp):
    def d(dr, im):
        dr.rounded_rectangle((40, 340, 450, 610), 24, fill=(4, 6, 14, 170))
        t = lambda x, y, s, sz, c=WHITE, a='rm': dr.text((x, y), s, font=F(sz), fill=c, anchor=a, direction='rtl')
        t(420, 388, f'روز {day} از ۷'.translate(FA), 48)
        for i, (k, v, dot, low) in enumerate((('آب', f'{water} جرعه', (90, 170, 255), water <= 2),
                ('نارگیل', f'{nut} تا', (214, 150, 90), nut <= 1), ('چراغ', f'{lamp}٪', (255, 220, 90), lamp <= 20))):
            y = 462 + i * 55; dr.ellipse((396, y - 11, 418, y + 11), fill=dot)
            t(378, y, k, 34, (175, 180, 200)); t(70, y, v.translate(FA), 38, RED if low else WHITE, 'lm')
    return layer(d)

@functools.lru_cache(None)
def cardl(day):
    def d(dr, im):
        dr.text((W / 2, 780), f'روز {day}'.translate(FA), font=F(200), fill=WHITE, anchor='mm', direction='rtl', stroke_width=8, stroke_fill=(0, 0, 0))
        dr.rectangle((450, 910, 630, 918), fill=RED)
        dr.text((W / 2, 990), 'از ۷', font=F(62), fill=(195, 195, 205), anchor='mm', direction='rtl')
    return layer(d)

BG = {n: cv2.imread(B + n + '.png') for n in ('01-storm', '02-beach', '03-note', '04-supplies', '05-rain', '06-jungle', '07-chest')}
def camera(name, z=1.0, cx=540, cy=960, rot=0, dx=0, dy=0):
    M = cv2.getRotationMatrix2D((cx, cy), rot, z); M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(BG[name], M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def rgb(c): return tuple(v / 255 for v in c)
def hero(f, x, y, sc, head, t, pose='stand', mouth=0.0, lean=0.0, brows=1.0):
    """black stick kid; (x,y)=feet"""
    bw, bh = int(900 * sc) + 40, int(900 * sc) + 40
    ox, oy = int(x - bw / 2), int(y - bh + 70 * sc + 10)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, bw, bh); c = cairo.Context(surf)
    c.translate(x - ox, y - oy); c.scale(sc, sc)
    c.save(); c.scale(1, .16); c.arc(0, 0, 170, 0, 7); c.restore(); c.set_source_rgba(0, 0, 0, .4 if not lean else .2); c.fill()
    c.rotate(lean)
    K = (.04, .03, .055)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    def line(*p):
        c.move_to(*p[0])
        for q in p[1:]: c.line_to(*q)
        c.set_line_width(30); c.set_source_rgb(*K); c.stroke()
    br = math.sin(t * 2.6) * 5
    hip = (0, -200)
    if pose == 'walk':
        s = math.sin(t * 7)
        for k in (1, -1):
            a = s * k * .45; knee = (math.sin(a) * 110, -200 + math.cos(a) * 110)
            a2 = a - max(0, math.cos(t * 7) * k) * .6
            line(hip, knee, (knee[0] + math.sin(a2) * 105, knee[1] + math.cos(a2) * 105))
        br = abs(math.cos(t * 7)) * -12
    else:
        line(hip, (-70, 0)); line(hip, (70, 0))
    neck, sh = (0, -440 + br), (0, -390 + br)
    line(neck, hip)
    arms = {'stand': [(-105, -290, -112, -175), (105, -290, 112, -175)],
            'walk': [(-85 - 45 * math.sin(t * 7), -295, -100 - 110 * math.sin(t * 7), -200),
                     (85 - 45 * math.sin(t * 7), -295, 100 - 110 * math.sin(t * 7), -200)],
            'flail': [(-140, -430 + 50 * math.sin(t * 11), -215, -520 + 90 * math.sin(t * 11 + 1)),
                      (140, -430 + 50 * math.sin(t * 11 + 2), 215, -520 + 90 * math.sin(t * 11 + 3))],
            'wave': [(-105, -290, -112, -175), (150, -430, 190 + 60 * math.sin(t * 9), -560)],
            'think': [(-105, -290, -112, -175), (125, -300, 75, -420)],
            'carry': [(-120, -300, -35, -270 + br), (120, -300, 35, -270 + br)],
            'reach': [(-105, -290, -112, -175), (130, -355, 250, -365 + 8 * math.sin(t * 3))]}[pose]
    for ex, ey, hx, hy in arms: line(sh, (ex, ey + br), (hx, hy + br))
    hx, hy = math.sin(t * 1.3) * 6, -585 + br * 1.4
    c.arc(hx, hy, 155, 0, 7); c.set_source_rgb(*rgb(head)); c.fill_preserve(); c.set_source_rgb(*K); c.set_line_width(26); c.stroke()
    look = math.sin(t * .9) * 10
    blink = .12 if (t % 3.1) < .12 else 1
    for a in (-52, 52):
        c.save(); c.translate(hx + a + look, hy + 2); c.scale(20, 22 * blink); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgb(*K); c.fill()
    c.set_line_width(12)
    for k in (-1, 1):
        c.move_to(hx + k * 90 + look, hy - 37); c.line_to(hx + k * 30 + look, hy - 37 - 23 * brows); c.stroke()
    if mouth > .08:
        c.save(); c.translate(hx + look, hy + 72); c.scale(28, 8 + 30 * min(mouth, 1)); c.arc(0, 0, 1, 0, 7); c.restore(); c.fill()
    else:
        c.set_line_width(11); c.arc(hx + look, hy + 92, 38, 3.6, 5.8) if brows > 0 else c.arc(hx + look, hy + 42, 40, .5, 2.6); c.stroke()
    c.set_source_rgb(.84, .24, .2)
    c.arc(hx, hy - 58, 145, math.pi, 2 * math.pi); c.close_path(); c.fill()
    c.rectangle(hx + 20, hy - 88, 195, 34); c.fill()
    surf.flush()
    a = np.frombuffer(surf.get_data(), np.uint8).reshape(bh, surf.get_stride() // 4, 4)[:, :bw]
    blit(f, a, ox, oy)

R = random.Random(9)
DROPS = np.array([(R.uniform(-200, W), R.uniform(0, H), R.uniform(.7, 1.3)) for _ in range(260)])
def rain(f, t, strength=1.0):
    o = f.copy()
    for x, y, s in DROPS[:int(260 * strength)]:
        yy = (y + t * 1700 * s) % (H + 80) - 80; xx = (x + t * 420 * s) % (W + 200) - 200
        cv2.line(o, (int(xx), int(yy)), (int(xx + 14 * s), int(yy + 55 * s)), (255, 215, 180), 2, cv2.LINE_AA)
    cv2.addWeighted(o, .4, f, .6, 0, f)
FLIES = [(R.uniform(60, 1020), R.uniform(500, 1500), R.uniform(0, 6)) for _ in range(26)]
def motes(f, t, col=(160, 255, 210)):
    o = np.zeros((H // 4, W // 4, 3), np.uint8)
    for x, y, p in FLIES:
        xx = x + math.sin(t * .7 + p) * 40; yy = y + math.cos(t * .5 + p * 2) * 50
        k = .5 + .5 * math.sin(t * 2.5 + p * 3)
        cv2.circle(o, (int(xx / 4), int(yy / 4)), 3, tuple(int(v * k) for v in col[::-1]), -1, cv2.LINE_AA)
    o = cv2.add(o, cv2.GaussianBlur(o, (0, 0), 3))
    cv2.add(f, cv2.resize(o, (W, H)), f)
def glow(f, x, y, r, col, a):
    s = 2 * r; g = np.zeros((s // 4, s // 4), np.float32)
    yy, xx = np.mgrid[0:s // 4, 0:s // 4]
    g = np.clip(1 - np.hypot(xx - s / 8, yy - s / 8) / (s / 8), 0, 1) ** 2 * a * 255
    g = cv2.resize(g.astype(np.uint8), (s, s))
    src = np.dstack([(g.astype(np.uint16) * col[2 - i] // 255).astype(np.uint8) for i in range(3)])
    x0, y0, x1, y1 = max(x - r, 0), max(y - r, 0), min(x + r, W), min(y + r, H)
    f[y0:y1, x0:x1] = cv2.add(f[y0:y1, x0:x1], src[y0 - y + r:y1 - y + r, x0 - x + r:x1 - x + r])

# stones spelling "کمک"
def _stones():
    im = Image.new('L', (900, 440)); d = ImageDraw.Draw(im)
    d.text((450, 220), 'کمک', font=F(400), fill=255, anchor='mm', direction='rtl')
    a = np.array(im); pts = []
    for y in range(0, 440, 22):
        for x in range(0, 900, 22):
            if a[y:y + 22, x:x + 22].mean() > 115: pts.append((x + 11, y + 11))
    pts.sort(key=lambda p: -p[0])
    return [(int(90 + x), int(1140 + y * .95), R.uniform(10.5, 12)) for x, y in pts]
STONES = _stones()

MOUTH = {}
for i in ('c1', 'c2'):
    a = CLIPS[i]; MOUTH[i] = [min(1, float(np.sqrt(np.mean(a[k:k + 800] ** 2) if len(a[k:k + 800]) else 0)) * 7) for k in range(0, len(a), 800)]
def mouth(s, t):
    for i, at in s.v:
        if i in MOUTH and 0 <= t - at < dur(i): return MOUTH[i][int((t - at) * 30) % len(MOUTH[i])]
    return 0

ease = lambda x: (lambda u: u * u * (3 - 2 * u))(min(max(x, 0), 1))

# ---------------- scenes ----------------
def scene(s, t, T, end=None):
    """t: time in shot (after card), T: shot length"""
    p = t / T; k = s.kind
    if k == 'storm':
        f = camera('01-storm', 1.12 + .05 * p, rot=2.6 * math.sin(t * 2.1), dy=14 * math.sin(t * 2.9))
        hero(f, 540 + int(40 * math.sin(t * 2.1)), 1500, .72, (90, 112, 160), t, 'flail', brows=1.3, lean=.09 * math.sin(t * 2.1))
        rain(f, T0[0])
        for at in (1.1, T - 1.3):
            if 0 <= t - at < .35: f = cv2.addWeighted(f, 1, np.full_like(f, (255, 225, 210)), .55 * (1 - (t - at) / .35), 0)
    elif k == 'wake':
        f = camera('02-beach', 1.0 + .08 * p, cy=1100)
        u = ease((t - .7) / 1.1)
        hero(f, int(230 + 310 * u), 1500, .78, (214, 122, 128), t, 'stand' if t < 2.6 else 'think', lean=(1 - u) * 1.5, brows=1)
    elif k == 'note':
        f = camera('03-note', 1.0 + .22 * ease(p * 1.3), cy=780, rot=.8 * math.sin(t))
        glow(f, 540, 760, 620, (255, 190, 90), .10 + .05 * math.sin(t * 9) * math.sin(t * 5))
    elif k == 'supplies':
        a = s.at('n5') - 1.5; d = dur('n5'); u = (t - a) / d
        f = camera('04-supplies', 1.02 + .05 * p, cy=800, dy=230)
        for lo, hi, x, y, r in ((.2, .62, 525, 665, 320), (.62, .82, 365, 1040, 250), (.82, 1.3, 815, 1055, 230)):
            if lo <= u < hi:
                glow(f, x, y, r + 40, (150, 200, 255), .28)
                q = ease((u - lo) * d / .35)
                cv2.ellipse(f, (x, y), (r, int(r * .62)), 0, -90, -90 + 360 * q, (92, 214, 255), 7, cv2.LINE_AA)
    elif k == 'rain':
        n7 = s.at('n7') - 1.5; n6 = s.at('n6') - 1.5
        f = camera('05-rain', 1.02 + .1 * p, cy=1300)
        rain(f, T0[0], .9)
        for i in range(3):
            u = (t * 1.6 + i / 3) % 1
            cv2.ellipse(f, (540, 1440), (int(30 + 130 * u), int(8 + 32 * u)), 0, 0, 360, (int(255 - 60 * u),) * 3, 2, cv2.LINE_AA)
        hero(f, 225, 1620, .66, (70, 120, 150), t, 'think' if t < n7 else 'wave', brows=1 if t < n7 else -.6)
        q = t - (n6 + dur('n6') + .35)
        if 0 <= q < 3 * .9:
            blit(f, *textl('۳۲۱'[int(q / .9)], 560, 240, YEL))
    elif k == 'stones':
        f = camera('02-beach', 1.12, cy=1500, dx=-30 + 60 * p)
        n = int(len(STONES) * ease((t - .5) / (T - 2.0)))
        for x, y, r in STONES[:n]:
            cv2.ellipse(f, (x + 4, y + 6), (int(r), int(r * .7)), 0, 0, 360, (20, 12, 26), -1, cv2.LINE_AA)
            cv2.ellipse(f, (x, y), (int(r), int(r * .7)), 0, 0, 360, (206, 205, 222), -1, cv2.LINE_AA)
        done = n >= len(STONES)
        tx = STONES[min(n, len(STONES) - 1)][0]
        hero(f, 540 if done else int(540 + (tx - 540) * .55), 1180, .52, (196, 105, 118), t, 'wave' if done else 'carry', brows=-.4 if done else .8)
    elif k == 'jungle':
        c1 = s.at('c1') - 1.5
        f = camera('06-jungle', 1.0 + .2 * ease(p), cy=900, dy=6 * abs(math.sin(t * 7)) if t < c1 - .4 else 0)
        for i in range(10):
            q = i / 9; y = int(920 + q * q * 900); x = int(540 + (-1) ** i * (14 + q * 120))
            a = max(0, math.sin(t * 4 - (9 - i) * .7))
            if a > .2 and y < 1750: glow(f, x, y, int(30 + q * 120), (130, 255, 210), .35 * a)
        motes(f, t)
        walking = t < c1 - .4
        hero(f, int(230 + 110 * ease(t / max(c1 - .4, .1))), 1590, .74, (84, 142, 154), t, 'walk' if walking else 'think', mouth(s, t + 1.5), brows=1.4)
    elif k == 'chest':
        f = camera('07-chest', 1.0 + .28 * ease(p), cy=1080)
        glow(f, 540, 1040, 420, (255, 170, 80), .14 + .10 * max(0, math.sin(t * 6.5)) ** 8)
        c2 = s.at('c2') - 1.5
        walking = t < c2 - .5
        hero(f, int(-60 + 280 * ease(t / (c2 - .5))), 1640, .72, (176, 74, 74), t, 'walk' if walking else 'reach', mouth(s, t + 1.5), brows=1.3)
    elif k == 'knock':
        amp = 0; hit = None
        for i, at in enumerate(KNOCKS):
            q = t - (at - 1.5)
            if 0 <= q < .4: amp = 1 - q / .4; hit = i
        f = camera('07-chest', 1.22 + .1 * p, cy=1080, dx=26 * amp * math.sin(t * 70), dy=18 * amp * math.cos(t * 90))
        glow(f, 540, 1040, 520, (255, 120, 60), .12 + .45 * amp)
        hero(f, 190, 1650, .66, (176, 74, 74), t, 'stand', brows=1.5, lean=-.05 * amp)
        if hit is not None:
            x, y = ((280, 760), (810, 720), (300, 930), (790, 940), (330, 700), (760, 790), (540, 650))[hit]
            im, bx, by = textl('تق!', y, 130, RED); blit(f, im, bx + x - 540, by, amp ** .5)
    else:  # end card
        f = camera('07-chest', 1.3 + .05 * p, cy=1080)
        f = cv2.GaussianBlur(f, (0, 0), 7)
        f = cv2.convertScaleAbs(f, alpha=.55)
        v = END[end].at('n12' if end == 'instagram' else 'n13'); d = dur('n12' if end == 'instagram' else 'n13')
        blit(f, *textl('تو چند تا تق شمردی؟', 560, 78), op=ease((t - v) / .3))
        blit(f, *textl('درِ صندوق رو باز می‌کنی؟', 720, 70, YEL), op=ease((t - v - d * .25) / .3))
        q = ease((t - v - d * .55) / .3)
        blit(f, *textl(ENDTXT[end], 1330, 82, RED), op=q)
        hero(f, 540, 1210, .42, (176, 74, 74), t, 'wave', brows=-.6)
    return f

def subtitles(f, s, t):
    for vid, at in s.v:
        if vid not in TXT or not (at <= t < at + dur(vid) + .25): continue
        parts = TXT[vid]; total = sum(len(x) for x in parts); acc = 0
        for i, part in enumerate(parts):
            acc += len(part)
            if (t - at) / dur(vid) <= acc / total or i == len(parts) - 1: break
        y = 1560 if s.kind != 'stones' else 1660
        if part.count('\n'): y -= 50
        blit(f, *textl(part, y, 60, COL.get(vid, WHITE)))
        return

T0 = [0.0]
def frame(s, t, g, end=None):
    T0[0] = g
    cd = 1.5 if s.card else 0
    if t < cd:
        f = scene(s, 0, s.d - cd, end)
        f = cv2.convertScaleAbs(f, alpha=.18 + .5 * ease((t - 1.15) / .35))
        blit(f, *cardl(s.day), op=min(ease(t / .2), 1 - ease((t - 1.2) / .3)))
    else:
        f = scene(s, t - cd, s.d - cd, end)
        if s.hud:
            w, n, l = s.hud
            if s.kind == 'rain':
                u = ease((t - s.at('n7')) / (dur('n7') + .8)); w = int(round(4 + 3 * u))
            blit(f, *hudl(s.day, w, n, l))
        if s.kind == 'storm' and t < 1.4: im, bx, by = cardl(1); blit(f, im, bx, by - 330, 1 - ease((t - 1.0) / .4))
        subtitles(f, s, t)
        if s.kind != 'end' and t > s.d - .12: f = cv2.convertScaleAbs(f, alpha=max(0, (s.d - t) / .12))
    blit(f, *LOGO)
    return f

# ---------------- audio ----------------
RNG = np.random.default_rng(4)
def noise(n, lo, hi):
    X = np.fft.rfft(RNG.standard_normal(n)); fr = np.fft.rfftfreq(n, 1 / SR)
    X *= 1 / (1 + (lo / np.maximum(fr, 1)) ** 4) / (1 + (fr / hi) ** 4)
    y = np.fft.irfft(X, n); return (y / (np.abs(y).max() + 1e-9)).astype(np.float32)
def tl(n): return np.arange(n) / SR
def fade(a, i=.3, o=.4):
    a = a.copy(); ni, no = min(int(i * SR), len(a)), min(int(o * SR), len(a))
    a[:ni] *= np.linspace(0, 1, ni); a[-no:] *= np.linspace(1, 0, no); return a
def rain_s(d): n = int(d * SR); return fade(noise(n, 900, 7000) * .5)
def waves_s(d): n = int(d * SR); return fade(noise(n, 120, 1400) * (.25 + .75 * np.sin(tl(n) * 1.5) ** 2))
def thunder(): n = int(2.2 * SR); return noise(n, 25, 260) * np.exp(-tl(n) * 1.8) * np.minimum(1, tl(n) * 30)
def crickets(d):
    n = int(d * SR); x = tl(n)
    return fade(np.sin(2 * np.pi * 4300 * x) * (np.sin(2 * np.pi * 28 * x) > 0) * ((x % .9) < .35) * .5)
def wind(d): n = int(d * SR); return fade(noise(n, 200, 800) * (.5 + .5 * np.sin(tl(n) * .9)), .8, .8)
def knock():
    n = int(.35 * SR); x = tl(n)
    return (np.sin(2 * np.pi * 135 * x) + .6 * np.sin(2 * np.pi * 290 * x)) * np.exp(-x * 22) * .7 + noise(n, 800, 4000) * np.exp(-x * 120) * .5
def beat():
    n = int(.25 * SR); x = tl(n); return np.sin(2 * np.pi * 58 * x) * np.exp(-x * 18)
def tick(f=2200): n = int(.06 * SR); x = tl(n); return np.sin(2 * np.pi * f * x) * np.exp(-x * 90)
def pluck(f, d=.9):
    n = int(d * SR); x = tl(n)
    return (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 4 * x) * np.exp(-x * 20)) * np.exp(-x * 5) * np.minimum(1, x * 300)
def boom(): n = int(1.0 * SR); x = tl(n); return np.sin(2 * np.pi * (90 - 40 * x) * x) * np.exp(-x * 4)
def chime():
    out = np.zeros(int(1.6 * SR), np.float32)
    for i, f in enumerate((523, 659, 784, 1047)):
        a = pluck(f, 1.2); o = int(i * .12 * SR); out[o:o + len(a)] += a[:len(out) - o]
    return out

def audio(shots, total, end):
    n = int(total * SR) + SR
    voice = np.zeros(n, np.float32); bed = np.zeros(n, np.float32)
    def put(buf, a, t, g=1.0):
        o = int(t * SR); a = a[:max(0, n - o)]; buf[o:o + len(a)] += a.astype(np.float32) * g
    t0 = 0
    for s in shots:
        cd = 1.5 if s.card else 0; k = s.kind; d = s.d
        for v, at in s.v:
            a = CLIPS[v]; put(voice, a / (np.abs(a).max() + 1e-6), t0 + at, .9)
        if s.card: put(bed, boom(), t0, .5)
        b = t0 + cd; L = d - cd
        if k == 'storm':
            put(bed, rain_s(d), t0, .22); put(bed, waves_s(d), t0, .25); put(bed, thunder(), t0 + 1.1, .7); put(bed, thunder(), t0 + d - 1.3, .6)
        if k in ('wake', 'stones'): put(bed, waves_s(L), b, .2)
        if k == 'note':
            for i, fq in enumerate((220, 262, 330, 311, 220, 262, 330, 415)): put(bed, pluck(fq), b + .2 + i * .75, .16)
        if k == 'supplies':
            for i in range(int(L * 2)): put(bed, tick(1800 if i % 2 else 2400), b + i * .5, .12)
        if k == 'rain':
            put(bed, rain_s(L), b, .2)
            q = t0 + s.at('n6') + dur('n6') + .35
            for i in range(3): put(bed, pluck(660, .5), q + i * .9, .35)
            put(bed, chime(), t0 + s.at('n7') - .15, .3)
        if k == 'stones':
            for i in range(int((L - 2.0) * 4)): put(bed, tick(900 + 200 * (i % 3)), b + .5 + i * .25, .14)
        if k == 'jungle': put(bed, crickets(s.at('c1') - cd - .35), b, .12); put(bed, wind(L), b, .14)
        if k == 'chest':
            put(bed, wind(L), b, .2)
            for i in range(int(L / .96)): put(bed, beat(), b + i * .96, .55); put(bed, beat(), b + i * .96 + .22, .4)
        if k == 'knock':
            put(bed, wind(L), b, .08)
            for at in KNOCKS: put(bed, knock(), t0 + at, .95)
        if k == 'end': put(bed, chime(), t0 + .05, .4)
        # soft original music under story shots
        if k not in ('knock',):
            seq = (220, 330, 262, 330, 196, 294, 247, 294) if k != 'end' else (262, 330, 392, 523, 392, 330, 294, 392)
            step = .5 if k != 'end' else .36
            for i in range(int(d / step)): put(bed, pluck(seq[i % 8]), t0 + i * step, .07 if k != 'end' else .13)
        t0 += d
    env = cv2.GaussianBlur(np.abs(voice).reshape(-1, 1), (1, 4801), 1200).ravel()
    mix = voice + bed * (1 - .55 * np.clip(env * 8, 0, 1))
    mix = np.tanh(mix[:int(total * SR)] * 1.1)
    w = wave.open(f'{OUT}/{end}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 30000).astype(np.int16).tobytes()); w.close()

# ---------------- render ----------------
def render(shots, path, g0, end=None):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    g = g0
    for s in shots:
        for i in range(round(s.d * FPS)):
            p.stdin.write(frame(s, i / FPS, g, end).tobytes()); g += 1 / FPS
        print(s.kind, round(s.d, 2), flush=True)
    p.stdin.close(); assert p.wait() == 0

frames = lambda shots: sum(round(s.d * FPS) for s in shots)
for s in MAIN + list(END.values()): s.d = round(s.d * FPS) / FPS
if '--stills' in sys.argv:
    for x in sys.argv[sys.argv.index('--stills') + 1].split(','):
        t = float(x); acc = 0
        for s in MAIN + [END['instagram']]:
            if t < acc + s.d: cv2.imwrite(f'{OUT}/still-{int(t):03d}.jpg', frame(s, t - acc, t, 'instagram')); break
            acc += s.d
    print('total', sum(s.d for s in MAIN) + END['instagram'].d)
    sys.exit()

mt = sum(s.d for s in MAIN)
render(MAIN, f'{OUT}/main.mp4', 0)
for name, e in END.items():
    render([e], f'{OUT}/end-{name}.mp4', mt, name)
    audio(MAIN + [e], mt + e.d, name)
    open(f'{OUT}/list.txt', 'w').write(f"file 'main.mp4'\nfile 'end-{name}.mp4'\n")
    out = f'{OUT}/reel-01-{"instagram" if name == "instagram" else "youtube-shorts"}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt', '-i', f'{OUT}/{name}.wav',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
    print(out, mt + e.d)
