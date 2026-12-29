"""Caso 4: os oito mexilhões que vigiam a água de Varsóvia (tempos da narração; t = tempo dentro da cena)."""
from aux7 import *
from aux6 import _f
_k=dict
from g7 import _mesinha
FEC=lambda g,i:float((g+i*.37)%2.3<.10)
def _aq(c,g,turva=0.):# fundo de tanque
    a=[mix(p,q,turva) for p,q in zip((54,184,200),(150,140,70))];b=[mix(p,q,turva) for p,q in zip((14,74,122),(70,58,34))];c.drawPaint(G_((0,0),(0,H),tuple(map(int,a)),tuple(map(int,b))))
    for i in range(7):x=W*(i+.5)/7+60*math.sin(g*.7+i);p=skia.Path();p.addPoly([P2(x-40,-20),P2(x+50,-20),P2(x+190,H),P2(x-20,H)],True);c.drawPath(p,macio((230,255,250),.10*(1-.6*turva),22))
def bolhas_(c,g,n=26,sem=3,a=.5,cor=(224,250,255)):
    rg=np.random.default_rng(sem)
    for i in range(n):v=rg.uniform(60,150);x=float(rg.uniform(0,W))+14*math.sin(g*2+i);y=H+40-((g*v+rg.uniform(0,H))%(H+80));rr=float(rg.uniform(5,16));c.drawCircle(x,y,rr,tin(cor,a,4));c.drawCircle(x-rr*.3,y-rr*.3,rr*.22,tin(cor,a))
