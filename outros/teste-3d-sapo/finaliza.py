"""Junta as tomadas, faz a cor (brilho, vinheta, grão leve) e o som (riacho, mata, língua, boca).
uso: python3 finaliza.py PASTA_QUADROS SAIDA.mp4 [passo_dos_quadros]"""
import cv2,numpy as np,subprocess,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfiltfilt
P,SAI=sys.argv[1:3];Z=int(sys.argv[3]) if len(sys.argv)>3 else 1
FPS=24;TOM=[('A',56),('B',36),('C',76)];S='/dev/shm/sapo/som_';SR=48000;W,H=1920,1080
def corta(x,lo,hi):
    if lo:x=sosfiltfilt(butter(2,lo,'high',fs=SR,output='sos'),x,axis=0)
    if hi:x=sosfiltfilt(butter(2,hi,'low',fs=SR,output='sos'),x,axis=0)
    return x
def ff(f):return np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',S+f+'.wav','-ac','2','-ar',str(SR),'-f','f32le','-']),'f4').astype('f8').reshape(-1,2)
T=sum(n for _,n in TOM)/FPS;N=int(T*SR);mix=np.zeros((N,2))
def amb(f,g,lo,hi,ini=0):
    a=corta(ff(f),lo,hi)[int(ini*SR):][:N];a=a/np.sqrt((a**2).mean())*10**(g/20);mix[:len(a)]+=a
def som(f,t,pico,lo,hi,dur=None,sobe=.004):
    a=corta(ff(f),lo,hi);a=a[:int(dur*SR)] if dur else a;a=a/np.abs(a).max()*pico;n=len(a);k=np.minimum(1,np.arange(n)/(sobe*SR))*np.minimum(1,np.arange(n)[::-1]/(.06*SR));i=int(t*SR);a=(a*k[:,None])[:N-i];mix[i:i+len(a)]+=a
amb('riacho',-31,120,6000,.5);amb('mata',-34,250,9000)
C0=(56+36)/FPS                                    # começo da câmera lenta
som('molhado2',C0+.30,.07,150,3800,.9,.05)        # a boca abre e a língua sai
som('gruda',C0+1.05,.30,90,5200)                  # gruda no inseto
som('molhado',C0+1.70,.12,120,4200)               # língua volta
som('boca',C0+2.12,.13,90,2600)                   # a boca fecha
som('mastiga',C0+2.35,.06,150,3200,.6)            # mastiga
fa=int(.25*SR);mix[:fa]*=np.linspace(0,1,fa)[:,None];fb=int(.5*SR);mix[-fb:]*=np.linspace(1,0,fb)[:,None]
w='/dev/shm/sapo/mix.wav';wavfile.write(w,SR,(np.clip(mix,-1,1)*32767).astype('i2'))
yy,xx=np.mgrid[0:H,0:W];vin=(1-.20*np.clip(((xx/W-.5)**2*1.1+(yy/H-.5)**2)*2.2,0,1)**1.2)[...,None].astype('f');G=[np.random.default_rng(i).normal(0,1,(H//2,W//2)).astype('f') for i in range(6)]
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',w,'-af','loudnorm=I=-18:TP=-2:LRA=9','-c:v','libx264','-crf','16','-preset','slow','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','256k','-ar','48000','-shortest','-movflags','+faststart',SAI],stdin=subprocess.PIPE)
k=0
for t,q in TOM:
    for f in range(q):
        a=cv2.imread(f'{P}/{t}{f//Z*Z:04d}.png').astype('f')/255;a=np.clip(cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4),0,1)
        a=np.clip(a+.30*(a-cv2.GaussianBlur(a,(0,0),1.3)),0,1)
        br=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA);br=np.clip(br-.66,0,1)*1.4;br=cv2.resize(cv2.GaussianBlur(br,(0,0),14),(W,H))*np.array([.8,.95,1],'f');a=1-(1-a)*(1-br*.45)
        a=a*vin;l=a.mean(2,keepdims=True);a=l+(a-l)*1.06;a=a+(a-.5)*.10*(1-np.abs(2*a-1));a+=cv2.resize(G[k%6],(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*.007
        p.stdin.write((np.clip(a,0,1)*255+.5).astype('u1').tobytes());k+=1
p.stdin.close();assert p.wait()==0;print(k,'quadros')
