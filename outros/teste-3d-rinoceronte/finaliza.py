"""Junta as tomadas, faz a cor (brilho, vinheta, grão leve) e o som (ambiente + um passo pesado em cada pata que toca o chão).
uso: python3 finaliza.py PASTA_QUADROS SAIDA.mp4 [passo_dos_quadros]"""
import cv2,numpy as np,subprocess,sys,os,glob
from scipy.io import wavfile
from scipy.signal import butter,sosfiltfilt
P,SAI=sys.argv[1:3];Z=int(sys.argv[3]) if len(sys.argv)>3 else 1
FPS=24;TOM=[('A',60,6),('B',48,20),('C',60,0)];S='/dev/shm/ob/som/';SR=48000;W,H=1920,1080
def ff(f,mono=False):
    a=np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',S+f,'-ac','1' if mono else '2','-ar',str(SR),'-f','f32le','-']),'f4').astype('f8');return a if mono else a.reshape(-1,2)
def corta(x,lo,hi):
    if lo:x=sosfiltfilt(butter(2,lo,'high',fs=SR,output='sos'),x,axis=0)
    if hi:x=sosfiltfilt(butter(2,hi,'low',fs=SR,output='sos'),x,axis=0)
    return x
T=sum(n for _,n,_ in TOM)/FPS;N=int(T*SR);mix=np.zeros((N,2))
def amb(f,g,lo,hi,ini=0):
    a=corta(ff(f),lo,hi)[int(ini*SR):][:N];a=a/np.sqrt((a**2).mean())*10**(g/20);mix[:len(a)]+=a
amb('aves.wav',-33,250,None);amb('grilos.wav',-44,300,7000);amb('vento.wav',-34,90,2600)
pa=corta(ff('passos.wav',True),40,2600);e=np.abs(pa);bl=int(.01*SR);env=e[:len(e)//bl*bl].reshape(-1,bl).max(1);ini=[];k=0
while k<len(env):
    if env[k]>.25*env.max():ini.append(max(0,k*bl-int(.012*SR)));k+=40
    else:k+=1
PAS=[pa[i:i+int(.42*SR)] for i in ini];bq=corta(ff('baque2.wav',True),30,150);rng=np.random.default_rng(3);t0=0;n=0;marcas=[]
for t,q,fase in TOM:
    for q0 in(28,4,18,43):
        for c in range(-2,5):
            f=q0+47.2*c-fase
            if -2<f<q-2:
                i=int((t0+f/FPS)*SR);marcas.append(round(t0+f/FPS,2));g={'A':.8,'B':1.0,'C':1.15}[t]*rng.uniform(.85,1.1)*(1 if q0 in(28,4) else .8)
                for x,v in((PAS[n%len(PAS)],.16),(bq,.30)):
                    x=x/np.abs(x).max()*np.minimum(1,np.arange(len(x))[::-1]/(.08*SR));j=max(0,i);y=x[j-i:][:N-j];mix[j:j+len(y)]+=(y*v*g)[:,None]
                n+=1
    t0+=q/FPS
fa=int(.25*SR);mix[:fa]*=np.linspace(0,1,fa)[:,None];fb=int(.5*SR);mix[-fb:]*=np.linspace(1,0,fb)[:,None]
w='/dev/shm/ob/som/mix.wav';wavfile.write(w,SR,(np.clip(mix,-1,1)*32767).astype('i2'));print('passos em',sorted(marcas))
yy,xx=np.mgrid[0:H,0:W];vin=(1-.22*np.clip(((xx/W-.5)**2*1.1+(yy/H-.5)**2)*2.2,0,1)**1.2)[...,None].astype('f');G=[np.random.default_rng(i).normal(0,1,(H//2,W//2)).astype('f') for i in range(6)]
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',w,'-af','loudnorm=I=-18:TP=-2:LRA=9','-c:v','libx264','-crf','15','-preset','slow','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','256k','-ar','48000','-shortest','-movflags','+faststart',SAI],stdin=subprocess.PIPE)
k=0
for t,q,_ in TOM:
    for f in range(q):
        a=cv2.imread(f'{P}/{t}{f//Z*Z:04d}.png').astype('f')/255;a=np.clip(cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4),0,1)
        a=np.clip(a+.35*(a-cv2.GaussianBlur(a,(0,0),1.3)),0,1)
        br=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA);br=np.clip(br-.62,0,1)*1.4;br=cv2.resize(cv2.GaussianBlur(br,(0,0),14),(W,H))*np.array([.55,.8,1],'f');a=1-(1-a)*(1-br*.55)
        a=a*vin;l=a.mean(2,keepdims=True);a=l+(a-l)*1.06;a=a+(a-.5)*.10*(1-np.abs(2*a-1));a+=cv2.resize(G[k%6],(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*.007
        p.stdin.write((np.clip(a,0,1)*255+.5).astype('u1').tobytes());k+=1
p.stdin.close();assert p.wait()==0;print(k,'quadros')
