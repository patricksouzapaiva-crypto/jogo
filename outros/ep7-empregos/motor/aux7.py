"""Atalhos das cenas do ep. 7: fábricas de cena do ep. 6 com as peças do ep. 7"""
from pec7 import *
from aux6 import _f,des,vid,VID,fto,com_lento,fecha,titulo_,ponto,lento,mapa_,citacao,fundo_rx,bicho_rx,icone,RXC
from g7 import bate,quica,_balcao,garrafa,_zoom
def pal(nome,fx,esq='roxo',v=.4):
    def fn(T,t,g,d):palco(T,g,esq) if esq else None;fx(T,t,g,d);vinheta(T.a,v);corte(T,t,0,60,.1)
    return _f(nome,fn)
def func(nome,keys,emp=(),x=960,y=1050,e=1.,esq='roxo',linhas=(),dur=4,sem=80,atras=None,frente=None,pisca=False):
    """o personagem de gravata no palco. linhas: (texto,x,y,tam,t,cor,rot)"""
    def fx(T,t,g,d):
        c=T.c;atras and atras(T,t,g,d);chefe(c,ator(nome,dur,keys,list(emp),semente=sem,pisca=pisca)(t),x,y,e);frente and frente(T,t,g,d)
        for s,a,b,tm,q,*k in linhas:letreiro(c,s,a,b,tm,k[0] if k else AMAR,t=t-q,rot=k[1] if len(k)>1 else -2)
    return pal(nome,fx,esq)
# ---------------------------------------------------------------- acabamentos curtos para des()/vid()/fto(): todos recebem (T,t,g,m,d)
def junta(*fs):return lambda *a:[f(*a) for f in fs if f]
def L(s,x,y,tam,q=.12,cor=AMAR,rot=-2,c2=None):return lambda T,t,g,m,d:letreiro(T.c,s,x,y,tam,cor,c2,t=t-q,rot=rot)
def B(s,q=.12,tam=190,cor=AMAR,y=985,rot=-2,c2=None):return L(s,W/2,y,tam,q,cor,rot,c2)# letreiro no pé, centralizado
def PL(s,x,y,tam,q=.12,rot=-2,sem=5,al=None,cor=AMAR,sub=None):return lambda T,t,g,m,d:placa(T.c,s,x,y,tam,t-q,cor=cor,rot=rot,sem=sem,sub=sub,alvo=m(*al) if al else None)
def SE(s,x,y,q,cor=VERM,rot=-6,tam=170):
    def f(T,t,g,m,d):selo_(T.c,s,x,y,t-q,cor=cor,rot=rot,tam=tam);bate(T,t,q+.10,12)
    return f
def FO(s,x,y,e,q,sub='ANO',rot=-4,cor=VERM):return lambda T,t,g,m,d:folhinha(T.c,s,x,y,e,t-q,sub=sub,rot=rot,cor=cor)
def CIT(linhas,x,y,tam,q=.05,autor=None,passo=.045):return lambda T,t,g,m,d:citacao(T.c,linhas,x,y,tam,t-q,autor,passo)
def MO(n=22,cor=(255,236,180),a=.5):return lambda T,t,g,m,d:motas(T.c,g,n,cor,a=a)
VERDE_=(30,150,84)
P_=lambda **k:dict(NEUTRO,**k)
MOSTRA=dict(te='punho',td='aponta',mdx=170,mdy=-30,mdr=78,mex=-90,mey=90,vira=.6,ox=.9,luz=1,lampy=-30,se=-8,sd=-8)
OPA=dict(te='aberta',td='aberta',mex=-140,mey=-30,mer=-40,mdx=140,mdy=-30,mdr=40,abe=1.25,abd=1.25,se=-14,sd=-14,luz=1,lampy=-40)
COMUM=dict(te='punho',td='punho',mex=-90,mey=90,mdx=100,mdy=90)
G_=lambda a,b,ca,cb:skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(*a),P2(*b)],[skia.Color(*ca),skia.Color(*cb)]))
# ---------------------------------------------------------------- água em ondas de desenho, até o pé da tela
def onda(c,y,g,cor=((40,150,200),(10,50,110)),a=1.,amp=12,vel=2.2,x0=-20,x1=W+20,y1=H+40,brilho=True):
    p=skia.Path();p.moveTo(x0,y1);xs=np.linspace(x0,x1,50);[p.lineTo(float(x),y+amp*math.sin(x/110+g*vel)+amp*.5*math.sin(x/47-g*vel*1.4)) for x in xs];p.lineTo(x1,y1);p.close();q=G_((0,y),(0,y1),(*cor[0],int(255*a)),(*cor[1],int(255*a)));c.drawPath(p,q);l=skia.Path()
    for i,x in enumerate(xs):(l.moveTo if i==0 else l.lineTo)(float(x),y+amp*math.sin(x/110+g*vel)+amp*.5*math.sin(x/47-g*vel*1.4))
    c.drawPath(l,tin(ESC,1,9));l.offset(0,9);c.drawPath(l,tin((220,246,255),.85,6))
    if brilho:
        for i in range(12):x=x0+((i*173+g*40)%(x1-x0));yy=y+50+(i*67)%150;yy<y1-40 and c.drawLine(x,yy,x+60+20*math.sin(i),yy,tin((220,246,255),.35,6))
