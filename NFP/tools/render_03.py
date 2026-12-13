#!/usr/bin/env python3
"""NFP reel 03 (finale) renderer. Run from repo root.
usage: render_03.py NFP/reel-03/voice OUTDIR [--stills t1,t2,...]"""
_r = open('NFP/tools/render_02.py').read()
part = lambda a, b: _r[_r.index(a):_r.index(b)]
_s = None
exec(_r[:_r.index('# ---------------- voices ----------------')].replace("'NFP/reel-02/backgrounds/'", "'NFP/reel-03/backgrounds/'"))
exec(part('def load(f):', 'CLIPS = {}'))
CLIPS = {}
for name, ids in (('N1', 'n1 n2 n3 n4'), ('N4', 'n5 n6 n7 n20 n21'), ('N2', 'n8 n9 n10 n11 n12 n13 n14'), ('N3', 'n15 n16 n17 n18 n19'), ('C', 'c1 c2 c3 c4 c5')):
    ids = ids.split(); a = load(f'{VD}/{name}.wav'); segs = json.load(open(f'{VD}/{name}.json')); assert len(segs) == len(ids), name
    for i, (x, y) in zip(ids, segs): CLIPS[i] = a[max(0, int((x - .06) * SR)):int((y + .12) * SR)]
dur = lambda i: len(CLIPS[i]) / SR
TXT = {
 'n1': ['نه قرمز، نه سوراخ…\nپس زرد!', 'درست گفتی؟ بپر توش!'], 'n2': ['آب داره می‌لرزه…', 'سایه داره میاد بالا!'], 'c1': ['«وااای! یه نهنگه!»'],
 'n3': ['نهنگه داره گریه می‌کنه.\nدُمش تو تور گیر کرده.', 'چند تا گره باید باز کنی؟\nبشمار!'], 'n4': ['چهار تا!'],
 'n5': ['آزاد شد!', 'برات یه سبد نارگیل و آب\nهُل می‌ده جلو.'], 'c2': ['«ممنون رفیق!»'], 'n6': ['مِه همه‌جا رو گرفت.', 'کشتی گم شد!'],
 'n7': ['گوش کن!\nنهنگ سه بار فواره می‌زنه.', 'یعنی: دنبالم بیا!'], 'n8': ['چراغت خاموش شد!'], 'c3': ['«حالا از کجا راه رو پیدا کنم؟»'],
 'n9': ['پرنورترین ستاره کدومه؟'], 'n10': ['همون! برو طرفش.'], 'n11': ['فانوس داره چشمک می‌زنه:', 'یکی، دو تا…\nیکی، دو تا…', 'بعدی چند تاست؟'], 'n12': ['یکی!'],
 'n13': ['رسیدی به کشتی!', 'رنگ پله‌ها:\nقرمز، زرد، قرمز، زرد…', 'پله‌ی بعدی چه رنگیه؟'], 'n14': ['قرمز! برو بالا!'], 'c4': ['«تو نمیای؟»'],
 'n15': ['میمونه جزیره رو نشون می‌ده.', 'خونه‌ش اونجاست،\nپیش خونواده‌ش.'], 'n16': ['یه صدف کوچیک می‌ذاره\nکف دستت.', 'یعنی: یادت نره منو!'],
 'n17': ['روز بیست و یکم…', 'رسیدی خونه!'], 'c5': ['«مامان! بابا! من اومدم!»'],
 'n18': ['شب، صدف رو می‌ذاری\nکنار گوشِت.', 'تق… تق‌تق…', 'دوستت داره سلام می‌کنه.'],
}
COL = {'n2': RED, 'n6': RED, 'n8': RED, 'c1': YEL, 'c2': YEL, 'c3': YEL, 'c4': YEL, 'c5': YEL, 'n4': GRN, 'n12': GRN, 'n14': RED}
exec(part('class Shot:', 'MAIN = ['))
MAIN = [
 Shot('pick', 15, ['n1'], pre=1.0, post=1.0, hud=(1, 0, 5)),
 Shot('rise', 15, ['n2', .8, 'c1'], post=1.4, hud=(1, 0, 5)),
 Shot('net', 16, ['n3', 3.3, 'n4'], card=True, post=1.8, hud=(1, 0, 5)),
 Shot('free', 16, ['n5', 'c2'], post=1.0, hud=(5, 2, 5)),
 Shot('fog', 17, ['n6'], card=True, pre=.6, post=1.4, hud=(4, 1, 5)),
 Shot('spout', 17, ['n7'], pre=.3, post=2.0, hud=(4, 1, 5)),
 Shot('stars', 18, ['n8', 'c3', .3, 'n9', 3.0, 'n10'], card=True, post=1.4, hud=(3, 1, 0)),
 Shot('light', 19, ['n11', 3.0, 'n12'], card=True, post=1.6, hud=(2, 0, 0)),
 Shot('ladder', 20, ['n13', 3.0, 'n14'], card=True, post=2.2, hud=(1, 0, 0)),
 Shot('deck', 20, ['c4', .3, 'n15'], post=.8, hud=(6, 3, 100)),
 Shot('shell', 20, ['n16'], pre=.6, post=1.4, hud=(6, 3, 100)),
 Shot('home', 21, ['n17', .3, 'c5'], card=True, pre=.6, post=2.0),
 Shot('room', 21, ['n18'], pre=.8, post=1.6),
]
END = {'instagram': Shot('end', 0, ['n19', 'n20'], pre=1.2, post=3.0), 'youtube': Shot('end', 0, ['n19', 'n21'], pre=1.2, post=3.0)}

