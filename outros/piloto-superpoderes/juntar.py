"""juntar.py SAIDA.mp4 — junta o episódio inteiro: abertura, coruja, falcoa, polvo, poraquê, bônus do besouro, tamarutaca e encerramento.
A abertura e a tamarutaca foram montadas num arquivo só; o corte é na troca de capítulo, em "Chegou a hora de tirar o pano"."""
import subprocess as sp,sys,numpy as np
V='/home/user/jogo/previas/outros/piloto-superpoderes/';S='/dev/shm/pil/';A=V+'piloto-abertura-tamarutaca.mp4';C=599;SR=48000
P=[(A,0,C),(V+'piloto-5-coruja.mp4',0,None),(V+'piloto-4-falcao.mp4',0,None),(V+'piloto-3-polvo.mp4',0,None),(S+'poraque.mp4',0,None),(S+'besouro.mp4',0,None),(A,C,None),(V+'piloto-final.mp4',0,None)]
nq=lambda f:int(sp.check_output(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',f]).decode().strip().strip(','))
au=[];t=0;fl=[]
for i,(f,a,b) in enumerate(P):
    b=b or nq(f);x=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2)
    i0,i1=a*SR//24,b*SR//24;y=np.zeros((i1-i0,2),np.float32);z=x[i0:i1];y[:len(z)]=z
    e=int((.45 if i==0 else .12)*SR);y[-e:]*=np.linspace(1,0,e)[:,None];n=int((.25 if i==6 else .01)*SR);y[:n]*=np.linspace(0,1,n)[:,None]
    au.append(y);fl.append(f"[{i}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{i}]");print(f'{int(t//60)}:{t%60:04.1f}',f.split('/')[-1],round((b-a)/24,2));t+=(b-a)/24
np.concatenate(au).tofile(S+'tudo.f32');print('total',round(t,2))
fl.append(''.join(f'[v{i}]' for i in range(len(P)))+f'concat=n={len(P)}:v=1[v]')
sp.check_call(['ffmpeg','-y','-v','error']+sum([['-i',p[0]] for p in P],[])+['-f','f32le','-ar',str(SR),'-ac','2','-i',S+'tudo.f32','-filter_complex',';'.join(fl),'-map','[v]','-map',f'{len(P)}:a','-c:v','libx264','-preset','medium','-b:v','4350k','-maxrate','14M','-bufsize','20M','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-af','aresample=192000,alimiter=limit=0.80:attack=2:release=60:level=false,aresample=48000','-c:a','aac','-b:a','256k','-movflags','+faststart',sys.argv[1]])
