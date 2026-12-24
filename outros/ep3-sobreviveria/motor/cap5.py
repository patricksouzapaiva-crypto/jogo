"""Caso 5 — O feixe (Anatoli Bugorski, 1978). 138,93 a 228,90."""
from mais import *
VERD=(120,255,190)
def feixe(c,x0,y0,x1,y1,k=1.,w=16,cor=(120,220,255),t=0.):
    """linha de luz fina com brilho e grãos correndo dentro"""
    if k<=0:return
    xe,ye=mix(x0,x1,k),mix(y0,y1,k);tr=1+.12*math.sin(t*60)
    for l,a,b in((w*5,.30,w*1.6),(w*2.4,.55,w*.7)):p=tin(cor,a,l*tr);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,b));c.drawLine(x0,y0,xe,ye,p)
    c.drawLine(x0,y0,xe,ye,tin(cor,1,w*1.1));c.drawLine(x0,y0,xe,ye,tin(BRA,1,w*.6))
def c5_titulo(T,t,g):# o ponto de luz vira o feixe
    c=T.c;T.fundo((4,16,14))
    for i in range(7):
        s=.10*(1.62**((i+t*3.2)%7));c.drawOval(skia.Rect.MakeLTRB(W/2-960*s,H/2-600*s,W/2+960*s,H/2+600*s),tin((40,140,120),.6*min(1,s*4),4+s*5))
    k=sai(r(t,0,.16));feixe(c,W/2-1100*k,H/2,W/2+1100*k,H/2,1,14+90*math.exp(-t*14),t=t)
    titulo(T,t-.10,5,'O FEIXE',cor=CIANO,cn=AMAR,cn2=(255,140,0),tam=290);vinheta(T.a,.5)
    if .10<t<.30:flash(T.a,.8*(1-(t-.1)/.2))
    abala(T.a,soco(t,.14,.08),*treme(t,.14,18))
som(139.07,'impacto',0);som(138.95,'feixe_',-2)
def c5_mapa(T,t,g):
    mapa(T,t,(-20,30),(37.2,54.9),430,1150,{'Russia':1},'PROTVINO',sub='União Soviética, 1978',lx=1370,ly=300,tam=130,tl=.85,dur=1.05,cor=(16,70,80))
som(140.65,'placa',-1)
def c5_fisico(T,t,g):
    m=camera(T,'tunel5',mix(.44,.56,suave(t/3)),.55,1.06+.16*suave(t/3),dx=30-26*t,dz=.12*t/3);c=T.c;motas(c,g,46,VERD)
    for i,(x,y) in enumerate(((.795,.115),(.80,.375),(.80,.475))):X,Y=m(x,y);halo(c,X,Y,(240,110,70)[i]*(1+.05*math.sin(g*11+i)),VERD,.5)
    if t>.55:placa(c,'ANATOLI BUGORSKI',620,910,130,t-.58,cor=CIANO,rot=-3,sem=5,alvo=m(.825,.66),sub='físico')
    vinheta(T.a,.6);corte(T,t,90,60,.1)
som(143.2,'placa',-1);som(142.7,'passos_',-6)
def c5_acel(T,t,g):
    real(T,'acel2',t,.2,.8,1.04,1.16,2.);c=T.c
    # o anel do acelerador acende por cima da imagem
    k=sai(r(t,.12,.75));q=skia.Path();q.addArc(skia.Rect.MakeLTRB(60,300,1850,960),150,359.9*k)
    letreiro(c,'ACELERADOR DE PARTÍCULAS',W/2,1000,125,BRA,t=t-.25,rot=-2,passo=.012)
som(145.1,'papel',-3)
def c5_anel(T,t,g):
    real(T,'anelanim',t,3.0,1.,1.20,1.27,1.5,cy=.12,vin=.35)
def c5_corre(T,t,g):# os pedacinhos de átomo passam pela câmera
    c=T.c;T.fundo((3,14,22));cx,cy=W/2,H/2
    for i in range(12):
        s=.045*(1.5**((i+t*9)%12));c.drawOval(skia.Rect.MakeLTRB(cx-960*s,cy-640*s,cx+960*s,cy+640*s),tin((30,110,170),min(.8,s*3),3+s*7))
    rg=np.random.default_rng(2)
    for i in range(150):
        a,R0,f=rg.uniform(0,6.283),rg.uniform(.05,.42),rg.uniform(0,1);z=((f+t*2.6)%1);s=.04/(1.04-z);x,y=cx+math.cos(a)*R0*W*s*2,cy+math.sin(a)*R0*W*s*1.4;s2=.04/(1.04-max(0,z-.05));x2,y2=cx+math.cos(a)*R0*W*s2*2,cy+math.sin(a)*R0*W*s2*1.4;w=4+20*s
        c.drawLine(x2,y2,x,y,tin((120,220,255),.55,w*1.8));c.drawCircle(x,y,w*.9,tin(BRA))
    v=int(299000*sai(r(t,.1,1.2)));placa(c,f'{v//1000}.{v%1000:03d} km POR SEGUNDO' if v>=1000 else '0 km POR SEGUNDO',W/2,930,118,t-.05,cor=CIANO,rot=-2,sem=6);letreiro(c,'QUASE A VELOCIDADE DA LUZ',W/2,185,122,t=t-.95,rot=-3)
    vinheta(T.a,.7);corte(T,t,0,60,.1)
