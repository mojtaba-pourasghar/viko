# -*- coding: utf-8 -*-
import sys, os, csv
sys.path.insert(0, os.path.dirname(__file__))
import ep01_data as D
ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
def tc(t):
    m, s = divmod(t, 60); return f"{int(m)}:{s:04.1f}"
def sec_for(reel, n):
    cur = None
    for s in D.SECTIONS[reel]:
        if s[0] <= n: cur = s
    return cur
GEN = {"ویکو":"مرد جوان","ویکوی کودک":"پسربچه","پدربزرگ":"مرد پیر","خانم نانوا":"زن میان‌سال","بچه‌ها":"کودکان","ناخدا":"مرد درشت"}
warn = []
md = ["# قسمت ۱ — دکوپاژ و صداگذاری دقیق (نسخه‌ی ۳)", "",
 "> **مرجع اصلی تولید.** ۴ ریلز ۳ دقیقه‌ای (۱۲ دقیقه). هر نما با زمان شروع، مدت، دوربین، پس‌زمینه، حرکت، گفتار (با جنس صدا و احساس و نحوه‌ی اجرا)، واکنش‌های صوتی، افکت، محیط و موسیقی.",
 "> فیلمنامه‌ی ادبی: `02-episode-01-script.md`. اگر تفاوتی بود، این سند و `voice-lines-v3.csv` مبنا هستند.", "",
 "## ۱. صداپیشه‌ها (Google AI Studio، مدل `gemini-3.8-flash-tts`)", "",
 "همه‌ی صداها باید **کاملاً از هم جدا شنیده شوند** (زن، مرد، پیر، کودک). صدای کاندید را قبل از قفل‌کردن با یک خط امتحان کن؛ صدای ویکو و خانم نانوا قبلاً قفل شده است.", "",
 "| نقش | جنس/سن | صدا | رنگ صدا | ساز موسیقی |", "|---|---|---|---|---|"]
for k, role, g, voice, color, inst in D.CAST:
    md.append(f"| {role} | {g} | {voice} | {color} | {inst} |")
md += ["", "**بدون راوی.** سریال راوی ندارد؛ تمام «صداگذاری» روی دهان شخصیت‌ها یا واکنش‌های صوتی آن‌هاست. زاگو تا قسمت ۱۹ هیچ کلمه‌ای نمی‌گوید.", "",
 "## ۲. لایه‌های صدا و میکس", "",
 "1. گفتار (بالاترین)، ۲. واکنش‌های صوتی (نفس، جیغ، خنده)، ۳. افکت، ۴. محیط (bed)، ۵. موسیقی.",
 "- هنگام گفتار: موسیقی ‎−10 dB و محیط ‎−5 dB پایین می‌رود (ducking با ۱۰۰ میلی‌ثانیه حمله و ۳۰۰ میلی‌ثانیه رهایی).",
 "- بلندی نهایی هر ریلز: ‎−14 LUFS، اوج ‎−1.5 dB. هیچ برش یا اعوجاج.",
 "- **سکوت ابزار است:** قبل از قدم ویکو روی خط (ریلز ۱ نماهای ۵۱–۵۲)، ظهر دوئل (ریلز ۲ نمای ۱۹)، سیاهی (ریلز ۳ نماهای ۳۴–۳۵).",
 "- «بنگ!» همیشه کارتونی است (پاپِ اسباب‌بازی + سوت)، نه صدای تفنگ واقعی.",
 "- ریلز ۱ تا ۴ هر کدام ۱۷۵ تا ۱۸۵ ثانیه، ۱۰۸۰×۱۹۲۰، ۳۰ فریم.", ""]
