#!/usr/bin/env python3
"""Final mix for reel 1: speech (Gemini TTS) + Freesound CC0 ambience/foley + synthesised score (audio01.py, REAL_AMB=1).
Usage: python3 tools/mix01.py music_sfx.wav voice_dir freesound_dir out.wav
voice_dir holds k_01.wav .. k_13.wav (trimmed TTS lines); freesound_dir holds fs<ID>.mp3 (see audio-licenses.md).
Speech sits on top: music and effects duck ~10 dB under every line.
"""
import sys, subprocess
import numpy as np
from scipy.io import wavfile
from scipy import signal

SR = 44100
T = 118.0
N = int(T * SR)
music_p, vdir, fdir, out_p = sys.argv[1:5]

# (line id, start second, cut-at second or None, gain, pan, distant)
VOICE = [
    ("01", 17.5, None, 1.0, 0.0, False),
    ("02", 25.4, None, 0.85, -0.45, True),   # baker, off screen left, a bit distant
    ("03", 28.7, None, 0.95, 0.0, False),
    ("04", 32.1, 38.33, 1.0, 0.1, False),    # cut by the "toq" on the pole
    ("05", 41.3, None, 1.0, 0.0, False),
    ("06", 47.8, None, 0.95, 0.0, False),
    ("07", 52.5, None, 0.95, 0.0, False),     # 1 s pause after "بودم"
    ("08", 57.6, None, 1.0, 0.0, False),
    ("09", 71.3, None, 1.0, 0.0, False),
    ("10", 76.8, None, 0.9, 0.0, False),
    ("11", 82.0, None, 1.0, 0.0, False),
    ("12", 108.6, None, 0.95, 0.0, False),
    ("13", 113.0, None, 1.0, 0.0, False),
]

# Freesound CC0 layers: (id, file offset, place at, length, gain, pan, filter)
AMB = [
    ("181252", 0.0, 0.0, 57.0, 0.30, 0.0, None),        # gentle breeze: town square, sign and white line
    ("813355", 0.0, 0.0, 25.0, 0.10, 0.5, ("lp", 2500)),  # clock tower, far
    ("813355", 20.0, 57.0, 19.0, 0.22, 0.4, None),       # room clock
    ("813355", 40.0, 88.0, 14.0, 0.20, 0.4, None),
    ("416703", 0.0, 38.45, 6.7, 0.55, 0.6, None),        # kids laughing behind Viko
    ("882289", 0.0, 38.3, 0.67, 0.9, 0.3, None),         # cartoon bonk on the pole
    ("882289", 0.0, 108.0, 0.67, 0.9, 0.3, None),        # bonk on the door frame
    ("822745", 0.0, 57.0, 14.0, 0.40, -0.2, None),       # wooden floor creaks
    ("822745", 6.0, 76.3, 12.0, 0.35, 0.2, None),
    ("657832", 2.0, 63.2, 7.5, 0.45, 0.0, None),         # backpack strap rustle
    ("214003", 0.0, 72.0, 1.25, 0.8, 0.5, None),         # door handle
    ("390342", 0.0, 77.0, 2.0, 0.6, -0.2, None),         # teapot lid
    ("676222", 2.0, 83.6, 3.5, 0.45, 0.2, None),         # ladder dragged
    ("657832", 10.0, 88.2, 5.6, 0.5, 0.0, None),         # overfull bag rumbles
    ("154451", 0.0, 94.3, 7.5, 0.5, 0.0, None),          # calendar pages
    ("481862", 2.0, 103.2, 4.8, 0.6, 0.0, None),         # bag dragged across the floor
]

def load(path, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)

def fade(x, a=0.02, b=0.05):
    x = x.copy(); na, nb = min(len(x), int(a * SR)), min(len(x), int(b * SR))
    if na: x[:na] *= np.linspace(0, 1, na)
    if nb: x[-nb:] *= np.linspace(1, 0, nb)
    return x

L = np.zeros(N); R = np.zeros(N)
def add(sig, t0, gain=1.0, pan=0.0, bus=None):
    i = int(t0 * SR); j = min(N, i + len(sig))
    s = sig[:j - i] * gain
    gl, gr = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414
    (bus or (L, R))[0][i:j] += s * gl
    (bus or (L, R))[1][i:j] += s * gr

# ---- speech bus
VL = np.zeros(N); VR = np.zeros(N); active = np.zeros(N)
for lid, t0, cut, g, pan, far in VOICE:
    v = load(f"{vdir}/k_{lid}.wav")
    v = v / (np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2)) + 1e-9) * 0.16    # loudness-match lines
    if far:
        b, a = signal.butter(2, 3800 / (SR / 2)); v = signal.lfilter(b, a, v)
        echo = np.zeros(len(v) + int(0.09 * SR)); echo[:len(v)] += v; echo[int(0.09 * SR):] += 0.18 * v; v = echo
    if cut:
        v = v[:int((cut - t0) * SR)]; v = fade(v, 0.005, 0.015)
    else:
        v = fade(v, 0.005, 0.04)
    add(v, t0, g, pan, (VL, VR))
    active[int((t0 - 0.15) * SR):int((t0 + len(v) / SR + 0.25) * SR)] = 1

# ---- ambience / foley bus
AL = np.zeros(N); AR = np.zeros(N)
cache = {}
for fid, off, t0, ln, g, pan, flt in AMB:
    x = cache.setdefault(fid, load(f"{fdir}/fs{fid}.mp3"))
    seg = x[int(off * SR):int((off + ln) * SR)]
    if flt and flt[0] == "lp":
        b, a = signal.butter(2, flt[1] / (SR / 2)); seg = signal.lfilter(b, a, seg)
    add(fade(seg, 0.3 if ln > 3 else 0.005, 0.6 if ln > 3 else 0.05), t0, g, pan, (AL, AR))

# ---- score + synth effects
sr, m = wavfile.read(music_p)
m = m.astype(np.float64) / 32768
ML, MR = m[:N, 0], m[:N, 1]

# duck music and ambience under speech (smoothed gain, -10 dB music, -5 dB ambience)
k = np.ones(int(0.12 * SR)) / int(0.12 * SR)
act = np.clip(np.convolve(active, k, mode="same"), 0, 1)
gm = 1 - act * (1 - 10 ** (-10 / 20)); ga = 1 - act * (1 - 10 ** (-5 / 20))
outL = VL + ML * 0.55 * gm + AL * ga
outR = VR + MR * 0.55 * gm + AR * ga
out = np.stack([outL, outR], 1)
# soft limiter, target peak -1 dBFS
out = np.tanh(out * 1.2) / np.tanh(1.2)
out = out / np.abs(out).max() * 0.89
fl = np.ones(N); fl[-int(0.6 * SR):] = np.linspace(1, 0, int(0.6 * SR))
out *= fl[:, None]
wavfile.write(out_p, SR, (out * 32767).astype(np.int16))
print("mix ok", out_p)
