"""Encerramento (567,45 a 614,32): placar, teste de verdade, e se for você?"""
from extra import *
from extra import _k,_eco,_rosto,_tela_busca,_u_,_v_,_celulas
from caso4 import _silhueta
NM=(('folego','FÔLEGO'),('ouvido','OUVIDO'),('rosto','ROSTO'))
KP0=[(0,dict(NEUTRO,te='aberta',mex=-110,mey=70,mer=200,td='punho',vira=.5,ox=.8,oy=-.7)),(1.3,_k(td='aberta',mdx=130,mdy=-130,mdr=20,cotd=-.4)),(2.4,_k(mdx=150,mdy=-150,crot=4)),(3.4,_k(mdx=165,mdy=-120,crot=8))]
def f_placar(T,t,g):# 567.45 -> 571.95
    palco(T,g,'roxo');c=T.c;desenha(c,ator('0pla',5,KP0,[(0,'y',-500)],semente=71)(t),330,1010,.95);tq=(1.41,2.35,3.75)
    if t<1.35:letreiro(c,'VAMOS AO PLACAR',W/2+200,560,190,t=t-.1,rot=-3,passo=.018,some=r(t,1.2,1.35))
    for i,(a,b) in enumerate(NM):
        u=t-tq[i]
        if u>0:casinha(c,760+i*400,mix(-240,470,elast(u,1.7,4.6)),1.75,a,b,corda=560,giro=math.sin(u*7)*9*math.exp(-u*1.6))
    if t>tq[2]+.1:placa(c,'QUANTOS VOCÊ FEZ?',1160,860,110,t-tq[2]-.15,sem=5,rot=-2)
    vinheta(T.a,.4);corte(T,t)
som(567.6,'estampa',-4)
for x in(568.86,569.8,571.2):som(x,'corda',-1)
CONF=np.random.default_rng(8).uniform(0,1,(110,6))
def confete(c,t,x=W/2,y=300):
    for a,b,d,e,f,h in CONF:
        px=x+(a-.5)*2300*min(1,t*1.6+.1)+60*math.sin(t*4+b*9);py=y-900*b*t+1100*t*t*.55-120*d+200*(d-.5);
        if py<H+40:c.save();c.translate(px,py);c.rotate(e*360+t*400*(f-.5));w=(.25+.75*abs(math.cos(t*7+h*9)))*34;c.drawRect(skia.Rect.MakeXYWH(-w/2,-12,w,24),tin([AMAR,VERM,CIANO,(120,250,160),(200,130,255),BRA][int(h*6)%6]));c.restore()
KZ0=[(0,dict(NEUTRO,te='aberta',td='aberta',mex=-140,mey=-150,mer=-20,mdx=140,mdy=-150,mdr=20,cote=.4,cotd=-.4,luz=1,lampy=-90,boca=.9)),(.5,_k(pisca=2)),(1.8,_k(pisca=0))]
def f_zero(T,t,g):# 571.95 -> 575.28 zero: parabéns, você é normal
    palco(T,g,'azul');c=T.c
    for i in(0,1,2):u=t-i*.75;P_=ator('0zer',5,KZ0,[(0,'y',-900),(.7,'y',-900),(1.4,'y',-900),(2.1,'y',-900)],semente=72)
    if t>1.1:raios(c,W/2+260,600,18,AMAR,.25,t*.5,1700,200)
    desenha(c,P_(t),400,1010,.95);letreiro(c,'0',1230,560,470,t=t-.05,rot=-3);letreiro(c,'PONTO',1230,740,170,BRA,t=t-.3,rot=-3)
    if t>1.1:placa(c,'PARABÉNS! VOCÊ É NORMAL',1230,930,104,t-1.15,sem=5,rot=-2);confete(c,t-1.1)
    vinheta(T.a,.35);corte(T,t);abala(T.a,soco(t,.05,.06))
