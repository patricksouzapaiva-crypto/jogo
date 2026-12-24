"""monta.py SOM.wav SAIDA.mp4 [baixa] — amostra aprovada (0 a INI) + uma cena por arquivo + som do episódio.
baixa: 960x540, leve, para o celular; sem isso: 1080p de entrega."""
import sys,subprocess as sp,os
sys.argv,av=[sys.argv[0]],sys.argv[1:]
from render import cortes
P='/tmp/claude-0/outros/ep2-humanos/';L=[P+'amostra-ep2-v1.mp4']+[f'{P}cenas/{f.__name__}.mp4' for *_,f in cortes()]
f=[x for x in L if not os.path.exists(x)];assert not f,('faltam',len(f),f[:5])
def nq(x):return int(sp.run(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',x],capture_output=True,text=True).stdout.strip().strip(','))
tot=0
for x,(i,a,b,g) in zip(L[1:],cortes()):
    n=nq(x);e=round((b-a)*24);tot+=n
    if n!=e:print('QUADROS',x,n,e)
print('amostra',nq(L[0]),'+',tot,'quadros =',(nq(L[0])+tot)/24,'s')
open(P+'lista.txt','w').write(''.join(f"file '{x}'\n" for x in L))
co=['-c:v','libx264','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart']
co+=['-vf','scale=960:-2','-preset','veryfast','-crf','25','-c:a','aac','-b:a','160k'] if 'baixa' in av else ['-preset','medium','-crf','19','-maxrate','16M','-bufsize','32M','-c:a','aac','-b:a','320k']
sp.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',P+'lista.txt','-i',av[0],'-map','0:v','-map','1:a']+co+['-shortest',av[1]],check=True);print('pronto',os.path.getsize(av[1])//2**20,'MiB')
