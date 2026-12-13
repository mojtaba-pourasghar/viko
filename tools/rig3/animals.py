import math, numpy as np, cv2
from parts import *
TAN, MANE, HOOF = bgr('#E2B070'), bgr('#6B3A1A'), bgr('#2A1E1A')
BROWN, PINK, WHITE, YEL = bgr('#4A2C1E'), bgr('#F0C4A0'), bgr('#F4F0E6'), bgr('#F0A91E')
GREEN, GREEN2, RED, FLOWER = bgr('#4E9A3A'), bgr('#3C7F2E'), bgr('#D03A2E'), bgr('#E8A0C0')

# ------------------------------------------------------------------ HORSE (3/4 side, faces right)
def make_horse():
    P = {}
    P['body'] = part([(-125,-10),(-118,-55),(-70,-68),(0,-62),(70,-72),(115,-55),(128,-10),(112,45),(60,62),(-20,58),(-90,52),(-122,30)], TAN, 4, (0,0))
    P['neck'] = part([(-30,25),(-42,-30),(-26,-92),(-4,-128),(26,-142),(60,-128),(92,-92),(110,-60),(98,-50),(72,-74),(44,-62),(36,25)], TAN, 4, (0,10))
    P['ear'] = part([(-8,10),(-10,-30),(6,-44),(12,-2)], TAN, 3, (0,8))
    P['mane'] = part([(-6,-10),(-46,-30),(-28,-52),(-52,-70),(-30,-90),(-48,-112),(-10,-110),(18,-96),(4,-60),(14,-30)], MANE, 3, (0,-8))
    for k, (a, b, c, d) in {'F': (38, 24, 16, 76), 'H': (46, 30, 18, 80)}.items():
        P['up'+k] = capsule(d, a, c+6, TAN, 4)
        P['lo'+k] = capsule(d-6, c+2, c-4, TAN, 4)
    P['hoof'] = part([(-14,-2),(14,-2),(18,14),(-18,14)], HOOF, 3, (0,-2), smooth=True)
    P['tail1'] = capsule(60, 22, 18, MANE, 3); P['tail2'] = part([(-10,0),(10,0),(22,50),(4,90),(-16,60)], MANE, 3, (0,0))
    return P

def horse_gallop(P, W, H, x, y, t, scale=1.0, tint_far=0.78, lean=0, flip=False, rear=0):
    """t in cycles. returns RGBA frame (W,H). ground contact y."""
    f = np.zeros((H, W, 4), np.uint8); s = scale
    ph = 2*math.pi*t
    bob = math.sin(ph*2)*7*s
    pitch = math.sin(ph*2+0.6)*4 - rear
    by = y - 190*s + bob                       # body centre
    bpos = (x, by)
    def leg(shoulder, key, off, far, front):
        up, lo = P['up'+key], P['lo'+key]
        sw = math.sin(ph+off)
        a1 = (sw*52 if front else sw*46) + pitch*0.0 + rear*(0.9 if front else -0.2)
        bend = max(0.0, math.sin(ph+off+1.3))*(70 if front else 55)
        a2 = a1 + (bend if front else -bend*0.9)       # front: knee folds back, hind: hock folds forward
        if rear and front: a1, a2 = -70 + 20*math.sin(ph*3+off), -20
        k = tip(shoulder, a1, 72*s*(1.0 if front else 1.05))
        kn = tip(k, a2, 76*s)
        tn = None if not far else tint_far
        blit(f, up, shoulder, a1, s, tint=tn); blit(f, lo, k, a2, s, tint=tn); blit(f, P['hoof'], kn, a2*0.7, s, tint=tn)
    sh = lambda dx, dy: (bpos[0]+dx*s, bpos[1]+dy*s)
    # far legs (darker) -> tail -> body -> near legs -> neck -> mane
    leg(sh(78, 38), 'F', math.pi*0.35, True, True); leg(sh(-82, 38), 'H', math.pi*0.35+math.pi, True, False)
    tb = sh(-122, -35); ta = 118 + math.sin(ph*2+1)*14 - rear*0.5; tb2 = tip(tb, ta, 54*s)
    blit(f, P['tail1'], tb, ta, s); blit(f, P['tail2'], tb2, ta + 25 + math.sin(ph*2+2)*18, s)
    blit(f, P['body'], bpos, pitch, s)
    leg(sh(70, 42), 'F', 0, False, True); leg(sh(-88, 42), 'H', math.pi, False, False)
    nb = sh(82, -50); na = 24 - pitch*1.2 + math.sin(ph*2+0.3)*5 + rear*0.8
    blit(f, P['neck'], nb, na, s)
    # ears + mane ride on the neck: transform neck-local points
    def loc(px, py, ang, org):
        a = math.radians(ang); return (org[0] + (px*math.cos(a) - py*math.sin(a))*s, org[1] + (px*math.sin(a) + py*math.cos(a))*s)
    blit(f, P['ear'], loc(14, -134, na, nb), na + 8 + math.sin(ph*2)*6, s)
    blit(f, P['mane'], loc(-30, -50, na, nb), na + math.sin(ph*2+1.5)*10, s)
    return f

