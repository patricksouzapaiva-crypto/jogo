"""Atalhos das cenas do episódio completo: fábricas de cena, multidão, citação, raio-X, ícones e fichas."""
from pec6 import *
from g6 import _zoom
def _f(nome,fn):
    def h(T,t,g):return fn(T,t,g,h.d)
    h.__name__=nome;h.d=2.5;return h
def des(nome,n,cam,fx=None,b=1.,rot=0,mov=None,**k):
    """ilustração com câmera (cx,cy,z0,z1[,cx1,cy1]) e um acabamento fx(T,t,g,m,d)"""
    cx,cy,z0,z1=cam[:4];x1,y1=(list(cam[4:])+[None,None])[:2]
    def fn(T,t,g,d):
        m=img4(T,n,t,cx,cy,z0,z1,d,cx1=x1,cy1=y1,brilho=b,rot=rot,**k);fx and fx(T,t,g,m,d)
    return _f(nome,fn)
VID=[]
def vid(nome,n,ss,cam,fx=None,vel=1.,**k):
    """trecho real (z0,z1,cx,cy)"""
    def fn(T,t,g,d):m=filme(T,n,t,ss,d,vel,*cam,**k);fx and fx(T,t,g,m,d)
    h=_f(nome,fn);VID.append((nome,n,ss,vel,h));return h
def fto(nome,n,cam,fx=None,**k):
    cx,cy,z0,z1=cam[:4];x1,y1=(list(cam[4:])+[None,None])[:2]
    def fn(T,t,g,d):m=fot(T,n,t,cx,cy,z0,z1,d,x1,y1,**k);fx and fx(T,t,g,m,d)
    return _f(nome,fn)
def pal(nome,fx,esq='roxo',v=.4):
    """cena desenhada no palco de cor"""
    def fn(T,t,g,d):palco(T,g,esq) if esq else None;fx(T,t,g,d);vinheta(T.a,v);corte(T,t,0,60,.1)
    return _f(nome,fn)
def com_lento(f):
    def h(T,t,g,d):f(T,t,g,d);lento(T,t,d)
    return h
def fecha(L):
    o=[]
    for i,(a,f) in enumerate(L[:-1]):f.d=L[i+1][0]-a;o.append((a,L[i+1][0],f))
    return o
def titulo_(num,nome,tam,esq='azul'):
    def fn(T,t,g,d):palco(T,g,esq);titulo(T,t,num,nome,tam=tam)
    return _f(f'titulo{num}',fn)
def bate(T,t,t0,f=16):
    s=max(0,1-(t-t0)/.3) if t>t0 else 0;s and treme5(T,int(f*s*math.sin(t*80)),int(f*.4*s*math.cos(t*67)))
def ponto(c,x,y,g,cor=(255,84,50)):
    p=.5+.5*math.sin(g*9);c.drawCircle(x,y,34+26*p,tin(AMAR,.6*(1-p),8));c.drawCircle(x,y,20,tin(ESC));c.drawCircle(x,y,13,tin(cor))
