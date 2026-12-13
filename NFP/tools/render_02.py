#!/usr/bin/env python3
"""NFP reel 02 renderer (vertical). Run from repo root.
usage: render_02.py NFP/reel-02/voice OUTDIR [--stills t1,t2,...]"""
import sys, math, wave, json, subprocess, random, functools
import numpy as np, cv2, cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, SR = 1080, 1920, 30, 24000
VD, OUT = sys.argv[1], sys.argv[2]
B = 'NFP/reel-02/backgrounds/'; B1 = 'NFP/reel-01/backgrounds/'
RED, YEL, WHITE, GRN = (255, 84, 74), (255, 214, 92), (255, 255, 255), (120, 240, 170)
F = lambda s: ImageFont.truetype('tools/fonts/Vazirmatn-ExtraBold.ttf', s)
# shared drawing and sound helpers from the reel 01 renderer
_s = open('NFP/tools/render.py').read()
cut = lambda a, b: _s[_s.index(a):_s.index(b)]
exec(cut('# ---------------- drawing helpers', '@functools.lru_cache(None)\ndef hudl'))
exec(cut('def rgb(c): return', '# stones spelling'))
ease = lambda x: (lambda u: u * u * (3 - 2 * u))(min(max(x, 0), 1))
exec(cut('# ---------------- audio ----------------', 'def audio(shots'))

# ---------------- voices ----------------
def load(f):
    w = wave.open(f); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
CLIPS = {}
for name, ids in (('N1', [f'n{i}' for i in range(1, 9)]), ('N2', [f'n{i}' for i in range(9, 17)]),
                  ('N3', [f'n{i}' for i in range(17, 25)]), ('C', ['c1', 'c2', 'c3']), ('C4', ['c4'])):
    a = load(f'{VD}/{name}.wav'); segs = json.load(open(f'{VD}/{name}.json')); assert len(segs) == len(ids), name
    for i, (x, y) in zip(ids, segs): CLIPS[i] = a[max(0, int((x - .06) * SR)):int((y + .12) * SR)]
dur = lambda i: len(CLIPS[i]) / SR

TXT = {
 'n1': ['دیشب هفت تا تق شنیدی.', 'درست شمردی؟', 'حالا درِ صندوق رو باز کن…\nآروم… آروم‌تر!'],
 'c1': ['«وای! تو بودی در می‌زدی؟!»'],
 'n2': ['یه میمون کوچولو!', 'ردِ پاها هم مالِ خودش بود.'],
 'n3': ['زیر صندوق یه نقشه‌ست.\nپشتش نوشته:'],
 'n4': ['کشتی روز چهاردهم رد می‌شه.', 'دیر برسی، رفته!'],
 'n5': ['یهو میمون نقشه رو می‌قاپه!'],
 'c2': ['«وایسا! کجا می‌بریش؟»'],
 'n6': ['بدو! بدو!'],
 'n7': ['یه پل طنابی،\nروی یه درّه‌ی گنده!', 'فقط روی تخته‌های سالم\nپا بذار.', 'چند تا سالمه؟ بشمار!'],
 'n8': ['پنج تا!'],
 'n9': ['قیییژ! طناب داره پاره می‌شه!', 'یک… دو… سه… بپر!'],
 'n10': ['میمونه فرار نمی‌کرد!', 'داشت راه رو نشونت می‌داد.'],
 'c3': ['«آب! نارگیل! پیداشون کردیم!»'],
 'n11': ['طوفان برگشته!\nنقشه داره خیس می‌شه.', 'کجا قایمش می‌کنی؟'],
 'n12': ['توی بطری!\nدرش رو هم سفت می‌بندی.'],
 'n13': ['باید پرچم بزنی\nتا کشتی ببیندت.', 'وسط این همه سبز و آبی،\nکدوم رنگ بهتر دیده می‌شه؟'],
 'n14': ['قرمز!'],
 'n15': ['نقشه می‌گه از غار رد شو.', 'تق… تق… از همه طرف!', 'یه عالمه چشم\nداره نگات می‌کنه.'],
 'c4': ['«همه‌ی خونواده‌تن؟!»'],
 'n16': ['درِ سنگی بسته‌ست.\nمیمونا می‌زنن:', 'تق. تق‌تق. تق‌تق‌تق.', 'بعدی چند تاست؟'],
 'n17': ['چهار تا!'],
 'n18': ['آب دریا داره میاد بالا!', 'چراغت داره خاموش می‌شه!'],
 'n19': ['دنبال برقِ ردِ پاها برو!'],
 'n20': ['سه… دو… یک… بیرون!', 'یه نفس راحت بکش.'],
 'n21': ['بوووق! کشتی اومده!', 'پشت نقشه نوشته:', 'قایقی رو بردار که\nنه قرمزه، نه سوراخ.'],
}
COL = {'n4': RED, 'n9': RED, 'n18': RED, 'c1': YEL, 'c2': YEL, 'c3': YEL, 'c4': YEL, 'n8': GRN, 'n14': RED, 'n17': GRN}

