"""Peças da tamarutaca com volume de verdade: cada silhueta é 'inflada' (Poisson), vira relevo, e a luz é calculada
pixel a pixel (sombra azulada, casca molhada, contraluz do recife). Saída: /dev/shm/tam/pecas/*.png + pecas.json (tamanho e pivô)."""
import numpy as np, cv2, json, os, sys
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
OUT='/dev/shm/tam/pecas';os.makedirs(OUT,exist_ok=True);META={}
hexa=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],np.float32)/255
def mist(a,b,k): k=np.clip(k,0,1)[...,None];return a*(1-k)+b*k
def degr(k,*cs):
    k=np.clip(k,0,1)*(len(cs)-1);o=np.zeros(k.shape+(3,),np.float32)
    for i in range(len(cs)): o+=np.clip(1-np.abs(k-i),0,1)[...,None]*hexa(cs[i])
    return o
def ruido(h,w,esc,seed,oit=4):
    r=np.random.default_rng(seed);o=np.zeros((h,w),np.float32);a=1;t=0
    for i in range(oit):
        g=r.random((max(2,int(h/esc*2**i)+3),max(2,int(w/esc*2**i)+3))).astype(np.float32);o+=a*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC);t+=a;a*=.5
    return o/t
def curva(P,n=24,fechada=True):
    P=np.array(P,np.float32);m=len(P);o=[]
    for i in range(m if fechada else m-1):
        g=lambda j:P[j%m] if fechada else P[min(max(j,0),m-1)]
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for t in np.arange(n)/n:o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not fechada:o.append(P[-1])
    return np.array(o,np.float32)
def mascara(h,w,pts):
    m=np.zeros((h*2,w*2),np.uint8);cv2.fillPoly(m,[np.round(pts*2*16).astype(np.int32)],255,cv2.LINE_AA,4);return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def inflar(M,k=5):
    h,w=M.shape;m=cv2.resize(M,(max(8,w//k),max(8,h//k)),interpolation=cv2.INTER_AREA)>.5;m[0]=m[-1]=0;m[:,0]=m[:,-1]=0
    ids=-np.ones(m.shape,int);ys,xs=np.nonzero(m);n=len(ys);ids[ys,xs]=np.arange(n);I=[np.arange(n)];J=[np.arange(n)];V=[np.full(n,4.)]
    for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):
        q=ids[ys+dy,xs+dx];ok=q>=0;I.append(np.nonzero(ok)[0]);J.append(q[ok]);V.append(np.full(ok.sum(),-1.))
    u=spsolve(coo_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J)))).tocsr(),np.ones(n))
    H=np.zeros(m.shape,np.float32);H[ys,xs]=np.sqrt(np.maximum(u,0))*k*1.35;H=cv2.resize(H,(w,h),interpolation=cv2.INTER_CUBIC);return cv2.GaussianBlur(np.maximum(H,0),(0,0),k*.9)