som(149.05,'sobe',-5);som(150.0,'baquinho',-1)
def c5_defeito(T,t,g):
    real(T,'acel4',t,3.0,1.,1.05,1.12,1.5);c=T.c
    if t>.55:carimbo(c,'DEFEITO',1330,880,t-.58,-6,tam=130)
som(151.72,'carimbo',0)
def c5_inclina(T,t,g):
    m=camera(T,'inclina5',mix(.5,.56,suave(t/1.5)),.45,1.04+.12*suave(t/1.4),dx=14-12*t,dz=.10*t);c=T.c;motas(c,g,30,VERD);vinheta(T.a,.65);corte(T,t,0,60,.1)
def _apagado(T,m,k=1.):# a luz de alarme desligada
    x,y=m(.655,.50);R=m(.80,.5)[0]-x;yy,xx=np.ogrid[:H,:W];d=np.clip(1.25-np.sqrt(((xx-x)/R)**2+((yy-y)/(R*1.12))**2),0,.25)/.25*k;q=T.a[...,:3].astype(np.float32);g_=q.mean(2,keepdims=True);al=np.stack([g_[...,0]*.62+18,g_[...,0]*.46,g_[...,0]*.50],2);d=d[...,None].astype(np.float32);T.a[...,:3]=(q*(1-d)+al*d).clip(0,255).astype(np.uint8)
def c5_alarme(T,t,g):
    tn=157.47-153.85;z=1.05+.05*t/tn if t<tn else 1.42+.05*(t-tn);m=camera(T,'alarme5',.5 if t<tn else .655,.5,z,dx=12*math.sin(t*.6),dz=.05*t/3,brilho=.92 if t<tn else .78);_apagado(T,m);c=T.c
    if t<tn:
        if t>.45:placa(c,'SISTEMA DE SEGURANÇA',560,300,104,t-.45,cor=CIANO,rot=-3,sem=5,alvo=m(.53,.36))
        if t>1.75:placa(c,'DEVIA DESLIGAR TUDO',560,860,104,t-1.8,rot=2,sem=8)
        vinheta(T.a,.55);corte(T,t,0,60,.1)
    else:letreiro(c,'NÃO DESLIGOU.',W/2,960,230,VERM,cor2=(170,10,40),t=t-tn,rot=-3);vinheta(T.a,.9);abala(T.a,1,*treme(t,tn,14,.35))
som(154.35,'placa',-2);som(155.7,'placa',-2);som(157.5,'susto_grave',-3);som(153.9,'hum_maq',0)
def c5_clarao(T,t,g):
    tf=.55;m=camera(T,'inclina5',.56,.42,1.30+.06*t,dx=6*math.sin(t*2),brilho=.72 if t<tf else 1);c=T.c
    if t>=tf:
        x,y=m(.555,.42);u=t-tf;feixe(c,-60,y-30,W+60,y+26,1,30,t=t);halo(c,x,y,900,(200,240,255),1-u*.5);flash(T.a,.55+.45*sai(u/.25))
    vinheta(T.a,.6)
