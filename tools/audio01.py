#!/usr/bin/env python3
"""Synthesised music + ambience + effects for reel 1 (all original, all synthesised here:
no samples, no Freesound, no existing tune). Writes a stereo 44.1 kHz wav.
Usage: python3 tools/audio01.py out.wav
"""
import sys, math, os
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
T = 118.0
N = int(T * SR)
rng = np.random.RandomState(11)
# REAL_AMB=1: wind, clock, floor creaks and kids' laughter come from Freesound recordings in mix01.py instead
REAL_AMB = os.environ.get("REAL_AMB") == "1"

def nt(f):  # midi -> hz
    return 440.0 * 2 ** ((f - 69) / 12)

def env(n, a=0.01, d=0.1, s=0.7, r=0.1):
    e = np.ones(n)
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    na, nr = min(na, n), min(nr, n)
    if na: e[:na] = np.linspace(0, 1, na)
    if nd and na + nd < n: e[na:na + nd] = np.linspace(1, s, nd)
    if na + nd < n: e[na + nd:] = s
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e

def osc(freq, dur, harm, vib=0.0, vib_hz=5.5, glide=None):
    n = int(dur * SR); t = np.arange(n) / SR
    f = np.full(n, freq) if glide is None else np.linspace(freq, glide, n)
    f = f * (1 + vib * np.sin(2 * np.pi * vib_hz * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.zeros(n)
    for h, a in harm:
        y += a * np.sin(h * ph)
    return y

def trumpet(m, dur, vel=0.5, vib=0.004):
    harm = [(h, 1.0 / h ** 0.7) for h in range(1, 10)]
    y = osc(nt(m), dur, harm, vib=vib) * env(int(dur * SR), 0.03, 0.08, 0.8, 0.08)
    return y * vel * 0.35

def tuba(m, dur, vel=0.6):
    y = osc(nt(m), dur, [(1, 1), (2, .6), (3, .35), (4, .15)]) * env(int(dur * SR), 0.02, 0.05, 0.7, 0.06)
    return y * vel * 0.5

def accordion(ms, dur, vel=0.4):
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.zeros(n)
    for m in ms:
        for det in (-0.004, 0.0, 0.004):
            y += osc(nt(m) * (1 + det), dur, [(h, 1.0 / h) for h in range(1, 8)])
    y *= (0.8 + 0.2 * np.sin(2 * np.pi * 6 * t)) * env(n, 0.03, 0.05, 0.85, 0.07)
    return y * vel * 0.07

def clarinet(m, dur, vel=0.4):
    y = osc(nt(m), dur, [(h, 1.0 / h) for h in (1, 3, 5, 7, 9)], vib=0.003) * env(int(dur * SR), 0.03, 0.05, 0.85, 0.06)
    return y * vel * 0.3

def kilo(m, dur=0.5, vel=0.5, bend=None):
    y = osc(nt(m), dur, [(1, 1), (4, 0.35), (10, 0.12)], glide=None if bend is None else nt(m) * bend)
    n = len(y)
    return y * np.exp(-np.arange(n) / SR * 7) * vel * 0.4

def whistle(m, dur, vel=0.4):
    y = osc(nt(m), dur, [(1, 1), (2, 0.1)], vib=0.012, vib_hz=7) * env(int(dur * SR), 0.04, 0.05, 0.8, 0.08)
    return y * vel * 0.3

def noise(n):
    return rng.randn(n)

def bp(x, lo, hi, order=2):
    return signal.lfilter(*signal.butter(order, [lo / (SR / 2), hi / (SR / 2)], "band"), x)

def lp(x, fc, order=2):
    return signal.lfilter(*signal.butter(order, fc / (SR / 2), "low"), x)

def hp(x, fc, order=2):
    return signal.lfilter(*signal.butter(order, fc / (SR / 2), "high"), x)

def drum_small(vel=0.5):
    n = int(0.18 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 190 * np.exp(-t * 8) * t * 4 + 0) * np.exp(-t * 22) * 0.6 + bp(noise(n), 1500, 6000) * np.exp(-t * 30) * 0.4) * vel * 0.6

def drum_big(vel=0.8):
    n = int(0.5 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (75 + 60 * np.exp(-t * 14)) * t) * np.exp(-t * 7) * vel * 0.9

def cymbal(vel=0.5, dur=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    return hp(noise(n), 5000) * np.exp(-t * 4.5) * vel * 0.25

def wood(vel=0.8):
    n = int(0.22 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 620 * t) * np.exp(-t * 30) + bp(noise(n), 300, 2500) * np.exp(-t * 40) * 0.8) * vel * 0.8

def step_sound(vel=0.3, soft=True):
    n = int(0.09 * SR); t = np.arange(n) / SR
    return lp(noise(n), 700 if soft else 1500) * np.exp(-t * 55) * vel * 1.6

def tick(vel=0.25, hi=True):
    n = int(0.03 * SR); t = np.arange(n) / SR
    return bp(noise(n), 1800 if hi else 1200, 5000) * np.exp(-t * 160) * vel

def slide(dur=0.7, f0=330, f1=110, vel=0.4):
    y = osc(f0, dur, [(h, 1.0 / h) for h in range(1, 6)], glide=f1) * env(int(dur * SR), 0.02, 0.05, 0.8, 0.12)
    return y * vel * 0.3

def squeak(f0, dur=0.12, vel=0.3):
    return osc(f0, dur, [(1, 1), (2, 0.2)], glide=f0 * 1.25) * env(int(dur * SR), 0.01, 0.03, 0.6, 0.04) * vel * 0.4

def wind(dur, vel=0.25, color=900, gust=0.3, seed=0):
    r = np.random.RandomState(seed)
    n = int(dur * SR)
    y = bp(r.randn(n), 120, color, 2)
    t = np.arange(n) / SR
    mod = 0.55 + 0.45 * np.sin(2 * np.pi * (0.13 + gust * 0.1) * t + seed) * np.sin(2 * np.pi * 0.37 * t + 1.3 * seed)
    return y * mod * vel * 0.35

class Mix:
    def __init__(self):
        self.L = np.zeros(N); self.R = np.zeros(N)

    def add(self, sig, t0, gain=1.0, pan=0.0):
        i = int(t0 * SR)
        if i >= N or i + len(sig) <= 0:
            return
        a = max(0, -i); b = min(len(sig), N - i)
        s = sig[a:b] * gain
        gl, gr = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
        self.L[i + a:i + b] += s * gl * 1.414
        self.R[i + a:i + b] += s * gr * 1.414

    def duck(self, t0, t1, amount=0.5):
        a, b = int(t0 * SR), int(t1 * SR)
        g = np.ones(N); g[a:b] = amount
        # smooth
        g = np.convolve(g, np.ones(2000) / 2000, mode="same")
        self.L *= g; self.R *= g

# ----------------------------------------------------------------------------- score
M = Mix()
C4, D4, E4, F4, G4, A4, B4, C5, D5, E5, G5 = 60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 79
THEME = [(E4, .35), (G4, .35), (C5, .5), (B4, .25), (C5, .9)]  # Viko theme (trumpet), original

def theme(t0, vel=0.6, inst=trumpet, shift=0, tempo=1.0):
    t = t0
    for m, d in THEME:
        M.add(inst(m + shift, d / tempo * 0.95, vel), t, 1.0, -0.1)
        t += d / tempo
    return t

def march(t0, t1, tempo=1.0, vel=0.5):
    """two-beat oom-pah march, tuba + accordion + small drum, C major."""
    beat = 0.5 / tempo
    t = t0; k = 0
    bass = [36, 43, 41, 43]  # C G F G
    chords = [[60, 64, 67], [59, 62, 67], [60, 65, 69], [59, 62, 67]]
    while t < t1:
        bar = (k // 4) % 4
        if k % 2 == 0:
            M.add(tuba(bass[bar] + 0, beat * 0.9, vel), t, 1.0, -0.2)
        else:
            M.add(accordion(chords[bar], beat * 0.8, vel), t, 1.0, 0.25)
            M.add(drum_small(vel * 0.8), t, 0.7, 0.1)
        k += 1; t += beat

def tune_loop(t0, t1, tempo=1.0, vel=0.5, inst=clarinet):
    """short looping melody (original): 8 notes"""
    mel = [C5, E5, G5, E5, D5, B4, C5, G4]
    beat = 0.25 / tempo
    t = t0; k = 0
    while t < t1:
        M.add(inst(mel[k % 8], beat * 0.9, vel), t, 1.0, 0.0)
        k += 1; t += beat

# ---- ambience beds
for (a, b, v, col, seed) in ([] if REAL_AMB else [(0, 8, .22, 900, 1), (8, 17, .2, 800, 2), (17, 25, .22, 900, 3), (25, 32, .2, 800, 4), (32, 41, .22, 900, 5),
                             (41, 57, .3, 1000, 6), (88, 118, .1, 700, 7)]):
    M.add(wind(b - a, v, col, seed=seed), a, 1.0)
# clock tick-tock in town (0-25, 41-47 away) and in the room (57-76, 94-102)
for a, b in (() if REAL_AMB else ((0, 25), (57, 76), (88, 94))):
    t = a
    while t < b:
        M.add(tick(0.12, True), t, 1.0, 0.4)
        M.add(tick(0.10, False), t + 0.5, 1.0, 0.4)
        t += 1.0
# room: creaks
for t in (() if REAL_AMB else (57.1, 62.4, 65.5, 70.0, 77.0, 80.5)):
    M.add(bp(noise(int(0.35 * SR)), 200, 900) * env(int(0.35 * SR), 0.05, 0.1, 0.4, 0.15) * 0.18, t, 1.0)

# ---- S1 hat walks in (0-8): a soft kilo note + footstep per step
pent = [C5, D5, E5, G5, E5, D5]
for i, t in enumerate(np.arange(0.2, 8.0, 0.286)):
    M.add(step_sound(0.22), t, 1.0, -0.4 + 0.8 * (t / 8))
    M.add(kilo(pent[i % 6] - 12, 0.3, 0.35), t, 1.0, -0.4 + 0.8 * (t / 8))
# ---- S2 (8-17): march enters, trumpet at the end
march(8.0, 16.2, 1.0, 0.35)
for i, t in enumerate(np.arange(8.2, 17.0, 0.286)):
    M.add(step_sound(0.12), t, 1.0)
M.add(trumpet(C5, 0.5, 0.5), 16.1, 1.0)
M.add(trumpet(G4, 0.6, 0.5), 16.55, 1.0)
# ---- S3 (17-25): greeting accent on "ماجراجو" (about 20.2), then a dry gust and silence
M.add(trumpet(G5, 0.9, 0.55), 20.2, 1.0)
M.duck(21.0, 22.0, 0.35)
# ---- S4 (25-32): baker steps from the left, accordion notes
for t in np.arange(24.6, 25.5, 0.3):
    M.add(step_sound(0.2), t, 1.0, -0.8)
M.add(accordion([57, 60, 64], 0.5, 0.6), 25.4, 1.0, -0.6)
M.add(accordion([55, 59, 62], 0.7, 0.6), 26.0, 1.0, -0.6)
for t in np.arange(31.0, 31.8, 0.5):
    M.add(bp(noise(int(0.2 * SR)), 300, 1200) * 0.05, t, 1.0)
# ---- S5 (32-41): accelerating march, then "toq", cymbal, slide trombone, kids laughing (synthesised squeaks)
tc = 32.0; tempo = 1.0
while tc < 38.3:
    march(tc, tc + 1.0, tempo, 0.4)
    tc += 1.0; tempo += 0.12
tune_loop(33.0, 38.3, 1.6, 0.25)
M.add(wood(1.0), 38.3, 1.0, 0.5); M.add(cymbal(0.7, 1.2), 38.3, 1.0); M.add(slide(0.8, 420, 120, 0.5), 38.35, 1.0)
M.duck(38.2, 38.6, 0.5)
for k in range(0 if REAL_AMB else 26):
    tt = 38.45 + k * 0.1 + rng.rand() * 0.04
    M.add(squeak(700 + 500 * rng.rand(), 0.1, 0.35 * (1 - k / 40)), tt, 1.0, rng.uniform(-0.5, 0.8))
for t in np.arange(32.3, 38.0, 0.33):
    M.add(step_sound(0.12), t, 1.0, 0.0)
# ---- S6 (41-47): music stops, one dry trumpet note
M.add(trumpet(G4, 5.2, 0.38, vib=0.0015), 41.2, 1.0)
# ---- S7 (47-57): suspended two-note theme, dust step
M.add(trumpet(E4, 1.6, 0.25), 49.0, 1.0); M.add(trumpet(G4, 2.2, 0.25), 50.7, 1.0)
M.add(bp(noise(int(0.3 * SR)), 600, 3500) * np.exp(-np.arange(int(0.3 * SR)) / SR * 9) * 0.25, 51.2, 1.0)
M.add(bp(noise(int(0.3 * SR)), 600, 3500) * np.exp(-np.arange(int(0.3 * SR)) / SR * 9) * 0.22, 53.4, 1.0)
M.add(step_sound(0.2), 51.5, 1.0); M.add(step_sound(0.2), 53.5, 1.0)
# ---- S8-S11: repeating march/tune that speeds up with every trip back
march(57.5, 71.2, 1.0, 0.38)
M.add(drum_big(0.6), 57.55, 1.0)
for t in np.arange(58.5, 62.8, 0.33):
    M.add(step_sound(0.18, False), t, 1.0)
M.add(trumpet(C5, 0.5, 0.5), 57.6, 1.0)
for t in np.arange(64.0, 71.0, 0.5):
    M.add(step_sound(0.12, False), t, 1.0)
M.add(wood(0.4), 72.2, 1.0, 0.6)    # door handle click
M.add(bp(noise(int(0.04 * SR)), 1500, 6000) * 0.6, 72.25, 1.0)
M.add(tuba(36, 0.2, 0.4), 71.35, 1.0)
M.add(trumpet(C5, 0.25, 0.4), 71.4, 1.0)
# restart after the cut at 71.3
for (a, b, tp) in ((73.2, 79.9, 1.0), (79.9, 83.8, 1.4), (83.8, 94.0, 1.9)):
    march(a, b, tp, 0.35); tune_loop(a, b, tp * 1.0, 0.2)
for t in np.arange(76.3, 88.0, 0.4):
    M.add(step_sound(0.15, False), t, 1.0)
    if int(t * 10) % 8 == 0:
        M.add(wood(0.25), t + 0.3, 0.7, 0.3)   # teapot / rope / ladder clunks
# ---- S12 (88-94): bag rumbles ("gul-gul" + knocking)
for t in np.arange(88.3, 94.0, 0.35):
    f = 90 + 30 * math.sin(t * 7)
    M.add(osc(f, 0.25, [(1, 1), (2, .3)], glide=f * 1.4) * np.exp(-np.arange(int(.25 * SR)) / SR * 8) * 0.35, t, 1.0)
    if int(t * 10) % 7 < 3:
        M.add(wood(0.4), t + 0.17, 1.0, -0.3)
# ---- S13 (94-102): time-lapse, stretched kilo notes, seasons, page flips
for k, t in enumerate(np.arange(94.2, 102.0, 0.5)):
    M.add(kilo([C5, E5, G5, A4][k % 4] , 0.7, 0.4, bend=1.0 + 0.06 * math.sin(k)), t, 1.0, -0.5 + (k % 5) * 0.25)
for t in np.arange(94.5, 101.0, 0.6):
    M.add(bp(noise(int(0.12 * SR)), 1000, 5000) * np.exp(-np.arange(int(.12 * SR)) / SR * 25) * 0.3, t, 1.0, rng.uniform(-.7, .7))
M.add(wind(2.0, 0.5, 1800, seed=21), 94.0, 1.0)             # winter wind
for t in np.arange(96.2, 97.8, 0.4):                       # spring birds
    M.add(squeak(1800 + 600 * rng.rand(), 0.09, 0.3), t, 1.0, 0.4); M.add(squeak(2300, 0.07, 0.25), t + 0.1, 1.0, 0.4)
for t in np.arange(98.0, 100.0, 0.18):                     # summer crickets
    M.add(bp(noise(int(0.05 * SR)), 3500, 5200) * 0.12, t, 1.0, -0.5)
M.add(bp(noise(int(1.8 * SR)), 1500, 4000) * 0.12, 100.1, 1.0)   # autumn leaves
# ---- S14 (102-112): drag scrape, impact, then a slow droopy tune
sc = bp(noise(int(4.8 * SR)), 300, 2500) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * np.arange(int(4.8 * SR)) / SR)) * 0.25
M.add(sc * env(len(sc), 0.5, 0.1, 1.0, 0.2), 103.2, 1.0)
M.add(wood(1.0), 108.0, 1.0, 0.4); M.add(cymbal(0.8, 1.6), 108.0, 1.0); M.add(drum_big(0.9), 108.0, 1.0)
M.duck(107.95, 108.4, 0.4)
for k, m in enumerate([G4, E4, D4, C4]):
    M.add(clarinet(m, 0.7, 0.3), 109.5 + k * 0.8, 1.0, -0.1)
