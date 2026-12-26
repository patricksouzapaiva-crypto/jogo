"""monta.py SOM.wav SAIDA.mp4 [baixa] — junta uma cena por arquivo com o som do episódio (1080p de entrega; baixa = 960x540)."""
import sys,subprocess as sp,os
sys.argv,av=[sys.argv[0]],sys.argv[1:]
from render5 import R;cortes=R.cortes
P='/dev/shm/ep5/cenas/';C=list(cortes());L=[f'{P}{f.__name__}.mp4' for *_,f in C];falta=[x for x in L if not os.path.exists(x)];assert not falta,('faltam',len(falta),falta[:5])
from concurrent.futures import ThreadPoolExecutor as T
def nq(x):return int(sp.run(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',x],capture_output=True,text=True).stdout.strip().strip(','))
with T(4) as t:N=list(t.map(nq,L))
[print('QUADROS',x,n,round((b-a)*24)) for x,n,(i,a,b,g) in zip(L,N,C) if n!=round((b-a)*24)];print(sum(N),'quadros =',sum(N)/24,'s')
open(P+'lista.txt','w').write(''.join(f"file '{x}'\n" for x in L))
co=['-c:v','libx264','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart']
co+=['-vf','scale=960:-2','-preset','veryfast','-crf','25','-c:a','aac','-b:a','160k'] if 'baixa' in av else ['-preset','medium','-crf','19','-maxrate','16M','-bufsize','32M','-c:a','aac','-b:a','320k']
sp.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',P+'lista.txt','-i',av[0],'-map','0:v','-map','1:a']+co+['-shortest',av[1]],check=True);print('pronto',os.path.getsize(av[1])//2**20,'MiB')