som(158.98,'clarao_',0)
def c5_sois(T,t,g):# mil sóis
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H/2),1200,[skia.Color(255,236,140),skia.Color(255,150,20)])));n=[1,3,7,15,31,63][min(5,int(max(0,t-.10)*7))]
    e=W/n;k=1.
    for j in range(max(1,int(H/e)+2)):
        for i in range(n+1 if n>1 else 1):
            x,y=(W/2,H/2) if n==1 else (i*e+(e/2 if j%2 else 0),j*e*.92);R=min(300,e*.30)
            if n<40:
                q=skia.Path()
                for a in range(10):b=a*math.pi/5+g*1.2;q.moveTo(x+math.cos(b)*R*1.18,y+math.sin(b)*R*1.18);q.lineTo(x+math.cos(b)*R*1.48,y+math.sin(b)*R*1.48)
                c.drawPath(q,tin(ESC,1,R*.24));c.drawPath(q,tin(AMAR,1,R*.13))
            c.drawCircle(x,y,R*1.07,tin(ESC));c.drawCircle(x,y,R,tin((255,246,190)));c.drawCircle(x-R*.25,y-R*.3,R*.3,tin(BRA))
    if t>.45:letreiro(c,'MIL SÓIS',W/2,630,330,BRA,cor2=(255,240,160),t=t-.48,rot=-4)
    if t>1.5:placa(c,'NAS PALAVRAS DELE',W/2,930,96,t-1.55,cor=BRA,rot=2,sem=6)
    vinheta(T.a,.35)
    if t<.22:flash(T.a,1-t/.22)
for i in range(6):som(159.85+i*.143,'pop',-6+i*.6)
som(160.2,'impacto',-4);som(161.25,'placa',-4)
def c5_perfil(T,t,g):# raio X: por onde o feixe passou
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H*.45),1200,[skia.Color(16,54,96),skia.Color(4,10,30)])));cenas.grade_rx(c,t,(80,160,240));e=1.36+.04*t/3;perfil(c,900,520,e);k=sai(r(t,.28,1.35));A=(900-262*e,520-150*e);B=(900+262*e,520+30*e)
    x0,y0=A[0]-700,A[1]-700*(B[1]-A[1])/(B[0]-A[0]);x1,y1=B[0]+900,B[1]+900*(B[1]-A[1])/(B[0]-A[0]);feixe(c,x0,y0,x1,y1,k,9,t=t)
    if t>.50:
        for P_,q in((A,.55),(B,2.0)):
            if t>q:u=t-q;c.drawCircle(*P_,26+26*math.sin(min(1,u*5)*math.pi),tin(ESC,1,16));c.drawCircle(*P_,26+26*math.sin(min(1,u*5)*math.pi),tin(AMAR,1,8))
    if t>.72:placa(c,'ENTROU',290,640,130,t-.75,cor=CIANO,rot=-4,sem=5,alvo=A)
    if t>2.1:placa(c,'SAIU',1660,900,130,t-2.13,rot=4,sem=8,alvo=B)
    vinheta(T.a,.6);corte(T,t,0,60,.1)
som(162.35,'feixe_',-3);som(162.9,'placa',-3);som(164.25,'placa',-3);som(162.12,'raiox',-1)
def c5_sentiu(T,t,g):
    fala(T,t,g,'azul','sentiu5',[(0,dict(PENSA,pisca=0,luz=.4,lampy=0,vira=-.2,abe=.7,abd=1.2,se=10,sd=-16)),(.8,dict(crot=13,ox=.2,oy=0))],[(0,'y',-300)],e=1.02,linhas=(('O QUE ELE',400,430,170,BRA,.10,-6),('SENTIU?',1540,460,210,AMAR,.52,5)),sem=31,dur=3)
som(165.75,'pop',-1);som(166.15,'pop2',-1)
def c5_nada(T,t,g):# silêncio e a palavra sozinha
    c=T.c;T.fundo((8,6,20))
    if t>.10:k=soco(t,.12,.10,.4);c.save();c.translate(W/2,620);c.scale(k,k);letreiro(c,'NADA.',0,0,430,BRA,t=9,rot=0,passo=0);c.restore()
    if t>.88:letreiro(c,'DOR NENHUMA',W/2,900,150,CIANO,t=t-.9,rot=-2)
    vinheta(T.a,.6)
som(167.22,'baquinho',2)
def c5_voce(T,t,g):
    camera(T,'tunel5',.5,.5,1.10+.04*t,dx=20-14*t,brilho=.55);c=T.c;motas(c,g,40,VERD)
    P=ator('voce5',3.6,[(0,dict(NEUTRO,te='punho',mex=-40,mey=60,mer=180,vira=0,luz=.4)),(.30,dict(te='voce',mex=-165,mey=40,mer=0,mez=1.7,cote=.3,crot=6,cesc=1.05,abe=.75,abd=.75,se=10,sd=10,luz=1,lampy=-40)),(1.35,dict(td='aponta',mdx=130,mdy=-120,mdr=8,cotd=-.4,te='punho',mex=-60,mey=120,mer=188,mez=1,crot=-5,abe=1,abd=1,se=-8,sd=-8))],[(.30,'mez',5),(1.35,'cy',-160)],semente=32,pisca=False);desenha(c,P(t),960,1060,1.05)
    letreiro(c,'VOCÊ ESTÁ ALI',400,430,165,BRA,t=t-.18,rot=-6);letreiro(c,'E SABE O QUE HOUVE',1500,330,120,t=t-1.15,rot=4,passo=.016);vinheta(T.a,.6);corte(T,t,0,60,.1);abala(T.a,soco(t,.32,.05))
