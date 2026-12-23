"""Capa com fotos reais: a rã de boca aberta e o besouro-bombardeiro saindo vivo, no meio do vapor. capa_foto.py a saida.png
Fotos em /dev/shm/capa2 (ver LEIA.md): ra.jpg (Unsplash), b42 (iNaturalist, CC BY), recortes por rembg."""
import sys,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
D='/dev/shm/capa2/';F='/mnt/skills/examples/canvas-design/canvas-fonts/';W,H=2560,1440
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def ruido(w,h,base,oit=6,sem=1):
    r=np.random.default_rng(sem);o=np.zeros((h,w),np.float32);a=1;t=0
    for i in range(oit):
        n=base*2**i;g=r.random((max(2,int(n*h/w))+2,n+2)).astype(np.float32);o+=a*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC);t+=a;a*=.55
    return o/t
def abrir(im,L,hu,hd,alcu,alcd,pot=.62):
    """Abre a boca: L = linha da boca [(x,y)...]; tudo acima sobe, tudo abaixo desce, e o efeito morre longe da boca. Devolve imagem e máscara do vão."""
    h,w=im.shape[:2];X=np.arange(w,dtype=np.float32);lx=[p[0] for p in L];ly=[p[1] for p in L]
    from scipy.interpolate import PchipInterpolator as Pc
    m=Pc(lx,ly)(np.clip(X,lx[0],lx[-1])).astype(np.float32);u=np.clip((X-lx[0])/(lx[-1]-lx[0]),0,1);p=np.maximum(np.sin(np.pi*u),0)**pot;p=np.where((X<lx[0])|(X>lx[-1]),0,p).astype(np.float32);p=G(p[None],6)[0]
    Y=np.mgrid[0:h,0:w][0].astype(np.float32);sy=Y.copy()
    U=m-hu*p;B=m+hd*p
    # acima: destino y -> origem; deslocamento hu*p*k(d), k cai de 1 a 0 em alcu
    d=np.clip((U-Y)/alcu,0,1);cima=Y+hu*p*(1-d*d*(3-2*d));e=np.clip((Y-B)/alcd,0,1);baixo=Y-hd*p*(1-e*e*(3-2*e))
    v=(Y>U)&(Y<B);sy=np.where(Y<=U,cima,np.where(Y>=B,baixo,Y));o=cv2.remap(im,np.tile(X,(h,1)),sy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return o,G(v.astype(np.float32),2.2),U,B
def interior(o,v,U,B,cx,larg):
    h,w=v.shape;Y,X=np.mgrid[0:h,0:w].astype(np.float32);t=np.clip((Y-U)/np.maximum(B-U,1),0,1);r=np.abs(X-cx)/larg
    f=np.stack([28+t*62,22+t*52,70+t*150],-1)*(1-.65*np.clip(r,0,1)**2)[...,None]  # BGR: vermelho escuro no fundo, rosado na frente
    n=ruido(w,h,30,5,7);f*=(.80+.45*n)[...,None]
    lg=np.exp(-(((X-cx)/(larg*.62))**4+((t-.98)/.42)**4));c=np.array([128,118,232],np.float32)*(.72+.42*n)[...,None];f=f*(1-lg[...,None])+c*lg[...,None]
    br=np.clip(ruido(w,h,60,3,3)-.63,0,1)*7*lg*np.exp(-((t-.80)/.14)**2);f+=br[...,None]*150
    f*=(.30+.70*sm(0,.40,t))[...,None];return o*(1-v[...,None])+f*v[...,None]
def cola(b,rgba,cx,cy,larg,ang,esp=False,somb=.55,luz=1.,sat=1.):
    a=rgba[:,:,::-1] if False else rgba.copy()
    if esp:a=a[:,::-1]
    ys,xs=np.where(a[...,3]>120);a=a[ys.min():ys.max()+1,xs.min():xs.max()+1];s=larg/max(a.shape[:2]);d=int(np.hypot(*a.shape[:2])*s)+20
    M=cv2.getRotationMatrix2D((a.shape[1]/2,a.shape[0]/2),ang,s);M[:,2]+=[d/2-a.shape[1]/2,d/2-a.shape[0]/2];a=a.astype(np.float32);a[...,:3]*=a[...,3:]/255;q=cv2.warpAffine(a,M,(d,d),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
    T=np.zeros((*b.shape[:2],4),np.float32);x0,y0=int(cx-d/2),int(cy-d/2);X0,Y0=max(0,x0),max(0,y0);X1,Y1=min(b.shape[1],x0+d),min(b.shape[0],y0+d);T[Y0:Y1,X0:X1]=q[Y0-y0:Y1-y0,X0-x0:X1-x0]
    al=np.clip(T[...,3:]/255,0,1);c=T[...,:3]/np.maximum(al,1e-3);g=c.mean(-1,keepdims=True);c=np.clip((g+(c-g)*sat)*luz,0,255)
    so=G(np.roll(al[...,0],(26,14),(0,1)),20)*somb;b=b*(1-so[...,None]);return b*(1-al)+c*al,al[...,0]
def vapor(w,h,ori,ang,abre,alc,sem=3,forca=1.):
    """Nuvem em leque: sai de ori na direção ang (graus), abre 'abre' graus e chega a 'alc' px."""
    Y,X=np.mgrid[0:h,0:w].astype(np.float32);n1=ruido(w,h,7,6,sem)-.5;n2=ruido(w,h,7,6,sem+9)-.5;X=X+n1*260;Y=Y+n2*260;dx,dy=X-ori[0],Y-ori[1];r=np.hypot(dx,dy);a=np.degrees(np.arctan2(dy,dx))-ang;a=(a+180)%360-180
    m=np.exp(-(a/abre)**4)*sm(alc,alc*.45,r);n=ruido(w,h,9,7,sem+20);return np.clip(m*(.25+1.9*sm(.34,.66,n))*forca,0,1)
def jatos(w,h,ori,ang,abre,alc,n=150,sem=5):
    r=np.random.default_rng(sem);o=np.zeros((h,w),np.float32)
    for i in range(n):
        a=np.radians(ang+r.normal(0,abre*.5));L=alc*r.uniform(.35,1);s=r.uniform(0,.25)*alc;p=lambda q:(int(ori[0]+q*np.cos(a)),int(ori[1]+q*np.sin(a)));cv2.line(o,p(s),p(L),float(r.uniform(.25,.9)),int(r.integers(2,6)),cv2.LINE_AA)
        for k in range(3):q=L*r.uniform(.8,1.25);cv2.circle(o,(int(ori[0]+q*np.cos(a)+r.normal(0,14)),int(ori[1]+q*np.sin(a)+r.normal(0,14))),int(r.integers(2,8)),float(r.uniform(.5,1)),-1,cv2.LINE_AA)
    return G(o,1.6)
def tinge(b,m,cor,k=1.):m=np.clip(m*k,0,1)[...,None];return b*(1-m)+np.array(cor,np.float32)*m
def seta(b,x,y,ang,s):
    """Seta vermelha gorda de contorno branco, ponta em (x,y)."""
    P=np.array([[0,0],[-150,-118],[-150,-52],[-400,-60],[-400,60],[-150,52],[-150,118]],float)*s;a=np.radians(ang);R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]);P=(P@R.T+[x,y]).astype(np.int32)
    m=np.zeros(b.shape[:2],np.float32);cv2.polylines(m,[P],True,1.,int(46*s),cv2.LINE_AA);cv2.fillPoly(m,[P],1.,cv2.LINE_AA);so=G(np.roll(m,(14,10),(0,1)),14)*.6;b=b*(1-so[...,None]);b=tinge(b,m,(255,255,255));m=np.zeros_like(m);cv2.fillPoly(m,[P],1.,cv2.LINE_AA);Y=np.linspace(0,1,b.shape[0])[:,None];return tinge(b,m,(24,16,236))
