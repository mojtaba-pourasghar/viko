#!/usr/bin/env python3
"""Episode 1 part 1 (v4) soundtrack: original synthesised score (circus/brass-band, per-character instruments),
Freesound CC0 ambience + foley, Gemini-TTS speech and vocal reactions, ducked mix at -14 LUFS (done at mux).
Usage: python3 tools/audio01v4.py voice_dir freesound_dir out.wav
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
import reel01v4 as R
SR = 44100
T = R.TOTAL; N = int(T * SR)
ns["T"], ns["N"] = T, N
trumpet, tuba, accordion, clarinet, kilo, whistle = ns["trumpet"], ns["tuba"], ns["accordion"], ns["clarinet"], ns["kilo"], ns["whistle"]
noise, bp, lp, hp, drum_small, drum_big, cymbal, wood, slide, osc, env = (ns[k] for k in
    ("noise", "bp", "lp", "hp", "drum_small", "drum_big", "cymbal", "wood", "slide", "osc", "env"))
nt = ns["nt"]
SHOT = {n: (t0, d) for n, t0, d in R.SHOTS}
S0 = lambda n: SHOT[n][0]                 # start of shot by name
D0 = lambda n: SHOT[n][1]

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


# ======================================================================= SCORE (original; per shot name)
# 0. HOOK: hits on each flash-forward cut, heartbeat drum under the question, tape-rewind slide into "this morning"
for n in ("k1", "k2", "k3"): MU.add(drum_big(0.9), S0(n)); MU.add(cymbal(0.35, 0.5), S0(n))
zago(S0("k1"), 0.7, tempo=2.2)
for k in range(int(D0("k4") / 0.75)): MU.add(drum_big(0.45), S0("k4") + 0.2 + k * 0.75); MU.add(drum_big(0.3), S0("k4") + 0.42 + k * 0.75)
MU.add(cello(36, D0("k4"), 0.35), S0("k4"))
MU.add(slide(1.0, 900, 150, 0.5), S0("k5") + 0.05)
# 1. the boot that never steps: playful brass, comic hits
march(S0("a1"), S0("a3") + 1.2, 1.1, 0.25, lead=clarinet)
MU.add(drum_big(0.6), S0("a3") + 0.7); MU.add(slide(0.7, 700, 250, 0.4), S0("a3") + 1.1)   # foot pulled back: slide down
# 2. hello! (theme proud, then crooked note)
theme(S0("b1") + 0.1, trumpet, 0.65); MU.add(cymbal(0.4, 0.8), S0("b1") + 0.1)
MU.add(accordion([60, 64, 67], 0.6, 0.4), S0("b2") + 0.3, 1.0, -0.3); MU.add(accordion([57, 60, 65], 1.2, 0.4), S0("b2") + 0.9, 1.0, -0.3)
MU.add(trumpet(G4, 0.4, 0.4), S0("b3") + 0.2); MU.add(trumpet(F4 - 1, 1.1, 0.35), S0("b3") + 0.6)   # deflated crooked note
for k, m in enumerate([C5, E5, G5]): MU.add(bell(m + 12, 0.6, 0.35), S0("b3") + 2.0 + k * 0.12)       # title card
# 3. flashback: grandpa's waltz (cello + accordion), harp
for k in range(10): MU.add(harp([C4, E4, G4, C5, E5, G5, C5 + 12, E5 + 12, G5, E5][k], 1.2, 0.35), S0("c0") + k * 0.1, 1.0, -0.4 + k * 0.08)
waltz(S0("c1"), S0("c7") + 0.4, 0.42)
for k, m in enumerate([E5, G5, A5, G5]): MU.add(flute(m, 0.5, 0.3), S0("c2") + 0.2 + k * 0.35, 1.0, 0.3)
MU.add(accordion([60, 64, 67], 1.6, 0.25), S0("c3") + 0.3, 1.0, 0.3)
MU.add(flute(E5, 1.6, 0.25), S0("c4") + 0.3); MU.add(flute(D5, 1.6, 0.22), S0("c5") + 0.3); MU.add(flute(C5, 2.0, 0.18), S0("c6") + 0.3)
# c7: music stops on the empty chair (designed silence except the chair creak)
# 4. the trunk: shimmer, then comic drop
for k in range(8): MU.add(harp([C5, E5, G5, B4 + 12, C5 + 12, E5 + 12, G5 + 12, C5 + 24][k], 1.4, 0.3), S0("d1") + 0.1 + k * 0.08, 1.0, -0.3 + k * 0.08)
MU.add(cello(C3, 2.2, 0.35), S0("d1") + 0.4)
theme(S0("d2") + 0.1, clarinet, 0.4, tempo=1.3); MU.add(drum_big(0.5), S0("d2") + 0.95 + 0.0)
# 5. saloon: out-of-tune piano, then the map — the room holds its breath
for k in range(int((S0("e3") - S0("e1")) / 0.3)):
    MU.add(piano([C4, E4, G4, B3, A3, C4, E4, D4, G3, B3][k % 10], 0.5, 0.3), S0("e1") + k * 0.3, 1.0, 0.4)
for k, m in enumerate([C5, E5, G5, B4, D5, G5, C5 + 12]): MU.add(harp(m, 1.8, 0.4), S0("e3") + 0.5 + k * 0.3, 1.0, -0.3 + k * 0.1)
MU.add(cello(A3 - 12, 3.0, 0.4), S0("e4")); MU.add(cello(E3, 2.4, 0.35), S0("e5"))
# 6. Zago: crooked tuba steps, low drones
MU.add(tuba(34, 2.4, 0.5), S0("f1") + 0.2); MU.add(cello(36, 2.4, 0.3), S0("f1") + 0.2)
zago(S0("f2") + 0.1, 0.8)
MU.add(drum_big(0.5), S0("f3") + 0.1)
for k in range(4): MU.add(tuba([36, 35, 34, 33][k], 0.5, 0.7), S0("f4") + k * 0.62, 1.0, -0.1); MU.add(drum_big(0.35), S0("f4") + k * 0.62)
MU.add(drum_big(0.9), S0("f5") + 1.4); MU.add(cymbal(0.6, 0.6), S0("f5") + 1.4)
# 7. ink runs: pizzicato tiptoe; Zago's fury
for k in range(int(D0("g1") / 0.15)): MU.add(kilo([G5, A5, G5, E5][k % 4] + 12, 0.08, 0.2), S0("g1") + 0.4 + k * 0.15, 1.0, -0.4 + (k % 9) * 0.1)
zago(S0("g2") + 0.1, 0.9, shift=1, tempo=1.7); MU.add(drum_big(0.7), S0("g2") + 1.3)
MU.add(slide(1.2, 400, 900, 0.3), S0("g2") + 2.0)
# 8. chase and the line
march(S0("h1"), S0("h2") + 1.0, 1.8, 0.45, lead=trumpet)
for k in range(16): MU.add(drum_small(0.2 + k * 0.03), S0("h2") + 0.9 + k * 0.08, 1.0, 0.0)
MU.add(cello(C3, D0("h3") + D0("h4"), 0.3), S0("h3") + 0.5)                       # held breath under the echo
for k in range(20): MU.add(drum_small(0.15 + k * 0.03), S0("h4") + D0("h4") - 1.6 + k * 0.08, 1.0, 0.0)   # roll into the step
t_ = theme(S0("h5") + 0.15, trumpet, 0.8, tempo=1.1); MU.add(cymbal(1.0, 1.6), S0("h5") + 0.15); MU.add(drum_big(1.0), S0("h5") + 0.15)
for k, m in enumerate([C4, E4, G4, C5]): MU.add(tuba(m - 24, 0.45, 0.6), S0("h5") + 0.15 + k * 0.45)
MU.add(bell(C5, 2.0, 0.6), S0("h5") + 0.8); MU.add(bell(G4, 2.0, 0.5), S0("h5") + 1.6)            # clock tower ticks again
march(S0("h6"), S0("i1") + 2.0, 1.4, 0.4, lead=trumpet)
# 9. hook: Zago's tuba under the march; final fanfare after the follow line
zago(S0("i1") + 2.0, 0.7, tempo=1.4)
fan = R.LS["V28"] + R.VD["V28"] + 0.1
for m, d in ((E4, .2), (G4, .2), (C5, .25), (E5, 0.8)):
    MU.add(trumpet(m, d, 0.7), fan, 1.0, 0.0); fan += d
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
fs("181252", S0("a1"), S0("c0") - S0("a1"), off=5, gain=0.35, mix=AMB, fade=0.4)                     # desert wind at the town line
fs("666249", S0("a1") + 0.3, 5.0, off=20, gain=0.4, mix=AMB)                                      # tumbleweed
fs("813355", S0("c1"), S0("d1") - S0("c1") - 2.2, off=10, gain=0.2, pan=0.4, mix=AMB, fade=0.3)   # grandpa's clock
fs("813355", S0("d1"), S0("e1") - S0("d1"), off=40, gain=0.15, pan=0.4, mix=AMB, fade=0.3)
fs("661686", S0("e1"), S0("e3") + 1.4 - S0("e1"), gain=0.5, mix=AMB, fade=0.3)       # saloon murmur, dies on «بیست دنیا»
fs("813355", S0("e3") + 1.4, S0("f1") - S0("e3") - 1.4, off=60, gain=0.3, pan=-0.3, mix=AMB)  # only the wall clock
fs("181252", S0("f1"), S0("h1") - S0("f1"), off=40, gain=0.3, mix=AMB, fade=0.4)       # wind through the open door
fs("181252", S0("h1"), T - S0("h1"), off=80, gain=0.45, mix=AMB, fade=0.3)
# foley
fs("877978", S0("k1") + 0.2, gain=0.7); fs("163383", S0("k1"), 1.0, gain=0.4, rate=0.8)     # snatch
for k in range(int(D0("k2") / 0.1)): FX.add(wood(0.08), S0("k2") + k * 0.1, 1.0, -0.3 + (k % 7) * 0.1)   # ink tiptoe
for k in range(4): fs("802579", S0("k3") + k * 0.25, gain=0.3)                        # running
fs("181252", S0("k4"), D0("k4"), off=60, gain=0.5, mix=AMB, fade=0.3)
fs("877978", S0("k5") + 0.05, gain=0.6, rate=0.6)                                      # rewind whoosh
# foley
for k in range(4): fs("802579", S0("a1") + 0.4 + k * 0.7, gain=0.12, pan=0.5)
fs("416703", S0("a3") + 1.3, 2.4, gain=0.55, pan=0.4)                                 # town laughs when he steps back
fs("877978", S0("b1") + 0.05, gain=0.4); fs("880771", S0("b1") + 0.6, gain=0.35)      # spin + sparkle
for k in range(4): fs("802579", S0("b2") + k * 0.3, gain=0.2, pan=0.4)               # baker steps
fs("741368", S0("b2") + 1.0, gain=0.35, rate=0.8)                                     # pat on the hat
for n in ("c1", "c2", "c4", "c5", "c6", "c7"): fs("377552", S0(n) + 0.3, gain=0.28)   # rocking chair creak
for k in range(5): fs("802579", S0("c2") + k * 0.2, gain=0.2)                          # kid running
fs("510496", S0("c2") + 1.0, 0.8, gain=0.35)                                          # jump on the lap
fs("657832", S0("c3") + 0.4, 1.2, off=6, gain=0.3)                                    # hat
fs("377552", S0("c7") + 0.5, gain=0.35); fs("377552", S0("c7") + 1.9, gain=0.2)
fs("377552", S0("d1") + 0.05, gain=0.5, rate=0.7); fs("880771", S0("d1") + 0.3, gain=0.4)   # trunk lid + glow
fs("657832", S0("d2") + 0.2, 1.0, off=12, gain=0.35)                                  # paper into the hat band
fs("811115", S0("d2") + 0.95, 0.7, gain=0.55)                                         # sword on the foot
fs("349691", S0("e1") + 0.8, 1.4, gain=0.3, pan=0.5)
for k in range(8): fs("741368", S0("e1") + 0.2 + k * 0.28, gain=0.15, rate=1.8, pan=0.5)   # scissors snip
fs("657832", S0("e2") + 0.2, 1.4, off=15, gain=0.45)                                  # string, unfold
fs("154451", S0("e3") + 0.1, 1.0, off=2, gain=0.5); fs("880771", S0("e3") + 0.9, gain=0.4)
fs("377552", S0("f1") + 0.05, gain=0.6, rate=0.8)                                     # saloon door creaks open
fs("480613", S0("f2"), D0("f2"), off=5, gain=0.6)                                      # spurs
fs("811115", S0("f3") + 0.2, 1.0, gain=0.5, pan=-0.3); fs("873865", S0("f3") + 0.4, gain=0.4, pan=0.3)   # chairs, cutlery
fs("480613", S0("f4"), D0("f4"), off=12, gain=0.6)
fs("877978", S0("f5") + 1.35, gain=0.7)                                               # snatch
fs("163383", S0("f5") + 0.2, 1.6, gain=0.45, rate=0.8)                                # Zago breathing (no words)
fs("179312", S0("g2") + 0.3, 1.0, gain=0.7, rate=0.75); fs("179312", S0("g2") + 1.0, 1.0, gain=0.6, rate=0.8)   # angry snorts
fs("725251", S0("g2") + 1.3, 1.2, off=3, gain=0.6)                                    # crumple
fs("877978", S0("g2") + 2.0, gain=0.5); fs("181252", S0("g3"), 2.0, off=110, gain=0.6)   # throw, gust
for k in range(int(D0("h1") / 0.25)): fs("802579", S0("h1") + k * 0.25, gain=0.25)  # running
fs("811115", S0("h2") + 0.3, 0.6, gain=0.4); fs("666249", S0("h2") + 0.4, 1.5, off=30, gain=0.5)   # brake + dust
fs("880771", S0("h5") + 0.15, gain=0.6); fs("458398", S0("h5") + 0.2, gain=0.7); fs("882266", S0("h5") + 0.3, gain=0.5)
fs("416703", S0("h6") + 0.1, D0("h6"), off=1.0, gain=0.35, pan=-0.3)                   # kids cheering in the back
fs("480613", S0("i1") + 2.0, 2.0, off=20, gain=0.5)                                    # Zago's spurs crossing the line
fs("877978", S0("i2") + 0.05, gain=0.35, rate=0.8)
PAN = {"V01": 0.2, "V22": 0.3, "V26": 0.0, "V18": 0.25}
SILENCE = [(S0("h3") + 0.0, S0("h3") + 0.45)]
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
    g = {"V24": 0.75, "V01": 0.9, "V26": 0.95, "V12": 0.9}.get(vid, 1.0)
    pan = PAN.get(vid, 0.0)
    t0 = R.LS[vid]; VO.add(v, t0, g, pan)
    active[int((t0 - 0.1) * SR):int((t0 + len(v) / SR + 0.3) * SR)] = 1

k = np.ones(int(0.12 * SR)) / int(0.12 * SR)
act = np.clip(np.convolve(active, k, mode="same"), 0, 1)
gm = 1 - act * (1 - 10 ** (-10 / 20)); ga = 1 - act * (1 - 10 ** (-5 / 20))
# designed silence: shot 51 first second (everything off), then the ticking (already placed)
sil = np.ones(N)
for a, b in SILENCE: sil[int(a * SR):int(b * SR)] = 0; sil = np.convolve(sil, np.ones(2000) / 2000, mode="same")
L = VO.L + (MU.L * 0.5 * gm + FX.L * 0.8 + AMB.L * ga) * sil
Rr = VO.R + (MU.R * 0.5 * gm + FX.R * 0.8 + AMB.R * ga) * sil
outa = np.stack([L, Rr], 1)
outa = np.tanh(outa * 1.2) / np.tanh(1.2)
outa = outa / np.abs(outa).max() * 0.89
fl = np.ones(N); fl[-int(0.4 * SR):] = np.linspace(1, 0, int(0.4 * SR)); outa *= fl[:, None]
wavfile.write(out_p, SR, (outa * 32767).astype(np.int16))
print("audio ok", T)