exec(part('@functools.lru_cache(None)\ndef hudl', 'BG = {n').replace('از ۱۴', 'از ۲۱'))
BG = {n: cv2.imread(B + n + '.png') for n in ('15-sea', '16-fog', '17-stars', '18-lighthouse', '19-ship', '20-deck', '21-harbor', '22-room')}
BG['14-boats'] = cv2.imread('NFP/reel-02/backgrounds/14-boats.png')
exec(part('def camera(img', '# ---------------- props ----------------'))
exec(part('def canvas(f', 'def coconut(f'))
exec(part('def coconut(f', 'def bottle(f'))
def whale(f, x, y, sc, t, spout=0.0, sad=False, sink=None):
    def d(c):
        c.scale(sc, sc); c.translate(0, 8 * math.sin(t * 1.8))
        c.move_to(250, -110); c.curve_to(360, -130, 370, -250, 430, -280); c.curve_to(440, -220, 500, -230, 520, -200)
        c.curve_to(440, -190, 440, -60, 260, -30); c.close_path(); c.set_source_rgb(*rgb((62, 104, 150))); c.fill()
        ell(c, 0, -130, 330, 170, (72, 118, 166)); ell(c, -30, -70, 270, 100, (190, 214, 232))
        for k in range(4): stroke(c, [(-250 + k * 20, -60 + k * 17), (60 - k * 30, -40 + k * 17)], 5, (140, 170, 196))
        ell(c, -185, -165, 36, 40, (255, 255, 255)); ell(c, -190, -160, 22, 26 if (t % 3.3) > .13 else 4, (14, 20, 34)); ell(c, -198, -170, 7, 7, (255, 255, 255))
        c.set_line_width(10); c.set_source_rgb(*rgb((20, 30, 50)))
        if sad: c.arc(-270, -70, 40, 3.9, 5.5)
        else: c.arc(-265, -135, 55, .5, 2.2)
        c.stroke()
        if sad: ell(c, -185, -105 + (t * 60) % 40, 10, 15, (150, 220, 255))
        ell(c, 70, -50, 90, 34, (58, 98, 142))
        if spout > 0:
            for k in range(-3, 4):
                c.set_line_width(13); c.set_source_rgba(.85, .95, 1, .9); c.move_to(-60, -296)
                c.curve_to(-60 + k * 22, -296 - 170 * spout, -60 + k * 50, -296 - 230 * spout, -60 + k * 72, -296 - 100 * spout); c.stroke()
    canvas(f, x, y, int(1100 * sc) + 60, int(760 * sc) + 60, d)
def boat(f, x, y, t, sc=1.0, riders=True, brows=1.0, pose='stand', mouth_=0.0):
    bob = 9 * math.sin(t * 2.1)
    if riders:
        hero(f, int(x - 60 * sc), int(y + bob - 8 * sc), .46 * sc, (176, 74, 74), t, pose, mouth_, brows=brows)
        monkey(f, int(x + 95 * sc), int(y + bob - 45 * sc), .46 * sc, t, face=-1)
    def d(c):
        c.scale(sc, sc)
        c.move_to(-230, -40); c.line_to(230, -40); c.line_to(160, 70); c.line_to(-160, 70); c.close_path(); c.set_source_rgb(*rgb((242, 194, 48))); c.fill()
        c.rectangle(-245, -62, 490, 34); c.set_source_rgb(*rgb((168, 132, 26))); c.fill()
        for k in (-1, 0, 1): ell(c, 0, 82 + k * 14, 230 - abs(k) * 60, 6, (220, 240, 255), .5)
    canvas(f, x, int(y + bob + 80 * sc), int(520 * sc) + 40, int(200 * sc) + 80, lambda c: (c.translate(0, -90 * sc), d(c)))
