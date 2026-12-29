"""Caso 6: a faxineira do átomo (tempos da narração em voz.wav; t = tempo dentro da cena; d = duração)."""
from aux7 import *
from aux6 import _f
def L(s,x,y,tam,q,cor=AMAR,rot=-2):return lambda T,t,g,m,d:letreiro(T.c,s,x,y,tam,cor,t=t-q,rot=rot)
def junta(*fs):return lambda *a:[f(*a) for f in fs]
# ---- título e mapa
def _tit(T,t,g,d):
    palco(T,g,'azul');c=T.c;cano(c,-40,W+40,985,66,g,dentro=lambda c:corre(c,'r_corre',mix(-300,2300,r(t,.55,4.2)),1044,120,g));titulo(T,t,6,'A FAXINEIRA DO ÁTOMO',tam=170)
def _map(T,t,g,d):
    on=mapa(T,t,(-60,-10),(-90,41),420,mix(900,1500,suave(r(t,2.5,3.7))),{'United States of America':1},ini=.0,dur=1.0);x,y,z=on(-88.26,41.83);c=T.c
    if t<2.55:letreiro(c,'ESTADOS UNIDOS',560,960,150,BRA,t=t-.42,rot=-3)
    folhinha(c,'1971',1500,430,1.25,t-.80,sub='ANO',rot=4)
    if t>2.55:ponto(c,x,y,t);placa(c,'PERTO DE CHICAGO',570,900,130,t-2.75,rot=-3,sem=5,alvo=(x-18,y+14))
ANEL=(.462,.367,.414,.177)
def _anel(T,m,k,a=1.,cor=(120,240,255),larg_=16,u0=0.):
    """arco aceso por cima do anel da obra"""
    if k<=0 or a<=0:return
    cx,cy=m(ANEL[0],ANEL[1]);rx=abs(m(ANEL[0]+ANEL[2],ANEL[1])[0]-cx);ry=abs(m(ANEL[0],ANEL[1]+ANEL[3])[1]-cy);q=skia.Rect.MakeLTRB(cx-rx,cy-ry,cx+rx,cy+ry);p=skia.Path();p.addArc(q,-90+u0,359.9*min(1,k));c=T.c;c.save();b=tin(cor,.75*a,larg_*2.4);b.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,16));b.setBlendMode(skia.BlendMode.kScreen);c.drawPath(p,b);c.drawPath(p,tin((240,255,255),a,larg_*.5));c.restore()
def _obra(T,t,g,m,d):_anel(T,m,suave(r(t,1.1,2.5)));letreiro(T.c,'MÁQUINA GIGANTE',W/2,975,190,t=t-1.42,rot=-2)
def _colide(T,t,g,d):# para jogar partícula contra partícula
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,500),1200,[skia.Color(44,26,104),skia.Color(8,4,26)])));tb=1.72;cx,cy,rx,ry=W/2,520,720,290;q=skia.Rect.MakeLTRB(cx-rx,cy-ry,cx+rx,cy+ry)
    for w_,co,a in((78,ESC,1),(62,(66,72,124),1),(44,(24,22,60),1)):c.drawOval(q,tin(co,a,w_))
    for i in range(24):a_=i*math.pi/12;x,y=cx+math.cos(a_)*rx,cy+math.sin(a_)*ry;c.save();c.translate(x,y);c.rotate(math.degrees(math.atan2(math.cos(a_)*ry,-math.sin(a_)*rx)));c.drawRoundRect(skia.Rect.MakeLTRB(-22,-46,22,46),7,7,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-15,-39,15,39),4,4,tin((255,150,50) if i%2 else (70,150,230)));c.restore()
    if t<tb:
        u=(t/tb)**1.5*2.5*2*math.pi
        for s,co in((1,(255,90,80)),(-1,(110,230,255))):
            for j in range(12):a_=math.pi/2+s*(u-j*.055)+(0 if s>0 else 0)+math.pi*0;a_=math.pi/2+math.pi+s*(math.pi+u-j*.055)-0;x,y=cx+math.cos(a_)*rx,cy+math.sin(a_)*ry;halo(c,x,y,64*(1-j/13),co,.8*(1-j/12)) if j else (halo(c,x,y,110,co,1),c.drawCircle(x,y,23,tin(ESC)),c.drawCircle(x,y,17,tin(co)),c.drawCircle(x-5,y-5,6,tin(BRA)))
    else:
        b=t-tb;x,y=cx+math.cos(math.pi/2+math.pi+2.5*2*math.pi+math.pi)*rx,cy+math.sin(math.pi/2+math.pi+2.5*2*math.pi+math.pi)*ry;halo(c,x,y,620*math.exp(-b*2.2)+120,(255,230,150),1);rg=np.random.default_rng(5)
        for i in range(34):a_=rg.uniform(0,6.28);v=rg.uniform(260,900)*(1-math.exp(-b*3.4));c.drawLine(x+math.cos(a_)*v*.45,y+math.sin(a_)*v*.45,x+math.cos(a_)*v,y+math.sin(a_)*v,tin(((255,120,90),(120,235,255),(255,220,90))[i%3],max(0,1-b*.9),7))
        estouro(c,x,y,120*volta(r(b,0,.2),2.),AMAR,12,3,b*40);flash(T.a,.55*math.exp(-b*14))
    letreiro(c,'PARTÍCULA × PARTÍCULA',W/2,1010,150,BRA,t=t-.70,rot=-2)