class Shot:
    def __init__(s, kind, day, voices=(), pre=.25, post=.5, hud=None, card=False):
        s.kind, s.day, s.hud, s.card = kind, day, hud, card
        t = (1.5 if card else 0) + pre; s.v = []
        for v in voices:
            if isinstance(v, (int, float)): t += v; continue
            s.v.append((v, t)); t += dur(v) + .35
        s.d = round((t - (.35 if s.v else 0) + post) * FPS) / FPS
    def at(s, i): return next(t for v, t in s.v if v == i) - (1.5 if s.card else 0)

MAIN = [
 Shot('chest', 7, ['n1'], pre=.9, post=1.0, hud=(1, 0, 5)),
 Shot('monkey', 7, ['c1', 'n2'], pre=.9, post=.8, hud=(1, 0, 5)),
 Shot('map', 8, ['n3', .2, 'n4'], card=True, post=1.0, hud=(1, 0, 100)),
 Shot('chase', 8, ['n5', 'c2', 'n6'], post=1.2, hud=(1, 0, 100)),
 Shot('bridge', 9, ['n7', 3.3, 'n8'], card=True, post=1.6, hud=(1, 0, 90)),
 Shot('rope', 9, ['n9'], post=1.0, hud=(1, 0, 90)),
 Shot('water', 10, ['n10', .3, 'c3'], card=True, post=1.2, hud=(6, 2, 80)),
 Shot('storm', 11, ['n11', 3.0, 'n12'], card=True, post=1.0, hud=(5, 2, 60)),
 Shot('flags', 11, ['n13', 3.0, 'n14'], post=1.0, hud=(5, 2, 60)),
 Shot('cave', 12, ['n15', .4, 'c4'], card=True, post=1.0, hud=(4, 1, 40)),
 Shot('door', 12, ['n16', 3.4, 'n17'], post=1.9, hud=(4, 1, 40)),
 Shot('flood', 13, ['n18', .3, 'n19'], card=True, post=1.0, hud=(2, 1, 15)),
 Shot('exit', 13, ['n20'], post=1.0, hud=(1, 0, 10)),
 Shot('boats', 14, ['n21'], card=True, pre=.8, post=1.0, hud=(1, 0, 5)),
]
END = {'instagram': Shot('end', 0, ['n22', .3, 'n23'], pre=.3, post=1.8), 'youtube': Shot('end', 0, ['n22', .3, 'n24'], pre=.3, post=1.8)}

@functools.lru_cache(None)
def hudl(day, water, nut, lamp):
    def d(dr, im):
        dr.rounded_rectangle((40, 340, 450, 610), 24, fill=(4, 6, 14, 170))
        t = lambda x, y, s, sz, c=WHITE, a='rm': dr.text((x, y), s, font=F(sz), fill=c, anchor=a, direction='rtl')
        t(420, 388, f'روز {day} از ۱۴'.translate(FA), 48)
        for i, (k, v, dot, low) in enumerate((('آب', f'{water} جرعه', (90, 170, 255), water <= 2),
                ('نارگیل', f'{nut} تا', (214, 150, 90), nut <= 0), ('چراغ', f'{lamp}٪', (255, 220, 90), lamp <= 20))):
            y = 462 + i * 55; dr.ellipse((396, y - 11, 418, y + 11), fill=dot)
            t(378, y, k, 34, (175, 180, 200)); t(70, y, v.translate(FA), 38, RED if low else WHITE, 'lm')
    return layer(d)
@functools.lru_cache(None)
def cardl(day):
    def d(dr, im):
        dr.text((W / 2, 780), f'روز {day}'.translate(FA), font=F(200), fill=WHITE, anchor='mm', direction='rtl', stroke_width=8, stroke_fill=(0, 0, 0))
        dr.rectangle((450, 910, 630, 918), fill=RED)
        dr.text((W / 2, 990), 'از ۱۴', font=F(62), fill=(195, 195, 205), anchor='mm', direction='rtl')
    return layer(d)

BG = {n: cv2.imread(B + n + '.png') for n in ('08-map', '09-bridge', '10-waterfall', '11-cave', '12-door', '13-flood', '14-boats')}
BG.update({n: cv2.imread(B1 + n + '.png') for n in ('02-beach', '05-rain', '06-jungle', '07-chest')})
def camera(img, z=1.0, cx=540, cy=960, rot=0, dx=0, dy=0):
    if isinstance(img, str): img = BG[img]
    M = cv2.getRotationMatrix2D((cx, cy), rot, z); M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------------- props ----------------
