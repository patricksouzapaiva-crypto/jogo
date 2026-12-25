"""Peças dos casos 5 a 1: criaturas reais recortadas como atores, cenas curtas numa linha só, grades de contagem."""
from pec4 import *
from cenas4 import img4,selo_,bracom,M,_tira,_pcent
from mais import mapa,folhinha,ficha,crono,halo,motas,neveca,folhas,palpebras,iris,coracao_linha
GPZ='Creature Feature, Gladys Porter Zoo';VAZ='Virginia Zoo / Norfolk News Now';BIOP='What Bugs?, ABQ BioPark'
for n in 'anda cabeca come filhote folha frente longe ovos ovos2 pe pe2 perfil racha vira'.split():CR['ca_'+n]=GPZ
for n in 'garra garra2 olhos cima'.split():CR['ca_'+n]=VAZ
for n in 'tronco tronco2 dedo costas mao0 mao mao2 braco braco2 braco3 passa ombro'.split():CR['am_'+n]=BIOP
LOR=(1.85,1.9,2.4)
def RL(n,ss,vel=.8,z0=1.04,z1=1.12,cx=.5,cy=.5,*ov,d=2.5,**k):
    """cena de vídeo real; ov = funções (T,m,t,g) desenhadas por cima"""
    def f(T,t,g):
        m=lento(T,n,t,ss,vel,z0,z1,d=d,cx=cx,cy=cy,**k)
        for o in ov:o(T,m,t,g)
    return f
def GP(n,ss,vel=.8,cy=.3,*ov,z=1.31,**k):return RL(n,ss,vel,z,z+.07,.93,cy,*ov,**k)   # corta a marca do zoológico no canto
def FT(n,cx,cy,z0,z1,*ov,cx1=None,cy1=None,d=2.5,**k):
    def f(T,t,g):
        m=foto(T,n,t,cx,cy,z0,z1,d,cx1,cy1,**k)
        for o in ov:o(T,m,t,g)
    return f
def IL(n,cx,cy,z0,z1,*ov,cx1=None,cy1=None,d=2.5,**k):
    def f(T,t,g):
        m=img4(T,n,t,cx,cy,z0,z1,d,cx1,cy1,**k)
        for o in ov:o(T,m,t,g)
    return f
def L_(s,x,y,tam,t0,cor=AMAR,rot=-3,ate=99):return lambda T,m,t,g:t>t0 and t<ate and letreiro(T.c,s,x,y,tam,cor,t=t-t0,rot=rot)
def P_(s,x,y,tam,t0,cor=AMAR,rot=-2,sem=3,sub=None,alvo=None,ate=99):return lambda T,m,t,g:t>t0 and t<ate and placa(T.c,s,x,y,tam,t-t0,cor=cor,rot=rot,sem=sem,sub=sub,alvo=m(*alvo) if alvo else None)
def O_(x,y,rx,ry,t0,rot=0,cor=AMAR):return lambda T,m,t,g:laco(T.c,*m(x,y),rx,ry,t-t0,rot=rot,cor=cor)
def S_(s,x,y,t0,cor=(255,60,64),rot=-8,tam=150):return lambda T,m,t,g:selo_(T.c,s,x,y,t-t0,cor,rot,tam)
def E_(t0,t1,k=1.):return lambda T,m,t,g:t>t0 and escurece_(T,suave(r(t,t0,t1))*k)
def escurece_(T,k):T.a[...,:3]=(T.a[...,:3]*(1-k)).astype(np.uint8)
def treme_(T,t,t0,a=14,d=.4):
    u=t-t0
    if 0<=u<d:q=a*(1-u/d);T.a[...,:3]=np.roll(T.a[...,:3],(int(q*math.sin(u*61)),int(q*math.cos(u*53))),(0,1))
