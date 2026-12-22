"""Mixagem da cena do soco: água ao fundo, passinhos, couro esticando, casca partindo, baque, cacos caindo e bolhas. Tudo gravado de verdade."""
import soundfile as sf,numpy as np,sys;from scipy.signal import butter,sosfilt
D='/dev/shm/bl/sfx/';R=48000;T=9.625;X=np.zeros((int(T*R),2));r=np.random.default_rng(3)
def ler(n):a,_=sf.read(D+n+'.wav',always_2d=True);return np.repeat(a,2,1)[:,:2] if a.shape[1]==1 else a
def lp(a,f,o=2):return sosfilt(butter(o,f/(R/2),output='sos'),a,axis=0)
def hp(a,f):return sosfilt(butter(2,f/(R/2),'high',output='sos'),a,axis=0)
def por(a,t,g,pan=0.,fi=.005,fo=.06):
    a=a.copy();n=min(int(fi*R),len(a)//3);m=min(int(fo*R),len(a)//2);a[:n]*=np.linspace(0,1,n)[:,None];a[-m:]*=np.linspace(1,0,m)[:,None]**1.5;i=int(t*R);k=min(len(a),len(X)-i);X[i:i+k]+=a[:k]*g*np.array([1-max(0,pan),1+min(0,pan)])
def nivel(a,db):return a*10**(db/20)/(np.sqrt(np.mean(a**2))+1e-9)
fundo=nivel(lp(ler('fundo')[:len(X)],2600),-29);por(fundo,0,1,0,.5,.6)
p=hp(ler('patas'),180);on=[.65,.85,1.10,1.55,1.75,2.0,2.2,2.4,2.9,3.1,3.35] # passinhos na areia, só enquanto anda
for i,t in enumerate(np.arange(.10,2.32,.0767*2)):o=on[i%len(on)];a=lp(p[int((o-.01)*R):int((o+.13)*R)],5200);por(a/np.abs(a).max(),t+r.uniform(-.012,.012),.11*r.uniform(.6,1.),.35-.25*t/2.3)
b=ler('bolhas');por(lp(b[int(4.3*R):int(5.6*R)],6000),3.62,.6,-.1,.03,.4)
c=ler('couro');por(lp(c[int(2.0*R):int(2.95*R)],3800),5.02,.5,.1,.08,.15) # o braço armando
q=6.0;por(ler('impacto'),q,.42,-.15,.001,.2);por(ler('casca'),q+.005,.62,-.2,.001,.3);k=ler('baque');por(k[int(.07*R):int(3.2*R)],q,.60,-.1,.001,1.6)
por(b[int(13.7*R):int(16.8*R)],q+.12,.95,-.2,.05,1.2)
g=lp(ler('pecas'),3800)
for t,o,v,pn in((6.95,.14,.16,-.5),(7.2,.79,.11,-.7),(7.42,.2,.07,-.4)):por(g[int(o*R):int((o+.3)*R)],t,v,pn)
X=X-X.mean(0);pk=np.abs(X).max();X=np.tanh(X/pk*1.25)/np.tanh(1.25)*.84;f=int(.35*R);X[-f:]*=np.linspace(1,0,f)[:,None];sf.write(sys.argv[1],X,R);w=[round(20*np.log10(np.sqrt(np.mean(X[int(i*R/2):int((i+1)*R/2)]**2))+1e-9)) for i in range(19)];print('nível por meio segundo',w)
