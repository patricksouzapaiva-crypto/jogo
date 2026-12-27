"""encaixa.py ANTIGO.mp4 NOVO.mp4 PASTA_CENAS : troca só os trechos corrigidos no vídeo pronto.
PASTA_CENAS tem AAAAA_BBBBB.mp4 (quadros [A,B) da cena nova). Os trechos vão de quadro-chave a quadro-chave (GOP fechado): o resto do vídeo e todo o áudio são copiados sem recomprimir."""
import sys,os,glob,subprocess as S
from multiprocessing.pool import ThreadPool
V,O,C=sys.argv[1:4];T='/dev/shm/r/enc/';os.makedirs(T,exist_ok=True);F=24;W,H=1920,1080;TOT=int(S.check_output(f"ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 {V}",shell=True))
K=[round(float(l)*F) for l in S.check_output(f"ffprobe -v error -select_streams v -show_entries packet=pts_time,flags -of csv=p=0 {V} | grep K | cut -d, -f1",shell=True,text=True).split()]+[TOT]
cenas=sorted((int(os.path.basename(p)[:5]),int(os.path.basename(p)[6:11]),p) for p in glob.glob(C+'/*_*.mp4'))
B=[]
for a,b,p in cenas:
    x=max(k for k in K if k<=a);y=min(k for k in K if k>=b)
    if B and x<=B[-1][1]:B[-1][1]=max(y,B[-1][1]);B[-1][2].append((a,b,p))
    else:B.append([x,y,[(a,b,p)]])
print('trechos',[(x,y,round((y-x)/F,1)) for x,y,_ in B],'segundos trocados',sum(y-x for x,y,_ in B)/F,flush=True)
def le(p,ini,n):
    cmd=['ffmpeg','-nostdin','-v','error']+(['-ss',f'{max(0,ini-.5)/F:.5f}'] if ini else [])+['-i',p,'-fps_mode','passthrough','-frames:v',str(n),'-f','rawvideo','-pix_fmt','yuv420p','-threads','2','-'];return S.Popen(cmd,stdout=S.PIPE,bufsize=1<<22)
N=W*H*3//2
def faz(b):
    x,y,cs=b;s=T+f'n{x:05d}.ts'
    e=S.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt yuv420p -s {W}x{H} -r {F} -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -i - -c:v libx264 -preset medium -crf 18 -maxrate 14M -bufsize 28M -threads 2 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -f mpegts {s}'.split(),stdin=S.PIPE)
    velho=le(V,x,y-x);novo={a:(le(p,0,c-a),c) for a,c,p in cs};at=None
    for i in range(x,y):
        q=velho.stdout.read(N);assert len(q)==N,(i,'velho')
        if i in novo:at=novo[i]
        if at and i<at[1]:q=at[0].stdout.read(N);assert len(q)==N,(i,'novo')
        e.stdin.write(q)
    e.stdin.close();assert e.wait()==0;return x,y,s
R=ThreadPool(2).map(faz,B)
L=[];p=0
for x,y,s in R+[(TOT,TOT,None)]:
    if x>p:
        o=T+f'v{p:05d}.ts';S.run(['ffmpeg','-nostdin','-y','-v','error']+(['-ss',f'{(p+.4)/F:.5f}'] if p else [])+['-i',V,'-map','0:v','-c','copy','-frames:v',str(x-p),'-bsf:v','h264_mp4toannexb','-f','mpegts',o],check=True);L.append((o,x-p))
    if s:L.append((s,y-x))
    p=y
for o,n in L:
    m=int(S.check_output(f"ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 {o}",shell=True).split()[0]);assert m==n,(o,m,n)
open(T+'lista.txt','w').write(''.join(f"file '{o}'\nduration {n/F:.9f}\n" for o,n in L))
S.run(['ffmpeg','-nostdin','-y','-v','error','-f','concat','-safe','0','-i',T+'lista.txt','-i',V,'-map','0:v','-map','1:a','-c','copy','-video_track_timescale','12288','-movflags','+faststart',O],check=True)
for o,_ in L:os.remove(o)
print('PRONTO',O,os.path.getsize(O),flush=True)