def _km(T,t,g,m,d):k=suave(r(t,.15,1.4));letreiro(T.c,f'{int(round(6*k))} KM DE CANO',W/2,970,200,t=9 if t>.12 else -1,rot=-2)
def _suj(T,t,g,m,d):
    c=T.c;letreiro(c,'SUJEIRA!',W/2,960,220,t=t-1.70,rot=-3)
def _nada(T,t,g,m,d):
    motas(T.c,g,30,(200,240,255),a=.5);u=t-1.0;letreiro(T.c,'NÃO PODE TER NADA',W/2,960,180,BRA,t=t-.75,rot=-2)
def lupa(c,x,y,R,rot=0):
    c.save();c.translate(x,y);c.rotate(rot);c.drawLine(R*.8,R*.8,R*1.75,R*1.75,tin(ESC,1,R*.36));c.drawLine(R*.86,R*.86,R*1.72,R*1.72,tin((150,84,50),1,R*.24));c.drawCircle(0,0,R,tin(ESC,1,R*.24));c.drawCircle(0,0,R,tin((236,240,250),1,R*.13));c.drawArc(skia.Rect.MakeLTRB(-R*.8,-R*.8,R*.8,R*.8),200,55,False,tin(BRA,.7,R*.06));c.restore()
def _farelo(T,t,g,d):# nem um farelo
    c=T.c;k=sai(r(t,0,.4));x,y=W/2-40,470
    c.save();p=skia.Path();p.addCircle(x,y,330);c.clipPath(p,True);c.drawCircle(x,y,330,skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(x,y),330,[skia.Color(196,208,236),skia.Color(110,122,170)])));e=mix(.2,1,volta(k,1.4));c.save();c.translate(x,y+30);c.scale(e,e);c.rotate(6*math.sin(g*2));c.drawOval(skia.Rect.MakeLTRB(-150,96,170,140),macio(ESC,.4,10));q=skia.Path();q.addPoly([P2(*v) for v in((-150,20),(-120,-70),(-40,-110),(30,-84),(110,-100),(156,-20),(130,70),(40,112),(-70,100))],True);c.drawPath(q,tin(ESC,1,22));c.drawPath(q,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(-150,-110),P2(150,110)],[skia.Color(250,196,110),skia.Color(178,104,46)])))
    for a_,b_,r_ in((-70,-30,17),(20,-40,12),(80,10,19),(-10,40,15),(-90,40,10),(50,70,10)):c.drawCircle(a_,b_,r_,tin((126,66,28),.75));c.drawCircle(a_-3,b_-4,r_*.5,tin((226,150,80),.6))
    c.restore();c.restore();lupa(c,x,y,340);u=t-.78
    if u>0:e=elast(u,3,8);c.save();c.translate(x,y);c.scale(e,e);[(c.drawCircle(0,0,250,tin(co,1,w_)),c.drawLine(-176,-176,176,176,tin(co,1,w_))) for co,w_ in((ESC,64),(VERM,42))];c.restore()
    letreiro(c,'NEM UM FARELO',W/2-40,1015,170,t=t-.12,rot=-2);bate(T,t,.80,12)
