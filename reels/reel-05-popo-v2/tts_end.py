import json,os,sys,base64,urllib.request,io,wave,struct,time
keys=os.environ['GK'].split(',');L=json.load(open(sys.argv[1]))
only=sys.argv[2:] 
def call(item,ki):
    body={"contents":[{"parts":[{"text":item['t']}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":item['v']}}}}}
    req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-tts:generateContent?key={keys[ki]}",data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    r=json.load(urllib.request.urlopen(req,timeout=120))
    p=r['candidates'][0]['content']['parts'][0]['inlineData'];return p['mimeType'],base64.b64decode(p['data'])
ki=0
for it in L:
    if only and it['id'] not in only: continue
    for a in range(12):
        try: mt,d=call(it,ki);break
        except Exception as e:
            print('err',it['id'],ki,str(e)[:100]);ki=(ki+1)%len(keys);time.sleep(3)
    else: continue
    # strip: if data contains RIFF, parse inner wav; take only 'data' chunk
    if d[:4]==b'RIFF':
        i=12;pcm=None;sr=24000
        while i+8<=len(d):
            cid=d[i:i+4];sz=struct.unpack('<I',d[i+4:i+8])[0]
            if cid==b'fmt ':sr=struct.unpack('<I',d[i+12:i+16])[0]
            if cid==b'data':pcm=d[i+8:i+8+sz];break
            i+=8+sz+(sz&1)
    else:
        pcm=d;sr=int(mt.split('rate=')[1].split(';')[0]) if 'rate=' in mt else 24000
    pcm=pcm[:len(pcm)//2*2]
    w=wave.open(f'rawe/{it["id"]}.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(pcm);w.close()
    print('ok',it['id'],mt,len(d),len(pcm)/2/sr)
