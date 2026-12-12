#!/usr/bin/env python3
"""Episode 1 v3, reel 1 soundtrack: original synthesised score (circus/brass-band, per-character instruments),
Freesound CC0 ambience + foley, Gemini-TTS speech and vocal reactions, ducked mix at -14 LUFS (done at mux).
Usage: python3 tools/audio01v3.py voice_dir freesound_dir out.wav
"""
import sys, os, math, subprocess
import numpy as np
from scipy import signal
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__))
vdir, fdir, out_p = sys.argv[1:4]

# reuse the synth instruments of audio01.py (everything before its score section)
src = open(os.path.join(HERE, "audio01.py")).read().split("# ----------------------------------------------------------------------------- score")[0]
ns = {"__name__": "synth"}
exec(src, ns)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "rig2"))
import reel01v3 as R
SR = 44100
T = R.TOTAL; N = int(T * SR)
ns["T"], ns["N"] = T, N
trumpet, tuba, accordion, clarinet, kilo, whistle = ns["trumpet"], ns["tuba"], ns["accordion"], ns["clarinet"], ns["kilo"], ns["whistle"]
noise, bp, lp, hp, drum_small, drum_big, cymbal, wood, slide, osc, env = (ns[k] for k in
    ("noise", "bp", "lp", "hp", "drum_small", "drum_big", "cymbal", "wood", "slide", "osc", "env"))
nt = ns["nt"]
S0 = lambda n: float(R.START[n - 1])      # start of shot n