def net(f, x, y, t, knots):
    def d(c):
        sway = 6 * math.sin(t * 3)
        for i in range(-5, 6):
            stroke(c, [(i * 34 + sway, -250), (i * 34 - 90, 0)], 5, (214, 196, 160)); stroke(c, [(i * 34 + sway, -250), (i * 34 + 90, 0)], 5, (214, 196, 160))
        for k, (dx, dy) in enumerate(((-140, -190), (110, -210), (-100, -50), (130, -70))):
            if k < knots: ell(c, dx, dy, 30, 30, (232, 90, 50)); ell(c, dx, dy, 14, 14, (255, 200, 120))
    canvas(f, x, y, 640, 420, d)
def shell(f, x, y, sc, t):
    glow(f, x, y - int(40 * sc), int(150 * sc), (255, 220, 180), .55)
    def d(c):
        c.scale(sc, sc)
        c.move_to(0, 0)
        for i in range(9):
            a = math.pi + i * math.pi / 8; c.line_to(math.cos(a) * 92, -18 + math.sin(a) * 100 + (8 if i % 2 else 0))
        c.close_path(); c.set_source_rgb(*rgb((255, 176, 160))); c.fill()
        for i in range(1, 8):
            a = math.pi + i * math.pi / 8; stroke(c, [(0, -5), (math.cos(a) * 80, -18 + math.sin(a) * 88)], 6, (220, 110, 110))
    canvas(f, x, y, int(220 * sc) + 20, int(160 * sc) + 60, d)
def parent(f, x, y, sc, t, col, hair, long_):
    def d(c):
        c.scale(sc, sc); K = (10, 8, 14)
        ell(c, 0, 0, 120, 20, (0, 0, 0), .3)
        stroke(c, [(-60, 0), (0, -260), (60, 0)], 30, K); stroke(c, [(0, -260), (0, -520)], 30, K)
        w = 40 * math.sin(t * 8)
        stroke(c, [(0, -470), (-150, -520), (-200, -610 + w)], 28, K); stroke(c, [(0, -470), (150, -520), (200, -610 - w)], 28, K)
        if long_: ell(c, 0, -630, 150, 170, hair)
        ell(c, 0, -650, 118, 118, col); ell(c, 0, -728, 118, 52, hair)
        for k in (-1, 1): c.set_line_width(12); c.set_source_rgb(*rgb(K)); c.arc(k * 42, -645, 22, 3.5, 5.9); c.stroke()
        c.arc(0, -620, 45, .4, 2.7); c.stroke()
    canvas(f, x, y, int(560 * sc) + 40, int(860 * sc) + 60, d)

MOUTH = {}
for i in ('c1', 'c2', 'c3', 'c4', 'c5'):
    a = CLIPS[i]; MOUTH[i] = [min(1, float(np.sqrt(np.mean(a[k:k + 800] ** 2) if len(a[k:k + 800]) else 0)) * 7) for k in range(0, len(a), 800)]
exec(part('def mouth(s, t):', 'def plank(i):'))

def count(f, c, y):
    if 0 <= c < 2.7: blit(f, *textl('۳۲۱'[int(c / .9)], y, 190, YEL))