def _atomo(c,x,y,e,g,a=1.):
    c.save();c.translate(x,y);c.scale(e,e)
    for i in range(3):
        c.save();c.rotate(i*60+g*12);q=skia.Rect.MakeLTRB(-170,-62,170,62);c.drawOval(q,tin(ESC,a,16));c.drawOval(q,tin((130,240,255),a,8));w=g*4+i*2;c.drawCircle(math.cos(w)*170,math.sin(w)*62,20,tin(ESC,a));c.drawCircle(math.cos(w)*170,math.sin(w)*62,13,tin(AMAR,a));c.restore()
    c.drawCircle(0,0,44,tin(ESC,a));c.drawCircle(0,0,34,tin(VERM,a));c.drawCircle(-10,-10,10,tin(BRA,.8*a));c.restore()
def _entende(T,t,g,m,d):
    k=elast(t-1.55,2.6,7) if t>1.55 else 0;x,y=m(.40,.17);k and _atomo(T.c,x,y,.62*k,g);letreiro(T.c,'DE ÁTOMO: TUDO',W/2,985,170,t=t-1.75,rot=-2)
def _vass(T,t,g,m,d):
    x,y=m(*VASS);laco(T.c,x,y,270,400,t-1.05);letreiro(T.c,'DE CANO: NADA',760,985,170,t=t-1.35,rot=-2)
VASS=(.80,.52)
def _ideia(T,t,g,m,d):letreiro(T.c,'DA TERRA DELE...',W/2,980,160,BRA,t=t-2.0,rot=-2)
def _toca(T,t,g,m,d):placa(T.c,'INGLATERRA',380,140,120,t-.15,rot=-2,sem=5);letreiro(T.c,'CAÇADOR DE TOCA',1120,1015,150,t=t-1.95,rot=-2)
def _qual(T,t,g,m,d):
    for i,(q,s) in enumerate(((.85,'COMPRIDO'),(1.65,'CURIOSO'))):letreiro(T.c,s,(520,1380)[i],(950,950)[i],180,t=t-q,rot=(-3,2)[i])
def _furao(T,t,g,m,d):letreiro(T.c,'1 FURÃO',480,985,200,t=t-1.95,rot=-2)
def _femea(T,t,g,m,d):letreiro(T.c,'FÊMEA',360,985,190,t=t-.28,rot=-3)
def _preco(T,t,g,d):
    c=T.c;raios(c,640,560,12,AMAR,.10,g*.2);bicho(c,'r_furao',640,1020,860*volta(r(t,0,.26),1.4)+6*math.sin(g*3),0);u=t-.20;k=volta(r(u,0,.34),1.3) if u>0 else 0;c.save();c.translate(1000,250);c.drawLine(-190,250,140,130,tin(ESC,k,11));c.drawLine(-190,250,140,130,tin((250,240,214),k,5));c.translate(420,220);c.rotate(4+10*math.exp(-max(0,u)*2.5)*math.cos(u*8));c.scale(k,k);q=skia.Path();q.addPoly([P2(-330,0),P2(-210,-170),P2(330,-170),P2(330,170),P2(-210,170)],True);c.save();c.translate(10,20);c.drawPath(q,macio(ESC,.5,16));c.restore();c.drawPath(q,tin(ESC,1,26));c.drawPath(q,tin(AMAR));c.drawCircle(-236,0,30,tin(ESC));c.drawCircle(-236,0,19,tin((250,240,214)));texto(c,'US$ 35',58,68,210,ESC,'Bangers');c.restore()
def _nome(T,t,g,d):
    c=T.c;k=volta(r(t,0,.30),1.2);z=1+.10*suave(r(t,.2,d));c.save();c.translate(W/2,520);c.scale(z,z);c.translate(-W/2,-520);cartao(c,'felicia',620,mix(-700,520,k),640,836,-3+.8*math.sin(g*1.3),cx=.5,cy=.5,z=1.02);c.restore();credito(c,FC['felicia'],t);letreiro(c,'FELICIA',1400,600,300,t=t-1.42,rot=-4);t>2.2 and texto(c,'A FELICIA DE VERDADE',1400,740,72,BRA,'Bangers',a=r(t,2.2,2.5))
# ---- como funciona
def _equip(T,t,g,d):# ela usava uma coleira, com um cordão amarrado
    c=T.c;fundo_rx(c,g);x,y=W/2+80,850;sz=520;cy=corre(c,'r_corre',x,y,sz,g*.35,amp=.03,rx=1.);cx,py=x+COL[0]*sz,cy-COL[1]*sz
    k=sai(r(t,1.30,1.9));k>0 and cordao(c,mix(cx,-60,k),cx,py,g,rx=True,larg_=12)
    laco(c,cx,py,86,110,t-.55);placa(c,'COLEIRA',1500,170,130,t-.65,rot=2,sem=4,alvo=(cx+40,py-86));placa(c,'CORDÃO',300,1000,130,t-1.55,rot=-2,sem=5,alvo=(300,py+16))
