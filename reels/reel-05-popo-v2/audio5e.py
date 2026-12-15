import numpy as np,json,subprocess,wave
SR=48000;J=json.load(open('cues_e.json'));T=J['T'];N=int(T*SR);V=J['V']
def load(f,ss=0,ch=2,t=None):
    a=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f,'-f','f32le','-ac',str(ch),'-ar',str(SR),'-']
    return np.frombuffer(subprocess.run(a,capture_output=True).stdout,dtype=np.float32).reshape(-1,ch).copy()
def place(buf,x,t,g=1.0):
    s=int(t*SR)
    if s>=len(buf):return
    n=min(len(x),len(buf)-s);buf[s:s+n]+=x[:n]*g
def fade(x,fi=.01,fo=.03):
    a=np.ones(len(x));i=int(fi*SR);o=int(fo*SR);a[:i]=np.linspace(0,1,i);a[-o:]=np.linspace(1,0,o);return x*a[:,None]
vo=np.zeros((N,2),np.float32)
for k,t in V.items():
    f=f'vce/{k}.wav' if k.startswith('e') else f'vc/{k}.wav'
    v=load(f,t=J.get('CUT',{}).get(k));v=v/np.abs(v).max()*0.9;place(vo,fade(v),t)
# music A: original start up to the stop (record scratch), music B: resumes from the drop
SA=J['STOP'];m=load('fsm/696111.mp3',ss=J['MOFF'])[:int((SA-J['MDEL'])*SR)];m=fade(m,.03,.06)
mus=np.zeros((N,2),np.float32);place(mus,m,J['MDEL'])
tt=np.arange(N)/SR;gE=np.interp(tt,[0,30.3,30.7,99],[1.5,1.5,1.0,1.0]).astype(np.float32);mus*=gE[:,None]
mb=load('fsm/696111.mp3',ss=J['MB_OFF'])[:N-int(J['MB_AT']*SR)];a=np.ones(len(mb));fo=int(2.5*SR);a[-fo:]=np.linspace(1,0,fo)**1.5;fi=int(.02*SR);a[:fi]=np.linspace(0,1,fi)
mus2=np.zeros((N,2),np.float32);place(mus2,mb*a[:,None],J['MB_AT']);mus+=mus2
env=np.abs(vo).max(1);k=int(.05*SR);env=np.convolve(env,np.ones(k)/k,'same')
act=(env>0.01).astype(float);k2=int(.3*SR);act=np.convolve(act,np.ones(k2)/k2,'same');act=np.clip(act*1.6,0,1)
duck=1-0.55*act
fx=np.zeros((N,2),np.float32);cache={}
for t,n,v in J['C']:
    if n not in cache:cache[n]=load(f'sfx/{n}.mp3')
    x=cache[n];pk=np.abs(x).max() or 1;place(fx,x/pk*0.5,t,v)
mpk=np.sqrt((mus[:int(30*SR)]**2).mean())
mix=vo*1.0+mus*(0.075/mpk)*duck[:,None]+fx*0.55*(1-0.45*act)[:,None]
pk=np.abs(mix).max();mix=np.tanh(mix/max(1,pk/1.0)*1.1)/np.tanh(1.1)*0.95
w=wave.open('mix5e.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes());w.close()
print('ok',T,pk,mpk)