def oito(c,g,ab=lambda i:.6,e=.86,y0=520,dy=390,dx=430,x0=315,led=None,ent=lambda i:9.,vis=range(8)):
    """os oito nas mesinhas; ab(i) = quanto a concha está aberta; led(i) = cor da luz"""
    for i in vis:
        u=ent(i)
        if u<=0:continue
        x=x0+(i%4)*dx;y=y0+(i//4)*dy;k=elast(u,3,9);a=ab(i);sombra(c,x,y+134,170,20,.45);_mesinha(c,x,y,.95);mexilhao(c,x-34,y-14,e*k,a,g+i,0,pisca=1. if a<.08 else FEC(g,i));co=led(i) if led else ((90,240,130) if a>.2 else VERM);halo(c,x+128,y-40,70,co,.6);c.drawCircle(x+128,y-40,21,tin(ESC));c.drawCircle(x+128,y-40,14,tin(co))
def _tit(T,t,g,d):
    c=T.c;_aq(c,g);bolhas_(c,g);[mexilhao(c,x,640,1.05*volta(r(t,.2+i*.12,.5+i*.12),1.4),.5+.45*math.sin(g*4+i*2),g+i) for i,x in enumerate((270,1650))];titulo(T,t,4,'OS FISCAIS DE BOCA ABERTA',tam=150)
def _map(T,t,g,d):
    on=mapa(T,t,(0,30),(21.0,52.0),420,mix(1100,1900,suave(r(t,.6,1.8))),{'Poland':1},ini=.0,dur=.9);x,y,z=on(21.01,52.23);c=T.c;t>.7 and ponto(c,x,y,t);placa(c,'VARSÓVIA',560,860,160,t-.35,rot=-3,sem=5,alvo=(x-18,y+14) if t>.75 else None,sub='capital da Polônia')
TOR=(.5,.45)
def _kaska(T,t,g,m,d):placa(T.c,'KASKA GORDA',W/2,930,170,t-.75,rot=-2,sem=5)
def _bombeia(T,t,g,d):# corte: a água entra embaixo do leito, sobe pela torre e vai para a torneira
    c=T.c;fundo_rx(c,g);c.drawRect(skia.Rect.MakeLTRB(-10,470,980,H+10),tin((14,60,120),.6));p=skia.Path();p.moveTo(-10,470);[p.lineTo(x,470+9*math.sin(x/90+g*2.4)) for x in range(0,990,30)];c.drawPath(p,tin(RXC,1,7))
    for i in range(70):x=(i*173)%940;yy=880+(i*61)%190;c.drawCircle(x,yy,9,tin((150,210,250),.35))
    c.drawLine(-10,868,970,868,tin(RXC,.8,6));mu=skia.Rect.MakeLTRB(966,420,1012,H+20);c.drawRect(mu,tin((40,92,150)));c.drawRect(mu,tin((222,248,255),1,6));c.drawRect(skia.Rect.MakeLTRB(1012,1010,W+10,H+10),tin((20,50,100)));c.drawLine(1012,1010,W+10,1010,tin((222,248,255),1,6));ho=skia.Path();ho.moveTo(1130,1010);ho.lineTo(1130,440);ho.lineTo(1080,440);ho.lineTo(1480,190);ho.lineTo(1890,440);ho.lineTo(1840,440);ho.lineTo(1840,1010);c.drawPath(ho,tin((26,74,136),.45));c.drawPath(ho,tin(RXC,.8,6))
    t_=skia.Path();t_.addRect(skia.Rect.MakeLTRB(420,230,760,900));te=skia.Path();te.addPoly([P2(380,230),P2(590,90),P2(800,230)],True)
    for q in(t_,te):c.drawPath(q,macio(RXC,.6,10,18));c.drawPath(q,tin((26,74,136),.9));c.drawPath(q,tin((222,248,255),1,7))
    P=[(590,1000),(590,360),(1180,360),(1180,640),(1500,640)];ca=skia.Path();ca.moveTo(*map(float,P[0]));[ca.lineTo(*map(float,v)) for v in P[1:]];c.drawPath(ca,tin((222,248,255),1,74));c.drawPath(ca,tin((10,34,80),1,58));k=suave(r(t,.15,1.75));pm=skia.PathMeasure(ca,False);v=skia.Path();pm.getSegment(0,pm.getLength()*k,v,True);k>0 and c.drawPath(v,tin((60,190,255),1,46));L0=pm.getLength()
    for i in range(16):
        s=(i/16*L0+g*420)%L0
        if s<L0*k:po,_=pm.getPosTan(s);c.drawCircle(po.x(),po.y(),8,tin((230,250,255),.8))
    for dx in(-150,-75,75,150):q=skia.Path();q.moveTo(590+dx*1.6,1060);q.quadTo(590+dx,1000,590+dx*.2,985);c.drawPath(q,tin((60,190,255),.9*r(t,0,.4),12))
    # torneira e copo
    c.save();c.translate(1500,640);q=skia.Path();q.addPoly([P2(0,-50),P2(170,-50),P2(210,-10),P2(210,70),P2(130,70),P2(130,40),P2(0,40)],True);c.drawPath(q,macio(RXC,.7,9,14));c.drawPath(q,tin((26,74,136)));c.drawPath(q,tin((222,248,255),1,7));c.drawLine(80,-50,80,-100,tin((222,248,255),1,16));c.drawLine(20,-104,140,-104,tin((222,248,255),1,20));k>.98 and (c.drawRect(skia.Rect.MakeLTRB(150,70,190,300),tin((60,190,255),.95)),c.drawRect(skia.Rect.MakeLTRB(162,70,170,300),tin((230,250,255),.7)));cp=skia.Path();cp.addPoly([P2(80,190),P2(260,190),P2(240,360),P2(100,360)],True);h=mix(350,215,r(t,1.75,2.5));c.drawRect(skia.Rect.MakeLTRB(96,h,244,354),tin((60,190,255),.7)) if k>.98 else None;c.drawPath(cp,tin((222,248,255),1,7));c.restore()
    letreiro(c,'DO RIO',210,390,140,BRA,t=t-.25,rot=-3);letreiro(c,'PARA A TORNEIRA',1330,180,140,t=t-1.55,rot=-2)
def _turno(T,t,g,d):# dentro dela, em turnos de três meses, trabalham oito funcionários : a porta do vestiário com oito ganchos
    c=T.c;grad(c,(255,206,120),(196,112,60));reticula(c,0,0,W,420,(255,236,170),.4,26);c.drawRect(skia.Rect.MakeLTRB(-10,860,W+10,H+10),tin((96,52,60)));c.drawLine(-10,860,W+10,860,tin(ESC,1,8));z=1+.06*r(t,0,d);c.save();zoomc(c,z)
    for i in range(8):
        x=260+i*200;u=t-1.95-i*.13;kk=volta(r(t,.08+i*.09,.36+i*.09),1.2);c.save();c.translate(0,858*(1-kk));c.scale(1,max(.001,kk));q=skia.Rect.MakeLTRB(x-84,330,x+84,858);c.drawRoundRect(q.makeOutset(8,8),10,10,tin(ESC));c.drawRoundRect(q,6,6,G_((x-84,0),(x+84,0),(96,176,206),(46,108,150)));[c.drawLine(x-46,400+j*20,x+46,400+j*20,tin(ESC,.7,7)) for j in range(4)];c.drawCircle(x+58,770,13,tin(ESC));c.drawCircle(x+58,770,8,tin(AMAR));c.restore()
        if u>0:e=elast(u,3,8);c.save();c.translate(x,650);c.scale(e,e);c.drawRoundRect(skia.Rect.MakeLTRB(-54,-66,54,66),10,10,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-47,-59,47,59),7,7,tin(BRA));texto(c,str(i+1),0,40,110,ESC,'Bangers');c.restore()
    c.restore();letreiro(c,'TURNO DE 3 MESES',W/2,215,170,BRA,t=t-.65,rot=-2) if t<2.1 else letreiro(c,'8 FUNCIONÁRIOS',W/2,215,190,t=t-2.15,rot=-2)
