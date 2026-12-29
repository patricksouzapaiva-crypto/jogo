"""troca.py FINAL.mp4 PASTA_NOVAS SAI.mp4 cena... : troca cenas (mesma duração; PESO=1.0 grava mais leve, padrão 1.8) dentro do vídeo pronto sem regravar o resto.
As cenas vêm de novas.py. Do quadro-chave anterior até o seguinte é regravado; o que não é da cena sai do próprio vídeo final."""
import sys,os,av,subprocess as sp,bisect
F,P,S=sys.argv[1:4];NM=sys.argv[4:];sys.argv=['x'];import render7 as r
C=sorted((round(a*24),round(b*24),f.__name__) for i,a,b,f in r.R.cortes() if f.__name__ in NM);assert len(C)==len(NM)
i0=av.open(F);v=i0.streams.video[0];tb=v.time_base;st=round(1/24/tb);pk=[p for p in i0.demux(v) if p.dts is not None];base=min(p.pts for p in pk)
q=lambda p:round((p.pts-base)/st);pk=[(q(p),p) for p in pk];K=sorted(n for n,p in pk if p.is_keyframe);tot=len(pk);dly=base-pk[0][1].dts
X=['-c:v','libx264','-preset','medium','-pix_fmt','yuv420p','-crf','22','-x264-params',f"zones=0,9999,b={os.environ.get('PESO','1.8')}",'-maxrate','14M','-bufsize','28M','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-threads','2']
G=[]  # grupos de cenas que dividem o mesmo trecho entre quadros-chave
for a,b,n in C:
    b=min(b,tot);k=K[bisect.bisect_right(K,a)-1];j=bisect.bisect_left(K,b);e=K[j] if j<len(K) else tot
    if G and k<G[-1][1]:G[-1][1]=max(e,G[-1][1]);G[-1][2].append((a,b,n))
    else:G.append([k,e,[(a,b,n)]])
PR=[]
for k,e,L in G:
    o=f'{P}/t_{k}.mp4';en=['-ss',f'{max(0,k/24-.01):.4f}','-i',F];fc=[];cur=k;m=0;lb='';ne=1;ped=[]
    for a,b,n in L+[(e,e,None)]:
        if a>cur:ped.append(('v',cur-k,a-k))
        if n:en+=['-i',f'{P}/{n}.mkv'];ped.append((ne,0,b-a));ne+=1
        cur=b
    nv=sum(1 for z in ped if z[0]=='v')
    if nv:fc.append(f'[0:v]split={nv}'+''.join(f'[s{i}]' for i in range(nv)))
    w=0
    for i,(z,x,y) in enumerate(ped):
        if z=='v':src=f'[s{w}]';w+=1
        else:src=f'[{z}:v]'
        fc.append(f'{src}trim=start_frame={x}:end_frame={y},setpts=N/24/TB,setsar=0,format=yuv420p[p{i}]')
    fc.append(''.join(f'[p{i}]' for i in range(len(ped)))+f'concat=n={len(ped)}:v=1,setpts=N/24/TB,fps=24[v]');print(k,e,(e-k)/24,[n for *_,n in L],ped,flush=True)
    if not os.path.exists(o):PR.append(sp.Popen(['ffmpeg','-nostdin','-y','-v','error']+en+['-filter_complex',';'.join(fc),'-map','[v]','-frames:v',str(e-k)]+X+[o]))
    if len(PR)%2==0:[p.wait() for p in PR]
[p.wait() for p in PR]
o=av.open(S,'w',options={'movflags':'+faststart'});w=o.add_stream_from_template(v);w.time_base=tb;ex=bytes(v.codec_context.extradata);pos=0
def poe(ps,de,ate):
    global pos
    L=[x for x in ps if de<=x[0]<ate];assert len(L)==ate-de,(len(L),ate-de);assert L[0][1].is_keyframe
    for j,(f,p) in enumerate(L):f-=de;p.pts=(pos+f)*st+dly;p.dts=(pos+j)*st;assert p.dts<=p.pts;p.duration=st;p.time_base=tb;p.stream=w;o.mux(p)
    pos+=ate-de
cur=0
for k,e,L in G:
    if k>cur:poe(pk,cur,k)
    m=av.open(f'{P}/t_{k}.mp4');vv=m.streams.video[0];assert bytes(vv.codec_context.extradata)==ex,'cabeçalho diferente';R=[p for p in m.demux(vv) if p.dts is not None];z=min(p.pts for p in R);sv=round(1/24/vv.time_base);poe([(round((p.pts-z)/sv),p) for p in R],0,e-k);cur=e
if cur<tot:poe(pk,cur,tot)
o.close();print('total',pos,'de',tot)
