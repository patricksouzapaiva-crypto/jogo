"""Sons de eletricidade feitos por síntese: grave e tonal, sem chiado, sem estalo e sem nada que lembre rádio."""
import numpy as np,subprocess as sp
SR=48000;D='/dev/shm/pil/sfx/'
from scipy.signal import butter,sosfilt
lp=lambda x,f:sosfilt(butter(4,f/(SR/2),output='sos'),x)
def grava(n,x):
    x=x/np.abs(x).max()*.8;x=np.stack([x,np.roll(x,180)],1)
    p=sp.Popen(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-',D+n+'.flac'],stdin=sp.PIPE);p.communicate(x.astype(np.float32).tobytes())
def tom(t,f):return sum(np.sin(2*np.pi*f*k*t+k*.7)/k**1.25 for k in range(1,9))
t=np.arange(int(3*SR))/SR
# zumbido de transformador, bem redondo
grava('zumbe',lp((tom(t,60)+.7*tom(t,120.4))*(1+.12*np.sin(2*np.pi*3.1*t)),700)*np.minimum(1,t/.05))
# descarga: pancada grave + rajada de pulsos curtos e graves (o poraquê descarrega em pulsos)
x=1.5*np.sin(2*np.pi*(46*t+9*np.exp(-t*18)))*np.exp(-t*7)
u=0.;g=np.random.default_rng(4)
while u<1.6:
    i=int(u*SR);k=np.arange(int(.05*SR))/SR;f=150+60*np.exp(-u*2);y=np.sin(2*np.pi*f*k)*np.exp(-k*95)+.45*np.sin(2*np.pi*f*2.5*k)*np.exp(-k*130);m=min(len(y),len(x)-i);x[i:i+m]+=.75*y[:m]*np.exp(-u*1.5);u+=.026+.012*u+.003*g.random()
x+=.35*tom(t,75)*np.exp(-t*2.1);grava('choque',lp(x,1500))