# ------------------------------------------------------------------ VULTURE (3/4 side, faces right)
def make_vulture(tie=False, hat=False):
    P = {}
    P['body'] = part([(-30,-60),(30,-62),(56,0),(40,70),(-8,92),(-48,40),(-50,-20)], BROWN, 4, (0,-30))
    P['ruff'] = part([(-30,0),(-8,-18),(14,-4),(34,-16),(32,14),(8,22),(-14,16)], WHITE, 3, (0,0))
    P['neck'] = capsule(52, 22, 18, PINK, 3)
    P['head'] = part([(-22,-8),(-18,-34),(4,-44),(24,-30),(26,-4),(8,10),(-12,8)], PINK, 3, (0,6))
    P['beak'] = part([(0,-8),(34,-14),(52,2),(36,22),(12,14)], YEL, 3, (0,0))
    P['wA'] = part([(-14,0),(70,-10),(78,24),(0,34)], BROWN, 4, (0,12))                # upper wing
    P['wB'] = part([(-8,-6),(74,-14),(84,20),(70,34),(-6,28)], BROWN, 4, (0,10))       # forearm
    fe = [(-4,-8),(30,-26),(70,-34),(112,-26),(130,-6),(112,14),(70,26),(34,30),(-4,24)]
    P['wC'] = part(fe, BROWN, 4, (0,8),
                   extra=[lambda im,mn,ss,i=i: cv2.line(im, tuple(int(v) for v in (np.array((30+i*22, -26+ i*6))-mn)*ss), tuple(int(v) for v in (np.array((38+i*24, 22))-mn)*ss), INK, 3*ss, cv2.LINE_AA) for i in range(4)])
    P['thigh'] = capsule(34, 24, 16, BROWN, 3); P['shin'] = capsule(36, 11, 9, YEL, 3)
    P['foot'] = part([(-8,-3),(26,-2),(40,6),(26,14),(-8,10)], YEL, 3, (0,2))
    P['tail'] = part([(-8,0),(8,0),(30,70),(12,86),(-6,76),(-26,70)], BROWN, 3, (0,0))
    if tie: P['tie'] = part([(-6,0),(6,0),(10,16),(4,44),(0,52),(-4,44),(-10,16)], RED, 3, (0,0))
    if hat:
        P['hat'] = part([(-34,8),(-30,-6),(-12,-18),(14,-18),(32,-6),(38,8),(0,14)], bgr('#6A4FA0'), 3, (0,8),
                        extra=[lambda im,mn,ss: [cv2.circle(im, tuple(int(v) for v in (np.array(c)-mn)*ss), 7*ss, FLOWER, -1, cv2.LINE_AA) for c in [(-8,-20),(10,-22),(24,-10)]]])
    return P

