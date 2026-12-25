"""remenda.py ANTIGO.mp4 NOVO.mp4 PASTA cena1 cena2 ... — troca só algumas cenas de um vídeo já entregue: recodifica apenas o trecho entre os quadros-chave vizinhos e copia o resto (som intocado)."""
import sys,subprocess as sp,os,json,bisect
A,N,P,*so=sys.argv[1:];sys.argv=[sys.argv[0]]
from render import cortes
F=24;W='/dev/shm/ep3/remendo/';os.makedirs(W,exist_ok=True)
r=lambda *a,**k:sp.run(['ffmpeg','-nostdin','-y','-v','error',*map(str,a)],check=True,**k)
q=sp.run(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts_time,flags','-of','csv=p=0',A],capture_output=True,text=True).stdout.split()
tot=len(q);K=sorted(round(float(l.split(',')[0])*F) for l in q if 'K' in l.split(',')[1]);print(tot,'quadros',len(K),'chaves')
C={f.__name__:(round(a*F),round(b*F)) for i,a,b,f in cortes()};J=[]
for n in sorted(so,key=lambda n:C[n]):
    a,b=C[n];k0=K[bisect.bisect_right(K,a)-1];i=bisect.bisect_left(K,b);k1=K[i] if i<len(K) else tot
    if J and k0<J[-1][1]:J[-1][1]=max(k1,J[-1][1]);J[-1][2].append(n)
    else:J.append([k0,k1,[n]])
r('-i',A,'-map','0:v','-c','copy','-bsf:v','h264_mp4toannexb','-f','segment','-segment_frames',','.join(map(str,sorted({x for k0,k1,_ in J for x in (k0,k1) if 0<x<tot}))),'-segment_format','mpegts','-reset_timestamps','1',W+'c%03d.ts')
marcas=sorted({0,tot,*[x for j in J for x in j[:2]]});L=[]
X='-c:v libx264 -preset medium -pix_fmt yuv420p -crf 20 -maxrate 14M -bufsize 28M -color_primaries bt709 -color_trc bt709 -colorspace bt709'.split()
for i,(a,b) in enumerate(zip(marcas,marcas[1:])):
    j=[x for x in J if x[0]==a and x[1]==b]
    if not j:L.append((W+f'c{i:03d}.ts',b-a));continue
    ent=['-ss',f'{max(0,a/F-.01):.5f}','-t',f'{(b-a)/F+.3:.4f}','-i',A];fi=[];cur=a;nn=0;ps=[]
    def velho(x,y):
        global nn
        if y>x:fi.append(f'[0:v]trim=start_frame={x-a}:end_frame={y-a},setpts=PTS-STARTPTS[p{nn}]');ps.append(f'[p{nn}]');nn+=1
    for m,n in enumerate(j[0][2]):
        x,y=C[n];velho(cur,x);ent+=['-i',f'{P}/{n}.mp4'];fi.append(f'[{m+1}:v]setpts=PTS-STARTPTS,format=yuv420p[p{nn}]');ps.append(f'[p{nn}]');nn+=1;cur=y
    velho(cur,b);s=W+f'n{i:03d}.ts';r(*ent,'-filter_complex',';'.join(fi)+';'+''.join(ps)+f'concat=n={nn}:v=1,setpts=N/{F}/TB[v]','-map','[v]','-r',F,*X,'-f','mpegts',s);L.append((s,b-a))
for s,n in L:
    m=int(sp.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',s],capture_output=True,text=True).stdout.split()[0].strip(','))
    assert m==n,('QUADROS',s,m,'esperado',n)
open(W+'l.txt','w').write(''.join(f"file '{s}'\nduration {n/F:.6f}\n" for s,n in L))
r('-f','concat','-safe','0','-i',W+'l.txt','-i',A,'-map','0:v','-map','1:a','-c','copy','-video_track_timescale','12288','-movflags','+faststart',N);print('pronto',os.path.getsize(N)/2**20,'MiB',J)
