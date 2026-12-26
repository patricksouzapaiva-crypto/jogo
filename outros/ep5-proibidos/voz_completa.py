"""Junta a voz do episódio 5: amostra aprovada (0 a 122,42 s) + b1 (casos 5 e 4) + b2 (3 e 2) + b3 (1 e final).
Corta a direção lida em voz alta, abre as pausas do roteiro e iguala a altura.
voz_completa.py PASTA_BRUTOS PASTA_VOZ -> voz-ep.wav (48 kHz) + voz-ep.json (palavras) + marcas-ep.json"""
import sys,json,wave,numpy as np
from scipy.signal import resample_poly
B,D=sys.argv[1]+'/',sys.argv[2]+'/';FIMA=122.42
def le(p):w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768,w.getframerate()
A,_=le(D+'voz.wav');VA=json.load(open(D+'voz.json'));A=A[:int(FIMA*48000)];A=np.concatenate([A,np.zeros(int(FIMA*48000)-len(A),np.float32)])
rms=lambda v:np.sqrt(np.mean(v[abs(v)>.02]**2));RA=rms(A)
# arquivo, começo do texto (silêncio entre), fim, [(fim da frase, começo da próxima, pausa a mais)]
P={'b1':((71.12,71.5),222.4,[(80.0,80.4,.35),(87.28,87.78,.35),(92.68,93.2,.2),(95.8,96.4,.5),(98.68,99.28,.35),(117.04,117.4,.35),(130.1,131.1,.6),(135.18,136.,.2),(139.34,140.05,.4),(141.52,142.75,1.0),(143.26,144.7,.1),(151.74,152.45,.8),(157.58,158.3,.3),(160.24,160.75,.3),(169.74,170.25,.2),(175.54,176.2,.4),(177.8,178.55,1.4),(182.1,182.8,.3),(186.08,186.7,.3),(192.6,193.0,.3),(197.42,197.8,.5),(200.94,201.7,.4),(209.04,209.55,.3),(212.88,213.45,.5),(222.3,222.4,1.3)]),
'b2':((66.,69.4),255.7,[(70.26,70.9,.7),(84.72,85.4,.2),(87.8,88.4,.2),(89.56,90.08,.5),(94.24,94.75,.3),(95.88,96.7,.2),(103.,103.55,.4),(108.12,108.65,.2),(110.4,110.8,.3),(113.92,114.6,.6),(118.08,118.6,.7),(121.54,122.05,.4),(127.04,127.4,.3),(128.48,129.25,.3),(133.54,133.95,.3),(138.8,139.15,.5),(141.84,142.2,.5),(143.64,144.2,.2),(152.52,153.05,.6),(157.1,157.7,.35),(160.3,160.98,3.0),(161.92,162.75,.7),(171.58,172.25,.5),(175.92,176.45,.2),(179.7,180.25,.7),(184.22,185.1,.2),(190.74,191.45,.3),(202.5,203.1,.6),(205.3,206.,.2),(212.6,213.25,.3),(219.64,220.45,.5),(221.64,222.35,1.6),(225.64,226.2,.3),(230.34,230.95,.3),(237.58,238.15,.4),(241.6,242.25,.8),(245.72,246.45,.3),(249.5,250.45,.8),(255.5,255.7,1.3)]),
'b3':((73.95,74.9),189.9,[(75.38,76.2,.3),(76.8,77.5,1.),(88.66,89.4,.3),(91.62,92.6,.6),(94.96,95.55,.8),(103.36,104.2,.4),(106.7,107.75,.6),(121.52,121.9,.6),(128.24,128.85,.2),(134.04,134.9,.5),(140.28,140.85,.2),(145.38,145.95,.9),(153.22,153.95,2.),(155.56,156.15,.4),(158.94,159.7,1.),(160.5,160.9,.3),(166.6,167.3,2.4),(180.,180.75,.8),(184.88,185.5,.2),(189.8,189.9,9.)])}
Y=[A];V=[list(w) for w in VA];M={};T=FIMA
for n,(ini,fim,L) in P.items():
    x,r=le(B+n+'.wav');W=json.load(open(B+n+'.json'));fim=min(fim,len(x)/r-.02)
    def quieto(a,b):k=int(.04*r);t=np.arange(int(a*r),max(int(a*r)+1,min(int(b*r),len(x))-k),k//4);return (t[int(np.argmin([np.sum(x[i:i+k]**2) for i in t]))]+k//2)/r
    cur=quieto(*ini);M['ini_'+n]=round(T,2);seg=[];o=0.
    for a,b,d in L:
        p=fim if b>=fim else quieto(a,b);z=x[int(cur*r):int(p*r)].copy();f=min(len(z)//2,int(.008*r));z[:f]*=np.linspace(0,1,f);z[len(z)-f:]*=np.linspace(1,0,f)
        for w,s,e in W:
            if cur-.05<=s<p-.02:V.append([w,round(T+max(0,o+s-cur),2),round(T+o+min(e,p)-cur,2)])
        seg+=[z,np.zeros(int(d*r),np.float32)];o+=(len(z)+int(d*r))/r;cur=p
    y=np.concatenate(seg);y=resample_poly(y,2,1);y=y*(RA/rms(y));Y.append(y);T+=len(y)/48000;M['fim_'+n]=round(T,2)
y=np.concatenate(Y);print('dur',len(y)/48000,'pico',abs(y).max());y=np.tanh(y*.98)/.98;y*=min(1,.95/abs(y).max())
o=wave.open(D+'voz-ep.wav','wb');o.setparams((1,2,48000,0,'NONE',''));o.writeframes((y*32767).astype(np.int16).tobytes())
json.dump(V,open(D+'voz-ep.json','w'),ensure_ascii=False);json.dump(M,open(D+'marcas-ep.json','w'));print(M)
