#!/usr/bin/env python3
"""Write the SRT of ep1 part 3 v2 from tools/reel03v2.py (same timing as the burned-in subtitles)."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import reel03v2 as R
def ts(x):
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"
cues = sorted((R.LS[k], k) for k in R.LINES if k in R.LS)
nxt = [c[0] - 0.07 for c in cues[1:]] + [R.TOTAL + 0.05]
out = [f"{n}\n{ts(t0 - 0.05)} --> {ts(min(R.TOTAL, t0 + R.VD[k] + 0.3, nxt[n - 1]))}\n{R.SPK[R.LINES[k][0]][0]}: " + "\n".join(R.LINES[k][1]) + "\n"
       for n, (t0, k) in enumerate(cues, 1)]
open(sys.argv[1], "w").write("\n".join(out)); print(len(out), "cues")