def _equipr(T,t,g,m,d):# de verdade: o furão de guia
    c=T.c;x,y=m(.325,.40);laco(c,x,y,190,215,t-.55);placa(c,'COLEIRA',1420,170,130,t-.65,rot=2,sem=4,alvo=(x+150,y-130));placa(c,'CORDÃO',420,985,130,t-1.55,rot=-2,sem=5,alvo=m(.385,.88))
COL=(.55,.52)
def _corrida(T,t,g,d):# entrava por uma ponta e saía pela outra, uns cem metros depois
    c=T.c;fundo_rx(c,g);k=suave(r(t,.05,4.1));X=mix(-160,W+260,r(t,.15,1.9)) if 0 else mix(180,1390,suave(r(t,.1,3.0)));an=1500*suave(r(t,.4,3.4));q=[0]
    def dentro(c):q[0]=corre(c,'r_corre',X,650,300,g,rx=1.);cordao(c,-60,X+COL[0]*300,q[0]-COL[1]*300,g,rx=True,larg_=10)
    cano(c,-40,W+40,520,190,g,rx=True,dentro=dentro,anda=an);m=int(round(100*suave(r(t,.4,3.45))))
    for i in range(0,101,10):xx=960+(i/100*4200-an*2.8);-60<xx<W+60 and (c.drawLine(xx,770,xx,800,tin((222,248,255),1,6)),texto(c,f'{i} m',xx,850,54,(190,236,255),'Bangers'))
    letreiro(c,'ENTRA...',430,200,170,BRA,t=t-.20,rot=-3) if t<1.5 else letreiro(c,'...E SAI!',1480,200,170,BRA,t=t-1.55,rot=2);letreiro(c,f'{m} METROS',W/2,1020,200,t=9 if t>.3 else -1,rot=0)
def _panob(c,x,y,e,g):
    p=skia.Path();p.moveTo(-90,-70);p.cubicTo(-30,-110+8*math.sin(g*8),40,-90,92,-60);p.cubicTo(116,0,100+8*math.sin(g*7),50,86,84);p.cubicTo(30,70,-20,112,-88,86);p.cubicTo(-110,40,-104,-20,-90,-70);p.close();c.save();c.translate(x,y);c.scale(e,e);c.drawPath(p,tin(ESC,1,22));c.drawPath(p,tin((252,252,255)))
    for a in(-46,4,48):q=skia.Path();q.moveTo(a,-66);q.quadTo(a-16,0,a+8,66);c.drawPath(q,tin((170,176,204),1,7))
    c.restore()
def _puxa(T,t,g,d):# e puxavam de volta
    c=T.c;grad(c,(120,214,214),(26,110,140));reticula(c,0,0,W,380,(190,246,240),.4,26);X=mix(W+260,-420,suave(r(t,.0,1.9)))
    def dn(c):
        sujeira(c,-40,W+40,684,60,lambda xx:1. if xx<X-60 else 0.);cordao(c,-60,X,540,g,larg_=12,onda=4);_panob(c,X+40,540,1.75,g);[c.drawCircle(X+190+j*46,560+60*math.sin(j*2+g*5),30-j*3,tin(BRA,.55-j*.06)) for j in range(6)]
    cano(c,-40,W+40,540,170,g,dentro=dn);letreiro(c,'PUXA DE VOLTA',W/2,960,190,t=t-.25,rot=-2)
def _brilho(c,x,y,e,k):
    if k<=0:return
    p=skia.Path()
    for i in range(8):a=i*math.pi/4;q=e*(1 if i%2==0 else .22)*k;(p.moveTo if i==0 else p.lineTo)(x+math.cos(a)*q,y+math.sin(a)*q)
    p.close();c.drawPath(p,tin(ESC,1,12));c.drawPath(p,tin(BRA))
def _limpo(T,t,g,d):
    c=T.c;grad(c,(120,214,214),(26,110,140));reticula(c,0,0,W,380,(190,246,240),.4,26);cano(c,-40,W+40,540,170,g)
    for i,(x,y) in enumerate(((330,500),(820,600),(1240,470),(1640,590))):_brilho(c,x,y,86,max(0,math.sin(min(math.pi,max(0,(t-.1-i*.13)*4.2)))) or .45*(t>.9))
    letreiro(c,'CANO LIMPO',W/2,960,220,t=t-.10,rot=-2)
