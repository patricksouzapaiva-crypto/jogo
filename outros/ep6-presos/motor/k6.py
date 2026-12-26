"""Caso 6: o papagaio de Teresina (tempos da narração em voz.wav; t = tempo dentro da cena)."""
from pec6 import *
import json
from g6 import _zoom
def c_titulo(T,t,g):palco(T,g,'azul');titulo(T,t,6,'O QUE NÃO ENTREGA NINGUÉM',tam=170)
def c_mapa(T,t,g):# 37.55 -> 39.0 : teresina, piauí
    on=mapa(T,t,(-60,-30),(-44,-7),420,1500,{'Brazil':1},ini=.0,dur=1.0);x,y,z=on(-42.8,-5.09);c=T.c
    if t>.55:
        u=t-.55;p=.5+.5*math.sin(u*9);c.drawCircle(x,y,34+26*p,tin(AMAR,.6*(1-p),8));c.drawCircle(x,y,20,tin(ESC));c.drawCircle(x,y,13,tin((255,84,50)));placa(c,'TERESINA',440,860,150,u-.05,rot=-3,sem=5,alvo=(x-18,y+14));letreiro(c,'PIAUÍ',1500,470,190,BRA,t=t-.86,rot=2)
def c_data(T,t,g):# 39.0 -> 41.15 : abril de 2019
    img4(T,'p_rua',t,.5,.5,1.04,1.12,2.2,brilho=.8);motas(T.c,g,16,(255,226,150),a=.35);folhinha(T.c,'2019',W/2,540,1.45,t-.08,sub='ABRIL',rot=-4);escuro(T,.0)
def c_viatura(T,t,g):# 41.15 -> 42.85 : a polícia vai chegando
    img4(T,'p_rua',t,.24,.60,1.55,1.75,1.8,cx1=.32,cy1=.60,dx=.2);placa(T.c,'BEM DEVAGAR',1440,930,120,t-.55,rot=-2,sem=4)
def c_casa(T,t,g):# 42.85 -> 44.40 : numa casa onde vendiam droga
    m=img4(T,'p_rua',t,.62,.50,1.35,1.75,1.7,cx1=.70,cy1=.48);x,y=m(*CASA);laco(T.c,x,y,250,250,t-.30,cor=VERM)
CASA=(.797,.455)
def c_silencio(T,t,g):# 44.40 -> 46.0 : tudo em silêncio
    img4(T,'p_janela',t,.5,.48,1.22,1.34,1.7);letreiro(T.c,'SHHH...',W/2,960,170,BRA,t=t-.35,rot=-2)
JAN=(.502,.43)
def olhos_(c,x,y,e,k,g,ox=0.):
    """dois olhos que abrem no escuro da janela"""
    if k<=0:return
    for s in(-1,1):
        q=skia.Rect.MakeXYWH(x+s*e*.62-e*.42,y-e*.42*k,e*.84,e*.84*k);c.drawOval(q,tin((255,214,90)));c.save();p=skia.Path();p.addOval(q);c.clipPath(p,True);c.drawCircle(x+s*e*.62+ox,y,e*.17,tin((10,6,20)));c.drawCircle(x+s*e*.62+ox-e*.06,y-e*.07,e*.055,tin(BRA));c.restore()
def c_dentro(T,t,g):# 46.0 -> 48.05 : e aí alguém lá de dentro grita
    m=img4(T,'p_janela',t,.5,.48,1.34,1.95,2.1,cx1=JAN[0],cy1=JAN[1]);x,y=m(*JAN);k=sai(r(t,1.18,1.34));pk=1-math.exp(-((t-1.62)/.045)**2);olhos_(T.c,x,y,64,k*pk,g,10*math.sin(max(0,t-1.4)*5))
def estouro(c,x,y,w,h,ponta,t,g):
    """balão de grito: estrela pontuda com o bico na direção de quem grita"""
    k=volta(sai(r(t,0,.14)),1.5) if t>0 else 0
    if k<=0:return
    rg=np.random.default_rng(3);n=26;p=skia.Path();A=math.atan2((ponta[1]-y)/h,(ponta[0]-x)/w)
    for i in range(n*2):
        an=A+math.pi*i/n;f=(1.0+.10*rg.random()+.03*math.sin(g*22+i*2)) if i%2==0 else .80;px,py=x+math.cos(an)*w/2*f,y+math.sin(an)*h/2*f
        if i==0:px,py=ponta
        px,py=x+(px-x)*k,y+(py-y)*k;p.moveTo(px,py) if i==0 else p.lineTo(px,py)
    p.close();q=skia.Path(p);q.offset(12,16);c.drawPath(q,tin(ESC,.55));c.drawPath(p,tin(BRA));c.drawPath(p,tin(ESC,1,12))
