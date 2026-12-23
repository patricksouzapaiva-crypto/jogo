"""emenda_musica.py entrada.wav ini fim dur saida.wav — repete o trecho contínuo num ponto de batida igual (correlação), sem corte audível."""
import sys,subprocess as sp,numpy as np;from scipy.signal import fftconvolve
a,i,f,d,o=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5];R=48000
x=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',a,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2)[int(i*R):int(f*R)].astype(float)
m=x.mean(1);L=2*R;melhor=(0,0,0)
# procura (saída no fim, entrada no começo) com a forma de onda mais parecida em 2 s
for s in np.arange(len(m)/R-14,len(m)/R-3,.5357):
    q=m[int(s*R):int(s*R)+L];h=m[:int(26*R)];c=fftconvolve(h,q[::-1],'valid');e=np.sqrt(np.convolve(h**2,np.ones(8),'same').cumsum());E=np.r_[0,np.cumsum(h**2)];n=np.sqrt((E[L:]-E[:-L])*(q**2).sum())+1e-9;k=c/n[:len(c)];j=int(np.argmax(k))
    if k[j]>melhor[0]:melhor=(k[j],int(s*R),j)
print('semelhança',round(melhor[0],3),'sai',melhor[1]/R,'entra',melhor[2]/R)
_,s,j=melhor;c=int(.35*R);g=np.sqrt(np.linspace(0,1,c))[:,None];y=x[:s+c].copy()
while len(y)<d*R:
    b=x[j:];y=np.vstack([y[:-c],y[-c:]*g[::-1]+b[:c]*g,b[c:s+c-0]]) if len(y)==s+c else np.vstack([y,b])
    if len(b)<c:break
    if len(y)<d*R:y=y[:len(y)-(len(x)-s-c)] if len(x)-s-c>0 else y
y=y[:int(d*R)];p=sp.Popen(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(R),'-ac','2','-i','-','-c:a','pcm_s16le',o],stdin=sp.PIPE);p.communicate(y.astype(np.float32).tobytes());print(len(y)/R)