LUZ=np.array([-.38,-.80,.52]);LUZ/=np.linalg.norm(LUZ);VER=np.array([0,0,1.]);MEI=LUZ+VER;MEI/=np.linalg.norm(MEI)
def peca(nome,w,h,P,cor,piv=(0,0),rel=1.,bump=0,seed=1,linha=4.5,esp=1.,relevo=None,franja=None,sobre=None,cru=False,contra=1.,opaco=1.):
    pts=P if isinstance(P,np.ndarray) else curva(P);M=mascara(h,w,pts);Y,X=np.mgrid[0:h,0:w].astype(np.float32);H=inflar(M)*rel
    D=cv2.distanceTransform((M>.5).astype(np.uint8),cv2.DIST_L2,5)
    if relevo is not None:H=H+relevo(X,Y,D)
    if bump:H=H+.30*bump*(ruido(h,w,16,seed+50,2)-.5)*np.clip(D/14,0,1)
    gx=cv2.Sobel(H,cv2.CV_32F,1,0,ksize=5)/128;gy=cv2.Sobel(H,cv2.CV_32F,0,1,ksize=5)/128;nz=1/np.sqrt(gx*gx+gy*gy+1);nx,ny=-gx*nz,-gy*nz
    B=cor(X,Y,D)
    if bump:
        g=ruido(h,w,5,seed+90,2);B=B*(1+.16*(g-.5))[...,None];B=mist(B,B*.45,np.clip((ruido(h,w,9,seed+91,2)-.70)*7,0,1)*.55);B=mist(B,np.minimum(B*1.5+.08,1),np.clip((ruido(h,w,7,seed+92,2)-.72)*7,0,1)*.45)
    dif=nx*LUZ[0]+ny*LUZ[1]+nz*LUZ[2];k=np.clip((dif+.30)/1.25,0,1);k=k*.62+.38*(1/(1+np.exp(-(k-.46)*17)))  # meia passada de desenho
    C=B*(np.array([.23,.25,.44],np.float32)*(1-k)[...,None]+np.array([1.16,1.10,1.0],np.float32)*k[...,None])
    C+=B**1.4*np.clip(1-abs(k-.42)*4,0,1)[...,None]*np.array([.22,.07,.02])                       # luz que atravessa a casca
    s=np.clip(nx*MEI[0]+ny*MEI[1]+nz*MEI[2],0,1);C+=(esp*(.85*s**110+.20*s**22)*np.clip(D/7,0,1))[...,None]*np.array([1,.99,.94])
    r=np.clip(1-nz,0,1)**1.5*np.clip(nx*.45+ny*.85+.12,0,1);C+=(r*contra*.85)[...,None]*np.array([.22,.78,.95])
    C*=(.62+.38*np.clip(D/16,0,1))[...,None]
    if linha:C=mist(C,B*.10+np.array([.012,.03,.06]),np.clip(linha+.5-D,0,1))
    C=np.clip(C,0,1);A=M*opaco;F=np.dstack([C*A[...,None],A])
    if franja:
        L=np.zeros((h,w,4),np.float32);franja(L,pts);al=L[...,3:];F=F+L*(1-F[...,3:]);
    if sobre:F=sobre(F,M,D,X,Y)
    a=F[...,3:];rgb=np.where(a>1e-3,F[...,:3]/np.maximum(a,1e-3),0);cv2.imwrite(f'{OUT}/{nome}.png',(np.dstack([rgb[...,::-1],a]).clip(0,1)*255).round().astype(np.uint8));META[nome]=dict(w=w,h=h,px=piv[0],py=piv[1]);print(nome,end=' ',flush=True)
def fios(L,pts,i0,i1,comp,cor,seed=3,passo=2,esp=2,inc=0.):
    """Franja de cerdas para fora do contorno, em leque."""
    r=np.random.default_rng(seed);n=len(pts);c=pts.mean(0);im=np.zeros(L.shape[:2],np.uint8)
    for i in range(i0,i1,passo):
        a,b=pts[(i-3)%n],pts[(i+3)%n];t=b-a;t/=np.linalg.norm(t)+1e-6;nn=np.array([t[1],-t[0]]);
        if nn@(pts[i%n]-c)<0:nn=-nn
        q=np.sin(np.pi*(i-i0)/(i1-i0))**.5;d=nn+t*inc+r.normal(0,.07,2);p=pts[i%n]-nn*6;e=p+d*comp*q*(.85+.3*r.random());cv2.line(im,tuple(np.round(p*8).astype(int)),tuple(np.round(e*8).astype(int)),int(150+105*r.random()),esp,cv2.LINE_AA,3)
    a=im.astype(np.float32)/255;v=ruido(*L.shape[:2],40,seed)[...,None]*.6+.7;L[...,:3]=np.clip(hexa(cor)*v,0,1)*a[...,None];L[...,3]=a
def pintas(h,w,pos,seed,claro='#fff3d6',esc='#4a1f14'):
    """Pintas de leopardo: miolo escuro irregular com anel claro."""
    r=np.random.default_rng(seed);a=np.zeros((h,w),np.uint8);b=a.copy()
    for x,y,R in pos:
        f=r.random(3)*6.28;t=np.linspace(0,6.283,40,endpoint=False);q=1+.13*np.sin(2*t+f[0])+.10*np.sin(3*t+f[1])+.05*np.sin(5*t+f[2])
        for im,g in((a,1.42),(b,1.)):cv2.fillPoly(im,[np.round(np.c_[x+np.cos(t)*R*q*g,y+np.sin(t)*R*q*g*.86]*16).astype(np.int32)],255,cv2.LINE_AA,4)
    A,Bm=a.astype(np.float32)/255,b.astype(np.float32)/255;return lambda C:mist(mist(C,hexa(claro),A*.95),hexa(esc),Bm)
