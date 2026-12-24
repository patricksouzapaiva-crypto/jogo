"""Caso 5: o osso (138,84 a 217,62)."""
from extra import *
from extra import _k,_eco,_rosto,_tela_busca,_u_,_v_,_celulas
D0=138.84
# lugar de cada coisa nas ilustrações (0..1)
QUEIXOS=[(.5,.5)]
def c5_bajau(T,t,g):# 138.84 -> 140.84 o bajau de verdade, descendo
    V['b2738'](T,7.75+t*1.35,**{**R,'cx':.35,'cy':.25});c=T.c;vinheta(T.a,.5);abala(T.a,1.02+.05*t);credito(c,SH,t)
    if t>.35:letreiro(c,'PORQUE QUER',W/2,H-95,170,t=t-.95)
    escurece(T,1-t/.35)
def _piscina(T,cy,t,z=1.,**k):return camera(T,'piscina',.5,cy,z,dx=14*math.sin(t*.7),dz=.04*math.sin(t*.5),**k)
def _homem(T,x,y,alt,rot=0,t=0,op=1.):
    a=rec('afunda');cola(T,a,x,y,alt/a.shape[0],rot,op)
def c5_piscina(T,t,g):# 140.84 -> 145.40 ele entra em pé, de braços cruzados, e bate no fundo em "pedra"
    c=T.c;tb=144.52-140.84;e=r(t,.10,tb);d=e**1.35;z=mix(1.02,1.22,suave(r(t,1.0,tb)));cy=mix(.46,.64,suave(r(t,.8,tb)));m=_piscina(T,cy,t,z);ax=m(.625,.5)[0];chao=m(.5,.945)[1];topo=m(.5,.02)[1]
    alt=640*z;pe=mix(topo-60,chao,d)
    # rastro de bolhas
    bolhas(c,t*(1+1.6*(e<1)),22,9,330,W/2-130,W/2+130,a=.85*min(1,t*2)*(1 if e<1 else max(0,1-(t-tb)*1.2)),rmax=20,y0=pe-60,topo=topo-40)
    if e<1:
        for i in range(7):x=ax+(-1 if i%2 else 1)*(150+26*i);c.drawLine(x,pe-alt*.9-40*i%200,x,pe-alt*.9-40*i%200-150*e-40,tin(BRA,.55,8))
    u=t-tb
    if u>0:rachaduras(c,ax,chao-8,760,u/.25,3,15,.30,(10,60,110),15)
    c.drawPath(oval(ax,chao-4,170*z*(.4+.6*d),20*z),tin(ESC,.45*d));_homem(T,ax,pe-alt/2+6,alt*(1-(.035*math.exp(-u*9) if u>0 else 0)),1.2*math.sin(t*2.3)*(e<1),t)
    if u>0:poeira(c,ax,chao-10,u,22,820,(214,240,255),4,.16)
    if .35<t<tb-.9:placa(c,'ESTE AQUI, NÃO',420,860,96,t-.35,sem=6,rot=-4)
    if u>0:letreiro(c,'FEITO PEDRA',W/2,200,190,t=u,rot=-3,passo=.02)
    vinheta(T.a,.45);abala(T.a,soco(t,tb,.08),*treme(t,tb,30,.55));corte(T,t,90)
som(140.95,'mergulhograve',-3);som(141.9,'bolhas',-5);som(144.5,'pedra',2);som(141.22,'placa',-7)
KI=[(0,dict(NEUTRO,te='punho',td='punho',vira=0)),(.10,_k(te='aponta',mex=-128,mey=-150,mer=-6,cote=.4,crot=8,luz=1,lampy=-60,se=-10,sd=-10,abe=1.2,abd=1.2)),(1.1,_k(pisca=1,crot=4))]
def c5_titulo(T,t,g):# 145.40 -> 147.0 "guarda essa informação"
    palco(T,g,'azul');c=T.c;titulo(T,t,5,'O OSSO',AMAR,tam=250,x=1230);desenha(c,ator('5info',2.4,KI,[(.1,'y',-600)],semente=21)(t),430,1010,.98);placa(c,'GUARDA ISSO!',800,150,80,t-.25,sem=4,rot=-5);vinheta(T.a,.45);abala(T.a,soco(t,.04,.08),*treme(t,.04,14));pisca_(T,t,.9)
