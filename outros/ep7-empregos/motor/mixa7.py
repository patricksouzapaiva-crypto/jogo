"""mixa_ep.py VOZ.wav MUSICA.wav SAIDA.wav — voz na frente, música em nível constante, sons gravados presos aos gestos,
relógio + coração enquanto o minuto corre, e ambiente do fundo do mar por baixo das cenas de água."""
import sys,json,subprocess as sp,numpy as np,os
from scipy.signal import butter,sosfilt,sosfiltfilt
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.dirname(os.path.abspath(__file__))+'/../../ep6-presos/motor',os.path.dirname(os.path.abspath(__file__))+'/../../ep5-proibidos/motor',os.path.dirname(os.path.abspath(__file__))+'/../../ep4-encostaria/motor',os.path.dirname(os.path.abspath(__file__))+'/../../ep3-sobreviveria/motor']
SR=48000;P1='/dev/shm/pil/sfx/';P2='/dev/shm/ep2/sfx/';P3='/dev/shm/ep3/sfx/';db=lambda x:10**(x/20);rg=np.random.default_rng(7)
E=json.load(open('/dev/shm/ep7/sons.json'));from mesa4 import M4
from mesa5 import M5;from mesa7 import FIM,AGUA,AMB7 as AMB4,M7;N=int(FIM*SR)
def le(a,ch=2,ss=0,d=None):
    r=sp.run(['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(d)] if d else [])+['-i',a,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,ch).copy()
def corta(x,lo=None,hi=None):
    if lo:x=sosfilt(butter(2,lo/(SR/2),'high',output='sos'),x,axis=0).astype(np.float32)
    if hi:x=sosfilt(butter(2,hi/(SR/2),'low',output='sos'),x,axis=0).astype(np.float32)
    return x
C={}
def som(n,ss=None):
    if (n,ss) not in C:
        f=next(p+n+'.flac' for p in('/dev/shm/ep7/sfx/',P3,P2,P1) if os.path.exists(p+n+'.flac'));x=le(f,2,ss or 0)
        if ss is None:p=np.abs(x).max(1);x=x[max(0,int(np.argmax(p>p.max()*db(-15)))-int(.008*SR)):]
        C[n,ss]=x/np.abs(x).max()
    return C[n,ss].copy()
rms=lambda x:np.sqrt((x**2).mean()+1e-12)
# evento: (nível-alvo em dB, [(arquivo, ganho, atraso, duração, corta-grave, corta-agudo, começo)])
M={'tique':(-30,[('tique',0,0,.4,200,4500,None)]),'placa':(-30,[('papel',-3,0,.5,None,5200,None),('carimbo',0,.03,.5,None,5000,None)]),'camera':(-32,[('camera',0,0,.7,None,4500,None)]),
'papel':(-30,[('papel',0,0,1.,None,5500,None)]),'gaveta':(-26,[('gaveta',0,0,.9,80,6000,0.)]),'baque':(-23,[('baque',0,0,2.2,None,1400,None),('impacto',-9,0,1.2,None,3000,None)]),
'trinco':(-26,[('trinco',0,0,.6,None,None,None)]),'pop':(-31,[('pop2',0,0,.4,None,None,None)]),'pop2':(-32,[('pop2',0,0,.4,None,6000,None)]),'estampa':(-26,[('carimbo',0,0,.8,None,None,None),('timpano',-9,0,.9,None,500,None)]),
'clique':(-34,[('clique',0,0,.3,None,2800,None)]),'boing':(-27,[('boing',0,0,1.,None,None,None)]),'mergulho':(-26,[('splash',0,0,1.9,60,4200,.55)]),'broca':(-28,[('broca',0,0,1.95,120,4200,1.2)]),
'metal':(-23,[('metal',0,0,1.6,None,6500,0.),('impacto',-4,0,1.,None,1600,None)]),'fritura':(-33,[('fundo',-2,0,.1,None,900,None)]),'estalo':(-26,[('estalo_boca',0,0,.4,None,None,0.),('estalo_boca',-13,.14,.4,None,2600,0.),('estalo_boca',-20,.29,.4,None,1700,0.)]),
'impacto':(-23,[('impacto',0,0,1.6,None,None,None),('baque',-3,0,2.,None,900,None)]),'corda':(-29,[('carta',0,0,.5,None,7000,None),('pop2',-6,.05,.4,None,None,None)]),'lampada':(-29,[('luz',0,0,.3,None,8000,0.),('pop',-8,.05,.4,None,None,None)]),
'mergulhograve':(-24,[('splash',0,0,2.4,40,2200,.55),('baque',-2,.05,2.6,None,500,None)]),'bolhas':(-28,[('bolhas2',0,0,2.6,120,3800,0.)]),'carimbo':(-25,[('carimbo',0,0,.8,None,None,None)]),'proibido':(-26,[('carimbo',0,0,.7,None,4000,None),('grade',-8,0,.9,None,2600,None)]),
'inspira':(-24,[('inspira',0,0,.85,120,7500,.2)]),'valendo':(-22,[('gongo',0,0,2.6,None,5000,None),('timpano',-3,0,1.8,None,700,None)]),'desliza':(-33,[('couro',0,0,.35,None,3500,None)]),'metalzinho':(-27,[('corrente',0,0,.9,200,7000,None),('trinco',-3,.12,.5,None,None,None)]),
'susto':(-25,[('susto_ar',0,0,.6,None,8000,None)]),'submerso':(-25,[('sub',0,0,2.9,None,1500,0.)]),'coracao':(-26,[('coracao',0,0,1.3,None,900,None)]),'raiox':(-28,[('luz',0,0,.3,None,6000,0.),('timpano',-7,.02,1.5,None,300,None)]),'sangue':(-29,[('bolhas1',0,0,1.1,90,1800,0.)]),
'espreme':(-27,[('espreme',0,0,.7,None,4500,None)]),'solta':(-24,[('impacto',0,0,1.,None,1800,None),('espreme',-7,.03,.5,None,4000,None)]),'tanque':(-24,[('metal',0,0,1.5,None,3200,0.)]),'rede':(-28,[('carta',0,0,.6,None,5000,None)]),'risca':(-31,[('caneta',0,0,.45,150,6500,0.),('caneta',0,.3,.45,150,6500,0.),('caneta',0,.6,.45,150,6500,0.)]),
'expira':(-22,[('inspira',0,0,1.3,120,6500,1.13)]),'moeda':(-30,[('moeda',0,0,.9,300,5000,.1)]),'enche':(-31,[('bolhas1',0,0,1.9,120,2400,1.75)])}
def tons(parc,d,ata=.004):# sino e campainha feitos de parciais que apagam cada um no seu tempo
    t=np.arange(int(d*SR))/SR;x=sum(a*np.sin(6.2832*f*t)*np.exp(-t/q) for f,a,q in parc);x*=np.clip(t/ata,0,1);return np.stack([x,x],1)/np.abs(x).max()
C['bip',None]=(lambda t:np.stack([np.sin(6.2832*760*t)*np.clip(t/.01,0,1)*np.clip((.13-t)/.02,0,1)]*2,1))(np.arange(int(.14*SR))/SR)
C['sino_',None]=tons(((523,1,.5),(1246,.5,.28),(1910,.22,.16),(262,.5,.7)),1.6)
C['sinoso_',None]=tons(((392,1,1.1),(588,.35,.8),(784,.25,.5),(1175,.06,.2)),3.2,.02)
_t=np.arange(int(.85*SR))/SR;_b=tons(((1040,1,3),(1310,.8,3),(2080,.12,3)),.85)*(.35+.65*(np.sin(6.2832*21*_t)>-.1))[:,None];C['fone_',None]=corta(_b,300,2600)
_e=som('estalo_boca',0.);_e=corta(_e[:int(.05*SR)],500,9000);_e=np.repeat(_e.mean(1)[:,None],2,1);_e[-400:]*=np.linspace(1,0,400)[:,None]
C['seco_',None]=np.vstack([_e,np.zeros((SR//2,2))])/np.abs(_e).max()
_p=np.zeros((SR//2+len(_e),2));_p[:len(_e)]+=_e
for _a,_g,_h in((.0087,-3.5,7500),(.0174,-9,5200),(.0262,-14,3800),(.0128,-15,4500)):_i=int(_a*SR);_p[_i:_i+len(_e)]+=corta(_e,300,_h)*db(_g)# ida e volta até uma parede a 1,5 m e os rebotes seguintes
C['parede_',None]=_p/np.abs(_p).max()
M.update({'pedra':(-22,[('baque',0,0,2.4,None,1100,None),('racha',-5,.02,1.3,None,3800,None),('impacto',-6,0,1.2,None,2200,None)]),'batida_carro':(-21,[('impacto',0,0,1.5,None,3500,None),('metal',-3,.02,1.6,None,3800,0.),('cacos',-9,.08,1.2,None,5200,None)]),'motor':(-27,[('broca',0,0,1.9,60,900,1.2),('timpano',-5,0,1.,None,400,None)]),
'furadeira':(-26,[('broca',0,0,1.15,110,3600,1.2)]),'tabua':(-24,[('soco',0,0,.6,None,4000,None),('porta',-6,0,.7,None,2500,None)]),'rola':(-28,[('trem',0,0,.75,None,700,None)]),'desaba':(-27,[('desaba',0,0,2.2,None,2600,None)]),'bip':(-38,[('bip',0,0,.14,None,None,None)]),
'mordida':(-26,[('estalo',0,0,.4,None,5500,None),('amassa',-5,.02,.5,None,4500,None)]),'fogo':(-26,[('trovao',0,0,1.9,None,650,None),('amassa',-12,0,1.6,None,1800,None)]),'trilho':(-28,[('trem',0,0,3.6,None,900,None)]),'ziper':(-28,[('ziper',0,0,.9,None,5000,None)]),'sino':(-28,[('sino_',0,0,1.6,None,None,None),('sino_',-3,.28,1.3,None,None,None)]),
'cliquao':(-25,[('clique',0,0,.3,None,None,None),('trinco',-5,0,.4,None,4000,None)]),'prendedor':(-32,[('estalo',0,0,.25,None,5000,None)]),'interruptor':(-26,[('trinco',0,0,.35,None,4500,None),('clique',-3,.01,.3,None,None,None)]),'erro':(-25,[('timpano',0,0,.9,None,500,None),('timpano',-1,.19,1.1,None,380,None),('carimbo',-6,0,.5,None,2500,None)]),'sinoso':(-27,[('sinoso_',0,0,3.2,None,None,None)]),
'porta_':(-28,[('porta',0,0,1.1,None,3000,None)]),'folha':(-29,[('folha',0,0,.8,None,4500,None)]),'dedinho':(-22,[('soco',0,0,.5,None,3500,None),('impacto',-5,0,.7,None,1800,None)]),'lente':(-29,[('trinco',0,0,.5,None,4000,None),('camera',-5,.25,.6,None,3800,None)]),'cacos_':(-27,[('cacos',0,0,1.4,None,5200,None)]),'pano':(-27,[('pano',0,0,.6,None,4200,None)]),'festa':(-30,[('plateia',0,0,2.0,None,4200,None)]),
'telefone':(-32,[('fone_',0,0,.8,None,None,None)]),'carta':(-29,[('carta',0,0,.9,None,5500,None)]),'estalo_boca':(-26,[('estalo_boca',0,0,.4,None,None,0.),('estalo_boca',-14,.12,.4,None,2600,0.)]),'ESTALO_SECO':(-22,[('seco_',0,0,.4,None,None,None)]),'ESTALO_PAREDE':(-22,[('parede_',0,0,.4,None,None,None)])})
_t=np.arange(int(1.1*SR))/SR;_z=np.sin(6.2832*55*_t)+.5*np.sin(6.2832*110*_t)+.22*np.sin(6.2832*220*_t);C['hum_',None]=np.stack([_z*(.75+.25*np.sin(6.2832*13*_t))*np.clip(_t/.05,0,1)]*2,1)
_t=np.arange(int(1.4*SR))/SR;_f=70+150*(_t/1.4)**2;_z=np.sin(6.2832*np.cumsum(_f)/SR);C['sobe_',None]=np.stack([_z*np.clip(_t/.5,0,1)*np.clip((1.4-_t)/.25,0,1)]*2,1)
C['certo_',None]=tons(((392,1,.5),(523,.9,.7),(659,.7,.8)),1.3,.01)
M.update({'susto_grave':(-20,[('boom1',0,0,2.6,None,900,None),('boom2',-5,0,1.8,None,300,None),('impacto',-6,0,1.2,None,2600,None)]),'regulador':(-28,[('mergulhador',0,0,2.3,90,2600,19.2)]),'baquinho':(-28,[('soco',0,0,.5,None,1800,None),('baque',-7,0,1.,None,600,None)]),
'quadro':(-26,[('carimbo',0,0,.5,None,4000,None),('impacto',-5,0,.7,None,1500,None)]),'carta_':(-25,[('carta',0,0,.5,None,5000,None),('carimbo',-2,.03,.6,None,3500,None)]),'queima':(-27,[('vidrinho',0,0,.6,None,4500,None),('timpano',-4,0,.9,None,420,None)]),'zumbido':(-32,[('hum_',0,0,.5,None,900,None)]),
'trovao_perto':(-18,[('tr_crack',0,0,4.6,28,3800,6.95),('boom1',-4,0,2.4,None,500,None)]),'raio_seco':(-20,[('tr_boom',0,0,3.6,30,4200,5.95),('impacto',-6,0,.9,None,2000,None)]),'trovao_medio':(-25,[('tr_medio',0,0,3.8,28,3000,1.45)]),'trovao_longe':(-29,[('tr_fundo',0,0,4.4,25,900,0.)]),'trovao_longe2':(-29,[('tr_fundo',0,0,4.2,25,1100,4.)]),
'contador':(-24,[('boom2',0,0,1.1,None,600,None),('carimbo',-1,0,.6,None,4000,None)]),'selo':(-25,[('carimbo',0,0,.7,None,4500,None),('timpano',-7,0,.8,None,500,None)]),'porta_carro':(-26,[('porta',0,0,.9,None,2600,None),('baque',-4,0,1.,None,700,None)]),'certo':(-29,[('certo_',0,0,1.3,None,None,None)]),
'corrente_el':(-27,[('hum_',0,0,1.1,None,1200,None),('timpano',-3,.05,1.2,None,300,None)]),'arvore_racha':(-24,[('arvore_racha',0,0,1.9,None,4500,2.2),('racha',-4,.05,.6,None,4000,None)]),'vidro_desce':(-32,[('vidro_carro',0,0,1.6,80,3000,0.)]),'abafado':(-23,[('boom1',0,0,2.4,None,260,None)]),
'motor_':(-31,[('motor_idle',0,0,2.3,50,1500,7.)]),'freio':(-31,[('couro',0,0,.7,None,3000,None),('baque',-2,.45,1.2,None,500,None)]),'pedrinhas':(-29,[('pedrinhas',0,0,1.6,None,4200,.9)]),'fosforo':(-29,[('fosforo',0,0,1.,None,3600,.1)]),'foguinho':(-33,[('foguinho',0,0,1.9,60,3200,2.)]),
'lata_agua':(-27,[('bolhas1',0,0,1.,90,1800,0.),('metal',-7,0,.8,None,1800,0.)]),'cinto':(-27,[('trinco',0,0,.4,None,4500,None),('clique',-3,.05,.3,None,None,None)]),'nuvem_':(-26,[('tr_fundo',0,0,2.6,25,420,8.2),('desaba',-9,0,1.8,None,400,None)]),'balde_':(-24,[('splash',0,0,1.9,60,4200,.55)]),'vapor':(-33,[('vapor',0,0,1.3,None,2800,3.)]),
'agua_pe':(-30,[('esgoto',0,0,2.4,None,2600,None)]),'peixe':(-25,[('peixe',0,0,.8,None,5000,None),('splash',-6,.05,1.,80,3000,.55)]),'silencio_urso':(-27,[('timpano',0,0,1.2,None,380,None),('timpano',-2,.32,1.2,None,300,None)]),'paulada':(-21,[('galho',0,0,.9,None,5000,None),('soco2',-1,0,.5,None,3500,None),('impacto',-4,0,.9,None,1600,None)]),
'urso_':(-25,[('urso',0,0,1.,None,2800,None)]),'carimbo_leve':(-27,[('carimbo',0,0,.4,None,4200,None),('soco',-5,0,.3,None,1200,None)]),'passos_':(-32,[('passos',0,0,1.9,None,3500,None)]),'guardachuva':(-26,[('chapeu_fecha',0,0,.7,None,5000,.7),('pano',-4,0,.5,None,3500,None)]),'feixe_':(-28,[('sobe_',0,0,1.4,None,900,None)]),'alfinete':(-26,[('soco',0,0,.4,None,3000,None),('estalo',-4,0,.3,None,4000,None)]),'inspira_':(-28,[('ohomem',0,0,.6,None,None,None)])})
from mesa import M2;AMB=AMB4;M.update(M2(C,corta,som,tons));M.update(M4(C,corta,som,tons));M.update(M5(C,corta,som,tons));M.update(M7(C,corta,som,tons))
fx=np.zeros((N+SR*6,2),np.float32);ult={}
for t,n,v,k in sorted(E,key=lambda e:e[0]):
    alvo,L=M[n];z=np.zeros((SR*5,2));ult[n]=ult.get(n,0)+1
    for a,g,at,du,lo,hi,ss in L:
        x=som(a,ss);tom=1+.05*((ult[n]*2)%5-2)/2 if n in('pop','placa','clique','pop2','estampa','corda') else 1 # tom um pouco diferente a cada repetição
        x=x[:int(du*SR*tom)+1]
        if tom!=1:i=np.arange(int(len(x)/tom))*tom;x=np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
        x=corta(x,lo,hi);x/=np.abs(x).max()+1e-9;f=min(len(x)//2,int(.14*SR));x[-f:]*=np.linspace(1,0,f)[:,None]**1.5;q=int(.005*SR);x[:q]*=np.linspace(0,1,q)[:,None];i=int(at*SR);m=min(len(x),len(z)-i);z[i:i+m]+=x[:m]*db(g)
    w=int(.4*SR);r=max(rms(z[j:j+w]) for j in range(0,SR*2,SR//10));z*=min(db(alvo+.5*v)/r,db(-7)/np.abs(z).max());i=int(t*SR);m=min(len(z),len(fx)-i);fx[i:i+m]+=z[:m]
# ambiente de água sob as cenas submersas
am=corta(np.vstack([som('fundo')]*4),40,850);am/=rms(am)
for a,b,g in AGUA:
    n=int((b-a)*SR);i=int(a*SR);x=am[i%SR*3:][:n]*db(g);f=min(n//3,int(.35*SR));x[:f]*=np.linspace(0,1,f)[:,None];x[-f:]*=np.linspace(1,0,f)[:,None];fx[i:i+len(x)]+=x
for nome,lo,hi,ss,L in AMB:# o som de cada lugar, bem baixo
    x=som(nome,ss);x=corta(np.vstack([x]*2) if len(x)<SR*8 else x,lo,hi);x/=rms(x)
    if len(x)>SR*6:# emenda sem degrau quando precisa repetir
        k=SR;x[:k]=x[:k]*np.linspace(0,1,k)[:,None]+x[-k:]*np.linspace(1,0,k)[:,None];x=x[:-k]
    for a,b,g,e,sa in L:
        n=int((b-a)*SR);y=np.take(x,np.arange(n)%len(x),axis=0)*db(g);f=min(n//2,int(e*SR)+1);y[:f]*=np.linspace(0,1,f)[:,None];f=min(n//2,int(sa*SR)+1);y[-f:]*=np.linspace(1,0,f)[:,None];i=int(a*SR);fx[i:i+n]+=y[:len(fx)-i]
fx=fx[:N]
v=np.zeros((N,2),np.float32);q=corta(le(sys.argv[1],1),75)[:,0];m=min(N,len(q));at=np.abs(q)>db(-40);v[:m]=(q[:m]*db(-18)/rms(q[at]))[:,None]
b=np.sqrt(sosfilt(butter(1,12/(SR/2),output='sos'),v[:,0]**2).clip(1e-9));v*=np.where(b>db(-17),(b/db(-17))**-.35,1.)[:,None]
mu=le(sys.argv[2],2)[:N];mu=np.vstack([mu,np.zeros((N-len(mu),2),np.float32)]);med=corta(mu,900,3800);mu-=.4*med;del med;mu*=db(float(os.environ.get('NIVEL','-29.5')))/rms(mu)
# nível parelho entre as faixas (sem sobe e desce): ganho lento, que não reage aos silêncios de propósito
_h=SR//2;_e=np.array([rms(mu[i:i+_h]) for i in range(0,len(mu)-_h,_h)]);_ok=_e>db(-42);_n=np.arange(len(_e));_l=np.interp(_n,_n[_ok],20*np.log10(_e[_ok]));_k=np.hanning(27);_k/=_k.sum();_l=np.convolve(np.pad(_l,13,mode='edge'),_k,'valid')
_g=np.clip((float(os.environ.get('NIVEL','-29.5'))-1-_l)*.85,-9,5);mu*=db(np.interp(np.arange(len(mu)),(_n+.5)*_h,_g)).astype(np.float32)[:,None]
f=int((1.2 if os.environ.get('AMOSTRA') else .5)*SR);mu[-f:]*=(np.linspace(1,0,f)[:,None]**1.3).astype(np.float32)
[np.save(f'/dev/shm/ep7/{n}-8k.npy',a[:len(a)//6*6].mean(1).reshape(-1,6).mean(1).astype(np.float16)) for n,a in(('voz',v),('mu',mu),('fx',fx))]
s=np.sqrt(sosfilt(butter(1,5/(SR/2),output='sos'),v[:,0]**2).clip(1e-9));fx*=(1-.5*(s/db(-22)).clip(0,1))[:,None]
o=np.tanh((v+mu+fx)*1.05)/1.05
p=sp.Popen(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-13.9:TP=-2:LRA=11:linear=true,aresample=192000,alimiter=limit=.78:attack=3:release=60:level=disabled,aresample=48000','-c:a','pcm_s16le',sys.argv[3]],stdin=sp.PIPE);p.communicate(o.astype(np.float32).tobytes());print('ok')