def espalha(n,reg,rmin,rmax,dist,seed):
    r=np.random.default_rng(seed);o=[]
    for _ in range(9000):
        x,y=r.uniform(reg[0],reg[2]),r.uniform(reg[1],reg[3]);R=r.uniform(rmin,rmax)
        if all((x-a)**2+(y-b)**2>(dist+R+c)**2 for a,b,c in o):o.append((x,y,R))
        if len(o)>=n:break
    return o
sel=set(sys.argv[1].split(',')) if len(sys.argv)>1 else None
F=[]
def faz(nome):
    def d(f):F.append((nome,f));return f
    return d
# ---- corpo ----
@faz('carapaca')
def _():
    w,h=700,470;P=[(38,222),(70,168),(150,112),(270,70),(420,50),(560,54),(640,84),(672,150),(676,240),(664,330),(620,398),(530,428),(440,404),(360,352),(260,314),(150,290),(70,266)]
    pt=espalha(26,(70,190,470,400),9,21,7,4);pt=[(x,y,R*(1.15-.5*x/470)) for x,y,R in pt]
    pp=pintas(h,w,pt,7)
    def cor(X,Y,D):
        n=ruido(h,w,120,2);k=(Y-50)/360+.28*(n-.5);C=degr(k,'#2f6b3a','#5d8f3c','#a9a53f','#e0933a','#e2683a');C=mist(C,hexa('#1f5a4a'),(ruido(h,w,60,5)-.56)*5*np.clip(1.1-k*1.6,0,1)*.6)
        C=mist(C,hexa('#e8743a'),np.clip((150-X)/140,0,1)*.6);C=pp(C);C=mist(C,hexa('#24b9b4'),np.clip((X-655)/12,0,1)*.9);return C
    rel=lambda X,Y,D:-14*np.exp(-((Y-(212+.10*(X-300)+18*np.sin(X/130)))/7)**2)*np.clip(D/20,0,1)*np.clip((X-120)/120,0,1)-10*np.exp(-((X-(560+.10*(Y-200)))/8)**2)*np.clip(D/20,0,1)
    peca('carapaca',w,h,P,cor,(610,235),1.0,5,1,relevo=rel)
def placa(nome,w,h,tons,seed,espinho=False,larg=1.):
    # segmento visto de lado: x cresce para o rabo; borda de trás com friso turquesa
    P=[(20,60),(60,28),(w*.5,16),(w-46,26),(w-18,62),(w-12,h*.40),(w-16,h*.70),(w-30,h-60),(w-(6 if espinho else 48),h-18),(w*.55,h-26),(48,h-52),(24,h*.62),(16,h*.35)]
    def cor(X,Y,D):
        n=ruido(h,w,90,seed);k=Y/h+.22*(n-.5);C=degr(k,*tons);C=mist(C,hexa('#143f3a'),(ruido(h,w,34,seed+3)-.60)*6*np.clip(1.2-k*1.5,0,1)*.55);fr=(X-(w-46))/10
        C=mist(C,hexa('#0f3d3c'),np.clip(1-abs(X-(w-52))/9,0,1)*.7);C=mist(C,hexa('#38d3c0'),np.clip(1-abs(X-(w-33))/9,0,1)*np.clip(1.25-Y/h,0,1));return mist(C,hexa('#d8403a'),np.clip((Y-(h-70))/34,0,1)*.85)
    rel=lambda X,Y,D:-11*np.exp(-((X-(w-52))/6)**2)*np.clip(D/14,0,1)+4*np.sin(Y/h*19)*np.exp(-((X-w*.45)/(w*.2))**2)*np.clip(D/24,0,1)
    peca(nome,w,h,P,cor,(w*.5,h*.46),.92,4,seed,relevo=rel)