def _carne(T,t,g,m,d):letreiro(T.c,'SALÁRIO: CARNE',W/2,985,190,t=t-1.30,rot=-2)
def _frd(T,t,g,d):
    c=T.c;z=1+.09*suave(r(t,.2,d));c.save();c.translate(W/2,600);c.scale(z,z);c.translate(-W/2,-600);c.drawOval(skia.Rect.MakeLTRB(500,880,1440,950),macio((8,2,20),.5,18));bicho(c,'r_fralda',W/2,920,660*volta(r(t,0,.28),1.4),0,rot=1.2*math.sin(g*3));c.restore();letreiro(c,'E A FRALDA?',W/2,1040,190,t=t-.72,rot=-2)
def _mais(T,t,g,m,d):motas(T.c,g,24,(200,240,255),a=.5);letreiro(T.c,'MAIS LIMPO',W/2,985,200,t=t-1.05,rot=-2)
def _menos(T,t,g,d):
    c=T.c;k=.12*suave(r(t,.3,2));z=1.9+k;c.save();c.translate(W/2,540);c.scale(z,z);c.translate(-FACE[0],-FACE[1]);bicho(c,'r_fralda',W/2,920,660,0);c.restore();letreiro(c,'NÃO MENOS.',W/2,1000,200,BRA,t=t-.12,rot=-2)
FACE=(900,392)
# ---- fama
def _fama(T,t,g,d):
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,500),1200,[skia.Color(120,30,70),skia.Color(26,8,34)])));q=skia.Path();q.addPoly([P2(760,560),P2(1160,560),P2(1660,H+20),P2(260,H+20)],True);c.drawPath(q,tin(ESC,1,16));c.drawPath(q,tin((210,30,56)))
    for s in(-1,1):p=skia.Path();p.addPoly([P2(W/2+s*900-60,-40),P2(W/2+s*900+60,-40),P2(W/2+260,980),P2(W/2-260,980)],True);c.drawPath(p,macio((255,240,180),.30,20))
    bicho(c,'r_furao',W/2,1010,690*volta(r(t,0,.3),1.3)+7*math.sin(g*3),0)
    for i,(x,y,q0) in enumerate(((230,330,.25),(1690,300,.5),(330,720,.8),(1600,740,1.0),(1500,200,1.3),(420,180,1.5))):
        u=t-q0
        if 0<u<.35:halo(c,x,y,420,(255,255,255),1-u/.35);_brilho(c,x,y,130,1-u/.35)
    letreiro(c,'FAMOSA!',W/2,215,230,t=t-.42,rot=-3)
def _midia(T,t,g,d):# saiu em jornal, em revista, na televisão
    c=T.c;raios(c,W/2,560,14,AMAR,.08,g*.2);k=lambda q:volta(r(t,q,q+.32),1.2)
    if t>.10:jornal(c,400,mix(1900,570,k(.10)),.80,-6+1.2*math.sin(g*1.5),'felicia')
    if t>1.42:revista(c,1010,mix(1900,560,k(1.42)),.80,3+1.2*math.sin(g*1.5+1),'felicia')
    if t>2.18:televisor(c,1530,mix(1900,620,k(2.18)),.64,'felicia',g,1.2+.06*math.sin(g))
    credito(c,FC['felicia'],t)
def _dia(T,t,g,d):
    c=T.c;folhinha(c,'',1330,500,1.75,t-.80,sub='AGENDA',rot=5);u=elast(t-1.05,3,8) if t>1.05 else 0;c.save();c.translate(1326,590);c.rotate(5);c.scale(max(.001,u),max(.001,u));texto(c,'HOJE!',0,60,190,VERM,'Bangers');c.restore();letreiro(c,'O GRANDE DIA',1230,1030,180,t=t-1.15,rot=-2)
