"""Background loader for episode-1 v2 art (16:9 sheets scaled to 1920 px tall, padded)."""
import os, cv2, numpy as np
import engine as E
from engine import ART, H, PAD

def _sky(im, color=(245, 227, 191)):
    """flood the blank white sky (connected to the top edge) with a flat light-blue sky."""
    h, w = im.shape[:2]
    m = (im.min(2) > 238).astype(np.uint8)
    n, lab = cv2.connectedComponents(m)
    top = set(np.unique(lab[0][m[0] > 0]))
    for k in top:
        if k: im[lab == k] = color
    return im

def _fix(name, im):
    if name in ("bg-town-street", "bg-town-street-top"):
        im = _sky(im)
    if name == "bg-town-street":
        # the generated street has a blank white ground; paint it the same sand as the town-from-above view
        g = im[int(im.shape[0] * 0.55):]
        m = (g.min(2) > 235)
        g[m] = (150, 215, 240)   # BGR sand #F0D796
    return im

def bg_image(name):
    key = "bg2:" + name
    if key in E._cache: return E._cache[key]
    p = None
    for d in ("episode-01/v2", "episode-01/backgrounds", "episode-01/props"):
        q = os.path.join(ART, d, name + ".png")
        if os.path.exists(q): p = q; break
    im = cv2.imread(p, cv2.IMREAD_COLOR)
    im = _fix(name, im)
    s = 1920 / im.shape[0]   # scene space is always 1920 tall (reel and YouTube)
    im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    im = cv2.copyMakeBorder(im, PAD, PAD, PAD, PAD, cv2.BORDER_REPLICATE)
    E._cache[key] = im
    return im

def render_bg(name, cam):
    im = bg_image(name)
    z = cam.z
    M = np.array([[z, 0, -z * (PAD + cam.ox)], [0, z, -z * (PAD + cam.oy)]], np.float64)
    return cv2.warpAffine(im, M, (E.W, E.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def bg_size(name):
    im = bg_image(name); return im.shape[1] - 2 * PAD, im.shape[0] - 2 * PAD