VERDE=('#1f5f3c','#3f8a40','#8aa53e','#d59a3c','#dc5a38')
for i in range(4):faz(f'torax{i}')(lambda i=i:placa(f'torax{i}',150,370+i*8,VERDE,20+i))
for i in range(5):faz(f'abd{i}')(lambda i=i:placa(f'abd{i}',232,400-i*14,VERDE if i%2 else('#1b5a44','#37853f','#7d9f3f','#cf963c','#d85238'),30+i,i>2))
@faz('telson')
def _():
    w,h=330,330;P=[(20,70),(70,38),(170,34),(250,58),(300,96),(318,112),(296,132),(322,168),(292,186),(306,226),(266,232),(200,262),(110,276),(40,250),(16,160)]
    def cor(X,Y,D):
        n=ruido(h,w,70,61);C=degr(X/w+.3*(n-.5),'#2f7d42','#3c9a68','#2a7fb0','#c33b62','#e2503c');return mist(C,hexa('#0c2f55'),(ruido(h,w,40,63)-.58)*5*.7)
    rel=lambda X,Y,D:sum(13*np.exp(-((Y-(y0+(X-20)*s))/9)**2) for y0,s in((95,.03),(150,.04),(205,-.02)))*np.clip(D/16,0,1)*np.clip((X-30)/50,0,1)
    peca('telson',w,h,P,cor,(40,150),.9,3,60,relevo=rel)
@faz('uropode')
def _():
    w,h=360,240;P=[(20,110),(80,70),(170,56),(250,72),(300,110),(296,150),(240,178),(150,176),(70,150)]
    pts=curva(P)
    def cor(X,Y,D):return mist(degr(X/300+.25*(ruido(h,w,60,71)-.5),'#2c8a66','#1d9fc4','#2657c9','#5a2fb0'),hexa('#ff7a4a'),np.clip((12-D)/8,0,1)*np.clip((X-60)/60,0,1))
    peca('uropode',w,h,pts,cor,(28,112),.8,2,70,franja=lambda L,p:fios(L,p,24*2,24*8,46,'#f0503a',5,2,2))
@faz('pleopode')
def _():
    w,h=190,300;P=[(88,18),(120,40),(138,110),(140,190),(112,250),(80,256),(50,200),(46,110),(62,40)]
    pts=curva(P);peca('pleopode',w,h,pts,lambda X,Y,D:mist(degr(Y/260,'#f0a04a','#ef6a3c','#d8344a'),hexa('#ffd9a0'),np.exp(-((X-(94+6*np.sin(Y/50)))/6)**2)*.7),(92,30),.7,2,80,franja=lambda L,p:fios(L,p,24*1,24*8,34,'#f79a5c',6,2,2),linha=3.5)
# ---- cabeça ----
@faz('escama')
def _():
    w,h=460,280;P=[(430,142),(370,98),(270,72),(160,74),(80,108),(56,150),(90,192),(180,212),(290,200),(380,172)]
    pts=curva(P)
    def cor(X,Y,D):C=degr(1-(X-56)/380+.2*(ruido(h,w,80,91)-.5),'#ffb03c','#ff9136','#f2633a','#b52f5a','#3a2f9a');return mist(C,hexa('#ffd98a'),np.exp(-((Y-(140+.02*X))/5)**2)*.6*np.clip((X-110)/80,0,1))
    peca('escama',w,h,pts,cor,(424,142),.55,2,90,franja=lambda L,p:fios(L,p,24*1,24*9,48,'#ff5a3c',9,2,2))
@faz('haste')
def _():
    w,h=130,170;peca('haste',w,h,[(66,158),(34,140),(36,96),(30,52),(52,22),(88,24),(102,56),(92,100),(96,142)],lambda X,Y,D:degr(1-Y/h,'#d86a4a','#d85c8c','#5a6fd8','#35b8d8'),(66,146),1.,2,100)