som(145.42,'impacto',0);som(145.75,'estampa',-6);som(145.55,'lampada',-6)
def c5_batida(T,t,g):# 147.0 -> 150.62
    e=suave(t/3.6);m=camera(T,'batida',mix(.60,.46,e),.5,mix(1.30,1.06,e),dx=34*math.sin(t*.6-.5),dz=.10*e);c=T.c
    if BAT:fumaca(c,*m(*BAT),*m(BAT[0]+.05,BAT[1]-.42),t+.6,.9,1.7)
    if t<1.6:letreiro(c,'1994',W/2,250,250,t=t-.02,some=r(t,1.4,1.6))
    if t>2.6:placa(c,'ESTADOS UNIDOS',W/2,H-90,100,t-2.6,sem=7,rot=-2)
    vinheta(T.a,.55);abala(T.a,soco(t,0,.10),*treme(t,0,24,.6));pisca_(T,t,1,.14)
BAT=None
som(147.0,'batida_carro',2);som(149.65,'placa',-6)
def c5_raiox(T,t,g):# 150.62 -> 152.42 médico de verdade olhando a chapa
    V['52094'](T,3.2+t,z=1.18,cx=.62,cy=.1,nit=.25,cor=.1);c=T.c;vinheta(T.a,.5);abala(T.a,1.02+.06*t);placa(c,'RAIO-X',W/2+330,H-130,120,t-.45,cor=CIANO,sem=6,rot=-3);corte(T,t)
som(151.15,'raiox',-1)
def c5_nada(T,t,g):# 152.42 -> 155.0 "e... nenhuma fratura"
    T.fundo((4,10,30));c=T.c;grade_rx(c,g);m=esqueleto(t*1.6+1.2);luz_(T,m,W/2+390,H/2+10,1.12,(90,190,255),1.9,1.2);tn=152.56-152.42;tf_=153.92-152.42
    pts=((.5,.09,'CRÂNIO'),(.5,.30,'COSTELAS'),(.44,.52,'QUADRIL'),(.47,.74,'JOELHOS'))
    for i,(x,y,n) in enumerate(pts):
        u=t-.12-i*.33
        if u>0:
            yy=170+i*160;a=sai(u/.2);x0=W/2+390+(x-.5)*380;y0=y*H*1.02+10;c.drawPath(seg((x0,y0),(mix(x0,860,a),mix(y0,yy+10,a))),tin(CIANO,.8,5));c.drawCircle(x0,y0,14,tin(CIANO,1,5));letreiro(c,n,300,yy+34,84,BRA,rot=0,t=u,passo=.01,fundo=None,al='e')
            if u>.12:
                k=elast(u-.12,3,8);c.save();c.translate(220,yy+4);c.scale(k,k);c.drawCircle(0,0,50,tin(ESC));c.drawCircle(0,0,43,tin((40,190,80)));p=skia.Path();p.moveTo(-20,0);p.lineTo(-5,17);p.lineTo(23,-17);c.drawPath(p,tin(BRA,1,11));c.restore()
    if t>tf_-.15:letreiro(c,'NENHUMA FRATURA',W/2,H-95,170,t=t-tf_+.15,rot=-2,passo=.018)
    vinheta(T.a,.5);abala(T.a,soco(t,tf_-.1,.05));pisca_(T,t,.7,.1,CIANO)
for i in range(4):som(152.68+i*.33,'pop2',-6)
som(153.8,'estampa',-3)
def c5_chapa(T,t,g):# 155.0 -> 156.72 "uma coisa errada na chapa"
    m=camera(T,'raiox',CH[0]*.55+.5*.45,CH[1]*.55+.5*.45,1.04+.28*suave(t/1.8),dx=20*math.sin(t),dz=.12*t/1.8);c=T.c;x,y=m(*CH);p=.5+.5*math.sin(t*7);gl=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(x,y),520,[skia.Color(255,255,255,int(90+60*p)),skia.Color(180,230,255,0)]));c.drawCircle(x,y,520,gl)
    if t>.5:letreiro(c,'?',x+430,y+20,330,VERM,(150,0,30),t=t-.55,rot=10)
    vinheta(T.a,.6);corte(T,t)
