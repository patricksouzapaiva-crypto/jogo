"""mixar.py voz.wav musica.wav saida.wav [--guia]  — voz na frente, música em nível constante, sons gravados nos eventos."""
import sys,json,subprocess as sp,numpy as np,os
from scipy.signal import butter,sosfilt
SR=48000;D='/dev/shm/pil/';E=json.load(open(D+f"eventos{os.environ.get('CORTE','')}.json"));FIM=E['fim'];N=int(FIM*SR);G='--guia' in sys.argv
def le(a,ch=2,ss=0):
    r=sp.run(['ffmpeg','-v','error','-ss',str(ss),'-i',a,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,ch).astype(np.float64)
db=lambda x:10**(x/20)
def corta(x,lo=None,hi=None):
    if lo:x=sosfilt(butter(2,lo/(SR/2),'high',output='sos'),x,axis=0)
    if hi:x=sosfilt(butter(2,hi/(SR/2),'low',output='sos'),x,axis=0)
    return x
C={}
def som(n):
    if n not in C:
        x=le(f'{D}sfx/{n}.flac');p=np.abs(x).max(1);j=int(.008*SR);i=int(np.argmax(p>p.max()*db(-15)));C[n]=x[max(0,i-j):]/p.max()
    return C[n].copy()
def rms(x):return np.sqrt((x**2).mean()+1e-12)
# evento -> [(som, ganho dB de pico ou de rms se dur, atraso, duração, grave, agudo)]
M={'pop':[('pop2',-15,0,.4,None,None)],'carta':[('carta',-14,0,.7,None,9000),('folha',-14,.02,.5,None,None)],'impacto':[('impacto',-4,0,1.6,None,None),('baque',-7,0,2.2,None,900)],'vidro':[('estalo',-6,0,.8,None,None),('vidro',-7,.02,2.,None,None),('cacos',-11,.12,1.5,None,None)],
'jato':[('agua',-13,0,'d',120,3200),('bolhas',-16,.1,'d',200,3000)],'soco':[('soco',-6,0,.6,None,None),('soco2',-11,.01,.6,None,None)],'boing':[('boing',-13,0,1.,None,None)],'trem':[('trem',-15,0,'d',60,None)],'falcao':[('falcao',-15,0,1.5,300,None)],'bolhas':[('bolhas',-13,0,'d',180,4000)],'trovao':[('trovao',-9,0,2.4,None,None)],'cavalos':[('cavalos',-13,0,'d',None,None)],
'tambor':[('timpano',-12,0,1.8,None,None)],'pano':[('pano',-9,0,1.2,None,None),('cortina',-15,.08,.9,None,3800)],'papel':[('papel',-14,0,1.0,None,5500)],'alfinete':[('pop',-13,0,.4,None,None),('carimbo',-13,0,.5,None,None)],'carimbo':[('carimbo',-7,0,.8,None,None)],'samba':[('apito',-15,0,1.3,None,6000),('plateia',-20,0,'d',None,None)],'vidrinho':[('estalo',-20,0,.5,None,5000)],
'couro':[('couro',-15,0,'d',None,None)],'grade':[('grade',-7,0,1.4,None,None)],'gongo':[('gongo',-9,0,2.4,None,None)],'grave':[('timpano',-8,0,2.,None,500)],'miau':[('miau',-12,0,1.2,None,None)],'buzina':[('buzina',-16,0,.8,None,6000)],'trinco':[('trinco',-8,0,.6,None,None)],'contagem':[('contagem',-20,0,'d',None,7000)],'desaba':[('desaba',-7,0,2.4,None,None)],
'racha':[('racha',-10,0,.8,None,None)],'plateia':[('plateia',-15,0,'d',None,None)],'asas':[('asas',-21,0,'d',120,2600)],
'coruja':[('coruja',-6,0,1.7,500,9000)],'rasgo':[('rasgo',-7,0,1.1,None,9000)],'grilos':[('grilos',-20,0,'d',300,7000)],'patinhas':[('patinhas',-16,0,'d',200,8000)],'amassa':[('amassa',-12,0,.55,150,8000)],'guincho':[('guincho',-12,0,'d',150,5000)],'sopro':[('sopro',-14,0,'d',60,900)],'susto':[('susto',-13,0,.4,None,7000)],'talher':[('talher',-14,0,.6,None,7000)],'timpano':[('timpano',-8,0,1.8,None,None)],
'aviao':[('aviao',-14,0,'d',60,4500)],'camera':[('camera',-10,0,.6,None,9000)],'passos':[('passos',-14,0,'d',80,6000)],'geladeira':[('geladeira',-9,0,1.2,None,7000)],'porta':[('porta',-11,0,1.2,None,6000)],'folha':[('folha',-14,0,.4,None,7000)],
'pop2':[('pop2',-15,0,.4,None,None)],'agua':[('agua',-14,0,'d',120,3000)],'fundo':[('fundo',-14,0,'d',None,900)],'casca':[('casca',-12,0,.6,None,7000)],'gosma':[('gosma',-14,0,1.0,None,5000)],'espreme':[('espreme',-14,0,.6,None,5000)],'ziper':[('ziper',-14,0,'d',150,6500)],'mergulho':[('mergulho',-12,0,1.8,None,4500)],'esgoto':[('esgoto',-16,0,'d',90,2200)],'clique':[('clique',-14,0,.3,None,8000)],'corrente':[('corrente',-16,0,'d',120,5000)],'choque':[('choque',-8,0,'d',30,1600)],'zumbe':[('zumbe',-16,0,'d',50,800)],'baque':[('baque',-7,0,1.4,None,900)],'apito':[('apito',-15,0,'d',None,5000)],'revoada':[('pano',-12+3*(i%2),i*.105,.16,180,5000) for i in range(9)]}
ALVO={'choque':-23,'zumbe':-33,'baque':-25,'pop2':-32,'agua':-31,'fundo':-30,'casca':-29,'gosma':-30,'espreme':-30,'ziper':-28,'mergulho':-27,'esgoto':-34,'clique':-30,'corrente':-32,'aviao':-29,'camera':-28,'passos':-31,'geladeira':-24,'porta':-28,'folha':-33,'pop':-31,'carta':-31,'boing':-27,'papel':-31,'couro':-30,'contagem':-34,'plateia':-28,'vidrinho':-33,'gongo':-24,'asas':-33,'buzina':-29,'falcao':-28,'trem':-29,'bolhas':-29,'samba':-27,'miau':-25,'trinco':-27,'alfinete':-27,'tambor':-26,'racha':-27,'coruja':-21,'rasgo':-23,'grilos':-38,'patinhas':-31,'amassa':-27,'guincho':-25,'sopro':-29,'susto':-26,'talher':-31,'apito':-31,'revoada':-25,'timpano':-24}
fx=np.zeros((N+SR*4,2))
for e in E['eventos']:
    z=np.zeros((SR*5,2));t0=max(0,int(e['t']*SR))
    for n,g,at,du,lo,hi in M[e['n']]:
        x=som(n);L=int((e.get('dur',1.) if du=='d' else du)*SR);x=x[:L] if len(x)>=L else x
        x=corta(x,lo,hi);x/=np.abs(x).max()+1e-9;f=min(len(x)//2,int((.25 if du=='d' else .12)*SR));x[-f:]*=np.linspace(1,0,f)[:,None]**1.5
        a=int(.006*SR);x[:a]*=np.linspace(0,1,a)[:,None]
        if du=='d':a=min(int(.06*SR),len(x)//3);x[:a]*=np.linspace(0,1,a)[:,None]
        i=int(at*SR);m=min(len(x),len(z)-i);z[i:i+m]+=x[:m]*db(g+e['db'])
    if e['n'] in ALVO:
        w=int(.4*SR);r=max(rms(z[k:k+w]) for k in range(0,SR,SR//10));z*=min(db(ALVO[e['n']]+.4*e['db'])/r,db(-7)/np.abs(z).max())
    m=min(len(z),len(fx)-t0);fx[t0:t0+m]+=z[:m]
fx=fx[:N]
v=np.zeros((N,2));q=le(sys.argv[1],1,E['off'])[:,0];q=corta(q[:,None],75)[:,0];m=min(N,len(q))
# nível da voz igual do começo ao fim: ganho lento medido só onde há fala
e=q**2;fa=(np.convolve(np.abs(q)[::48],np.ones(200)/200,'same').repeat(48)[:len(q)]>db(-42));fa=np.r_[fa,np.zeros(len(q)-len(fa),bool)];J=int(5*SR);cs=lambda z:np.r_[0,np.cumsum(z)];a_=np.clip(np.arange(len(q))-J//2,0,None);b_=np.clip(np.arange(len(q))+J//2,None,len(q));E1,F1=cs(e*fa),cs(fa*1.);nv=np.sqrt((E1[b_]-E1[a_])/(F1[b_]-F1[a_]).clip(SR*.3)+1e-9);q=q*(db(-20)/nv).clip(.4,3.2)**.85
at=np.abs(q[:m])>db(-40);v[:m]=(q[:m]*db(-18)/rms(q[:m][at]))[:,None]
# compressão leve da voz
b=np.sqrt(sosfilt(butter(1,12/(SR/2),output='sos'),v[:,0]**2).clip(1e-9));g=np.where(b>db(-17),(b/db(-17))**-.35,1.);v*=g[:,None]
mu=le(sys.argv[2],2,float(os.environ.get('INICIO_MUSICA','0')));T=os.environ.get('TRILHA')=='1' # trilha.py já entrega nivelada e no tempo
if not T:mu=mu[int(np.argmax(np.abs(mu).max(1)>.02)):]
assert len(mu)>=N-SR*2,('música curta',len(mu)/SR,FIM);mu=np.vstack([mu,np.zeros((max(0,N-len(mu)),2))])[:N]
# nivela a música em trechos longos para nunca subir/descer sozinha e abre espaço no médio para a voz
w=np.sqrt(sosfilt(butter(1,.25/(SR/2),output='sos'),np.r_[(mu**2).mean(1)[::-1],(mu**2).mean(1)])[N:].clip(1e-9));mu*=1 if T else (np.median(w)/w).clip(.5,3.5)[:,None]
med=corta(mu,900,3800);mu=mu-.45*med;mu*=db(float(os.environ.get('NIVEL_MUSICA','-30.5')))/rms(mu);f=int(1.6*SR);mu[-f:]*=np.linspace(1,0,f)[:,None]**1.3;mu[:int(.02*SR)]*=np.linspace(0,1,int(.02*SR))[:,None]
np.save(D+'mu.npy',mu.astype(np.float32));np.save(D+'fx.npy',fx.astype(np.float32))
# os sons cedem um pouco sob a voz
s=np.sqrt(sosfilt(butter(1,5/(SR/2),output='sos'),v[:,0]**2).clip(1e-9));fx*=(1-.62*(s/db(-22)).clip(0,1))[:,None]
o=v+mu+fx;o=np.tanh(o*1.05)/1.05
p=sp.Popen(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14.5:TP=-2:LRA=11:linear=true,aresample=192000,alimiter=limit=.78:attack=3:release=60:level=disabled,aresample=48000','-c:a','pcm_s16le',sys.argv[3]],stdin=sp.PIPE);p.communicate(o.astype(np.float32).tobytes());print('ok',FIM)