rows = []
for reel in (1, 2, 3, 4):
    shots = D.R[reel]; t = 0.0; total = sum(s["d"] for s in shots)
    md += [f"---", "", f"## ریلز {reel} — مدت {total} ثانیه ({total//60}:{total%60:02d}) — {len(shots)} نما", ""]
    last = None
    for s in shots:
        sec = sec_for(reel, s["n"])
        if sec is not last:
            md += ["", f"### بخش «{sec[1]}»", f"- **محیط (bed):** {sec[2]}", f"- **موسیقی:** {sec[3]}", "",
                   "| # | شروع | ثانیه | نما | پس‌زمینه | تصویر و حرکت | گفتار / واکنش صوتی | افکت | موسیقی |", "|---|---|---|---|---|---|---|---|---|"]
            last = sec
        vcell = []; vt = 0.0
        for vid in s["v"]:
            if vid in D.LINES:
                r_, sh, who, voice, tts, fa, emo, how, est = D.LINES[vid]
                vcell.append(f"**{vid} {who} ({GEN.get(who,'')}، {voice}):** {fa} — {emo}؛ {how}")
                vt += est + 0.2
            else:
                who, g, snd, how, src = D.REACT[vid]
                vcell.append(f"{vid} {who} ({g}): {snd} — {how}")
        if vt and vt > s["d"] - 0.1: warn.append(f"ریلز {reel} نمای {s['n']}: گفتار {vt:.1f} ثانیه، نما {s['d']} ثانیه")
        md.append(f"| {s['n']} | {tc(t)} | {s['d']} | {s['cam']} | `{s['bg']}` | {s['act']} | {'<br>'.join(vcell) or '—'} | {s['sfx'] or '—'} | {s['mus'] or '—'} |")
        rows.append([reel, s["n"], f"{t:.1f}", s["d"], s["cam"], s["bg"], s["act"], " ".join(s["v"]), s["sfx"], s["mus"], sec[1], sec[2]])
        t += s["d"]
    md.append("")
with open(os.path.join(ROOT, "docs", "10-episode-01-shot-sound-sheet-v3.md"), "w", encoding="utf-8") as f: f.write("\n".join(md))
with open(os.path.join(ROOT, "output", "episode-01", "cue-sheet.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["ریلز","نما","شروع (ثانیه)","مدت","دوربین","پس‌زمینه","تصویر","گفتار و واکنش","افکت","موسیقی","بخش","محیط"]); w.writerows(rows)
# voice lines csv with absolute start
start = {}
for reel in (1,2,3,4):
    t = 0.0
    for s in D.R[reel]: start[(reel, s["n"])] = t; t += s["d"]
with open(os.path.join(ROOT, "output", "episode-01", "voice-lines-v3.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["id","نوع","ریلز","نما","شروع در ریلز (ثانیه)","شخصیت","جنس/سن","صدا","متن","متن TTS (اعراب‌گذاری‌شده)","احساس","نحوه‌ی اجرا","مدت تقریبی"])
    for lid, (r_, sh, who, voice, tts, fa, emo, how, est) in D.LINES.items():
        w.writerow([lid,"گفتار",r_,sh,f"{start[(r_,sh)]:.1f}",who,GEN.get(who,""),voice,fa,tts,emo,how,est])
    for rid, (who, g, snd, how, src) in D.REACT.items():
        r_ = int(rid[1]); shot = next((s["n"] for s in D.R[r_] if rid in s["v"]), "")
        w.writerow([rid,"واکنش صوتی",r_,shot,f"{start.get((r_,shot),0):.1f}" if shot!="" else "",who,g,src,"",snd,"",how,""])
with open(os.path.join(ROOT, "tools", "voice", "ep01-lines.tsv"), "w", encoding="utf-8", newline="") as f:
    for lid, (r_, sh, who, voice, tts, fa, emo, how, est) in D.LINES.items(): f.write(f"{lid}\t{voice}\t{tts}\n")
print("warnings:"); print("\n".join(warn) or "none")
for reel in (1,2,3,4): print(reel, len(D.R[reel]), sum(s["d"] for s in D.R[reel]))
used = {v for r in D.R.values() for s in r for v in s["v"]}
print("unused:", [k for k in list(D.LINES)+list(D.REACT) if k not in used])