CH=(.55,.42)
som(155.55,'susto',-4)
def c5_denso(T,t,g):# 156.72 -> 159.10 comum x denso demais
    T.fundo((4,8,26));c=T.c;grade_rx(c,g);td=157.84-156.72;m=esqueleto(t*1.3+1.0);k=sai(r(t,.2,td+.3));luz_(T,m,560,H/2-20,1.0,(70,150,235),1.2,.5);pul=1+.12*math.sin(t*16)*r(t,td,td+.3);luz_(T,np.clip(m*1.9,0,1),1360,H/2-20,1.0,(255,226,150),1.1+.5*k*pul,.9+1.9*k*pul)
    c.drawLine(W/2,60,W/2,H-60,tin(BRA,.5,6));placa(c,'NORMAL',560,H-90,92,t-.1,cor=CIANO,sem=5,rot=-2);placa(c,'DELE',1360,H-90,92,t-.25,sem=7,rot=-2)
    if t>td:letreiro(c,'DENSO DEMAIS',W/2,H/2+290,190,t=t-td,rot=-3,passo=.02)
    vinheta(T.a,.4);abala(T.a,soco(t,td,.06),*treme(t,td,12))
som(157.0,'raiox',-4);som(157.86,'impacto',-3)
def c5_yale(T,t,g):# 159.10 -> 161.62
    e=t/2.5;m=camera(T,'universidade',.5,mix(.60,.44,suave(e)),1.10+.10*suave(e),dx=44*math.sin(t*.7-.8),dz=.18*e);c=T.c
    if t>.95:letreiro(c,'YALE',W/2,H-110,280,t=t-1.55,rot=-3,passo=.04)
    if .15<t<1.6:placa(c,'UM ESPECIALISTA',W/2,H-120,100,t-.2,sem=5,rot=-2)
    vinheta(T.a,.55);corte(T,t)
som(160.68,'estampa',-3)
K8=[(0,dict(NEUTRO,vira=.35,ox=.6,oy=-.8,crot=-4)),(.55,_k(cy=8,agacha=.25,abe=1.3,abd=1.3,se=-18,sd=-18,te='aberta',td='aberta',mex=-120,mey=-120,mer=-15,mdx=120,mdy=-120,mdr=15,cote=.4,cotd=-.4,boca=.9)),(1.6,_k(te='punho',td='punho',mex=-60,mey=130,mer=188,mdx=60,mdy=130,mdr=172,boca=0,agacha=0,cy=0,abe=1,abd=1,ox=.9,oy=-.2)),(3.55,_k(agacha=.5,abe=1.4,abd=1.4,boca=1,se=-20,sd=-20,te='aberta',td='aberta',mex=-130,mey=-90,mer=-20,mdx=130,mdy=-90,mdr=20))]
def c5_oito(T,t,g):# 161.62 -> 167.22 "mediu: oito vezes... oito vezes" (cai duas vezes, e na segunda o chão abre)
    palco(T,g,'roxo');c=T.c;t1=162.24-161.62;t2=165.80-161.62;u=t-t1;v=t-t2;cy=930;x=1180
    if t<t1+.02:placa(c,'E ELE MEDIU...',W/2,300,120,t-.02,sem=3,rot=-3)
    if u>0:rachaduras(c,x,cy,700,u/.2,5,13)
    if v>0:
        rachaduras(c,x,cy,1300,v/.25,8,17,larg_=24);p=skia.Path();rg=np.random.default_rng(4);k=sai(v/.3);p.addPoly([P2(x+math.cos(6.283*i/22)*560*k*rg.uniform(.8,1.12),cy+math.sin(6.283*i/22)*130*k*rg.uniform(.75,1.15)) for i in range(22)],True);c.drawPath(p,tin((8,4,20)));c.drawPath(p,tin(ESC,1,10))
    # o 8x despenca, afunda um pouco; depois cai de novo e atravessa o chão
    if u>-.18:
        q=entra(r(t,t1-.18,t1));y=mix(-500,cy-10,q)
        if v>-.35 and v<=0:y-=330*math.sin(math.pi*r(v,-.35,-.0)*.5) if v<-.12 else 330*(1-entra(r(v,-.12,0)))
        if v>0:y+=150*sai(v/.25)
        c.save()
        if v>0:q_=skia.Path();q_.addRect(skia.Rect.MakeLTRB(0,-200,W,cy+20));c.clipPath(q_)
        letreiro(c,'8x',x,y,760,t=9,rot=-2 if v<=0 else -7*sai(v/.3),fundo=ROXO);c.restore()
    P=ator('oito',6,K8,[(.62,'y',-900),(4.18,'y',-1300)],semente=22)(t);desenha(c,P,370,1000,.90)
    if u>0:poeira(c,x,cy,u,18,700,sem=2);pedras(c,x,cy,u,3,14)
    if v>0:poeira(c,x,cy,v,26,950,sem=5);pedras(c,x,cy,v,6,30,760)
    if .8<u and v<-.2:placa(c,'MAIS DENSO QUE A MÉDIA',W/2+60,150,96,u-.75,sem=6,rot=-2,sub='para a idade dele')
    if v>0:letreiro(c,'OITO VEZES',W/2+60,190,190,BRA,t=v,rot=-3,passo=.02)
    vinheta(T.a,.4);abala(T.a,soco(t,t1,.07) if v<0 else soco(t,t2,.13),*(treme(t,t1,22) if v<0 else treme(t,t2,42,.7)))