def scene(s, t, T, end=None):
    p = t / T; k = s.kind; m = mouth(s, t)
    if k == 'pick':
        f = camera('14-boats', 1.02 + .1 * p, cy=1250)
        q = t - s.at('n1') - 1.2
        if q > 0: cv2.ellipse(f, (905, 1190), (200, 230), 0, -90, -90 + 360 * ease(q / .6), (170, 250, 140), 10, cv2.LINE_AA)
        u = ease((t - s.at('n1') - dur('n1') + .9) / .9)
        hero(f, int(200 + 690 * u), int(1780 - 500 * u - 260 * math.sin(math.pi * u)), .46, (176, 74, 74), t, 'flail' if 0 < u < 1 else 'stand', brows=-.4 if u else 1)
        monkey(f, 930 if u < .99 else 990, int(1800 - 520 * u), .36, t, face=-1)
    elif k == 'rise':
        f = camera('15-sea', 1.04 + .06 * p, cy=1100)
        r = ease((t - s.at('c1') + .7) / 1.0); sh = max(0, 1 - abs(t - s.at('c1') + .4) / 1.2)
        o = f.copy(); cv2.ellipse(o, (540, 1500), (int(120 + 300 * ease(t / 3)), int(40 + 70 * ease(t / 3))), 0, 0, 360, (50, 28, 8), -1, cv2.LINE_AA)
        cv2.addWeighted(o, .65 * (1 - r), f, 1 - .65 * (1 - r), 0, f)
        if r > 0: whale(f, 560, int(1900 - 620 * r), .95, t, spout=ease((t - s.at('c1')) / .5))
        boat(f, 250, 1450, t, .8, brows=1.5, mouth_=m)
        if sh: f = camera(f, 1.02, dx=12 * sh * math.sin(t * 40))
    elif k == 'net':
        f = camera('15-sea', 1.1 + .05 * p, cy=1100)
        free = t - (s.at('n4') + .2)
        knots = 4 if free < 0 else max(0, 4 - int(free / .35) - 1)
        whale(f, 500, 1280, .9, t, sad=knots > 0)
        if knots > 0 or free < 1.8: net(f, 830, 1210, t, knots)
        boat(f, 290, 1520, t, .7, pose='think' if free < 0 else 'wave', brows=1 if free < 0 else -.5)
        count(f, t - (s.at('n3') + dur('n3') + .2), 760)
    elif k == 'free':
        f = camera('15-sea', 1.04 + .08 * p, cy=1100)
        whale(f, 620, 1230, .85, t, spout=abs(math.sin(t * 2.2)))
        u = ease((t - s.at('n5') - 1.0) / 1.6); x = int(760 - 300 * u); y = int(1350 + 120 * u + 8 * math.sin(t * 3))
        coconut(f, x, y, .75); coconut(f, x + 90, y + 14, .65); coconut(f, x + 40, y - 40, .7)
        boat(f, 270, 1480, t, .8, pose='wave' if t > s.at('c2') else 'reach', brows=-.6, mouth_=m)
    elif k == 'fog':
        f = camera('16-fog', 1.0 + .1 * p, cy=900)
        a = 1 - ease((t - .8) / 2.2)
        if a > 0:
            o = f.copy(); cv2.fillPoly(o, [np.array([(620, 900), (940, 900), (890, 960), (670, 960)], np.int32)], (60, 46, 40))
            for x in (720, 830): cv2.line(o, (x, 900), (x, 720), (60, 46, 40), 14); cv2.fillPoly(o, [np.array([(x + 8, 730), (x + 90, 870), (x + 8, 880)], np.int32)], (225, 215, 215))
            cv2.addWeighted(o, a, f, 1 - a, 0, f)
        boat(f, 430, 1440, t, .95, brows=1.6, pose='stand')
        veil = f.copy(); veil[:] = (200, 184, 172); cv2.addWeighted(veil, .10 + .22 * p, f, .9 - .22 * p, 0, f)
    elif k == 'spout':
        f = camera('16-fog', 1.08 + .08 * p, cy=900)
        n7e = s.at('n7') + dur('n7'); sp = 0; sm = .45
        for i in range(3):
            q = t - (n7e - .9 + i * .8)
            if 0 <= q < .7: sp = math.sin(math.pi * q / .7)
        whale(f, int(720 - 140 * ease((t - n7e) / 2)), int(1150 - 100 * ease((t - n7e) / 2)), .7, t, spout=sp if sp else (.6 if 1.4 < t < 2.0 else 0))
        boat(f, int(250 + 100 * p), 1460, t, .85, pose='think', brows=.6)
    elif k == 'stars':
        f = camera('17-stars', 1.0 + .1 * ease(p), cx=700, cy=560)
        found = t >= s.at('n10')
        glow(f, 750, 520, 250 if not found else 380, (255, 250, 210), (.12 + .12 * math.sin(t * 5)) if not found else .6)
        boat(f, int(330 + (150 * ease((t - s.at('n10')) / 3) if found else 0)), 1440, t, .9, pose='wave' if found else 'think', brows=-.5 if found else 1.2, mouth_=m)
        dark = 1 - ease(t / .8)
        if dark > 0: f = cv2.convertScaleAbs(f, alpha=1 - .3 * dark)
        count(f, t - (s.at('n9') + dur('n9') + .15), 780)
    elif k == 'light':
        f = camera('18-lighthouse', 1.0 + .12 * ease(p), cx=840, cy=700)
        b0 = s.at('n11') + dur('n11') * .3; on = 0
        for st, n in enumerate((1, 2, 1, 2)):
            for j in range(n):
                if 0 <= t - (b0 + st * 1.05 + j * .28) < .2: on = 1
        a1 = s.at('n12') + .1
        if 0 <= t - a1 < .5: on = 1
        if on: glow(f, 862, 410, 420, (255, 240, 160), .95)
        boat(f, int(230 + 120 * p), 1450, t, .8, pose='think' if t < a1 else 'wave', brows=1 if t < a1 else -.5)
        count(f, t - (s.at('n11') + dur('n11') + .15), 800)
    elif k == 'ladder':
        img = BG['19-ship']; a = s.at('n14')
        if t >= a:
            img = img.copy(); cv2.rectangle(img, (370, 580), (710, 644), (46, 57, 216), -1)
        f = camera(img, 1.0)
        u = ease((t - a - dur('n14') - .1) / 1.8)
        hero(f, 540, int(1420 - 1050 * u), .42, (176, 74, 74), t * (1.6 if u else 1), 'walk' if 0 < u < 1 else 'think', brows=1 if t < a else -.5)
        monkey(f, 850, 1540, .48, t, face=-1)
        count(f, t - (s.at('n13') + dur('n13') + .15), 790)
    elif k == 'deck':
        f = camera('20-deck', 1.02 + .05 * p, cy=1100)
        hero(f, 300, 1560, .66, (176, 74, 74), t, 'reach' if t < s.at('n15') else 'think', m, brows=1.2)
        monkey(f, 750, 1540, .75, t, face=1 if t > s.at('n15') + .4 else -1)
    elif k == 'shell':
        f = camera('20-deck', 1.16 + .1 * p, cy=1300)
        hero(f, 290, 1580, .68, (176, 74, 74), t, 'reach', brows=1 if t < s.at('n16') + 3 else -.4)
        monkey(f, 780, 1570, .8, t, face=-1)
        u = ease((t - s.at('n16')) / 1.6)
        shell(f, int(700 - 240 * u), int(1400 - 70 * math.sin(math.pi * u)), .8, t)
    elif k == 'home':
        f = camera('21-harbor', 1.02 + .08 * p, cy=1200)
        parent(f, 760, 1640, .66, t, (232, 190, 150), (60, 34, 30), True)
        parent(f, 950, 1650, .74, t + .4, (214, 168, 128), (30, 22, 20), False)
        u = ease((t - .3) / (s.at('c5') + .8))
        hero(f, int(120 + 390 * u), 1680, .55, (214, 122, 128), t, 'walk' if u < .99 else 'wave', m, brows=-.6)
    elif k == 'room':
        f = camera('22-room', 1.0 + .14 * ease(p), cy=900)
        hero(f, 430, 1560, .6, (110, 116, 190), t, 'think', brows=-.5)
        shell(f, 560, 1270, .7, t)
        q = t - (s.at('n18') + dur('n18') * .4)
        for j, off in enumerate((0, .7, .95)):
            if 0 <= q - off < .45: blit(f, *textl('تق', 900 - j * 70, 110, YEL), op=1 - (q - off) / .45)
    else:
        f = camera('22-room', 2.0 + .1 * p, cx=540, cy=640, dy=300)
        o = f.copy(); whale(o, 520, 1285, .42, t, spout=abs(math.sin(t * 1.8)))
        f = cv2.addWeighted(o, .9, f, .1, 0)
        blit(f, *textl('پایان', 330, 130, YEL), op=ease((t - .2) / .5))
        last = 'n20' if end == 'instagram' else 'n21'
        blit(f, *textl('اگه تو بودی،\nاسم میمون رو چی می‌ذاشتی؟', 1390, 62), op=ease((t - s.at('n19')) / .3))
        blit(f, *textl('برامون کامنت کن!' if end == 'instagram' else 'اسمش رو بلند بگو\nو از خونواده‌ت هم بپرس!', 1580 if end == 'instagram' else 1590, 62, RED), op=ease((t - s.at(last)) / .3))
    return f