som(170.2,'baquinho',1);som(171.2,'pop',-1)
def _fxA(T,m):# na letra A o alarme acende e gira
    g=_fxA.g;k=.5+.5*math.sin(g*7);x,y=m(.655,.50);c=T.c;halo(c,x,y,760,(255,60,40),.55+.35*k);a=math.radians(g*200)
    for s in(0,math.pi):p=skia.Path();p.moveTo(x,y);p.lineTo(x+math.cos(a+s-.16)*1700,y+math.sin(a+s-.16)*1700);p.lineTo(x+math.cos(a+s+.16)*1700,y+math.sin(a+s+.16)*1700);p.close();q=tin((255,70,50),.24);q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,26));c.drawPath(p,q)
_fxA.g=0.
QA=dict(n='alarme5',cx=.56,fx=_fxA,rot='PARA TUDO E AVISA',tl=1.0,x=1000,tam=130,t2=98);QB=dict(n='quieto5',cx=.44,rot='FICA QUIETO',tl=3.4)
def _clima5(T,t):motas(T.c,t,34,VERD)
def c5_opcoes(T,t,g):_fxA.g=g;opcoes(T,t,g,QA,QB,175.42-173.15,178.34-173.15,_clima5)
som(173.2,'selo',0);som(174.15,'placa',-2);som(175.45,'selo',1);som(176.55,'placa',-2);som(177.95,'estampa',-3)
for i in range(5):som(178.34+i,'tique',2);som(178.36+i,'pulso_maq',-5+i)
def c5_certa(T,t,g):_fxA.g=g;certa(T,t,g,QA,QB,1,_clima5)
som(183.45,'impacto',-3);som(184.0,'certo',0)
def c5_apaga(T,t,g):apaga(T,t,g,'B',186.62-184.9,'azul','apaga5',reage=dict(te='aberta',td='aberta',mex=-150,mey=-70,mer=-40,cote=.4,mdx=150,mdy=-70,mdr=40,cotd=-.4),sem=33)
som(185.35,'selo',-3);som(186.62,'queima',0)
def c5_quieto(T,t,g):
    k=suave(r(t,2.2,3.4));m=camera(T,'quieto5',mix(.40,.66,k),mix(.55,.42,k),mix(1.04,1.40,k)+.03*t/4,dx=16-10*t,dz=.08*t/4);c=T.c;x,y=m(.40,.30);halo(c,x,y,520,(255,220,130),.20+.03*math.sin(g*9));motas(c,g,24)
    if .85<t<2.3:placa(c,'NÃO FALOU NADA',1400,950,110,t-.9,rot=-3,sem=6)
    if t>3.2:X,Y=m(.77,.16);letreiro(c,'?',X,max(Y-30,190),170,t=t-3.25,rot=8)
    vinheta(T.a,.5);corte(T,t,0,60,.1)