som(162.22,'pedra',-1);som(163.55,'placa',-6);som(165.8,'pedra',4);som(165.85,'desaba',-2)
def c5_familia(T,t,g):# 167.22 -> 172.40
    e=suave(r(t,0,3.4));tq=170.99-167.22;f=suave(r(t,tq,tq+.5));m=camera(T,'familia',.5,mix(.5,.42,f),mix(1.22,1.05,e)+.22*f,dx=30*math.sin(t*.6-.4)*(1-f),dz=.08*e);c=T.c
    if .1<t<2.0:pisca_(T,t-.9,.9,.12)
    if 1.8<t<tq:placa(c,'UMA FAMÍLIA INTEIRA',W/2,H-85,104,t-1.72,sem=6,rot=-2)
    if t>tq:
        for i,(x0,y0,x1,y1) in enumerate(QUEIXOS):
            u=t-tq-.1-i*.12
            if u>0:
                a,b=m(x0,y0),m(x1,y1);k=elast(u,3,8);cx,cy_,w,h=(a[0]+b[0])/2,(a[1]+b[1])/2,(b[0]-a[0])*k,(b[1]-a[1])*k;q=skia.Rect.MakeXYWH(cx-w/2,cy_-h/2,w,h);c.drawRect(q,tin(ESC,1,17));c.drawRect(q,tin(AMAR,1,8))
        letreiro(c,'QUEIXO QUADRADO',W/2,H-70,160,t=t-tq-.55,rot=-2,passo=.018)
    vinheta(T.a,.5);corte(T,t)
QUEIXOS=[(.303,.445,.388,.545),(.453,.170,.528,.268),(.572,.196,.634,.278),(.572,.452,.645,.556)]
som(168.12,'camera',-3);som(168.95,'placa',-7)
for i in range(4):som(171.1+i*.12,'clique',-4)
som(171.6,'estampa',-4)
def c5_heroi(T,t,g):# 172.40 -> 174.02 "igual a herói de desenho"
    camera(T,'herois',.5,.46,1.10+.10*suave(t/1.6),dx=16*math.sin(t),dz=.1*t);c=T.c;raios(c,W/2,H*.9,16,AMAR,.16,t*.3);letreiro(c,'IGUAL A HERÓI!',W/2,H-90,190,t=t-.45,rot=-3);vinheta(T.a,.5);abala(T.a,soco(t,0,.08));pisca_(T,t,1,.12,AMAR)
som(172.42,'impacto',-3)
def c5_gene(T,t,g):# 174.02 -> 177.10 mudança minúscula num gene
    c=T.c;grad(c,(50,18,120),(12,6,34),True);reticula(c,0,0,700,H,(130,80,240),.18,30);tm=175.57-174.02;k=suave(r(t,tm-.6,tm+.2));z=mix(1,2.1,k);X,Y=W/2,H/2;c.save();c.translate(X,Y);c.rotate(-24);c.scale(z,z);dna(c,0,-20*t,1700,170,.6+t*.35);c.restore()
    # o degrau trocado
    if t>tm-.35:
        u=t-tm+.35;q=elast(u,2.6,6);c.drawCircle(X,Y,190*q,tin(ESC,1,34));c.drawCircle(X,Y,190*q,tin(AMAR,1,16));c.save();c.translate(X,Y);c.rotate(-24+math.sin(t*20)*3*math.exp(-u*2));c.drawLine(-120,0,120,0,tin(ESC,1,58));c.drawLine(-120,0,0,0,tin(VERM,1,34));c.drawLine(0,0,120,0,tin(BRA,1,34));c.restore();placa(c,'1 MUDANÇA MINÚSCULA',W/2,H-110,108,t-tm+.1,sem=5,rot=-2)
    vinheta(T.a,.5);corte(T,t)
