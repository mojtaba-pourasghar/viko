import sys,wave,numpy as np
for f in sys.argv[1:]:
    w=wave.open(f); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.
    fs=[]; n=int(.04*sr)
    for i in range(0,len(x)-n,n//2):
        s=x[i:i+n]
        if np.sqrt((s**2).mean())<0.03: continue
        s=s-s.mean(); c=np.correlate(s,s,'full')[n-1:]
        lo,hi=int(sr/400),int(sr/70); k=lo+np.argmax(c[lo:hi])
        if c[k]>0.4*c[0]: fs.append(sr/k)
    print(f.split('/')[-1], 'medianF0=%.0f Hz'%np.median(fs) if fs else 'n/a', 'dur=%.1f'%(len(x)/sr))