def c_grito(T,t,g):# 48.05 -> 50.50 : MAMÃE, POLÍCIA!
    s=math.exp(-t*1.4);s2=math.exp(-max(0,t-.62)*2)*(t>.62);m=img4(T,'p_janela',t,.5,.27,1.80,1.62,2.4,cx1=.5,cy1=.29);giroflex(T,g,.30);c=T.c;x,y=m(JAN[0],JAN[1]+.07);olhos_(c,x,y,58*(1+.12*s+.1*s2),1,g)
    for i in range(3):
        u=(t*1.9+i/3)%1;c.drawCircle(x,y,120+760*u,tin(AMAR,.5*(1-u)*min(1,t*3),16*(1-u)+2))
    estouro(c,W/2,300,1760,560,(x,y-92),t-.02,g)
    if t>.04:letreiro(c,'MAMÃE,',W/2-355,335,185,VERM,(150,10,30),rot=-3,t=t-.05,fundo=None,borda=ESC)
    if t>.58:letreiro(c,'POLÍCIA!',W/2+285,345,215,VERM,(150,10,30),rot=-3,t=t-.60,fundo=None,borda=ESC)
    treme5(T,int(18*s*math.sin(t*95)+20*s2*math.sin(t*88)),int(12*s*math.cos(t*77)+14*s2*math.cos(t*91)))
def c_era(T,t,g):# 50.50 -> 51.45 : era um
    s=math.exp(-t*2);img4(T,'p_grita',t,.5,.44,1.35,1.07,1.0,cy1=.5);giroflex(T,g,.22);treme5(T,int(8*s*math.sin(t*80)),0)
def c_real(T,t,g):# 51.45 -> 52.58 : papagaio (o papagaio de verdade, na mão do policial)
    fot(T,'mn2',t,.44,.32,1.45,1.15,1.6,.48,.42);pisca_(T,t,.5,.1);letreiro(T.c,'É ELE MESMO',W/2-330,960,150,t=t-.16,rot=-3)
def _homem(c,q,mulher=False):
    """silhueta genérica de retrato"""
    x,b=q.centerX(),q.bottom();p=skia.Path();p.moveTo(x-150,b+20);p.cubicTo(x-150,b-120,x-60,b-130,x-34,b-150);p.lineTo(x+34,b-150);p.cubicTo(x+60,b-130,x+150,b-120,x+150,b+20);p.close();cb=skia.Path();cb.addOval(skia.Rect.MakeLTRB(x-66,b-300,x+66,b-128));k=une(p,cb)
    if mulher:h=skia.Path();h.moveTo(x-92,b-96);h.cubicTo(x-112,b-250,x-88,b-330,x,b-330);h.cubicTo(x+88,b-330,x+112,b-250,x+92,b-96);h.close();k=une(k,h)
    c.drawPath(k,tin((34,22,64)))
def _quadro(c,x,y,w,h,nome,t,quem,foco=1.,rot=0):
    if t<=0:return
    k=volta(r(t,0,.30),1.4);c.save();c.translate(x,mix(-h,y,k));c.rotate(rot+7*math.exp(-t*4)*math.cos(t*11));q=skia.Rect.MakeLTRB(-w/2,-h/2,w/2,h/2);c.drawRect(q.makeOutset(26,26).makeOffset(10,22),macio(ESC,.5,16));c.drawRoundRect(q.makeOutset(30,30),12,12,tin(ESC));c.drawRoundRect(q.makeOutset(22,22),8,8,tin((252,248,236)));c.save();c.clipRect(q,True);c.drawRect(q,tin((206,198,228)))
    for i in range(9):yy=q.bottom()-90-i*56;c.drawLine(q.left(),yy,q.right(),yy,tin((70,52,120),.65 if i%2==0 else .3,4))
    z=skia.Rect.MakeLTRB(q.left(),q.top(),q.right(),q.bottom()-96);quem(c,z);c.drawRect(skia.Rect.MakeLTRB(q.left(),q.bottom()-96,q.right(),q.bottom()),tin((34,24,60)));texto(c,nome,0,q.bottom()-24,76,BRA,'Bangers');c.restore();c.drawRect(q,tin(ESC,1,7));foco<1 and c.drawRect(q.makeOutset(30,30),tin((14,6,40),.6*(1-foco)));c.restore()
