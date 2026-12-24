"""Corta a direção lida em voz alta, escolhe a melhor leitura do fim e abre as pausas do roteiro.
Uso: voz_amostra.py bruto-a.wav bruto-a.json pasta/  -> voz.wav (48 kHz) + voz.json (tempos já no vídeo)"""
import sys,json,numpy as np,wave,os
from scipy.signal import resample_poly
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/..')
src,pal,out=sys.argv[1:4]
w=wave.open(src);r=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;W=json.load(open(pal))
def quieto(a,b):
    k=int(.03*r);t=np.arange(int(a*r),int(b*r)-k,k//3);return (t[int(np.argmin([np.sum(x[i:i+k]**2) for i in t]))]+k//2)/r
# (de, até, pausa acrescentada depois)
L=[(quieto(71.16,71.40),quieto(81.48,82.05),.70),(None,quieto(105.5,105.85),1.15),(None,quieto(131.25,131.62),5.25),(None,quieto(183.45,184.0),0.),(quieto(198.1,198.75),quieto(206.35,207.0),1.15),(None,quieto(212.75,213.4) if len(x)/r>213.4 else len(x)/r,3.6)]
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