@faz('olho')
def _():
    w,h=230,190;a=np.linspace(0,6.283,96,endpoint=False);pts=np.c_[115+92*np.cos(a)*(1+.05*np.cos(2*a)),95+68*np.sin(a)].astype(np.float32)
    def cor(X,Y,D):
        u,v=(X-115)/92,(Y-95)/68;C=degr((v+1)/2,'#7fe9ff','#2f9fe6','#2a57c8','#6a3fc0','#b05ac8');cel=.5+.5*np.sin(X*1.15+np.floor(Y/4.2)%2*3.14)*np.sin(Y*1.5);C*=(.80+.28*cel)[...,None]
        fx=np.exp(-(np.abs(v-.02)/.135)**6);tr=.5+.5*np.cos((v-.02)*78);C=mist(C,mist(np.broadcast_to(hexa('#ffb45a'),C.shape),np.broadcast_to(hexa('#7a2a5a'),C.shape),tr*.8),fx*.95)
        for x0,y0,rx,ry in((-.30,-.50,.10,.20),(-.34,.02,.17,.075),(-.30,.52,.10,.19)):C=mist(C,hexa('#070b1c'),np.clip((1-np.sqrt(((u-x0)/rx)**2+((v-y0)/ry)**2))*5,0,1))
        return C
    peca('olho',w,h,pts,cor,(140,150),1.15,0,110,esp=1.35)
# ---- braço que soca ----
@faz('mero')
def _():
    w,h=520,230;P=[(24,120),(50,72),(140,40),(270,30),(400,42),(478,74),(500,112),(478,152),(380,182),(240,196),(110,186),(44,160)]
    pp=pintas(h,w,espalha(17,(70,60,450,170),8,15,8,12),13,'#fff6df','#7a2c1c')
    def cor(X,Y,D):
        C=degr(X/w+.2*(ruido(h,w,80,121)-.5),'#d8743c','#c7a044','#7fa348','#3d9a72','#2aa7b0');C=mist(C,hexa('#f6ead0'),np.clip((Y-120)/70,0,1)*.65);return pp(C)
    peca('mero',w,h,P,cor,(40,118),1.0,3,120)
@faz('carpo')
def _():peca('carpo',170,160,[(20,84),(36,40),(86,20),(134,36),(152,80),(130,126),(78,142),(34,122)],lambda X,Y,D:degr(Y/160,'#2fb0a8','#4b9a5a','#d89a40'),(34,82),1.,2,130)
@faz('propodo')
def _():
    w,h=470,170;P=[(20,84),(50,46),(150,28),(290,30),(400,46),(446,78),(430,112),(320,126),(170,138),(60,122)]
    peca('propodo',w,h,P,lambda X,Y,D:mist(degr(X/w+.2*(ruido(h,w,80,141)-.5),'#3b9a7a','#2f9f6a','#5fa84a','#c98f3c','#e0603a'),hexa('#f8efd2'),np.clip((Y-88)/50,0,1)*.6),(36,84),1.,2,140)
@faz('martelo')
def _(): # dátilo: base bojuda (o martelo) e ponta fina
    w,h=330,240;P=[(30,96),(54,50),(112,28),(176,40),(214,78),(262,104),(312,138),(258,140),(206,150),(170,184),(112,200),(56,176),(30,138)]
    def cor(X,Y,D):
        r=np.hypot(X-112,(Y-114)*1.05)/90;C=degr(r*.9+.2*(ruido(h,w,50,151)-.5),'#ffd27a','#ff9a3e','#f0522e','#b8202c','#7a1030');return C
    peca('martelo',w,h,P,cor,(60,112),1.1,2,150,esp=1.25)