som(187.5,'risca',-1);som(188.3,'placa',-3);som(190.55,'pop2',-2)
def c5_regua(T,t,g):# a régua de radiação: 5 aqui, 2.000 lá longe
    c=T.c;t2=197.95-192.05;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(16,60,70),skia.Color(6,20,34)])));PX_=62.;v=5.;ini,fim=196.85-192.05,199.35-192.05;u=suave(r(t,ini,fim));u=mix(u,entra(r(t,ini,fim)),.3) if t<fim else 1;cam=mix(0,2000,u);xc=mix(420,1240,u);X=lambda a:xc+(a-cam)*PX_;dv=(suave(r(t+.04,ini,fim))-suave(r(t,ini,fim)))/.04
    for i in range(8):x=((i*300-cam*PX_*.10)%2400)-200;c.drawCircle(x,190+60*(i%3),4+i%3,tin(VERD,.4))
    c.drawRect(skia.Rect.MakeLTRB(-10,610,W+10,840),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-10,622,W+10,828),tin(AMAR));c.drawRect(skia.Rect.MakeLTRB(-10,622,W+10,650),tin(BRA,.5));a0=int(cam-xc/PX_)-1
    for a in range(max(0,a0),a0+int(W/PX_)+4):
        x=X(a);h=110 if a%10==0 else 78 if a%5==0 else 44;c.drawLine(x,622,x,622+h,tin(ESC,1,9 if a%5==0 else 5))
        if a%10==0 and dv<.12:texto(c,str(a),x,806,58,ESC,'Bangers')
    if X(0)>-100:c.drawRect(skia.Rect.MakeLTRB(X(0),470,X(5),610),tin(VERM,.9*sai(r(t,1.7,2.0))));c.drawRect(skia.Rect.MakeLTRB(X(0),470,X(5),610),tin(ESC,sai(r(t,1.7,2.0)),9))
    if t>1.55 and X(5)>-400:x=X(5);letreiro(c,'5',x+30,400,300,BRA,t=t-1.58,rot=-3);t>2.1 and placa(c,'CORPO INTEIRO',x+560,330,100,t-2.15,cor=BRA,rot=2,sem=6);t>2.95 and placa(c,'JÁ COSTUMA MATAR',x+590,500,100,t-3.0,cor=VERM,letra=BRA,rot=-2,sem=7)
    if X(2000)<W+900:
        x=X(2000);p=skia.Path();p.moveTo(x,610);p.lineTo(x-46,520);p.lineTo(x+46,520);p.close();c.drawPath(p,tin(ESC,1,24));c.drawPath(p,tin(CIANO));tt=t-fim+.12
        if tt>0:letreiro(c,'2.000',x,430,360,CIANO,cor2=(40,150,240),t=tt,rot=-3);tt>.7 and placa(c,'OU MAIS',x-20,960,110,tt-.7,rot=-2,sem=8)
    texto(c,'dose de radiação, em grays',40,1040,40,BRA,'Outfit','e',.8)
    vinheta(T.a,.5);corte(T,t,0,60,.1);abala(T.a,1,*(treme(t,fim,22,.4) if t>fim else (0,0)))
    if dv>.2:borrao(T.a,min(150,dv*170),0)
som(193.7,'impacto',-4);som(194.25,'placa',-3);som(195.1,'placa',-3);som(196.95,'corre_regua',0);som(199.35,'impacto',0)
def c5_rosto(T,t,g):# a cara do personagem incha
    k=sai(r(t,.45,1.0));fala(T,t,g,'verm','rosto5',[(0,dict(NEUTRO,vira=0,luz=.3)),(.42,dict(te='aberta',td='aberta',mex=-120,mey=-140,mer=30,cote=.5,mdx=120,mdy=-140,mdr=-30,cotd=-.5,boch=1,casq=.5,cesc=1.10,abe=.55,abd=.55,verm=.35,se=-14,sd=-14))],[(.42,'boch',9),(.42,'cy',-160)],e=1.10,linhas=(('INCHOU',380,430,200,AMAR,.55,-7),),sem=34,dur=2.5)
som(200.98,'enche',2)
def c5_hosp(T,t,g):
    k=suave(r(t,.55,1.7));m=camera(T,'hospital5',mix(.40,.68,k),.48,mix(1.06,1.26,k),dx=18-14*t,dz=.07*t);c=T.c
    if t<1.1:placa(c,'MOSCOU',430,920,150,t-.12,cor=CIANO,rot=-4,sem=5,some=0) if False else placa(c,'MOSCOU',430,920,150,t-.12,cor=CIANO,rot=-4,sem=5)
    neveca(c,g,16,60,20,a=.35,rmax=5);vinheta(T.a,.55);corte(T,t,0,60,.1)
som(202.05,'placa',-1)
_FD=(('1','2'),('2','3'),('3','4'),('4','5'),('5','6'),('6','7'),('7','15'),('15','30'));_TD=(.10,.20,.30,.40,.50,.62,1.10,1.62)
def c5_dias(T,t,g):
    m=camera(T,'dias5',.5,.5,1.04+.10*suave(t/3.2),dx=14-9*t,dz=.06*t);c=T.c;motas(c,g,46,(255,236,180),a=.8);j=[i for i,x in enumerate(_TD) if t>=x];i=j[-1] if j else 0;u=(t-_TD[i])/.22 if j else 0;folhinha(c,_FD[i],1290,380,1.25,t+.2,vira=lim(u))
    if t>2.15:carimbo(c,'NÃO MORREU',1180,900,t-2.2,-5,cor=(40,170,90),tam=120)
    vinheta(T.a,.4);corte(T,t,0,60,.1)
