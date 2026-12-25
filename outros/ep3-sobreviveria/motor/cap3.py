"""Caso 3 — O mar (José Salvador Alvarenga, 2012 a 2014) com o placar do meio do vídeo. 340,64 a 459,19."""
from mais import *
from mais import _varal,_VX
from mais import _qrs
AG=(60,190,230);_G=globals()
def ondas(c,t,y0=640,cores=((40,150,200),(24,116,176),(12,80,140),(6,50,104)),amp=26,passo=120):
    """mar de desenho em camadas"""
    for k,co in enumerate(cores):
        y=y0+k*passo;p=skia.Path();p.moveTo(-20,H+20);p.lineTo(-20,y)
        for x in range(-20,W+41,20):p.lineTo(x,y+amp*math.sin(x*.0062*(1+.12*k)+t*(1.1+.25*k)+k*1.7)+amp*.45*math.sin(x*.017-t*1.6+k))
        p.lineTo(W+20,H+20);p.close();c.drawPath(p,tin(ESC,1,12));c.drawPath(p,tin(co))
        q=skia.Path();on=False
        for x in range(-20,W+41,20):
            yy=y+16+amp*math.sin(x*.0062*(1+.12*k)+t*(1.1+.25*k)+k*1.7)+amp*.45*math.sin(x*.017-t*1.6+k)
            if (x//20+k*5+int(t*2))%14<6:(q.lineTo if on else q.moveTo)(x,yy);on=True
            else:on=False
        c.drawPath(q,tin(BRA,.55,6))
def barquinho(c,x,y,e,rot=0,homens=2):
    """o barco aberto, com motor, visto de lado; (x,y) na linha d'água"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);cas=skia.Path();cas.moveTo(-250,-54);cas.lineTo(210,-54);cas.quadTo(262,-66,300,-92);cas.quadTo(276,20,190,46);cas.lineTo(-226,46);cas.close();mt=skia.Path();mt.addRoundRect(skia.Rect.MakeLTRB(-306,-116,-246,-50),12,12);ha=seg((-276,-50),(-282,66))
    for i in range(homens):
        X=-130+i*230;ro=((130,140,150),(206,60,60))[i];b=skia.Path();b.addRoundRect(skia.Rect.MakeLTRB(X-34,-140,X+34,-40),22,22);k=oval(X,-172,30,34);cb=oval(X,-190,33,24);u=une(b,k,cb);c.drawPath(u,tin(ESC,1,16));c.drawPath(b,tin(ro));c.drawPath(k,tin((190,128,88)));c.drawPath(cb,tin((30,22,22)))
        if i==0:c.drawPath(oval(X+4,-150,24,17),tin((30,22,22)))
    c.drawPath(ha,tin(ESC,1,34));c.drawPath(ha,tin((90,94,110),1,16));c.drawPath(mt,tin(ESC,1,18));c.drawPath(mt,tin((60,66,84)));c.drawPath(cas,tin(ESC,1,24));c.drawPath(cas,tin((244,246,250)));c.save();c.clipPath(cas,True);c.drawRect(skia.Rect.MakeLTRB(-320,-20,320,2),tin((40,130,210)));c.drawRect(skia.Rect.MakeLTRB(-320,22,320,60),tin((190,200,214)));c.restore();c.restore()
# ---------------------------------------------------------------- placar do meio
def c3_placar(T,t,g):
    palco(T,g,'azul');c=T.c;luz=[1,1,1,1,.75+.25*math.sin(g*9) if int(g*3)%4 else .3,0];_varal(c,t,g,luz,ys=250);P=ator('placar',4,[(0,dict(NEUTRO,te='punho',td='aberta',mdx=150,mdy=-120,mdr=20,cotd=-.4,vira=.2,ox=.6,oy=-1,luz=.6)),(1.0,dict(ox=-.6,vira=-.2,te='aberta',mex=-150,mey=-120,mer=-20,cote=.4,td='punho',mdx=60,mdy=130,mdr=172)),(2.0,dict(ox=0,oy=0,vira=0,crot=9,te='voce',mex=-70,mey=30,mer=0,mez=1.35))],[(0,'y',-300)],semente=40,pisca=False);desenha(c,P(t),950,1040,.82);t>.10 and placa(c,'METADE DO VÍDEO',420,860,104,t-.1,rot=-4,sem=6);t>1.55 and letreiro(c,'QUANTAS ACESAS?',1480,880,112,CIANO,t=t-1.6,rot=4);vinheta(T.a,.4);t<.2 and flash(T.a,.5*(1-t/.2))
som(340.75,'placa',-1);som(342.3,'pop',0)
def c3_botao(T,t,g):
    palco(T,g,'verm');c=T.c;tp=346.95-343.98;ap=math.sin(math.pi*lim((t-tp)/.35)) if t>tp else 0;feito=t>tp+.18
    if feito:raios(c,1240,790,16,AMAR,.5*(1-r(t,tp+.18,tp+.7)),t,1500,420)
    P=ator('botao3',4.6,[(0,dict(NEUTRO,vira=.4,ox=.8,oy=0,te='punho')),(1.2,dict(td='aponta',mdx=150,mdy=-90,mdr=70,cotd=-.4,mdz=1.2,crot=8)),(tp-.35,dict(mdx=90,mdy=-190,mdr=60)),(tp,dict(mdx=205,mdy=-10,mdr=98)),(tp+.45,dict(mdx=150,mdy=-150,mdr=10,td='joia',pisca=1,luz=1,lampy=-50,vira=0,ox=0))],[(0,'y',-240),(tp+.45,'y',-300)],semente=41,pisca=False);desenha(c,P(t),520,1030,.98)
    lampada(c,1240,300,.95,1,rot=5*math.sin(g*2),t=g) if t>.3 else None;t>.3 and letreiro(c,'UMA JÁ BASTA',1240,560,120,BRA,t=t-.35,rot=-2);botao(c,'INSCRITO!' if feito else 'INSCREVER-SE',1240,790,760,210,(40,170,90) if feito else (230,40,50),t-.9,ap,rot=-2,tam=130)
    vinheta(T.a,.4);corte(T,t,0,60,.1)
som(344.9,'pop',-1);som(346.95,'cliquao',2);som(347.15,'certo',-1);som(344.3,'lampada',-2)
# ---------------------------------------------------------------- o caso
def c3_titulo(T,t,g):
    c=T.c;grad(c,(250,150,70),(250,214,140));c.drawCircle(1420,560,190,tin((255,244,200)));ondas(c,g,650);titulo(T,t,3,'O MAR',cor=CIANO,cn=AMAR,cn2=(255,140,0),tam=300);vinheta(T.a,.5);corte(T,t,90,120,.12);abala(T.a,soco(t,.06,.08),*treme(t,.06,18))
som(348.35,'impacto',0);som(348.3,'mar_',1)
def c3_lancha(T,t,g):real(T,'lancha',t,.3,1,1.04,1.12,2.2,cy=.6);c=T.c;t>.10 and letreiro(c,'2012',420,930,250,CIANO,t=t-.12,rot=-4)
som(349.6,'mar_',0);som(349.7,'estampa',-3)
def c3_parte(T,t,g):
    m=camera(T,'parte3',.5,.52,1.05+.12*suave(t/2.4),dx=20-16*t,dy=6*math.sin(t*1.6),dz=.09*t);c=T.c
    if t<2.35:placa(c,'JOSÉ SALVADOR ALVARENGA',1130,960,104,t-.15,cor=CIANO,rot=-2,sem=6,alvo=m(.42,.52));t>1.35 and placa(c,'MÉXICO',1560,220,140,t-1.4,rot=-4,sem=5)
    vinheta(T.a,.45);corte(T,t,0,60,.1)
J3,E3=(.40,.27),(.575,.28)
som(351.2,'placa',-1);som(352.6,'placa',-3)
def c3_dia(T,t,g):
    c=T.c;grad(c,(90,190,240),(210,240,255));c.drawCircle(1500,250,120,tin((255,240,170)));ondas(c,g,650);barquinho(c,mix(560,840,t/2),640+16*math.sin(g*1.6),1.0,3*math.sin(g*1.3));folhinha(c,'1',1400,420,1.35,t-.25,sub='DIA',rot=5);t>.9 and placa(c,'E POUQUINHO',1400,760,110,t-.95,rot=-3,sem=8);vinheta(T.a,.4);corte(T,t,0,60,.1)
som(354.5,'papel',-2);som(355.2,'placa',-3)
def c3_rapaz(T,t,g):
    k=suave(t/2.6);m=camera(T,'parte3',mix(.5,E3[0],.7),.52,1.5+.14*k,dx=-16+20*k,dy=6*math.sin(t*1.6),dz=.07*k);c=T.c;t>1.62 and placa(c,'EZEQUIEL',480,900,160,t-1.65,cor=AMAR,rot=-4,sem=5,alvo=m(*E3));vinheta(T.a,.5);corte(T,t,0,60,.1)
som(358.0,'placa',-1)
def c3_tempestade(T,t,g):
    k=suave(t/1.8);m=camera(T,'tempestade3',.5,.52,1.06+.16*k,dx=-30+50*k,dy=24*math.sin(t*2),dz=.12*k,rot=-3+4*k,brilho=.95);c=T.c;chuva(c,g,230,24,a=.5);clarao(T,t-.30,.6,.4);raio_t(c,t-.30,1560,-40,1480,430,31,22,.5);vinheta(T.a,.6);corte(T,t,90,90,.12);abala(T.a,1,*treme(t,.32,20,.5))
som(359.5,'trovao_perto',1);som(359.2,'mar_bravo',2)
def c3_cinco(T,t,g):
    real(T,'temporal',t,2.,1.3,1.05,1.12,1.3,cx=.25);tinge(T,(110,130,170),.6);c=T.c;chuva(c,g,200,24,a=.5);j=min(5,1+int(max(0,t-.05)/.19));folhinha(c,str(j),W/2,540,1.7,t+.1,sub='DIA' if j<2 else 'DIAS',rot=-3+3*math.sin(t*30)*(t<1));abala(T.a,1,*treme(t%.19 if t<1 else 9,0,6,.15))
for i in range(5):som(360.72+i*.19,'papel',-2+i*.4)
def c3_motor(T,t,g):
    m=camera(T,'motor3',.5,.5,1.05+.10*suave(t/2.1),dx=16-14*t,dy=12*math.sin(t*2.2),dz=.08*t,rot=1.5*math.sin(t*1.8));c=T.c;x,y=m(*M3);chuva(c,g,170,20,a=.45)
    for i in range(7):f=(t*.7+i/7)%1;c.drawCircle(x+60*f+40*math.sin(i+t*2)+140*f*f,y-330*f,34+90*f,tin((30,30,40),.40*(1-f)))
    t>.35 and carimbo(c,'MOTOR',480,300,t-.4,-8,tam=130);t>1.25 and carimbo(c,'RÁDIO',1440,840,t-1.3,6,tam=130);vinheta(T.a,.55);corte(T,t,0,60,.1);abala(T.a,1,*treme(t,.4 if t<1.3 else 1.3,14,.3))
M3=(.235,.34)
som(362.2,'carimbo',0);som(363.1,'carimbo',0);som(361.8,'motor_morre',0)
def c3_barco(T,t,g):
    m=camera(T,'barco',.50,.52,1.08+.10*suave(t/4),dx=16*math.sin(t*.6),dy=9*math.sin(t*1.3),dz=.06*t/2,rot=1.2*math.sin(t*1.1));c=T.c;A,B_=m(*B3[0]),m(*B3[1]);k=sai(r(t,.5,1.1));y=max(A[1],B_[1])+48
    if k>0:
        x1=mix(A[0],B_[0],k)
        for w,co in((26,ESC),(12,AMAR)):c.drawLine(A[0],y,x1,y,tin(co,1,w));c.drawLine(A[0],y-34,A[0],y+34,tin(co,1,w));c.drawLine(x1,y-34,x1,y+34,tin(co,1,w))
        t>.75 and letreiro(c,'7 METROS',(A[0]+B_[0])/2,y+116,124,t=t-.8,rot=-2)
    for i,(tx,q) in enumerate((('SEM TETO',1.68),('SEM VELA',2.48),('SEM REMO',3.10))):t>q and placa(c,tx,350,170+i*165,110,t-q,cor=(CIANO,BRA,VERM)[i],letra=(ESC,ESC,BRA)[i],rot=(-3,2,-2)[i],sem=5+i)
    vinheta(T.a,.45);corte(T,t,0,60,.1)
B3=((.245,.78),(.735,.78))
for a in(365.55,366.35,366.95):som(a,'placa',-2)
som(364.6,'baquinho',-1)
def c3_buscas(T,t,g):
    real(T,'marescuro',t,1.,1,1.04,1.12,2.2);c=T.c;x=mix(-300,W+500,t/2.3);k=1-r(t,1.0,1.8)
    p=skia.Path();p.moveTo(x-40,-20);p.lineTo(x-420,H+20);p.lineTo(x+240,H+20);p.close();q=tin((255,246,190),.34*k);q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,40));c.drawPath(p,q)
    t>.15 and placa(c,'BUSCAS',560,480,190,t-.2,cor=BRA,rot=-3,sem=5);t>1.25 and carimbo(c,'2 DIAS E PAROU',1160,760,t-1.3,-5,tam=130)
som(368.1,'helice',-4);som(369.25,'carimbo',1)
def c3_deriva(T,t,g):# a corrente leva o barco para o meio do Pacífico
    u=suave(r(t,.4,3.3));lo=mix(-93.5,-125,u);la=mix(15.2,11,u);on=mapa(T,t,(-97,17),(mix(-97,-140,u),mix(17,8,u)),mix(1500,760,suave(r(t,.2,3))),mix(1500,760,suave(r(t,.2,3))),{'Mexico':1},cor=(12,40,90),dur=.01);c=T.c
    for j in range(26):# corrente do Pacífico
        l=-(100+((j*17+t*26)%90));b=2+((j*7)%19);x0,y0,z0=on(l,b);x1,y1,z1=on(l-3.4,b-.3);z0>.1 and c.drawLine(x0,y0,x1,y1,tin(BRA,.55,6))
    x,y,z=on(lo,la);e=mix(.34,.17,suave(r(t,.2,3)));barquinho(c,x,y,e,6*math.sin(g*2));t>1.9 and letreiro(c,'OCEANO PACÍFICO',W/2,970,150,CIANO,t=t-1.95,rot=-2,passo=.016)
som(370.4,'mar_',1);som(372.2,'placa',-4)
def c3_sede(T,t,g):
    m=camera(T,'sede3',.5,.45,1.05+.16*suave(t/2.3),dx=12-10*t,dz=.09*t);c=T.c;halo(c,W/2,60,1100,(255,240,170),.35+.06*math.sin(g*3));t>.15 and t<1.0 and letreiro(c,'NÃO CHOVE',1370,880,190,CIANO,t=t-.18,rot=-2);t>1.0 and letreiro(c,'A GARGANTA FECHA',1290,930,140,AMAR,t=t-1.05,rot=-2);vinheta(T.a,.5);corte(T,t,0,60,.1)
    q=T.a[...,:3];hh=H//2;yy=np.arange(H,dtype=np.float32)[:,None]+np.zeros((1,W),np.float32);xx=np.arange(W,dtype=np.float32)[None]+3.2*np.sin(yy*.03+g*6);q[:]=cv2.remap(q,xx.astype(np.float32),yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)# ar quente que treme
som(374.3,'baquinho',-1);som(375.3,'baquinho',0)
def c3_agua(T,t,g):# a câmera sobe e o barco vira um pontinho
    c=T.c;k=suave(r(t,.1,3.2));grad(c,(20,120,180),(10,70,140));e=mix(1.0,.05,k)
    for i in range(150):
        rg=np.random.default_rng(i);x,y=rg.uniform(-W,W)/max(.12,e*1.0)*.5,rg.uniform(-H,H)/max(.12,e)*.5;X,Y=W/2+x*e*2,H/2+y*e*2;L=(60+50*math.sin(g*1.5+i))*max(.35,e*1.4)
        if -80<X<W+80 and -40<Y<H+40:p=skia.Path();p.moveTo(X-L,Y);p.quadTo(X-L*.5,Y-L*.28,X,Y);p.quadTo(X+L*.5,Y+L*.28,X+L,Y);c.drawPath(p,tin((150,226,250),.5,max(3,9*e+2)))
    c.save();c.translate(W/2,H/2);c.rotate(-24+10*math.sin(g*.7));c.scale(e*1.2,e*1.2);b=skia.Path();b.moveTo(-300,-90);b.lineTo(150,-90);b.quadTo(270,-70,340,0);b.quadTo(270,70,150,90);b.lineTo(-300,90);b.close();c.drawPath(b,tin(ESC,1,34));c.drawPath(b,tin((244,246,250)));b2=skia.Path();b2.moveTo(-262,-56);b2.lineTo(130,-56);b2.quadTo(220,-44,264,0);b2.quadTo(220,44,130,56);b2.lineTo(-262,56);b2.close();c.drawPath(b2,tin((150,170,190)));c.drawRect(skia.Rect.MakeLTRB(-110,-60,-70,60),tin((214,222,230)));c.drawRect(skia.Rect.MakeLTRB(70,-60,110,60),tin((214,222,230)))
    for X,ro in((-180,(130,140,150)),(20,(206,60,60))):c.drawPath(oval(X,0,36,60),tin(ESC,1,14));c.drawPath(oval(X,0,36,60),tin(ro));c.drawCircle(X,0,32,tin(ESC));c.drawCircle(X,0,26,tin((30,22,22)))
    c.drawRect(skia.Rect.MakeLTRB(-352,-30,-296,30),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-344,-22,-300,22),tin((60,66,84)));c.restore()
    t<1.9 and t>.2 and letreiro(c,'ÁGUA POR TODO LADO',W/2,190,150,BRA,t=t-.22,rot=-2,passo=.014);t>2.0 and letreiro(c,'E NENHUMA PARA BEBER',W/2,960,140,t=t-2.05,rot=-2,passo=.014);vinheta(T.a,.55);corte(T,t,0,60,.1)
som(376.6,'mar_',0);som(378.6,'baquinho',-1)
def _fA3(T,m):
    g=_fA3.g;c=T.c;rg=np.random.default_rng(3)
    for i in range(16):x,y=rg.uniform(0,W),rg.uniform(H*.45,H*.8);a=(math.sin(g*3+i*1.9)+1)/2;c.drawLine(x-18*a,y,x+18*a,y,tin(BRA,.8*a,5));c.drawLine(x,y-18*a,x,y+18*a,tin(BRA,.8*a,5))
_fA3.g=0
A3=dict(n='opa3',cx=.5,fx=_fA3,rot='UM GOLINHO DO MAR',tl=.75,x=960,tam=130,t2=94);B3_=dict(n='opb3',cx=.5,rot='SANGUE DE TARTARUGA',tl=4.05,t2=88)
def c3_opcoes(T,t,g):_fA3.g=g;opcoes(T,t,g,A3,B3_,383.22-380.0,385.65-380.0,ta=1.15)
som(381.2,'selo',0);som(381.9,'placa',-2);som(383.25,'selo',1);som(384.1,'placa',-2);som(385.25,'estampa',-3)
for i in range(5):som(385.65+i,'tique',2)
def c3_certa(T,t,g):_fA3.g=g;certa(T,t,g,A3,B3_,-1,tv=.12)
som(390.45,'impacto',-3);som(390.85,'certo',0)
def copo(c,x,y,e,rot=0,tampa=True):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);p=skia.Path();p.moveTo(-70,-90);p.lineTo(70,-90);p.lineTo(52,90);p.lineTo(-52,90);p.close();c.drawPath(p,tin(ESC,1,24));c.drawPath(p,tin((236,240,250)));c.drawPath(p,tin((200,210,226),1,5));q=skia.Path();q.addRoundRect(skia.Rect.MakeLTRB(-84,-112,84,-80),14,14);tampa and (c.drawPath(q,tin(ESC,1,16)),c.drawPath(q,tin((120,200,120))));c.drawPath(seg((-40,-60),(-30,60)),tin(BRA,1,12));c.restore()
def c3_careta(T,t,g):# cheira o copo tampado e faz careta
    tc=.72
    def fr(c,o):x,y=o['mao0'];copo(c,x-6,y-40,.95,-6)
    fala(T,t,g,'verde' if False else 'azul','careta',[(0,dict(NEUTRO,te='segura',mex=-70,mey=-10,mer=-4,cote=.4,vira=-.2,ox=-.5,oy=.6,luz=.3)),(tc,dict(mex=-150,mey=60,verm=0,abe=.25,abd=.25,se=16,sd=16,casq=-.5,bigesc=1.35,bigrot=10,crot=14,cx=36,td='aberta',mdx=130,mdy=-60,mdr=40,cotd=-.4,boca=.0,luz=0))],[(tc,'cx',260),(tc,'bigrot',300)],e=1.05,linhas=(('EU SEI.',1480,380,190,BRA,.08,5),('ECA!',400,430,270,(120,220,90),tc+.05,-8)),sem=42,dur=3,frente=fr)
som(391.75,'pop',-1);som(392.4,'boing',-2)
def c3_sal(T,t,g):# a conta: um copo entra, sai mais do que entrou
    c=T.c;palco(T,g,'azul');b1,b2=395.95-393.5,397.3-393.5
    def copao(x,nivel,cor,t0,rot_,sal=0):
        k=elast(t-t0,2.5,7)
        if k<=.01:return
        c.save();c.translate(x,560);c.scale(k,k);p=skia.Path();p.moveTo(-170,-230);p.lineTo(170,-230);p.lineTo(130,230);p.lineTo(-130,230);p.close();c.drawPath(p,tin(ESC,1,34));c.drawPath(p,tin((226,240,252)));c.save();c.clipPath(p,True);y=230-440*nivel;q=skia.Path();q.moveTo(-200,240);q.lineTo(-200,y)
        for i in range(21):q.lineTo(-200+i*20,y+7*math.sin(i*.7+g*4))
        q.lineTo(200,240);q.close();c.drawPath(q,tin(cor));rg=np.random.default_rng(4)
        for i in range(sal):x_,y_=rg.uniform(-104,104),rg.uniform(min(y+30,190),215);c.save();c.translate(x_,y_+4*math.sin(g*2+i));c.rotate(i*37+g*20);c.drawRect(skia.Rect.MakeLTRB(-13,-13,13,13),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-9,-9,9,9),tin(BRA));c.restore()
        c.drawRect(skia.Rect.MakeLTRB(-140,-210,-112,200),tin(BRA,.5));c.restore();c.drawPath(p,tin(ESC,1,9));c.restore()
    sai_=suave(r(t,b2,b2+.9));copao(480,.62,(50,170,210),.05,0,int(26*suave(r(t,.6,1.5))));placa(c,'ENTRA',480,900,130,t-.2,cor=CIANO,rot=-3,sem=5)
    t<b1 and t>.9 and letreiro(c,'SAL',1300,560,340,BRA,t=t-.95,rot=5)
    if t>b1:copao(1440,mix(.05,.95,suave(r(t,b1+.2,b2+.9))),(236,206,70),b1,0,int(26*r(t,b1+.4,b2)));placa(c,'SAI',1440,900,130,t-b1-.1,rot=3,sem=7);letreiro(c,'SAI MAIS',W/2,300,190,VERM,cor2=(170,10,40),t=t-b2-.4,rot=-3)
    vinheta(T.a,.4);corte(T,t,0,60,.1)
som(394.6,'papel',-3);som(393.7,'enche',0);som(396.0,'pop',0);som(396.3,'enche',1);som(397.75,'estampa',-2)
def c3_maissede(T,t,g):
    tb=1.05;fala(T,t,g,'verm','sede',[(0,dict(NEUTRO,te='segura',mex=-40,mey=-70,mer=20,cote=.5,boca=.3,luz=.3,vira=-.1)),(tb,dict(te='aberta',td='aberta',mex=-120,mey=40,mer=-80,mdx=120,mdy=40,mdr=80,boca=.9,abe=.45,abd=.45,se=-18,sd=-18,casq=-.8,cesc=.92,luz=0,verm=.22,crot=-8,bigrot=-14))],[(tb,'cy',160)],e=1.05,linhas=(('BEBEU',380,420,190,CIANO,.10,-6),('MAIS SEDE',1480,440,190,AMAR,tb,5)),sem=43,dur=3,frente=lambda c,o:copo(c,o['mao0'][0]-6,o['mao0'][1]-40,.9,40,False) if t<tb else None)
som(398.9,'pop',-1);som(399.8,'expira',-4)
def c3_chuva(T,t,g):
    b=2.25;m=camera(T,'chuva3',mix(.46,.55,suave(t/2.2)),.5,1.06+.10*suave(t/2.2),dx=16-14*t,dy=8*math.sin(t*1.8),dz=.08*t) if t<b else camera(T,'chuva3',.5,.76,1.62-.08*(t-b),dx=-20+20*(t-b),dy=6*math.sin(t*1.8),dz=.05);c=T.c;chuva(c,g,210,8,a=.55);pingos(c,g,H*.70,H,20,a=.5);t<b and t>.35 and letreiro(c,'CHUVA!',400,260,230,CIANO,t=t-.4,rot=-5);t>b+.3 and placa(c,'GARRAFAS DO LIXO',W/2,190,126,t-b-.35,rot=-2,sem=6);vinheta(T.a,.4);corte(T,t if t<b else t-b,0,60,.1)
som(401.0,'chuva_',1);som(401.45,'estampa',-2);som(403.55,'placa',-3);som(403.2,'garrafa',0)
def c3_ave(T,t,g):
    tp=1.55;k=entra(r(t,tp-.2,tp));m=camera(T,'ave3',.5,.5,1.05+.10*suave(t/1.5)+.12*k,dx=10-9*t,dz=.08*t);c=T.c;t>.10 and t<.95 and placa(c,'PEIXE CRU',1400,230,130,t-.12,cor=CIANO,rot=-4,sem=5);t>.95 and placa(c,'E PÁSSARO',1400,230,130,t-.98,rot=-4,sem=6)
    if t>tp:raios(c,*m(.73,.55),14,BRA,.5*(1-r(t,tp,tp+.5)),t,1500,260);letreiro(c,'NA MÃO!',1420,930,210,t=t-tp,rot=-5)
    vinheta(T.a,.4);corte(T,t,0,60,.1);abala(T.a,1,*treme(t,tp,16,.3))
som(405.35,'placa',-3);som(406.2,'placa',-3);som(406.78,'folha',2);som(406.8,'baquinho',1)
def c3_navioreal(T,t,g):real(T,'navioreal',t,1.,1,1.05,1.14,1.5,cx=.3)
som(407.7,'navio_apito',0)
def c3_navio(T,t,g):
    k=suave(t/2.4);b=1.1;m=camera(T,'navio3',mix(.45,.62,k),mix(.45,.60,k),1.10+.22*k,dx=-30+50*k,dy=6*math.sin(t*1.4),dz=.09*k);c=T.c;x,y=m(*(NF if t<b else NE))
    if t<b:
        t>.4 and placa(c,'FOGO',420,900,150,t-.45,cor=(255,140,30),rot=-4,sem=5);c.drawLine(x,y+26,x+10,y-70,tin(ESC,1,17));c.drawLine(x,y+22,x+9,y-66,tin((150,92,44),1,9));t>.45 and (halo(c,x+10,y-120,260,(255,170,60),.6),chamas(c,x+10,y-62,.26,g))
    else:u=t-b;placa(c,'ESPELHO',440,900,150,u-.15,cor=CIANO,rot=-4,sem=6);s=abs(math.sin(u*6));halo(c,x,y,330*s,(255,255,220),.9);[c.drawLine(x+math.cos(a)*30,y+math.sin(a)*30,x+math.cos(a)*(90+190*s),y+math.sin(a)*(90+190*s),tin(BRA,s,9)) for a in [i*math.pi/4+.3 for i in range(8)]]
    vinheta(T.a,.5);corte(T,t,0,60,.1)
N3=(.775,.78);NF,NE=(.811,.645),(.761,.636)
som(409.75,'fosforo',1);som(410.65,'lampada',0);som(409.75,'placa',-4);som(410.6,'placa',-4)
def c3_ninguem(T,t,g):
    m=camera(T,'navio3',N3[0]-.05,N3[1]-.05,1.75-.12*t,dx=10*t,brilho=.62);c=T.c;letreiro(c,'NINGUÉM VIU.',W/2,300,230,BRA,t=t-.12,rot=0);vinheta(T.a,.8);corte(T,t,0,60,.1)
som(411.85,'baquinho',1)
def c3_ezequiel(T,t,g):# respeito: mar parado, a camiseta dobrada, música some
    T_=415.0-412.75;m=camera(T,'sozinho3',.5,.5,1.12-.05*suave(t/5),dx=10*math.sin(t*.35),dy=5*math.sin(t*.8),dz=.04*t/5,brilho=.92) if t<5.35 else camera(T,'sozinho3',.50,.62,1.22+.05*(t-5.35)/3,dx=8*math.sin(t*.35),dy=5*math.sin(t*.8),brilho=.86);c=T.c
    if t<2.0:letreiro(c,'QUATRO MESES DEPOIS',W/2,250,120,BRA,t=t-.25,rot=0,some=r(t,1.7,2.0))
    if t>5.9:letreiro(c,'SOZINHO.',W/2,985,160,BRA,t=t-5.95,rot=0,passo=.05)
    vinheta(T.a,.75);t<.35 and escurece(T,1-t/.35);t>8.3 and escurece(T,.75*r(t,8.3,8.75),(8,8,34))
S3=(.68,.67)
som(413.0,'mar_calmo',1);som(416.6,'mar_calmo',1);som(419.9,'mar_calmo',0)
_TL=(424.08,424.94,425.84,427.05,428.10);_NL=(1,2,5,10,15)
@functools.lru_cache(1)
def _lx():
    q=[(960,250)];rg=np.random.default_rng(2)
    for j,n in((0,5),(1,5),(2,5)):q+=[(300+330*i+(80 if j%2 else 0),220+j*215) for i in range(n)]
    return q[1:]
def c3_luas(T,t,g):# uma lua por batida
    c=T.c;grad(c,(14,14,52),(40,40,110));rg=np.random.default_rng(8)
    for i in range(120):c.drawCircle(float(rg.uniform(0,W)),float(rg.uniform(0,820)),float(rg.uniform(1,3.2)),tin(BRA,.3+.4*abs(math.sin(g*1.3+i))))
    n=0
    for a,b in zip(_TL,_NL):
        if g>=a:n=b;ult=a
    if n:
        feitas={1:0,2:1,5:2,10:5,15:10}[n];L=_lx()
        for i in range(n):x,y=L[i];q=g-ult-(i-feitas)*.075 if i>=feitas else 9;k=elast(q,2.8,7);k>.01 and lua(c,x,y,74*k)
    y0=850;ondas(c,g*.6,y0,((22,40,96),(14,28,76),(8,18,56)),12,70);barquinho(c,960,y0+34+5*math.sin(g),.42,2*math.sin(g*.8),1)
    if n:s=soco(g,ult,.18,.3);c.save();c.translate(1660,930);c.scale(s,s);letreiro(c,str(n),0,60,300,AMAR if n<15 else BRA,t=9,rot=-3);c.restore()
    t<2.4 and t>.7 and placa(c,'O CALENDÁRIO DELE',W/2,430,120,t-.75,cor=BRA,rot=-2,sem=6);vinheta(T.a,.6);t<.4 and escurece(T,1-t/.4,(8,8,34));n==15 and abala(T.a,1,*treme(g,_TL[4],10,.3))
for i,a in enumerate(_TL):som(a,'lua_',-3+i);
som(428.1,'impacto',-4)
def c3_ilha(T,t,g):
    k=suave(t/3.2);m=camera(T,'ilha3',mix(.49,.60,k),mix(.5,I3[1],k*.6),1.05+.30*k,dx=20-16*t,dy=8*math.sin(t*1.5),dz=.10*k);c=T.c;halo(c,*m(*I3),700,(255,250,200),.22);t>2.05 and letreiro(c,'UMA ILHA!',W/2,970,230,t=t-2.08,rot=-3);vinheta(T.a,.4);corte(T,t,0,60,.1);t<.4 and escurece(T,1-t/.4,(8,8,34))
I3=(.71,.36)
som(431.55,'certo',-1);som(429.9,'gaivota',0)
def c3_nada(T,t,g):m=camera(T,'nada3',.5,mix(.62,.40,suave(t/1.7)),1.22,dx=8*math.sin(t*3),dz=.08*t);c=T.c;vinheta(T.a,.35);corte(T,t,90,90,.12);t>.45 and letreiro(c,'E NADOU',420,300,200,CIANO,t=t-.5,rot=-5)
som(432.95,'mergulho',1);som(433.6,'bracada',0)
def c3_praiareal(T,t,g):real(T,'coqueiros',t,1.5,1,1.05,1.12,1.5)
def c3_marshall(T,t,g):# o mapa do caminho
    u=suave(r(t,.15,1.9));on=mapa(T,t,(-140,10),(-141,10),760,700,{'Mexico':1,'Marshall Is.':1},arco=((-93.5,15.2),(168.9,4.6),u),cor=(12,40,90),dur=.4);c=T.c;x,y,z=on(-93.5,15.2);placa(c,'MÉXICO',1600,300,110,t-.1,cor=AMAR,rot=3,sem=5,alvo=(x,y));x,y,z=on(168.9,4.6);t>1.2 and placa(c,'ILHAS MARSHALL',430,300,110,t-1.25,cor=CIANO,rot=-3,sem=6,alvo=(x,y));t>1.7 and letreiro(c,'+ DE 8.000 KM',W/2,985,160,BRA,t=t-1.75,rot=-2)
som(436.0,'corre_regua',-5);som(437.2,'placa',-2);som(437.7,'impacto',-3)
def c3_praia(T,t,g):
    b1,b2=440.45-438.05,441.95-438.05
    if t<b1:m=camera(T,'praia3',.43,.43,1.16+.08*t/2,dx=10-9*t,dz=.07*t)
    elif t<b2:m=camera(T,'praia3',P3[0],P3[1]-.03,2.0+.05*(t-b1),dx=6*math.sin(t*9))
    else:m=camera(T,'praia3',.5,.5,1.05+.08*(t-b2)/2,dx=12-9*(t-b2),dz=.07*(t-b2))
    c=T.c
    if t<b1:t>1.2 and placa(c,'E UMA FACA',1400,900,130,t-1.25,cor=BRA,rot=-4,sem=6)
    elif t<b2:letreiro(c,'¡ESTOY VIVO!' if False else '¡AYUDA!',1430,320,240,VERM,cor2=(170,10,40),t=t-b1-.05,rot=6,treme=4)
    else:
        for i,(x,y) in enumerate(((.70,.18),(.86,.16))):X,Y=m(x,y);letreiro(c,'?',X,max(190,Y),200,AMAR if i else CIANO,t=t-b2-.35-i*.3,rot=-8+16*i)
    vinheta(T.a,.4);corte(T,t if t<b1 else t-b1 if t<b2 else t-b2,0,60,.1)
P3=(.40,.42)
som(439.4,'metalzinho',-3);som(440.55,'susto',1);som(442.35,'pop',0);som(442.65,'pop2',0)
def c3_438(T,t,g):
    b=1.62;c=T.c
    if t<b:
        n=int(438*suave(r(t,.05,.85)));grad(c,(20,110,170),(6,30,80));ondas(c,g,780,amp=20);s=soco(t,.86,.16,.35);c.save();c.translate(W/2,560);c.scale(s,s);letreiro(c,str(n),0,60,560,AMAR,t=9 if t>.05 else .02,rot=-3);c.restore();letreiro(c,'DIAS NO MAR',W/2,860,190,BRA,t=t-.9,rot=-2);vinheta(T.a,.5);corte(T,t,0,60,.1);abala(T.a,1,*treme(t,.86,20,.35));return
    u=t-b;V['jose'](T,.3+u,1,1,mix(1.0,1.05,u/2),nit=.2);credito(c,CR['jose'],u);placa(c,'ELE, NA CHEGADA',W/2,980,100,u-.3,cor=CIANO,rot=-2,sem=6);vinheta(T.a,.4);corte(T,u,0,60,.1)
for i in range(8):som(444.6+i*.1,'tique',-3)
som(445.42,'impacto',1);som(446.5,'camera',1)
def c3_mentira(T,t,g):real(T,'joseconves',t,.1,1,1.03,1.1,2.,cy=.3);c=T.c;t>.7 and carimbo(c,'MENTIRA?',1300,820,t-.75,-7,tam=150)
som(448.1,'carimbo',1)
def c3_registro(T,t,g):# o papel que provava o sumiço
    c=T.c;palco(T,g,'azul');k=sai(r(t,0,.3));c.save();c.translate(860,mix(1500,560,k));c.rotate(-4);q=skia.Rect.MakeLTRB(-420,-450,420,450);c.drawRect(q.makeOffset(16,22),tin(ESC,.6));c.drawRect(q.makeOutset(10,10),tin(ESC));c.drawRect(q,tin((248,242,222)));letreiro(c,'BARCO SUMIDO',0,-300,120,ESC,cor2=ESC,borda=(248,242,222),rot=0,t=9,fundo=None)
    c.drawRect(skia.Rect.MakeLTRB(-360,-250,360,60),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-352,-242,352,52),tin((150,206,230)));c.save();c.clipRect(skia.Rect.MakeLTRB(-352,-242,352,52));c.drawRect(skia.Rect.MakeLTRB(-352,-40,352,52),tin((40,120,180)));barquinho(c,0,-30,.72,-2,0);c.restore()
    for i in range(4):c.drawLine(-350,130+i*62,(300,340,240,330)[i],130+i*62,tin((140,130,120),.8,14))
    c.restore();t>1.1 and carimbo(c,'NOV. 2012',1180,860,t-1.15,-9,tam=140);t>1.5 and placa(c,'REGISTRADO NO MÉXICO',1480,470,84,t-1.55,cor=AMAR,rot=3,sem=7);vinheta(T.a,.4);corte(T,t,90,60,.1)
som(449.1,'papel',1);som(450.2,'carimbo',1);som(450.6,'placa',-3)
def c3_ciencia(T,t,g):m=camera(T,'cientista3',.5,.5,1.05+.14*suave(t/2.5),dx=16-13*t,dz=.08*t);c=T.c;motas(c,g,30,(140,220,255));t>.6 and placa(c,'VENTO + CORRENTE',W/2,960,130,t-.65,cor=CIANO,rot=-2,sem=6);vinheta(T.a,.55);corte(T,t,0,60,.1)
som(452.7,'placa',-2)
def c3_simula(T,t,g):# mil barquinhos de computador derivando
    on=mapa(T,t,(-150,8),(-152,8),800,760,{'Mexico':1,'Marshall Is.':1},cor=(6,24,60),dur=.4);c=T.c;rg=np.random.default_rng(6);u=suave(r(t,.0,2.3))
    for i in range(170):
        v=rg.uniform(.80,1.08);d=u*v;lo=-93.5-d*(98+rg.normal(0,6));la=15.2-d*(9+rg.normal(0,3.4))+5*math.sin(d*3+rg.uniform(0,2))*d+rg.normal(0,.5);x,y,z=on(lo,la)
        if z>.05:c.drawCircle(x,y,9,tin(ESC,.8));c.drawCircle(x,y,6,tin(AMAR))
    x,y,z=on(168.9,4.6);t>1.7 and [c.drawCircle(x,y,40+34*((t*1.4+k)%1)*2,tin(CIANO,1-((t*1.4+k)%1),9)) for k in(0,.5)];t>1.75 and placa(c,'BEM PERTO DALI',520,900,130,t-1.8,cor=CIANO,rot=-3,sem=6,alvo=(x,y))
    t<1.6 and placa(c,'SIMULAÇÃO',430,220,110,t-.1,cor=BRA,rot=-3,sem=5)
som(454.8,'corre_regua',-6);som(456.5,'certo',-3);som(454.7,'placa',-4)
def c3_ponte(T,t,g):# a lua do mar vira a janela do avião
    c=T.c;grad(c,(14,14,52),(40,40,110));rg=np.random.default_rng(8)
    for i in range(120):c.drawCircle(float(rg.uniform(0,W)),float(rg.uniform(0,H)),float(rg.uniform(1,3.2)),tin(BRA,.3+.4*abs(math.sin(g*1.3+i))))
    k=suave(r(t,.15,.95));R=mix(120,300,k);lua(c,W/2,H/2,R,a=1);w=mix(1500,250,k);h=mix(1300,370,k);p=skia.Path();p.addRect(skia.Rect.MakeLTRB(-50,-50,W+50,H+50));q=skia.Path();q.addRoundRect(skia.Rect.MakeLTRB(W/2-w,H/2-h,W/2+w,H/2+h),w*.8,w*.8);p.addPath(q);p.setFillType(skia.PathFillType.kEvenOdd);c.drawPath(p,tin((206,206,196)));c.drawPath(q,tin(ESC,1,30));c.drawPath(q,tin((168,168,160),1,14));vinheta(T.a,.6);corte(T,t,0,60,.1)
som(458.2,'metalzinho',-6);som(458.0,'aviao_dentro',0)
CENAS3=[(340.64,c3_placar),(343.98,c3_botao),(348.25,c3_titulo),(349.5,c3_lancha),(350.75,c3_parte),(354.1,c3_dia),(356.2,c3_rapaz),(359.05,c3_tempestade),(360.62,c3_cinco),(361.72,c3_motor),(363.9,c3_barco),(367.85,c3_buscas),(370.1,c3_deriva),(374.05,c3_sede),(376.35,c3_agua),(380.0,c3_opcoes),(390.35,c3_certa),(391.6,c3_careta),(393.5,c3_sal),(398.65,c3_maissede),(400.92,c3_chuva),(405.22,c3_ave),(407.58,c3_navioreal),(409.2,c3_navio),(411.65,c3_ninguem),(412.75,c3_ezequiel),(421.5,c3_luas),(429.4,c3_ilha),(432.72,c3_nada),(434.25,c3_praiareal),(435.75,c3_marshall),(438.05,c3_praia),(444.55,c3_438),(447.35,c3_mentira),(449.0,c3_registro),(452.0,c3_ciencia),(454.55,c3_simula),(457.92,c3_ponte)]