def vulture_pose(P, W, H, x, y, t, mode='fly', scale=1.0, flip=False, sx=1):
    """mode fly|stand|talk. t in cycles."""
    f = np.zeros((H, W, 4), np.uint8); s = scale; ph = 2*math.pi*t
    fx = -1 if flip else 1
    def D(dx, dy): return (x + fx*dx*s, y + dy*s)
    def blit2(sp, pos, ang): blit(f, sp, pos, ang*fx, s, flip=flip)
    if mode == 'fly':
        y += math.sin(ph)*14*s
        flap = math.sin(ph)
        shA = 52*flap - 50; elbow = 30*math.sin(ph-0.7); hand = 40*math.sin(ph-1.4)
        for far in (True, False):
            sh = D(-6 + (14 if far else 0), -30 + (-8 if far else 0))
            tn = 0.75 if far else None
            a1 = 90 + (shA if True else 0) ; a1 = 90 + shA*0.9
            # wing chain along +x rotated: use angle measured from +x -> convert: sprite points along +x, rotate ang
            for k, (spn, L, ang) in enumerate((('wA', 76, a1-90), ('wB', 76, a1-90+elbow), ('wC', 118, a1-90+elbow+hand))):
                pass
            ang1 = -70*(-flap)-10 if False else (-40 + 50*flap)
            ang2 = ang1 + 28*math.sin(ph-0.9); ang3 = ang2 + 32*math.sin(ph-1.7)
            e1 = (sh[0] + fx*math.cos(math.radians(ang1))*74*s, sh[1] + math.sin(math.radians(ang1))*74*s)
            e2 = (e1[0] + fx*math.cos(math.radians(ang2))*78*s, e1[1] + math.sin(math.radians(ang2))*78*s)
            if far: pass
            im1 = P['wA']; im2 = P['wB']; im3 = P['wC']
            blit(f, im1, sh, ang1*fx, s, flip=flip, tint=tn); blit(f, im2, e1, ang2*fx, s, flip=flip, tint=tn); blit(f, im3, e2, ang3*fx, s, flip=flip, tint=tn)
            if far:
                blit2(P['tail'], D(-44, 20), 100+ math.sin(ph)*10)
                blit2(P['body'], D(0, 0), 8 + math.sin(ph)*3)
        blit2(P['thigh'], D(0, 54), 40+10*math.sin(ph)); blit2(P['shin'], D(10, 84), 20); blit2(P['foot'], D(16, 118), 15)
    else:
        sway = math.sin(ph)*3
        if mode == 'talk': sway = math.sin(ph*3)*5
        blit2(P['tail'], D(-26, 58), 14)
        blit2(P['thigh'], D(-8, 56), -6); blit2(P['shin'], D(-6, 88), 6); blit2(P['foot'], D(-2, 120), 0)
        blit2(P['thigh'], D(14, 56), 6); blit2(P['shin'], D(12, 88), -4); blit2(P['foot'], D(18, 120), 0)
        blit2(P['body'], D(0, 0), -6 + sway)
        for sd in (-1, 1):   # folded wing arms, flap on emphasis
            ex = (18*math.sin(ph*2) if mode == 'talk' else 4)
            blit2(P['wA'], D(-6, -28), 70 + ex + (-6 if sd == 1 else 0)); 
    nb = D(22, -34)
    blit2(P['ruff'], D(24, -26), 0)
    blit2(P['neck'], nb, 180 - (14 + 8*math.sin(ph*2)) if False else 180)
    hp = (nb[0] + fx*0, nb[1] - 52*s)
    ha = 6*math.sin(ph*2) if mode != 'fly' else 0
    blit2(P['head'], D(24, -86), ha)
    blit2(P['beak'], D(36, -90), ha + (8 if mode == 'talk' and math.sin(ph*6) > 0 else 0))
    if 'tie' in P: blit2(P['tie'], D(26, -16), 6)
    if 'hat' in P: blit2(P['hat'], D(22, -118), ha - 6)
    return f
