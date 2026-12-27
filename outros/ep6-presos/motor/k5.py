"""Caso 5: o gato de Arapiraca (tempos da narração completa, voz-ep.json)."""
from aux6 import *
def x_data(T,t,g,m,d):
    motas(T.c,g,18,(255,236,180),a=.4);folhinha(T.c,('30','31'),1530,400,1.12,t-.10,sub='DEZEMBRO',vira=entra(r(t,1.55,2.1)),rot=-4);letreiro(T.c,'2012',1530,850,200,t=t-.55,rot=-3)
def x_nada(T,t,g,m,d):motas(T.c,g,18,(255,236,180),a=.4)
def x_normal(T,t,g,m,d):
    motas(T.c,g,18,(255,236,180),a=.35);letreiro(T.c,'NORMAL',W/2,200,220,BRA,t=t-.05,rot=-2)
def x_quad(T,t,g,m,d):
    c=T.c;letreiro(c,'QUADRADO?',W/2,975,220,t=t-2.35,rot=-2);bate(T,t,2.35,9)
def x_fita(T,t,g,m,d):
    x,y=m(.44,.74);laco(T.c,x,y,360,290,t-1.55,cor=AMAR);placa(T.c,'FITA NO CORPO TODO',1330,180,110,t-1.75,rot=2,sem=4)
IT=[(1.65,'SERRAS','serra',(275,280),1.1,-8),(2.83,'BROCAS DE CONCRETO','broca',(290,760),1.1,10),(4.95,'CELULAR','celular',(960,190),1.0,6),(6.18,'CARREGADOR','carregador',(1665,250),1.0,-4),(7.27,'3 BATERIAS','bateria',(1665,740),1.05,4)]
def _pacote(t):return W/2-20,640
def c_raiox(T,t,g,d):
    """133.70 -> 142.55 : debaixo da fita... (o gato anda no lugar, o raio-X acende e cada objeto sai com o nome)"""
    c=T.c;fundo_rx(c,g);z=1+.05*r(t,0,d);c.save();c.translate(W/2,560);c.scale(z,z);c.translate(-W/2,-560);k=suave(r(t,.75,1.15));b=6*abs(math.sin(t*6.2));bicho_rx(c,'r_gatolado',W/2-20,900-b,600,k,rot=1.2*math.sin(t*6.2));c.drawOval(skia.Rect.MakeLTRB(620,884,1300,930),macio((70,170,255),.25,16))
    if .7<t<1.25:x=mix(480,1440,r(t,.7,1.25));c.drawRect(skia.Rect.MakeLTRB(x-7,120,x+7,960),macio((190,240,255),.95,7))
    px,py=_pacote(t)
    for q0,nome,ic,(x,y),e,ro in IT:
        u=t-q0
        if u<=0:continue
        s=volta(r(u,0,.34),1.6);X,Y=mix(px,x,s),mix(py,y,s);a=min(1,u*8);L=skia.Path();L.moveTo(px,py);L.quadTo((px+X)/2,(py+Y)/2-60,X,Y);c.drawPath(L,tin(RXC,.35*a,5));icone(c,ic,X,Y+5*math.sin(g*2+q0),e*mix(.3,1,s),ro+2*math.sin(g*1.6+q0),a)
        if u>.16:
            tm=58;w=base.larg(nome,tm,'Bangers',0)/2+26;yy=Y+(150 if ic!='celular' else 0);xx=X+(0 if ic!='celular' else 235)
            if ic=='celular':yy-=10
            al=r(u,.16,.28);c.drawRoundRect(skia.Rect.MakeLTRB(xx-w,yy-44,xx+w,yy+34),14,14,tin((8,20,52),.92*al));c.drawRoundRect(skia.Rect.MakeLTRB(xx-w,yy-44,xx+w,yy+34),14,14,tin(RXC,al,4));texto(c,nome,xx,yy+18,tm,BRA,'Bangers',a=al)
    c.restore()