def _princ(T,t,g,m,d):_anel(T,m,suave(r(t,.0,.9)),cor=(255,214,80),larg_=22);p=.5+.5*math.sin(g*6);letreiro(T.c,'O ANEL PRINCIPAL',W/2,975,190,t=t-.42,rot=-2)
def _barra(T,t,g,d):# seis quilômetros de túnel : a mesma régua para os dois
    c=T.c;fundo_rx(c,g);k=suave(r(t,.55,1.5));letreiro(c,'100 m',210,270,130,BRA,t=t-.05,rot=0,al='e');c.drawRoundRect(skia.Rect.MakeLTRB(200,310,230,400),6,6,tin(ESC,1,16));c.drawRoundRect(skia.Rect.MakeLTRB(200,310,228,400),6,6,tin((120,235,255)));x1=mix(200,1720,k)
    c.drawRoundRect(skia.Rect.MakeLTRB(200,680,x1,820),8,8,tin(ESC,1,20));c.drawRoundRect(skia.Rect.MakeLTRB(200,680,x1,820),8,8,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(200,0),P2(1720,0)],[skia.Color(255,206,20),skia.Color(255,80,60)])))
    for i in range(1,60):xx=200+i*(1520/60);xx<x1 and c.drawLine(xx,680,xx,820,tin(ESC,.35,3))
    letreiro(c,'6 KM',210,640,210,t=t-.45,rot=0,al='e');t>1.35 and texto(c,'60 VEZES MAIOR',1720,920,100,BRA,'Bangers','d',a=r(t,1.35,1.5))
def _fog(T,t,g,m,d):fumo(T.c,*m(.5,.72),t+3,n=10,sem=4,R=150,cor=(170,214,226),a=.22,sobe=90,abre=700,larg_=300)
def _carreira(T,t,g,m,d):letreiro(T.c,'O MAIOR TRABALHO DA CARREIRA',W/2,1000,140,t=t-.75,rot=-1)
def _implora(T,t,g,m,d):letreiro(T.c,'NEM POR CARNE',W/2,985,200,t=t-.72,rot=-2)
def _menores(T,t,g,d):# ela só aceitou os canos menores
    c=T.c;raios(c,W/2,500,12,BRA,.05,g*.2)
    for x,R,ok,q in((560,330,0,.05),(1420,150,1,.55)):
        u=t-q
        if u<=0:continue
        k=elast(u,2.6,7);c.save();c.translate(x,480);c.scale(k,k);c.drawCircle(12,24,R*1.02,macio(ESC,.5,18));c.drawCircle(0,0,R,tin(ESC));c.drawCircle(0,0,R-12,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(-R*.6,-R),P2(R*.6,R)],[skia.Color(232,238,250),skia.Color(110,118,160)])));c.drawCircle(0,0,R*.74,tin(ESC));c.drawCircle(0,0,R*.74-9,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(0,0),R*.7,[skia.Color(6,4,18),skia.Color(44,46,84)])));[c.drawCircle(math.cos(i*math.pi/5)*R*.85,math.sin(i*math.pi/5)*R*.85,R*.04+3,tin(ESC)) for i in range(10)];c.restore()
        v=t-(1.05 if ok else .75)
        if v>0:
            e=elast(v,3,8);c.save();c.translate(x+R*.62,480+R*.70);c.scale(e,e);c.drawCircle(0,0,92,tin(ESC));c.drawCircle(0,0,80,tin((40,176,96) if ok else VERM));pp=skia.Path();(pp.moveTo(-38,2),pp.lineTo(-10,32),pp.lineTo(42,-32)) if ok else (pp.moveTo(-32,-32),pp.lineTo(32,32),pp.moveTo(32,-32),pp.lineTo(-32,32));c.drawPath(pp,tin(BRA,1,22));c.restore()
    t>1.05 and bicho(c,'r_furao',1420,960+(1-volta(r(t,1.05,1.35),1.3))*400,330,0);letreiro(c,'SÓ OS MENORES',W/2,1050,170,t=t-.45,rot=-2) if 0 else letreiro(c,'SÓ OS MENORES',620,990,180,t=t-.70,rot=-2)
def _doze(T,t,g,d):
    c=T.c;grad(c,(255,190,96),(214,96,60));reticula(c,0,0,W,420,(255,226,150),.5,26);X=(t*2300)%2700-380;cano(c,-40,W+40,560,170,g,dentro=lambda c:corre(c,'r_corre',X,722,300,g,freq=3.6),anda=t*300);n=int(round(12*r(t,.15,1.15)));letreiro(c,f'{n} CORRIDA'+('S' if n!=1 else ''),W/2,1000,210,t=9 if t>.12 else -1,rot=0)
