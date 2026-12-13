#!/usr/bin/env python3
"""Episode 1 part 2 «ظهر در شهر مرده» soundtrack — v2 (rebuild): same score and foley as v1, re-timed onto the 69 shots of
tools/reel02v2.py through V1_TO_V2 (each v1 cue lands on the v2 shot with the same action); Zago now talks (Alnilam).
Original synthesised fast western score — NO brass: banjo, acoustic guitar, double bass (Karplus-Strong plucks),
fiddle, harmonica, whistle, bells, kick/snare train-beat, claps; 140-170 BPM, always moving, sudden stops for gags.
Viko's 5-note theme on whistle + banjo; Zago = low baritone guitar/bass + whip crack.
Designed silence before the shot (s42), then a cartoon BANG with echoes (not a real gun).
Freesound CC0 foley (output/episode-01/audio-licenses.md), Gemini-TTS speech; music ducked under speech.
Usage: python3 tools/audio02v2.py voice_dir freesound_dir out.wav
"""
import sys, os, math, subprocess
import numpy as np
from scipy import signal
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__))
vdir, fdir, out_p = sys.argv[1:4]

src = open(os.path.join(HERE, "audio01.py")).read().split("# ----------------------------------------------------------------------------- score")[0]
ns = {"__name__": "synth"}
exec(src, ns)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "rig2"))
import reel02v2 as R
SR = ns["SR"]
T = R.TOTAL; N = int(T * SR)
ns["T"], ns["N"] = T, N
whistle, noise, bp, lp, hp, drum_small, drum_big, cymbal, wood, slide, osc, env, nt = (ns[k] for k in
    ("whistle", "noise", "bp", "lp", "hp", "drum_small", "drum_big", "cymbal", "wood", "slide", "osc", "env", "nt"))
V1_TO_V2 = dict(s01="s01", s02="s02", s03="s03", s04="s04", card="s05", s05="s06", s06="s07", s07="s08", s08="s11", s09="s12",
                s10="s13", s11="s14", s12="s15", s13="s16", s14="s17", s15="s18", s16="s20", s17="s22", s18="s24", s19="s25",
                s20="s26", s21="s27", s22="s28", s23="s29", s24="s30", s25="s34", s26="s35", s27="s36", s28="s37", s29="s38",
                s30="s40", s31="s41", s32="s43", s33="s44", s34="s45", s35="s46", s36="s46", s37="s47", s38="s48", s39="s49",
                s40="s50", s41="s51", s42="s52", s43="s53", s44="s54", s45="s55", s46="s56", s47="s57", s48="s58", s49="s58",
                s50="s59", s51="s60", s52="s60", s53="s61", s54="s62", s55="s63", s56="s64", s57="s65", s58="s66", s59="s67",
                s60="s68", s61="s69")
_v2 = {n: (t0, d) for n, t0, d in R.SHOTS}
SHOT = {k: _v2[v] for k, v in V1_TO_V2.items()}
SHOT.update({"v2" + n: v for n, v in _v2.items()})
S0 = lambda n: SHOT[n][0]
D0 = lambda n: SHOT[n][1]
E0 = lambda n: SHOT[n][0] + SHOT[n][1]
rng = np.random.RandomState(7)

# ----------------------------------------------------------------------------- instruments (no brass)
def ks(freq, dur, g=0.996, bright=1.0, seed=None):
    """Karplus-Strong plucked string"""
    n = int(dur * SR); L = max(2, int(SR / freq))
    x = np.zeros(n); burst = rng.randn(L)
    if bright < 1: burst = lp(burst, 600 + 5000 * bright)
    x[:L] = burst
    a = np.zeros(L + 2); a[0] = 1; a[L] = -g * 0.5; a[L + 1] = -g * 0.5
    y = signal.lfilter([1.0], a, x)
    nr = min(n, int(0.03 * SR)); y[-nr:] *= np.linspace(1, 0, nr)
    return y / (np.abs(y).max() + 1e-9)

def banjo(m, dur=0.35, vel=0.5):
    y = ks(nt(m), dur, g=0.990, bright=1.0)
    y = y + 0.5 * hp(y, 1800)                  # bright head twang
    return y * vel * 0.32