def x_mais(T,t,g,m,d):
    c=T.c;t<1.5 and letreiro(c,'CARTÃO DE MEMÓRIA',W/2,970,160,BRA,t=t-.12,rot=-2);letreiro(c,'+ 1 FONE DE OUVIDO',W/2,970,180,t=t-1.55,rot=-2)
def x_fone(T,t,g,m,d):
    c=T.c
    for i in range(5):
        u=(t*.55+i/5)%1;x=[260,480,1500,1700,1380][i];y=820-620*u;e=1+.2*math.sin(t*4+i);c.save();c.translate(x+30*math.sin(t*2.4+i),y);c.rotate(12*math.sin(t*3+i));c.scale(e,e);a=math.sin(math.pi*u)
        for w,co in((20,ESC),(9,AMAR)):c.drawLine(24,-10,24,-100,tin(co,a,w));c.drawLine(24,-100,64,-80,tin(co,a,w));c.drawOval(skia.Rect.MakeLTRB(-24,-26,26,12),tin(co,a,w))
        c.drawOval(skia.Rect.MakeLTRB(-24,-26,26,12),tin(AMAR,a));c.restore()
def x_qualquer(T,t,g,m,d):letreiro(T.c,'NÃO ERA UM GATO QUALQUER',W/2,930,140,BRA,t=t-.12,rot=-2)
def x_cela(T,t,g,m,d):
    motas(T.c,g,20,(190,210,255),a=.35);placa(T.c,'CRIADO PELOS PRESOS',W/2,960,130,t-1.75,rot=-2,sem=6)
def x_visita(T,t,g,m,d):placa(T.c,'DIA DE VISITA',1400,180,120,t-.75,rot=2,sem=5);motas(T.c,g,14,(255,226,150),a=.35)
def c_monta(T,t,g,d):
    """158.62 -> 160.90 : montou a encomenda e soltou"""
    c=T.c;b=5*abs(math.sin(t*7))*(t>1.25);x=W/2+(entra(r(t,1.45,2.28))*1500);c.drawOval(skia.Rect.MakeLTRB(x-330,900,x+330,955),macio((8,2,20),.6,12));c.save();s=1+.05*math.exp(-max(0,t-.62)*9)*math.sin(max(0,t-.62)*34);bicho(c,'r_gatolado',x,930-b,690*s,0,rot=1.5*math.sin(t*7)*(t>1.25));selo_(c,'ENCOMENDA',x-30,640,t-.55,cor=(214,40,60),rot=-7,tam=96);c.restore();letreiro(c,'...E SOLTOU',W/2,200,170,BRA,t=t-1.15,rot=-2)
def x_faz(T,t,g,m,d):motas(T.c,g,20,(255,210,140),a=.4)
def x_casa(T,t,g,m,d):letreiro(T.c,'VOLTOU PRA CASA',W/2,970,190,t=t-.10,rot=-2)
KD=[(0,dict(NEUTRO,te='punho',td='segura',mex=-110,mey=70,mer=190,mdx=120,mdy=-60,mdr=20,ox=.6,vira=.3,se=-6,sd=6)),(1.1,dict(PENSA,ox=-.6,oy=-.3)),(2.3,dict(NEUTRO,te='aberta',td='aberta',mex=-150,mey=-20,mer=-40,mdx=150,mdy=-20,mdr=40,se=-14,sd=-14,abe=1.15,abd=1.15,boca=.3))]
def c_dono(T,t,g,d):
    """165.42 -> 169.75 : agora a polícia precisava descobrir quem era o dono da entrega"""
    c=T.c;z=1+.05*r(t,0,d);c.save();c.translate(W/2,560);c.scale(z,z);c.translate(-W/2,-560);parede(c);p=ator('k5dono',d,KD,[(2.25,'y',-420)],semente=71)(t);delegado(c,p,560,1040,.98)
    k=volta(r(t,.35,.65),1.3);c.save();c.translate(1330,mix(-500,500,k));c.rotate(3+1.2*math.sin(g*1.3));q=skia.Rect.MakeLTRB(-400,-300,400,300);c.drawRect(q.makeOffset(12,24),macio(ESC,.5,18));c.drawRoundRect(q.makeOutset(10,10),12,12,tin(ESC));c.drawRoundRect(q,8,8,tin((226,190,132)));c.drawLine(-400,-120,400,-120,tin((190,150,96),1,60));c.drawLine(-400,-120,400,-120,tin(BRA,.18,40));texto(c,'DE:',-350,40,120,ESC,'Bangers','e');texto(c,'PARA: PRESÍDIO',-350,210,104,ESC,'Bangers','e');c.drawLine(-170,46,340,46,tin(ESC,1,8))
    if t>1.6:e=mix(2,1,sai(r(t,1.6,1.75)));c.save();c.translate(90,14);c.scale(e,e);texto(c,'???',0,20,150,VERM,'Bangers');c.restore()
    c.restore();c.restore()