for i,x in enumerate(_TD):som(204.25+x,'papel',-5+.5*i)
som(206.45,'carimbo',0)
def c5_fino(T,t,g):# o feixe ao lado de um fio de cabelo e de um lápis
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H*.45),1200,[skia.Color(16,54,96),skia.Color(4,10,30)])));cenas.grade_rx(c,t,(80,160,240));k=sai(r(t,.12,.7))
    p=skia.Path();p.addRoundRect(skia.Rect.MakeLTRB(-60,560,1500,740),18,18);c.save();c.translate(-1500*(1-sai(r(t,.0,.4))),0);c.drawPath(p,tin(ESC,1,24));c.drawRect(skia.Rect.MakeLTRB(-60,560,1440,620),tin((255,214,60)));c.drawRect(skia.Rect.MakeLTRB(-60,620,1440,680),tin((250,180,20)));c.drawRect(skia.Rect.MakeLTRB(-60,680,1440,740),tin((214,140,10)));q=skia.Path();q.moveTo(1440,560);q.lineTo(1700,650);q.lineTo(1440,740);q.close();c.drawPath(q,tin(ESC,1,24));c.drawPath(q,tin((244,214,170)));q=skia.Path();q.moveTo(1622,623);q.lineTo(1700,650);q.lineTo(1622,677);q.close();c.drawPath(q,tin((60,56,70)));c.restore()
    feixe(c,-60,370,W+60,370,k,11,t=t);t>.75 and placa(c,'O FEIXE',420,230,120,t-.75,cor=CIANO,rot=-3,sem=5,alvo=(760,368));t>.3 and placa(c,'UM LÁPIS',420,900,120,t-.3,rot=2,sem=7,alvo=(760,720));t>1.45 and letreiro(c,'FINO DEMAIS',1330,960,190,BRA,t=t-1.48,rot=-3)
    vinheta(T.a,.55);corte(T,t,0,60,.1)
som(207.75,'papel',-3);som(208.25,'feixe_',-5);som(208.95,'baquinho',0)
def c5_estreito(T,t,g):
    m=camera(T,'estreito5',.5,.5,1.05+.16*suave(t/2.6),dx=20-16*t,dz=.10*t/2.6);c=T.c
    if t>1.35:placa(c,'SÓ POR AQUI',1420,250,130,t-1.4,cor=CIANO,rot=4,sem=5,alvo=m(.62,.50));t>1.75 and placa(c,'O RESTO, INTEIRO',480,930,116,t-1.8,cor=(110,230,130),rot=-3,sem=8)
    vinheta(T.a,.5);corte(T,t,0,60,.1)
som(210.35,'baque',-3);som(211.35,'placa',-3);som(211.8,'placa',-4)
def c5_preco(T,t,g):# raio X com o que ficou para sempre
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H*.45),1200,[skia.Color(90,20,44),skia.Color(24,4,18)])));cenas.grade_rx(c,t,(240,90,120));e=1.30+.03*t;perfil(c,960,520,e,(255,130,150));O=(960-30*e,520+40*e)
    letreiro(c,'TEVE UM PREÇO',W/2,170,150,t=t-.10,rot=-3)
    if t>1.30:x,y=O;k=sai(r(t,1.3,1.6));c.drawLine(x-70,y-70,x-70+140*k,y-70+140*k,tin(ESC,1,34));c.drawLine(x-70,y-70,x-70+140*k,y-70+140*k,tin(VERM,1,18));placa(c,'AUDIÇÃO DE UM LADO',420,800,98,t-1.35,cor=VERM,letra=BRA,rot=-3,sem=5,alvo=(x-50,y+30))
    if t>2.75:placa(c,'CONVULSÕES',1560,420,110,t-2.8,cor=VERM,letra=BRA,rot=4,sem=8,alvo=(960+40*e,520-150*e))
    vinheta(T.a,.6);corte(T,t,0,60,.1)
som(212.75,'estampa',-3);som(213.95,'placa',-2);som(215.4,'placa',-2)
def c5_espelho(T,t,g):
    m=camera(T,'espelho5',.5,.46,1.05+.12*suave(t/2.2),dx=14-10*t,dz=.08*t);c=T.c;t>.62 and placa(c,'METADE PAROU',1440,930,130,t-.65,cor=VERM,letra=BRA,rot=-3,sem=6);vinheta(T.a,.6);corte(T,t,0,60,.1)
som(217.2,'placa',-2)
def _ruga(c,k,l):
    """rugas em metade do rosto desenhado do personagem não: usa um retrato só de traço"""