def lento(T,t,d,t0=.9,z=.055,ax=W/2,ay=H/2):
    """aproximação bem lenta por cima da cena pronta, para nada ficar parado"""
    if t<=t0:return
    k=1+z*(t-t0)/max(d-t0,.1);b=np.ascontiguousarray(np.asarray(T.a)).copy();T.a[...]=cv2.warpAffine(b,np.float32([[k,0,ax*(1-k)],[0,k,ay*(1-k)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def mapa_(nome,p0,p1,R0,R1,dest,pt,rot,sub=None,lx=440,ly=860,tam=150):
    def fn(T,t,g,d):
        on=mapa(T,t,p0,p1,R0,R1,dest,ini=.0,dur=1.0);x,y,z=on(*pt);c=T.c
        if t>.55:ponto(c,x,y,t-.55);ly_=min(ly,1010-tam*1.22) if sub else ly;placa(c,rot,lx,ly_,tam,t-.60,rot=-3,sem=5,alvo=(x+(-18 if lx<x else 18),y+(14 if ly_>y else -14)),sub=sub)
        lento(T,t,d,ax=60,ay=1000)
    return _f(nome,fn)
def quieto_(T,t,g,m,d):pass
# ---------------------------------------------------------------- gente em silhueta
def pessoa(c,x,y,e,cor=(12,6,32),a=1.,mulher=False):
    """meio corpo genérico; (x,y) = queixo"""
    p=skia.Path();p.moveTo(x-46*e,y+62*e);p.cubicTo(x-48*e,y+10*e,x-22*e,y+6*e,x,y+4*e);p.cubicTo(x+22*e,y+6*e,x+48*e,y+10*e,x+46*e,y+62*e);p.close();q=skia.Path();q.addOval(skia.Rect.MakeLTRB(x-25*e,y-56*e,x+25*e,y+10*e));c.drawPath(une(p,q),tin(cor,a))
def multidao(c,NX,NY,dx,dy,y0,vis,e=.36,cor=(12,6,32),marca=None):
    n=0
    for j in range(NY):
        for i in range(NX):
            n+=1
            if n>vis:return
            x=W/2+(i-(NX-1)/2)*dx+(dx/2 if j%2 else 0)*.0;y=y0+j*dy;pessoa(c,x,y,e,cor if marca is None or marca!=n else VERM)
# ---------------------------------------------------------------- citação
def citacao(c,linhas,x,y,tam,t,autor=None,passo=.045,cor=BRA):
    """frase entre aspas em faixa escura, palavra por palavra"""
    if t<=0:return
    k=sai(r(t,0,.25));w=max(base.larg(l,tam,'Bangers',0) for l in linhas)/2+90;h=len(linhas)*tam*1.12;c.save();c.translate(x,y+30*(1-k));q=skia.Rect.MakeLTRB(-w,-h/2-54,w,h/2+(84 if autor else 44));c.drawRoundRect(q.makeOffset(10,14),26,26,tin(ESC,.45*k));c.drawRoundRect(q,26,26,tin((24,14,48),.93*k));c.drawRoundRect(q.makeInset(9,9),19,19,tin(AMAR,k,6));n=int((t-.12)/passo);tot=0
    for i,l in enumerate(linhas):
        v=l[:max(0,n-tot)];tot+=len(l);W0=base.larg(l,tam,'Bangers',0)/2
        if v:texto(c,v,-W0,-h/2+tam*(.86+i*1.12),tam,cor,'Bangers','e')
    texto(c,'“',-w+34,-h/2+34,210,AMAR,'Bangers','e',a=k)
    if autor:texto(c,autor,w-50,h/2+56,46,AMAR,'Bangers','d',a=r(t,.3,.5))
    c.restore()
# ---------------------------------------------------------------- raio-X
RXC=(150,232,255)
def fundo_rx(c,g,cor=((14,34,84),(4,8,28))):
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H/2),1200,[skia.Color(*cor[0]),skia.Color(*cor[1])])))
    for i in range(0,W+1,96):c.drawLine(i,0,i,H,tin((90,170,255),.10,2))
    for i in range(0,H+1,96):c.drawLine(0,i,W,i,tin((90,170,255),.10,2))
_MRX=skia.ColorFilters.Matrix([-.10,-.18,-.04,0,.42, -.22,-.42,-.08,0,.92, -.24,-.46,-.09,0,1.10, 0,0,0,1,0])
def bicho_rx(c,n,x,y,alt,k=1.,op=1.,flip=False,rot=0.):
    """recorte passando para raio-X (k 0..1): traço aceso, corpo escuro"""
    bicho(c,n,x,y,alt,op=1-k,flip=flip,rot=rot);s=_SL_(n);e=alt/s.height();c.save();c.translate(x,y);c.rotate(rot);c.scale(-e if flip else e,e);sm=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
    c.drawImage(s,-s.width()/2,-s.height(),sm,skia.Paint(Alphaf=.55*k*op,ColorFilter=_MRX,ImageFilter=skia.ImageFilters.Blur(16,16),BlendMode=skia.BlendMode.kScreen));c.drawImage(s,-s.width()/2,-s.height(),sm,skia.Paint(Alphaf=k*op,ColorFilter=_MRX));c.restore()
def _SL_(n):
    import pec6
    if n not in pec6._SL:pec6._SL[n]=skia.Image.fromarray(np.ascontiguousarray(rec(n)),skia.ColorType.kRGBA_8888_ColorType,skia.AlphaType.kPremul_AlphaType)
    return pec6._SL[n]