def canvas(f, x, y, bw, bh, draw):
    """draw with cairo in a box whose bottom centre is (x,y); origin = that point"""
    ox, oy = int(x - bw / 2), int(y - bh + 40)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, bw, bh); c = cairo.Context(surf); c.translate(x - ox, y - oy)
    draw(c); surf.flush()
    blit(f, np.frombuffer(surf.get_data(), np.uint8).reshape(bh, surf.get_stride() // 4, 4)[:, :bw], ox, oy)
def ell(c, x, y, rx, ry, col, a=1):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgba(*rgb(col), a); c.fill()
def stroke(c, pts, w, col):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.set_line_width(w); c.set_source_rgb(*rgb(col)); c.stroke()
def monkey(f, x, y, sc, t, run=False, mapp=False, face=1, mouth_=.0):
    FUR, SKIN, K = (138, 84, 48), (236, 190, 140), (30, 16, 10)
    def d(c):
        c.scale(sc * face, sc)
        hop = -abs(math.sin(t * 9)) * 45 if run else -abs(math.sin(t * 2.5)) * 8
        ell(c, 0, 0, 90, 16, (0, 0, 0), .35); c.translate(0, hop)
        c.set_line_width(20); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*rgb(FUR))
        c.move_to(-45, -70); c.curve_to(-170, -60, -180, -220 + 20 * math.sin(t * 4), -110, -215); c.curve_to(-70, -205, -85, -160, -115, -170); c.stroke()
        s = math.sin(t * 9) * 35 if run else 0
        stroke(c, [(-25, -60), (-45 + s, -5)], 30, FUR); stroke(c, [(25, -60), (45 - s, -5)], 30, FUR)
        ell(c, 0, -105, 62, 76, FUR); ell(c, 0, -92, 38, 48, SKIN)
        for k in (-1, 1): stroke(c, [(k * 40, -135), (k * 95, -105 - (60 if not run and k > 0 and mouth_ > .1 else 0))], 26, FUR)
        for k in (-1, 1): ell(c, k * 92, -245, 34, 34, FUR); ell(c, k * 92, -245, 18, 18, SKIN)
        ell(c, 0, -235, 92, 84, FUR); ell(c, -26, -245, 36, 38, SKIN); ell(c, 26, -245, 36, 38, SKIN); ell(c, 0, -205, 52, 40, SKIN)
        blink = .12 if (t % 2.7) < .12 else 1
        for k in (-1, 1): ell(c, k * 26, -245, 13, 16 * blink, K); ell(c, k * 26 + 4, -251, 4, 4 * blink, (255, 255, 255))
        ell(c, -7, -214, 4, 3, K); ell(c, 7, -214, 4, 3, K)
        if mouth_ > .1: ell(c, 0, -190, 16, 8 + 12 * min(mouth_, 1), K)
        else: c.set_line_width(6); c.set_source_rgb(*rgb(K)); c.arc(0, -205, 26, .6, 2.5); c.stroke()
        if mapp:
            c.save(); c.translate(105, -135); c.rotate(.15 + .2 * math.sin(t * 9)); c.rectangle(-45, -60, 90, 70); c.set_source_rgb(*rgb((232, 211, 164))); c.fill()
            stroke(c, [(-28, -10), (-5, -35), (18, -25), (28, -45)], 6, (138, 42, 32)); c.restore()
    canvas(f, x, y, int(560 * sc) + 60, int(520 * sc) + 80, d)
def coconut(f, x, y, sc):
    def d(c):
        c.scale(sc, sc); ell(c, 0, -60, 66, 62, (90, 50, 26)); ell(c, -18, -80, 28, 24, (128, 80, 44))
        for dx, dy in ((-6, -86), (20, -72), (-2, -64)): ell(c, dx, dy, 8, 8, (36, 18, 6))
    canvas(f, x, y, int(180 * sc) + 20, int(180 * sc) + 50, d)
def bottle(f, x, y, sc, inside):
    def d(c):
        c.scale(sc, sc); c.rotate(-.12)
        ell(c, 0, -120, 80, 130, (60, 150, 130), .75); c.rectangle(-28, -300, 56, 70); c.set_source_rgba(.24, .59, .5, .85); c.fill()
        c.rectangle(-32, -325, 64, 34); c.set_source_rgb(*rgb((110, 66, 30))); c.fill()
        if inside:
            c.rectangle(-30, -180, 60, 120); c.set_source_rgb(*rgb((232, 211, 164))); c.fill()
            stroke(c, [(-18, -90), (2, -130), (14, -150)], 6, (138, 42, 32))
        ell(c, -40, -150, 10, 70, (255, 255, 255), .35)
    canvas(f, x, y, int(260 * sc) + 40, int(400 * sc) + 60, d)
def flag(f, x, y, col, t, on):
    def d(c):
        stroke(c, [(0, 0), (0, -430)], 18, (90, 60, 36))
        c.move_to(8, -425)
        for i in range(1, 9): c.line_to(8 + i * 26, -425 + i * 9 + 12 * math.sin(t * 6 - i * .8))
        for i in range(8, -1, -1): c.line_to(8 + i * 26, -285 - i * 9 + 12 * math.sin(t * 6 - i * .8))
        c.close_path(); c.set_source_rgb(*rgb(col)); c.fill()
    if on: glow(f, x + 90, y - 350, 260, (255, 120, 80), .45)
    canvas(f, x, y, 520, 520, d)

def chest_open():
    """approved chest scene with the lid raised"""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 700, 640); c = cairo.Context(s); c.translate(350, 420)
    ell(c, 0, 10, 235, 74, (22, 10, 6)); ell(c, 0, 16, 200, 52, (255, 200, 90), .85)
    c.save(); c.translate(0, -165); c.scale(232, 150); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.close_path(); c.set_source_rgb(*rgb((78, 38, 20))); c.fill()
    c.rectangle(-232, -168, 464, 62); c.set_source_rgb(*rgb((62, 28, 16))); c.fill()
    c.rectangle(-232, -112, 464, 24); c.set_source_rgb(*rgb((255, 200, 80))); c.fill()
    for x in (-170, 142): c.rectangle(x, -285, 28, 197); c.set_source_rgb(*rgb((28, 28, 38))); c.fill()
    s.flush(); a = np.frombuffer(s.get_data(), np.uint8).reshape(640, 700, 4)
    img = BG['07-chest'].copy(); blit(img, a, 540 - 350, 1003 - 420); return img
