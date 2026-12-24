"""Corta a direção lida em voz alta e abre as pausas do roteiro.
Uso: voz_amostra.py bruto-a.wav bruto-a.json pasta/  -> voz.wav (48 kHz) + voz.json"""
import sys,json,wave,numpy as np
from scipy.signal import resample_poly
src,pal,out=sys.argv[1:4]
w=wave.open(src);r=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
W=json.load(open(pal))
def quieto(a,b):
    """ponto mais silencioso entre a e b"""
    k=int(.03*r);t=np.arange(int(a*r),int(b*r)-k,k//3);e=[np.sum(x[i:i+k]**2) for i in t];return (t[int(np.argmin(e))]+k//2)/r
# conserto: "três testes" regravado (conserto.wav) no lugar do parágrafo "São seis superpoderes..."
c=wave.open(out+'/conserto.wav');z=np.frombuffer(c.readframes(c.getnframes()),np.int16).astype(np.float32)/32768
def q2(a,b):
    k=int(.03*r);t=np.arange(int(a*r),int(b*r)-k,k//3);return (t[int(np.argmin([np.sum(z[i:i+k]**2) for i in t]))]+k//2)/r
ca=q2(69.5,70.28);A0,A1=quieto(78.95,79.4),quieto(86.9,87.8);novo=z[int(ca*r):].copy()
K=1.045  # o trecho novo saiu um pouco mais grave e mais agudo no chiado: aproxima do resto sem esticar por software
novo=np.interp(np.arange(0,len(novo)-1,K),np.arange(len(novo)),novo).astype(np.float32)
S=np.fft.rfft(novo);fq=np.fft.rfftfreq(len(novo),1/r);novo=np.fft.irfft(S*10**(-5.5/20*np.clip((fq-2600)/2200,0,1)),len(novo)).astype(np.float32)
rms=lambda v:np.sqrt(np.mean(v[abs(v)>.02]**2))
novo*=rms(x[int(A0*r):int(A1*r)])/rms(novo);CZ=[('São',70.3,70.76),('seis',70.76,71.06),('superpoderes.',71.06,71.78),('E',71.98,72.42),('três',72.42,72.66),('testes',72.66,73.14),('para',73.14,73.24),('você',73.24,73.44),('fazer',73.44,73.66),('junto,',73.66,73.96),('valendo',74.14,74.7),('ponto.',74.7,74.98),('Parece',75.5,75.86),('mentira,',75.86,76.2),('mas',76.68,77.14),('pode',77.14,77.34),('ser',77.34,77.46),('que',77.46,77.58),('você',77.58,77.82),('tenha',77.82,78.02),('um.',78.02,78.2)]
D=len(novo)/r-(A1-A0);x=np.concatenate([x[:int(A0*r)],novo,x[int(A1*r):]])
W=[w_ for w_ in W if w_[2]<A0+.05]+[(p,(a-ca)/K+A0,(b-ca)/K+A0) for p,a,b in CZ]+[(p,a+D,b+D) for p,a,b in W if a>=A1-.05]
INI=quieto(44.75,45.3)
P=[(quieto(48.2,48.95),None),(A1+D-.01,2.4),(quieto(121.95+D,122.45+D),1.5),(quieto(133.2+D,134.05+D),.7),(quieto(154.4+D,155.25+D),None),(quieto(161.3+D,161.95+D),.5)]
def monta(contagem,antesEai):
    y=[];m=[];cur=INI;tt=0
    v=[contagem,2.4,1.5,.7,antesEai,.5]
    for (p,_),d in zip(P,v):
        seg=x[int(cur*r):int(p*r)].copy();f=int(.006*r);seg[:f]*=np.linspace(0,1,f);seg[-f:]*=np.linspace(1,0,f)
        m.append((cur,p,tt));y+=[seg,np.zeros(int(d*r),np.float32)];tt+=(len(seg)+int(d*r))/r;cur=p
    seg=x[int(cur*r):].copy();m.append((cur,len(x)/r+1,tt));y+=[seg,np.zeros(int(4.2*r),np.float32)]
    def mapa(t):
        for a,b,o in m:
            if a<=t<b:return o+t-a
    V=[(p,round(mapa(a),2),round(mapa(min(b,[q for q in m if q[0]<=a<q[1]][0][1]-.001)),2)) for p,a,b in W if a>=INI]
    return np.concatenate(y),V
# contagem de 5 s entre "segundos." e "Guardou?"; relógio de 60 s entre "Valendo" e "E aí?"
y,V=monta(4.6,1.0)
g=lambda p:[a for q,a,b in V if q.startswith(p)][0]
extra=60-(g('aí')-.14-g('Valendo'));y,V=monta(4.6,1.0+extra)
print('dur',len(y)/r,'valendo',g('Valendo'),'e ai',g('aí'),'extra',extra)
y=resample_poly(y,2,1);y*=.9/abs(y).max()
o=wave.open(out+'/voz.wav','wb');o.setparams((1,2,48000,0,'NONE',''));o.writeframes((y*32767).astype(np.int16).tobytes())
json.dump(V,open(out+'/voz.json','w'),ensure_ascii=False)
