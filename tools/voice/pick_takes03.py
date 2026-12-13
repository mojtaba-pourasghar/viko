#!/usr/bin/env python3
"""Pick the best of 2 TTS takes per line for ep1 part 3.
Score = letter similarity of the ASR transcript (asked WITH FULL DIACRITICS, tools/voice/check_line.py) to the
diacritized TTS text + 0.5 x similarity of the vowel marks, minus Dari accent / English penalties.
usage: pick_takes03.py reel03-tts-text.tsv takes_ids.txt stt_dir picks.tsv
takes_ids.txt lists every take base id that was generated (e.g. V01, P01a, K01b) one per line."""
import sys, re, difflib
tts, ids, sttd, outp = sys.argv[1:5]
DI = "ً-ْ"
clean = lambda s: s.replace("ي", "ی").replace("ك", "ک").replace("ٰ", "")
plain = lambda s: re.sub(rf"[\s‌{DI}\.\!\?\،,؟…\-:\"«»\[\]a-zA-Z]", "", clean(s))
marks = lambda s: "".join(c for c in clean(s) if "ً" <= c <= "ْ")
TEXT = {}
for l in open(tts, encoding="utf8"):
    if l.strip(): k, t = l.rstrip("\n").split("\t")[:2]; TEXT[k] = re.sub(r"\[[^\]]*\]", "", t)
def score(k, text):
    try: t = open(f"{sttd}/{k}.txt", encoding="utf8").read().strip()
    except FileNotFoundError: return None, ""
    if not t: return None, ""
    tr = t.splitlines()[0]
    sim = difflib.SequenceMatcher(None, plain(tr), plain(text)).ratio()
    dm = difflib.SequenceMatcher(None, marks(tr), marks(text)).ratio()
    return sim + 0.5 * dm - 0.25 * ("dari" in t.lower()) - 0.4 * bool(re.search(r"ENGLISH:\s*yes", t, re.I)), tr
APPROVED = {"V05": "a",  # b is cut off mid-word
            "S01": "b", "C02": "b", "K02": "a", "Z07": "a", "V13": "b", "V20": "b"}  # user-approved 6-line sample
out = []
for k in [x.strip() for x in open(ids) if x.strip()]:
    text = TEXT[re.sub(r"[ab]$", "", k) if k not in TEXT else k]
    sa, ta = score(k + "_a", text); sb, tb = score(k + "_b", text)
    if sa is None and sb is None: pick, why = "b", "NOT CHECKED (STT quota)"
    elif sb is None: pick, why = "a", f"a={sa:.2f} (b not checked)"
    elif sa is None: pick, why = "b", f"b={sb:.2f} (a not checked)"
    else: pick, why = ("a" if sa > sb + 0.02 else "b"), f"a={sa:.2f} b={sb:.2f}"
    if k in APPROVED: pick, why = APPROVED[k], "forced (approved sample / cut-off take)"
    out.append(f"{k}\t{pick}\t{why}\t{ta if pick == 'a' else tb}")
open(outp, "w", encoding="utf8").write("\n".join(out) + "\n")
print("\n".join(out))