def c_250(T,t,g,d):
    """169.75 -> 173.40 : mais de 250 presos, todos suspeitos"""
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,560),1200,[skia.Color(150,120,226),skia.Color(66,44,128)])));z=1.0+.07*r(t,0,d);c.save();c.translate(W/2,520);c.scale(z,z);c.translate(-W/2,-520);multidao(c,25,10,72,76,92,int(250*suave(r(t,.02,1.1))),.60);c.restore()
    if t<2.2:letreiro(c,'+ DE 250 PRESOS',W/2,985,190,t=t-.55,rot=-2)
    else:
        lx=W/2+640*math.sin((t-2.2)*2.2);c.save();lens=skia.Path();lens.addCircle(lx,400,190);c.clipPath(lens,True);c.drawPaint(tin((255,226,120),.55));c.restore();c.drawCircle(lx,400,190,tin(ESC,1,34));c.drawCircle(lx,400,190,tin((210,216,232),1,16));c.drawLine(lx+136,536,lx+260,690,tin(ESC,1,62));c.drawLine(lx+140,540,lx+256,684,tin((170,104,60),1,38));letreiro(c,'TODOS SUSPEITOS',W/2,985,190,VERM,(150,10,30),t=t-2.24,rot=-2)
def x_vidro(T,t,g,m,d):
    c=T.c;letreiro(c,'A ÚNICA TESTEMUNHA',W/2,975,160,t=t-.45,rot=-2)
def x_col(T,t,g,m,d):
    for q in(.35,.95,1.35,2.0):pisca_(T,t-q,.55,.10)
def x_quote(T,t,g,m,d):
    c=T.c;citacao(c,['VAI SER DIFÍCIL DESCOBRIR','O RESPONSÁVEL, PORQUE...'],W/2,820,100,t-.05,'porta-voz do presídio') if t<2.5 else citacao(c,['...O GATO NÃO FALA.'],W/2,850,170,t-2.5,'porta-voz do presídio',.035)
def x_encara(T,t,g,m,d):pass
def _ficha_(c,x,quem,nome,t,sinal,g,rot):
    if t<=0:return
    k=volta(r(t,0,.30),1.3);c.save();c.translate(x,mix(-600,480,k));c.rotate(rot+.6*math.sin(g*1.3+x));q=skia.Rect.MakeLTRB(-370,-360,370,360);c.drawRect(q.makeOffset(12,24),macio(ESC,.5,18));c.drawRoundRect(q.makeOutset(28,28),14,14,tin(ESC));c.drawRoundRect(q.makeOutset(20,20),10,10,tin((252,248,236)));c.save();c.clipRect(q,True);c.drawRect(q,tin((206,198,228)))
    for i in range(12):yy=q.bottom()-90-i*56;c.drawLine(q.left(),yy,q.right(),yy,tin((70,52,120),.65 if i%2==0 else .3,4))
    bicho(c,quem,0,270,540,0);c.drawRect(skia.Rect.MakeLTRB(-370,264,370,360),tin((34,24,60)));texto(c,nome,0,342,84,BRA,'Bangers');c.restore();c.drawRect(q,tin(ESC,1,7));c.restore()