_AT={}
def ator_(c,n,x,y,larg_,rot=0.,vira=False,a=1.,luz=1.35,borda=9,sombra=True,ancora=1.,ex=1.,ey=1.,cor=None):
    """criatura real recortada, com contorno branco de adesivo; (x,y) é o meio da base"""
    if (n,luz,cor) not in _AT:
        q=np.load(f'/dev/shm/ep4/c/{n}.rgba.npy');b=q[...,:3].astype(np.float32);b=((b/255)**(1/luz)*255)
        if cor:b=np.ones_like(b)*np.float32(cor)
        _AT[(n,luz,cor)]=skia.Image.fromarray(np.ascontiguousarray(np.dstack([b.clip(0,255).astype(np.uint8),q[...,3]])),skia.ColorType.kRGBA_8888_ColorType,skia.AlphaType.kUnpremul_AlphaType)
    im=_AT[(n,luz,cor)];w,h=im.width(),im.height();e=larg_/w;o=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
    if sombra:s=tin(ESC,.42*a);s.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,14));c.drawOval(skia.Rect.MakeLTRB(x-larg_*.40,y-16,x+larg_*.40,y+26),s)
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e*ex*(-1 if vira else 1),e*ey)
    if borda:pt=skia.Paint(AntiAlias=True,Alphaf=a);pt.setImageFilter(skia.ImageFilters.Dilate(borda/e,borda/e,skia.ImageFilters.ColorFilter(skia.ColorFilters.Blend(skia.Color(255,255,255,255),skia.BlendMode.kSrcIn))));c.drawImage(im,-w/2,-h*ancora,o,pt)
    c.drawImage(im,-w/2,-h*ancora,o,skia.Paint(AntiAlias=True,Alphaf=a));c.restore();return h*e
def capim(c,y,t,cor=(34,96,44),n=60,alt=90,sem=2):
    """moita de capim na frente: esconde o pé que a foto não mostra"""
    rg=np.random.default_rng(sem);c.drawRect(skia.Rect.MakeLTRB(-10,y,W+10,H+10),tin(cor))
    for i in range(n):
        x=float(i*(W+80)/n-40+rg.uniform(-14,14));h=alt*float(rg.uniform(.5,1.15));b=9*math.sin(t*1.7+i*.9);p=skia.Path();p.moveTo(x-15,y+8);p.quadTo(x-4,y-h*.5,x+b+float(rg.uniform(-22,22)),y-h);p.quadTo(x+9,y-h*.4,x+17,y+8);p.close();k=.75+.5*float(rg.random());c.drawPath(p,tin(tuple(min(255,int(v*k)) for v in cor)));c.drawPath(p,tin(ESC,.55,4))
def pessoa(c,x,y,alt,cor=(20,12,40),borda=BRA):
    """silhueta de pessoa em pé, de frente; (x,y) é o chão"""
    e=alt/180.;cap=M.capsula;F=[M.oval(0,-166,12,15),cap((-15,-138),(15,-138),9,9),cap((0,-136),(0,-92),19,16),cap((-20,-136),(-27,-84),6.5,5),cap((20,-136),(27,-84),6.5,5),cap((-8,-88),(-10,-8),9.5,6),cap((8,-88),(10,-8),9.5,6),cap((-11,-4),(-19,-3),4.5,4),cap((11,-4),(19,-3),4.5,4),cap((0,-150),(0,-140),6,6)];o=F[0]
    for f in F[1:]:o=skia.Op(o,f,skia.PathOp.kUnion_PathOp)
    c.save();c.translate(x,y);c.scale(e,e);borda and c.drawPath(o,tin(borda,1,16/e));c.drawPath(o,tin(cor));c.restore()
def grade(c,n,lin,x0,y0,dx,dy,pinta,t,por=.012):
    for i in range(n):
        u=t-i*por
        if u>0:c.save();c.translate(x0+(i%lin)*dx,y0+(i//lin)*dy);k=elast(u,3,9);c.scale(k,k);pinta(c,i);c.restore()
def ceu_(T,a,b):c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(*a),skia.Color(*b)])))
def fim_(T,t,v=.4):vinheta(T.a,v);corte(T,t,0,60,.09)
def cenas_(L,ini=0):
    """[(começo, função), ..., (fim, None)] -> [(começo, fim, função)]"""
    return [(a,L[i+1][0],f) for i,(a,f) in enumerate(L[:-1])]