def icone(c,q,x,y,e,rot=0,a=1.):
    """objetos do raio-X, em traço aceso; e=1 -> uns 200 px"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);F=(26,74,136)
    def P(p,l=7):
        b=tin(RXC,.75*a,l+8);b.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,12));c.drawPath(p,b);c.drawPath(p,tin(F,a));c.drawPath(p,tin((222,248,255),a,l))
    def pol(L,f=True):p=skia.Path();p.addPoly([P2(*v) for v in L],f);return p
    def rr(x0,y0,x1,y1,k=10):p=skia.Path();p.addRoundRect(skia.Rect.MakeLTRB(x0,y0,x1,y1),k,k);return p
    if q=='serra':
        L=[(-130,-22),(130,-22),(130,10)]
        for i in range(20):L+=[(130-i*13,24),(130-i*13-6,8)]
        P(pol(L+[(-130,10)]),6);[c.drawCircle(s*112,-6,8,tin((222,248,255),a,5)) for s in(-1,1)]
    elif q=='broca':
        P(pol([(-140,-15),(-66,-15),(-66,15),(-140,15)]));P(pol([(-66,-22),(92,-22),(134,0),(92,22),(-66,22)]))
        for i in range(6):c.drawLine(-52+i*27,22,-34+i*27,-22,tin((222,248,255),a,7))
    elif q=='celular':
        P(rr(-52,-100,52,100,18));P(rr(-38,-82,38,-18,6),5)
        for i in range(9):c.drawRoundRect(skia.Rect.MakeXYWH(-36+(i%3)*26,0+(i//3)*28,19,18),4,4,tin((222,248,255),a))
    elif q=='carregador':
        k=skia.Path();k.moveTo(0,64);k.cubicTo(0,130,120,110,110,40);k.cubicTo(104,-10,150,-30,150,-70);c.drawPath(k,tin((222,248,255),a,8));P(rr(-56,-44,56,66,16));P(rr(-34,-92,-18,-44,3),5);P(rr(18,-92,34,-44,3),5)
    elif q=='bateria':
        for i in(-1,0,1):P(rr(i*76-30,-56,i*76+30,66,8));P(rr(i*76-13,-74,i*76+13,-56,3),5);c.drawLine(i*76-12,4,i*76+12,4,tin((222,248,255),a,7));c.drawLine(i*76,-8,i*76,16,tin((222,248,255),a,7)) if i==0 else None
    elif q=='cartao':
        P(pol([(-48,-66),(24,-66),(48,-40),(48,66),(-48,66)]));[c.drawLine(-32+i*15,-52,-32+i*15,-26,tin((222,248,255),a,6)) for i in range(4)]
    elif q=='fone':
        k=skia.Path();k.addArc(skia.Rect.MakeLTRB(-70,-80,70,80),180,180);c.drawPath(k,tin(RXC,.5*a,24));c.drawPath(k,tin((222,248,255),a,10));P(rr(-92,-14,-54,64,16));P(rr(54,-14,92,64,16))
    c.restore()
# ---------------------------------------------------------------- ficha no fim do caso
def ficha_fim(nome,num,linhas,retr,ti,tc,lado=(1330,838),extra=None,tam=170,e1=1.10):
    """a ficha cai, as linhas batem à máquina, o carimbo INOCENTE desce em ti e a linha CULPADO aparece em tc"""
    def fn(T,t,g,d):
        c=T.c;z=1.0+.06*r(t,0,d);c.save();c.translate(W/2,540);c.scale(z,z);c.translate(-W/2,-540);mesa(c);k=entra(r(t,0,.20));e=mix(1.9,e1,k);ficha6(c,W/2,520,num,[(a,b,t-u) for a,b,u in linhas],retrato=retr,rot=mix(12,-2,k),e=e,culpado=t-tc,g=g);extra and extra(c,t,g)
        ti and carimbao(c,'INOCENTE',lado[0],lado[1],t-ti,rot=-7,tam=tam);c.restore();ti and bate(T,t,ti+.10);vinheta(T.a,.45);corte(T,t,0,60,.1)
    return _f(nome,fn)
def confete(c,u,n=70,sem=3):
    rg=np.random.default_rng(sem)
    for i in range(n):
        x=rg.uniform(0,W);v=rg.uniform(260,620);y=-60+v*u-rg.uniform(0,500)+300*min(1,u*1.2);a=rg.uniform(0,360)+u*rg.uniform(-300,300);co=[AMAR,(255,84,90),(120,220,255),(160,240,130),(210,150,255)][i%5]
        if -40<y<H+40:c.save();c.translate(x+24*math.sin(u*4+i),y);c.rotate(a);c.drawRect(skia.Rect.MakeLTRB(-12,-7*abs(math.cos(u*6+i))-2,12,7*abs(math.cos(u*6+i))+2),tin(co));c.restore()
__all__=[n for n in list(globals()) if not n.startswith('__')]