def texto(b,T):
    im=Image.fromarray(np.clip(b[:,:,::-1],0,255).astype(np.uint8));d=ImageDraw.Draw(im)
    for s,x,y,t,cor,ct,w in T:d.text((x,y),s,font=ImageFont.truetype(F+'Boldonse-Regular.ttf' if False else F+'EricaOne-Regular.ttf',t),fill=cor,stroke_width=w,stroke_fill=ct,anchor='mm')
    return np.asarray(im)[:,:,::-1].astype(np.float32)
def final(b,sat=1.12,cont=1.06):
    g=b.mean(-1,keepdims=True);b=g+(b-g)*sat;b=(b-118)*cont+122;b=np.clip(b,0,255);return np.clip(b+.55*(b-G(b,2.2)),0,255)
png=lambda n:cv2.imread(D+n+'.png',cv2.IMREAD_UNCHANGED)
def ra(esc,cx,cy,hu,hd,w=W,h=H):
    """A rã na tela: esc = escala da foto de 4000 px; (cx,cy) = onde cai o meio da boca (2020,1730 na foto)."""
    M=np.float32([[esc,0,cx-2020*esc],[0,esc,cy-1730*esc]]);im=cv2.warpAffine(cv2.imread(D+'ra.jpg'),M,(w,h),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    L=[(1046,1775),(1130,1757),(1280,1745),(1760,1737),(2240,1727),(2600,1744),(2800,1776),(2925,1818),(2995,1862)];L=[(x*esc+cx-2020*esc,y*esc+cy-1730*esc) for x,y in L]
    o,v,U,B=abrir(im,L,hu,hd,900*esc,1100*esc);return interior(o,v,U,B,cx,(L[-1][0]-L[0][0])/2),v
def b42():
    a=png('b42');a[360:560,480:738]=0;q=a[370:550,500:775];mi=q[...,:3].min(-1);q[...,3]=np.where(cv2.dilate((mi>75).astype(np.uint8),np.ones((9,9)))>0,0,q[...,3]);return a
def sopro(b,ori,ang,abre,alc,sem,k=1.):
    """Jato químico: nuvem azulada + riscos + gotas."""
    v=vapor(W,H,ori,ang,abre,alc,sem);n=ruido(W,H,14,6,sem+40);s=np.stack([255-45*n,246-70*n,236-90*n],-1);m=(np.clip(v*1.15,0,.96)*k)[...,None];b=b*(1-m)+s*m
    return tinge(b,jatos(W,H,ori,ang,abre*.8,alc*.95,170,sem),(255,255,255),.50*k)
def a():
    cx=1640;b,v=ra(.76,cx,700,100,400)
    X=np.arange(W)[None,:,None];b*=.62+.38*sm(500,1100,X)
    bx,by,bl,ba=1500,985,1080,-14
    ori=(bx+545,by-225)
    b=sopro(b,ori,-70,60,520,8,.55);b=sopro(b,ori,-14,52,1100,14)
    b,al=cola(b,b42(),bx,by,bl,ba,luz=1.42,sat=1.3,somb=.8)
    b=seta(b,1130,1120,16,1.35)
    b=texto(b,[('88 MIN',480,195,208,'#ffe500','#0c0c0c',28),('DEPOIS',480,402,208,'#ffffff','#0c0c0c',28)]);return final(b)
if __name__=='__main__':
    o=globals()[sys.argv[1]]();cv2.imwrite(sys.argv[2],o);cv2.imwrite(sys.argv[2][:-4]+'_p.jpg',cv2.resize(o,(1280,720),interpolation=cv2.INTER_AREA),[1,92])