def _apos(T,t,g,m,d):selo_(T.c,'APOSENTADA',470,880,t-.75,cor=(30,150,84),rot=-6,tam=190)
def _maq(T,t,g,m,d):letreiro(T.c,'UMA MÁQUINA',W/2,985,200,t=t-1.75,rot=-2)
def _furm(T,t,g,m,d):
    x,y=m(*ROBO);halo(T.c,x,y,420+30*math.sin(g*8),(255,170,60),.35);letreiro(T.c,'FURÃO MAGNÉTICO',W/2,975,200,t=t-.12,rot=-2);bate(T,t,.2,10)
ROBO=(.5,.46)
def _perdeu(T,t,g,d):
    c=T.c;folhinha(c,'1971',520,520,1.75,t-1.22,sub='ANO',rot=-5);raios(c,1350,560,12,AMAR,.08,g*.2);h=math.sin(math.pi*r(t,2.75,3.05));bicho(c,'r_furao',mix(960,1350,suave(r(t,.95,1.35))),1010+(1-volta(r(t,.05,.35),1.3))*900-60*h,800+6*math.sin(g*3)+34*h,0)
def _sub(T,t,g,m,d):selo_(T.c,'SUBSTITUÍDA',W/2-420,200,t-1.02,rot=-5,tam=170)
def _cracha(T,t,g,d):# e o robô ainda ficou com o nome dela : a foto do crachá vira o robô
    c=T.c;k=sai(r(t,0,.38));rt=8*math.exp(-t*2.)*math.cos(t*6)-1.5;tv=1.05
    def ret(c,q):
        v=suave(r(t,tv,tv+.30));c.save();c.translate(q.centerX(),0);w=abs(math.cos(v*math.pi));c.scale(max(.02,w),1);c.translate(-q.centerX(),0);fotinha('r_furao',430)(c,q) if v<.5 else foto_em('q_robo',*ROBOZ)(c,q);c.restore()
    cracha(c,W/2,mix(-500,585,k),6,'FELICIA',[('CARGO','LIMPEZA DE CANO',t-1.75),('SALÁRIO','CARNE',t-2.45),('PATRÃO','FÍSICOS',t-3.15)],ret,rt,1.08,g)
def _pisca(T,t,g,m,d):# uma piscada bem lenta, de quem não está nem um pouco impressionado
    c=T.c;k=min(suave(r(t,.62,.86)),1-suave(r(t,1.12,1.42)))
    if k<=.02:return
    x0,y0=m(0,0);e=(m(1,0)[0]-x0)/1024
    for ux,uy,s,co in((408,224,1,(30,22,22)),(609,223,-1,(66,40,26))):
        x,y=m(ux/1024,uy/576);c.save();c.translate(x,y);c.rotate(s*13);q=skia.Path();q.addOval(skia.Rect.MakeLTRB(-27*e,-18*e,27*e,18*e));c.clipPath(q,True);c.drawRect(skia.Rect.MakeLTRB(-40*e,-30*e,40*e,(-18+31*k)*e),tin(co));l=skia.Path();yy=(-18+31*k)*e;l.moveTo(-28*e,yy-10*e);l.quadTo(0,yy+6*e,28*e,yy-10*e);c.drawPath(l,tin((8,4,4),1,4.5*e));c.restore()