def _oito(T,t,g,d):c=T.c;_aq(c,g);bolhas_(c,g);z=1+.05*r(t,0,d);c.save();zoomc(c,z);oito(c,g,lambda i:.25+.7*(.5+.5*math.sin(g*4.4+i*1.3)),ent=lambda i:t-.05-i*.06);c.restore();letreiro(c,'8 MEXILHÕES',W/2,200,210,t=t-.12,rot=-2)
def _filtra(T,t,g,d):# mexilhão come filtrando água
    c=T.c;fundo_rx(c,g);z=1+.05*r(t,0,d);c.save();zoomc(c,z);c.save();c.translate(W/2,790);c.scale(2.2,2.2);mexilhao(c,0,0,1.,.75+.1*math.sin(g*3),g);c.restore();rg=np.random.default_rng(4)
    for i in range(46):
        u=(g*.42+i*.0217*1.7)%1;y=560+float(rg.uniform(-120,120));s=u*2-1;x=W/2+s*1000;yy=mix(y,610,1-min(1,abs(s)*1.4)) if abs(s)<.71 else y;suja=s<.0;rr=10+i%3*3
        if suja:c.drawCircle(x,yy,rr,tin((196,140,70),.95*min(1,(1+s)*6)));c.drawCircle(x-3,yy-3,rr*.4,tin((240,200,130),.8))
        else:c.drawCircle(x,yy,rr,tin((190,246,255),.9*min(1,(1-s)*6),4))
    c.restore();letreiro(c,'ENTRA SUJA',360,260,140,(236,176,100),t=t-.15,rot=-3);letreiro(c,'SAI LIMPA',1540,260,140,(150,240,255),t=t-.75,rot=2)
def _fecha(T,t,g,d):# mas, se a água fica ruim, ele fecha. na hora
    c=T.c;k=suave(r(t,.35,1.2));_aq(c,g,k);bolhas_(c,g);tf=2.52;k and fumo(c,1500,620,t+2,n=12,sem=5,R=180,cor=(96,74,34),a=.55*k,sobe=-60,abre=900,larg_=700);a=.85*(1-entra(r(t,tf,tf+.08)));p=math.exp(-max(0,t-tf)*8)*math.sin(max(0,t-tf)*50)*(t>tf);c.save();c.translate(W/2,910);c.scale(2.1*(1+.05*p),2.1*(1-.06*p));mexilhao(c,0,0,1.,a,g,ox=.8*k,pisca=1. if t>tf else 0.);c.restore()
    letreiro(c,'ÁGUA RUIM',W/2,190,180,(214,190,90),t=t-.75,rot=-2) if t<tf else letreiro(c,'FECHOU!',W/2,240,240,t=t-tf,rot=-3);bate(T,t,tf,16)
def _reun(T,t,g,m,d):
    c=T.c;selo_(c,'SEM REUNIÃO',560,880,t-.10,rot=-5,tam=140);selo_(c,'SEM RELATÓRIO',1380,880,t-.95,rot=4,tam=140);bate(T,t,.2,12);bate(T,t,1.05,12)
def _sensor(T,t,g,d):# um sensor lê se está aberta ou fechada
    c=T.c;fundo_rx(c,g);a=.5+.5*math.sin((t-.3)*3.4);ab=.1+.85*a;c.save();c.translate(620,800);c.scale(1.7,1.7);mexilhao(c,0,0,1.,ab,g);c.save();c.translate(-165,-96);c.rotate(-26*ab);c.drawOval(skia.Rect.MakeLTRB(155,-138,235,-94),tin(ESC));c.drawOval(skia.Rect.MakeLTRB(163,-131,227,-101),tin((236,70,70)));c.drawOval(skia.Rect.MakeLTRB(195,-131,227,-101),tin((226,232,246)));c.restore();c.restore()
    # sensor em cima
    q=skia.Rect.MakeLTRB(530,150,710,290);c.drawLine(620,-20,620,160,tin(ESC,1,22));c.drawLine(620,-20,620,160,tin((255,206,20),1,10));c.drawRoundRect(q.makeOutset(8,8),18,18,tin(ESC));c.drawRoundRect(q,12,12,tin((74,38,140)));c.drawCircle(620,220,26,tin(VERM if ab<.4 else (90,240,130)));[c.drawArc(skia.Rect.MakeLTRB(620-R,290-R*.5,620+R,290+R*.5),30,120,False,tin(RXC,.9*(1-((t*1.6+i/3)%1)),7)) for i in range(3) for R in(60+170*((t*1.6+i/3)%1),)]
    letreiro(c,'ABERTA' if ab>.4 else 'FECHADA',1430,480,190,(120,240,140) if ab>.4 else VERM,t=9,rot=-2)
    p=skia.Path();N=120
    for i in range(N):u=t-(N-1-i)*.018;aa=.1+.85*(.5+.5*math.sin((u-.3)*3.4));(p.moveTo if i==0 else p.lineTo)(1090+i*5.8,800-190*aa)
    c.drawRoundRect(skia.Rect.MakeLTRB(1070,570,1800,850),16,16,tin((8,20,50)));c.drawRoundRect(skia.Rect.MakeLTRB(1070,570,1800,850),16,16,tin(RXC,.9,6));c.drawPath(p,tin((90,240,130),1,10));placa(c,'SENSOR',330,230,110,t-.20,rot=-3,sem=5,alvo=(530,220));an=math.radians(-26*ab);mxx,myy=620+1.7*(-165+195*math.cos(an)+116*math.sin(an)),800+1.7*(-96+195*math.sin(an)-116*math.cos(an));placa(c,'ÍMÃ',220,470,110,t-.55,rot=-3,sem=4,alvo=(mxx-46,myy))