som(572.0,'impacto',-2);som(573.15,'placa',-5);som(573.2,'festa',-2)
K1P=[(0,dict(PENSA,vira=.5,ox=.9,oy=-.1,abd=.6,luz=.2,lampy=0)),(.9,_k(luz=1,lampy=-60,se=-18))]
def f_um(T,t,g):# 575.28 -> 577.82
    palco(T,g,'roxo');c=T.c;desenha(c,ator('0um',4,K1P,semente=73)(t),420,1010,.95);letreiro(c,'1',1230,640,560,t=t-.08,rot=-3);placa(c,'TEM ALGUMA COISA AÍ...',1230,850,110,t-1.0,sem=6,rot=-2);vinheta(T.a,.45);corte(T,t)
som(575.36,'impacto',-3);som(576.3,'placa',-6)
K2P=[(0,dict(NEUTRO,te='aponta',mex=-20,mey=-60,mer=20,cote=.4,vira=0,abe=.55,abd=.55,se=14,sd=14,sae=12,sad=12,ox=.2)),(1.0,dict(te='voce',mex=-60,mey=-20,mer=-10,crot=8,abd=1.2,sd=-20))]
def f_dois(T,t,g):# 577.82 -> 580.28 dois: desconfia de você
    palco(T,g,'verm');c=T.c;z=1+.25*suave(r(t,.9,1.5));desenha(c,ator('0dois',4,K2P,semente=74)(t),460,1010+150*(z-1)*4,.95*z);letreiro(c,'2',1230,640,560,t=t-.08,rot=-3);placa(c,'DESCONFIA DE VOCÊ',1230,850,120,t-1.05,sem=4,rot=-2);vinheta(T.a,.5);corte(T,t)
