"""Prepara as ilustrações: corta moldura, amplia, tira o fundo branco dos recortes, mede profundidade.
prepara.py nomes...  (le a pasta de imagens, grava /dev/shm/ep7/c/NOME.npy + NOME.d.npy; recortes NOME.rgba.npy)"""
import sys,os,subprocess,numpy as np,cv2,torch
from PIL import Image
I,C='/tmp/claude-0/outros/ep7-empregos/imagens/','/dev/shm/ep7/c/';REC={'r_furao','r_castor','r_mexilhao','r_rato','r_babuino','r_corre','r_fralda','r_boto','r_larry','r_ratinho','r_pescador','r_oveiro'};LARG={};VIRA={'r_corre'}# desenhado olhando para a esquerda
AMP=os.path.dirname(os.path.abspath(__file__))+'/../../estudio/imagem/amplia_rapido.py'
def moldura(a):
    """tira a borda branca/preta de quadrinho que o gerador às vezes desenha"""
    h,w=a.shape[:2];g=a.mean(2)
    def corta(lin):# quantas linhas até sair do papel claro (branco ou creme) e do traço preto da moldura
        n=0;viu=False;br=0
        for i in range(min(len(lin),60)):
            v=lin[i][30:-30]
            if np.mean(v>205)>.8 and br==i:br=i+1
            if np.mean(v>205)>.8 or np.mean(v<60)>.75:n=i+1;viu=True
            elif np.std(v)<9 and v.mean()>200:viu=True;n=i+1
            elif viu and i-n>3:break
        return n+3 if 0<n<52 else br+6 if 0<br<40 else 0
    t,b,l,r=corta(g),corta(g[::-1]),corta(g.T),corta(g.T[::-1]);return a[t:h-b,l:w-r],(t,b,l,r)
RAP=os.environ.get('RAPIDO')=='1'# prévia sem ampliador nem profundidade
mod=None
for n in sys.argv[1:]:
    a=np.array(Image.open(next(I+n+x for x in('_ok.png','_ok.webp','.png','.webp') if os.path.exists(I+n+x))).convert('RGB'));m=(0,0,0,0)
    if n not in REC:a,m=moldura(a)
    if os.path.exists(C+n+'.0.png') and not np.array_equal(np.array(Image.open(C+n+'.0.png').convert('RGB')),a) and os.path.exists(C+n+'.4.png'):os.remove(C+n+'.4.png')# imagem consertada: amplia de novo
    Image.fromarray(a).save(C+n+'.0.png')
    if RAP:cv2.imwrite(C+n+'.r.png',cv2.resize(a,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)[:,:,::-1])
    elif not os.path.exists(C+n+'.4.png'):subprocess.run([sys.executable,AMP,C+n+'.0.png',C+n+'.4.png'],check=True,stdout=subprocess.DEVNULL)
    g=cv2.imread(C+n+('.r.png' if RAP else '.4.png'))[:,:,::-1]
    if n in REC:
        g=cv2.resize(g,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA);h,w=g.shape[:2];q=g.copy();fx_=True;FIX=cv2.FLOODFILL_MASK_ONLY|(255<<8)|(cv2.FLOODFILL_FIXED_RANGE if fx_ else 0);TO=60 if n=='camiseta' else 26 if fx_ else 9;mk=np.zeros((h+2,w+2),np.uint8)
        for x in range(0,w,8):
            for y in(0,h-1):
                if mk[y+1,x+1]==0 and g[y,x].min()>200:cv2.floodFill(q,mk,(x,y),0,(TO,)*3,(TO,)*3,FIX)
        for y in range(0,h,8):
            for x in(0,w-1):
                if mk[y+1,x+1]==0 and g[y,x].min()>200:cv2.floodFill(q,mk,(x,y),0,(TO,)*3,(TO,)*3,FIX)
        if n in('r_babuino',):# fundo branco preso entre as pernas
            nn,lb,st,_=cv2.connectedComponentsWithStats(((g.min(-1)>236)&(mk[1:-1,1:-1]==0)).astype(np.uint8))
            for i in range(1,nn):
                if st[i,4]>2500:
                    ys,xs=np.where(lb==i);j=len(ys)//2;cv2.floodFill(q,mk,(int(xs[j]),int(ys[j])),0,(TO,)*3,(TO,)*3,FIX)
        al=255-mk[1:-1,1:-1];nn,lb,st,_=cv2.connectedComponentsWithStats((al>0).astype(np.uint8));al[~np.isin(lb,[i for i in range(1,nn) if st[i,4]>.004*h*w])]=0
        al=cv2.erode(al,np.ones((3,3)),iterations=2);al=cv2.GaussianBlur(al,(0,0),1.3);
        if n=='camiseta':g=g.copy();g[...,1]=np.minimum(g[...,1],np.maximum(g[...,0],g[...,2]))# tira o reflexo verde
        ys,xs=np.where(al>20);k=(slice(max(0,ys.min()-8),ys.max()+8),slice(max(0,xs.min()-8),xs.max()+8));f=al[k][...,None]/255.
        o=np.dstack([(g[k]*f).astype(np.uint8),al[k]]);np.save(C+n+'.rgba.npy',o[:,::-1].copy() if n in VIRA else o);print(n,'recorte',al[k].shape);continue
    L=LARG.get(n,2688);g=cv2.resize(g,(L,round(L*g.shape[0]/g.shape[1])),interpolation=cv2.INTER_AREA);np.save(C+n+'.npy',g)
    if RAP:np.save(C+n+'.d.npy',np.full((g.shape[0]//3,g.shape[1]//3),.5,np.float32));print(n,'rapido');continue
    if mod is None:
        from transformers import AutoModelForDepthEstimation,AutoImageProcessor
        mod=AutoModelForDepthEstimation.from_pretrained('depth-anything/Depth-Anything-V2-Small-hf').eval();pr=AutoImageProcessor.from_pretrained('depth-anything/Depth-Anything-V2-Small-hf')
    with torch.no_grad():d=mod(**pr(images=Image.fromarray(a),return_tensors='pt')).predicted_depth[0].numpy()
    d=cv2.resize(d,(g.shape[1]//3,g.shape[0]//3),interpolation=cv2.INTER_CUBIC);lo,hi=np.percentile(d,(1,99));d=np.clip((d-lo)/(hi-lo),0,1).astype(np.float32)
    d=cv2.dilate(d,np.ones((9,9)));d=cv2.GaussianBlur(d,(0,0),5);np.save(C+n+'.d.npy',d);print(n,g.shape,'moldura',m)