som(175.25,'trinco',-4);som(175.6,'placa',-6)
def c5_pedal(T,t,g):# 177.10 -> 179.92 acelerador que ficou preso ligado: o ponteiro da fábrica de osso trava no máximo
    c=T.c;grad(c,(120,16,40),(24,6,24),True);reticula(c,0,0,W,H,(255,90,60),.12,32);k=volta(sai(r(t,.12,.75)),1.1);j=7*r(t,.4,.8);X,Y,R_=W/2,700,560
    c.drawCircle(X+14,Y+20,R_+30,tin(ESC,.6));c.drawCircle(X,Y,R_+26,tin(ESC));c.drawCircle(X,Y,R_+10,tin((206,206,224)));c.drawCircle(X,Y,R_-14,tin(ESC));c.drawCircle(X,Y,R_-24,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(X,Y-60),R_,[skia.Color(60,44,96),skia.Color(18,10,40)])))
    q=skia.Rect.MakeLTRB(X-R_+110,Y-R_+110,X+R_-110,Y+R_-110)
    for a0,da,co in((200,60,(60,200,110)),(260,40,AMAR),(300,40,VERM)):c.drawArc(q,a0,da,False,tin(co,1,54))
    for i in range(11):
        a=math.radians(200+14*i);c.drawLine(X+math.cos(a)*(R_-46),Y+math.sin(a)*(R_-46),X+math.cos(a)*(R_-(112 if i%5==0 else 86)),Y+math.sin(a)*(R_-(112 if i%5==0 else 86)),tin(BRA,1,12 if i%5==0 else 6))
    a=math.radians(mix(202,338,k)+(math.sin(t*57)*2.2 if t>.6 else 0));nx,ny=math.cos(a),math.sin(a);p=skia.Path();p.moveTo(X-ny*24,Y+nx*24);p.lineTo(X+nx*(R_-130),Y+ny*(R_-130));p.lineTo(X+ny*24,Y-nx*24);p.lineTo(X-nx*70,Y-ny*70);p.close();c.drawPath(p,tin(ESC,1,20));c.drawPath(p,tin(VERM));c.drawCircle(X,Y,56,tin(ESC));c.drawCircle(X,Y,42,tin((206,206,224)));osso_(c,X,Y-190,300,-18,e=1.05,brilho=.5+.5*math.sin(t*9))
    if t>.3:letreiro(c,'LIGADO!',W/2,930,230,t=t-.42,rot=-4,treme=3)
    if t>1.25:placa(c,'FAZER OSSO  ·  FAZER OSSO  ·  FAZER OSSO',W/2,H-60,76,t-1.85,sem=6,rot=-1)
    vinheta(T.a,.45);abala(T.a,1+.01*math.sin(t*30),math.sin(t*61)*j,math.cos(t*53)*j*.7);corte(T,t)
som(177.3,'motor',-3);som(177.55,'estampa',-6)
def _grupo(c,t,ti,cor=AMAR,dt=.034):
    """21 pessoas em três fileiras, da criança de 3 ao idoso de 93"""
    rg=np.random.default_rng(12);k=0
    for lin,(y,n) in enumerate(((430,7),(660,7),(890,7))):
        for i in range(n):
            x=250+i*205+(40 if lin==1 else -10);e=[.62,.70,.80,.9,.95,1.,1.04][k%7] if k<4 else rg.uniform(.9,1.08);bonequinho(c,x,y+math.sin(t*4+k)*3,e*1.02,cor,t-ti-k*dt,idoso=(k==20));k+=1
def c5_vinte(T,t,g):# 179.92 -> 187.45 outra família: 21 pessoas, de 3 a 93 anos
    palco(T,g,'azul');c=T.c;t21=184.05-179.92;t3=185.5-179.92;t93=186.15-179.92
    if t<t21-.2:
        if t<1.0:letreiro(c,'E TEM MAIS',W/2,600,270,t=t-.18,some=r(t,.85,1.0))
        else:
            dna(c,W/2+430,H/2,900,130,t*1.2);c.save();c.translate(0,0);placa(c,'OUTRA FAMÍLIA',560,430,120,t-1.05,sem=5,rot=-4);placa(c,'MESMA MUTAÇÃO',610,620,120,t-2.2,cor=(240,232,250),sem=7,rot=-3);c.restore()
    else:
        _grupo(c,t,t21-.1);u=t-t21;n=int(21*lim(u/.75));letreiro(c,str(max(n,1)),1745,330,250,t=u+.2,rot=-4,passo=.01);texto(c,'pessoa' if n<2 else 'pessoas',1745,410,58,BRA)
        if t>t3:placa(c,'3 ANOS',250,520,60,t-t3,sem=4,rot=-3,alvo=(245,410));
        if t>t93:placa(c,'93 ANOS',1470,1000,60,t-t93,sem=6,rot=-3)
    vinheta(T.a,.4)
