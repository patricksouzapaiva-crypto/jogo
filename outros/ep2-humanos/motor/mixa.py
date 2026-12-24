"""mixa.py VOZ.wav MUSICA.wav SAIDA.wav — voz na frente, música em nível constante, sons gravados presos aos gestos,
relógio + coração enquanto o minuto corre, e ambiente do fundo do mar por baixo das cenas de água."""
import sys,json,subprocess as sp,numpy as np,os
from scipy.signal import butter,sosfilt,sosfiltfilt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
SR=48000;P1='/dev/shm/pil/sfx/';P2='/dev/shm/ep2/sfx/';db=lambda x:10**(x/20);rg=np.random.default_rng(7)
E=json.load(open('/dev/shm/ep2/sons.json'));FIM=138.84;N=int(FIM*SR);T0=60.6
def le(a,ch=2,ss=0,d=None):
    r=sp.run(['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(d)] if d else [])+['-i',a,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,ch).astype(float)
def corta(x,lo=None,hi=None):
    if lo:x=sosfilt(butter(2,lo/(SR/2),'high',output='sos'),x,axis=0)
    if hi:x=sosfilt(butter(2,hi/(SR/2),'low',output='sos'),x,axis=0)
    return x
C={}
def som(n,ss=None):
    if (n,ss) not in C:
        f=P2+n+'.flac';f=f if os.path.exists(f) else P1+n+'.flac';x=le(f,2,ss or 0)
        if ss is None:p=np.abs(x).max(1);x=x[max(0,int(np.argmax(p>p.max()*db(-15)))-int(.008*SR)):]
        C[n,ss]=x/np.abs(x).max()
    return C[n,ss].copy()
rms=lambda x:np.sqrt((x**2).mean()+1e-12)
# evento: (nível-alvo em dB, [(arquivo, ganho, atraso, duração, corta-grave, corta-agudo, começo)])
M={'tique':(-31,[('tique',0,0,.4,200,7000,None)]),'placa':(-30,[('papel',-3,0,.5,None,5200,None),('carimbo',0,.03,.5,None,5000,None)]),'camera':(-27,[('camera',0,0,.7,None,9000,None)]),
'papel':(-30,[('papel',0,0,1.,None,5500,None)]),'gaveta':(-26,[('gaveta',0,0,.9,80,6000,0.)]),'baque':(-23,[('baque',0,0,2.2,None,1400,None),('impacto',-9,0,1.2,None,3000,None)]),
'trinco':(-26,[('trinco',0,0,.6,None,None,None)]),'pop':(-31,[('pop2',0,0,.4,None,None,None)]),'pop2':(-32,[('pop2',0,0,.4,None,6000,None)]),'estampa':(-26,[('carimbo',0,0,.8,None,None,None),('timpano',-9,0,.9,None,500,None)]),
'clique':(-32,[('clique',0,0,.3,None,8000,None)]),'boing':(-27,[('boing',0,0,1.,None,None,None)]),'mergulho':(-26,[('splash',0,0,1.9,60,4200,.55)]),'broca':(-28,[('broca',0,0,1.95,120,4200,1.2)]),
'metal':(-23,[('metal',0,0,1.6,None,6500,0.),('impacto',-4,0,1.,None,1600,None)]),'fritura':(-33,[('fundo',-2,0,.1,None,900,None)]),'estalo':(-26,[('estalo_boca',0,0,.4,None,None,0.),('estalo_boca',-13,.14,.4,None,2600,0.),('estalo_boca',-20,.29,.4,None,1700,0.)]),
'impacto':(-23,[('impacto',0,0,1.6,None,None,None),('baque',-3,0,2.,None,900,None)]),'corda':(-29,[('carta',0,0,.5,None,7000,None),('pop2',-6,.05,.4,None,None,None)]),'lampada':(-29,[('luz',0,0,.3,None,8000,0.),('pop',-8,.05,.4,None,None,None)]),
'mergulhograve':(-24,[('splash',0,0,2.4,40,2200,.55),('baque',-2,.05,2.6,None,500,None)]),'bolhas':(-28,[('bolhas2',0,0,2.6,120,3800,0.)]),'carimbo':(-25,[('carimbo',0,0,.8,None,None,None)]),'proibido':(-26,[('carimbo',0,0,.7,None,4000,None),('grade',-8,0,.9,None,2600,None)]),
'inspira':(-24,[('inspira',0,0,.85,120,7500,.2)]),'valendo':(-22,[('gongo',0,0,2.6,None,5000,None),('timpano',-3,0,1.8,None,700,None)]),'desliza':(-33,[('couro',0,0,.35,None,3500,None)]),'metalzinho':(-27,[('corrente',0,0,.9,200,7000,None),('trinco',-3,.12,.5,None,None,None)]),
'susto':(-25,[('susto_ar',0,0,.6,None,8000,None)]),'submerso':(-25,[('sub',0,0,2.9,None,1500,0.)]),'coracao':(-26,[('coracao',0,0,1.3,None,900,None)]),'raiox':(-28,[('luz',0,0,.3,None,6000,0.),('timpano',-7,.02,1.5,None,300,None)]),'sangue':(-29,[('bolhas1',0,0,1.1,90,1800,0.)]),
'espreme':(-27,[('espreme',0,0,.7,None,4500,None)]),'solta':(-24,[('impacto',0,0,1.,None,1800,None),('espreme',-7,.03,.5,None,4000,None)]),'tanque':(-24,[('metal',0,0,1.5,None,3200,0.)]),'rede':(-28,[('carta',0,0,.6,None,5000,None)]),'risca':(-31,[('caneta',0,0,.45,150,6500,0.),('caneta',0,.3,.45,150,6500,0.),('caneta',0,.6,.45,150,6500,0.)]),
'expira':(-22,[('inspira',0,0,1.3,120,6500,1.13)]),'moeda':(-29,[('moeda',0,0,.9,300,7500,.1)]),'enche':(-31,[('bolhas1',0,0,1.9,120,2400,1.75)])}
fx=np.zeros((N+SR*6,2));ult={}
for t,n,v,k in sorted(E,key=lambda e:e[0]):
    alvo,L=M[n];z=np.zeros((SR*5,2));ult[n]=ult.get(n,0)+1
    for a,g,at,du,lo,hi,ss in L:
        x=som(a,ss);tom=1+.05*((ult[n]*2)%5-2)/2 if n in('pop','placa','clique','pop2','estampa','corda') else 1 # tom um pouco diferente a cada repetição
        x=x[:int(du*SR*tom)+1]
        if tom!=1:i=np.arange(int(len(x)/tom))*tom;x=np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
        x=corta(x,lo,hi);x/=np.abs(x).max()+1e-9;f=min(len(x)//2,int(.14*SR));x[-f:]*=np.linspace(1,0,f)[:,None]**1.5;q=int(.005*SR);x[:q]*=np.linspace(0,1,q)[:,None];i=int(at*SR);m=min(len(x),len(z)-i);z[i:i+m]+=x[:m]*db(g)
    w=int(.4*SR);r=max(rms(z[j:j+w]) for j in range(0,SR*2,SR//10));z*=min(db(alvo+.5*v)/r,db(-7)/np.abs(z).max());i=int(t*SR);m=min(len(z),len(fx)-i);fx[i:i+m]+=z[:m]
# relógio: um tique por segundo; coração por baixo, desacelerando de 78 a 50 batidas (o corpo faz isso em quem segura o ar)
tk=corta(som('tique'),250,6000)[:int(.25*SR)];tk/=np.abs(tk).max()
for s in range(1,60):
    if not(21.0<s<25.6):x=tk*db(-27.5+(3 if s>=50 else 0)-(1.5 if s%2 else 0));i=int((T0+s)*SR);fx[i:i+len(x)]+=x
co=corta(som('coracao'),25,420)[:int(.62*SR)];co/=np.abs(co).max();co[-4000:]*=np.linspace(1,0,4000)[:,None];t=T0+2.
while t<T0+60:
    k=(t-T0)/60;i=int(t*SR);fx[i:i+len(co)]+=co*db(-21+(3 if 21<t-T0<25.5 else 0)+2*k);t+=60/(78-28*k)
# ambiente de água sob as cenas submersas
am=corta(np.vstack([som('fundo')]*4),40,850);am/=rms(am)
for a,b,g in((22.4,26.25,-33),(71.3,75.7,-35),(77.55,87.0,-31),(133.9,134.75,-32),(137.2,138.84,-31)):
    n=int((b-a)*SR);i=int(a*SR);x=am[i%SR*3:][:n]*db(g);f=min(n//3,int(.35*SR));x[:f]*=np.linspace(0,1,f)[:,None];x[-f:]*=np.linspace(1,0,f)[:,None];fx[i:i+len(x)]+=x
fx=fx[:N]
v=np.zeros((N,2));q=corta(le(sys.argv[1],1),75)[:,0];m=min(N,len(q));at=np.abs(q)>db(-40);v[:m]=(q[:m]*db(-18)/rms(q[at]))[:,None]
b=np.sqrt(sosfilt(butter(1,12/(SR/2),output='sos'),v[:,0]**2).clip(1e-9));v*=np.where(b>db(-17),(b/db(-17))**-.35,1.)[:,None]
mu=le(sys.argv[2],2)[:N];mu=np.vstack([mu,np.zeros((N-len(mu),2))]);med=corta(mu,900,3800);mu=mu-.4*med;mu*=db(float(os.environ.get('NIVEL','-29.5')))/rms(mu)
# mergulho: a música passa por baixo d'água (perde só o agudo) e volta devagar
ab=sosfiltfilt(butter(2,520/(SR/2),output='sos'),mu,axis=0);t=np.arange(N)/SR;k=np.zeros(N)
for a,c in((82.2,86.2),(137.1,140)):k=np.maximum(k,np.clip((t-a)/.5,0,1)*np.clip((c-t)/.7+1,0,1))
mu=mu*(1-k[:,None])+ab*k[:,None];f=int(1.2*SR);mu[-f:]*=np.linspace(1,0,f)[:,None]**1.3
np.save('/dev/shm/ep2/mu.npy',mu.astype(np.float32));np.save('/dev/shm/ep2/fx.npy',fx.astype(np.float32))
s=np.sqrt(sosfilt(butter(1,5/(SR/2),output='sos'),v[:,0]**2).clip(1e-9));fx*=(1-.5*(s/db(-22)).clip(0,1))[:,None]
o=np.tanh((v+mu+fx)*1.05)/1.05
p=sp.Popen(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14.5:TP=-2:LRA=11:linear=true,aresample=192000,alimiter=limit=.78:attack=3:release=60:level=disabled,aresample=48000','-c:a','pcm_s16le',sys.argv[3]],stdin=sp.PIPE);p.communicate(o.astype(np.float32).tobytes());print('ok')
