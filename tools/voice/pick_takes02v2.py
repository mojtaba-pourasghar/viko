#!/usr/bin/env python3
"""Pick the best of 2 TTS takes per line for ep1 part 2 v2: ASR transcript (tools/voice/check_line.py, Gemini) vs script text,
Tehran accent, no English. Missing transcript = take is scored only if the other is missing too (then take _b).
usage: pick_takes02v2.py lines.tsv stt_dir picks.tsv     (lines.tsv: id, voice, mood, text)"""
import sys, re, difflib
lines, sttd, outp = sys.argv[1:4]
norm = lambda s: re.sub(r"[\s‌ً-ْ\.\!\?\،,؟!…\-:\"«»]", "", s).replace("ي", "ی").replace("ك", "ک")
def score(k, text):
    try: t = open(f"{sttd}/{k}.txt", encoding="utf8").read().strip()
    except FileNotFoundError: return None, ""
    if not t: return None, ""
    L = t.splitlines(); tr = L[0]
    sim = difflib.SequenceMatcher(None, norm(tr), norm(text)).ratio()
    s = sim - 0.25 * ("dari" in t.lower()) - 0.4 * bool(re.search(r"ENGLISH:\s*yes", t, re.I))
    return s, tr
APPROVED = {"V01": "b", "Z02": "b", "W05": "a", "W13": "b", "W21": "a", "W28": "b"}   # user-approved 6-line sample
out = []
for l in open(lines, encoding="utf8"):
    if not l.strip(): continue
    k, v, mood, text = l.rstrip("\n").split("\t")[:4]
    sa, ta = score(k + "_a", text); sb, tb = score(k + "_b", text)
    if sa is None and sb is None: pick, why = "b", "no transcript"
    elif sb is None: pick, why = "a", f"a={sa:.2f}"
    elif sa is None: pick, why = "b", f"b={sb:.2f}"
    else: pick, why = ("a" if sa > sb + 0.02 else "b"), f"a={sa:.2f} b={sb:.2f}"
    if k in APPROVED: pick, why = APPROVED[k], "approved sample"
    out.append(f"{k}\t{v}\t{pick}\t{why}\t{ta if pick == 'a' else tb}")
open(outp, "w", encoding="utf8").write("\n".join(out) + "\n")
print("\n".join(out))
