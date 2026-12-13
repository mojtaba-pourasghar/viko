#!/usr/bin/env python3
"""Reel 01 voices with Gemini TTS. Key only from GEMINI_API_KEY. usage: voice.py OUTDIR"""
import os,sys,json,base64,wave,time,urllib.request
LINES={
'N':[('n1','ساعت نُهِ شبه. طوفان، قایقِ تو رو با خودش می‌بره!'),
('n2','چشمات رو که باز می‌کنی، وسط یه جزیره‌ی خالی هستی.'),
('n3','یه بطری پیدا می‌کنی. توش نوشته:'),
('n4','اگه صندوق تَق‌تَق کرد، اول خوب بشمار!'),
('n5','ببین چی داری: شیش جرعه آب، که یکی‌ش رو خوردی. سه تا نارگیل. و یه چراغ‌قوه.'),
('n6','بارون می‌گیره! تو آب بارون رو با چی جمع می‌کنی؟'),
('n7','با یه برگ بزرگ و یه پوسته‌ی نارگیل!'),
('n8','با سنگا، بزرگ می‌نویسی: کمک! که از آسمون دیده بشه.'),
('n9','شب که می‌شه، یه عالمه ردِ پای کوچیک برق می‌زنه.'),
('n10','ردِ پاها می‌رسن به یه صندوق قدیمی.'),
('n11','یادت باشه... بشمار!'),
('n12','تو چند تا تَق شمردی؟ درِ صندوق رو باز می‌کنی؟ جوابت رو کامنت کن!'),
('n13','تو چند تا تَق شمردی؟ درِ صندوق رو باز می‌کنی؟ جوابت رو بلند بگو و از خونواده‌ت هم بپرس!')],
'C':[('c1','اینا دیگه ردِ پای کیه؟'),('c2','کسی اون توئه؟')]}
VOICE={'N':('Sulafat','a warm, lively storyteller for children, a little suspenseful'),
       'C':('Puck','a curious eight-year-old child, slightly nervous')}
def call(model,body):
    r=urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',json.dumps(body).encode(),
        {'x-goog-api-key':os.environ['GEMINI_API_KEY'],'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r,timeout=300))
if __name__=='__main__':
    out=sys.argv[1]
    for s,(v,style) in VOICE.items():
        f=f'{out}/{s}.wav'
        if os.path.exists(f): continue
        txt=(f"Read in colloquial Tehran Persian (Iranian accent, NOT Dari or Afghan), as {style}. "
             "Read each numbered block once, never say the numbers, and leave a full 2 second silence between blocks.\n\n"
             +"\n\n[long pause]\n\n".join(t for _,t in LINES[s]))
        body={'contents':[{'parts':[{'text':txt}]}],'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':v}}}}}
        for model in ('gemini-3.8-flash-tts','gemini-3.1-flash-tts-preview','gemini-2.5-flash-preview-tts'):
            try:
                d=call(model,body); p=base64.b64decode(d['candidates'][0]['content']['parts'][0]['inlineData']['data']); break
            except urllib.error.HTTPError as x: print(model,x.code,x.read()[:300].decode()); 
            except (KeyError,IndexError): print(model,'no audio',str(d)[:300])
        else: sys.exit('no voice model worked')
        w=wave.open(f,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(p);w.close()
        print(s,model,round(len(p)/48000,1),'s'); time.sleep(20)
