"""Junta as duas gravações: a 1 inteira, com a frase da matança tirada da 2, e abre pequenos respiros. Saída: voz.wav + voz.json (palavra, começo, fim)"""
import json,wave,numpy as np
from scipy.signal import resample_poly
D='/tmp/claude-0/outros/short-rinoceronte/'
def le(n):w=wave.open(D+n+'.wav');return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype('f8')/32768,w.getframerate()
a,r=le('bruto1');b,_=le('bruto2');WA=json.load(open(D+'bruto1.json'));WB=json.load(open(D+'bruto2.json'))
def quieto(x,t0,t1):
    k=int(.03*r);t=np.arange(int(t0*r),int(t1*r)-k,k//3);return (t[int(np.argmin([np.sum(x[i:i+k]**2) for i in t]))]+k//2)/r
rms=lambda z:np.sqrt((z[np.abs(z)>.02]**2).mean())
qa=lambda p,q:quieto(a,p,q)
L=[('a',qa(34.9,36.0),qa(38.1,38.7),.15),('a',None,qa(45.0,45.6),.35),('a',None,qa(51.5,52.1),.2),('a',None,qa(58.0,58.6),.25),('a',None,qa(65.9,66.8),.2),('a',None,qa(69.8,70.4),.3),('a',None,qa(75.1,75.7),0),('b',quieto(b,77.5,78.2),quieto(b,81.0,81.9),.25),('a',qa(78.6,79.5),len(a)/r,0)]
y=[];W=[];t=0;ant=0;g=rms(a[int(70*r):int(78*r)])/rms(b[int(78*r):int(81*r)])
for s,i,f,p in L:
    i=ant if i is None else i;x=(a if s=='a' else b*g)[int(i*r):int(f*r)].copy();n=int(.008*r);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n)
    W+=[(q,round(t+u-i,2),round(t+v-i,2)) for q,u,v in (WA if s=='a' else WB) if i-.1<=u<f-.03];y+=[x,np.zeros(int(p*r))];t+=(len(x)+int(p*r))/r;ant=f
y=resample_poly(np.concatenate(y),48000//r,1);y*=.9/np.abs(y).max();w=wave.open(D+'voz.wav','wb');w.setparams((1,2,48000,0,'NONE',''));w.writeframes((y*32767).astype('<i2').tobytes());json.dump(W,open(D+'voz.json','w'),ensure_ascii=False)
print('duração',len(y)/48000);print(' '.join(f'{q}@{u}' for q,u,_ in W))