def subtitles(f, s, t):
    for vid, at in s.v:
        if vid not in TXT or not (at <= t < at + dur(vid) + .25): continue
        parts = TXT[vid]; total = sum(len(x) for x in parts); acc = 0
        for i, part_ in enumerate(parts):
            acc += len(part_)
            if (t - at) / dur(vid) <= acc / total or i == len(parts) - 1: break
        y = {'home': 1790, 'room': 1680, 'ladder': 1650, 'pick': 1660}.get(s.kind, 1750 if s.kind in ('net', 'free') else 1700)
        if part_.count('\n'): y -= 50
        blit(f, *textl(part_, y, 60, COL.get(vid, WHITE)))
        return
T0 = [0.0]
exec(part('def frame(s, t, g, end=None):', '# ---------------- audio ----------------\ndef squeak')
     .replace("s.kind == 'water'", "False").replace("if s.kind == 'chest' and t < 1.6: im, bx, by = cardl(7)", "if s.kind == 'pick' and t < 1.6: im, bx, by = cardl(15)"))
exec(_r[_r.index('def squeak():'):_r.index('def audio(shots', _r.index('def squeak():'))])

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
        if s.card: put(bed, boom(), t0, .45)
        if k in ('pick', 'rise', 'net', 'free', 'stars', 'light', 'ladder', 'deck', 'shell'): put(bed, waves_s(d), t0, .14)
        def cnt(after):
            for i in range(3): put(bed, pluck(660, .5), b + after + i * .9, .32)
        if k == 'pick': put(bed, chime(), b + s.at('n1') + 1.2, .25); put(bed, water(.6), b + s.at('n1') + dur('n1'), .5)
        if k == 'rise':
            for i in range(int((s.at('c1')) / .7)): put(bed, beat(), b + i * .7, .5); put(bed, beat(), b + i * .7 + .2, .35)
            put(bed, boom(), b + s.at('c1') - .7, .7); put(bed, water(1.4), b + s.at('c1') - .6, .5)
        if k == 'net':
            cnt(s.at('n3') + dur('n3') + .2)
            for i in range(4): put(bed, pluck(520 + i * 110, .5), b + s.at('n4') + .55 + i * .35, .4)
            put(bed, chime(), b + s.at('n4') + 2.0, .3)
        if k == 'free': put(bed, water(L), b, .12); put(bed, chime(), b + .2, .3); put(bed, squeak(), b + s.at('c2') + .9, .2)
        if k in ('fog', 'spout'): put(bed, wind(L), b, .2)
        if k == 'spout':
            e = b + s.at('n7') + dur('n7')
            for i in range(3): put(bed, water(.6), e - .9 + i * .8, .55)
        if k == 'stars':
            cnt(s.at('n9') + dur('n9') + .15); put(bed, chime(), b + s.at('n10') - .1, .35)
        if k == 'light':
            cnt(s.at('n11') + dur('n11') + .15); put(bed, chime(), b + s.at('n12'), .35)
            b0 = b + s.at('n11') + dur('n11') * .3
            for st, m_ in enumerate((1, 2, 1, 2)):
                for j in range(m_): put(bed, tick(1500), b0 + st * 1.05 + j * .28, .25)
        if k == 'ladder':
            cnt(s.at('n13') + dur('n13') + .15); put(bed, chime(), b + s.at('n14') - .1, .35)
            for i in range(6): put(bed, creak(), b + s.at('n14') + dur('n14') + .2 + i * .3, .14)
        if k == 'home':
            put(bed, waves_s(L), b, .1)
            for i in range(8): put(bed, pluck((523, 659, 784, 1047)[i % 4], .9), b + s.at('c5') + i * .22, .25)
        if k == 'room':
            q = b + s.at('n18') + dur('n18') * .4
            for off in (0, .7, .95): put(bed, knock(), q + off, .5)
        if k == 'end': put(bed, chime(), t0 + .1, .45); put(bed, waves_s(d), t0, .1)
        sad = k in ('net', 'deck', 'shell', 'fog')
        seq = (196, 233, 294, 233, 175, 220, 262, 220) if sad else (262, 330, 392, 523, 392, 330, 294, 392) if k in ('home', 'end', 'free') else (220, 330, 262, 330, 196, 294, 247, 294)
        step = .6 if sad else .36 if k in ('home', 'end') else .5
        for i in range(int(d / step)): put(bed, pluck(seq[i % 8]), t0 + i * step, .11 if k in ('home', 'end') else .07)
        t0 += d
    env = cv2.GaussianBlur(np.abs(voice).reshape(-1, 1), (1, 4801), 1200).ravel()
    mix = voice + bed * (1 - .55 * np.clip(env * 8, 0, 1))
    mix = np.tanh(mix[:int(total * SR)] * 1.1)
    w = wave.open(f'{OUT}/{end}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 30000).astype(np.int16).tobytes()); w.close()

exec(_r[_r.index("exec(_s[_s.index('# ---------------- render"):].replace('reel-02-', 'reel-03-'))