def c5_rugas(T,t,g):# metade envelhece, a outra não
    c=T.c;palco(T,g,'roxo');k=suave(r(t,.6,2.7));x,y,e=960,560,1.
    cab=oval(x,y-10,300,372);cor_=(238,196,158);sem_=tin((206,158,122),1,10)
    c.save();s=elast(t+.05,2.4,7);c.translate(x,y);c.scale(s,s);c.translate(-x,-y);c.drawPath(cab,tin(ESC,1,34))
    for l in(-1,1):o=oval(x+l*300,y+10,52,76);c.drawPath(o,tin(ESC,1,30));c.drawPath(o,tin((222,176,138)))
    c.drawPath(cab,tin(cor_));cb=skia.Path();cb.moveTo(x-312,y-60);cb.cubicTo(x-340,y-470,x+340,y-470,x+312,y-60);cb.cubicTo(x+250,y-250,x+90,y-262,x,y-262);cb.cubicTo(x-90,y-262,x-250,y-250,x-312,y-60);cb.close();c.drawPath(cb,tin(ESC,1,24));c.drawPath(cb,tin((58,40,34)))
    c.save();c.clipRect(skia.Rect.MakeLTRB(x,0,W,H));c.drawPath(cb,tin((226,228,236),k));c.restore()# o lado que envelhece fica grisalho
    for l in(-1,1):
        ex=x+l*122;c.drawPath(oval(ex,y-60,46,34),tin(ESC,1,16));c.drawPath(oval(ex,y-60,46,34),tin(BRA));c.drawCircle(ex,y-60,20,tin((60,40,30)));c.drawCircle(ex-6,y-67,6,tin(BRA));c.drawPath(seg((ex-62,y-126),(ex,y-146),(ex+62,y-126)),tin(ESC,1,26));c.drawPath(seg((ex-58,y-126),(ex,y-144),(ex+58,y-126)),tin((58,40,34) if l<0 else _misc_((58,40,34),(214,216,226),k),1,15))
    c.drawPath(seg((x-8,y-40),(x-26,y+66),(x+22,y+72)),tin(ESC,1,12));c.drawPath(seg((x-96,y+176),(x,y+182),(x+96,y+160)),tin(ESC,1,15))
    R_=[((x+34,y-206),(x+130,y-222),(x+216,y-186)),((x+40,y-168),(x+130,y-186),(x+206,y-160)),((x+186,y-70),(x+216,y-96),(x+246,y-104)),((x+190,y-50),(x+224,y-52),(x+258,y-50)),((x+184,y-30),(x+212,y-12),(x+244,y)),((x+78,y-6),(x+124,y+10),(x+168,y-6)),((x+70,y+60),(x+136,y+120),(x+140,y+190)),((x+176,y+40),(x+212,y+110),(x+198,y+180)),((x+30,y+240),(x+80,y+250),(x+120,y+232))]
    for i,q in enumerate(R_):
        u=lim(k*len(R_)*1.15-i)
        if u>0:c.drawPath(seg(*q),tin((150,96,70),u,10))
    c.restore();c.drawLine(x,60,x,H-40,tin(ESC,.9,18));d=tin(AMAR,1,8);d.setPathEffect(skia.DashPathEffect.Make([34,22],-t*90));c.drawLine(x,60,x,H-40,d)
    a=int(1978+30*k);letreiro(c,str(a),1580,330,170,BRA,t=t-.5,rot=4);t>.25 and placa(c,'PARALISADA',370,850,110,t-.3,cor=CIANO,rot=-4,sem=5);t>1.9 and placa(c,'GANHA RUGAS',1560,850,110,t-1.95,rot=3,sem=7)
    vinheta(T.a,.4);corte(T,t,0,60,.1)
def _misc_(a,b,k):return tuple(int(mix(u,v,k)) for u,v in zip(a,b))
som(218.75,'placa',-3);som(220.4,'placa',-3)
for i in range(7):som(219.15+i*.24,'tique',-7)
def c5_tese(T,t,g):
    m=camera(T,'tese5',.5,.5,1.04+.12*suave(t/3),dx=20-13*t,dz=.08*t);c=T.c;rg=np.random.default_rng(5)
    for i in range(46):
        x=rg.uniform(0,W);y=(rg.uniform(-900,0)+t*rg.uniform(420,760));s=rg.uniform(9,18)
        if y>-20:c.save();c.translate(x+30*math.sin(t*3+i),y);c.rotate(t*260+i*50);q=skia.Rect.MakeLTRB(-s,-s*.55,s,s*.55);c.drawRect(q.makeOutset(4,4),tin(ESC));c.drawRect(q,tin((AMAR,CIANO,VERM,BRA)[i%4]));c.restore()
    if t<2.0:placa(c,'DOUTORADO',470,930,150,t-.55,rot=-4,sem=6)
    else:placa(c,'E VOLTOU A TRABALHAR',W/2,950,120,t-2.0,cor=CIANO,rot=-2,sem=8)
    vinheta(T.a,.4);corte(T,t,0,60,.1)
