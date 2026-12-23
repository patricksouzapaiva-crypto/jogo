"""conferir.py video_final.mp4 voz.json — ritmo de cortes, imagem parada, quadro preto, volume e fim da voz."""
import sys,subprocess as sp,numpy as np,json,re
v=sys.argv[1];W=json.load(open(sys.argv[2]));fv=W[-1][2]-W[0][1]
r=sp.Popen(['ffmpeg','-v','error','-i',v,'-vf','scale=64:36,format=gray','-f','rawvideo','-'],stdout=sp.PIPE).stdout.read();F=np.frombuffer(r,np.uint8).reshape(-1,36*64).astype(float)
d=np.abs(np.diff(F,axis=0)).mean(1);par=0;mx=(0,0)
for i,k in enumerate(d):
    par=par+1 if k<.05 else 0
    if par>mx[0]:mx=(par,i)
c=[i for i in range(1,len(d)) if d[i]>14 and d[i]>4*np.median(d[max(0,i-12):i+12])];print('quadros',len(F),round(len(F)/24,2),'s | cortes',len(c),'| parada máx',mx[0],'q em',round(mx[1]/24,1),'s | pretos',int((F.mean(1)<6).sum()))
o=sp.run(['ffmpeg','-hide_banner','-i',v,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;print(re.sub(r'\s+',' ',o[o.rfind('Summary'):])[:300])
x=np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',str(fv-1),'-i',v,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32);print('fim da voz',round(fv,2),'dB a cada .25s:',[int(20*np.log10(np.sqrt((x[i:i+4000]**2).mean())+1e-9)) for i in range(0,len(x)-4000,4000)])
