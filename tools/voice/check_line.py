# Ask a Gemini text model to transcribe/judge an audio line. Keys from env GK only.
# GK=... python3 stt.py file.wav "question"
import os,sys,json,base64,urllib.request,time
f,q=sys.argv[1],sys.argv[2]
keys=os.environ['GK'].split()
body={"contents":[{"parts":[{"inlineData":{"mimeType":os.environ.get("MT","audio/wav"),"data":base64.b64encode(open(f,'rb').read()).decode()}},{"text":q}]}]}
for i,k in enumerate(keys):
    try:
        req=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/"+os.environ.get("JM","gemini-3.5-flash")+":generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","x-goog-api-key":k})
        d=json.load(urllib.request.urlopen(req,timeout=120)); print(d['candidates'][0]['content']['parts'][0]['text']); break
    except urllib.error.HTTPError as e: print("err",e.code,file=sys.stderr)