som(222.7,'festa',-2);som(222.75,'placa',-2);som(224.15,'placa',-2)
def c5_onde(T,t,g):
    fala(T,t,g,'azul','onde5',[(0,dict(NEUTRO,te='aberta',td='aberta',mex=-160,mey=10,mer=-60,cote=.5,mdx=160,mdy=10,mdr=60,cotd=-.5,se=-14,sd=-14,crot=-8)),(.45,dict(crot=9,ox=.4))],[(0,'y',-260)],e=1.0,linhas=(('ADIVINHA ONDE',W/2,175,170,AMAR,.05,-3),),sem=35,dur=2)
som(225.5,'pop',0)
def c5_volta(T,t,g):# as luzes se acendem uma a uma
    m=camera(T,'volta5',.5,.52,1.04+.12*suave(t/1.6),dx=16-14*t,dz=.10*t);c=T.c;motas(c,g,40,VERD);letreiro(c,'NA MESMA MÁQUINA',W/2,980,160,t=t-.12,rot=-2,passo=.018);vinheta(T.a,.6);corte(T,t,0,60,.1)
som(226.5,'interruptor',0);som(226.75,'interruptor',-2);som(227.0,'interruptor',-4)
def c5_placa(T,t,g):# a placa que faltava; o feixe fecha num ponto e vira floco
    camera(T,'tunel5',.45,.5,1.16,dx=8*math.sin(t),brilho=.6);c=T.c;motas(c,g,30,VERD);k=elast(t,2.4,6.5);tc=.78
    c.save();c.translate(560,mix(-500,430,min(1,k)) if k<1 else 430+(k-1)*300);c.rotate(-4+4*math.exp(-t*3)*math.sin(t*12));q=skia.Rect.MakeLTRB(-420,-230,420,230)
    for l in(-300,300):c.drawLine(l,-900,l,-230,tin(ESC,1,16));c.drawLine(l,-900,l,-230,tin((180,184,200),1,6))
    c.drawRoundRect(q.makeOffset(12,18),30,30,tin(ESC,.6));c.drawRoundRect(q.makeOutset(10,10),36,36,tin(ESC));c.drawRoundRect(q,28,28,tin(AMAR));c.drawRoundRect(q.makeInset(18,18),18,18,tin(ESC,1,9));letreiro(c,'NÃO COLOQUE',0,-60,130,ESC,cor2=ESC,borda=AMAR,rot=0,t=9,fundo=None);letreiro(c,'A CABEÇA AQUI',0,90,130,VERM,cor2=(170,10,40),borda=BRA,rot=0,t=9,fundo=None);c.restore()
    P=ator('placa5',2,[(0,dict(NEUTRO,vira=-.5,ox=-.8,oy=-.5)),(.36,dict(te='aberta',td='aberta',mex=-70,mey=-330,mer=60,cote=.6,mdx=70,mdy=-330,mdr=-60,cotd=-.6,abe=1.3,abd=1.3,se=-20,sd=-20,ox=0,oy=0,vira=0,agacha=.3))],[(.36,'cy',200)],semente=36,pisca=False);desenha(c,P(t),1440,1050,.92)
    vinheta(T.a,.55);corte(T,t,90,70,.1)
    if t>tc:u=suave(r(t,tc,1.12));iris(c,W/2,H/2,mix(1300,7,u),(8,20,40));q=tin(BRA,u);q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,10));c.drawCircle(W/2,H/2,16*u,q);u>.98 and c.drawCircle(W/2,H/2,9,tin(BRA))
som(227.75,'metalzinho',-1);som(228.05,'pop',-1);som(228.45,'feixe_',-5)
CENAS5=[(138.93,c5_titulo),(139.75,c5_mapa),(142.55,c5_fisico),(144.8,c5_acel),(147.05,c5_anel),(148.95,c5_corre),(151.1,c5_defeito),(152.5,c5_inclina),(153.85,c5_alarme),(158.42,c5_clarao),(159.7,c5_sois),(162.02,c5_perfil),(165.5,c5_sentiu),(167.1,c5_nada),(169.8,c5_voce),(173.15,c5_opcoes),(183.35,c5_certa),(184.9,c5_apaga),(187.35,c5_quieto),(192.05,c5_regua),(200.52,c5_rosto),(201.85,c5_hosp),(204.25,c5_dias),(207.4,c5_fino),(209.95,c5_estreito),(212.6,c5_preco),(216.45,c5_espelho),(218.55,c5_rugas),(222.05,c5_tese),(225.4,c5_onde),(226.38,c5_volta),(227.7,c5_placa)]