@faz('perna_a')
def _():peca('perna_a',260,80,[(14,40),(40,20),(130,22),(230,28),(248,42),(228,56),(120,60),(36,60)],lambda X,Y,D:degr(X/260,'#e8853c','#f0603a','#d83a3a'),(24,40),1.,1,160,linha=4)
@faz('perna_b')
def _():peca('perna_b',260,70,[(12,35),(40,20),(150,24),(220,14),(250,34),(222,54),(150,46),(40,50)],lambda X,Y,D:degr(X/260,'#f0603a','#f58a4a','#ffc27a'),(20,35),1.,1,170,linha=4)
@faz('maxilipede')
def _():peca('maxilipede',300,120,[(14,60),(50,42),(150,46),(200,30),(256,28),(286,60),(258,94),(200,90),(150,74),(50,76)],lambda X,Y,D:mist(degr(X/300,'#d8a04a','#8fc06a','#3fb8b0','#2f8fd0'),hexa('#fff0d0'),np.clip((X-215)/60,0,1)*.5),(24,60),1.,1,180,linha=4)
# ---- braço aberto (anatomia) ----
@faz('mero_corte')
def _():
    w,h=520,230;P=curva([(24,120),(50,72),(140,40),(270,30),(400,42),(478,74),(500,112),(478,152),(380,182),(240,196),(110,186),(44,160)]);J=curva([(58,118),(84,84),(160,62),(280,54),(396,64),(456,90),(470,114),(448,140),(370,160),(240,172),(120,164),(74,146)])
    def sobre(F,M,D,X,Y):
        m=mascara(h,w,J);d=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5);C=degr(Y/h,'#071a30','#0d3350','#0a2440');C*=(.45+.55*np.clip(d/16,0,1))[...,None];b=np.clip(1-abs(d-3)/3.4,0,1)*m;C=mist(C,hexa('#ffe2a6'),b);return np.dstack([F[...,:3]*(1-m[...,None])+C*m[...,None],np.maximum(F[...,3],m)])
    peca('mero_corte',w,h,P,lambda X,Y,D:mist(degr(X/w,'#d8743c','#c7a044','#7fa348','#3d9a72','#2aa7b0'),hexa('#f6ead0'),np.clip((Y-120)/70,0,1)*.65),(40,118),1.,3,120,sobre=sobre)
@faz('musculo')
def _():
    w,h=420,130;P=[(8,66),(60,32),(150,14),(250,16),(340,40),(412,62),(412,72),(340,92),(250,114),(150,116),(60,100)]
    rel=lambda X,Y,D:3.2*np.sin((Y-65)/(12+52*np.sin(np.pi*np.clip(X/420,.02,.98)))*24)*np.clip(D/9,0,1)
    peca('musculo',w,h,P,lambda X,Y,D:mist(mist(degr(X/420,'#ffd9b8','#f0604c','#d8323a','#e8503f','#ffe0c0'),hexa('#8a1420'),(ruido(h,w,30,211)-.55)*2),hexa('#fff0dc'),np.clip((X-350)/50,0,1)*.8),(8,66),.8,0,210,relevo=rel,linha=3.5,contra=.3)
@faz('sela')
def _(): # a mola: placa em forma de sela
    w,h=190,150;peca('sela',w,h,[(16,40),(50,30),(95,54),(140,30),(174,40),(168,84),(150,120),(95,102),(40,120),(22,84)],lambda X,Y,D:degr(Y/150+.12*np.cos((X-95)/28),'#fff0a0','#ffc83c','#f08a24','#c85a1c'),(95,76),1.2,0,220,esp=1.5,relevo=lambda X,Y,D:-10*np.exp(-((X-95)/26)**2)*np.clip(D/12,0,1))
@faz('martelo_corte')
def _(): # o martelo por dentro: capa dura, região de impacto e fibras em espiral
    w,h=400,400;a=np.linspace(0,6.283,120,endpoint=False);P=np.c_[200+176*np.cos(a),200+176*np.sin(a)].astype(np.float32)
    def cor(X,Y,D):
        r=np.hypot(X-250,Y-200);k=np.arctan2(Y-200,X-250);C=degr(np.clip(1-r/230,0,1),'#e8603a','#f59a4a','#ffd08a');on=.5+.5*np.sin(r/4.2+.9*np.sin(k*2));C=mist(C,hexa('#a8361f'),on*np.clip((170-r)/20,0,1)*.75);z=.5+.5*np.sin(r/5+4*np.abs(((k*7)%2)-1));C=mist(C,hexa('#ffe9c0'),z*np.clip((r-165)/8,0,1)*np.clip((205-r)/8,0,1)*.9);return mist(C,hexa('#fdf6e6'),np.clip((r-206)/5,0,1))
    peca('martelo_corte',w,h,P,cor,(200,200),.25,0,230,esp=.4,contra=.2)