def cello(m, dur, vel=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    y = osc(nt(m), dur, [(h, 1.0 / h ** 1.1) for h in range(1, 12)], vib=0.006, vib_hz=5.0)
    y = lp(y, 2200) * env(n, 0.12, 0.1, 0.85, 0.25)
    return y * vel * 0.32

def harp(m, dur=1.2, vel=0.4):
    n = int(dur * SR); t = np.arange(n) / SR
    y = osc(nt(m), dur, [(1, 1), (2, .4), (3, .15)]) * np.exp(-t * 3.5)
    return y * vel * 0.3

def flute(m, dur, vel=0.4):
    n = int(dur * SR)
    y = osc(nt(m), dur, [(1, 1), (2, .2), (3, .05)], vib=0.005) * env(n, 0.06, 0.05, 0.9, 0.1)
    y += bp(noise(n), 1500, 5000) * 0.02 * env(n, 0.06, 0.05, 0.9, 0.1)
    return y * vel * 0.35

def piano(m, dur=0.8, vel=0.3, detune=0.012):   # out-of-tune saloon piano (two detuned strings)
    n = int(dur * SR); t = np.arange(n) / SR
    y = sum(osc(nt(m) * (1 + d), dur, [(1, 1), (2, .5), (3, .25), (4, .12)]) for d in (0, detune))
    return y * np.exp(-t * 4) * vel * 0.18

def bell(m, dur=0.8, vel=0.3):
    n = int(dur * SR); t = np.arange(n) / SR
    return osc(nt(m), dur, [(1, 1), (2.76, .4), (5.4, .2)]) * np.exp(-t * 5) * vel * 0.25

MU = ns["Mix"](); FX = ns["Mix"]()
C3, E3, G3, A3, B3 = 48, 52, 55, 57, 59
C4, D4, E4, F4, G4, A4, B4, C5, D5, E5, F5, G5, A5 = 60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81
THEME = [(E4, .35), (G4, .35), (C5, .5), (B4, .25), (C5, .9)]          # Viko's 5-note theme (original)
ZAGO = [(36, .6), (35, .6), (34, .9), (39, .4), (34, 1.2)]           # Zago: crooked, slow tuba (original)

def theme(t0, inst=trumpet, vel=0.6, shift=0, tempo=1.0, mix=MU):
    t = t0
    for m, d in THEME:
        mix.add(inst(m + shift, d / tempo * 0.95, vel), t, 1.0, 0.0); t += d / tempo
    return t

def zago(t0, vel=0.7, shift=0, tempo=1.0):
    t = t0
    for m, d in ZAGO:
        MU.add(tuba(m + shift, d / tempo * 0.9, vel), t, 1.0, -0.1); t += d / tempo
    return t

def march(t0, t1, tempo=1.0, vel=0.4, lead=None):
    beat = 0.5 / tempo; t = t0; k = 0
    bass = [36, 43, 41, 43]; chords = [[60, 64, 67], [59, 62, 67], [60, 65, 69], [59, 62, 67]]
    mel = [C5, E5, G5, E5, D5, B4, C5, G4]
    while t < t1:
        bar = (k // 4) % 4
        if k % 2 == 0: MU.add(tuba(bass[bar], beat * 0.9, vel), t, 1.0, -0.2)
        else:
            MU.add(accordion(chords[bar], beat * 0.8, vel), t, 1.0, 0.25); MU.add(drum_small(vel * 0.8), t, 0.7, 0.1)
        if lead: MU.add(lead(mel[k % 8], beat * 0.9, vel * 0.8), t, 1.0, 0.0)
        k += 1; t += beat

def waltz(t0, t1, vel=0.45):   # grandpa's slow 3/4 cello
    beat = 0.6; t = t0; k = 0; bass = [C3, G3, A3, E3]
    while t < t1:
        b = bass[(k // 3) % 4]
        MU.add(cello(b if k % 3 == 0 else b + 12, beat * (0.95 if k % 3 == 0 else 0.6), vel * (1 if k % 3 == 0 else 0.6)), t, 1.0, -0.2)
        k += 1; t += beat

# ======================================================================= SCORE
# A. legend (shots 1-10)
MU.add(drum_big(0.9), 0.0); MU.add(cymbal(0.6, 1.2), 0.0)
for k, m in enumerate([C3, G3, A3, E3]):
    MU.add(cello(m, 1.9, 0.5), 2.0 + k * 1.0, 1.0, -0.2); MU.add(tuba(m - 12, 1.8, 0.35), 2.0 + k * 1.0, 1.0, 0.2)
for k in range(14):                                                   # harp glissando up (shot 4)
    MU.add(harp([C4, D4, E4, G4, A4, C5, D5, E5, G5, A5, C5 + 12, D5 + 12, E5 + 12, G5 + 12][k], 1.0, 0.5), S0(4) + 0.2 + k * 0.12, 1.0, -0.5 + k / 14)
MU.add(cello(C3, 3.0, 0.5), S0(5)); MU.add(tuba(36, 3.0, 0.3), S0(5))
MU.add(drum_big(1.0), S0(6) + 0.35); MU.add(cymbal(0.9, 1.0), S0(6) + 0.35)
for k in range(20):                                                   # drums + fast flute (shot 7)
    MU.add(drum_small(0.5), S0(7) + k * 0.25, 1.0, 0.1)
    MU.add(flute([E5, G5, A5, G5, E5, D5, C5, D5][k % 8], 0.22, 0.45), S0(7) + k * 0.25, 1.0, 0.2)
MU.add(flute(G5, 1.2, 0.4), S0(8) + 0.2); MU.add(flute(E5, 1.4, 0.35), S0(8) + 1.4)
MU.add(trumpet(E4, 1.2, 0.45), S0(9) + 1.6)
MU.add(cymbal(0.7, 0.8), S0(10))
# B. grandpa & childhood (11-27)
march(S0(11), S0(12), 0.8, 0.18, lead=clarinet)
waltz(S0(12), S0(16))
MU.add(cello(G3, 1.6, 0.4), S0(15) + 1.2)
for k in range(10): MU.add(kilo([C5, D5, E5, G5, A5, C5 + 12, D5 + 12, E5 + 12, G5 + 12, A5 + 12][k], 0.35, 0.4), S0(16) + k * 0.28, 1.0, -0.4 + k * 0.08)
MU.add(flute(G5, 2.4, 0.35), S0(17) + 0.6)
MU.add(slide(0.9, 600, 250, 0.35), S0(19) + 1.3); MU.add(clarinet(E5, 0.3, 0.4), S0(19) + 0.2); MU.add(clarinet(D5, 0.3, 0.4), S0(19) + 0.5)
MU.add(cello(A3 - 12, 2.6, 0.5), S0(21) + 1.6)
for k, m in enumerate([C5, E5, G5, C5 + 12, E5, G5]): MU.add(harp(m, 1.5, 0.35), S0(22) + 1.4 + k * 0.4, 1.0, -0.3 + k * 0.1)
theme(S0(23) + 0.6, trumpet, 0.4, tempo=0.6)
for k in range(12): MU.add(clarinet([G4, C5, G4, D5, G4, E5][k % 6], 0.12, 0.45), S0(25) + k * 0.33, 1.0, 0.1)
for k in range(10):
    MU.add(whistle([C5 + 12, A5][k % 2], 0.18, 0.35), S0(26) + 0.2 + k * 0.32, 1.0, 0.4); MU.add(bell(E5 + 12, 0.5, 0.4), S0(26) + 0.36 + k * 0.32, 1.0, 0.5)
MU.add(cymbal(0.5, 0.6), S0(27))
# C. Viko today (28-40)
theme(S0(28) + 0.4, trumpet, 0.6)
MU.add(trumpet(G5, 0.9, 0.55), S0(28) + 2.6)
MU.add(accordion([60, 64, 67], 0.7, 0.5), S0(30) + 0.2, 1.0, -0.4); MU.add(accordion([59, 62, 67], 0.9, 0.5), S0(30) + 1.0, 1.0, -0.4)
MU.add(accordion([57, 60, 64], 2.6, 0.25), S0(31) + 0.1, 1.0, -0.4)
for k in range(16):
    MU.add(clarinet([E5, D5, E5, C5][k % 4], 0.14, 0.4), S0(32) + k * 0.36, 1.0, 0.3)
    MU.add(whistle([C5 + 12, G5][k % 2], 0.12, 0.3), S0(32) + 0.18 + k * 0.36, 1.0, -0.3)
    if k % 2 == 0: MU.add(bell(A5, 0.4, 0.35), S0(32) + k * 0.36, 1.0, -0.5)
for k in range(10): MU.add(piano([C4, E4, G4, B3, A3, C4, E4, D4, G3, B3][k], 0.6, 0.35), S0(33) + 0.1 + k * 0.3, 1.0, 0.4)
for k in range(10): MU.add(piano([C4, E4, G4, B3, A3, C4, E4, D4, G3, B3][k], 0.6, 0.15), S0(34) + 0.1 + k * 0.5, 1.0, 0.4)
MU.add(trumpet(E4, 2.5, 0.2), S0(34) + 0.5); MU.add(trumpet(G4, 2.0, 0.2), S0(34) + 3.0)
for k, m in enumerate([C5, E5, G5, B4, D5, G5, C5 + 12]): MU.add(harp(m, 1.6, 0.4), S0(36) + 0.8 + k * 0.55, 1.0, -0.3 + k * 0.1)
MU.add(tuba(34, 2.6, 0.7), S0(38) + 0.1); MU.add(tuba(33, 2.6, 0.7), S0(39) + 0.1)
MU.add(drum_big(0.9), S0(40))
# D. Zago's theft and the jump (41-54)
zago(S0(41) + 0.1)
for k in range(6): MU.add(drum_small(0.6), S0(42) + k * 0.45, 1.0, 0.2)
MU.add(tuba(34, 2.8, 0.5), S0(43)); MU.add(tuba(34, 1.8, 0.5), S0(44))
MU.add(cymbal(0.9, 1.0), S0(45) + 0.2); MU.add(drum_big(0.8), S0(45) + 0.2)
for k in range(8): MU.add(clarinet([G5, F5, E5, D5, C5, B4, A4, G4][k], 0.25, 0.4), S0(46) + 0.4 + k * 0.5, 1.0, 0.0)
zago(S0(47) + 0.2, 0.8, shift=1, tempo=1.6); MU.add(drum_big(0.7), S0(47) + 0.2)
MU.add(slide(1.4, 500, 900, 0.3), S0(48) + 0.8)
march(S0(49), S0(51), 1.7, 0.42, lead=trumpet)
for k in range(30): MU.add(drum_small(0.25 + k * 0.02), S0(52) + 0.3 + k * 0.08, 1.0, 0.0)  # drum roll
t = theme(S0(53), trumpet, 0.75, tempo=1.2); MU.add(cymbal(0.9, 1.5), S0(53))
for k, m in enumerate([C4, E4, G4]): MU.add(tuba(m - 24, 0.4, 0.5), S0(53) + k * 0.4)
# final fanfare after the follow line
fan = R.vo_time("L1-10") + R.VDUR.get("L1-10", 3.3) + 0.15
for m, d in ((E4, .25), (G4, .25), (C5, .3), (E5, 1.4)):
    MU.add(trumpet(m, d, 0.7), fan, 1.0, 0.0); fan += d
MU.add(cymbal(0.6, 1.2), fan - 1.4)
MU.add(trumpet(G4, 2.5, 0.25), S0(54) + 0.2)

# ======================================================================= FREESOUND foley / ambience
def load(fid):
    p = f"{fdir}/fs{fid}.mp3"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
_c = {}
def fs(fid, t0, length=None, off=0.0, gain=0.5, pan=0.0, fade=0.05, rate=1.0, mix=FX):
    x = _c.setdefault(fid, load(fid))
    seg = x[int(off * SR):] if length is None else x[int(off * SR):int((off + length) * SR)]
    if rate != 1.0: seg = signal.resample(seg, int(len(seg) / rate))
    seg = seg.copy(); nf = min(len(seg) // 2, int(fade * SR))
    if nf: seg[:nf] *= np.linspace(0, 1, nf); seg[-nf:] *= np.linspace(1, 0, nf)
    mix.add(seg, t0, gain, pan)

AMB = ns["Mix"]()
# beds
fs("826093", 2.0, 4.0, gain=0.35, mix=AMB, fade=0.5); fs("181252", 18.0, 12.0, off=10, gain=0.25, mix=AMB, fade=0.5)   # night
fs("181252", S0(11), 4.0, off=30, gain=0.35, mix=AMB, fade=0.4); fs("813355", S0(11), 4.0, gain=0.12, pan=0.5, mix=AMB)  # town morning
fs("642010", S0(11) + 0.3, 3.5, gain=0.25, pan=-0.3)                               # fly
fs("813355", S0(12), S0(16) - S0(12), off=10, gain=0.22, pan=0.4, mix=AMB, fade=0.3)  # room clock
fs("181252", S0(17), S0(28) - S0(17), off=50, gain=0.28, mix=AMB, fade=0.5)         # line / town
fs("181252", S0(28), S0(33) - S0(28), off=70, gain=0.3, mix=AMB, fade=0.4)
fs("661686", S0(33), S0(38) - S0(33), gain=0.45, mix=AMB, fade=0.4)                 # saloon murmur, stops dead at 38
fs("181252", S0(48), S0(51) - S0(48), off=90, gain=0.35, mix=AMB, fade=0.3)
fs("181252", S0(52), T - S0(52), off=100, gain=0.4, mix=AMB, fade=0.3)
# foley per shot
fs("513938", S0(3) + 0.2, 2.7, off=3, gain=0.6)                                     # pencil
for k in range(4): fs("741368", S0(4) + 0.05 + k * 0.8, gain=0.7, pan=-0.4 + k * 0.25)  # pop pop pop
fs("657832", S0(5), 2.5, off=1, gain=0.4)                                           # paper rustle
fs("710163", S0(6) + 0.3, gain=0.9)                                                 # riiip
fs("877978", S0(7) + 0.1, gain=0.5); fs("880771", S0(7) + 0.5, gain=0.35)          # whoosh, tiny bells
fs("403002", S0(8) + 0.2, gain=0.3, rate=0.8)                                       # soft falling whistle
fs("741368", S0(9) + 1.8, gain=0.4)                                                 # tap on the roof
fs("377552", S0(12) + 0.2, gain=0.4); fs("377552", S0(13) + 0.6, gain=0.3)        # rocking chair creak
fs("657832", S0(13) + 0.4, 1.0, off=6, gain=0.3)                                    # clothes
fs("802579", S0(14) + 0.1, gain=0.4)
fs("154451", S0(16), 3.0, gain=0.55); fs("181252", S0(16), 3.0, off=60, gain=0.3)  # calendar pages + wind
fs("402781", S0(17) + 2.6, 1.4, gain=0.5); fs("402781", S0(18) + 0.6, 1.3, off=3, gain=0.45)  # butterfly
fs("154451", S0(19), 1.0, off=4, gain=0.4); fs("811115", S0(19) + 1.5, 0.8, gain=0.6)          # page, fall thud
fs("154451", S0(21), 1.0, off=6, gain=0.35)
fs("510496", S0(22) + 0.1, 1.2, gain=0.6); fs("657832", S0(22) + 2.0, 1.2, off=12, gain=0.4)   # trunk boing, paper
fs("657832", S0(23) + 1.2, 1.5, off=15, gain=0.35)
fs("334200", S0(24) + 0.5, gain=0.4); fs("741368", S0(24) + 2.1, gain=0.4)
for k in range(8): FX.add(drum_small(0.35), S0(25) + k * 0.5, 1.0)                 # step forward/back
fs("416703", S0(26) + 0.1, 3.2, gain=0.6, pan=0.4)                                 # kids laughing (R1-03)
fs("855096", S0(26) + 1.2, gain=0.6, pan=0.6); fs("855095", S0(26) + 1.7, gain=0.6, pan=0.6)    # crow (R1-04)
fs("666249", S0(29), 4.0, off=20, gain=0.45, mix=AMB)                              # tumbleweed
fs("813355", S0(29), 4.0, off=30, gain=0.18, pan=0.5)
for k in range(6): fs("802579", S0(30) + 0.3 + k * 0.6, gain=0.18, pan=0.3 - k * 0.12)
for k in range(10): fs("741368", S0(32) + 0.2 + k * 0.5, gain=0.18, rate=1.6, pan=0.6)        # scissors snip
for k in range(12): fs("802579", S0(32) + k * 0.4, gain=0.12, pan=-0.5 + (k % 5) * 0.25)
fs("349691", S0(33) + 0.6, 1.5, gain=0.3, pan=0.5)
fs("377552", S0(33) + 2.1, gain=0.3)
fs("657832", S0(35) + 0.4, 1.4, off=8, gain=0.4)
for k in range(20): FX.add(bell(C5 + 12 + (k % 5) * 2, 0.3, 0.25), S0(36) + 0.9 + k * 0.18, 1.0, -0.4 + (k % 9) * 0.1)
fs("880771", S0(37) + 0.3, gain=0.4)
fs("480613", S0(39) + 0.6, 1.2, off=2, gain=0.6)                                    # one heavy spur step
fs("480613", S0(41), 4.0, off=5, gain=0.7)                                         # spurs + heavy steps
fs("873865", S0(42) + 0.3, gain=0.6, pan=-0.3); fs("811115", S0(42) + 0.9, 1.5, off=2, gain=0.5, pan=0.3)
fs("480613", S0(44), 1.5, off=12, gain=0.5)
fs("877978", S0(45) + 0.05, gain=0.7); fs("334200", S0(45) + 0.2, gain=0.6)       # shhrp!
for k in range(36): FX.add(wood(0.08) * 1.0, S0(46) + 0.3 + k * 0.12 + 0.03 * math.sin(k * 7), 1.0, -0.3 + (k % 7) * 0.1)  # ink tiptoe
fs("725251", S0(47) + 0.6, 1.5, off=3, gain=0.6)                                    # crumple
fs("877978", S0(48) + 0.1, gain=0.4); fs("657832", S0(48) + 1.4, 2.4, off=18, gain=0.35)
for k in range(14): fs("802579", S0(49) + k * 0.33, gain=0.25)                    # running
fs("377552", S0(49) + 0.1, gain=0.5)                                                 # spring door
fs("657832", S0(50) + 0.2, 2.4, off=20, gain=0.3)
fs("813355", S0(51) + 1.0, 3.0, off=40, gain=0.35)                                  # 1 s silence, then ticking
fs("877978", S0(52) + 0.5, gain=0.7); fs("877978", S0(52) + 1.0, gain=0.5, rate=0.8)  # jump whoosh
fs("458398", S0(53) + 0.05, gain=0.8); fs("882266", S0(53) + 0.2, gain=0.6); fs("880771", S0(53) + 0.3, gain=0.5)  # colour burst, bells
fs("877978", S0(54) + 0.1, gain=0.4, rate=0.7)

# Zago's wordless sounds (R1-08 breathing/snort, R1-09 angry snort): recorded snorts + breathing, pitched down, no words
fs("163383", S0(41) + 0.6, 3.0, gain=0.6, rate=0.8); fs("179312", S0(41) + 2.6, 1.0, gain=0.6, rate=0.75)
fs("179312", S0(47) + 0.4, 1.2, gain=0.8, rate=0.7); fs("179312", S0(47) + 1.8, 1.0, gain=0.7, rate=0.8)

# ======================================================================= SPEECH + MIX
VO = ns["Mix"](); active = np.zeros(N)
def vload(p):
    sr, x = wavfile.read(p); x = x.astype(np.float64) / 32768
    return signal.resample_poly(x, SR, sr)
for vid in R.VO:
    p = f"{vdir}/{vid}.wav"
    if not os.path.exists(p): print("missing voice", vid); continue
    v = vload(p); loud = v[np.abs(v) > 0.02]; loud = loud if len(loud) > 100 else v
    v = v / (np.sqrt(np.mean(loud ** 2)) + 1e-9) * 0.16
    g = {"R1-05": 0.7, "R1-06": 0.7, "R1-07": 0.6, "R1-01": 0.7, "L1-07": 0.95}.get(vid, 1.0)
    pan = {"R1-05": -0.4, "R1-06": 0.4, "L1-05": -0.3}.get(vid, 0.0)
    t0 = R.vo_time(vid); VO.add(v, t0, g, pan)
    active[int((t0 - 0.1) * SR):int((t0 + len(v) / SR + 0.3) * SR)] = 1

k = np.ones(int(0.12 * SR)) / int(0.12 * SR)
act = np.clip(np.convolve(active, k, mode="same"), 0, 1)
gm = 1 - act * (1 - 10 ** (-10 / 20)); ga = 1 - act * (1 - 10 ** (-5 / 20))
# designed silence: shot 51 first second (everything off), then the ticking (already placed)
sil = np.ones(N); a0 = int(S0(51) * SR); sil[a0:a0 + SR] = 0; sil = np.convolve(sil, np.ones(2000) / 2000, mode="same")
L = VO.L + (MU.L * 0.5 * gm + FX.L * 0.8 + AMB.L * ga) * sil
Rr = VO.R + (MU.R * 0.5 * gm + FX.R * 0.8 + AMB.R * ga) * sil
outa = np.stack([L, Rr], 1)
outa = np.tanh(outa * 1.2) / np.tanh(1.2)
outa = outa / np.abs(outa).max() * 0.89
fl = np.ones(N); fl[-int(0.4 * SR):] = np.linspace(1, 0, int(0.4 * SR)); outa *= fl[:, None]
wavfile.write(out_p, SR, (outa * 32767).astype(np.int16))
print("audio ok", T)
