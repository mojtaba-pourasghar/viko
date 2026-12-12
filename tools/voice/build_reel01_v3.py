#!/usr/bin/env python3
"""Turn the raw (trimmed) Gemini TTS takes into the final per-line voice files for ep1 reel 1 (v3).
Character colour is added with ffmpeg: grandpa = older (lower, slower, tremble), kids = pitched up (formants follow:
smaller voice), teen = slightly up. Two/three-voice lines are layered.
usage: build_reel01_v3.py raw_dir out_dir   (raw_dir has k_<take>.wav)"""
import sys, os, subprocess, json, wave
import numpy as np
raw, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
def ff(src, dst, af):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af + ",aresample=24000", "-ac", "1", dst], check=True)
def rd(p):
    w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
def wr(p, x):
    w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
def layer(parts, dst):   # [(file, offset_s, gain)]
    xs = [(rd(f), int(o * 24000), g) for f, o, g in parts]; n = max(len(x) + o for x, o, g in xs); y = np.zeros(n)
    for x, o, g in xs: y[o:o + len(x)] += x * g
    wr(dst, y / max(1e-6, np.abs(y).max()) * 0.9)
OLD = "rubberband=pitch=0.9:tempo=0.88:formant=preserved,vibrato=f=6:d=0.18,highpass=f=90"
def up(st): return f"rubberband=pitch={2 ** (st / 12):.4f}"
R = lambda k: f"{raw}/k_{k}.wav"; O = lambda k: f"{out}/{k}.wav"
for k in ("L1-01", "L1-03", "R1-01"): ff(R(k), O(k), OLD)                 # grandpa (Gacrux, aged)
ff(R("Z1-02"), O("L1-02"), up(3))                                         # child Viko (Zephyr +3 st)
ff(R("R1-02"), "/tmp/_t.wav", up(2)); os.replace("/tmp/_t.wav", O("R1-02"))  # teen Viko (Puck +2 st)
for k, st in (("L1-07a", 3), ("L1-07b", 6), ("L1-07c", 4)): ff(R(k), f"/tmp/_{k}.wav", up(st))
layer([("/tmp/_L1-07a.wav", 0, 1.0), ("/tmp/_L1-07b.wav", 0.12, 0.85), ("/tmp/_L1-07c.wav", 0.25, 0.85)], O("L1-07"))
layer([(R("R1-05a"), 0, 1.0), (R("R1-05b"), 0.45, 0.9)], O("R1-05"))      # two women gasp, one later
for k in ("L1-04", "L1-05", "L1-06", "L1-08", "L1-09", "L1-10", "R1-06", "R1-07", "R1-10"):
    ff(R(k), O(k), "anull")
dur = {os.path.splitext(f)[0]: wave.open(f"{out}/{f}").getnframes() / 24000 for f in os.listdir(out) if f.endswith(".wav")}
json.dump(dur, open(f"{out}/../voice_dur.json", "w"), indent=1); print(dur)