BG['chest-open'] = chest_open()

MOUTH = {}
for i in ('c1', 'c2', 'c3', 'c4'):
    a = CLIPS[i]; MOUTH[i] = [min(1, float(np.sqrt(np.mean(a[k:k + 800] ** 2) if len(a[k:k + 800]) else 0)) * 7) for k in range(0, len(a), 800)]
def mouth(s, t):
    T = t + (1.5 if s.card else 0)
    for i, at in s.v:
        if i in MOUTH and 0 <= T - at < dur(i): return MOUTH[i][int((T - at) * 30) % len(MOUTH[i])]
    return 0
def flash(f, a, col=(255, 240, 210)):
    if a > 0: cv2.addWeighted(f, 1, np.full_like(f, col[::-1]), min(a, 1), 0, f)
def plank(i):
    u = i / 7; y = 740 + u * u * 520 + u * 200; w = 170 + u * 460; h = 36 + u * 70
    return int(540 - w / 2), int(y), int(w), int(h)
PAWS = [(int(540 + (-1) ** i * (20 + i / 7 * 110)), int(1230 + (i / 7) ** 2 * 600), int(30 + i / 7 * 110)) for i in range(8)]

# ---------------- scenes ----------------
def scene(s, t, T, end=None):
    p = t / T; k = s.kind
    if k == 'chest':
        op = s.at('n1') + dur('n1') + .25
        amp = max(0, 1 - ((t - .1) % .3) / .2) if .1 <= t < 1.0 else 0
        f = camera('07-chest' if t < op else 'chest-open', 1.18 + .1 * p, cy=1080, dx=20 * amp * math.sin(t * 70))
        glow(f, 540, 1040, 450, (255, 170, 80), .14 + .12 * max(0, math.sin(t * 6.5)) ** 8 + .4 * amp)
        hero(f, 190, 1490, .66, (176, 74, 74), t, 'reach' if t > s.at('n1') + 2 else 'stand', brows=1.4)
        flash(f, (1 - (t - op) / .5) * .8 if t >= op else 0)
    elif k == 'monkey':
        f = camera('chest-open', 1.2 + .06 * p, cy=1080)
        glow(f, 540, 1000, 460, (255, 190, 90), .3)
        u = ease(t / .55); x = 540 + 190 * u; y = 1140 + 330 * u - 650 * math.sin(math.pi * u)
        monkey(f, int(x), int(y), .95, t, mouth_=abs(math.sin(t * 13)) * .7 if .5 < t < 1.1 else 0)
        hero(f, 200, 1490, .66, (176, 74, 74), t, 'think' if t > s.at('n2') else 'stand', mouth(s, t), brows=-.5 if t > s.at('n2') else 1.5)
    elif k == 'map':
        f = camera('08-map', 1.0 + .12 * ease(p), cy=900, dy=170)
        glow(f, 540, 900, 600, (255, 190, 90), .08 + .05 * math.sin(t * 9) * math.sin(t * 5))
    elif k == 'chase':
        f = camera('06-jungle', 1.02 + .22 * p, cy=900, dy=10 * abs(math.sin(t * 9)))
        motes(f, t)
        monkey(f, int(590 + 90 * math.sin(t * 1.7)), int(1300 - 160 * p), .72 - .2 * p, t, run=True, mapp=True)
        hero(f, int(230 + 60 * p + 20 * math.sin(t * 1.3)), 1500, .7, (84, 142, 154), t * 1.5, 'walk', mouth(s, t), brows=1.4, lean=.09)
    elif k == 'bridge':
        img = BG['09-bridge']; q = t - s.at('n8')
        if q >= 0:
            img = img.copy()
            for n, i in enumerate((0, 2, 4, 5, 7)):
                if q >= n * .16:
                    x, y, w, h = plank(i); cv2.rectangle(img, (x - 5, y - 5), (x + w + 5, y + h + 5), (170, 240, 120), 8, cv2.LINE_AA)
        f = camera(img, 1.0, dy=-100)
        hero(f, 130, 1560, .5, (84, 142, 154), t, 'think' if q < 0 else 'wave', brows=1 if q < 0 else -.6)
        monkey(f, 960, 760, .42, t, face=-1)
        c = t - (s.at('n7') + dur('n7') + .35)
        if 0 <= c < 3.0: blit(f, *textl('۳۲۱'[min(int(c), 2)], 1620, 150, YEL))
    elif k == 'rope':
        j = s.at('n9') + dur('n9') - .7
        sh = ease(t / max(j, .1))
        f = camera('09-bridge', 1.05 + .08 * p, dy=-100, rot=3.2 * sh * math.sin(t * 7), dx=16 * sh * math.sin(t * 31))
        flash(f, .12 * max(0, math.sin(t * 8)) * sh, (255, 40, 30))
        u = ease((t - j) / .7)
        hero(f, int(540 - 200 * u), int(1330 + 330 * u - 420 * math.sin(math.pi * u)), .55 + .2 * u, (196, 105, 118), t, 'flail' if t < j + .7 else 'stand', brows=1.5 if t < j + .7 else -.5)
    elif k == 'water':
        f = camera('10-waterfall', 1.04 + .1 * p, cy=1000)
        rain(f, T0[0] * 1.6, .25)
        happy = t > s.at('c3')
        monkey(f, 800, 1470, .78, t, run=happy, face=-1)
        hero(f, 250, 1500, .66, (70, 120, 150), t, 'wave' if happy else 'stand', mouth(s, t), brows=-.6 if happy else 1)
        if happy:
            coconut(f, 500, 1490, .9); coconut(f, 610, 1500, .8)
    elif k == 'storm':
        f = camera('05-rain', 1.03 + .08 * p, cy=1300, dx=8 * math.sin(t * 5))
        rain(f, T0[0], 1.0)
        for at in (.5, 3.2):
            if 0 <= t - at < .3: flash(f, .5 * (1 - (t - at) / .3), (210, 225, 255))
        safe = t >= s.at('n12')
        hero(f, 240, 1480, .66, (70, 120, 150), t, 'wave' if safe else 'think', brows=-.5 if safe else 1.4)
        monkey(f, 860, 1470, .55, t, face=-1)
        bottle(f, 540, 1430, 1.0, safe)
        if safe: glow(f, 540, 1290, 260, (255, 220, 130), .3)
        c = t - (s.at('n11') + dur('n11') + .2)
        if 0 <= c < 2.7: blit(f, *textl('۳۲۱'[int(c / .9)], 700, 200, YEL))
    elif k == 'flags':
        f = camera('02-beach', 1.05 + .06 * p, cy=1400)
        ans = t >= s.at('n14')
        for x, col in ((200, (46, 160, 82)), (500, (48, 120, 210)), (800, (224, 52, 40))):
            flag(f, x, 1420, col, t + x, ans and x == 800)
        hero(f, 180, 1500, .5, (196, 105, 118), t, 'wave' if ans else 'think', brows=-.6 if ans else 1)
        c = t - (s.at('n13') + dur('n13') + .2)
        if 0 <= c < 2.7: blit(f, *textl('۳۲۱'[int(c / .9)], 780, 200, YEL))
    elif k == 'cave':
        f = camera('11-cave', 1.0 + .16 * ease(p), cy=900)
        flash(f, .08 * max(0, math.sin(t * 7)) ** 12, (130, 150, 255))
        hero(f, 260, 1490, .66, (84, 142, 154), t, 'walk' if t < 1.6 else 'think', mouth(s, t), brows=1.5)
        monkey(f, 790, 1480, .68, t, face=-1)
    elif k == 'door':
        img = BG['12-door']
        d0 = s.at('n16'); d = dur('n16'); beats = d0 + d + .3; a = s.at('n17')
        lit = []
        for row, (fr, n) in enumerate(((.42, 1), (.54, 2), (.68, 3))):
            if 0 <= t - (d0 + d * fr) < .7: lit.append(row)
            if 0 <= t - (beats + row * 1.0) < .8: lit.append(row)
        img = img.copy()
        for row in lit:
            n = row + 1; y = 630 + row * 130
            for i in range(n): glow(img, int(540 + (i - (n - 1) / 2) * 105), y, 90, (180, 255, 230), .9)
        if t >= a:
            cv2.rectangle(img, (340, 1000), (740, 1140), (48, 36, 42), -1)
            for i in range(4):
                if t >= a + i * .2:
                    glow(img, 390 + i * 100, 1070, 90, (180, 255, 230), .8); cv2.circle(img, (390 + i * 100, 1070), 30, (192, 224, 125), -1, cv2.LINE_AA)
        o = t - (a + dur('n17') + .5)
        f = camera(img, 1.02 + .08 * p, cy=900, dx=10 * math.sin(t * 50) if 0 <= o < 1.2 else 0)
        if o >= 0:
            glow(f, 540, 900, 540, (255, 240, 200), min(o / 1.0, 1) * .95); flash(f, ease((o - .8) / .9) * .55)
        hero(f, 200, 1490, .55, (196, 105, 118), t, 'wave' if t >= a else 'think', brows=-.6 if t >= a else 1)
        monkey(f, 880, 1480, .5, t, face=-1)
    elif k == 'flood':
        f = camera('13-flood', 1.02 + .1 * p, cy=800, rot=1.2 * math.sin(t * 2.2))
        lv = int(1720 - 360 * ease(p))
        xs = np.arange(0, W + 40, 40); ys = lv + 16 * np.sin(xs / 90 + t * 3)
        hero(f, int(330 + 210 * p), int(1700 - 160 * p), .66 - .14 * p, (176, 74, 74), t * 1.6, 'walk', brows=1.5, lean=.08)
        o = f.copy(); cv2.fillPoly(o, [np.array([*zip(xs, ys), (W + 40, H), (0, H)], np.int32)], (84, 52, 16))
        cv2.polylines(o, [np.array([*zip(xs, ys)], np.int32)], False, (255, 230, 190), 6, cv2.LINE_AA)
        cv2.addWeighted(o, .72, f, .28, 0, f)
        for i, (x, y, r) in enumerate(PAWS):
            if y < lv and math.sin(t * 5 + i) > .2: glow(f, x, y, r, (130, 255, 210), .5)
        flash(f, .16 * max(0, math.sin(t * 6)), (255, 30, 20))
        if (t % 1.3) < .12 or (t % 2.1) < .08: f = cv2.convertScaleAbs(f, alpha=.45)
    elif k == 'exit':
        f = camera('13-flood', 1.2 + .9 * ease(p), cy=760)
        u = ease(p)
        if u < .8: hero(f, 540, int(1640 - 560 * u), .6 - .4 * u, (176, 74, 74), t * 1.6, 'walk', brows=1)
        flash(f, ease((t - (T - 1.2)) / 1.1))
    elif k == 'boats':
        f = camera('14-boats', 1.0 + .06 * p, cy=1250, dy=5 * math.sin(t * 2))
        flash(f, 1 - t / .8)
        monkey(f, 930, 1850, .5, t, face=-1)
        hero(f, 170, 1870, .42, (176, 74, 74), t, 'think', brows=.8)
    else:  # end: shadow circling under the boats
        img = BG['14-boats']
        ang = t * 1.15; cx = 540 + 300 * math.cos(ang); cy = 1420 + 85 * math.sin(ang)
        head = math.degrees(math.atan2(85 * math.cos(ang), -300 * math.sin(ang)))
        m = np.zeros((H // 4, W // 4), np.uint8)
        cv2.ellipse(m, (int(cx / 4), int(cy / 4)), (58, 20), head, 0, 360, 190, -1, cv2.LINE_AA)
        hd = math.radians(head); tx, ty = cx - math.cos(hd) * 260, cy - math.sin(hd) * 260
        side = np.array([-math.sin(hd), math.cos(hd)])
        cv2.fillPoly(m, [np.array([((cx - math.cos(hd) * 190) / 4, (cy - math.sin(hd) * 190) / 4),
                                   ((tx + side[0] * 90) / 4, (ty + side[1] * 90) / 4), ((tx - side[0] * 90) / 4, (ty - side[1] * 90) / 4)], np.int32)], 190)
        m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 3), (W, H)); m[:1085] = 0
        a = cv2.cvtColor(m, cv2.COLOR_GRAY2BGR)
        img = cv2.add(cv2.multiply(img, 255 - a, scale=1 / 255), cv2.multiply(np.full_like(img, (30, 14, 4)), a, scale=1 / 255))
        f = camera(img, 1.06 + .05 * p, cy=1250)
        v = s.at('n22'); d = dur('n22'); last = 'n23' if end == 'instagram' else 'n24'
        blit(f, *textl('یه سایه‌ی گنده زیر آبه…', 340, 64), op=min(ease((t - v) / .3), 1 - ease((t - v - d * .36) / .2)))
        blit(f, *textl('کدوم قایق رو سوار می‌شی؟', 340, 70), op=ease((t - v - d * .46) / .3))
        blit(f, *textl('و اون چیه زیر آب؟', 470, 70, YEL), op=ease((t - v - d * .76) / .3))
        blit(f, *textl('جوابت رو کامنت کن!' if end == 'instagram' else 'جوابت رو بلند بگو\nو از خونواده‌ت هم بپرس!', 640, 76, RED),
             op=ease((t - s.at(last)) / .3))
    return f