def guitar(m, dur=0.8, vel=0.5):
    return lp(ks(nt(m), dur, g=0.997, bright=0.45), 3500) * vel * 0.35

def strum(chord, t0, vel=0.45, dur=0.35, up=False, mix=None):
    for k, m in enumerate(chord[::-1] if up else chord):
        (mix or MU).add(guitar(m, dur, vel * (0.9 if up else 1.0)), t0 + k * 0.012, 1.0, 0.25)

def bass(m, dur=0.4, vel=0.6):
    y = lp(ks(nt(m), dur, g=0.995, bright=0.3), 900)
    return y * env(len(y), 0.003, 0.05, 0.8, 0.05) * vel * 0.75

def fiddle(m, dur, vel=0.4, vib=0.007, slide_from=None):
    n = int(dur * SR); t = np.arange(n) / SR
    f0 = nt(m)
    f = np.full(n, f0) if slide_from is None else f0 + (nt(slide_from) - f0) * np.exp(-t * 18)
    f = f * (1 + vib * np.sin(2 * np.pi * 6.0 * t) * np.clip(t * 4, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum((1.0 / h) * np.sin(h * ph) for h in range(1, 14))          # bowed saw
    y = bp(y, 280, 6000) + bp(noise(n), 2000, 7000) * 0.04             # body + bow hair
    return y * env(n, 0.04, 0.06, 0.85, 0.06) * vel * 0.22

def harmonica(m, dur, vel=0.4, bend=0.0):
    n = int(dur * SR); t = np.arange(n) / SR
    f = nt(m) * (1 + bend * np.exp(-t * 6)) * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(a * np.sin(h * ph) for h, a in ((1, 1), (2, .7), (3, .55), (4, .3), (5, .25), (6, .12)))
    y = np.tanh(y * 1.5) + bp(noise(n), 1500, 4000) * 0.03
    return y * env(n, 0.05, 0.05, 0.85, 0.08) * vel * 0.2

def bell(m, dur=1.2, vel=0.3):
    n = int(dur * SR); t = np.arange(n) / SR
    return osc(nt(m), dur, [(1, 1), (2.76, .4), (5.4, .2), (8.9, .08)]) * np.exp(-t * 3.5) * vel * 0.25

def clap(vel=0.5):
    n = int(0.12 * SR); t = np.arange(n) / SR; e = np.zeros(n)
    for o in (0, 0.008, 0.017): e += (t >= o) * np.exp(-(t - o).clip(0) * 90)
    return bp(noise(n), 900, 3200) * e * vel * 0.5

def shaker(vel=0.3):
    n = int(0.06 * SR); t = np.arange(n) / SR
    return hp(noise(n), 6000) * np.exp(-t * 60) * vel * 0.4

def kick(vel=0.6): return drum_big(vel) * 0.9
def snare(vel=0.4): return drum_small(vel)

def boom_bang():
    """cartoon BANG: a fat noise burst + falling boom + slapback echoes down the empty street"""
    n = int(0.45 * SR); t = np.arange(n) / SR
    y = lp(noise(n), 2500) * np.exp(-t * 12) * 1.2 + np.sin(2 * np.pi * (180 * np.exp(-t * 9) + 45) * t) * np.exp(-t * 6) * 1.1
    y = np.tanh(y * 2.0)
    out = np.zeros(int(2.4 * SR)); out[:n] += y
    for k, (d, g) in enumerate(((0.32, 0.45), (0.66, 0.28), (1.02, 0.16), (1.4, 0.09))):
        e = lp(y, 1600 - 300 * k) * g; i = int(d * SR); out[i:i + n] += e
    return out * 0.8

def ping(m, vel=0.5):       # ricochet-ish metal spark ping (synth)
    n = int(0.5 * SR); t = np.arange(n) / SR
    return osc(nt(m), 0.5, [(1, 1), (2.4, .5), (4.1, .3)], glide=nt(m) * 0.8) * np.exp(-t * 9) * vel * 0.25

MU = ns["Mix"](); FX = ns["Mix"](); AMB = ns["Mix"]()

# ----------------------------------------------------------------------------- musical material (original)
D3, E3, Fs3, G3, A3, B3 = 50, 52, 54, 55, 57, 59
C4, D4, E4, Fs4, G4, A4, B4, C5, D5, E5, Fs5, G5, A5, B5 = 60, 62, 64, 66, 67, 69, 71, 72, 74, 76, 78, 79, 81, 83
THEME = [(E4, .35), (G4, .35), (C5, .5), (B4, .25), (C5, .9)]           # Viko's theme (same contour as part 1)
ZAGO = [(40, .4), (39, .4), (38, .6), (43, .3), (38, .8)]              # Zago: crooked low motif

def theme(t0, vel=0.6, tempo=1.0, shift=0):
    t = t0
    for m, d in THEME:
        MU.add(whistle(m + 12 + shift, d / tempo * 0.95, vel), t, 1.0, 0.1)
        MU.add(banjo(m + shift, d / tempo, vel * 0.8), t, 1.0, -0.2); t += d / tempo
    return t

def zago(t0, vel=0.7, tempo=1.0, whip=True):
    t = t0
    for m, d in ZAGO:
        MU.add(bass(m, d / tempo, vel), t, 1.0, -0.1); MU.add(guitar(m + 12, d / tempo, vel * 0.7), t, 1.0, -0.3); t += d / tempo
    if whip: fs("118068", t - 0.15, 0.45, off=3.35, gain=0.55, pan=-0.2)
    return t

# progressions: (bass root, chord)
HOE = [(D3, [50, 57, 62, 66]), (D3, [50, 57, 62, 66]), (G3 - 12, [43, 50, 55, 59]), (A3 - 12, [45, 52, 57, 61])]   # D D G A
MIN = [(A3 - 12, [45, 52, 57, 60]), (G3 - 12, [43, 50, 55, 59]), (41, [41, 48, 53, 57]), (40, [40, 47, 52, 56])]   # Am G F E

def hoedown(t0, t1, bpm=160, vel=0.45, prog=HOE, fid=True, claps=True, banj=True, mel_seed=0):
    beat = 60 / bpm; t = t0; k = 0; r = np.random.RandomState(mel_seed)
    while t < t1 - 0.05:
        bar = (k // 4) % len(prog); root, ch = prog[bar]
        if k % 2 == 0: MU.add(bass(root if (k // 2) % 2 == 0 else root + 7, beat * 0.9, vel), t, 1.0, -0.1)
        else: strum(ch[1:], t, vel * 0.8, beat * 0.8)
        MU.add(kick(vel * 0.6) if k % 2 == 0 else snare(vel * 0.7), t, 0.8, 0.0)
        MU.add(snare(vel * 0.25), t + beat / 2, 0.8, 0.05)                            # train beat
        MU.add(shaker(vel * 0.6), t + beat / 2, 1.0, 0.3)
        if claps and k % 2 == 1: MU.add(clap(vel * 0.8), t, 1.0, -0.15)
        if banj:
            for j in range(2):
                MU.add(banjo(ch[(k * 2 + j) % len(ch)] + 12, beat * 0.6, vel * 0.55), t + j * beat / 2, 1.0, -0.35)
        if fid and k % 2 == 0:
            m = ch[r.randint(1, 4)] + 24 - (12 if r.rand() < 0.3 else 0)
            MU.add(fiddle(m, beat * 1.9, vel * 0.7, slide_from=m - 2 if r.rand() < 0.3 else None), t, 1.0, 0.3)
        k += 1; t += beat

def tension(t0, t1, bpm=140, vel=0.4, harm=True, heart=True):
    beat = 60 / bpm; t = t0; k = 0
    while t < t1 - 0.05:
        root, ch = MIN[(k // 8) % 2]
        MU.add(bass([root, root + 7, root + 12, root + 7][k % 4], beat * 0.9, vel), t, 1.0, -0.1)
        MU.add(guitar(ch[1 + k % 3] + 12, beat * 0.7, vel * 0.6), t + beat / 2, 1.0, 0.3)
        if heart and k % 4 == 0: MU.add(kick(vel * 0.7), t, 1.0); MU.add(kick(vel * 0.45), t + 0.22, 1.0)
        if harm and k % 8 == 0: MU.add(harmonica(ch[2] + 12, beat * 6, vel * 0.7, bend=-0.03), t + 0.05, 1.0, 0.2)
        k += 1; t += beat

def dreamy(t0, t1, vel=0.35):
    t = t0; k = 0; arp = [A4, C5, E5, A5, E5, C5]
    while t < t1 - 0.05:
        MU.add(guitar(arp[k % 6], 0.9, vel), t, 1.0, -0.3 + (k % 6) * 0.1)
        if k % 6 == 0: MU.add(bell(arp[(k // 6) % 4 + 1] + 12, 2.0, vel * 0.9), t, 1.0, 0.3); MU.add(fiddle(E5 + 12, 1.6, vel * 0.35, vib=0.012), t, 1.0, 0.4)
        k += 1; t += 0.21

def stop_hit(t, vel=0.8):        # sudden gag stop: everything chokes on one hit
    MU.add(kick(vel), t); MU.add(snare(vel * 0.8), t); MU.add(clap(vel * 0.6), t)
    MU.add(bass(38, 0.3, vel), t)

# ----------------------------------------------------------------------------- Freesound
def load(fid):
    p = f"{fdir}/fs{fid}.mp3"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
_c = {}
def fs(fid, t0, length=None, off=0.0, gain=0.5, pan=0.0, fade=0.05, rate=1.0, mix=None):
    x = _c.setdefault(fid, load(fid))
    seg = x[int(off * SR):] if length is None else x[int(off * SR):int((off + length) * SR)]
    if rate != 1.0: seg = signal.resample(seg, int(len(seg) / rate))
    seg = seg.copy(); nf = min(len(seg) // 2, int(fade * SR))
    if nf: seg[:nf] *= np.linspace(0, 1, nf); seg[-nf:] *= np.linspace(1, 0, nf)
    (mix or FX).add(seg, t0, gain, pan)

# ======================================================================= SCORE (per shot)
# 0. HOOK (s01-s04): heartbeat, low bass, tremolo fiddle, harmonica bend; spurs; the clock ticking
for k in range(int((E0("s04") - S0("s01")) / 0.8)):
    MU.add(kick(0.55), S0("s01") + k * 0.8); MU.add(kick(0.35), S0("s01") + k * 0.8 + 0.22)
MU.add(bass(33, E0("s04") - S0("s01"), 0.4), S0("s01"))
MU.add(fiddle(A4 + 12, E0("s03") - S0("s01"), 0.25, vib=0.02), S0("s01"), 1.0, 0.3)
MU.add(harmonica(E4, 1.6, 0.45, bend=-0.06), S0("s02") + 0.1, 1.0, -0.2)
fs("480613", S0("s01") + 0.2, 1.4, off=5, gain=0.55)                          # spur
fs("813355", S0("s01"), E0("s04") - S0("s01"), off=10, gain=0.35, mix=AMB, fade=0.2)   # pocket watch
fs("181252", S0("s04"), D0("s04"), off=30, gain=0.4, mix=AMB, fade=0.3)
fs("666249", S0("s04") + 0.2, D0("s04"), off=20, gain=0.35, mix=AMB)
# card: Viko's theme hit
theme(S0("card") + 0.05, 0.55, tempo=1.6)
MU.add(cymbal(0.4, 0.8), S0("card") + 0.05)
# 1. desert race (s05-s12): fast hoedown 160, Zago motif + whip, gag stop on the fall
fs("181252", S0("s05"), E0("s12") - S0("s05"), off=50, gain=0.25, mix=AMB, fade=0.4)
hoedown(S0("s05"), S0("s12") + 0.9, 160, 0.45)
zago(S0("s07") + 0.2, 0.6, tempo=1.6)
zago(S0("s08") + 0.1, 0.7, tempo=1.8)
for n in ("s05", "s06"):
    for k in range(int(D0(n) / 0.22)): fs("802579", S0(n) + k * 0.22, 0.2, gain=0.25, rate=1.3)
for n in ("s07", "s08", "s10", "s11"): fs("393857", S0(n), D0(n), off=1.0, gain=0.45, pan=0.2)    # cartoon hooves
fs("666249", S0("s07") + 1.5, 2.0, off=30, gain=0.5)                           # dust on Viko
fs("877978", S0("s09") + 0.2, gain=0.4)
fs("877978", S0("s12") + 0.1, gain=0.5)
stop_hit(S0("s12") + 0.95); fs("811115", S0("s12") + 0.95, 0.6, gain=0.5); fs("403002", S0("s12") + 0.3, 0.9, gain=0.35)
# 2. vultures (s13-s21): sparse comic pizzicato bass + harmonica + banjo plinks; alarm hit; fiddle run on the escape
fs("181252", S0("s13"), E0("s21") - S0("s13"), off=70, gain=0.3, mix=AMB, fade=0.4)
t = S0("s13") + 0.3
while t < S0("s19"):
    MU.add(bass([A3 - 24, E3 - 12, A3 - 24, 44][int((t - S0("s13")) / 0.43) % 4], 0.3, 0.45), t, 1.0, -0.1)
    t += 0.86
for k in range(int((S0("s19") - S0("s14")) / 1.72)):
    MU.add(banjo([A4, C5, E5, D5][k % 4], 0.4, 0.35), S0("s14") + 0.4 + k * 1.72, 1.0, -0.3)
    MU.add(banjo([A4, C5, E5, D5][k % 4] - 5, 0.4, 0.3), S0("s14") + 0.83 + k * 1.72, 1.0, -0.3)
MU.add(harmonica(A4, 2.4, 0.4, bend=-0.05), S0("s14") + 0.2, 1.0, 0.2)
for n in ("s14",):
    for k in range(4): fs("572216", S0(n) + 0.3 + k * 0.7, 0.7, off=0.2 + k * 0.7, gain=0.35, pan=-0.3 + k * 0.2)   # wings overhead
fs("572216", S0("s15") + 0.1, 1.6, off=4.0, gain=0.45)                         # landing
fs("855095", S0("s15") + 0.05, gain=0.25, pan=0.3)
for k, m in enumerate((A4, C5, E5)): MU.add(bell(m + 12, 0.8, 0.3), S0("s15") + 0.9 + k * 0.1)   # name card
fs("163383", S0("s16"), 1.0, gain=0.25)                                       # Viko holding his breath
fs("179312", S0("s17") + 0.3, 0.6, gain=0.35, rate=1.6)                         # sniff
stop_hit(S0("s18") + 0.05, 0.6); fs("510496", S0("s18") + 0.05, 0.6, gain=0.4)
MU.add(cymbal(0.7, 1.2), S0("s19")); MU.add(kick(0.9), S0("s19"))
MU.add(fiddle(A5, 0.8, 0.45, slide_from=A4), S0("s19") + 0.05, 1.0, 0.3)
fs("855096", S0("s19") + 0.1, gain=0.4, pan=-0.3); fs("855095", S0("s19") + 0.2, gain=0.4, pan=0.3)
fs("572216", S0("s19") + 0.1, D0("s19"), off=7.0, gain=0.55)
fs("572216", S0("s20"), D0("s20"), off=9.0, gain=0.45)
for k in range(12): MU.add(fiddle([A4, B4, C5, D5, E5, Fs5, G5, A5, G5, E5, C5, A4][k] + 12, 0.14, 0.4), S0("s20") + 0.2 + k * 0.13, 1.0, 0.3)
MU.add(harmonica(E4, 1.4, 0.4, bend=0.04), S0("s21") + 0.3, 1.0, 0.0)           # sigh of relief
# 3. the old cactus (s22-s28): minor hoedown 150, spikes = clap rolls, Zago's arrival = hit + whinny
fs("181252", S0("s22"), E0("s28") - S0("s22"), off=90, gain=0.3, mix=AMB, fade=0.4)
hoedown(S0("s22"), S0("s25"), 150, 0.38, prog=MIN, fid=False, claps=False, mel_seed=3)
MU.add(bell(D5, 1.0, 0.3), S0("s23") + 0.6); MU.add(bell(65, 1.0, 0.25), S0("s23") + 0.7)   # name card
for k in range(3): MU.add(banjo([E5, D5, C5][k], 0.3, 0.4), S0("s24") + k * 0.18)
for k in range(int(D0("s25") / 0.06)): MU.add(clap(0.25 + 0.02 * (k % 5)), S0("s25") + k * 0.06, 1.0, -0.5 + (k % 11) * 0.1)
fs("877978", S0("s25") + 0.05, gain=0.55); fs("877978", S0("s25") + 0.35, gain=0.4, rate=1.3)
for k in range(5): fs("392975", S0("s25") + 0.2 + k * 0.17, gain=0.25, pan=-0.4 + k * 0.2, rate=1.4)
fs("393857", S0("s26"), 1.4, off=1.0, gain=0.5)
stop_hit(S0("s26") + D0("s26") * 0.36, 0.9)
fs("149024", S0("s26") + D0("s26") * 0.36, 1.8, off=2.2, gain=0.55, pan=-0.2)   # whinny
fs("393857", S0("s26") + D0("s26") * 0.62, D0("s26") * 0.38, off=3.0, gain=0.5)
hoedown(S0("s26") + D0("s26") * 0.62, E0("s26"), 170, 0.4, fid=True, mel_seed=4)
tension(S0("s27"), S0("s28"), 140, 0.32, harm=True, heart=False)
fs("181252", S0("s28"), D0("s28"), off=110, gain=0.6)                          # gust takes the paper
hoedown(S0("s28"), E0("s28"), 160, 0.4, mel_seed=5)
# 4. the mirage (s29-s36): dreamy bells/guitar; charge = fast hoedown 170; pop = bell glissando
dreamy(S0("s29"), S0("s33"))
for k, m in enumerate((A5, E5 + 12, A5 + 12)): MU.add(bell(m, 1.2, 0.35), S0("s30") + 0.5 + k * 0.12)
hoedown(S0("s30") + 0.2, S0("s32"), 150, 0.3, fid=False, claps=False, mel_seed=6)
stop_hit(S0("s32") + 0.05, 0.7)
MU.add(fiddle(E5, 0.7, 0.4, slide_from=E5 - 7), S0("s32") + 0.9, 1.0, 0.3)
MU.add(cymbal(0.6, 1.0), S0("s33")); MU.add(bass(33, 1.2, 0.7), S0("s33"))
hoedown(S0("s33") + 0.8, S0("s35") + 0.45, 170, 0.5, mel_seed=7)
for k in range(int((S0("s35") - S0("s34")) / 0.2)): fs("802579", S0("s34") + k * 0.2, 0.15, gain=0.3, rate=1.4)
fs("811115", S0("s35") + 0.4, 0.5, gain=0.4)                                   # brake
fs("882266", S0("s35") + 0.55, gain=0.6); fs("458398", S0("s35") + 0.6, gain=0.5)    # the city pops
for k in range(10): MU.add(bell(A5 + 12 - k * 2, 0.6, 0.3), S0("s35") + 0.6 + k * 0.04, 1.0, -0.4 + k * 0.08)
MU.add(harmonica(D4, 1.2, 0.35), S0("s36") + 0.2); MU.add(harmonica(61, 1.4, 0.3, bend=-0.04), S0("s36") + 1.4)
fs("163383", S0("s36"), D0("s36"), gain=0.3)                                   # panting
# 5. dead town at noon (s37-s47): tension, ticking; DONG; designed silence; BANG; whistle-out; glint
fs("666249", S0("s37"), E0("s40") - S0("s37"), off=10, gain=0.45, mix=AMB, fade=0.4)
fs("813355", S0("s37"), S0("s41") - S0("s37"), off=20, gain=0.4, mix=AMB, fade=0.2)
tension(S0("s37"), S0("s41"), 140, 0.4)
fs("480613", S0("s38"), D0("s38"), off=12, gain=0.5, pan=0.3)                  # Zago's spurs
fs("543235", S0("s39") + 0.3, 0.8, off=0.6, gain=0.5)                          # gun handling
for k in range(6): MU.add(ping(A5 + 12, 0.15), S0("s39") + 0.5 + k * 0.18, 1.0, 0.3)   # spin
fs("554655", S0("s41") + 0.02, 1.4, off=0.35, gain=0.9, fade=0.02)            # DONG (noon bell)
MU.add(bell(33, 1.4, 0.6), S0("s41") + 0.02)
SILENCE = [(S0("s41") + 1.0, S0("s43"))]                                       # everything drops out: silence before the bang
fs("151068", S0("s42") + 0.7, gain=0.6)                                        # the only sound: hammer click
FX_BANG = boom_bang(); FX.add(FX_BANG, S0("s43"), 1.0, 0.0)
fs("118068", S0("s43") + 0.15, 0.4, off=3.35, gain=0.2)                        # crack layer
fs("517633", S0("s43") + 0.35, 1.2, off=1.5, gain=0.45)                        # air whistling out of the hat
MU.add(harmonica(E4, 1.2, 0.35, bend=-0.08), S0("s44") + 0.2)
MU.add(cymbal(0.4, 1.0), S0("s44") + D0("s44") - 0.6)
fs("581594", S0("s45") + 0.25, gain=0.7)                                       # steel out of the sheath
fs("811115", S0("s45") + 0.9, 0.5, gain=0.4)                                   # wooden sheath falls
MU.add(bell(E5 + 12, 1.4, 0.45), S0("s45") + 0.8); fs("880771", S0("s45") + 0.8, gain=0.4)   # glint
MU.add(fiddle(C5, D0("s46"), 0.3, vib=0.015), S0("s46"), 1.0, 0.3)
MU.add(banjo(E4, 0.3, 0.5), S0("s47") + 0.4); fs("510496", S0("s47") + 0.4, 0.5, gain=0.3)
# 6. duel + fight (s48-s53): drums + fiddle 160; six shots = bang + clang sparks; click click; cut; brawl
hoedown(S0("s48"), S0("s50"), 160, 0.35, fid=True, claps=True, banj=False, mel_seed=8)
shots = [R.LS["W29"] + 0.1 + i * R.VD["W29"] / 6 for i in range(6)]
for k, s_ in enumerate(shots):
    FX.add(boom_bang()[:int(0.5 * SR)] * 0.45, s_, 1.0, 0.2)
    fs("842171", s_ + 0.05, gain=0.55, pan=-0.2, rate=0.9 + 0.05 * k); fs("392975", s_ + 0.08, gain=0.3, pan=-0.3)
fs("151068", S0("s50") + 0.15, gain=0.7); fs("151068", S0("s50") + 0.6, gain=0.7)
MU.add(harmonica(C4 + 3, 1.0, 0.3, bend=-0.05), S0("s50") + 1.0)
fs("877978", S0("s51") + 0.1, gain=0.6); fs("842171", S0("s51") + 0.6, gain=0.7); fs("581594", S0("s51") + 0.55, 0.5, off=0.2, gain=0.4)
for k in range(3): fs("811115", S0("s51") + 0.9 + k * 0.18, 0.3, gain=0.3, rate=1.5)
fs("438640", S0("s52"), D0("s52"), off=0.2, gain=0.45)                         # steam from under the hat
for k in range(int(D0("s52") / 0.33)): MU.add(bass(38 + (k % 2), 0.25, 0.4), S0("s52") + k * 0.33)
hoedown(S0("s53"), E0("s55"), 170, 0.5, mel_seed=9)
for k in range(int(D0("s53") / 0.15)): fs("811115", S0("s53") + k * 0.15, 0.2, gain=0.25, rate=1.2 + (k % 3) * 0.2, pan=-0.3 + (k % 5) * 0.15)
fs("666249", S0("s53"), D0("s53"), off=30, gain=0.5)
fs("877978", S0("s54") + 0.1, gain=0.5)
# 7. cliff (s54-s61): chase to the edge, dead stop, dreamy sea, drum roll, the jump on the theme
for n in ("s55", "s56"): fs("393857", S0(n), D0(n), off=1.0, gain=0.5)
fs("347036", S0("s55") + 0.2, 1.5, off=0.8, gain=0.4)
hoedown(S0("s56"), S0("s57") + 0.6, 170, 0.5, mel_seed=10)
stop_hit(S0("s57") + 0.65, 1.0); fs("149024", S0("s57") + 0.6, 1.2, off=2.2, gain=0.45)
fs("877978", S0("s57") + 0.8, gain=0.5)
fs("181252", S0("s58"), E0("s61") - S0("s58"), off=20, gain=0.35, mix=AMB, fade=0.4)
dreamy(S0("s58"), S0("s59") + 1.0, 0.3)
for k in range(int(D0("s59") / 0.07)): MU.add(snare(0.08 + 0.4 * k * 0.07 / D0("s59")), S0("s59") + k * 0.07, 1.0)
for k in range(int(D0("s60") / 0.06)): MU.add(snare(0.3 + 0.3 * k * 0.06 / D0("s60")), S0("s60") + k * 0.06, 1.0)
MU.add(cymbal(1.0, 1.6), S0("s61")); MU.add(kick(1.0), S0("s61"))
t_ = theme(S0("s61") + 0.05, 0.75, tempo=1.3)
hoedown(S0("s61"), T, 170, 0.45, mel_seed=11)
fs("877978", S0("s61") + 0.05, gain=0.5)
# v2-only shots: hooves under the profile gallop, the horse crossing behind the spike volley, the first fall
for n in ("v2s09", "v2s14"): fs("393857", S0(n), D0(n), off=1.0, gain=0.45, pan=0.2)
fs("393857", S0("v2s34") + 0.7, D0("v2s34") - 0.7, off=1.0, gain=0.35, pan=-0.2)
fs("877978", S0("v2s21") + 0.05, gain=0.3, rate=1.5)
PAN = {"W11": 0.0}

# ======================================================================= SPEECH + MIX
VO = ns["Mix"](); active = np.zeros(N)
def vload(p):
    sr, x = wavfile.read(p); x = x.astype(np.float64) / 32768
    return signal.resample_poly(x, SR, sr)
for vid in R.LS:
    p = f"{vdir}/{vid}.wav"
    if not os.path.exists(p): print("missing voice", vid); continue
    v = vload(p); loud = v[np.abs(v) > 0.02]; loud = loud if len(loud) > 100 else v
    v = v / (np.sqrt(np.mean(loud ** 2)) + 1e-9) * 0.16
    t0 = R.LS[vid]; VO.add(v, t0, 1.0, PAN.get(vid, 0.0))
    active[int((t0 - 0.1) * SR):int((t0 + len(v) / SR + 0.3) * SR)] = 1
k = np.ones(int(0.12 * SR)) / int(0.12 * SR)
act = np.clip(np.convolve(active, k, mode="same"), 0, 1)
gm = 1 - act * (1 - 10 ** (-10 / 20)); ga = 1 - act * (1 - 10 ** (-6 / 20)); gf = 1 - act * (1 - 10 ** (-4 / 20))
sil = np.ones(N)
for a, b in SILENCE: sil[int(a * SR):int(b * SR)] = 0
sil = np.convolve(sil, np.ones(1500) / 1500, mode="same")
keep = np.zeros(N)                           # sounds that must survive the silence (click) and the bang itself
for a, b in [(S0("s42") + 0.6, S0("s42") + 1.0), (S0("s43"), S0("s43") + 2.5)]: keep[int(a * SR):int(b * SR)] = 1
fxg = np.maximum(sil, keep)
MUS = 1.8          # music bed level (≈10 dB under speech while someone talks, ducked 10 dB)
L = VO.L + MU.L * MUS * gm * sil + FX.L * 0.8 * gf * fxg + AMB.L * ga * sil
Rr = VO.R + MU.R * MUS * gm * sil + FX.R * 0.8 * gf * fxg + AMB.R * ga * sil
# report: music level under speech (target >= 8 dB below speech)
m_ = act > 0.99
vr = np.sqrt(np.mean(((VO.L + VO.R) / 2)[m_] ** 2)); mr = np.sqrt(np.mean((((MU.L + MU.R) / 2) * MUS * gm * sil)[m_] ** 2))
print(f"speech vs music under speech: {20 * np.log10(vr / (mr + 1e-12)):.1f} dB")
outa = np.stack([L, Rr], 1)
outa = np.tanh(outa * 1.2) / np.tanh(1.2)
outa = outa / np.abs(outa).max() * 0.89
fl = np.ones(N); fl[-int(0.4 * SR):] = np.linspace(1, 0, int(0.4 * SR)); outa *= fl[:, None]
wavfile.write(out_p, SR, (outa * 32767).astype(np.int16))
print("audio ok", T)
