"""Corta a direção lida em voz alta, abre as pausas do roteiro.
Uso: voz_amostra.py bruto-a.wav bruto-a.json pasta/  -> voz.wav (48 kHz) + voz.json (tempos já no vídeo)"""
import sys,json,numpy as np,wave,os
from scipy.signal import resample_poly
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/..')
src,pal,out=sys.argv[1:4]
w=wave.open(src);r=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;W=json.load(open(pal))
def quieto(a,b):
    k=int(.03*r);t=np.arange(int(a*r),int(b*r)-k,k//3);return (t[int(np.argmin([np.sum(x[i:i+k]**2) for i in t]))]+k//2)/r
# (de, até, pausa acrescentada depois)
L=[(quieto(71.75,72.15),quieto(75.2,75.85),.35),(None,quieto(80.95,81.45),1.05),(None,quieto(96.6,97.05),.35),(None,quieto(105.35,105.85),1.15),(None,quieto(126.05,126.42),.25),(None,quieto(137.5,138.05),.75),(None,quieto(140.85,141.35),.75),(None,quieto(158.95,159.45),1.1),(None,quieto(176.45,176.85),.45),(None,len(x)/r,2.6)]
y=[];m=[];tt=0.;ant=0
for a,b,p in L:
    a=ant if a is None else a;s=x[int(a*r):int(b*r)].copy();f=int(.008*r);s[:f]*=np.linspace(0,1,f);s[-f:]*=np.linspace(1,0,f);m.append((a,b,tt));y+=[s,np.zeros(int(p*r),np.float32)];tt+=(len(s)+int(p*r))/r;ant=b
V=[]
for q,a,b in W:
    for A,B,o in m:
        if A-.03<=a<B-.02:V.append((q,round(max(0,o+a-A),2),round(o+min(b,B)-A,2)));break
y=np.concatenate(y);y=resample_poly(y,48000//r if 48000%r==0 else 2,1);y*=.9/abs(y).max()
o=wave.open(out+'/voz.wav','wb');o.setparams((1,2,48000,0,'NONE',''));o.writeframes((y*32767).astype(np.int16).tobytes());json.dump(V,open(out+'/voz.json','w'),ensure_ascii=False)
print('dur',len(y)/48000);print(' '.join(f'{q}@{a:.2f}' for q,a,b in V))
