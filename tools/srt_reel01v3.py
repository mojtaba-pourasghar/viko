#!/usr/bin/env python3
"""Write output/episode-01/reel-01.srt from the subtitle table in tools/reel01v3.py (same timing as burned-in subs)."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import reel01v3 as R
def ts(x):
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"
items = sorted((R.VO[k][0], R.VO[k][1], k) for k in R.SUB)
out = []
for n, (sh, off, k) in enumerate(items, 1):
    t0 = float(R.START[sh - 1] + off); t1 = t0 + max(1.2, R.VDUR.get(k, 1.5) + 0.4)
    t1 = min(t1, R.TOTAL)
    out.append(f"{n}\n{ts(t0)} --> {ts(t1)}\n" + "\n".join(R.SUB[k]) + "\n")
open(sys.argv[1] if len(sys.argv) > 1 else "output/episode-01/reel-01.srt", "w").write("\n".join(out))
print(len(out), "cues")