def galho(c,x,y,L_,rot,w=16,cor=(142,88,52)):
    c.save();c.translate(x,y);c.rotate(rot);c.drawLine(-L_/2,0,L_/2,0,tin(ESC,1,w+12));c.drawLine(-L_/2,0,L_/2,0,tin(cor,1,w));c.drawLine(-L_/2+8,-w*.22,L_/2-8,-w*.22,tin(tuple(min(255,int(v*1.35)) for v in cor),1,w*.2));c.drawCircle(L_/2,0,w*.42,tin((236,196,140)));c.restore()
def dique(c,x,y,e,k,sem=3,g=0.):
    """barragem de galhos vista de frente, (x,y)=base; k 0..1 = quanto já foi feita"""
    rg=np.random.default_rng(sem);n=34;c.save();c.translate(x,y);c.scale(e,e)
    for i in range(n):
        f=i/n;u=lim((k-f*.9)/.1);larg_=330*(1-f*.55);gx=rg.uniform(-larg_,larg_)*.62;ro=rg.uniform(-26,26);L_=rg.uniform(170,300)*(1-f*.3);tom=rg.uniform(.78,1.15)
        if u>0:galho(c,gx,-f*210-10-160*(1-sai(u)),L_,ro+40*(1-u),17,tuple(int(v*tom) for v in(142,88,52)))
    c.restore()
def pilha(c,x,y,n,e=1.,sem=2,bal=0.):
    """pilha de pastas de papel com n folhas; (x,y) = base"""
    rg=np.random.default_rng(sem);cs=[(250,244,226),(240,214,150),(226,232,246),(236,170,120)];c.save();c.translate(x,y);c.scale(e,e);yy=0
    for i in range(int(math.ceil(n))):
        h=float(rg.integers(16,34));w=rg.uniform(210,250);dx=rg.uniform(-16,16)+bal*math.sin(i*.5)*i*.4;co=cs[rg.integers(0,4)];k=lim(n-i);yy-=h*k;q=skia.Rect.MakeLTRB(dx-w/2-20,yy-260*(1-k),dx+w/2+20,yy+h-260*(1-k));c.drawRoundRect(q.makeOutset(4,4),5,5,tin(ESC));c.drawRoundRect(q,3,3,tin(co));[c.drawLine(q.left()+8,q.top()+6+j*7,q.right()-8,q.top()+6+j*7,tin((120,100,120),.35,2)) for j in range(int((h-6)//7))]
    c.restore();return y+yy*e
def moedas(c,x,y,n,e=1.,cor=(255,206,60)):
    """pilha de n moedas; (x,y)=base"""
    c.save();c.translate(x,y);c.scale(e,e)
    for i in range(int(math.ceil(n))):
        k=lim(n-i);yy=-i*26-300*(1-k)
        if k<=0:continue
        for co,o in((ESC,8),(tuple(int(v*.72) for v in cor),0)):q=skia.Path();q.addRoundRect(skia.Rect.MakeLTRB(-88-o,yy-24-o,88+o,yy+24+o),40,40);c.drawPath(q,tin(co))
        c.drawOval(skia.Rect.MakeLTRB(-86,yy-34,86,yy+6),tin(ESC));c.drawOval(skia.Rect.MakeLTRB(-80,yy-30,80,yy+2),tin(cor))
    c.restore()
def conta(c,s,x,y,tam,cor=AMAR,rot=-2,al='c'):letreiro(c,s,x,y,tam,cor,t=9,rot=rot,al=al)
def manchete(c,x,y,e,rot,n,linhas,enq=(.5,.5,1.1),tm=104):
    """folha de jornal deitada com manchete em até 3 linhas e uma figura"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);q=skia.Rect.MakeLTRB(-640,-470,640,470);c.drawRect(q.makeOffset(16,28),macio(ESC,.55,22));c.drawRect(q.makeOutset(9,9),tin(ESC));c.drawRect(q,tin((240,232,212)));texto(c,'JORNAL DO MUNDO',0,-372,104,ESC,'Bangers');c.drawLine(-600,-344,600,-344,tin(ESC,1,7));c.drawLine(-600,-330,600,-330,tin(ESC,1,3))
    from pec7 import _linhas
    for i,l in enumerate(linhas):
        t_=tm
        while base.larg(l,t_,'Bangers',0)>1200:t_-=3
        texto(c,l,-600,-232+i*tm*1.02,t_,ESC,'Bangers','e')
    y0=-232+(len(linhas)-1)*tm*1.02+36;f=skia.Rect.MakeLTRB(-600,y0,110,436);c.save();c.clipRect(f);foto_em(n,*enq)(c,f);c.restore();c.drawRect(f,tin(ESC,1,6));_linhas(c,150,y0+6,450,int((436-y0)//26),26,3);c.restore()
def zoomc(c,z,x=W/2,y=H/2):c.translate(x,y);c.scale(z,z);c.translate(-x,-y)
def sombra(c,x,y,w,h=26,a=.5):c.drawOval(skia.Rect.MakeLTRB(x-w,y-h,x+w,y+h),macio((8,2,20),a,14))
def certo_(c,x,y,e,ok=True):
    c.save();c.translate(x,y);c.scale(e,e);c.drawCircle(0,0,92,tin(ESC));c.drawCircle(0,0,80,tin((40,176,96) if ok else VERM));pp=skia.Path();(pp.moveTo(-38,2),pp.lineTo(-10,32),pp.lineTo(42,-32)) if ok else (pp.moveTo(-32,-32),pp.lineTo(32,32),pp.moveTo(32,-32),pp.lineTo(-32,32));c.drawPath(pp,tin(BRA,1,22));c.restore()
def pula(t,t0,h,d=.36):# pulinho do bicho : sobe e volta
    k=(t-t0)/d;return h*math.sin(math.pi*k) if 0<k<1 else 0
