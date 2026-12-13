#!/usr/bin/env python3
"""Episode 1 part 3 «دریا، شب و چهارراه» soundtrack, timed on the 87 shots of tools/reel03.py.
Original synthesised score, NO brass (no trumpet, no trombone slide):
  sea / ship  = accordion + fiddle + fast percussion (shanty, 6/8 feel)
  storm       = drums + double bass + cut (staccato) fiddle
  island night= solo guitar + soft slow whistle (the only slow part)
  jungle      = banjo + woodblock + whistle + drums
  crossroads  = harmonica + bright guitar
  ending      = no music: soft pencil and eraser only (designed silence)
Designed silence: after the wave kills the fire (only breathing / the match) and on the last shot.
Freesound CC0 foley (output/episode-01/audio-licenses.md), Gemini-TTS speech; music ducked under speech.
Usage: TIMING=... python3 tools/audio03.py voice_dir freesound_dir out.wav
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
import reel03 as R
SR = ns["SR"]
T = R.TOTAL; N = int(T * SR)
ns["T"], ns["N"] = T, N
# instruments shared with part 2 (Karplus-Strong banjo/guitar/bass, bowed fiddle, harmonica, bells, claps, shaker)
s2 = open(os.path.join(HERE, "audio02v2.py")).read()
inst = s2.split("# ----------------------------------------------------------------------------- instruments (no brass)")[1].split("MU = ns[\"Mix\"]()")[0]
ns["rng"] = np.random.RandomState(7); ns["signal"] = signal
exec(inst, ns)
for k in ("whistle", "noise", "bp", "lp", "hp", "drum_small", "drum_big", "cymbal", "wood", "osc", "env", "nt", "accordion",
          "banjo", "guitar", "bass", "fiddle", "harmonica", "bell", "clap", "shaker", "kick", "snare"):
    globals()[k] = ns[k]
MU = ns["Mix"](); FX = ns["Mix"](); AMB = ns["Mix"]()
ns["MU"] = MU
_sh = {n: (t0, d) for n, t0, d in R.SHOTS}
S0 = lambda n: _sh[n][0]; D0 = lambda n: _sh[n][1]; E0 = lambda n: _sh[n][0] + _sh[n][1]

def strum(chord, t0, vel=0.45, dur=0.35, up=False):
    for k, m in enumerate(chord[::-1] if up else chord): MU.add(guitar(m, dur, vel * (0.9 if up else 1.0)), t0 + k * 0.012, 1.0, 0.25)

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
def amb(fid, a, b, off=0.0, gain=0.3):
    """loop an ambience between a and b"""
    x = _c.setdefault(fid, load(fid)); L = len(x) / SR - off - 0.5; t = a; o = off
    while t < b - 0.05:
        l = min(b - t, L); fs(fid, t, l, off=o, gain=gain, mix=AMB, fade=0.3); t += l

# ----------------------------------------------------------------------------- material (original)
A3, C4, D4, E4, F4, G4, A4, B4, C5, D5, E5, F5, G5, A5 = 57, 60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81
THEME = [(E4, .35), (G4, .35), (C5, .5), (B4, .25), (C5, .9)]           # Viko's theme (same contour as parts 1-2)
def theme(t0, vel=0.6, tempo=1.0, shift=0, inst="banjo"):
    t = t0
    for m, d in THEME:
        MU.add(whistle(m + 12 + shift, d / tempo * 0.95, vel), t, 1.0, 0.1)
        MU.add((banjo if inst == "banjo" else guitar)(m + shift, d / tempo, vel * 0.8), t, 1.0, -0.2); t += d / tempo
    return t

SHANTY = [(45, [57, 60, 64]), (43, [55, 59, 62]), (41, [53, 57, 60]), (40, [52, 56, 59])]      # Am G F E
SHANTY_MEL = [A4, C5, E5, D5, C5, B4, A4, B4, C5, A4, G4, E4, F4, A4, G4, E4]
def shanty(t0, t1, bpm=150, vel=0.45, mel=True, perc=True):
    """sea: accordion oom-pah + fiddle tune + fast percussion"""
    beat = 60 / bpm; t = t0; k = 0
    while t < t1 - 0.05:
        root, ch = SHANTY[(k // 4) % 4]
        if k % 2 == 0: MU.add(bass(root if (k // 2) % 2 == 0 else root + 7, beat * 0.9, vel), t, 1.0, -0.1)
        else: MU.add(accordion(ch, beat * 0.7, vel * 0.9), t, 1.0, 0.25)
        if perc:
            MU.add(kick(vel * 0.55) if k % 2 == 0 else snare(vel * 0.6), t, 0.8)
            MU.add(shaker(vel * 0.7), t + beat / 2, 1.0, 0.3); MU.add(shaker(vel * 0.4), t + beat * 0.75, 1.0, -0.3)
        if mel and k % 2 == 0:
            MU.add(fiddle(SHANTY_MEL[(k // 2) % 16] + 12, beat * 1.9, vel * 0.7), t, 1.0, 0.3)
        k += 1; t += beat

def tension(t0, t1, bpm=120, vel=0.4):
    beat = 60 / bpm; t = t0; k = 0
    while t < t1 - 0.05:
        MU.add(bass([45, 52, 45, 44][k % 4], beat * 0.9, vel), t, 1.0, -0.1)
        if k % 4 == 0: MU.add(kick(vel * 0.7), t); MU.add(kick(vel * 0.45), t + 0.22)
        if k % 8 == 0: MU.add(accordion([57, 60, 63], beat * 3.5, vel * 0.5), t, 1.0, 0.2)
        k += 1; t += beat

def storm(t0, t1, bpm=168, vel=0.5):
    """drums + double bass + cut fiddle"""
    beat = 60 / bpm; t = t0; k = 0
    while t < t1 - 0.05:
        MU.add(bass([40, 40, 43, 40, 46, 45, 43, 41][k % 8], beat * 0.8, vel), t, 1.0, -0.1)
        MU.add(kick(vel * 0.8) if k % 4 in (0, 3) else snare(vel * 0.5), t, 1.0)
        if k % 2 == 1: MU.add(snare(vel * 0.3), t + beat / 2)
        MU.add(fiddle([64, 67, 70, 67][k % 4] + 12, beat * 0.35, vel * 0.6), t, 1.0, 0.3)        # cut, staccato
        if k % 8 == 7: MU.add(cymbal(vel * 0.5, 0.8), t)
        k += 1; t += beat

def night(t0, t1, vel=0.35):
    """solo fingerpicked guitar, slow; a soft whistle melody on top"""
    arp = [45, 52, 57, 60, 64, 60, 57, 52]; arp2 = [41, 48, 53, 57, 60, 57, 53, 48]
    t = t0; k = 0; w = [(E5, 1.6), (D5, 0.8), (C5, 1.6), (A4, 2.4), (C5, 1.2), (B4, 1.2), (A4, 2.4)]; tw = t0 + 1.0; j = 0
    while t < t1 - 0.05:
        a = arp if (k // 8) % 2 == 0 else arp2
        MU.add(guitar(a[k % 8], 1.4, vel), t, 1.0, -0.2 + (k % 8) * 0.05); k += 1; t += 0.32
    while tw < t1 - 0.5:
        m, d = w[j % len(w)]; MU.add(whistle(m, min(d, t1 - tw) * 0.95, vel * 0.55), tw, 1.0, 0.15); tw += d; j += 1

def jungle(t0, t1, bpm=158, vel=0.45):
    """banjo + woodblock + whistle + drums"""
    beat = 60 / bpm; t = t0; k = 0
    ch = [[57, 61, 64], [62, 66, 69], [64, 68, 71], [57, 61, 64]]
    while t < t1 - 0.05:
        c = ch[(k // 4) % 4]
        MU.add(bass(c[0] - 12, beat * 0.8, vel), t, 1.0, -0.1) if k % 2 == 0 else None
        for j in range(2): MU.add(banjo(c[(k * 2 + j) % 3] + 12, beat * 0.5, vel * 0.6), t + j * beat / 2, 1.0, -0.35)
        MU.add(wood(vel * (0.45 if k % 2 else 0.3)), t + (beat / 2 if k % 3 == 2 else 0), 1.0, 0.4)
        MU.add(drum_small(vel * 0.6) if k % 4 == 2 else kick(vel * 0.5) if k % 4 == 0 else shaker(vel * 0.5), t, 1.0)
        if k % 8 == 0: MU.add(whistle(c[2] + 12, beat * 1.5, vel * 0.5), t, 1.0, 0.2)
        k += 1; t += beat

def crossroads(t0, t1, bpm=118, vel=0.4):
    """harmonica + bright guitar"""
    beat = 60 / bpm; t = t0; k = 0
    prog = [(48, [60, 64, 67, 72]), (53, [60, 65, 69, 72]), (55, [59, 62, 67, 71]), (48, [60, 64, 67, 72])]
    mel = [(E5, 2), (G5, 1), (E5, 1), (D5, 2), (C5, 2), (D5, 1), (E5, 1), (G5, 4)]; tm = t0 + beat; j = 0
    while t < t1 - 0.05:
        root, chd = prog[(k // 4) % 4]
        if k % 2 == 0: MU.add(bass(root - 12, beat * 0.9, vel * 0.8), t, 1.0, -0.1)
        strum(chd, t, vel * 0.7, beat * 0.8, up=k % 2 == 1)
        k += 1; t += beat
    while tm < t1 - 0.3:
        m, d = mel[j % len(mel)]; MU.add(harmonica(m - 12, min(d * beat, t1 - tm) * 0.95, vel * 0.8), tm, 1.0, 0.2); tm += d * beat; j += 1

def stop_hit(t, vel=0.8):
    MU.add(kick(vel), t); MU.add(snare(vel * 0.8), t); MU.add(clap(vel * 0.6), t); MU.add(bass(38, 0.3, vel), t)

def card_bells(t, base=A5):
    for k, m in enumerate((base, base + 4, base + 7)): MU.add(bell(m, 0.9, 0.3), t + k * 0.09)

def thud(t, vel=0.8):
    FX.add(kick(vel) * 1.2, t, 1.0); FX.add(wood(vel * 0.5), t + 0.01, 1.0)

# ======================================================================= SCORE
SILENCE = []
# 0. HOOK (s01-s04): heartbeat + bass drone + tremolo fiddle; waves, creaking plank
for k in range(int((E0("s04") - S0("s01")) / 0.75)):
    MU.add(kick(0.5), S0("s01") + k * 0.75); MU.add(kick(0.32), S0("s01") + k * 0.75 + 0.22)
MU.add(bass(33, E0("s04") - S0("s01"), 0.4), S0("s01"))
MU.add(fiddle(A4 + 12, E0("s04") - S0("s01"), 0.22, vib=0.02), S0("s01"), 1.0, 0.3)
amb("578524", S0("s01"), E0("s04"), off=5, gain=0.35)
fs("500143", S0("s01"), E0("s04") - S0("s01"), off=4, gain=0.45, fade=0.2)                   # plank / rope creak
MU.add(accordion([57, 60, 63], 1.6, 0.35), S0("s03") + 0.2, 1.0, 0.2)
# card
theme(S0("s05") + 0.05, 0.55, tempo=1.6); MU.add(cymbal(0.4, 0.8), S0("s05") + 0.05)
# 1. landing on the ship (s06-s16): shanty
amb("578524", S0("s06"), E0("s24"), off=40, gain=0.25)
fs("166710", S0("s06") + 0.3, 3.0, gain=0.3, pan=0.4, mix=AMB)
for k in range(int(D0("s06") / 0.5)): MU.add(whistle(A5 + 12 - k * 2, 0.45, 0.3), S0("s06") + k * 0.5, 1.0, 0.0)     # falling whistle
thud(S0("s07") + 0.35); thud(S0("s07") + 0.37, 0.6); fs("669457", S0("s07") + 0.36, 1.0, gain=0.35)
fs("811115", S0("s07") + 0.6, 1.2, gain=0.35, rate=0.8)                                       # barrels rolling
stop_hit(S0("s07") + 0.35, 0.7)
for k in range(5): MU.add(bell(A5 + 12 + (k % 2) * 4, 0.3, 0.2), S0("s08") + 0.2 + k * 0.25)  # dizzy stars
shanty(S0("s09"), E0("s16"), 150, 0.4)
card_bells(S0("s10") + 0.3); card_bells(S0("s11") + 0.3, G5)
for k in range(int(D0("s11") / 0.55)): fs("802579", S0("s11") + k * 0.55, 0.25, gain=0.3, rate=0.8)   # captain's boots
fs("581594", S0("s14") + 0.4, 0.6, gain=0.25, rate=1.3)                                     # the hook goes up
# 2. the plank (s17-s24): minor tension; the barrel = drop whistle + bowling crash
tension(S0("s17"), S0("s23"), 120, 0.4)
fs("500143", S0("s19"), D0("s19") + D0("s20"), off=12, gain=0.5, fade=0.2)
MU.add(accordion([56, 59, 62], 1.2, 0.35), S0("s21") + 0.1, 1.0, 0.2)
for k in range(8): MU.add(whistle(A5 + 12 - k * 3, 0.06, 0.35), S0("s23") + k * 0.05)
thud(S0("s23") + 0.4, 1.0); stop_hit(S0("s23") + 0.4, 0.8)
for k in range(5): fs("811115", S0("s23") + 0.45 + k * 0.07, 0.3, gain=0.35, rate=1.2 + 0.1 * k, pan=-0.4 + 0.2 * k)
MU.add(cymbal(0.6, 1.2), S0("s23") + 0.4)
MU.add(harmonica(E4, 1.2, 0.35, bend=-0.06), S0("s24") + 0.2)
# 3. the brawl (s25-s34): fast shanty; silence for the blade; clangs; chase to the mast
shanty(S0("s25"), S0("s27"), 172, 0.5)
for k in range(int(D0("s25") / 0.2)): fs("811115", S0("s25") + k * 0.2, 0.2, gain=0.3, rate=1.2 + (k % 3) * 0.2, pan=-0.3 + (k % 5) * 0.15)
fs("581594", S0("s26") + 0.65, 0.6, gain=0.5)                                               # the rope is cut
fs("581594", S0("s27") + 0.1, gain=0.7); MU.add(bell(E5 + 12, 1.4, 0.45), S0("s27") + 0.5); fs("880771", S0("s27") + 0.5, gain=0.4)
for t0 in (0.3, 1.0, 1.7): fs("842171", S0("s28") + t0, gain=0.55, pan=0.1)
shanty(S0("s28"), E0("s34"), 172, 0.45)
for k in range(int(D0("s29") / 0.15)): fs("811115", S0("s29") + k * 0.15, 0.2, gain=0.3, rate=1.2 + (k % 3) * 0.2, pan=-0.3 + (k % 5) * 0.15)
fs("877978", S0("s30") + 0.6, gain=0.4)                                                     # hat whisked off
for k, m in enumerate((C5, E5, G5, C5 + 12)): MU.add(bell(m, 0.5, 0.25), S0("s31") + 0.2 + k * 0.06)   # the bald head shines
for k in range(int(D0("s32") / 0.18)): fs("802579", S0("s32") + k * 0.18, 0.15, gain=0.3, rate=1.4)
# 4. mast + storm (s35-s44)
amb("331435", S0("s35") + D0("s35") * 0.4, E0("s44"), off=20, gain=0.45)
tension(S0("s35"), S0("s38"), 132, 0.38)
storm(S0("s38"), E0("s43"), 168, 0.5)
fs("194364", S0("s38") + 0.45, 4.0, off=0.0, gain=0.6); fs("194364", S0("s41") + 0.45, 4.0, off=0.0, gain=0.8)
fs("669457", S0("s41") + 0.5, gain=0.8); fs("669457", S0("s41") + 0.7, gain=0.5, rate=0.8)          # the mast snaps
for k in range(int(D0("s42") / 0.5)): fs("877978", S0("s42") + k * 0.5, gain=0.3, rate=0.8)
MU.add(cymbal(0.8, 1.5), S0("s44") + 0.6); fs("442773", S0("s44") + 0.55, gain=0.9); fs("442773", S0("s44") + 0.7, gain=0.6, pan=0.3)
# 5. sea and the shark (s45-s54): calm waves, slow shanty; the shark = low walking bass
amb("578524", S0("s45"), E0("s54"), off=60, gain=0.4)
fs("166710", S0("s45") + 0.5, 4.0, off=3, gain=0.25, pan=-0.4, mix=AMB)
shanty(S0("s45"), S0("s47"), 110, 0.3, perc=False)
t = S0("s46")
while t < E0("s52"):
    MU.add(bass([33, 36, 38, 39][int((t - S0("s46")) / 0.5) % 4], 0.45, 0.55), t, 1.0, -0.1); t += 0.5
card_bells(S0("s47") + 0.3, E5)
MU.add(accordion([57, 61, 64], 0.8, 0.4), S0("s48") + 0.2)
fs("877978", S0("s51") + 0.4, gain=0.4); thud(S0("s51") + 0.6, 0.7)                          # GULP
fs("869302", S0("s52") + 0.1, gain=0.8)                                                     # burp
MU.add(harmonica(E4, 1.6, 0.4, bend=-0.08), S0("s53") + 0.3)
shanty(S0("s54"), E0("s54"), 120, 0.3, perc=False)
# 6. night on the island (s55-s65): solo guitar + slow whistle; fire; the wave; designed silence; the match
amb("578524", S0("s55"), E0("s62"), off=100, gain=0.25)
night(S0("s55"), E0("s62"))
amb("536935", S0("s56"), S0("s63") + 0.8, off=2, gain=0.4)
fs("431851", S0("s63") + 0.2, 0.8, off=29.0, gain=0.8)                                      # the big wave
SILENCE.append((S0("s63") + 0.95, S0("s64") + 0.55))                                        # fire out: only breathing
for k in range(2): fs("163383", S0("s63") + 1.0 + k * 1.1, 1.0, gain=0.25)                  # breath
fs("423811", S0("s64") + 0.5, gain=0.7)                                                     # match
MU.add(guitar(45, 2.0, 0.3), S0("s65") + 0.1); MU.add(accordion([57, 60, 64], 1.4, 0.3), S0("s65") + 0.4)
# 7. jungle (s66-s77): banjo + woodblock + whistle + drums; birds; monkeys
amb("135931", S0("s66"), E0("s77"), off=0, gain=0.35)
jungle(S0("s66"), S0("s69") + 0.6, 158, 0.42)
fs("877978", S0("s68") + 0.6, gain=0.45)                                                    # liana swing
MU.add(whistle(A5 + 12, 0.6, 0.4), S0("s68") + 0.6)
fs("882289", S0("s69") + 0.7, gain=0.8); thud(S0("s69") + 0.7, 0.9); stop_hit(S0("s69") + 0.72, 0.6)
for k in range(5): MU.add(bell(A5 + 12 + (k % 2) * 4, 0.3, 0.2), S0("s69") + 0.9 + k * 0.12)
jungle(S0("s70"), E0("s77"), 168, 0.45)
for n, g in (("s70", 0.5), ("s74", 0.55), ("s77", 0.35)):
    for k in range(3): fs("588625" if k % 2 == 0 else "773004", S0(n) + 0.1 + k * 0.55, 1.2, gain=g, pan=-0.4 + k * 0.4, rate=1.0 + 0.1 * k)
card_bells(S0("s70") + 0.3); card_bells(S0("s71") + 0.3, D5 + 12)
fs("588625", S0("s73") + 0.1, 1.0, gain=0.4, rate=1.2)
for k in range(int(D0("s74") / 0.15)): fs("811115", S0("s74") + k * 0.15, 0.2, gain=0.25, rate=1.3 + (k % 3) * 0.2, pan=-0.3 + (k % 5) * 0.15)
fs("500143", S0("s75") + 0.1, 1.5, off=8, gain=0.4)                                         # vine tightening
fs("877978", S0("s77") + 0.2, gain=0.4); MU.add(cymbal(0.5, 1.0), S0("s77") + 0.5)
# 8. crossroads (s78-s86): harmonica + bright guitar; the ink fills = bells; sneeze; snow
crossroads(S0("s78"), S0("s80"), 118, 0.4)
fs("181252", S0("s78"), E0("s83") - S0("s78"), off=10, gain=0.25, mix=AMB, fade=0.4)
for k in range(8): MU.add(bell([C5, E5, G5, C5 + 12][k % 4] + 12, 0.8, 0.22), S0("s80") + 0.2 + k * 0.13, 1.0, -0.3 + k * 0.08)
MU.add(fiddle(G5, D0("s80"), 0.25, vib=0.015), S0("s80"), 1.0, 0.3)
MU.add(harmonica(A4, 1.8, 0.35, bend=-0.03), S0("s81") + 0.2)
fs("877978", S0("s82") + 0.1, gain=0.3, rate=1.4); MU.add(bell(C5 + 12, 0.6, 0.3), S0("s82") + 1.25)
crossroads(S0("s83"), S0("s84"), 118, 0.35)
theme(S0("s83") + D0("s83") - 2.0, 0.45, tempo=1.2, inst="guitar")
amb("181252", S0("s84"), E0("s86"), off=60, gain=0.3)
for k in range(4): MU.add(bell(E5 + 12 + k * 2, 0.6, 0.15), S0("s84") + 0.1 + k * 0.3)
crossroads(S0("s85"), E0("s86"), 124, 0.4)
# 9. ending (s87): designed silence: only a soft pencil and the pink eraser
SILENCE.append((S0("s87") + 0.15, T))
fs("513938", S0("s87") + 0.1, D0("s87") - 0.3, gain=0.35, mix=AMB)
fs("273458", S0("s87") + 0.5, D0("s87") - 0.6, off=1.0, gain=0.4, mix=AMB)
KEEP_AMB = [(S0("s87"), T)]                    # the pencil/eraser bed survives the last-shot silence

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
    t0 = R.LS[vid]; VO.add(v, t0, 1.0, 0.0)
    active[int((t0 - 0.1) * SR):int((t0 + len(v) / SR + 0.3) * SR)] = 1
k = np.ones(int(0.12 * SR)) / int(0.12 * SR)
act = np.clip(np.convolve(active, k, mode="same"), 0, 1)
gm = 1 - act * (1 - 10 ** (-10 / 20)); ga = 1 - act * (1 - 10 ** (-6 / 20)); gf = 1 - act * (1 - 10 ** (-4 / 20))
sil = np.ones(N)
for a, b in SILENCE: sil[int(a * SR):int(b * SR)] = 0
sil = np.convolve(sil, np.ones(1500) / 1500, mode="same")
keep = np.zeros(N)
for a, b in [(S0("s63") + 0.95, S0("s64") + 0.55)] + KEEP_AMB: keep[int(a * SR):int(b * SR)] = 1
fxg = np.maximum(sil, keep)
MUS = 1.8
L = VO.L + MU.L * MUS * gm * sil + FX.L * 0.8 * gf * fxg + AMB.L * ga * fxg
Rr = VO.R + MU.R * MUS * gm * sil + FX.R * 0.8 * gf * fxg + AMB.R * ga * fxg
m_ = act > 0.99
vr = np.sqrt(np.mean(((VO.L + VO.R) / 2)[m_] ** 2)); mr = np.sqrt(np.mean((((MU.L + MU.R) / 2) * MUS * gm * sil)[m_] ** 2))
print(f"speech vs music under speech: {20 * np.log10(vr / (mr + 1e-12)):.1f} dB")
outa = np.stack([L, Rr], 1)
outa = np.tanh(outa * 1.2) / np.tanh(1.2)
outa = outa / np.abs(outa).max() * 0.89
fl = np.ones(N); fl[-int(0.4 * SR):] = np.linspace(1, 0, int(0.4 * SR)); outa *= fl[:, None]
wavfile.write(out_p, SR, (outa * 32767).astype(np.int16))
print("audio ok", T)