def c_tres(T,t,g):# 52.58 -> 59.02 : o marido foi preso. a dona, por falta de prova, não foi. já o papagaio...
    palco(T,g,'roxo');c=T.c;k=suave(r(t,5.35,6.30));z=mix(1+.02*t/5,1.55,k);c.save();c.translate(W/2,H/2);c.scale(z,z);c.translate(-mix(W/2,1500,k),-mix(H/2,560,k));fo=1-.75*r(t,5.35,5.7)
    _quadro(c,420,500,440,600,'O MARIDO',t-.06,lambda c,q:_homem(c,q),fo,-2);_quadro(c,960,500,440,600,'A DONA',t-2.30,lambda c,q:_homem(c,q,True),fo,1);_quadro(c,1500,500,440,600,'O PAPAGAIO',t-5.50,lambda c,q:bicho(c,'r_papagaio',q.centerX(),q.bottom()+8,400),1,2)
    selo_(c,'PRESO',420,500,t-1.26,rot=-12,tam=150);t>3.0 and selo_(c,'SEM PROVA',960,350,t-3.10,cor=(90,90,120),rot=-6,tam=100);selo_(c,'LIVRE',960,540,t-4.10,cor=(30,150,84),rot=9,tam=150);c.restore();vinheta(T.a,.4);corte(T,t,0,60,.1)
def c_foi(T,t,g):# 59.02 -> 61.0 : ...foi. (preso, de cinto, no banco de trás)
    img4(T,'p_viatura',t,.5,.5,1.30,1.06,1.6,rot=.4*math.sin(g*2.2));giroflex(T,g,.24);treme5(T,int(3*math.sin(g*17)),int(3*math.sin(g*23)));selo_(T.c,'PRESO',1500,890,t-.10,rot=-8,tam=200)
def c_papel(T,t,g):# 61.0 -> 62.55 : um policial explicou que ele devia ter sido
    palco(T,g,'azul');c=T.c;k=volta(r(t,0,.3),1.3);cartao(c,'mn3',mix(-500,960,k),540,640,880,-3+1*math.sin(g*1.4),cx=.5,cy=.5,z=1+.10*r(t,0,1.6));credito(c,KL,t);vinheta(T.a,.35);corte(T,t,0,60,.1)
def c_aula(T,t,g):# 62.55 -> 65.0 : treinado : o papagaio na escola do alarme
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(120,86,176),skia.Color(66,42,120)])));c.drawRect(skia.Rect.MakeLTRB(-20,880,W+20,H+20),tin((58,36,84)));c.drawLine(-20,880,W+20,880,tin(ESC,1,9));q=skia.Rect.MakeLTRB(560,110,1840,740);c.drawRoundRect(q.makeOutset(34,34),12,12,tin(ESC));c.drawRoundRect(q.makeOutset(24,24),8,8,tin((186,120,66)));c.drawRect(q,tin((30,78,66)));reticula(c,1300,120,520,600,(60,120,100),.35,26,-1)
    for i,(tx,y,tm,co,q0) in enumerate((('AULA 1',250,120,AMAR,.04),('VIU POLÍCIA?',440,140,BRA,.30),('GRITA!',650,200,(255,130,120),.85))):
        if t>q0:n=max(1,int(len(tx)*min(1,(t-q0)/.28)+.5));texto(c,tx[:n],1200,y,tm,co,'Bangers')
    c.drawRoundRect(skia.Rect.MakeLTRB(180,846,560,906),14,14,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(190,856,550,896),8,8,tin((206,140,80)));c.drawLine(230,900,214,H+20,tin(ESC,1,34));c.drawLine(510,900,526,H+20,tin(ESC,1,34));c.drawLine(230,900,214,H+20,tin((170,108,64),1,18));c.drawLine(510,900,526,H+20,tin((170,108,64),1,18))
    b=1+.03*math.sin(g*7);ac=max(0,math.sin((t-1.0)*13))*(t>1.0)*(t<2.0);bicho(c,'r_papagaio',370,860,560*b,0,rot=-3+8*ac);vinheta(T.a,.4);corte(T,t,0,60,.1)