# ---- concha (presa) ----
@faz('concha')
def _():
    w,h=460,420;P=[(60,250),(70,170),(120,100),(200,62),(290,60),(370,104),(410,180),(414,262),(376,330),(300,366),(200,368),(110,334)]
    def esp_(X,Y):
        a=np.arctan2(Y-190,X-270);r=np.hypot(X-270,Y-190)+1;return np.log(r/9)/.42*1.-a/(2*np.pi)*1.0,a,r
    def cor(X,Y,D):
        s,a,r=esp_(X,Y);f=s-np.floor(s);C=degr(f,'#8a4a2c','#d99a5c','#f7dcae','#e9b57c','#a5603a');return mist(C,hexa('#7a2e24'),np.clip(np.sin(a*15+s*2)-.55,0,1)*1.6*.7)
    def rel(X,Y,D):
        s,a,r=esp_(X,Y);f=s-np.floor(s);return (26*np.sin(np.pi*f)**.7*np.clip(r/120,.15,1)+3*np.sin(a*30))*np.clip(D/18,0,1)
    peca('concha',w,h,P,cor,(230,215),.75,3,190,relevo=rel)
@faz('abertura_concha')
def _():peca('abertura_concha',200,150,[(20,80),(60,30),(130,22),(180,60),(170,112),(110,136),(50,122)],lambda X,Y,D:degr(D/60,'#f8d9b0','#a0503c','#3a1420'),(100,75),-.8,1,200)
@faz('areia')
def _():
    w,h=1300,700;Y,X=np.mgrid[0:h,0:w].astype(np.float32);topo=70+26*np.sin(X/210)+14*np.sin(X/83+1)+5*np.sin(X/31);v=np.clip((Y-topo)/(h-topo),0,1);z=1/(.12+v)   # perspectiva
    u=(X-w/2)*z;q=ruido(h,w,200,300);H=7.5*np.clip((v-.10)*2.2,0,1)*np.sin(z*19+u*.010+q*11)*(.35+.9*ruido(h,w,170,309))+16*(ruido(h,w,150,301)-.5)+2.2*(ruido(h,w,5,302,2)-.5)*(.4+v)
    gx=cv2.Sobel(H,cv2.CV_32F,1,0,ksize=5)/128;gy=cv2.Sobel(H,cv2.CV_32F,0,1,ksize=5)/128;l=np.clip(.62-.9*gy*1.1-.35*gx,0,1.2)
    C=degr(v,'#1d6672','#4f8f8c','#b3a77f','#8d7a64','#33474f')*(.35+.95*l)[...,None]
    cx=np.abs(np.sin(u*.020+3*q+np.sin(z*3)))*np.abs(np.sin(z*5+u*.011+4*q));C+=(np.clip(1-cx*7,0,1)**2*.24*np.clip(1-v*1.1,0,1))[...,None]*np.array([.7,1,.95])
    r=np.random.default_rng(5);C*=(1+.20*(r.random((h,w),np.float32)-.5))[...,None]
    for _ in range(150):
        x,b=r.uniform(0,w),r.beta(1.2,1.6);y=int(topo[0,int(min(x,w-1))]+20+b*(h-120));R=r.uniform(2,5)*(0.7+2.2*b);t=hexa(['#e9c9a4','#d98a72','#b8a7c8','#f2e6d0','#7f6a5a'][r.integers(5)])
        cv2.ellipse(C,(int(x+2),int(y+R*.6)),(int(R*1.3)+1,int(R*.6)+1),0,0,360,(.10,.14,.17),-1,cv2.LINE_AA);cv2.ellipse(C,(int(x),y),(int(R)+1,int(R*.7)+1),r.uniform(0,60),0,360,tuple(float(k)*.8 for k in t),-1,cv2.LINE_AA);cv2.circle(C,(int(x-R*.3),int(y-R*.3)),max(1,int(R*.3)),tuple(float(min(1,k*1.25)) for k in t),-1,cv2.LINE_AA)
    A=np.clip((Y-topo)/26,0,1);cv2.imwrite(f'{OUT}/areia.png',(np.dstack([C[...,::-1],A]).clip(0,1)*255).astype(np.uint8));META['areia']=dict(w=w,h=h,px=w/2,py=0)
for n,f in F:
    if sel is None or n in sel:f()
J=f'{OUT}/pecas.json';old=json.load(open(J)) if os.path.exists(J) else {};old.update(META);json.dump(old,open(J,'w'));print()
