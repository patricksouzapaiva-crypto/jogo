"""Junta a voz do episódio: amostra aprovada (0 a 118,27 s) + bruto-b (casos 5 e 4) + bruto-c (3 e 2) + bruto-d (1 e final).
Corta a direção lida em voz alta, abre as pausas do roteiro e iguala a altura.
Uso: voz_completa.py PASTA -> voz-ep.wav (48 kHz) + voz-ep.json (palavras) + marcas-ep.json"""
import sys,json,wave,numpy as np
from scipy.signal import resample_poly
D=sys.argv[1]+'/';FIMA=118.27
def le(p):w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768,w.getframerate()
A,_=le(D+'voz.wav');VA=json.load(open(D+'voz.json'));A=A[:int(FIMA*48000)];A=np.concatenate([A,np.zeros(int(FIMA*48000)-len(A),np.float32)])
rms=lambda v:np.sqrt(np.mean(v[abs(v)>.02]**2));RA=rms(A)
# (arquivo, começo do texto, fim, [(silêncio entre a e b, pausa acrescentada, nome)])
B=json.load(open(sys.argv[2]))
Y=[A];V=[list(w) for w in VA];M={};T=FIMA
for n,ini,fim,P in B:
    x,r=le(D+f'bruto-{n}.wav');W=json.load(open(D+f'bruto-{n}.json'))
    def quieto(a,b):
        k=int(.04*r);t=np.arange(int(a*r),max(int(a*r)+1,int(b*r)-k),k//4);return (t[int(np.argmin([np.sum(x[i:i+k]**2) for i in t]))]+k//2)/r
    cur=quieto(ini-.4,ini);M['ini_'+n]=round(T,2);seg=[];o=0.;fim=min(fim,len(x)/r)
    for a,b,d,nome in sorted(P)+[(fim,fim,.0,None)]:
        p=quieto(a,b) if nome else fim;corta=0
        if nome and nome.startswith('-'):corta=1            # '-nome': tira o pedaço de silêncio (a..b) quase todo
        z=x[int(cur*r):int((a+.12 if corta else p)*r)].copy();f=min(len(z)//2,int(.006*r));z[:f]*=np.linspace(0,1,f);z[len(z)-f:]*=np.linspace(1,0,f)
        for w,s,e in W:
            if cur-.05<=s<p:V.append([w,round(T+max(0,o+s-cur),2),round(T+o+min(e,p)-cur,2)])
        seg+=[z,np.zeros(int(d*r),np.float32)];o+=len(z)/r
        if nome:M[nome.strip('-')]=[round(T+o,2),round(T+o+d,2)]
        o+=int(d*r)/r;cur=b-.10 if corta else p
    y=np.concatenate(seg);y=resample_poly(y,2,1)*(RA/rms(y));Y.append(y);T+=len(y)/48000;M['fim_'+n]=round(T,2)
y=np.concatenate(Y);y=np.tanh(y*.98)/.98;print('dur',len(y)/48000,'pico',abs(y).max());y*=min(1,.95/abs(y).max())
o=wave.open(D+'voz-ep.wav','wb');o.setparams((1,2,48000,0,'NONE',''));o.writeframes((y*32767).astype(np.int16).tobytes())
json.dump(V,open(D+'voz-ep.json','w'),ensure_ascii=False);json.dump(M,open(D+'marcas-ep.json','w'));print(M)