def c_vigia(T,t,g):# 65.0 -> 66.75 : só a equipe se aproximar
    img4(T,'p_vigia',t,.5,.5,1.05,1.20,1.8,cx1=.56,cy1=.48);giroflex(T,g,.12,1.6)
def c_alarme(T,t,g):# 66.75 -> 68.35 : que ele começou a gritar
    img4(T,'p_grita',t,.5,.405,1.5,1.8,1.6,cx1=.5,cy1=.355);giroflex(T,g,.36,2.4);c=T.c;s=.7+.3*math.sin(t*40);treme5(T,int(9*s*math.sin(t*90)),int(7*s*math.cos(t*75)));letreiro(c,'ALARME LIGADO',W/2,970,170,VERM,(150,10,30),t=t-.22,rot=-2)
def c_melhor(T,t,g):# 68.35 -> 70.65 : só que aí vem a melhor parte
    filme(T,'loros',t,.3,2.4,1.,1.10,1.5,.52,.42)
def c_interro(T,t,g):# 70.65 -> 72.85 : na frente da polícia, o papagaio
    img4(T,'p_interro',t,.5,.5,1.04,1.26,2.3,cx1=.5,cy1=.50,rot=.5*math.sin(g*1.3));motas(T.c,g,16,(255,236,190),a=.4)
def c_fechou(T,t,g):# 72.85 -> 75.25 : fechou o bico
    img4(T,'p_calado',t,.5,.46,1.02,1.22,2.5,cx1=.5,cy1=.50);k=soco(t,.10,.06,.35);_zoom(T,k,W/2,H/2);letreiro(T.c,'FECHOU O BICO',W/2,970,200,t=t-.55,rot=-2)
def c_visitas(T,t,g):# 75.25 -> 78.45 : vários policiais passaram por lá (um balão por vez, no vão do meio, sem cobrir rosto)
    m=img4(T,'p_visitas',t,.5,.46,1.05,1.17,3.3,cx1=.5,cy1=.445);c=T.c
    for q0,q1,tx,al,bx in((1.10,1.72,'FALA, LORO!',(.252,.262),.295),(1.72,2.34,'E AÍ?',(.790,.275),.722),(2.34,9,'CURRUPACO?',(.414,.250),.507)):
        if q0<t<q1:u=t-q0;x,y=m(bx,.09);y=84;balao(c,x,y,base.larg(tx,76,'Bangers',0)+76,130,m(*al),u);u>.13 and texto(c,tx,x,y+28,76,ESC,'Bangers')
def c_nada(T,t,g):# 78.45 -> 80.05 : ele não disse nada
    fot(T,'lororosto',t,.46,.22,1.05,1.25,1.7,.46,.24);c=T.c;balao(c,430,330,560,250,(850,610),t-.22);u=t-.40
    for i in range(3):
        if u>i*.22:c.drawCircle(300+i*130,330-14*abs(math.sin(max(0,u-i*.22)*7))*math.exp(-(u-i*.22)*2),30,tin(ESC))
def c_encara(T,t,g):# 80.05 -> 83.0 : nem um loro. (e ele olha para a câmera, calado, e pisca uma vez)
    m=img4(T,'p_calado',t,.5,.42,1.25,1.75,3.0,cx1=.5,cy1=.38);k=r(t,1.62,1.74)*(1-r(t,1.86,2.02));c=T.c
    if k>0:
        for ol,(p0,p1),lado in(([(369,179),(390,197),(402,214),(411,224),(402,232),(390,234),(378,230),(369,222),(364,206),(365,188)],((369,179),(411,224)),-1),([(650,169),(657,189),(656,209),(649,222),(638,226),(622,227),(610,223),(618,208),(630,192),(640,178)],((650,169),(610,223)),1)):
            q=lambda x,y:P2(*m((x-43)/938,y/576));p=skia.Path();p.addPoly([q(*v) for v in ol],True);nx,ny=lado*abs(p1[1]-p0[1]),abs(p1[0]-p0[0]);n=math.hypot(nx,ny);d=mix(0,42,k);nx,ny=nx/n*d,ny/n*d;z=(m(1,0)[0]-m(0,0)[0])/938
            w=skia.Path();w.addPoly([q(*p0),q(*p1),q(p1[0]+nx,p1[1]+ny),q(p0[0]+nx,p0[1]+ny)],True);c.save();c.clipPath(p,True);c.drawPath(w,tin((104,112,160)));c.drawPath(w,tin(ESC,1,4*z));c.restore();c.drawPath(p,tin(ESC,1,3*z))
