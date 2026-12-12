#!/usr/bin/env python3
"""Raw Gemini TTS takes (tools/voice/reel01-v4-lines.tsv) -> final per-line voice files for ep1 part 1 (v4)
+ timing.json (duration and speech envelope @30fps, used by tools/reel01v4.py for gestures/subtitles).
grandpa = Gacrux aged (lower, slower, slight tremble); child Viko = Zephyr +3 st; little girl = Leda +3 st;
group lines (kids, crowd) are 2-4 different voices layered with small offsets.
usage: build_reel01_v4.py raw_dir out_dir timing.json"""
import sys, os, subprocess, json, wave
import numpy as np
raw, out, tj = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
SR = 24000
TRIM = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse"
def ff(src, dst, af="anull"):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", f"{TRIM},{af},aresample={SR}", "-ac", "1", dst], check=True)
def rd(p):
    w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
def wr(p, x):
    w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
def layer(parts, dst):   # [(file, offset_s, gain)]
    xs = [(rd(f), int(o * SR), g) for f, o, g in parts]; n = max(len(x) + o for x, o, g in xs); y = np.zeros(n)
    for x, o, g in xs: y[o:o + len(x)] += x * g
    wr(dst, y / max(1e-6, np.abs(y).max()) * 0.9)
OLD = "highpass=f=90,rubberband=pitch=0.88:tempo=0.9:formant=preserved,vibrato=f=5.5:d=0.18"  # NB: highpass AFTER vibrato outputs silence in ffmpeg
def up(st): return f"rubberband=pitch={2 ** (st / 12):.4f}"
R = lambda k: f"{raw}/{k}.wav"; O = lambda k: f"{out}/{k}.wav"; T = lambda k: f"/tmp/_v4_{k}.wav"
for k in ("V06", "V08", "V10", "V11", "V12"): ff(R(k), O(k), OLD)
# hook line: TTS put 1-2 s gaps between the phrases; keep the pauses but cap them at 0.45 s
ff(R("V00"), O("V00"), "silenceremove=stop_periods=-1:stop_duration=0.45:stop_threshold=-38dB")
ff(R("V10"), O("V24"), OLD + ",aecho=0.8:0.7:180|360:0.45|0.25,volume=0.9")   # memory echo
for k in ("V07", "V09"): ff(R(k), O(k), up(3))
ff(R("V18"), O("V18"), up(3))
for k, st in (("V01a", 3), ("V01b", 4), ("V01c", 4)): ff(R(k), T(k), up(st))
layer([(T("V01a"), 0, 1.0), (T("V01b"), 0.07, 0.85), (T("V01c"), 0.14, 0.85)], O("V01"))
for k, st in (("V22a", 3), ("V22b", 3)): ff(R(k), T(k), up(st))
layer([(T("V22a"), 0, 1.0), (T("V22b"), 0.1, 0.9)], O("V22"))
for k in ("V26a", "V26b", "V26c", "V26d"): ff(R(k), T(k))
layer([(T("V26a"), 0, 1.0), (T("V26b"), 0.08, 0.9), (T("V26c"), 0.16, 0.8), (T("V26d"), 0.22, 0.8)], O("V26"))
for k in ("V02", "V03", "V04", "V05", "V13", "V14", "V15", "V16", "V17", "V19", "V20", "V20b", "V21", "V23", "V25", "V27", "V28"):
    ff(R(k), O(k))
dur, env = {}, {}
for f in sorted(os.listdir(out)):
    if not f.endswith(".wav"): continue
    k = f[:-4]; x = rd(f"{out}/{f}"); dur[k] = len(x) / SR
    hop = SR // 30; r = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2) + 1e-12) for i in range(0, len(x), hop)])
    env[k] = [round(float(v), 3) for v in np.clip(r / (np.percentile(r, 95) + 1e-6), 0, 1)]
json.dump({"dur": dur, "env": env}, open(tj, "w"))
print({k: round(v, 2) for k, v in dur.items()})
# guard: every line must be audible and clean (a filter-chain bug once made all grandpa lines silent)
for k, e in env.items():
    x = rd(f"{out}/{k}.wav"); r = float(np.sqrt(np.mean(x ** 2)))
    assert 0.005 < r < 0.5 and np.isfinite(x).all(), f"bad voice file {k}: rms {r:.4f}"
print("all lines audible")
