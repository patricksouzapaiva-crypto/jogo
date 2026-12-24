"""Motor de cenas do episódio 2: quadro 1920x1080 em numpy, câmera em profundidade (cv2) e desenho vetorial (skia)."""
import math,os,functools,json,numpy as np,cv2,skia
cv2.setNumThreads(1)
W,H,FPS=1920,1080,24;C='/dev/shm/ep2/c/';FT='/dev/shm/g/f/'
AMAR,ROXO,ESC,BRA,VERM,CIANO=(255,206,20),(106,30,210),(16,10,28),(255,255,255),(236,40,50),(60,220,255)
def lim(x,a=0.,b=1.):return max(a,min(b,x))
def r(t,a,b):return lim((t-a)/(b-a)) if b!=a else float(t>=a)
def suave(x):x=lim(x);return x*x*x*(x*(6*x-15)+10)
def sai(x):x=lim(x);return 1-(1-x)**3
def entra(x):x=lim(x);return x**3
def volta(x,s=1.9):x=lim(x);return 1+(s+1)*(x-1)**3+s*(x-1)**2          # passa do ponto e volta
def elast(t,f=3.2,d=6.):return 0. if t<=0 else 1-math.exp(-d*t)*math.cos(2*math.pi*f*t)   # mola em segundos
def mix(a,b,t):return a+(b-a)*t
def c4(c,a=1.):return skia.Color4f(c[0]/255,c[1]/255,c[2]/255,a)
def tin(c,a=1.,larg=0,**k):
    p=skia.Paint(AntiAlias=True,Color4f=c4(c,a),**k)
    if larg:p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(larg);p.setStrokeCap(skia.Paint.kRound_Cap);p.setStrokeJoin(skia.Paint.kRound_Join)
    return p
def ruido(t,s=0):return math.sin(t*2.1+s)*.5+math.sin(t*3.7+s*2.3)*.3+math.sin(t*6.1+s*5.1)*.2
class Tela:
    def __init__(s):s.a=np.zeros((H,W,4),np.uint8);s.a[...,3]=255;s.sf=skia.Surface(s.a);s.c=s.sf.getCanvas()
    def fundo(s,rgb):s.a[...,:3]=rgb
    def rgb(s):return s.a[...,:3]
# ------------------------------------------------------------------ imagens
@functools.lru_cache(40)
def img(n):return np.load(C+n+'.npy',mmap_mode='r')
@functools.lru_cache(40)
def prof(n):return np.load(C+n+'.d.npy')
@functools.lru_cache(20)
def rec(n):
    a=np.ascontiguousarray(np.load(C+n+'.rgba.npy'));return a
_u,_v=np.meshgrid(np.arange(W,dtype=np.float32)-W/2+.5,np.arange(H,dtype=np.float32)-H/2+.5)
def camera(T,n,cx=.5,cy=.5,z=1.,dx=0.,dy=0.,dz=0.,rot=0.,foco=.5,brilho=1.,ext=None):
    """ilustração com paralaxe. cx,cy: centro (0..1); z: aproximação (1 = largura inteira); dx,dy: deslocamento lateral por profundidade (px na tela);
    dz: empurrão em profundidade (perto cresce mais que o fundo)."""
    g=img(n);d=prof(n);h,w=g.shape[:2];s=max(w/W,H and h/H)if h/w<=H/W else w/W
    s=min(w/W,h/H)/z if h/w<=H/W*1.02 else (w/W)/z
    hx,hy=W/2*s,H/2*s;x0=np.clip(cx*w,hx,w-hx) if rot==0 else cx*w;y0=np.clip(cy*h,hy,h-hy) if rot==0 else cy*h
    U,V=_u,_v
    if rot:
        a=math.radians(rot);U,V=_u*math.cos(a)+_v*math.sin(a),-_u*math.sin(a)+_v*math.cos(a)
    mx,my=x0+U*s,y0+V*s
    if dx or dy or dz:
        bx,by=mx,my
        for _ in range(2):
            p=cv2.remap(d,(mx/3).astype(np.float32),(my/3).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)-foco
            k=1/(1+dz*p);mx=x0+(bx-x0)*k-dx*s*p;my=y0+(by-y0)*k-dy*s*p
    if ext:mx,my=ext(mx.astype(np.float32),my.astype(np.float32),w,h)
    o=cv2.remap(np.asarray(g),mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR if s<1.4 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
    if brilho!=1:o=cv2.convertScaleAbs(o,alpha=brilho)
    T.a[...,:3]=o
    return lambda ix,iy:((ix*w-x0)/s+W/2,(iy*h-y0)/s+H/2)       # ponto da imagem (0..1) -> tela
def cola(T,a,x,y,esc=1.,rot=0.,op=1.,mancha=0,flip=False):
    """recorte RGBA (premultiplicado) centrado em x,y"""
    im=skia.Image.fromarray(np.ascontiguousarray(a),skia.ColorType.kRGBA_8888_ColorType,skia.AlphaType.kPremul_AlphaType) if isinstance(a,np.ndarray) else a
    c=T.c if isinstance(T,Tela) else T;c.save();c.translate(x,y);c.rotate(rot);c.scale(-esc if flip else esc,esc)
    p=skia.Paint(AntiAlias=True,Alphaf=op)
    if mancha:p.setImageFilter(skia.ImageFilters.DropShadow(0,8/esc,mancha/esc,mancha/esc,skia.Color(0,0,0,150)))
    c.drawImage(im,-im.width()/2,-im.height()/2,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear),p);c.restore()