def c_famoso(T,t,g):# 83.0 -> 86.32 : é o único suspeito do brasil que ficou famoso porque falou
    c=T.c;mesa(c);k=entra(r(t,0,.22));e=mix(1.9,1.0,k)*(1+.05*r(t,.2,3.3));c.save();c.translate(W/2,540);c.rotate(mix(24,-3,k));c.scale(e,e);q=skia.Rect.MakeLTRB(-760,-470,760,490);c.drawRect(q.makeOffset(14,30),macio(ESC,.6,24));c.drawRect(q.makeOutset(9,9),tin(ESC));c.drawRect(q,tin((244,238,222)));texto(c,'O DIÁRIO DA MENTIRA',0,-352,122,ESC,'Bangers');c.drawLine(-720,-318,720,-318,tin(ESC,1,7));c.drawLine(-720,-302,720,-302,tin(ESC,1,3))
    f=skia.Rect.MakeLTRB(-720,-110,40,440);c.save();c.clipRect(f,True);foto_em('mn2',.44,.36,1.25)(c,f);c.restore();c.drawRect(f,tin(ESC,1,7));texto(c,'PAPAGAIO FALA DEMAIS E É PRESO',0,-172,124 if 0 else 118,(190,20,44),'Bangers');rg=np.random.default_rng(4)
    for i in range(13):
        yy=-84+i*41;w=640 if i%5!=4 else 380;c.drawRoundRect(skia.Rect.MakeXYWH(80,yy,w*rg.uniform(.94,1),17),6,6,tin((110,100,120),.55))
    c.restore();credito(c,KL,t);letreiro(c,'FAMOSO PORQUE FALOU',W/2,1005,150,t=t-2.30,rot=-2);b=t-.22;s=max(0,1-b/.3) if b>0 else 0;treme5(T,int(16*s*math.sin(t*80)),0);vinheta(T.a,.45);corte(T,t,0,60,.1)
def c_ficha(T,t,g):# 86.32 -> 92.0 : e quando prenderam, exerceu o direito de ficar calado
    c=T.c;z=1.0+.06*r(t,0,5.6);c.save();c.translate(W/2,540);c.scale(z,z);c.translate(-W/2,-540);mesa(c);k=entra(r(t,0,.20));e=mix(1.9,1.10,k);ficha6(c,W/2,520,'6',[('CRIME','ABRIU O BICO',t-.45),('SITUAÇÃO','FECHOU O BICO',t-1.75)],retrato=retrato_de('r_papagaio',430,14),rot=mix(12,-2,k),e=e,culpado=t-4.45,g=g);carimbao(c,'INOCENTE',1330,838,t-3.62,rot=-7,tam=170);c.restore();b=t-3.72;s=max(0,1-b/.3) if b>0 else 0;treme5(T,int(16*s*math.sin(t*80)),0);vinheta(T.a,.45);corte(T,t,0,60,.1)
def c_zoo(T,t,g):# 92.0 -> 94.30 : ele foi para o zoológico da cidade
    fot(T,'lorocasal',t,.52,.42,1.04,1.22,2.4,.56,.42);placa(T.c,'PAPAGAIO-VERDADEIRO',600,950,110,t-.55,rot=-2,sem=5)
def c_plano(T,t,g):# 94.30 -> 97.25 : e o plano era lindo: três meses aprendendo a voar
    img4(T,'p_voo',t,.5,.5,1.03,1.14,3.0);folhinha(T.c,'3',1690,300,.95,t-1.52,sub='MESES',rot=5);letreiro(T.c,'AULA DE VOO',W/2,900,190,t=t-2.2,rot=-2)
def c_solto(T,t,g):# 97.25 -> 99.0 : para depois ser solto
    fot(T,'lorovoa',t,.60,.52,1.10,1.02,1.9,.52,.50)
