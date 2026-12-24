"""Resumo curto: python medir.py x.wav ..."""
import sys,soundfile as sf,numpy as np
for a in sys.argv[1:]:
    x,sr=sf.read(a);m=x.mean(1);P=np.abs(np.fft.rfft(m))**2;f=np.fft.rfftfreq(len(m),1/sr);h=2*sr
    r=lambda s:20*np.log10(np.sqrt((s**2).mean())+1e-9)
    l=np.array([r(m[i:i+h]) for i in range(0,len(m)-h,h)]);d=np.diff(l);z=[round(i/2,1) for i in range(int(len(m)/sr*2)) if r(m[i*sr//2:(i+1)*sr//2])<-55]
    print(a.split('/')[-1],f'{len(m)/sr:.0f}s graves {100*P[f<150].sum()/P.sum():.0f}% agudos {100*P[f>4000].sum()/P.sum():.1f}% min {l.min():.0f}','10s:',[round(r(m[i:i+10*sr])) for i in range(0,len(m)-5*sr,10*sr)],'subidas',[(f'{(i+1)*2//60}:{(i+1)*2%60:02d}',round(float(d[i]),1)) for i in np.argsort(-d)[:2]],'silencio',z)
