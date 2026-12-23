"""trilha.py CENAS.json SAIDA.wav — monta a trilha por capítulos, como os canais do gênero: uma música por assunto,
troca suave (sobreposição) na virada, todas no mesmo volume, e queda macia antes do golpe.
CENAS.json: {"fim":s,"musicas":[{"arq":..,"de":s,"ate":s,"inicio":s}],"quedas":[[t0,t1,dB]]}"""
import sys,json,subprocess as sp,numpy as np
from scipy.signal import butter,sosfiltfilt
SR=48000;C=json.load(open(sys.argv[1]));N=int(C['fim']*SR);X=C.get('troca',1.4);db=lambda x:10**(x/20)
def le(a,ss):return np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',str(ss),'-i',a,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
def nivel(x): # nível lento, simétrico, medido com ponderação parecida com a do ouvido (menos grave)
    h=sosfiltfilt(butter(1,150/(SR/2),'high',output='sos'),x,axis=0);p=(h**2).mean(1);w=int(5*SR);c=np.r_[0,np.cumsum(p)];i=np.arange(len(p));a=np.clip(i-w//2,0,None);b=np.clip(i+w//2,None,len(p));return np.sqrt((c[b]-c[a])/(b-a)+1e-10)
o=np.zeros((N,2));M=C['musicas']
for k,m in enumerate(M):
    t0=m['de']-(X/2 if k else 0);t1=m['ate']+(X/2 if k<len(M)-1 else 0);L=int((t1-t0)*SR);x=le(m['arq'],m.get('inicio',0));assert len(x)>=L,(m['arq'],len(x)/SR,L/SR);x=x[:L]
    r=nivel(x);x*=(db(-24+m.get('db',0))/r).clip(.05,12)[:,None];f=int(X*SR);s=np.sin(np.linspace(0,np.pi/2,f))[:,None]
    if k:x[:f]*=s
    else:x[:int(.05*SR)]*=np.linspace(0,1,int(.05*SR))[:,None]
    if k<len(M)-1:x[-f:]*=s[::-1]
    i=int(t0*SR);n=min(L,N-i);o[i:i+n]+=x[:n]
t=np.arange(N)/SR
for a,b,g in C.get('quedas',[]):o*=(1-(1-db(g))*np.clip((t-a)/.5,0,1)*np.clip((b-t)/.6+1,0,1))[:,None]
p=sp.Popen(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',sys.argv[2]],stdin=sp.PIPE);p.communicate(o.astype(np.float32).tobytes());print('ok',len(M),'músicas',C['fim'])