def _painel(c,g,fech=(),t0=0.,cx=W/2,cy=560,e=1.,tt=9.,alarme=0.):
    """monitor com as oito linhas; fech = quem fechou e em que tempo (t0 global da cena)"""
    c.save();c.translate(cx,cy);c.scale(e,e);q=skia.Rect.MakeLTRB(-800,-440,800,440);c.drawRoundRect(q.makeOffset(14,28),40,40,macio(ESC,.6,22));c.drawRoundRect(q.makeOutset(26,26),50,50,tin(ESC));c.drawRoundRect(q.makeOutset(16,16),42,42,tin((92,92,128)));c.drawRoundRect(q,28,28,tin((8,20,40)));c.save();rr=skia.Path();rr.addRoundRect(q,28,28);c.clipPath(rr,True);[c.drawLine(-800,-440+j*55,800,-440+j*55,tin((60,140,160),.25,2)) for j in range(17)]
    for i in range(8):
        y=-385+i*110;f=dict(fech).get(i);p=skia.Path()
        for j in range(100):
            u=tt-(99-j)*.02;x=-560+j*11.5;fe=f is not None and u>f;v=0 if fe else (26*math.sin(u*5+i*1.4)+9*math.sin(u*13+i));yy=y+(34 if fe else -v);(p.moveTo if j==0 else p.lineTo)(x,yy)
        on=f is not None and tt>f;co=VERM if on else (90,240,130);c.drawPath(p,tin(co,.35,20));c.drawPath(p,tin(co,1,8));texto(c,str(i+1),-690,y+34,96,co,'Bangers');c.drawCircle(690,y,26,tin(co))
    alarme>0 and c.drawRect(q,tin((255,30,40),alarme));c.restore();c.drawRoundRect(q,28,28,tin(ESC,1,7));c.restore()
def _vigia(T,t,g,d):c=T.c;grad(c,(30,40,96),(8,10,34));_painel(c,g,(),0,W/2,475,.93+.05*r(t,0,d),t+5);letreiro(c,'DIA E NOITE',W/2,1040,150,t=t-.35,rot=-2)
def _umf(T,t,g,d):
    c=T.c;_aq(c,g);bolhas_(c,g);oito(c,g,lambda i:.25+.7*(.5+.5*math.sin(g*4.4+i*1.3)) if i!=5 else .8*(1-r(t,.10,.18)));t>1.35 and letreiro(c,'TUDO BEM',W/2,200,200,(120,240,140),t=t-.95,rot=-2)
    if t<1.35:letreiro(c,'1 FECHOU',W/2,200,200,BRA,t=t-.15,rot=-2)
def _ruim(T,t,g,d):# pode ser só um dia ruim
    c=T.c;_aq(c,g,.15);bolhas_(c,g);c.save();c.translate(W/2-120,960);c.scale(2.,2.);_mesinha(c,0,0,1.2);mexilhao(c,-20,-16,1.,.0,g,pisca=1.);c.restore();k=volta(r(t,.12,.42),1.3);c.save();c.translate(1440,300);c.scale(k,k);q=skia.Path();[q.addCircle(a,b,R) for a,b,R in((-150,10,80),(-60,-40,110),(70,-40,110),(160,20,85),(0,50,110))];u=une(*[oval_(a,b,R) for a,b,R in((-150,10,80),(-60,-40,110),(70,-40,110),(160,20,85),(0,50,110))]);c.drawPath(u,tin(ESC,1,22));c.drawPath(u,tin((250,250,255)));texto(c,'HOJE NÃO.',0,34,104,ESC,'Bangers');c.drawCircle(-220,190,26,tin(ESC));c.drawCircle(-220,190,17,tin((250,250,255)));c.drawCircle(-290,250,16,tin(ESC));c.drawCircle(-290,250,9,tin((250,250,255)));c.restore()
def oval_(a,b,R):p=skia.Path();p.addCircle(a,b,R);return p
def _seis(T,t,g,d):# mas se seis fecham juntos, por mais de quatro minutos... toca o alarme
    c=T.c;grad(c,(30,40,96),(8,10,34));F=[(k,.45+j*.10+5) for j,k in enumerate((0,2,3,5,6,7))];al=t>4.18;_painel(c,g,F,0,700,470,.80,t+5,alarme=.35*(.5+.5*math.sin(t*20)) if al else 0);n=sum(t+5>f for _,f in F);k=suave(r(t,1.35,4.05));s=int(k*245)
    c.save();c.translate(1620,360);c.drawCircle(8,12,190,macio(ESC,.5,14));c.drawCircle(0,0,188,tin(ESC));c.drawCircle(0,0,172,tin((250,246,234)));[c.drawLine(math.sin(a)*140,-math.cos(a)*140,math.sin(a)*160,-math.cos(a)*160,tin(ESC,1,8)) for a in(i*math.pi/6 for i in range(12))];q=skia.Rect.MakeLTRB(-132,-132,132,132);c.drawArc(q,-90,min(360,s*1.0/60*90/1.0*1.0) if s<240 else 360,True,tin((255,120,60),.8));a=math.radians(s*1.5);c.drawLine(0,0,math.sin(a)*130,-math.cos(a)*130,tin(ESC,1,12));c.drawCircle(0,0,16,tin(VERM));c.restore();letreiro(c,f'{s//60}:{s%60:02d}',1620,740,170,VERM if s>=240 else BRA,t=9,rot=0);texto(c,'MIN',1620,820,70,BRA,'Bangers')
    letreiro(c,f'{n} FECHARAM' if n>1 else '1 FECHOU',700,1020,160,VERM if n>=6 else BRA,t=9 if n else -1,rot=-2);bate(T,t,4.18,22)
