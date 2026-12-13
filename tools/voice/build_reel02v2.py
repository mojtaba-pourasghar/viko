#!/usr/bin/env python3
"""v2 (rebuild): picked takes (tools/voice/reel02v2-picks.tsv from pick_takes02v2.py; 2 takes per line, Tehrani dubbing
direction prompt on gemini-3.1-flash-tts-preview / gemini-2.5-flash-preview-tts) -> final per-line voice files.
Zago = Alnilam (he talks now). Raw Gemini TTS takes -> final per-line voice files for ep1 part 2
+ timing.json (duration + 30 fps speech envelope, used by tools/reel02.py for gestures/subtitles).
Viko = Umbriel, Mr Vulture = Orus, Mrs Vulture = Kore, old cactus = Charon (slightly aged: lower, slower, light tremble),
mirage city = Fenrir lowered (big booming city voice) with a wide shimmering echo. W11 = Orus + Kore shouting together (layered).
Long pauses inside a take are capped at 0.35 s and every line is sped up 8 % (fast Kotlas pace; the old cactus keeps his slower tempo).
usage: build_reel02v2.py raw_dir out_dir timing.json   (raw_dir holds <id>_a.wav / <id>_b.wav)"""
import sys, os, subprocess, json, wave
import numpy as np
raw, out, tj = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
SR = 24000
TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,"
        "silenceremove=stop_periods=-1:stop_duration=0.35:stop_threshold=-40dB")
def ff(src, dst, af="anull"):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", f"{TRIM},{af},aresample={SR}", "-ac", "1", dst], check=True)
def rd(p):
    w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
def wr(p, x):
    w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
def layer(parts, dst):
    xs = [(rd(f), int(o * SR), g) for f, o, g in parts]; n = max(len(x) + o for x, o, g in xs); y = np.zeros(n)
    for x, o, g in xs: y[o:o + len(x)] += x * g
    wr(dst, y / max(1e-6, np.abs(y).max()) * 0.9)
OLD = "highpass=f=70,rubberband=pitch=0.93:tempo=0.95:formant=preserved,vibrato=f=5:d=0.1"   # highpass FIRST (after vibrato it outputs silence)
FAST = "atempo=1.08"
MIR = "rubberband=pitch=0.87:formant=preserved,aecho=0.8:0.6:120|260:0.4|0.22,chorus=0.6:0.8:40:0.3:0.25:2,volume=0.95"
PK = {l.split("\t")[0]: l.split("\t")[2] for l in open(os.path.join(os.path.dirname(__file__), "reel02v2-picks.tsv"), encoding="utf8") if l.strip()}
R = lambda k: f"{raw}/{k}_{PK[k]}.wav"; O = lambda k: f"{out}/{k}.wav"
spk = {l.split("\t")[0]: l.split("\t")[1] for l in open(os.path.join(os.path.dirname(__file__), "reel02v2-lines.tsv"), encoding="utf8") if l.strip()}
for k, v in spk.items():
    if k in ("W11a", "W11b"): continue
    ff(R(k), O(k), OLD if v == "Charon" else (FAST + "," + MIR) if v == "Fenrir" else FAST)
ff(R("W11a"), "/tmp/_r2v2_11a.wav", FAST); ff(R("W11b"), "/tmp/_r2v2_11b.wav", FAST)
layer([("/tmp/_r2v2_11a.wav", 0, 1.0), ("/tmp/_r2v2_11b.wav", 0.06, 0.95)], O("W11"))
dur, env = {}, {}
for f in sorted(os.listdir(out)):
    if not f.endswith(".wav"): continue
    k = f[:-4]; x = rd(f"{out}/{f}"); dur[k] = len(x) / SR
    hop = SR // 30; r = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2) + 1e-12) for i in range(0, len(x), hop)])
    env[k] = [round(float(v), 3) for v in np.clip(r / (np.percentile(r, 95) + 1e-6), 0, 1)]
json.dump({"dur": dur, "env": env}, open(tj, "w"))
print({k: round(v, 2) for k, v in dur.items()}, round(sum(dur.values()), 1))
for k in env:
    x = rd(f"{out}/{k}.wav"); r = float(np.sqrt(np.mean(x ** 2)))
    assert 0.005 < r < 0.5 and np.isfinite(x).all(), f"bad voice file {k}: rms {r:.4f}"
print("all lines audible")
