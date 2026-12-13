"""rig3: procedurally drawn JOINTED characters (flat fill + thin brown ink), every limb = separate sprites.
Part sprite = (RGBA uint8, pivot(x,y)). Pose = angles (deg) per joint, forward kinematics in rig functions."""
import math, numpy as np, cv2
INK = (20, 35, 58, 255)          # BGR+A of #3A2314
def bgr(h): h = h.lstrip('#'); return (int(h[4:6],16), int(h[2:4],16), int(h[0:2],16), 255)

def spline(pts, closed=True, n=14):
    P = np.array(pts, np.float32); m = len(P); out = []
    for i in range(m if closed else m-1):
        p0, p1, p2, p3 = P[(i-1) % m], P[i], P[(i+1) % m], P[(i+2) % m]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    return np.array(out)

def part(pts, fill, lw=4, pivot=(0, 0), smooth=True, ss=3, extra=None):
    """pts relative to pivot (px). returns (sprite, pivot_in_sprite)."""
    P = spline(pts) if smooth else np.array(pts, np.float32)
    pad = 14; mn = P.min(0) - pad; mx = P.max(0) + pad
    W, H = int((mx[0]-mn[0])), int((mx[1]-mn[1]))
    im = np.zeros((H*ss, W*ss, 4), np.uint8)
    Q = ((P - mn) * ss).astype(np.int32)
    cv2.fillPoly(im, [Q], fill, cv2.LINE_AA)
    cv2.polylines(im, [Q], True, INK, lw*ss, cv2.LINE_AA)
    if extra:
        for e in extra: e(im, mn, ss)
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
    a = im[..., 3:4].astype(np.float32)/255
    im = np.dstack([(im[..., :3]*(1 if True else a)).astype(np.uint8), im[..., 3]])
    return im, (float(pivot[0]-mn[0]), float(pivot[1]-mn[1]))

def capsule(L, w0, w1, fill, lw=4, ox=0):
    """limb along +y from pivot(0,0) to (0,L): tapered rounded."""
    r0, r1 = w0/2, w1/2; pts = []
    for a in np.linspace(math.pi, 2*math.pi, 7): pts.append((r0*math.cos(a)+ox, r0*math.sin(a)))
    pts += [(r0+ox, 0), (r1+ox, L)]
    for a in np.linspace(0, math.pi, 7): pts.append((r1*math.cos(a)+ox, L+r1*math.sin(a)))
    pts += [(-r1+ox, L), (-r0+ox, 0)]
    return part(pts, fill, lw, (0, 0), smooth=False)

def blit(canvas, spr, pos, ang=0.0, scale=1.0, flip=False, tint=None):
    """draw sprite so its pivot lands on pos, rotated by ang degrees (clockwise on screen)."""
    im, pv = spr
    if flip: im = im[:, ::-1]; pv = (im.shape[1]-pv[0], pv[1])
    M = cv2.getRotationMatrix2D((pv[0], pv[1]), -ang, scale)
    M[0, 2] += pos[0]-pv[0]; M[1, 2] += pos[1]-pv[1]
    h, w = canvas.shape[:2]
    w_ = cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    if tint is not None:
        w_[..., :3] = (w_[..., :3].astype(np.float32)*tint).clip(0, 255).astype(np.uint8)
    a = w_[..., 3:4].astype(np.float32)/255
    canvas[..., :3] = (canvas[..., :3]*(1-a)+w_[..., :3]*a).astype(np.uint8)
    canvas[..., 3] = np.maximum(canvas[..., 3], w_[..., 3])

def tip(pos, ang, L):
    a = math.radians(ang); return (pos[0]-math.sin(a)*L, pos[1]+math.cos(a)*L)   # ang 0 = straight down