def _alarme(T,t,g,d):
    c=T.c;p=.5+.5*math.sin(t*14);c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,520),1200,[skia.Color(255,int(60+60*p),50),skia.Color(90,6,20)])));raios(c,W/2,520,10,AMAR,.25+.2*p,g*1.6);s=9*math.sin(t*60)*math.exp(-t*.4);c.save();c.translate(W/2+s,560);sombra(c,0,230,300);c.drawRoundRect(skia.Rect.MakeLTRB(-270,120,270,230),20,20,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-256,134,256,216),14,14,tin((70,60,100)));q=skia.Path();q.moveTo(-200,130);q.lineTo(-200,-60);q.cubicTo(-200,-330,200,-330,200,-60);q.lineTo(200,130);q.close();c.drawPath(q,tin(ESC,1,34));c.drawPath(q,G_((0,-280),(0,130),(255,130,90),(214,20,40)));a=g*8;x=110*math.cos(a);c.drawOval(skia.Rect.MakeLTRB(x-70,-90,x+70,90),macio((255,250,200),.9*abs(math.sin(a))+.1,18));c.drawPath(q,tin(ESC,1,9));c.restore();letreiro(c,'ALARME!',W/2,1010,230,t=t-.02,rot=-3)
def celular(c,x,y,e,rot,tela):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);q=skia.Rect.MakeLTRB(-300,-560,300,560);c.drawRoundRect(q.makeOffset(16,28),70,70,macio(ESC,.6,24));c.drawRoundRect(q.makeOutset(14,14),78,78,tin(ESC));c.drawRoundRect(q,66,66,tin((60,60,84)));t_=skia.Rect.MakeLTRB(-272,-532,272,532);p=skia.Path();p.addRoundRect(t_,46,46);c.save();c.clipPath(p,True);tela(c,t_);c.restore();c.drawPath(p,tin(ESC,1,8));c.drawRoundRect(skia.Rect.MakeLTRB(-70,-520,70,-492),14,14,tin(ESC));c.restore()
def post(t,g,cur=0):
    def f(c,q):
        c.drawRect(q,tin((250,248,255)));c.drawCircle(-210,-440,34,tin((150,130,190)));texto(c,'Fatos Incríveis',-160,-430,42,ESC,'Outfit','e');texto(c,'há 2 horas',-160,-390,28,(130,120,150),'Outfit','e');r_=skia.Rect.MakeLTRB(-272,-360,272,150);c.save();c.clipRect(r_);foto_em('q_torn',.45,.5,1.05+.05*t)(c,r_);c.restore();c.drawRect(r_,tin(ESC,1,5));[texto(c,s,-244,214+i*50,40,ESC,'Outfit','e') for i,s in enumerate(('Os mexilhões se fecham','e a cidade INTEIRA','fica sem água!!!'))]
        x=skia.Path();x.moveTo(0,20);x.cubicTo(-56,-20,-34,-56,0,-28);x.cubicTo(34,-56,56,-20,0,20);x.close();c.save();c.translate(-210,430);c.scale(1.2+.15*math.sin(g*8),1.2+.15*math.sin(g*8));c.drawPath(x,tin((255,60,90)));c.restore();n=int(1200+84000*suave(r(t,.2,2.4)));texto(c,f'{n//1000}.{n%1000:03d}',-150,446,52,ESC,'Bangers','e')
    return f
def _post(T,t,g,d):
    c=T.c;k=volta(r(t,.02,.4),1.2);celular(c,mix(2500,1330,k),560,.92,5+1.5*math.sin(g*1.4),post(t,g));P=ator('e4post',3.4,[(0,P_(**COMUM)),(.2,dict(MOSTRA)),(1.6,P_(te='segura',mex=72,mey=10,mer=12,cote=-.4,vira=.6,ox=.9,crot=10,se=-14,sd=4))],[(.2,'y',-220)],semente=111,pisca=False);chefe(c,P(t),520,1056,1.02)
def _filme(T,t,g,m,d):
    c=T.c;motas(c,g,30,(255,190,120),a=.6)
    for y0,y1 in((-10,110),(970,H+10)):c.drawRect(skia.Rect.MakeLTRB(-10,y0,W+10,y1),tin((0,0,0)))
    credito(c,FC[_filme.n],t)
def _imar(T,t,g,m,d):# o ímã (desenhado) pousa na concha de verdade
    k=sai(r(t,.25,.55))
    if k<=0:return
    c=T.c;x,y=m(.462,.40);c.save();c.translate(x,mix(-200,y,k));c.rotate(-14);R=skia.Rect.MakeLTRB(-95,-34,95,34);c.drawRoundRect(R.makeOffset(8,16*k),20,20,macio((8,4,16),.6,10));c.drawRoundRect(R.makeOutset(8,8),26,26,tin(ESC));c.drawRoundRect(R,20,20,tin((214,40,52)));c.save();c.clipRect(skia.Rect.MakeLTRB(0,-40,100,40));c.drawRoundRect(R,20,20,tin((226,230,238)));c.restore();c.drawRoundRect(skia.Rect.MakeLTRB(-82,-26,82,-12),7,7,tin((255,255,255),.45));c.restore()