def c_falam(T,t,g,d):
    """185.15 -> 187.70 : o que fala não abriu o bico"""
    c=T.c;z=1+.05*r(t,0,d);c.save();c.translate(W/2,540);c.scale(z,z);c.translate(-W/2,-540);raios(c,W/2,560,18,(255,226,90),.14,g*.3);_ficha_(c,W/2,'r_papagaio','O QUE FALA',t-.10,0,g,-2);selo_(c,'NÃO ABRIU O BICO',W/2,830,t-1.35,cor=(214,40,60),rot=-4,tam=130);c.restore()
def x_mesa(T,t,g,m,d):placa(T.c,'O QUE NÃO FALA',560,170,120,t-.35,rot=-2,sem=4);t>1.6 and letreiro(T.c,'SEM DEPOIMENTO',W/2,985,170,t=t-2.0,rot=-2)
def x_vet(T,t,g,m,d):placa(T.c,'BEM CUIDADO',470,960,130,t-.95,rot=2,sem=5)
_L=[(110.5417,titulo_(5,'O ENTREGADOR',230)),(112.20,fto('gatofoto','gato',(.52,.16,1.9,1.25,.5,.3))),(114.35,mapa_('mapa5',(-50,-25),(-38,-9),520,1700,{'Brazil':1},(-36.66,-9.75),'ARAPIRACA',sub='Alagoas',lx=470,ly=850)),(116.30,des('data5','e_portao',(.66,.52,1.36,1.46),x_data)),(119.45,des('portao','e_portao',(.45,.56,1.05,1.3,.5,.6),x_nada)),(123.00,des('normal','e_portao',(.52,.68,1.75,1.95,.56,.68),x_normal)),(125.55,des('quadrado','e_quadrado',(.5,.5,1.04,1.32,.5,.58),x_quad)),(130.25,fto('fita','gato',(.5,.32,1.3,1.75,.46,.70),x_fita)),
(133.75,pal('raiox5',c_raiox,None)),(142.50,fto('mais5','serras',(.45,.5,1.1,1.35,.4,.46),x_mais)),(145.20,des('fone5','e_fone',(.5,.5,1.05,1.2,.5,.45),x_fone,rot=0)),(148.25,fto('qualquer','gato',(.54,.14,2.1,1.8,.52,.18),x_qualquer)),(149.85,des('cela5','e_cela',(.5,.5,1.35,1.05),x_cela)),(154.60,des('visita5','e_visita',(.5,.5,1.02,1.1,.5,.45),x_visita)),(158.60,pal('monta5',c_monta,'roxo')),(160.90,des('faz5','e_volta',(.5,.5,1.05,1.2,.5,.58),x_faz)),(163.95,des('casa5','e_volta',(.5,.6,1.45,1.6,.5,.45),x_casa)),(165.42,pal('dono5',c_dono,None)),(169.75,pal('c250',c_250,None)),(173.40,des('vidro5','e_vidro',(.5,.5,1.05,1.22,.5,.52),x_vidro)),(176.55,des('coletiva5','e_coletiva',(.5,.5,1.05,1.2,.5,.48),x_col)),(179.05,des('quote5','e_coletiva',(.5,.47,1.28,1.40,.5,.485),x_quote)),(183.15,fto('encara5','gato',(.53,.17,1.7,2.35,.55,.12),x_encara)),(185.15,pal('falam5',c_falam,'azul')),(187.70,des('mesa5','e_mesa',(.5,.5,1.05,1.24,.5,.5),x_mesa)),(191.42,des('vet5','e_vet',(.5,.5,1.05,1.2,.5,.48),x_vet)),
(193.55,ficha_fim('ficha5','5',[('CRIME','ENTREGA SEM NOTA FISCAL',.45),('DECLAROU','MIAU',1.7)],retrato_de('r_gato',440,10),3.9,2.9)),(200.0,None)]
CENAS=fecha(_L)
