"""encaixa.py FINAL.mp4 PASTA_NOVAS SAI.mp4 : troca as seis telas de número dentro do vídeo pronto sem regravar o resto
(corta nos quadros-chave e copia os pacotes; só as telas novas são codificadas, com os mesmos ajustes do final.sh).
crf 22 porque o cabeçalho (PPS) precisa sair igual ao do arquivo final; a zona b=1.8 dá mais qualidade sem mudar o cabeçalho."""
import sys,os,av,subprocess as sp,bisect
from fractions import Fraction as Fr
from estica import INS
F,P,S=sys.argv[1:4];N=['e6_00_titulo6','e5_00_titulo5','e4_00_titulo4','e3_00_titulo3','e2_00_titulo2','e1_00_titulo1']
i0=av.open(F);v=i0.streams.video[0];tb=v.time_base;st=round(1/24/tb);pk=[p for p in i0.demux(v) if p.dts is not None];base=min(p.pts for p in pk)
q=lambda p:round((p.pts-base)/st);K=[q(p) for p in pk if p.is_keyframe];tot=len(pk);pk=[(q(p),p) for p in pk];print('quadros',tot,'chaves',len(K));dly=base-pk[0][1].dts
INI=[1020,4138,6301,9773,12464,15584];X=['-c:v','libx264','-preset','medium','-pix_fmt','yuv420p','-crf','22','-x264-params','zones=0,9999,b=1.8','-maxrate','14M','-bufsize','28M','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-threads','4']
seg=[];cur=0;proc=[]
for a,(b,n),nm in zip(INI,INS,N):
    assert b in K,('sem chave no fim',b);k=K[bisect.bisect_right(K,a)-1];seg.append(('c',cur,k));o=f'{P}/{nm}.mp4'
    if k==a:c=['ffmpeg','-nostdin','-y','-v','error','-i',f'{P}/{nm}.mkv']
    else:c=['ffmpeg','-nostdin','-y','-v','error','-ss',f'{max(0,k/24-.01):.4f}','-i',F,'-i',f'{P}/{nm}.mkv','-filter_complex',f'[0:v]trim=end_frame={a-k},setpts=N/24/TB,setsar=0[a];[1:v]setpts=N/24/TB,setsar=0[b];[a][b]concat=n=2:v=1,setpts=N/24/TB,fps=24[v]','-map','[v]']
    if not os.path.exists(o):proc.append(sp.Popen(c+X+[o]))
    seg.append(('n',o,b-a+n+a-k));cur=b;print(nm,'inicio',a,'chave',k)
    if len(proc)%2==0:[p.wait() for p in proc]
seg.append(('c',cur,tot));[p.wait() for p in proc]
o=av.open(S,'w',options={'movflags':'+faststart'});w=o.add_stream_from_template(v);w.time_base=tb;ex=bytes(v.codec_context.extradata);pos=0;ld=None
def poe(ps,de,ate):
    global ld,pos
    L=[x for x in ps if de<=x[0]<ate];assert len(L)==ate-de,(len(L),ate-de);assert L[0][1].is_keyframe
    # dts novos em ordem, pts pelo número do quadro
    for j,(f,p) in enumerate(L):
        f-=de;p.pts=(pos+f)*st+dly;p.dts=(pos+j)*st;assert p.dts<=p.pts;p.duration=st;p.time_base=tb;p.stream=w;o.mux(p)
    pos+=ate-de
for s in seg:
    if s[0]=='c':poe(pk,s[1],s[2])
    else:
        m=av.open(s[1]);vv=m.streams.video[0];e=bytes(vv.codec_context.extradata);assert e==ex,('cabeçalho diferente',e.hex(),ex.hex());L=[p for p in m.demux(vv) if p.dts is not None];z=min(p.pts for p in L);sv=round(1/24/vv.time_base);poe([(round((p.pts-z)/sv),p) for p in L],0,s[2])
o.close();print('total',pos,'=',pos/24)