def _fil(n):return lambda T,t,g,m,d:(setattr(_filme,'n',n),_filme(T,t,g,m,d))
def _mentira(T,t,g,d):c=T.c;celular(c,W/2,560,mix(.95,1.25,suave(r(t,0,d))),-3,post(3+t,g));selo_(c,'É MENTIRA',W/2,560,t-.05,rot=-9,tam=300);bate(T,t,.15,24)
def _valv(T,t,g,d):# mexilhão não fecha torneira
    c=T.c;grad(c,(120,206,214),(30,104,140));reticula(c,0,0,W,380,(190,246,240),.4,26);cano(c,-40,W+40,600,140,g);f=math.sin(t*22)*4*(t>.25)*(t<1.4);c.save();c.translate(1180,400);c.drawRect(skia.Rect.MakeLTRB(-34,40,34,120),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-24,40,24,120),tin((170,176,206)));c.rotate(f*.5);[c.drawLine(0,0,math.cos(a)*190,math.sin(a)*60,tin(ESC,1,34)) for a in(i*math.pi/3 for i in range(6))];[c.drawLine(0,0,math.cos(a)*190,math.sin(a)*60,tin(VERM,1,18)) for a in(i*math.pi/3 for i in range(6))];q=skia.Rect.MakeLTRB(-200,-66,200,66);c.drawOval(q,tin(ESC,1,50));c.drawOval(q,tin(VERM,1,32));c.drawOval(q.makeOffset(0,-6),tin((255,130,120),.8,7));c.restore();mexilhao(c,790+f*2,430,1.05,.12+.08*math.sin(t*20),g,ox=1.);[c.drawLine(640-j*22,240+j*34,600-j*26,226+j*34,tin(BRA,.8*(t>.3),8)) for j in range(3)]
    letreiro(c,'NÃO FECHA TORNEIRA',W/2,960,170,t=t-.35,rot=-2)
def _2009(T,t,g,d):
    c=T.c;_aq(c,g);bolhas_(c,g);folhinha(c,'2009',560,520,1.9,t-.75,sub='DESDE',rot=-4);mexilhao(c,1380,860,1.7*volta(r(t,.05,.35),1.3),.6+.3*math.sin(g*3),g)
def placar(c,s,x,y,e,g,pisca=0.):
    c.save();c.translate(x,y);c.scale(e,e);q=skia.Rect.MakeLTRB(-430,-300,430,300);c.drawRoundRect(q.makeOffset(12,24),36,36,macio(ESC,.6,20));c.drawRoundRect(q.makeOutset(18,18),44,44,tin(ESC));c.drawRoundRect(q.makeOutset(8,8),36,36,tin(AMAR));c.drawRoundRect(q,26,26,tin((22,10,30)));texto(c,'ALARMES',0,-180,110,BRA,'Bangers')
    for a_,s_ in((.6,20),(1,0)):p=tin((255,70,50),a_*(1-pisca));s_ and p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,s_));f=fonte(430,'Bangers');c.drawString(s,-f.measureText(s)/2,220,f,p)
    c.restore()
def _quantas(T,t,g,d):
    c=T.c;palco(T,g,'azul');s=str(int(t*17)%10)+str(int(t*23)%10) if t<2.6 else '??';placar(c,s,W/2,460,1.22+.08*suave(r(t,0,d)),g);letreiro(c,'QUANTAS VEZES?',W/2,1040,150,BRA,t=t-.75,rot=-2);t>2.6 and escuro(T,.35*r(t,2.6,3.2))
def _nenhuma(T,t,g,d):c=T.c;placar(c,'0',W/2,440,1.28+.06*r(t,0,d),g);letreiro(c,'NENHUMA',W/2,1035,250,t=t-.02,rot=-3);bate(T,t,.05,18)
def _17(T,t,g,d):# dezessete anos
    c=T.c;_aq(c,g);bolhas_(c,g);a=min(2026,2009+int(17.99*suave(r(t,.15,2.3))));placar(c,'0',560,520,.95,g);k=(t*6)%1 if a<2026 else 1;folhinha(c,(str(a-1),str(a)) if a>2009 and a<2026 else str(a),1390,470,1.75,9,sub='ANO',vira=k if a<2026 else 1,rot=4);letreiro(c,'17 ANOS',1390,1000,200,t=t-.35,rot=-2)
def _nada(T,t,g,m,d):
    letreiro(T.c,'NÃO ACONTECER NADA',W/2,985,175,t=t-.9,rot=-2)
def _acost(T,t,g,d):# acostuma com a água e para de estranhar
    c=T.c;k=suave(r(t,.4,1.8));_aq(c,g,.75);fumo(c,W/2,620,t+2,n=12,sem=5,R=180,cor=(96,74,34),a=.4,sobe=-60,abre=900,larg_=800);bolhas_(c,g);c.save();c.translate(W/2,850);c.scale(1.9,1.9);mexilhao(c,0,0,1.,mix(.02,.8,k)+.08*math.sin(g*3)*k,g,ox=0,pisca=1. if t<.6 or t>1.9 and (g%1.6)<.5 else 0.);c.restore();letreiro(c,'ACOSTUMOU',W/2,230,220,t=t-1.15,rot=-2);u=t-2.0;[letreiro(c,'Z',1330+j*80,620-j*80-20*math.sin(g*2+j),120+j*24,BRA,t=u-j*.18,rot=8) for j in range(3)]