def subtitles(f, s, t):
    for vid, at in s.v:
        if vid not in TXT or not (at <= t < at + dur(vid) + .25): continue
        parts = TXT[vid]; total = sum(len(x) for x in parts); acc = 0
        for i, part in enumerate(parts):
            acc += len(part)
            if (t - at) / dur(vid) <= acc / total or i == len(parts) - 1: break
        y = {'bridge': 1700, 'boats': 1660}.get(s.kind, 1570)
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
            if s.kind == 'water': u = ease((t - s.at('c3') - cd) / 1.0); w, n = int(round(1 + 5 * u)), int(round(2 * u))
            blit(f, *hudl(s.day, w, n, l))
        if s.kind == 'chest' and t < 1.6: im, bx, by = cardl(7); blit(f, im, bx, by - 100, 1 - ease((t - 1.1) / .4))
        subtitles(f, s, t)
        if s.kind != 'end' and t > s.d - .12: f = cv2.convertScaleAbs(f, alpha=max(0, (s.d - t) / .12))
    blit(f, *LOGO)
    return f

# ---------------- audio ----------------
def squeak():
    out = np.zeros(int(.8 * SR), np.float32)
    for i, fq in enumerate((900, 1300, 1100, 1500)):
        x = tl(int(.11 * SR)); a = np.sin(2 * np.pi * (fq * x + 1800 * x * x)) * np.sin(np.pi * x / .11); o = int(i * .14 * SR); out[o:o + len(a)] += a
    return out