for i in range(7):som(184.0+i*.1,'pop',-8)
som(180.2,'estampa',-6);som(181.65,'placa',-6);som(182.72,'placa',-6);som(185.55,'pop2',-6);som(186.2,'pop2',-6)
def c5_quantas(T,t,g):# 187.45 -> 193.62 quantas já tinham quebrado? ... nenhuma
    palco(T,g,'azul');c=T.c;tr=191.50-187.45;u=t-tr;_grupo(c,t,-9,AMAR if u<0 else (255,226,90));q=T.a[...,:3];dim=.38+.0*t if u<0 else mix(.38,.75,r(u,0,.2));q[:]=cv2.convertScaleAbs(q,alpha=dim)
    if u<0:
        letreiro(c,'QUANTAS JÁ QUEBRARAM UM OSSO?',W/2,250,112,BRA,t=t-.3,passo=.02,rot=-1);k=1+.05*math.sin(t*9);cd=r(t,1.9,tr);c.drawCircle(W/2,620,235*k,tin(ESC));c.drawCircle(W/2,620,215*k,tin(AMAR,1,18));letreiro(c,'?',W/2,740,360,VERM,(150,0,30),t=t-.5,rot=6*math.sin(t*5),treme=4*cd)
    else:
        raios(c,W/2,560,20,AMAR,.35*math.exp(-u*1.2),t*.4,1800,260);letreiro(c,'0',W/2,760,640,t=u,rot=0);letreiro(c,'NENHUMA!',W/2,990,210,BRA,t=u-.05,rot=-3,passo=.02)
        if u>.95:desenha(c,ator('5perf',3,[(0,dict(NEUTRO,vira=-.4,ox=-.6)),(.1,dict(td='joia',te='joia',mex=-125,mey=-40,mer=-12,mdx=125,mdy=-40,mdr=12,cote=.4,cotd=-.4,luz=1,lampy=-60,crot=6)),(.75,_k(pisca=1))],[(.1,'y',-600)],semente=23)(u-.95),1610,1010,.72)
    vinheta(T.a,.4);abala(T.a,soco(t,tr,.10),*treme(t,tr,24))
som(187.9,'placa',-6);som(189.6,'coracao',-2);som(190.5,'coracao',0);som(191.5,'impacto',2);som(192.55,'pop',-4)
def c5_paciente(T,t,g):# 193.62 -> 197.15 cirurgião de verdade
    V['378726'](T,2+t,z=1.05+.05*t,cx=.5,cy=.2,nit=.2,cor=.08);c=T.c;vinheta(T.a,.5)
    if t<1.2:letreiro(c,'SÓ QUE...',W/2,H-110,230,t=t-.02,some=r(t,1.0,1.2),rot=-3)
    if t>2.1:placa(c,'PRÓTESE NO QUADRIL',W/2,H-110,120,t-2.1,cor=(240,232,250),sem=6,rot=-2)
    corte(T,t)
som(193.66,'estampa',-5);som(195.78,'placa',-5)
def c5_falhou(T,t,g):# 197.15 -> 201.10 falhou várias vezes, o parafuso não prendia
    tp=199.41-197.15;m=camera(T,'cirurgiao',.5+(PF[0]-.5)*.5*suave(r(t,tp,tp+.6)),.5+(PF[1]-.5)*.5*suave(r(t,tp,tp+.6)),1.05+.05*t+.35*suave(r(t,tp,tp+.6)),dx=20*math.sin(t*.8),dz=.10*t/4);c=T.c
    if t<tp+.2:
        for i,(x,y,a) in enumerate(((430,330,-12),(1500,300,10),(470,820,7))):carimbo(c,'FALHOU',x,y,t-.72-i*.38,a,tam=104)
    if t>tp+.35:placa(c,'NÃO PRENDE',1430,900,120,t-tp-.40,alvo=m(PF[0]+.02,PF[1]+.03),sem=5,rot=-3)
    vinheta(T.a,.5);abala(T.a,1,*treme(t,.72 if t<1.1 else 1.1 if t<1.48 else 1.48,9,.3));corte(T,t)
