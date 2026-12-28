"""Corta a direção lida em voz alta e abre as pausas do roteiro (gancho + caso 6).
Uso: voz_amostra.py bruto-a.wav bruto-a.json pasta/  -> voz.wav (48 kHz) + voz.json (tempos já no vídeo)"""
import sys,json,numpy as np,wave
from scipy.signal import resample_poly
src,pal,out=sys.argv[1:4]
w=wave.open(src);r=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;W=json.load(open(pal))
def quieto(a,b):
    k=int(.03*r);t=np.arange(int(a*r),int(b*r)-k,k//3);return (t[int(np.argmin([np.sum(x[i:i+k]**2) for i in t]))]+k//2)/r
# (de, até, pausa acrescentada depois)
P=[(74.5,75.12,.15),(76.95,77.66,1.0),(79.45,80.08,1.7),(80.62,81.28,.15),(81.9,82.42,.25),(83.3,83.86,.35),(84.45,85.26,.7),(87.65,88.34,.3),(90.65,91.18,.35),(91.8,92.54,.45),(96.1,96.96,.25),(99.62,100.6,.45),(101.68,102.14,.15),(102.7,103.3,.1),(104.85,105.56,.6),(106.0,106.76,2.0),
(107.35,107.98,1.9),(109.75,110.54,.2),(111.4,111.8,.1),(116.55,116.9,.25),(118.5,119.16,.1),(121.6,122.3,.15),(123.85,124.62,.1),(125.4,125.94,.55),(128.05,128.74,.4),(130.5,131.22,.7),(133.8,134.36,.1),(137.35,137.62,.35),(140.9,141.54,.5),(143.55,144.18,.15),(144.75,145.6,.1),(146.5,147.38,.25),(149.3,150.04,1.6),
(150.65,151.32,.1),(153.2,153.86,.15),(155.8,156.3,.1),(157.15,158.0,.35),(161.1,161.7,.2),(162.3,162.8,.4),(164.55,165.28,.75),(165.42,165.92,.1),(166.3,167.0,.45),(168.8,169.26,.2),(169.75,170.62,.9),(171.95,172.44,.1),(175.2,175.95,.4),(177.6,178.32,.5),(179.1,180.06,.2),(181.35,181.84,.15),(183.55,184.54,.6),(186.2,186.95,.5),(187.85,188.62,2.4),
(190.65,191.38,.2),(192.6,193.28,.15),(195.8,196.44,.6),(198.85,199.72,.1),(200.65,201.78,.35),(202.6,203.6,1.4),(203.95,204.8,.0),(208.8,209.36,.8)]
L=[];a=quieto(72.85,73.55)
for p,q,z in P:L.append((a,quieto(p,q),z));a=None
L.append((None,len(x)/r,6.0))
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
for i,(a,b,z) in enumerate(L[:-1]):# confere que o corte caiu no silêncio
    k=x[int((b-.015)*r):int((b+.015)*r)];e=20*np.log10(np.sqrt((k**2).mean())+1e-9)
    if e>-42:print('CORTE BARULHENTO',i,round(b,2),round(e,1))
