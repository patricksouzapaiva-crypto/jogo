"""confere7.py VIDEO : duração, tamanho, som (LUFS/pico/chiado/silêncio do suspense), quadros parados, pretos e cenas repetidas"""
import subprocess as sp,sys,re,numpy as np,os,json
sys.argv,V=[sys.argv[0]],sys.argv[1]
from render7 import R
C=list(R.cortes());print(len(C),'cenas')
for (i,a,b,f),(j,c,d,h) in zip(C,C[1:]):abs(b-c)>.045 and print('BURACO',b,c)
print(sp.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,duration:format=size','-of','compact',V],capture_output=True,text=True).stdout)
e=sp.run(['ffmpeg','-nostdin','-i',V,'-af','ebur128=peak=true','-vn','-f','null','-'],capture_output=True,text=True).stderr;print(*[l.strip() for l in e[e.rindex('Summary'):].split('\n') if re.search(r'I:|LRA:|Peak:',l)])
x=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',V,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32);dB=lambda a,b:round(20*np.log10(np.sqrt((x[int(a*48e3):int(b*48e3)]**2).mean())+1e-9),1)
print('suspense 138.2-140.2:',dB(138.2,140.2),'dB | antes',dB(130,136),'| fim',dB(len(x)/48e3-.25,len(x)/48e3-.02))
W,H=160,90;q=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',V,'-vf',f'scale={W}:{H},format=gray','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,H,W).astype(np.int16)
d=np.abs(np.diff(q,axis=0)).mean((1,2));print('quadros',len(q));k=0
for i,z in enumerate(np.append(d,9)):
    if z<.05:k+=1
    else:k>24 and print('PARADO',round((i-k)/24,2),'-',round(i/24,2));k=0
m=q.mean((1,2));P=[i for i in range(len(q)) if m[i]<6];P and print('ESCURO',round(P[0]/24,2),'..',round(P[-1]/24,2),len(P),'quadros')