PF=(.285,.42)
for i in range(3):som(197.87+i*.38,'carimbo',-1)
som(199.9,'metalzinho',-4)
def c5_duro(T,t,g):# 201.10 -> 203.40 "o osso era duro demais": a broca de novo, agora de perto
    tb=.95;b=t-tb;tr_=r(t,.15,tb)*6 if b<0 else 0;m=camera(T,'osso',.5,.45,1.34+.05*t,dx=16*math.sin(t*1.1),dz=.04*t);c=T.c;x,y=m(.5,.450);do=0 if b<0 else 300*elast(b,2.6,5)
    parafuso(c,x+math.sin(t*95)*tr_,y+10+math.cos(t*88)*tr_*.5,560,(t*3.4 if b<0 else tb*3.4),(20*r(t,.2,tb)*math.sin(t*60) if b<0 else do),124)
    if .1<t<tb:
        for k in range(3):faiscas(c,x,y+8,((t*3+k/3)%1)*.45,int(t*3+k/3)*3+k,10,R=330)
    if b>0:faiscas(c,x,y+4,b,17,44,R=900);letreiro(c,'DURO DEMAIS',W/2,H-90,200,t=b,passo=.02)
    vinheta(T.a,.45);tx,ty=treme(t,tb,26,.5);abala(T.a,soco(t,tb,.10),tx+math.sin(t*90)*tr_*.8,ty+math.cos(t*71)*tr_*.6);corte(T,t)
som(201.15,'broca',-5);som(202.05,'metal',1)
def c5_naocir(T,t,g):# 203.40 -> 205.02 "ele não precisava de um cirurgião"
    m=camera(T,'cirurgiao',.5,.40,1.30+.06*t,dx=14*math.sin(t));c=T.c;u=t-.95
    if u>0:
        q=T.a[...,:3];q[:]=cv2.convertScaleAbs(q,alpha=1-.35*r(u,0,.15));k=sai(u/.14);k2=sai((u-.1)/.14)
        for w,co in((74,ESC),(44,VERM)):
            c.drawLine(560,200,560+800*k,200+680*k,tin(co,1,w))
            if u>.1:c.drawLine(1360,200,1360-800*k2,200+680*k2,tin(co,1,w))
    vinheta(T.a,.5);corte(T,t)
som(204.36,'risca',0)
def c5_pedreiro(T,t,g):# 205.02 -> 206.30
    camera(T,'pedreiro',.5,.46,1.20-.12*sai(t/.5),dx=14*math.sin(t*2),dz=.06);c=T.c;letreiro(c,'UM PEDREIRO!',W/2,H-90,220,t=t-.45,rot=-3,passo=.022);vinheta(T.a,.45);abala(T.a,soco(t,.02,.12),*(treme(t,.02,18) if t<.5 else (math.sin(t*70)*5,math.cos(t*62)*4)));pisca_(T,t,.9,.1,AMAR)
som(205.05,'impacto',0);som(205.1,'furadeira',-4)
def c5_chaplin(T,t,g):# 206.30 -> 207.60 cinema mudo (domínio público): a tábua vira e acerta
    T.fundo((0,0,0));V['chaplin'](T,5.1+t*1.2,z=1.0,cx=.5,cy=.12,nit=.3);c=T.c;a=T.a[...,:3];a[:]=np.clip(a*np.array([1.04,.98,.86]),0,255).astype(np.uint8);credito(c,'"Work", Charlie Chaplin, 1915',t);vinheta(T.a,.7);corte(T,t)