def c_boletim(T,t,g):# 99.0 -> 104.45 : ele sabia dar o alarme da casa inteira... e não sabia voar
    palco(T,g,'azul');c=T.c;k=volta(r(t,0,.30),1.3);z=1+.05*r(t,0,5.4);c.save();c.translate(W/2+190,mix(-700,545,k));c.rotate(-2+.6*math.sin(g*1.2));c.scale(z,z);q=skia.Rect.MakeLTRB(-600,-420,600,420);c.drawRoundRect(q.makeOffset(14,28),20,20,macio(ESC,.55,22));c.drawRoundRect(q.makeOutset(10,10),22,22,tin(ESC));c.drawRoundRect(q,14,14,tin((250,243,222)))
    for i in range(1,8):c.drawLine(-600,-230+i*88,600,-230+i*88,tin((120,150,220),.35,4))
    c.drawLine(-470,-420,-470,420,tin((230,80,90),.5,4));texto(c,'BOLETIM DO PAPAGAIO',30,-300,120,(58,30,120),'Bangers');c.drawLine(-560,-262,560,-262,tin(ESC,1,7))
    for tx,y,nota,co,q0,q1 in(('ALARME',-60,'10',(30,150,84),.55,1.62),('VOO',220,'0',(214,30,56),3.05,3.72)):
        if t>q0:texto(c,tx[:max(1,int(len(tx)*min(1,(t-q0)/.25)+.5))],-420,y+50,170,ESC,'Bangers','e')
        if t>q1:u=t-q1;e=mix(2.2,1,sai(r(u,0,.13)));c.save();c.translate(400,y);c.scale(e,e);c.rotate(-8);p=tin(co,1,15);c.drawOval(skia.Rect.MakeLTRB(-128,-108,128,108),p);texto(c,nota,0,66,190,co,'Bangers');c.restore()
    c.restore();b=math.sin(g*5);an=0
    if 3.0<t:an=9*math.exp(-(t-3.72)*2)*math.sin((t-3.72)*14)*(t>3.72)
    bicho(c,'r_papagaio',300,1040,640*(1+.012*b),0,rot=an);vinheta(T.a,.4);corte(T,t,0,60,.1);fecha_preto(T,t,5.15,5.5)
_AV=[]
def aves(c,m,t):
    """os três papagaios livres batem asa e vão embora pela janela"""
    if not _AV:
        for i,(x,y,w) in enumerate(json.load(open('/dev/shm/ep6/c/aves.json'))):_AV.append((skia.Image.fromarray(np.ascontiguousarray(np.load(f'/dev/shm/ep6/c/ave{i}.rgba.npy')),skia.ColorType.kRGBA_8888_ColorType,skia.AlphaType.kPremul_AlphaType),x,y,w))
    p=skia.Path();p.addPoly([P2(*m(x/994,y/576)) for x,y in((531,68),(869,20),(871,436),(533,419))],True);c.save();c.clipPath(p,True)
    for i,(im,x,y,w) in enumerate(_AV):
        f=math.sin(t*(9.5+i)+i*2.1);v=.014+.004*i;px,py=m(x+v*t+.004*math.sin(t*1.3+i),y-(.010+.005*(i==1))*t-.006*f);e=(m(w,0)[0]-m(0,0)[0])/im.width()*(1-.035*t);c.save();c.translate(px,py);c.rotate(2.5*math.sin(t*1.7+i));c.scale(e,e*(.80+.22*f));c.drawImage(im,-im.width()/2,-im.height()*.62,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear));c.restore()
    c.restore()
def c_preso(T,t,g):# 104.45 -> 110.54 : preso, ele já era. muito antes da polícia chegar
    m=img4(T,'p_gaiola',t,.52,.5,1.02,1.30,6.2,cx1=.414,cy1=.58);aves(T.c,m,t);motas(T.c,g,34,(255,240,190),a=.55);abre_preto(T,t,.5)
    k=entra(r(t,5.20,5.50))
    if k>0:grades(T.c,k);s=max(0,1-(t-5.5)/.3) if t>5.5 else 0;treme5(T,int(18*s*math.sin(t*80)),0)
_T=[(35.70,c_titulo),(37.55,c_mapa),(39.0,c_data),(41.15,c_viatura),(42.85,c_casa),(44.40,c_silencio),(46.0,c_dentro),(48.05,c_grito),(50.50,c_era),(51.45,c_real),(52.58,c_tres),(59.02,c_foi),(61.0,c_papel),(62.55,c_aula),(65.0,c_vigia),(66.75,c_alarme),(68.35,c_melhor),(70.65,c_interro),(72.85,c_fechou),(75.25,c_visitas),(78.45,c_nada),(80.05,c_encara),(83.0,c_famoso),(86.32,c_ficha),(92.0,c_zoo),(94.30,c_plano),(97.25,c_solto),(99.0,c_boletim),(104.45,c_preso),(110.54,None)]
CENAS=[(a,_T[i+1][0],f) for i,(a,f) in enumerate(_T[:-1])]
