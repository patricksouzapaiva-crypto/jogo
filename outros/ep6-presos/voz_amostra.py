"""Corta a direção lida em voz alta, abre as pausas do roteiro.
Uso: voz_amostra.py bruto-a.wav bruto-a.json pasta/  -> voz.wav (48 kHz) + voz.json (tempos já no vídeo)"""
import sys,json,numpy as np,wave,os
from scipy.signal import resample_poly
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/..')
src,pal,out=sys.argv[1:4]
w=wave.open(src);r=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;W=json.load(open(pal))
# trecho regravado (o texto original dizia que a dona foi presa): entra no lugar de 'A dona foi presa... foi junto.'
C0,C1=122.05,126.15;w2=wave.open(src.replace('bruto-a.','bruto-a2.'));x2=np.frombuffer(w2.readframes(w2.getnframes()),np.int16).astype(np.float32)/32768;W2=json.load(open(pal.replace('bruto-a.','bruto-a2.')))
def _rms(z):z=z[np.abs(z)>.02];return np.sqrt((z**2).mean())
D0,D1=83.25,90.45;tr=x2[int(D0*r):int(D1*r)]*(_rms(x[int(118*r):int(135*r)])/_rms(x2[int(D0*r):int(D1*r)]));dt=(D1-D0)-(C1-C0)
W=[q for q in W if q[2]<=C0+.1]+[[q,a-D0+C0,b-D0+C0] for q,a,b in W2 if a>=D0 and b<=D1]+[[q,a+dt,b+dt] for q,a,b in W if a>=C1]
x=np.concatenate([x[:int(C0*r)],tr,x[int(C1*r):]])
def quieto(a,b):
    k=int(.03*r);t=np.arange(int(a*r),int(b*r)-k,k//3);return (t[int(np.argmin([np.sum(x[i:i+k]**2) for i in t]))]+k//2)/r
# (de, até, pausa acrescentada depois)
P=[(80.1,80.65,0.1),(81.4,81.95,1.1),(86.3,86.85,0.35),(89.36,89.95,0.1),(90.8,91.3,0.45),(93.9,94.32,0.25),(97.0,97.46,0.3),(103.1,103.6,0.4),(104.6,105.4,0.3),(106.88,107.8,2.4),(108.46,109.2,0.5),(111.55,112.42,0.3),(116.5,117.1,0.2),(118.44,118.9,0.25),(119.8,121.0,0.35),(121.8,122.34,0.6),(123.75,124.29,0.45),(126.35,127.15,0.35),(129.0,129.54,0.5),(136.0,136.72,0.2),(138.22,138.88,0.2),(141.96,142.94,0.5),(148.5,149.36,1.35),(156.26,157.22,1.1),(160.2,160.9,0.1),(166.3,167.15,0.35),(167.78,168.7,0.7),(169.96,170.6,0.35)]
L=[];a=quieto(77.55,78.3)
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
