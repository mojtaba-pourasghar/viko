#!/usr/bin/env python3
"""Reel 02 voices with Gemini TTS, split by silence. Key only from GEMINI_API_KEY. usage: voice_02.py OUTDIR"""
import os,sys,json,base64,wave,time,urllib.request
import numpy as np
sys.path.insert(0,os.path.dirname(__file__)); from voice import call
L=[
'دیشب هفت تا تَق شنیدی. درست شمردی؟ حالا درِ صندوق رو باز کن، آروم، آروم‌تر!',
'یه میمون کوچولو! ردِ پاها هم مالِ خودش بود.',
'زیر صندوق یه نقشه‌ست. پشتش نوشته:',
'کشتی، روز چهاردهم رد می‌شه. دیر برسی، رفته!',
'یهو، میمون نقشه رو می‌قاپه!',
'بدو! بدو!',
'یه پل طنابی، روی یه درّه‌ی گنده! فقط روی تخته‌های سالم پا بذار. چند تا سالمه؟ بشمار!',
'پنج تا!',
'قیییژ! طناب داره پاره می‌شه! یک، دو، سه، بپر!',
'میمونه فرار نمی‌کرد! داشت راه رو نشونت می‌داد.',
'طوفان برگشته! نقشه داره خیس می‌شه. کجا قایمش می‌کنی؟',
'توی بطری! درش رو هم سفت می‌بندی.',
'باید پرچم بزنی تا کشتی ببیندت. وسط این همه سبز و آبی، کدوم رنگ بهتر دیده می‌شه؟',
'قرمز!',
'نقشه می‌گه از غار رد شو. تَق، تَق، از همه طرف! یه عالمه چشم داره نگات می‌کنه.',
'درِ سنگی بسته‌ست. میمونا می‌زنن: تَق. تَق‌تَق. تَق‌تَق‌تَق. بعدی چند تاست؟',
'چهار تا!',
'آب دریا داره میاد بالا! چراغت داره خاموش می‌شه!',
'دنبال برقِ ردِ پاها برو!',
'سه، دو، یک، بیرون! یه نفس راحت بکش.',
'بوووق! کشتی اومده! پشت نقشه نوشته: قایقی رو بردار که نه قرمزه، نه سوراخ.',
'ولی یه سایه‌ی گنده داره دور قایقا می‌چرخه! کدوم قایق رو سوار می‌شی؟ و اون چیه زیر آب؟',
'جوابت رو کامنت کن!',
'جوابت رو بلند بگو و از خونواده‌ت هم بپرس!']
GROUPS={'N1':(0,8),'N2':(8,16),'N3':(16,24)}
LINES={g:[(f'n{i+1}',L[i]) for i in range(a,b)] for g,(a,b) in GROUPS.items()}
LINES['C']=[('c1','وای! تو بودی در می‌زدی؟!'),('c2','وایسا! کجا می‌بریش؟'),('c3','آب! نارگیل! پیداشون کردیم!'),('c4','همه‌ی خونواده‌تَن؟!')]
NAR=('Sulafat','a warm, lively, excited storyteller for children, full of suspense')
KID=('Puck','an excited eight-year-old child')
def split(a,n,sr=24000):
    hop=sr//100; on=np.array([np.sqrt(np.mean(a[i:i+hop]**2)) for i in range(0,len(a),hop)])>0.012
    runs=[];i=0
    while i<len(on):
        if on[i]:
            j=i
            while j<len(on) and on[j]: j+=1
            runs.append([i/100,j/100]); i=j
        else: i+=1
    runs=[r for r in runs if r[1]-r[0]>.04]
    gaps=sorted(range(len(runs)-1),key=lambda k:runs[k+1][0]-runs[k][1],reverse=True)
    cut=sorted(gaps[:n-1]); segs=[];s=0
    for k in cut+[len(runs)-1]: segs.append((runs[s][0],runs[k][1])); s=k+1
    small=runs[cut[0]+1][0]-runs[cut[0]][1] if cut else 0
    ins=min(runs[k+1][0]-runs[k][1] for k in cut); rest=max([runs[k+1][0]-runs[k][1] for k in gaps[n-1:]] or [0])
    return segs,ins,rest
if __name__=='__main__':
    out=sys.argv[1]
    for g,lines in LINES.items():
        f=f'{out}/{g}.wav'
        if not os.path.exists(f):
            v,style=KID if g=='C' else NAR
            txt=(f"Read in colloquial Tehran Persian (Iranian accent, NOT Dari or Afghan), as {style}. "
                 "Read each block once and leave a full 3 second silence between blocks.\n\n"+"\n\n[long pause]\n\n".join(t for _,t in lines))
            body={'contents':[{'parts':[{'text':txt}]}],'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':v}}}}}
            for model in ('gemini-3.8-flash-tts','gemini-3.1-flash-tts-preview','gemini-2.5-flash-preview-tts'):
                try:
                    d=call(model,body); p=base64.b64decode(d['candidates'][0]['content']['parts'][0]['inlineData']['data']); break
                except urllib.error.HTTPError as x: print(model,x.code,x.read()[:200].decode())
                except (KeyError,IndexError,OSError) as x: print(model,'error',x)
            else: print('NO VOICE',g); continue
            w=wave.open(f,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(p);w.close()
            print(g,model,flush=True); time.sleep(20)
        w=wave.open(f); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
        segs,ins,rest=split(a,len(lines))
        json.dump(segs,open(f'{out}/{g}.json','w'))
        print(g,'min cut gap',round(ins,2),'max inner gap',round(rest,2),[round(y-x,1) for x,y in segs])
