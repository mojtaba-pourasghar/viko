#!/usr/bin/env python3
"""Ep1 part 3 voices: picked takes (tools/voice/reel03-picks.tsv, from pick_takes03.py) -> final per-line files + timing.json.
Raw takes: Gemini TTS with the scenario's Tehrani direction prompt (gemini-3.1-flash-tts-preview / gemini-2.5-flash-preview-tts).
Per character: Viko Umbriel, Zago Alnilam (15 % faster, lively Tehran dubbing pace; the night-island lines keep their own slower pace),
Captain Hook Algenib lowered, Kalle-pa Puck a little higher, pirates Orus + Algenib layered and lowered,
the hungry shark Rasalgethi lowered with an underwater echo, monkey boss Zephyr raised, monkeys Zephyr + Leda layered higher.
Long pauses inside a take are capped at 0.35 s. Every line is checked to be audible.
usage: build_reel03.py raw_dir out_dir timing.json [picks.tsv] [ids,comma]"""
import sys, os, subprocess, json, wave
import numpy as np
raw, out, tj = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
picks = sys.argv[4] if len(sys.argv) > 4 else os.path.join(HERE, "reel03-picks.tsv")
only = set(sys.argv[5].split(",")) if len(sys.argv) > 5 else None
SR = 24000
TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,"
        "silenceremove=stop_periods=-1:stop_duration=0.35:stop_threshold=-40dB")
def ff(src, dst, af):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", f"{TRIM},{af},aresample={SR}", "-ac", "1", dst], check=True)
def rd(p):
    w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
def wr(p, x):
    w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
def layer(parts, dst):
    xs = [(rd(f), int(o * SR), g) for f, o, g in parts]; n = max(len(x) + o for x, o, g in xs); y = np.zeros(n)
    for x, o, g in xs: y[o:o + len(x)] += x * g
    wr(dst, y / max(1e-6, np.abs(y).max()) * 0.9)
FAST = "atempo=1.15"
CHAIN = {
    "Umbriel": FAST, "Alnilam": FAST, "Puck": "rubberband=pitch=1.06:tempo=1.15:formant=preserved",
    "Algenib": "rubberband=pitch=0.86:tempo=1.1:formant=preserved,bass=g=3",
    "Rasalgethi": "rubberband=pitch=0.82:tempo=1.04:formant=preserved,lowpass=f=3200,aecho=0.8:0.7:70|160:0.35|0.2,chorus=0.6:0.8:30:0.25:0.3:1.5",
    "Zephyr": "rubberband=pitch=1.15:tempo=1.15:formant=preserved",
}
SLOW = {"V11", "V12", "V13", "Z06", "Z07", "Z08"}          # night island: warm, unhurried
PK = {l.rstrip("\n").split("\t")[0]: l.rstrip("\n").split("\t")[1] for l in open(picks, encoding="utf8") if l.strip()}
spk = {l.split("\t")[0]: l.split("\t")[1] for l in open(os.path.join(HERE, "reel03-lines.tsv"), encoding="utf8") if l.strip()}
R = lambda k: f"{raw}/{k}_{PK[k]}.wav"; O = lambda k: f"{out}/{k}.wav"
groups = {}
for k, v in spk.items():
    base = k[:-1] if k[-1] in "ab" and k[:-1] + ("b" if k[-1] == "a" else "a") in spk else k
    if only and base not in only: continue
    af = "anull" if k in SLOW else CHAIN.get(v, FAST)
    if base != k:
        if v in ("Orus", "Algenib") and base.startswith("P"): af = "rubberband=pitch=0.9:tempo=1.12:formant=preserved"
        if base.startswith("K"): af = "rubberband=pitch=1.3:tempo=1.15:formant=preserved"
        ff(R(k), f"/tmp/_r3_{k}.wav", af); groups.setdefault(base, []).append(f"/tmp/_r3_{k}.wav")
    else:
        ff(R(k), O(k), af)
for base, fs in groups.items():
    layer([(f, 0.05 * i, 1.0 - 0.08 * i) for i, f in enumerate(sorted(fs))], O(base))
dur, env = {}, {}
for f in sorted(os.listdir(out)):
    if not f.endswith(".wav"): continue
    k = f[:-4]; x = rd(f"{out}/{f}"); dur[k] = len(x) / SR
    hop = SR // 30; r = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2) + 1e-12) for i in range(0, len(x), hop)])
    env[k] = [round(float(v), 3) for v in np.clip(r / (np.percentile(r, 95) + 1e-6), 0, 1)]
    rr = float(np.sqrt(np.mean(x ** 2)))
    assert 0.005 < rr < 0.5 and np.isfinite(x).all(), f"bad voice file {k}: rms {rr:.4f}"
json.dump({"dur": dur, "env": env}, open(tj, "w"))
print({k: round(v, 2) for k, v in dur.items()}, round(sum(dur.values()), 1)); print("all lines audible")