def _outros(T,t,g,d):# entram outros oito : esteira
    c=T.c;_aq(c,g);bolhas_(c,g);y=760;an=t*560;c.drawRoundRect(skia.Rect.MakeLTRB(-60,y,W+60,y+90),40,40,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-60,y+12,W+60,y+78),30,30,tin((90,86,120)));[c.drawCircle((i*120-an)%(W+240)-60,y+45,24,tin(ESC)) or c.drawCircle((i*120-an)%(W+240)-60,y+45,13,tin((200,204,224))) for i in range(18)]
    for i in range(8):x=760+an*.8-i*330;-250<x<W+250 and mexilhao(c,x,y+6-10*abs(math.sin(t*9+i)),.95,.5+.4*math.sin(g*5+i),g+i)
    letreiro(c,'PRÓXIMOS 8!',W/2,300,210,t=t-.10,rot=-2)
def _cra(T,t,g,d):
    k=sai(r(t,0,.34))
    ret=retrato('q_unio377',1.25,.46,.42)
    cracha(T.c,W/2,mix(-500,585,k),4,'MEXILHÃO',[('CARGO','CONTROLE DE QUALIDADE',t-.40),('SALÁRIO','CASA E ÁGUA',t-1.0),('PATRÃO','COMPANHIA DE ÁGUA',t-1.6)],ret,7*math.exp(-t*2.)*math.cos(t*6)-1.5,1.08,g)
def _curr(T,t,g,d):# mandei o meu currículo : ele estende a folha para o poço
    c=T.c;_aq(c,g);bolhas_(c,g);sombra(c,1390,1010,360);onda(c,1080,g);cy=780;c.drawOval(skia.Rect.MakeLTRB(1070,cy-70,1710,cy+90),tin(ESC));q=skia.Path();q.addPoly([P2(1080,cy),P2(1700,cy),P2(1680,1010),P2(1100,1010)],True);c.drawPath(q,tin(ESC,1,18));c.drawPath(q,G_((1080,0),(1700,0),(196,200,220),(110,112,146)));[c.drawRoundRect(skia.Rect.MakeLTRB(1110+(j%2)*50+i*116,cy+40+j*62,1204+(j%2)*50+i*116,cy+90+j*62),8,8,tin((90,90,124),.55,5)) for j in range(3) for i in range(5)];c.drawOval(skia.Rect.MakeLTRB(1080,cy-62,1700,cy+62),tin((226,230,244)));c.drawOval(skia.Rect.MakeLTRB(1126,cy-42,1654,cy+44),tin(ESC));c.drawOval(skia.Rect.MakeLTRB(1134,cy-30,1646,cy+44),tin((40,130,170)));mexilhao(c,1390,cy+20,.75,.6+.35*math.sin(g*4),g,ox=-1)
    P=ator('e4cur',3,[(0,P_(**COMUM)),(.3,dict(te='punho',td='segura',mdx=150,mdy=10,mdr=60,mex=-90,mey=90,tomba=8,vira=.6,ox=.9,luz=1,lampy=-30,pisca=0)),(1.3,_k(tomba=12,pisca=1,mdx=168))],[(.2,'y',-200)],semente=112,pisca=False)(t);chefe(c,P,560,1056,1.02);k=volta(r(t,.35,.6),1.3)
    if k>0:c.save();c.translate(mix(900,985,suave(r(t,1.2,1.6))),650);c.rotate(8+3*math.sin(g*3));c.scale(k,k);q=skia.Rect.MakeLTRB(-120,-160,120,160);c.drawRect(q.makeOutset(8,8),tin(ESC));c.drawRect(q,tin((252,250,240)));texto(c,'CURRÍCULO',0,-100,54,(74,38,140),'Bangers');c.drawRect(skia.Rect.MakeLTRB(-96,-76,-30,6),tin((206,190,236)));__import__('pec7')._linhas(c,-14,-70,104,4,20,3);__import__('pec7')._linhas(c,-96,30,190,6,20,4);c.restore()
def _concha(T,t,g,d):# uma concha se fecha; quando abre, é a porta preta
    c=T.c;_aq(c,g);k1=entra(r(t,.0,.55));k2=suave(r(t,.85,1.75));z=1.12+.03*k2;c.save();ab=mix(1,0,k1) if t<.85 else k2;foto_em('q_lar21',.5,.5,z)(c,skia.Rect.MakeLTRB(0,0,W,H)) if t>=.7 else None
    if t<.85:c.drawPaint(tin((250,176,150)));mexilhao(c,W/2,980,3.0,.7*(1-k1),g)
    h=620*(1-ab) if t<.85 else 640*(1-k2)
    for s in(-1,1):
        y=H/2+s*(H/2+30-h) if 0 else (H/2-(H/2+60)*ab if s<0 else H/2+(H/2+60)*ab);p=skia.Path();p.moveTo(-60,y);p.cubicTo(400,y+s*0-s*-30,1500,y+s*40,W+60,y);p.lineTo(W+60,y+s*1300);p.lineTo(-60,y+s*1300);p.close();c.drawPath(p,G_((0,y),(0,y+s*620),(150,142,70),(48,40,34)));[c.drawArc(skia.Rect.MakeLTRB(-300,y-R*.62,W+300,y+R*.62),0 if s>0 else 180,180,False,tin((40,34,24),.6,12)) for R in(220,420,640,860)];c.drawPath(p,tin(ESC,1,18))
    c.restore();bate(T,t,.55,14)