som(577.92,'impacto',-3);som(578.95,'placa',-6)
def _telefone(c,x,y,e,rot,t):
    """telefone vermelho de mesa, tocando"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);p=skia.Path();p.moveTo(-190,150);p.cubicTo(-180,20,-120,-40,-80,-50);p.lineTo(80,-50);p.cubicTo(120,-40,180,20,190,150);p.close();c.drawPath(p,tin(ESC,1,26));c.drawPath(p,tin((226,30,50)));c.drawCircle(0,56,72,tin(ESC));c.drawCircle(0,56,60,tin(BRA));[c.drawCircle(math.cos(i*.628)*42,56+math.sin(i*.628)*42,9,tin(ESC)) for i in range(10)];c.drawCircle(0,56,20,tin(AMAR));c.save();c.translate(0,-96+abs(math.sin(t*34))*-18);c.rotate(math.sin(t*44)*5);h=une(grosso(seg((-150,0),(150,0)),44),oval(-168,20,62,44),oval(168,20,62,44));c.drawPath(h,tin(ESC,1,26));c.drawPath(h,tin((240,50,66)));c.drawPath(seg((-120,-8),(110,-8)),tin(BRA,.6,8));c.restore();c.restore()
K3P=[(0,dict(NEUTRO,vira=.5,ox=.9,oy=.2,te='aberta',td='aberta',mex=-130,mey=-70,mer=-30,mdx=130,mdy=-70,mdr=30,cote=.4,cotd=-.4,abe=1.35,abd=1.35,se=-20,sd=-20,boca=1,luz=1,lampy=-100))]
def f_tres(T,t,g):# 580.28 -> 583.52 três: a polícia de Londres liga
    c=T.c;s=math.sin(t*9);palco(T,g,'azul');vaza(T.a,(255,30,50) if s>0 else (30,90,255),.30*abs(s));letreiro(c,'3',420,420,430,t=t-.05,rot=-4)
    if t>.75:
        k=elast(t-.75,2.4,6);j=math.sin(t*50)*4 if int(t*2.2)%2==0 else 0;_telefone(c,1330+j,620,1.75*k,j,t if j else 0)
        for i in(-1,1):
            for q in range(3):
                if j:c.drawArc(skia.Rect.MakeLTRB(1330+i*(360+q*46)-60,300-60-q*20,1330+i*(360+q*46)+60,300+130+q*20),-60 if i>0 else 120,120,False,tin(AMAR,1-.25*q,14))
    desenha(c,ator('03',5,K3P,[(.8,'y',-800)],semente=75)(t),600,1030,.72);placa(c,'POLÍCIA DE LONDRES',1330,980,110,t-1.05,cor=(240,232,250),sem=6,rot=-2);vinheta(T.a,.45);corte(T,t)
som(580.4,'impacto',-2)
for x in(581.05,581.95,582.85):som(x,'telefone',-6)
def f_brinca(T,t,g):# 583.52 -> 585.0
    palco(T,g,'roxo');c=T.c;desenha(c,ator('0bri',3,[(0,dict(td='joia',te='joia',mex=-125,mey=-40,mer=-12,mdx=125,mdy=-40,mdr=12,cote=.4,cotd=-.4,pisca=1,luz=.6,lampy=-40,boca=.5))],[(0,'y',-500)],semente=76)(t),440,1010,.95);letreiro(c,'É SÓ',1230,450,230,BRA,t=t-.05,rot=-3);letreiro(c,'BRINCADEIRA',1230,680,220,t=t-.3,rot=-3,passo=.02);vinheta(T.a,.4);corte(T,t)
som(583.65,'pop',-4)
def _note(c,x,y,e,t):
    """notebook com um teste de rostos na tela"""
    c.save();c.translate(x,y);c.scale(e,e);q=skia.Rect.MakeLTRB(-470,-330,470,260);c.drawRoundRect(q.makeOutset(16,16),40,40,tin(ESC));c.drawRoundRect(q,28,28,tin((70,64,96)));s=skia.Rect.MakeLTRB(-440,-300,440,230);c.drawRect(s,tin((236,240,255)));c.drawRect(skia.Rect.MakeLTRB(-440,-300,440,-220),tin((110,60,220)));texto(c,'QUEM VOCÊ JÁ VIU?',0,-242,52,BRA,'Bangers');sel=int(t*1.6)%3
    for i in range(3):
        xx=-280+i*280;r_=skia.Rect.MakeXYWH(xx-115,-180,230,270);c.drawRoundRect(r_,18,18,tin(AMAR if i==sel else BRA));c.drawRoundRect(r_,18,18,tin(ESC,1,8 if i==sel else 5));co=((230,170,130),(150,96,70),(244,206,170))[i];c.save();c.clipRect(r_);c.drawPath(oval(xx,90,96,60),tin(((90,140,230),(230,90,90),(80,180,120))[i]));c.drawPath(oval(xx,-40,58,74),tin(ESC,1,9));c.drawPath(oval(xx,-40,58,74),tin(co));c.drawPath(oval(xx,-100,62,34 if i!=1 else 26),tin(((60,36,24),(20,16,20),(200,150,60))[i]));[c.drawCircle(xx+l*22,-40,6,tin(ESC)) for l in(-1,1)];c.drawPath(seg((xx-16,-2),(xx,4),(xx+16,-2)),tin(ESC,1,5));c.restore();c.drawCircle(xx,150,20,tin(ESC,1,6))
        if i==sel:c.drawCircle(xx,150,11,tin(VERM))
    b=skia.Path();b.moveTo(-600,340);b.lineTo(-500,262);b.lineTo(500,262);b.lineTo(600,340);b.close();c.drawPath(b,tin(ESC,1,30));c.drawPath(b,tin((150,144,180)));c.drawRoundRect(skia.Rect.MakeLTRB(-600,336,600,366),14,14,tin(ESC));c.restore()
def f_teste(T,t,g):# 585.0 -> 590.35 existe um teste de verdade
    palco(T,g,'azul');c=T.c;k=elast(t-.05,2.2,6);_note(c,1190,500,max(.01,k)*.92,t);desenha(c,ator('0tes',7,[(0,dict(NEUTRO,vira=.5,ox=.9,oy=-.1,td='aberta',mdx=140,mdy=-40,mdr=40,cotd=-.4)),(4.1,dict(td='aponta',mdx=100,mdy=150,mdr=176,cotd=.4,oy=.9,ox=.2,crot=6,luz=1,lampy=-70))],semente=77)(t),330,1010,.85)
    if t<2.1:placa(c,'UM TESTE DE VERDADE',1190,940,110,t-.8,sem=5,rot=-2)
    elif t<4.05:placa(c,'GRATUITO',720,940,110,t-2.15,cor=(120,250,160),sem=4,rot=-3);placa(c,'DE UMA UNIVERSIDADE',1430,945,86,t-2.9,cor=(240,232,250),sem=6,rot=2)
    else:
        letreiro(c,'NA DESCRIÇÃO',1130,960,190,t=t-4.15,rot=-2);y=1000+14*math.sin(t*9);p=skia.Path();p.moveTo(1780,y+50);p.lineTo(1690,y-40);p.lineTo(1745,y-40);p.lineTo(1745,y-170);p.lineTo(1815,y-170);p.lineTo(1815,y-40);p.lineTo(1870,y-40);p.close();c.drawPath(p,tin(ESC,1,26));c.drawPath(p,tin(VERM))
    vinheta(T.a,.4);corte(T,t)
som(585.1,'pop',-4);som(585.85,'placa',-6);som(587.2,'placa',-6);som(587.95,'placa',-7);som(589.2,'estampa',-4)
def f_repara(T,t,g):# 590.35 -> 591.86
    T.fundo((10,6,26));c=T.c;grad(c,(44,24,100),(8,5,22),True);letreiro(c,'REPARA NUMA COISA',W/2,H/2+60,210,BRA,t=t-.08,rot=-2,passo=.02);vinheta(T.a,.6);corte(T,t)
def f_jo(T,t,g):# 591.86 -> 594.78 a Jo levou mais de 60 anos
    m=camera(T,'fogao',.55,.36,1.20+.05*t,dx=20*math.sin(t*.6),dz=.05*t);c=T.c;placa(c,'JO',330,190,130,t-.1,cor=(240,232,250),sem=4,rot=-4);letreiro(c,'+ DE 60 ANOS',W/2,H-90,220,t=t-.85,rot=-3);vinheta(T.a,.55);corte(T,t)
som(592.8,'estampa',-6)
def f_osso(T,t,g):# 594.78 -> 597.32 o homem do osso precisou bater o carro
    m=camera(T,'batida',.5,.5,1.22-.06*t,dx=24*math.sin(t*.7),dz=.05*t);c=T.c;letreiro(c,'PRECISOU BATER O CARRO',W/2,H-90,150,t=t-.85,rot=-2,passo=.016);vinheta(T.a,.55);corte(T,t)
som(594.82,'batida_carro',-9)
def f_iguais(T,t,g):# 597.32 -> 599.42 achavam que eram iguais a todo mundo
    palco(T,g,'azul');c=T.c
    for l,y in enumerate((430,690,950)):
        for i in range(9):bonequinho(c,170+i*200+(40 if l==1 else 0),y+4*math.sin(t*4+i+l),1.05,(170,190,235),t-.02*i-.05*l)
    letreiro(c,'IGUAIS A TODO MUNDO',W/2,H/2+60,190,t=t-.5,rot=-3,passo=.018);vinheta(T.a,.5);corte(T,t)
som(597.95,'estampa',-6)
def f_espelho(T,t,g):# 599.42 -> 602.82 vai que tem alguma coisa em você que ninguém nunca mediu
    e=suave(t/3.4);m=camera(T,'espelho',mix(.5,HER[0],.5*e),mix(.5,HER[1],.4*e),1.04+.28*e,dx=20*math.sin(t*.6),dz=.12*e);c=T.c;x,y=m(*HER);q=.5+.5*math.sin(t*5);c.drawCircle(x,y,560,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(x,y),560,[skia.Color(255,214,60,int((40+50*q)*r(t,.8,1.6))),skia.Color(255,190,30,0)])))
    if t>1.5:letreiro(c,'E SE FOR VOCÊ?',W/2,H-90,210,t=t-1.55,rot=-3)
    vinheta(T.a,.5);corte(T,t)
HER=(.5,.4)
som(600.4,'inspira',-6);som(601.0,'impacto',-4)
def f_comenta(T,t,g):# 602.82 -> 605.6 conta nos comentários: quantos pontos
    palco(T,g,'roxo');c=T.c;k=elast(t-.02,2.2,6);c.save();c.translate(1190,430);c.scale(max(.01,k),max(.01,k));q=skia.Rect.MakeLTRB(-640,-190,640,190);p=skia.Path();p.moveTo(-430,170);p.lineTo(-520,300);p.lineTo(-290,180);p.close();c.drawPath(p,tin(ESC,1,30));c.drawRoundRect(q.makeOutset(15,15),60,60,tin(ESC));c.drawRoundRect(q,46,46,tin(BRA));c.drawPath(p,tin(BRA));c.drawCircle(-510,-60,66,tin((110,60,220)));_ic(c,-510,-60);txt='eu fiz      pontos';n=int(lim((t-.5)/.9)*len(txt));f=fonte(92,'Outfit');s=txt[:n];c.drawString(s,-400,-28,f,tin(ESC));w=f.measureText(s)
    if int(t*3)%2==0:c.drawRect(skia.Rect.MakeXYWH(-396+w,-104,8,100),tin(ESC))
    if t>1.35:letreiro(c,str(int(t*7)%4),-400+f.measureText('eu fiz  ')+22,-18,130,VERM,(170,10,40),rot=0,t=9,fundo=None,borda=BRA)
    c.drawRoundRect(skia.Rect.MakeLTRB(300,60,600,150),45,45,tin((230,20,40)));texto(c,'COMENTAR',450,122,50,BRA,'Bangers');c.restore();desenha(c,ator('0com',4,[(0,dict(NEUTRO,vira=.5,ox=.9,oy=-.4,td='aponta',mdx=140,mdy=-60,mdr=60,cotd=.4,boca=.4)),(1.3,_k(pisca=1,boca=0))],[(0,'y',-400)],semente=78)(t),340,1010,.88);letreiro(c,'0, 1, 2 OU 3?',1190,900,210,t=t-1.45,rot=-3);vinheta(T.a,.4);corte(T,t)
def _ic(c,x,y):c.drawCircle(x,y-16,22,tin(BRA));p=skia.Path();p.addArc(skia.Rect.MakeLTRB(x-38,y+12,x+38,y+80),180,180);c.drawPath(p,tin(BRA))
som(602.9,'pop',-3);som(604.35,'estampa',-5)
for i in range(9):som(603.35+i*.1,'clique',-8)
SEIS=(('OSSO',(250,240,214)),('SEM DOR',(255,130,120)),('OLFATO',(200,150,255)),('FÔLEGO',CIANO),('ECO',AMAR),('ROSTOS',(120,250,160)))
def _seis(c,i,x,y,e,t):
    c.save();c.translate(x,y);c.scale(e,e);n,co=SEIS[i];q=skia.Rect.MakeLTRB(-150,-165,150,165);c.drawRoundRect(q.makeOffset(10,14),30,30,tin(ESC,.7));c.drawRoundRect(q.makeOutset(11,11),38,38,tin(ESC));c.drawRoundRect(q,28,28,tin((64,34,140)));reticula(c,-145,-160,200,150,BRA,.14,20);L=tin(co,1,15)
    if n=='OSSO':osso_(c,0,-30,200,-30,e=.9)
    elif n=='SEM DOR':c.drawPath(grosso(seg((-60,30),(60,-90)),62),tin(ESC,1,12));c.drawPath(grosso(seg((-60,30),(0,-30)),50),tin(VERM));c.drawPath(grosso(seg((0,-30),(60,-90)),50),tin(BRA));_risco(c)
    elif n=='OLFATO':p=skia.Path();p.moveTo(10,-120);p.cubicTo(0,-60,-60,-20,-56,14);p.cubicTo(-50,46,-10,34,0,24);p.cubicTo(20,44,60,40,52,6);c.drawPath(p,L);[c.drawPath(seg((-90+i_*24,50),(-80+i_*24,20)),tin(co,.6,8)) for i_ in(0,7)]
    elif n=='FÔLEGO':icone(c,'folego',0,-30,1.25,co)
    elif n=='ECO':icone(c,'ouvido',0,-30,1.25,co)
    else:icone(c,'rosto',0,-30,1.25,co)
    texto(c,n,0,132,58,co,'Bangers');c.restore()
def _risco(c):c.drawLine(-84,-104,84,48,tin(ESC,1,30));c.drawLine(-84,-104,84,48,tin(AMAR,1,16))
def f_qual(T,t,g):# 605.6 -> 608.25 qual dos seis, já sabendo o preço?
    palco(T,g,'verm');c=T.c;sel=int(t*7)%6
    for i in range(6):
        x=W/2+(i%3-1)*430;y=330+(i//3)*400;u=t-i*.06
        if u>0:
            on=i==sel;_seis(c,i,x,y,elast(u,2.8,8)*(1.14 if on else .98),t)
            if on:c.drawRoundRect(skia.Rect.MakeLTRB(x-188,y-204,x+188,y+204),44,44,tin(AMAR,1,12))
    if t<1.4:letreiro(c,'QUAL?',W/2,610,250,t=t-.35,rot=-4,some=r(t,1.25,1.4))
    else:placa(c,'JÁ SABENDO O PREÇO',W/2,H-70,120,t-1.45,sem=5,rot=-2)
    vinheta(T.a,.4);corte(T,t)
for i in range(6):som(605.62+i*.06,'pop2',-8)
som(605.95,'estampa',-5);som(607.05,'placa',-5)
KX=[(0,dict(NEUTRO,te='aberta',mex=-130,mey=-140,mer=-10,cote=.4,boca=.8,luz=.4)),(.25,_k(mer=20)),(.45,_k(mer=-20)),(.65,_k(mer=20)),(.85,_k(mer=-20)),(1.2,dict(APONTA,boca=0,vira=0,ox=0,oy=0,luz=1,lampy=-110))]
def f_fim(T,t,g):# 608.25 -> 614.32 os seis e o sétimo lugar: o seu
    e=suave(t/6);tv=609.7-608.25;camera(T,'herois',.5,.5,1.16-.12*e,dx=22*math.sin(t*.5),dz=.10*e);c=T.c;raios(c,W/2,H*.95,20,AMAR,.13,t*.25)
    k=sai(r(t,tv,tv+.35))
    if k>0:# silhueta com interrogação, na frente dos seis
        x,y=W/2,H*.70;q=.5+.5*math.sin(t*5);c.drawCircle(x,y-120,620*k,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(x,y-120),620*k,[skia.Color(255,240,150,int(200+40*q)),skia.Color(255,206,20,0)])));_silhueta(c,x,y+110,2.05*k,(70,30,170),AMAR,cabelo=False);letreiro(c,'?',x,y-120,330*k,t=9,rot=4*math.sin(t*3)) if k>.3 else None;letreiro(c,'VOCÊ TEM UM?',W/2,H-60,190,BRA,t=t-tv-.45,rot=-2)
    desenha(c,ator('0fim',8,KX,[(1.2,'y',-700)],semente=79)(t),300,1040,.72)
    if t<tv+.1:letreiro(c,'ATÉ A PRÓXIMA!',W/2+150,330,220,t=t-.1,rot=-3,some=r(t,tv-.1,tv+.1))
    else:placa(c,'PARECE MENTIRA',1500,130,96,t-tv-1.1,sem=5,rot=-2)
    vinheta(T.a,.45);corte(T,t);abala(T.a,soco(t,tv+.02,.05));escurece(T,r(t,5.35,6.0))
som(608.35,'pop',-4);som(609.7,'impacto',-1);som(609.75,'lampada',-4);som(610.2,'estampa',-6)
CENAS0=[(567.45,f_placar),(571.95,f_zero),(575.28,f_um),(577.82,f_dois),(580.28,f_tres),(583.52,f_brinca),(585.0,f_teste),(590.35,f_repara),(591.86,f_jo),(594.78,f_osso),(597.32,f_iguais),(599.42,f_espelho),(602.82,f_comenta),(605.6,f_qual),(608.25,f_fim)]