M.add(slide(0.9, 300, 150, 0.3), 109.0, 1.0)
M.add(tuba(36, 1.2, 0.35), 112.0, 0.0)
# ---- S15 (112-118): happy ending, 4-note trumpet + high finish
M.add(drum_small(0.5), 112.3, 1.0)
M.add(wood(0.3), 112.4, 1.0, 0.5)
t0 = 115.5 if REAL_AMB else 113.0   # with speech the fanfare comes after the follow line
t = t0
for m, d in ((E4, .3), (G4, .3), (C5, .35), (E5, 1.6)):
    M.add(trumpet(m, d, 0.6), t, 1.0, 0.0); t += d
M.add(tuba(36, 0.4, 0.5), t0, 1.0); M.add(tuba(43, 0.4, 0.5), t0 + 0.6, 1.0)
M.add(cymbal(0.5, 1.5), t0 + 2.0, 1.0)

# ---- master: gentle limiter + fades
out = np.stack([M.L, M.R], axis=1)
out = np.tanh(out * 1.1)
peak = np.abs(out).max()
out = out / peak * 0.85
fade = np.ones(N); fade[:int(0.05 * SR)] = np.linspace(0, 1, int(0.05 * SR)); fade[-int(0.6 * SR):] = np.linspace(1, 0, int(0.6 * SR))
out *= fade[:, None]
wavfile.write(sys.argv[1] if len(sys.argv) > 1 else "/tmp/work/reel01_audio.wav", SR, (out * 32767).astype(np.int16))
print("audio ok", out.shape, "peak", peak)
