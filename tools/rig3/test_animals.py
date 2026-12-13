import cv2, numpy as np, sys
from animals import *
H = make_horse(); V = make_vulture(tie=True); V2 = make_vulture(hat=True)
W, Ht = 1680, 944
bg = cv2.imread('../../art/episode-01/v2/bg-desert-dunes.png'); bg = cv2.resize(bg, (W, Ht))
def over(bg, fr):
    o = bg.copy(); a = fr[..., 3:4].astype(np.float32)/255
    o[:] = (o*(1-a) + fr[..., :3]*a).astype(np.uint8); return o
tiles = []
for t in (0, .17, .33, .5, .67, .83):
    fr = horse_gallop(H, W, Ht, 800, 820, t, 1.1); tiles.append(over(bg, fr)[300:944, 300:1300])
cv2.imwrite('/tmp/horse_cycle.png', np.vstack([np.hstack(tiles[:3]), np.hstack(tiles[3:])])[::2, ::2])
tiles = []
for t, m in ((0, 'fly'), (.25, 'fly'), (.5, 'fly'), (.75, 'fly'), (0, 'stand'), (.3, 'talk')):
    fr = vulture_pose(V if m != 'fly' or t < .6 else V2, W, Ht, 800, 450, t, m, 2.0); tiles.append(over(bg, fr)[100:800, 300:1300])
cv2.imwrite('/tmp/vulture_cycle.png', np.vstack([np.hstack(tiles[:3]), np.hstack(tiles[3:])])[::2, ::2])