som(207.08,'tabua',0)
KT=[(0,dict(PENSA,luz=.3,lampy=0,vira=0,ox=0,oy=0)),(1.2,_k(vira=-.6,ox=-1,oy=-.1,crot=-6)),(3.9,_k(vira=.6,ox=1,crot=8,se=-6,sd=8)),(5.6,_k(vira=0,ox=0,crot=3))]
def _cartas(c,t,te,td):
    for x,cor,u in((400,(26,130,90),t-te),(1520,(170,30,56),t-td)):
        if u<=0:continue
        k=elast(u,2.4,7);c.save();c.translate(x,500);c.scale(k,k);c.rotate(-3 if x<900 else 3);q=skia.Rect.MakeLTRB(-300,-330,300,330);c.drawRoundRect(q.makeOffset(12,18),30,30,tin(ESC,.8));c.drawRoundRect(q.makeOutset(10,10),36,36,tin(ESC));c.drawRoundRect(q,30,30,tin(cor));reticula(c,-290,-320,420,300,BRA,.16,24)
        if x<900:
            osso_(c,0,-60,330,-28,e=1.05,brilho=.6+.3*math.sin(t*4));letreiro(c,'QUASE NÃO',0,200,92,BRA,rot=0,t=9);letreiro(c,'QUEBRA',0,295,104,rot=0,t=9)
        else:
            c.save();c.translate(20,60);c.scale(.62,.62);parafuso(c,-40,120,430,1.2,250);c.restore();letreiro(c,'QUASE NINGUÉM',0,200,84,BRA,rot=0,t=9);letreiro(c,'CONSERTA',0,295,104,(255,150,120),rot=0,t=9)
        c.restore()
def c5_troca(T,t,g):# 207.60 -> 214.45 você trocaria?
    palco(T,g,'verm');c=T.c;desenha(c,ator('5troca',8,KT,semente=24)(t),W/2,1010,.86);_cartas(c,t,209.89-207.6,211.95-207.6)
    if t<1.9:letreiro(c,'VOCÊ TROCARIA?',W/2,190,170,t=t-.3,some=r(t,1.7,1.9))
    vinheta(T.a,.4);corte(T,t)
som(208.0,'placa',-5);som(209.9,'estampa',-4);som(211.98,'estampa',-4)
def c5_pausa(T,t,g):# 214.45 -> 217.62  SIM | NÃO  (3 s); no fim um parafuso rola e vira a lâmpada
    palco(T,g,'verm');c=T.c;letreiro(c,'TROCARIA?',W/2,260,250,t=t-.02,rot=-3);botao(c,'SIM',480,640,560,300,(30,160,90),t-.15);botao(c,'NÃO',1440,640,560,300,(214,36,56),t-.28);res=3-(t-.12)
    if res>0:contagem(c,W/2,640,150,min(3,res),3,t,baixo=0)
    placa(c,'responde aí nos comentários',W/2,930,62,t-.6,sem=4,rot=-1,n='Outfit')
    u=t-2.42
    if u>0:# cabeça do parafuso rolando até tomar a tela
        k=entra(u/.75);x=mix(-180,W/2,sai(u/.6));y=mix(900,H/2,suave(u/.7));R_=mix(90,1250,k);cabeca_par(c,x,y,R_,u*520*(1-.6*k))
    vinheta(T.a,.4)
def cabeca_par(c,x,y,R_,rot,a=1.):
    c.save();c.translate(x,y);c.rotate(rot);c.drawCircle(R_*.03,R_*.05,R_*1.05,tin(ESC,.6*a));c.drawCircle(0,0,R_,tin(ESC,a));c.drawCircle(0,0,R_*.92,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(-R_,-R_),P2(R_,R_)],[skia.Color(250,250,255,int(255*a)),skia.Color(130,132,166,int(255*a))])));c.drawCircle(0,0,R_*.74,tin((206,208,226),a));c.drawCircle(0,0,R_*.74,tin(ESC,.5*a,R_*.02))
    for q in(0,90):c.save();c.rotate(q);c.drawRoundRect(skia.Rect.MakeLTRB(-R_*.52,-R_*.12,R_*.52,R_*.12),R_*.03,R_*.03,tin((40,34,60),a));c.restore()
    c.restore()
som(214.48,'impacto',-2);som(216.9,'rola',-2)
for i in range(3):som(214.62+i,'tique',0)
CENAS5=[(138.84,c5_bajau),(140.84,c5_piscina),(145.40,c5_titulo),(147.0,c5_batida),(150.62,c5_raiox),(152.42,c5_nada),(155.0,c5_chapa),(156.72,c5_denso),(159.10,c5_yale),(161.62,c5_oito),(167.22,c5_familia),(172.40,c5_heroi),(174.02,c5_gene),(177.10,c5_pedal),(179.92,c5_vinte),(187.45,c5_quantas),(193.62,c5_paciente),(197.15,c5_falhou),(201.10,c5_duro),(203.40,c5_naocir),(205.02,c5_pedreiro),(206.30,c5_chaplin),(207.60,c5_troca),(214.45,c5_pausa)]
