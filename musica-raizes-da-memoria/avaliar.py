"""Avalia faixas: python avaliar.py a.flac b.flac ... (volume por trecho de 10 s, buracos, tom, andamento, graves) + espectrograma PNG"""
import sys, subprocess, re
import numpy as np, soundfile as sf
from scipy.signal import stft
N='C C# D D# E F F# G G# A A# B'.split()
MA=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]);MI=np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
for a in sys.argv[1:]:
    x,sr=sf.read(a,dtype='float32',always_2d=True); m=x.mean(1)
    r=lambda s:20*np.log10(np.sqrt((s**2).mean())+1e-9)
    p=[round(r(m[i:i+10*sr])) for i in range(0,len(m)-5*sr,10*sr)]
    j=sr//2; q=np.array([r(m[i:i+j]) for i in range(0,len(m)-j,j)]); b=[i/2 for i in np.where(q<-50)[0]]
    f,t,Z=stft(m,sr,nperseg=8192,noverlap=6144); S=np.abs(Z); k=(f>80)&(f<2000)
    pc=np.round(12*np.log2(f[k]/440)+69).astype(int)%12; c=np.array([S[k][pc==i].sum() for i in range(12)])
    n=sorted(((np.corrcoef(np.roll(P,i),c)[0,1],N[i]+s) for i in range(12) for P,s in((MA,' maior'),(MI,' menor'))),reverse=True)[:3]
    P=(S**2).sum(1); fl=np.maximum(np.diff(np.log1p(S*100),axis=1),0).sum(0); fl-=fl.mean(); ac=np.correlate(fl,fl,'full')[len(fl)-1:]; dt=t[1]-t[0]
    L=np.arange(int(60/130/dt),int(60/45/dt)); bpm=sorted(((ac[l]/ac[0],round(60/(l*dt))) for l in L),reverse=True)[0]
    e=subprocess.run(['ffmpeg','-hide_banner','-i',a,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    print(f"\n{a}: {len(m)/sr:.0f}s, {re.findall(r'I:.*LUFS',e)[-1]}, {re.findall(r'LRA:.*LU',e)[-1]}\n volume/10s {p}\n silencios(s) {b}\n tom {[(k,round(float(v),2)) for v,k in n]}\n pulso {bpm[1]} BPM (forca {bpm[0]:.2f})\n graves<150Hz {100*P[f<150].sum()/P.sum():.0f}%  agudos>4k {100*P[f>4000].sum()/P.sum():.1f}%")
    subprocess.run(['ffmpeg','-v','error','-y','-i',a,'-lavfi','showspectrumpic=s=1400x380:legend=0:scale=log:fscale=log:start=60:stop=14000',a.rsplit('.',1)[0]+'_esp.png'])
