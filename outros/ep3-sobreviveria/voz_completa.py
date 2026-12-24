"""Junta a voz do episódio inteiro: amostra aprovada + bruto-b (casos 5 e 4) + bruto-c (3 e 2) + bruto-d (1 e final).
Corta a direção lida em voz alta, abre as pausas do roteiro, aproxima altura e timbre da amostra.
Uso: voz_completa.py PASTA -> voz-ep.wav (48 kHz) + voz-ep.json (palavras) + marcas-ep.json"""
import sys,json,wave,numpy as np
from scipy.signal import resample_poly
D=sys.argv[1]+'/'
def le(p):
    w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768,w.getframerate()
A,_=le(D+'voz.wav');VA=json.load(open(D+'voz.json'));FIMA=138.93
A=A[:int(FIMA*48000)];A=np.concatenate([A,np.zeros(int(FIMA*48000)-len(A),np.float32)])
rms=lambda v:np.sqrt(np.mean(v[abs(v)>.02]**2));RA=rms(A)
# (arquivo, início do texto, fim, afinação, agudos em dB, [(silêncio entre a e b, pausa extra em s, nome)])
B=[('b',65.1,258.0,1.045,0.,[((83.62,84.3),.45,'desligou'),((96.1,96.7),.5,'nada5'),((105.25,105.9),4.9,'pausa5'),((122.5,122.95),.9,'oumais'),((150.85,151.4),.9,'ponte4'),((182.85,183.6),.6,'quarenta'),((214.4,214.95),4.9,'pausa4'),((233.15,234.0),2.3,'reta'),((234.38,234.9),.8,'bateu'),((257.88,257.98),1.,'ponte3')]),
   ('c',67.75,323.95,1.045,0.,[((74.5,75.6),.2,'placar'),((114.3,115.1),4.7,'pausa3'),((144.95,145.65),1.5,'sozinho'),((153.0,153.9),.4,'quinze'),((170.75,171.3),.8,'dias'),((181.98,182.65),1.3,'ponte2'),((203.65,204.2),.4,'acabou'),((206.0,206.65),.9,'silencio'),((216.95,217.8),.2,'embaixo'),((218.3,218.9),2.,'apaga'),((247.88,248.3),4.9,'pausa2'),((291.3,291.95),.6,'verdade'),((323.85,323.93),1.1,'ponte1')]),
   ('d',65.68,230.6,1.035,0.,[((67.6,68.15),.7,'dela'),((97.5,97.9),.5,'bolha'),((101.85,102.7),1.8,'silencio1'),((113.55,114.4),4.9,'pausa1'),((139.15,139.8),.5,'h56'),((140.95,141.55),1.,'h60'),((149.0,149.75),.8,'afasta'),((164.2,165.1),.9,'pegar'),((183.42,184.15),.4,'so1'),((194.1,194.95),.7,'virou'),((195.55,196.1),2.6,'mergulhador'),((209.8,210.4),.4,'janela'),((224.4,225.2),.4,'alguem'),((230.5,230.58),5.2,'acorde')])]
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