ROBOZ=(.45,.46,1.35)
def _saida(T,t,g,m,d):fecha_preto(T,t,d-.75,d-.10);abre_preto(T,t,.4)
P_=lambda **k:dict(NEUTRO,**k)
_T=[(42.50,pal('titulo6',_tit,None,.3)),(45.62,_f('mapa',_map)),(49.78,fto('obra','q_obra',(.5,.5,1.03,1.14,.47,.42),_obra)),(52.48,pal('colide',_colide,None,.3)),(55.06,fto('kms','q_cano',(.6,.5,1.30,1.05,.5,.5),_km)),
(57.48,fto('sujo','q_limalha',(.5,.5,1.04,1.30,.45,.55),_suj)),(60.74,fto('nada','q_vacuo',(.5,.5,1.05,1.5,.55,.45),_nada)),(63.18,pal('farelo',_farelo,'azul')),
(65.02,fto('atomo','q_cient',(.40,.40,1.25,1.05,.45,.45),_entende)),(68.24,fto('vassoura','q_vass',(.55,.5,1.04,1.18,.62,.45),_vass)),(71.42,fto('ideia','q_coelho',(.5,.5,1.04,1.24,.48,.45),_ideia)),
(74.66,fto('toca','q_tocab',(.5,.44,1.04,1.24,.52,.45),_toca)),(78.14,vid('real1','furaoreal',.4,(1.05,1.30,.5,.45),_qual)),(80.66,fto('escuro','q_furtubo',(.42,.55,1.04,1.22,.42,.55),L('LOUCO POR TÚNEL',W/2,985,180,.12))),
(82.68,fto('caixa','q_furcil',(.5,.5,1.04,1.22,.55,.5),_furao)),(85.46,fto('femea','q_furcara',(.5,.5,1.04,1.16,.48,.45),_femea)),(87.00,pal('preco',_preco,'verm')),(89.02,pal('nome',_nome,'roxo')),
(93.30,func('como6',[(0,P_(te='punho',td='punho',mex=-90,mey=90,mdx=100,mdy=90)),(.22,dict(APONTA,pisca=1,crot=6))],[(.22,'y',-300)],x=520,e=1.08,esq='azul',linhas=[('COMO FUNCIONA',1370,600,165,.18)],sem=73,dur=1.6)),
(94.72,fto('equip','q_furcol',(.36,.5,1.03,1.12,.42,.5),_equipr)),(97.40,_f('corrida',_corrida)),(101.98,fto('pano','q_pano',(.5,.4,1.04,1.24,.55,.45),L('UM PANO NO CORDÃO',W/2,985,170,.75))),(104.24,pal('puxa',_puxa,None)),(105.94,pal('limpo',_limpo,None)),
(107.40,fto('carne','q_carne',(.5,.5,1.05,1.24,.5,.46),_carne)),(110.60,pal('fralda6',_frd,'verm')),(112.90,fto('mais','q_acel',(.5,.5,1.24,1.05),_mais)),(115.34,pal('menos',_menos,'verm')),
(117.55,pal('fama',_fama,None)),(119.48,pal('midia',_midia,'roxo')),
(123.42,func('dia',[(0,P_(te='punho',td='punho')),(.25,P_(te='aberta',td='punho',mex=20,mey=70,mer=30,crot=5,vira=.3,abe=1.1,abd=1.1)),(1.0,P_(te='punho',td='aponta',mdx=150,mdy=-40,mdr=70,mex=-90,mey=90,vira=.5,ox=.7,luz=1,lampy=-30))],[(.9,'y',-260)],x=540,y=1010,e=1.0,esq='azul',sem=74,dur=3.2,frente=_dia)),
(126.30,fto('princ','q_obra',(.46,.40,1.30,1.05,.47,.42),_princ)),(128.24,_f('barra',_barra)),(130.18,fto('carreira','q_tunel',(.5,.5,1.02,1.30,.85,.5),_carreira)),(133.42,fto('olhou','q_fur672',(.5,.6,1.06,1.5,.38,.62),None)),
(136.12,fto('recusa','q_furfora',(.5,.45,1.32,1.10,.5,.5),None)),(138.62,fto('silencio','q_tunel',(.9,.5,1.5,1.4,.9,.5),None)),(140.46,fto('implora','q_furgrama',(.45,.6,1.04,1.10,.45,.66),_implora)),(143.42,pal('menores',_menores,'azul')),
(145.48,pal('doze',_doze,None)),(147.02,fto('rede','q_furrede',(.5,.5,1.06,1.22,.45,.52),_apos)),(149.24,fto('maquina','q_robo',(.5,.5,1.02,1.16,.5,.48),_maq)),
(152.62,func('batizou',[(0,P_(te='punho',td='punho')),(.3,dict(PENSA)),(1.1,P_(te='aberta',td='aberta',mex=-130,mey=-30,mer=-40,mdx=130,mdy=-30,mdr=40,abe=1.2,abd=1.2,se=-12,sd=-12,luz=1,lampy=-30))],[(1.05,'y',-260)],x=560,e=1.08,esq='roxo',linhas=[('QUAL O NOME?',1330,620,180,.65)],sem=75,dur=2.6)),
(155.02,fto('magnetico','q_robo',(.45,.45,1.60,1.40,.52,.45),_furm)),(158.24,pal('perdeu',_perdeu,'verm')),(161.90,fto('adeus','q_fursono',(.4,.5,1.04,1.18,.38,.55),_sub)),(164.82,pal('cracha6',_cracha,'azul')),(169.95,fto('saida','q_fermi',(.5,.5,1.0,1.30,.5,.45),_saida)),(172.42,None)]
CENAS=fecha(_T)