_T=[(262.56,pal('titulo4',_tit,None,.3)),(264.18,_f('mapa4',_map)),(266.02,vid('vist','varsovia',.5,(1.02,1.10,.5,.5))),(267.40,fto('torre','q_kas3',(.5,.4,1.04,1.24,.5,.35),PL('UMA TORRE NO RIO',W/2,940,130,.55))),(269.35,fto('kaska','q_kas17',(.5,.5,1.24,1.04,.5,.4),_kaska)),
(271.46,_f('bombeia',_bombeia)),(274.66,pal('turno',_turno,None)),(279.92,pal('oito4',_oito,None)),
(281.84,_f('filtra',_filtra)),(283.86,vid('mexreal','mexmar',.6,(1.03,1.18,.5,.5),B('DE CONCHA ABERTA',.75,180))),(286.45,pal('fecha4',_fecha,None)),(289.90,fto('reun','q_reun',(.75,.75,1.50,1.62,.72,.75),_reun)),
(292.34,fto('ideia4','q_mexmao',(.5,.5,1.05,1.3,.52,.45),B('UMA IDEIA',.75,190))),(294.25,fto('ima','q_unio377',(.5,.5,1.05,1.25,.48,.40),junta(_imar,B('ÍMÃ NA CONCHA',.75,190)))),(297.25,_f('sensor',_sensor)),(299.75,fto('central','q_monit',(.5,.5,1.04,1.18,.5,.45))),(301.45,pal('vigia',_vigia,None)),
(304.14,pal('umf',_umf,None)),(306.38,pal('ruim',_ruim,None)),(308.02,pal('seis4',_seis,None)),(312.86,pal('alarme',_alarme,None,.3)),
(313.98,pal('post',_post,'azul')),(316.55,fto('seca','q_torn',(.4,.5,1.04,1.24,.32,.5),_fil('q_torn'))),(318.50,fto('seca2','q_torn2',(.5,.5,1.24,1.06,.5,.5),junta(_fil('q_torn2'),L('SEM ÁGUA!',W/2,900,200,.35,VERM,c2=(150,10,40))))),(320.68,pal('mentira',_mentira,'verm')),
(322.15,fto('corre4','q_kas2',(.6,.4,1.04,1.24,.6,.45),B('CHAMA GENTE',.45,200))),(323.95,fto('colhe','q_amostra',(.5,.5,1.02,1.12,.55,.45),L('COLHE E TESTA',430,1000,130,1.1))),(326.85,pal('valv',_valv,None)),
(329.05,func('conta',[(0,P_(**COMUM)),(.2,P_(te='punho',td='aberta',mdx=70,mdy=-70,mdr=-20,mex=-90,mey=90,tomba=10,vira=.2,ox=0,crot=10,boca=.35,se=-12,sd=-12)),(1.2,_k(pisca=1))],[(.2,'y',-200)],x=620,e=1.25,y=1120,esq='azul',linhas=[('NINGUÉM CONTA',1420,560,140,.75)],sem=113,dur=2.5)),
(331.58,pal('2009',_2009,None)),(333.72,pal('quantas',_quantas,None)),(337.04,pal('nenhuma',_nenhuma,'verm')),(338.85,pal('17anos',_17,None)),(341.62,fto('tedio','q_kas14',(.5,.5,1.04,1.20,.5,.55),_nada)),
(344.68,vid('mexreal2','mexmar',2.9,(1.10,1.02,.5,.5),junta(FO('3',420,400,1.3,.35,'MESES'),B('APOSENTADORIA',1.2,190)))),(347.70,func('premio',[(0,P_(**COMUM)),(.1,dict(APONTA,td='punho',crot=-8,pisca=0,abe=.8,abd=.8))],[],x=560,e=1.1,esq='roxo',linhas=[('NÃO É PRÊMIO',1330,600,190,.10,BRA)],sem=114,dur=1.6)),(349.08,pal('acost',_acost,None)),
(353.05,fto('lago','q_lago',(.5,.45,1.05,1.24,.5,.5),B('DE VOLTA PRO LAGO',.55,175))),(355.12,pal('outros',_outros,None)),(356.88,fto('praia','q_praia',(.55,.6,1.25,1.05,.5,.5),B('3 MESES E PRAIA',.6,180))),(358.75,pal('cracha4',_cra,'azul')),
(361.30,pal('curriculo',_curr,None)),(363.80,pal('concha',_concha,None,.3)),(365.68,None)]
CENAS=fecha(_T)
