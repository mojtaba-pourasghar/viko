#!/usr/bin/env python3
"""Reel 03 voices with Gemini TTS, split by silence. Key only from GEMINI_API_KEY. usage: voice_03.py OUTDIR"""
import os,sys,json,base64,wave,time,re,urllib.request
import numpy as np
sys.path.insert(0,os.path.dirname(__file__)); from voice import call
N=['نه قرمز، نه سوراخ! پس زرد! درست گفتی؟ بپر توش!','آب داره می‌لرزه! سایه داره میاد بالا!',
'نهنگه داره گریه می‌کنه. دُمش تو تور گیر کرده. چند تا گره باید باز کنی؟ بشمار!','چهار تا!',
'آزاد شد! برات یه سبد نارگیل و آب هُل می‌ده جلو.','مِه همه‌جا رو گرفت. کشتی گم شد!','گوش کن! نهنگ سه بار فواره می‌زنه، یعنی: دنبالم بیا.',
'چراغت خاموش شد!','پرنورترین ستاره کدومه؟','همون! برو طرفش.','فانوس! داره چشمک می‌زنه: یکی، دوتا. یکی، دوتا. بعدی چند تاست؟','یکی!',
'رسیدی به کشتی! رنگ پله‌ها: قرمز، زرد، قرمز، زرد. پله‌ی بعدی چه رنگیه؟','قرمز! برو بالا!',
'میمونه جزیره رو نشون می‌ده. خونه‌ش اونجاست، پیش خونواده‌ش.','یه صدف کوچیک می‌ذاره کف دستت. یعنی: یادت نره منو!',
'روز بیست و یکم! رسیدی خونه!','شب، صدف رو می‌ذاری کنار گوشِت. تَق، تَق‌تَق. دوستت داره سلام می‌کنه.',
'اگه تو بودی، اسم میمون رو چی می‌ذاشتی؟','برامون کامنت کن!','اسمش رو بلند بگو و از خونواده‌ت هم بپرس چی دوست دارن!']
C=['وااای! یه نهنگه!','ممنون رفیق!','حالا از کجا راه رو پیدا کنم؟','تو نمیای؟','مامان! بابا! من اومدم!']
GROUPS={'N1':['n1','n2','n3','n4'],'N2':[f'n{i}' for i in range(8,15)],'N3':[f'n{i}' for i in range(15,20)],'N4':['n5','n6','n7','n20','n21'],'C':[f'c{i}' for i in range(1,6)]}
TEXT={**{f'n{i+1}':t for i,t in enumerate(N)},**{f'c{i+1}':t for i,t in enumerate(C)}}
def runs_of(a):
    on=np.array([np.sqrt(np.mean(a[i:i+240]**2)) for i in range(0,len(a),240)])>0.012
    r=[];i=0
    while i<len(on):
        if on[i]:
            j=i
            while j<len(on) and on[j]: j+=1
            if r and i/100-r[-1][1]<.22: r[-1][1]=j/100
            else: r.append([i/100,j/100])
            i=j
        else: i+=1
    return [x for x in r if x[1]-x[0]>.08]
def split(a,ids):
    r=runs_of(a); n=len(ids); m=len(r)
    ch=np.array([len(re.sub(r'[^\w]','',TEXT[i]))+4 for i in ids],float); exp=ch/ch.sum()*sum(y-x for x,y in r)
    best={(0,0):(0,[])}
    for k in range(n):
        for i in range(m):
            if (k,i) not in best: continue
            c0,path=best[(k,i)]
            for j in range(i,m):
                d=sum(y-x for x,y in r[i:j+1]); inner=sum(max(0,r[q+1][0]-r[q][1]-.5) for q in range(i,j))
                gap=r[j+1][0]-r[j][1] if j+1<m else 1
                c=c0+((d-exp[k])/(exp[k]+.8))**2+inner*.5-min(gap,3.5)*.7
                if (k+1,j+1) not in best or c<best[(k+1,j+1)][0]: best[(k+1,j+1)]=(c,path+[(r[i][0],r[j][1])])
    return best[(n,m)][1],r
if __name__=='__main__':
    out=sys.argv[1]
    for g,ids in GROUPS.items():
        f=f'{out}/{g}.wav'
        if not os.path.exists(f):
            v,style=('Puck','an excited eight-year-old child') if g=='C' else ('Sulafat','a warm, lively storyteller for children, full of wonder')
            txt=(f"Read in colloquial Tehran Persian (Iranian accent, NOT Dari or Afghan), as {style}. "
                 "Read every block exactly once, skip none, and leave a full 3 second silence between blocks.\n\n"+"\n\n[long pause]\n\n".join(TEXT[i] for i in ids))
            body={'contents':[{'parts':[{'text':txt}]}],'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':v}}}}}
            for model in ('gemini-3.1-flash-tts-preview','gemini-3.8-flash-tts','gemini-2.5-flash-preview-tts'):
                try:
                    d=call(model,body); p=base64.b64decode(d['candidates'][0]['content']['parts'][0]['inlineData']['data']); break
                except urllib.error.HTTPError as x: print(model,x.code)
                except (KeyError,IndexError,OSError) as x: print(model,'error',x)
            else: print('NO VOICE',g); continue
            w=wave.open(f,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(p);w.close()
            print(g,model,flush=True); time.sleep(25)
        w=wave.open(f); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
        segs,r=split(a,ids); json.dump(segs,open(f'{out}/{g}.json','w'))
        print(g,'dur',[round(y-x,1) for x,y in segs])
        print('  gaps',[(x,y,round(r[i+1][0]-y,1) if i+1<len(r) else 0) for i,(x,y) in enumerate(r)])
