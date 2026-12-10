# Gemini TTS for one line. Key(s) come ONLY from the environment variable GK (space separated); never write keys to files.
# usage: GK="..." python3 tools/voice/tts.py gemini-3.8-flash-tts Umbriel out.wav "[tag] diacritized Persian text"
# usage: GK="k1 k2" python3 tts.py model voice out.wav "text"
import os,sys,json,base64,urllib.request,io,wave,time
model,voice,out,text=sys.argv[1:5]
keys=os.environ['GK'].split()
body={"contents":[{"parts":[{"text":text}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":voice}}}}}
for attempt in range(len(keys)*2):
    k=keys[(attempt+int(time.time()))%len(keys)]
    req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","x-goog-api-key":k})
    try:
        d=json.load(urllib.request.urlopen(req,timeout=180))
        p=d['candidates'][0]['content']['parts'][0]['inlineData']
        raw=base64.b64decode(p['data']); mime=p['mimeType']; break
    except urllib.error.HTTPError as e:
        print("err",e.code,e.read()[:200].decode(errors='ignore'),file=sys.stderr); time.sleep(3)
else: sys.exit(1)
if raw[:4]==b'RIFF':
    w=wave.open(io.BytesIO(raw)); pcm=w.readframes(w.getnframes()); sr=w.getframerate()
else:
    pcm=raw; sr=int(mime.split('rate=')[1].split(';')[0]) if 'rate=' in mime else 24000
o=wave.open(out,'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(pcm); o.close()
print(out, len(pcm)/2/sr, mime)
