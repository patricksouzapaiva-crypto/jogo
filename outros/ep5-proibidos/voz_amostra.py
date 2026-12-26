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
P=[(71.6,72.1,.35),(74.0,74.5,1.2),(79.0,79.4,.2),(86.3,86.68,.12),(90.1,90.56,.12),(95.85,96.34,.6),(98.6,99.08,1.45),(103.65,104.28,.75),(117.2,118.0,.5),(124.6,125.18,.35),(127.5,128.02,.45),(136.3,136.94,.1),(141.8,142.28,.35),(148.3,148.68,.1),(151.0,151.62,.45),(152.5,153.1,.4),(155.05,155.74,1.25),(156.6,157.14,.35),(163.2,164.02,.35),(168.95,169.76,.45),(172.8,173.32,.5)]
L=[];a=quieto(68.55,69.6)
for p,q,z in P:b=quieto(p,q);L.append((a,b,z));a=None
L.append((None,len(x)/r,2.0))
y=[];m=[];tt=0.;ant=0
for a,b,p in L:
    a=ant if a is None else a;s=x[int(a*r):int(b*r)].copy();f=int(.008*r);s[:f]*=np.linspace(0,1,f);s[-f:]*=np.linspace(1,0,f);m.append((a,b,tt));y+=[s,np.zeros(int(p*r),np.float32)];tt+=(len(s)+int(p*r))/r;ant=b
V=[]
for q,a,b in W:
    for A,B,o in m:
        if A-.75<=a<B-.02:V.append((q,round(max(0,o+a-A),2),round(o+min(b,B)-A,2)));break
y=np.concatenate(y);y=resample_poly(y,48000//r if 48000%r==0 else 2,1);y*=.9/abs(y).max()
o=wave.open(out+'/voz.wav','wb');o.setparams((1,2,48000,0,'NONE',''));o.writeframes((y*32767).astype(np.int16).tobytes());json.dump(V,open(out+'/voz.json','w'),ensure_ascii=False)
print('dur',len(y)/48000);print(' '.join(f'{q}@{a:.2f}' for q,a,b in V))
