"""Small flat shapes drawn in code, in the series style (thin brown ink outline, one flat colour, no shading)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
import engine as E

INK = (58, 35, 20, 255)
_c = {}

def _pm(im):
    return E._to_pm(im)

def _outline(im, lw):
    """add a brown ink outline around everything drawn in im (RGBA)."""
    a = np.array(im)
    m = a[..., 3] > 10
    d = nd.binary_dilation(m, iterations=lw)
    out = np.zeros_like(a); out[d] = INK
    out[m] = a[m]
    return Image.fromarray(out)

def sprite(key, size, draw, lw=7, ss=2, outline=True):
    k = (key, size, lw)
    if k in _c: return _c[k]
    w, h = size
    im = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    draw(ImageDraw.Draw(im), w * ss, h * ss)
    if outline: im = _outline(im, lw * ss // 2)
    im = im.resize((w, h), Image.LANCZOS)
    _c[k] = _pm(im); return _c[k]

def cloud():
    def d(g, w, h):
        for cx, cy, r in ((.3, .62, .22), (.5, .45, .3), (.72, .6, .22), (.5, .7, .2)):
            g.ellipse([w * (cx - r), h * (cy - r * 1.5), w * (cx + r), h * (cy + r * 1.5)], fill=(255, 246, 226, 255))
    return sprite("cloud", (420, 220), d)

def star(col=(255, 214, 64, 255)):
    def d(g, w, h):
        c = w / 2; pts = []
        for i in range(10):
            r = c * (0.95 if i % 2 == 0 else 0.42); a = math.radians(i * 36 - 90)
            pts.append((c + r * math.cos(a), c + r * math.sin(a)))
        g.polygon(pts, fill=col)
    return sprite(("star", col), (120, 120), d, lw=5)

def leaf(col=(232, 120, 40, 255)):
    def d(g, w, h):
        g.ellipse([w * .1, h * .25, w * .9, h * .75], fill=col)
    return sprite(("leaf", col), (120, 70), d, lw=5)

def page(col=(255, 255, 255, 255)):
    def d(g, w, h):
        g.rectangle([0, h * .22, w, h], fill=col); g.rectangle([0, 0, w, h * .25], fill=(222, 70, 70, 255))
        for i in range(3):
            for j in range(4):
                g.rectangle([w * (.12 + j * .21), h * (.38 + i * .19), w * (.24 + j * .21), h * (.48 + i * .19)], fill=(210, 200, 185, 255))
    return sprite(("page", col), (160, 190), d, lw=6)

def butterfly(open_=1.0):
    k = round(open_, 1)
    def d(g, w, h):
        ww = w * 0.45 * k
        g.ellipse([w / 2 - ww, h * .1, w / 2, h * .55], fill=(250, 150, 60, 255))
        g.ellipse([w / 2, h * .1, w / 2 + ww, h * .55], fill=(250, 150, 60, 255))
        g.ellipse([w / 2 - ww * .8, h * .45, w / 2, h * .85], fill=(250, 200, 70, 255))
        g.ellipse([w / 2, h * .45, w / 2 + ww * .8, h * .85], fill=(250, 200, 70, 255))
        g.rectangle([w / 2 - 3, h * .15, w / 2 + 3, h * .85], fill=INK)
    return sprite(("bfly", k), (120, 110), d, lw=4)

def crow(flap=0.0):
    k = round(flap, 1)
    def d(g, w, h):
        g.ellipse([w * .2, h * .35, w * .75, h * .8], fill=(40, 36, 48, 255))           # body
        g.ellipse([w * .62, h * .2, w * .9, h * .5], fill=(40, 36, 48, 255))            # head (no eyes)
        g.polygon([(w * .88, h * .3), (w * 1.0, h * .37), (w * .88, h * .42)], fill=(250, 190, 40, 255))
        g.polygon([(w * .25, h * .55), (w * .02, h * .5), (w * .2, h * .7)], fill=(40, 36, 48, 255))  # tail
        wy = h * (.45 - .35 * k)
        g.polygon([(w * .35, h * .5), (w * .55, wy), (w * .62, h * .55)], fill=(60, 56, 70, 255))  # wing
        g.line([(w * .45, h * .8), (w * .43, h * .97)], fill=INK, width=8); g.line([(w * .58, h * .8), (w * .6, h * .97)], fill=INK, width=8)
    return sprite(("crow", k), (220, 200), d, lw=5)

def tumbleweed():
    def d(g, w, h):
        g.ellipse([w * .05, h * .05, w * .95, h * .95], fill=(205, 160, 95, 255))
        for i in range(9):
            a = i * 0.7
            g.arc([w * (.15 + .05 * (i % 3)), h * (.15 + .04 * (i % 4)), w * (.85 - .03 * i % 3), h * (.85 - .03 * (i % 2))], a * 57, a * 57 + 200, fill=INK, width=6)
    return sprite("tumble", (200, 200), d, lw=5)

def chair():
    def d(g, w, h):
        br = (150, 92, 48, 255)
        g.rectangle([w * .2, h * .02, w * .3, h * .62], fill=br)           # back post
        g.rectangle([w * .2, h * .08, w * .8, h * .16], fill=br)
        g.rectangle([w * .2, h * .3, w * .8, h * .37], fill=br)
        g.rectangle([w * .1, h * .55, w * .9, h * .64], fill=br)           # seat
        g.rectangle([w * .18, h * .6, w * .26, h * .9], fill=br); g.rectangle([w * .74, h * .6, w * .82, h * .9], fill=br)
        g.chord([w * .0, h * .6, w * 1.0, h * 1.25], 20, 160, fill=br)       # rocker
        g.chord([w * .06, h * .6, w * .94, h * 1.15], 20, 160, fill=(0, 0, 0, 0))
    return sprite("chair", (300, 420), d, lw=5)

def bed():
    def d(g, w, h):
        br = (150, 92, 48, 255)
        g.rectangle([0, h * .05, w * .1, h], fill=br); g.rectangle([w * .9, h * .3, w, h], fill=br)
        g.rectangle([w * .05, h * .55, w * .95, h * .8], fill=br)
        g.ellipse([w * .08, h * .32, w * .32, h * .56], fill=(255, 252, 240, 255))      # pillow
        g.rounded_rectangle([w * .25, h * .4, w * .93, h * .68], radius=30, fill=(70, 150, 220, 255))  # blanket
    return sprite("bed", (700, 380), d, lw=6)

def fence(w=900):
    def d(g, W_, H_):
        br = (176, 112, 60, 255)
        g.rectangle([0, H_ * .3, W_, H_ * .45], fill=br); g.rectangle([0, H_ * .65, W_, H_ * .8], fill=br)
        n = 9
        for i in range(n):
            x = W_ * (i + .1) / n
            g.polygon([(x, H_ * .12), (x + W_ / n * .4, 0), (x + W_ / n * .8, H_ * .12), (x + W_ / n * .8, H_), (x, H_)], fill=br)
    return sprite(("fence", w), (w, 260), d, lw=6)

def tabletop(w=1300):
    def d(g, W_, H_):
        g.rectangle([0, 0, W_, H_ * .45], fill=(160, 98, 52, 255)); g.rectangle([0, H_ * .45, W_, H_ * .6], fill=(120, 72, 38, 255))
        g.rectangle([W_ * .08, H_ * .6, W_ * .14, H_], fill=(120, 72, 38, 255)); g.rectangle([W_ * .86, H_ * .6, W_ * .92, H_], fill=(120, 72, 38, 255))
    return sprite(("table", w), (w, 520), d, lw=6)

def torn_piece(col, seed):
    rng = np.random.RandomState(seed)
    def d(g, w, h):
        pts = []
        for i in range(7):
            a = i / 7 * 2 * math.pi + rng.uniform(-.25, .25); r = rng.uniform(.32, .48)
            pts.append((w / 2 + w * r * math.cos(a), h / 2 + h * r * math.sin(a)))
        g.polygon(pts, fill=col)
        g.line([pts[0], pts[3]], fill=(255, 255, 255, 160), width=4)
    return sprite(("piece", col, seed), (140, 120), d, lw=5)

def shadow_hat():
    """flat dark silhouette of a pointed hat (for the shadow on the door)."""
    def d(g, w, h):
        g.polygon([(w * .5, 0), (w * .68, h * .8), (w * .32, h * .8)], fill=(30, 22, 30, 255))
        g.ellipse([0, h * .72, w, h], fill=(30, 22, 30, 255))
    return sprite("shadowhat", (320, 360), d, outline=False)

def ink_line_hand():
    pass

def follow_card(text="بخش بعدی"):
    return E.card_sprite([text], w=620, size=110, rot=-4)