def horn():
    x = tl(int(1.3 * SR)); return fade((np.sin(2 * np.pi * 146 * x) + .7 * np.sin(2 * np.pi * 185 * x) + .4 * np.sin(2 * np.pi * 292 * x)) * .45, .08, .35)
def creak():
    x = tl(int(.7 * SR)); return fade(np.sign(np.sin(2 * np.pi * (60 * x + 25 * np.sin(x * 9)))) * noise(len(x), 300, 2500), .05, .2)
def water(d): n = int(d * SR); return fade(noise(n, 250, 5000) * .5, .5, .5)

def audio(shots, total, end):
    n = int(total * SR) + SR
    voice = np.zeros(n, np.float32); bed = np.zeros(n, np.float32)
    def put(buf, a, t, g=1.0):
        o = int(t * SR); a = a[:max(0, n - o)]; buf[o:o + len(a)] += a.astype(np.float32) * g
    t0 = 0
    for s in shots:
        cd = 1.5 if s.card else 0; k = s.kind; d = s.d; b = t0 + cd; L = d - cd
        for v, at in s.v:
            a = CLIPS[v]; put(voice, a / (np.abs(a).max() + 1e-6), t0 + at, .9)
        if s.card: put(bed, boom(), t0, .5)
        if k == 'chest':
            for i in range(3): put(bed, knock(), t0 + .1 + i * .3, .6)
            put(bed, wind(d), t0, .14)
            for i in range(int(d / .96)): put(bed, beat(), t0 + i * .96, .4); put(bed, beat(), t0 + i * .96 + .22, .3)
            op = b + s.at('n1') + dur('n1') + .25; put(bed, creak(), op - .5, .35); put(bed, chime(), op, .35)
        if k == 'monkey': put(bed, squeak(), b + .5, .3); put(bed, squeak(), b + s.at('n2') - .3, .2)
        if k == 'map':
            for i, fq in enumerate((220, 262, 330, 311, 220, 262, 330, 415, 220, 262, 330, 311)):
                if .2 + i * .75 < L - .8: put(bed, pluck(fq), b + .2 + i * .75, .16)
            put(bed, boom(), b + s.at('n4'), .5)
        if k == 'chase':
            put(bed, squeak(), b + .1, .25); put(bed, squeak(), b + L - 1.0, .25)
            for i in range(int(L / .22)): put(bed, tick(700 if i % 2 else 500), b + i * .22, .2); put(bed, beat(), b + i * .44, .3 if i * .44 < L else 0)
        if k == 'bridge':
            put(bed, wind(L), b, .2)
            q = b + s.at('n7') + dur('n7') + .35
            for i in range(3): put(bed, pluck(660, .5), q + i * 1.0, .35)
            put(bed, chime(), b + s.at('n8') - .1, .35)
        if k == 'rope':
            put(bed, wind(L), b, .2)
            for i in range(int(L / .9)): put(bed, creak(), b + i * .9, .25)
            for i in range(int(L / .4)): put(bed, beat(), b + i * .4, .45)
            put(bed, boom(), b + s.at('n9') + dur('n9'), .6)
        if k == 'water': put(bed, water(L), b, .16); put(bed, chime(), b + s.at('c3'), .3); put(bed, squeak(), b + s.at('c3') + 1.0, .2)
        if k == 'storm':
            put(bed, rain_s(L), b, .2); put(bed, thunder(), b + .5, .6); put(bed, thunder(), b + 3.2, .45)
            q = b + s.at('n11') + dur('n11') + .2
            for i in range(3): put(bed, pluck(660, .5), q + i * .9, .35)
            put(bed, chime(), b + s.at('n12') - .1, .3)
        if k == 'flags':
            put(bed, waves_s(L), b, .18)
            q = b + s.at('n13') + dur('n13') + .2
            for i in range(3): put(bed, pluck(660, .5), q + i * .9, .35)
            put(bed, chime(), b + s.at('n14') - .1, .35)
        if k == 'cave':
            put(bed, wind(L), b, .1)
            R2 = random.Random(5)
            for i in range(int(L / .8)): put(bed, knock(), b + .3 + i * .8 + R2.uniform(0, .25), .22)
            put(bed, squeak(), b + s.at('c4') - .4, .2)
        if k == 'door':
            q = b + s.at('n16') + dur('n16') + .3
            for row in range(3):
                for i in range(row + 1): put(bed, knock(), q + row * 1.0 + i * .22, .8)
            a = b + s.at('n17')
            for i in range(4): put(bed, knock(), a + dur('n17') + .05 + i * .11, .7)
            o = a + dur('n17') + .5; put(bed, creak(), o, .4); put(bed, chime(), o + .7, .4)
        if k == 'flood':
            put(bed, water(L), b, .3); put(bed, waves_s(L), b, .2)
            for i in range(int(L * 3)): put(bed, tick(1900 if i % 2 else 2500), b + i / 3, .16); put(bed, beat(), b + i * .5, .35 if i * .5 < L else 0)
        if k == 'exit': put(bed, water(L), b, .15); put(bed, chime(), b + L - 1.2, .45)
        if k == 'boats': put(bed, waves_s(L), b, .16); put(bed, horn(), b + .15, .5)
        if k == 'end':
            put(bed, waves_s(d), t0, .14)
            for i in range(int(d / .9)): put(bed, beat(), t0 + i * .9, .45); put(bed, beat(), t0 + i * .9 + .22, .3)
        fast = k in ('chase', 'rope', 'flood')
        seq = (262, 330, 392, 523, 392, 330, 294, 392) if fast or k == 'end' else (220, 330, 262, 330, 196, 294, 247, 294)
        step = .24 if fast else .36 if k == 'end' else .5
        for i in range(int(d / step)): put(bed, pluck(seq[i % 8]), t0 + i * step, .1 if fast or k == 'end' else .06)
        t0 += d
    env = cv2.GaussianBlur(np.abs(voice).reshape(-1, 1), (1, 4801), 1200).ravel()
    mix = voice + bed * (1 - .55 * np.clip(env * 8, 0, 1))
    mix = np.tanh(mix[:int(total * SR)] * 1.1)
    w = wave.open(f'{OUT}/{end}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 30000).astype(np.int16).tobytes()); w.close()

exec(_s[_s.index('# ---------------- render ----------------'):_s.index("frames = lambda shots")])
mt = sum(s.d for s in MAIN)
if '--stills' in sys.argv:
    for x in sys.argv[sys.argv.index('--stills') + 1].split(','):
        t = float(x); acc = 0
        for s in MAIN + [END['instagram']]:
            if t < acc + s.d: cv2.imwrite(f'{OUT}/still-{int(t):03d}.jpg', frame(s, t - acc, t, 'instagram')); break
            acc += s.d
    acc = 0
    for s in MAIN: print(s.kind, round(acc, 1), round(s.d, 1)); acc += s.d
    print('end', round(acc, 1), END['instagram'].d, END['youtube'].d)
    sys.exit()
render(MAIN, f'{OUT}/main.mp4', 0)
for name, e in END.items():
    render([e], f'{OUT}/end-{name}.mp4', mt, name)
    audio(MAIN + [e], mt + e.d, name)
    open(f'{OUT}/list.txt', 'w').write(f"file 'main.mp4'\nfile 'end-{name}.mp4'\n")
    out = f'{OUT}/reel-02-{"instagram" if name == "instagram" else "youtube-shorts"}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt', '-i', f'{OUT}/{name}.wav',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
    print(out, mt + e.d)