def ondula(a,fase,amp=26,k=1.6,ancora=.75):
    """nado: dobra o recorte (cabeça à direita) numa onda que cresce para os pés"""
    h,w=a.shape[:2];pad=int(amp*2.2);b=cv2.copyMakeBorder(a,pad,pad,0,0,cv2.BORDER_CONSTANT);x=np.arange(w,dtype=np.float32);u=np.clip((ancora*w-x)/(ancora*w),0,1)
    dy=amp*u**1.6*np.sin(fase-u*k*math.pi)+amp*.18*np.sin(fase+.9)*np.clip((x-ancora*w)/w,0,1)*2
    X=np.repeat(x[None],h+2*pad,0);Y=np.arange(h+2*pad,dtype=np.float32)[:,None]+dy[None].astype(np.float32);return cv2.remap(b,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
class Video:
    def __init__(s,arq):s.arq=arq;s.cap=None;s.i=-1
    def quadro(s,t,x0=0,y0=0,x1=1,y1=1):
        if s.cap is None:s.cap=cv2.VideoCapture(s.arq);s.f=s.cap.get(5)
        k=int(t*s.f)
        if k<s.i or k>s.i+90 or s.i<0:s.cap.set(1,k);s.i=k-1
        while s.i<k:
            ok,q=s.cap.read()
            if not ok:break
            s.i+=1;s.u=q
        h,w=s.u.shape[:2];return s.u[int(y0*h):int(y1*h),int(x0*w):int(x1*w),::-1].copy()
    def __call__(s,T,t,vel=1.,brilho=1.,z=1.,cx=.5,cy=.5,nit=0.,cor=0.):
        if s.cap is None:s.cap=cv2.VideoCapture(s.arq);s.f=s.cap.get(5)
        k=int(t*vel*s.f)
        if k<s.i or k>s.i+90 or s.i<0:s.cap.set(1,k);s.i=k-1
        while s.i<k:
            ok,q=s.cap.read()
            if not ok:break
            s.i+=1;s.u=q
        o=s.u[:,:,::-1];h,w=o.shape[:2];s_=min(w/W,h/H)/z;hh,ww=int(H*s_),int(W*s_);y0=int((h-hh)*cy);x0=int((w-ww)*cx);o=cv2.resize(o[y0:y0+hh,x0:x0+ww],(W,H),interpolation=cv2.INTER_CUBIC)
        if nit:o=cv2.addWeighted(o,1+nit,cv2.GaussianBlur(o,(0,0),2.2),-nit,0)
        if cor:m=o.mean(2,keepdims=True);o=np.clip((m+(o-m)*(1+cor)-118)*(1+cor*.35)+118,0,255).astype(np.uint8)
        T.a[...,:3]=cv2.convertScaleAbs(o,alpha=brilho) if brilho!=1 else o
def janela(c,im,x,y,w,t,rot=-4,borda=16):
    """imagem real numa moldura que estala na tela; im: RGB"""
    if t<0:return
    k=elast(t,2.6,6);h=w*im.shape[0]/im.shape[1];c.save();c.translate(x,y);c.rotate(rot+(1-min(1,t*5))*9);c.scale(k,k);r_=skia.Rect.MakeXYWH(-w/2,-h/2,w,h)
    c.drawRect(r_.makeOutset(borda+9,borda+9).makeOffset(14,16),tin((90,30,200)));c.drawRect(r_.makeOutset(borda+9,borda+9),tin(ESC));c.drawRect(r_.makeOutset(borda,borda),tin(BRA))
    a=np.dstack([im,np.full(im.shape[:2],255,np.uint8)]).copy();c.drawImageRect(skia.Image.fromarray(a,skia.kRGBA_8888_ColorType),r_,skia.SamplingOptions(skia.CubicResampler.Mitchell()));c.restore()
def credito(c,s,t=1.,x=1880,y=64):
    """de onde vem a imagem real, no alto à direita, enquanto ela aparece"""
    a=min(1,max(0,t*8));f=fonte(30,'Outfit');s='Imagens: '+s;w=f.measureText(s);r_=skia.Rect.MakeLTRB(x-w-36,y-30,x,y+18);c.drawRoundRect(r_,14,14,tin((10,6,26),.72*a));c.drawString(s,x-w-18,y+5,f,tin((255,255,255),.95*a))
def vaza(a,cor,forca):# tinge o quadro
    if forca>0:
        q=a[...,:3];q[:]=cv2.addWeighted(q,1-forca,np.full_like(q,cor),forca,0)
@functools.lru_cache(4)
def _vin(f):return (1-f*np.clip((_u/W*1.75)**2+(_v/H*1.6)**2-.32,0,1))[...,None].astype(np.float32)
def vinheta(a,f=.6):q=a[...,:3];q[:]=(q*_vin(f)).astype(np.uint8)
def borrao(a,px,ang=0):
    if px<2:return
    n=int(px)|1;k=np.zeros((n,n),np.float32);c=n//2;dx,dy=math.cos(math.radians(ang)),math.sin(math.radians(ang))
    for i in np.linspace(-c,c,n*3):k[int(round(c+dy*i)),int(round(c+dx*i))]=1
    q=a[...,:3];q[:]=cv2.filter2D(q,-1,k/k.sum(),borderType=cv2.BORDER_REFLECT)
def abala(a,z=1.,x=0.,y=0.,rot=0.):
    if abs(z-1)<1e-4 and abs(x)+abs(y)+abs(rot)<.05:return
    M=cv2.getRotationMatrix2D((W/2,H/2),rot,z);M[:,2]+=(x,y);q=a[...,:3];q[:]=cv2.warpAffine(q,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
# ------------------------------------------------------------------ letras
@functools.lru_cache(8)
def tf(n):return skia.Typeface.MakeFromFile(FT+n+'.ttf')
def _tf(n):
    import glob
    k=[f for f in glob.glob(FT+'*') if n.lower() in f.lower()];return k[0]
@functools.lru_cache(8)
def face(n):return skia.Typeface.MakeFromFile(_tf(n))
def fonte(tam,n='Bangers'):f=skia.Font(face(n),tam);f.setSubpixel(True);f.setEdging(skia.Font.Edging.kAntiAlias);return f
def larg(txt,tam,n='Bangers',esp=.02):f=fonte(tam,n);return sum(f.measureText(ch)+tam*esp for ch in txt)
def letreiro(c,txt,x,y,tam,cor=AMAR,cor2=None,borda=ESC,fundo=ROXO,rot=-3,t=9,passo=.028,n='Bangers',al='c',prof_=.09,some=0,treme=0):
    """letra de quadrinho com volume; cada letra pula no seu tempo"""
    f=fonte(tam,n);esp=.02;L=larg(txt,tam,n);cor2=cor2 or tuple(int(k*.86) if i!=2 else int(k*.4) for i,k in enumerate(cor)) if cor!=BRA else (214,208,232)
    c.save();c.translate(x,y);c.rotate(rot);ox=-L/2 if al=='c' else (0 if al=='e' else -L);xs=[];q=ox
    for ch in txt:xs.append(q);q+=f.measureText(ch)+tam*esp
    def glifo(ch):
        p=skia.Path();gl=f.textToGlyphs(ch)
        if ch!=' ':p=f.getPath(gl[0]) or skia.Path()
        return p
    itens=[]
    for i,ch in enumerate(txt):
        if ch==' ':continue
        u=t-i*passo;e=0 if u<=0 else elast(u,3.4,9);e*=1-entra(some)
        if e<=.01:continue
        w=f.measureText(ch);itens.append((glifo(ch),xs[i],w,e,(math.sin(t*40+i*2)*treme if treme else 0)))
    def cada(fn):
        for p,px,w,e,j in itens:
            c.save();c.translate(px+w/2+j,-tam*.35+j*.6);c.rotate((1-min(1.4,e))*-26);c.scale(e,e);c.translate(-w/2,tam*.35);fn(p);c.restore()
    b=tam*.11;pr=tam*prof_
    if fundo:cada(lambda p:[(c.save(),c.translate(pr*k/5,pr*k/5),c.drawPath(p,tin(fundo,1,b*2)),c.restore()) for k in(5,4,3,2,1)])
    cada(lambda p:c.drawPath(p,tin(borda,1,b*1.9)))
    g=skia.GradientShader.MakeLinear([skia.Point(0,-tam*.75),skia.Point(0,tam*.05)],[skia.Color(*cor),skia.Color(*cor2)])
    cada(lambda p:(c.drawPath(p,skia.Paint(AntiAlias=True,Shader=g)),))
    c.restore()
def texto(c,txt,x,y,tam,cor=BRA,n='Outfit',al='c',a=1.):
    f=fonte(tam,n);w=f.measureText(txt);c.drawString(txt,x-(w/2 if al=='c' else 0 if al=='e' else w),y,f,tin(cor,a))
@functools.lru_cache(64)
def _pinc(w,h,sem):
    rg=np.random.default_rng(sem);n=26;p=skia.Path();topo=[(-w/2+w*i/n,-h/2+rg.normal(0,h*.035)) for i in range(n+1)];d=[(w/2+rg.uniform(-.02,.05)*w*(1 if i%2 else -.5),-h/2+h*i/9) for i in range(10)];b=[(w/2-w*i/n,h/2+rg.normal(0,h*.035)) for i in range(n+1)];e=[(-w/2-rg.uniform(-.02,.05)*w*(1 if i%2 else -.5),h/2-h*i/9) for i in range(10)]
    pts=topo+d+b+e;p.addPoly([skia.Point(*k) for k in pts],True);return p
def pincel(c,x,y,w,h,cor,sem=1,rot=0,t=1.,a=1.):
    """pincelada que é passada da esquerda para a direita"""
    if t<=0:return
    c.save();c.translate(x,y);c.rotate(rot);k=sai(t);c.clipRect(skia.Rect.MakeLTRB(-w*.62,-h,-w*.62+w*1.24*k,h));c.drawPath(_pinc(int(w),int(h),sem),tin(cor,a));c.restore()
def placa(c,txt,x,y,tam,t,cor=AMAR,letra=ESC,rot=-2,sem=3,alvo=None,sub=None,n='Bangers'):
    """rótulo em pincelada, com seta curva até o alvo"""
    if t<=0:return
    w=larg(txt,tam,n)+tam*1.1;k=elast(t,2.6,8)
    if alvo:
        u=sai(r(t,.10,.38))
        if u>0:
            p=skia.Path();p.moveTo(x,y);mx,my=(x+alvo[0])/2,(y+alvo[1])/2-40;p.quadTo(mx,my,*alvo);pm=skia.PathMeasure(p,False);s=skia.Path();pm.getSegment(0,pm.getLength()*u,s,True)
            c.drawPath(s,tin(ESC,1,17));c.drawPath(s,tin(cor,1,8))
            if u>=.98:q=1+.25*math.sin(t*7)*math.exp(-t);c.drawCircle(*alvo,17*q,tin(ESC));c.drawCircle(*alvo,11*q,tin(cor))
    c.save();c.translate(x,y);c.scale(k,k);pincel(c,7,9,w,tam*1.25,ESC,sem+1,rot,1);pincel(c,0,0,w,tam*1.25,cor,sem,rot,1)
    c.rotate(rot);f=fonte(tam,n);q=-larg(txt,tam,n)/2
    for ch in txt:c.drawString(ch,q,tam*.36,f,tin(letra));q+=f.measureText(ch)+tam*.02
    c.restore()
    if sub and t>.15:
        w2=fonte(tam*.46,'Outfit').measureText(sub)+36;a=r(t,.15,.3);c.save();c.translate(x,y+tam*.98);c.rotate(rot);c.drawRoundRect(skia.Rect.MakeLTRB(-w2/2,-tam*.36,w2/2,tam*.3),10,10,tin(ESC,.92*a));texto(c,sub,0,tam*.14,tam*.46,BRA,a=a);c.restore()
def reticula(c,x,y,w,h,cor,a=.5,passo=22,dir_=1):
    """pontos de quadrinho que diminuem"""
    p=tin(cor,a)
    for j in range(int(h/passo)+1):
        for i in range(int(w/passo)+1):
            k=i*passo/w if dir_>0 else 1-i*passo/w;rr=passo*.42*(1-k)
            if rr>1:c.drawCircle(x+i*passo+(passo/2 if j%2 else 0),y+j*passo,rr,p)
def raios(c,x,y,n,cor,a=1.,giro=0,R=2400,dentro=0):
    p=skia.Path()
    for i in range(n):
        a0=2*math.pi*(i/n)+giro;a1=a0+math.pi/n*.95;p.moveTo(x+math.cos(a0)*dentro,y+math.sin(a0)*dentro);p.lineTo(x+math.cos(a0)*R,y+math.sin(a0)*R);p.lineTo(x+math.cos(a1)*R,y+math.sin(a1)*R);p.lineTo(x+math.cos(a1)*dentro,y+math.sin(a1)*dentro);p.close()
    c.drawPath(p,tin(cor,a))
def estouro(c,x,y,R,cor,n=16,sem=1,rot=0,borda=ESC,lb=10,dent=.62):
    rg=np.random.default_rng(sem);p=skia.Path()
    for i in range(n*2):
        a=math.pi*i/n+math.radians(rot);q=R*(rg.uniform(.92,1.12) if i%2==0 else dent*rg.uniform(.9,1.08));(p.moveTo if i==0 else p.lineTo)(x+math.cos(a)*q,y+math.sin(a)*q)
    p.close();c.drawPath(p,tin(cor))
    if lb:c.drawPath(p,tin(borda,1,lb))
def bolha(c,x,y,R,a=1.):
    g=skia.GradientShader.MakeRadial(skia.Point(x-R*.2,y-R*.25),R*1.25,[skia.Color(255,255,255,int(18*a)),skia.Color(150,225,255,int(50*a)),skia.Color(230,250,255,int(190*a))],[0,.72,1]);c.drawCircle(x,y,R,skia.Paint(AntiAlias=True,Shader=g));c.drawCircle(x,y,R,tin(ESC,.75*a,max(1.5,R*.05)));c.drawCircle(x,y,R*.93,tin(BRA,.7*a,max(1,R*.035)))
    c.save();c.translate(x-R*.42,y-R*.45);c.rotate(-40);c.drawOval(skia.Rect.MakeLTRB(-R*.2,-R*.1,R*.2,R*.1),tin(BRA,.92*a));c.restore()
def bolhas(c,t,n=26,sem=5,vel=190,x0=0,x1=W,a=.8,rmin=4,rmax=20,y0=H+60,topo=-60):
    rg=np.random.default_rng(sem)
    for i in range(n):
        x,rr,f,v=rg.uniform(x0,x1),rg.uniform(rmin,rmax)*rg.uniform(.4,1),rg.uniform(0,1),rg.uniform(.7,1.3);h=y0-topo;y=y0-((f*h+t*vel*v*(.6+rr/rmax))%h);bolha(c,x+math.sin(t*2+i)*rr*.9,y,rr,a)
def flash(a,k,cor=BRA):vaza(a,cor,lim(k))
