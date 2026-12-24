"""Junta a voz do episódio inteiro: amostra aprovada + bruto-b (casos 5 e 4) + bruto-c (3 e 2) + bruto-d (1 e final).
Corta a direção lida em voz alta, abre as pausas do roteiro, aproxima altura e timbre da amostra.
Uso: voz_completa.py PASTA -> voz-ep.wav (48 kHz) + voz-ep.json (palavras) + marcas-ep.json"""
import sys,json,wave,numpy as np
from scipy.signal import resample_poly
D=sys.argv[1]+'/'
def le(p):
    w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768,w.getframerate()
A,_=le(D+'voz.wav');VA=json.load(open(D+'voz.json'));FIMA=138.84
A=A[:int(FIMA*48000)];A=np.concatenate([A,np.zeros(int(FIMA*48000)-len(A),np.float32)])
rms=lambda v:np.sqrt(np.mean(v[abs(v)>.02]**2));RA=rms(A)
# (arquivo, início do texto, fim, afinação, corte do chiado em dB, [(entre a e b, pausa extra em s, nome)])
B=[('b',62.7,225.9,1.03,-3.5,[((115.35,115.86),1.45,'nenhuma'),((138.75,139.7),3.2,'pausa5'),((181.55,182.1),1.3,'pele'),((219.95,220.7),3.3,'pausa4'),((225.7,225.88),.5,'ponte3')]),
   ('c',56.8,213.0,1.0,-2.0,[((94.2,94.75),3.7,'pausa3'),((114.95,115.5),1.6,'silencio3'),((106.5,107.1),.5,'fimteste'),((145.45,147.1),.6,'um'),((147.5,148.45),4.1,'dois'),((130.8,131.25),1.7,'preto2'),((212.85,212.98),.9,'lente1')]),
   ('d',67.3,196.0,1.04,-6.0,[((141.4,141.9),9.4,'pausa1'),((87.2,88.2),.2,'um1'),((151.95,152.6),.7,'placar'),((195.9,195.99),5.2,'acorde')])]
Y=[A];V=[list(w) for w in VA];M={};T=FIMA
for n,ini,fim,K,ag,P in B:
    x,r=le(D+f'bruto-{n}.wav');W=json.load(open(D+f'bruto-{n}.json'))
    def quieto(a,b):
        k=int(.04*r);t=np.arange(int(a*r),max(int(a*r)+1,int(b*r)-k),k//4);return (t[int(np.argmin([np.sum(x[i:i+k]**2) for i in t]))]+k//2)/r
    cur=quieto(ini-.35,ini+.45);seg=[];o=0.
    for (a,b),d,nome in sorted(P)+[((min(fim,len(x)/r)-.02,)*2,0,None)]:
        p=quieto(a,b) if nome else min(fim,len(x)/r);z=x[int(cur*r):int(p*r)].copy();f=min(len(z)//2,int(.006*r));z[:f]*=np.linspace(0,1,f);z[len(z)-f:]*=np.linspace(1,0,f)
        for w,s,e in W:
            if cur<=s<p:V.append([w,round(T+(o+s-cur)/K,2),round(T+(o+min(e,p)-cur)/K,2)])
        seg+=[z,np.zeros(int(d*K*r),np.float32)];o+=len(z)/r
        if nome:M[nome]=[round(T+o/K,2),round(T+o/K+d,2)]
        o+=int(d*K*r)/r;cur=p
    y=np.concatenate(seg)
    if K!=1:y=np.interp(np.arange(0,len(y)-1,K),np.arange(len(y)),y).astype(np.float32)
    S=np.fft.rfft(y);fq=np.fft.rfftfreq(len(y),1/r);S*=10**(ag/20*np.clip((fq-3500)/3000,0,1));y=np.fft.irfft(S,len(y)).astype(np.float32);y*=RA/rms(y);y=resample_poly(y,2,1);Y.append(y);T+=len(y)/48000;M['fim_'+n]=round(T,2)
y=np.concatenate(Y);y=np.tanh(y*.98)/.98;print('dur',len(y)/48000,'pico',abs(y).max());y*=min(1,.95/abs(y).max())
o=wave.open(D+'voz-ep.wav','wb');o.setparams((1,2,48000,0,'NONE',''));o.writeframes((y*32767).astype(np.int16).tobytes())
json.dump(V,open(D+'voz-ep.json','w'),ensure_ascii=False);json.dump(M,open(D+'marcas-ep.json','w'));print(M)
