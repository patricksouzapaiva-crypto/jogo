"""Caso 3: o pesadelo (329,57 a 417,90)."""
from pecas5 import *
PEL=(92,56,40)
def amb(c,x,y,L,g,rot=0.,vira=False,a=1.,passo=0.,ant=1.,luz=1.12,borda=5,cor=None):
    """o amblipígio real recortado (foto), com as pernas que a foto cortou completadas em desenho; (x,y) é o centro do corpo"""
    e=L/900.;co=cor or PEL;c.save();c.translate(x,y);c.rotate(rot);c.scale(e*(-1 if vira else 1),e);c.translate(-390,-300);S=[]
    def p(pts):q=vaso_(pts);S.append(q);return q
    s=lambda k,am=1:am*math.sin(g*2.1+k)
    w1=vaso_([(4,142),(-150,30+30*s(0)),(-330,40+60*s(.6)),(-470,190+80*s(1.2)),(-520,330+90*s(1.6))]);w2=vaso_([(590,2),(660,-170+30*s(2)),(820,-250+50*s(2.6)),(1000,-190+70*s(3.2)),(1130,-60+80*s(3.7))])
    P=[vaso_([(4,45),(-90,60),(-160,170+10*s(4)),(-200,330)]),vaso_([(2,290),(-30,380),(-60,470),(-110,560)]),vaso_([(385,4),(400,-70),(330,-170),(250,-240)]),vaso_([(480,4),(484,-80),(560,-190),(620,-270)]),vaso_([(894,352),(960,430),(1000,520),(1020,600)]),vaso_([(604,672),(580,730),(560,790),(556,840)])]
    for q in P+([w1,w2] if ant else []):
        th=q not in P;w=9 if th else 16;pt=tin(BRA,a,w+2*borda/e);pt.setStrokeCap(skia.Paint.kRound_Cap);pt.setStrokeJoin(skia.Paint.kRound_Join);c.drawPath(q,pt)
    for q in P+([w1,w2] if ant else []):
        th=q not in P;w=9 if th else 16;pt=tin(ESC,a,w+7);pt.setStrokeCap(skia.Paint.kRound_Cap);c.drawPath(q,pt);pt=tin(co if not th else (150,96,72),a,w);pt.setStrokeCap(skia.Paint.kRound_Cap);c.drawPath(q,pt)
    ator_(c,'amrec',450,339,900,a=a,luz=luz,borda=borda/e*e if 0 else borda/e*.62,sombra=False,ancora=.5,cor=cor)
    M_=c.getTotalMatrix();ends=[M_.mapXY(-520,330+90*s(1.6)),M_.mapXY(1130,-60+80*s(3.7))];c.restore();return [(q.x(),q.y()) for q in ends]
def luzinha(T,x,y,R,forca=.93,cor=(1.05,1.,.86)):
    """tudo escuro, menos o círculo da lanterna"""
    yy,xx=np.mgrid[0:H:4,0:W:4].astype(np.float32);d=np.sqrt((xx-x)**2+(yy-y)**2)/R;k=np.clip(1.25-d,0,1);k=k*k*(3-2*k)*forca+(1-forca);k=cv2.resize(k,(W,H),interpolation=cv2.INTER_LINEAR)[...,None];T.a[...,:3]=(T.a[...,:3]*k*np.float32(cor)).clip(0,255).astype(np.uint8)
def lanterna_(f,p0,p1,R0,R1,d,forca=.93):
    def h(T,t,g):
        f(T,t,g);k=suave(r(t,0,d));luzinha(T,mix(p0[0],p1[0],k)+26*math.sin(g*1.3),mix(p0[1],p1[1],k)+18*math.sin(g*1.7+1),mix(R0,R1,k),forca)
    return h
def titulo3(T,t,g):palco(T,g,'verm');titulo(T,t,3,'O PESADELO')
def respira(T,t,g):
    foto(T,'am_Phrynus08',t,.5,.55,1.02,1.30,4.3,cx1=.5,cy1=.66,vin=.6,cred=False);k=suave(r(t,0,1.1));b=1+.03*math.sin(g*5.5);luzinha(T,W/2,mix(980,600,k),mix(260,900,k)*b,.95);fcred(T.c,'am_Phrynus08',9)
def meio(T,t,g):# patas finas, compridas: meio metro de uma ponta à outra
    palco(T,g,'roxo');c=T.c;E=amb(c,W/2,430,640,g);k=sai(r(t,1.1,1.8))
    if k>0:
        x0,x1=min(p[0] for p in E),max(p[0] for p in E);m=(x0+x1)/2;a,b=mix(m,x0,k),mix(m,x1,k);y=845
        for w,co in((30,ESC),(14,AMAR)):c.drawLine(a,y,b,y,tin(co,1,w));c.drawLine(a,y-46,a,y+46,tin(co,1,w));c.drawLine(b,y-46,b,y+46,tin(co,1,w))
        for p in E:
            for i in range(8):yy=mix(p[1]+30,y-60,i/7);c.drawCircle(p[0],yy,6,tin(BRA,.8*k))
        placa(c,'MAIS DE MEIO METRO',W/2,975,120,t-1.75,rot=0,sem=5)
    fim_(T,t)
def magia(T,t,g):# num filme de bruxos, na aula das maldições
    ceu_(T,(44,24,92),(12,8,34));c=T.c;motas(c,g,40,(255,226,150));P=ator('magia',3.8,[(0,dict(NEUTRO,te='punho',mex=-130,mey=-40,mer=-40,td='aberta',mdx=100,mdy=70,mdr=120,vira=-.6,ox=-.8,sd=10,se=10)),(.6,dict(mex=-160,mey=-90,mer=-60)),(1.3,dict(mex=-120,mey=-100,mer=-30)),(2.0,dict(mex=-160,mey=-80,mer=-60))],[],semente=41,pisca=False);p=P(t);X,Y,E=1430,1040,1.02
    ax,ay=640+30*math.sin(g*2),460+40*math.sin(g*1.6);v0=(X+(p.mex-84)*E,Y+(p.mey-300)*E)
    q=skia.Path();q.moveTo(ax+210,ay+30)
    for i in range(1,24):u=i/24;q.lineTo(mix(ax+210,v0[0]-190,u)+0,mix(ay+30,v0[1]-150,u)+34*math.sin(u*12-g*9)*math.sin(u*3.14))
    brilhante(c,q,(190,120,255),11);halo(c,ax,ay,520,(150,90,255),.8);amb(c,ax,ay,520,g,rot=10*math.sin(g*1.4));desenha(c,p,X,Y,E)
    c.save();c.translate(X+(p.mex-72)*E,Y+(p.mey-330)*E);c.rotate(-52);c.drawLine(-60,0,0,0,tin(ESC,1,1)) ;w=skia.Path();w.addPoly([P2(-9,60),P2(9,60),P2(5,-240),P2(-5,-240)],True);c.drawPath(w,tin(ESC,1,16));c.drawPath(w,tin((150,92,48)));halo(c,0,-240,90,(220,170,255));c.drawCircle(0,-240,13,tin(BRA));c.restore()
    c.save();c.translate(X+34,Y-622*E);c.rotate(13+p.crot);c.scale(.86,.86);h=skia.Path();h.moveTo(-250,70);h.quadTo(0,150,250,70);h.quadTo(190,20,128,16);h.lineTo(60,-210);h.quadTo(20,-300,-70,-270);h.quadTo(-10,-240,-20,-200);h.lineTo(-120,16);h.quadTo(-190,24,-250,70);h.close();c.drawPath(h,tin(BRA,1,30));c.drawPath(h,tin(ESC,1,17));c.drawPath(h,tin((86,48,160)));b=skia.Path();b.moveTo(-124,20);b.quadTo(0,66,130,20);b.lineTo(118,-26);b.quadTo(0,16,-108,-26);b.close();c.drawPath(b,tin(AMAR));c.drawPath(b,tin(ESC,1,8));c.restore()
    placa(c,'NO FILME DO HARRY POTTER',620,930,96,t-.75,rot=-2,sem=6);fim_(T,t)
def brasil(T,t,g):mapa(T,t,(-20,10),(-53,-12),420,820,{'Brazil'},'TEM NO BRASIL',ini=.0,dur=.8,tl=.55,lx=1400,ly=300,tam=130)
def escuro(T,t,g):# no escuro
    lento(T,'am_braco2',t,.2,.55,1.04,1.12,d=2,cy=.4,brilho=.9);luzinha(T,mix(2000,1040,suave(r(t,.2,1.2))),520,420,.965)
def sobe(T,t,g):lento(T,'am_braco3',t,.1,.62,1.05,1.24,d=3.5,cx=.42,cy=.55,brilho=1.3);luzinha(T,860,540,840,.84)
def deixaria(T,t,g):# a única pergunta do vídeo
    lento(T,'am_braco3',t,2.3,.42,1.24,1.34,d=5.5,cx=.42,cy=.45,brilho=1.3,corta=False);luzinha(T,900,520,mix(860,740,r(t,0,3)),.84);c=T.c
    letreiro(c,'VOCÊ',330,400,190,BRA,t=t-.05,rot=-4);letreiro(c,'DEIXARIA?',345,590,176,t=t-.32,rot=-4)
def podia(T,t,g):# pois podia deixar
    palco(T,g,'verde' if 0 else 'azul');c=T.c;P=ator('podia',2.0,[(0,dict(NEUTRO,te='aberta',mex=-150,mey=-60,mer=-60,abe=1.35,abd=1.35,se=-22,sd=-22,boca=.6,vira=-.5,ox=-.9,oy=-.2,td='aberta',mdx=100,mdy=30,mdr=60)),(.55,dict(abe=1.,abd=1.,se=-4,sd=-4,boca=.05)),(.9,dict(td='joia',mdx=140,mdy=-20,mdr=10,se=-10,sd=4,ox=.2,oy=0,vira=.2,luz=1,lampy=-60,abd=.8))],[],semente=42,pisca=False);p=P(t);E=1.02;desenha(c,p,W/2+60,1040,E);amb(c,W/2+60+(p.mex-265)*E,1040+(p.mey-400)*E,400,g,rot=-10)
    letreiro(c,'PODIA!',1520,420,220,(120,255,170),t=t-.6,rot=5);fim_(T,t)
def carimbos(T,t,g):# veneno zero, ferrão não tem
    palco(T,g,'azul');c=T.c;amb(c,W/2,500,760,g);selo_(c,'VENENO: 0',520,850,t-.12,(20,150,80),-8,170);selo_(c,'FERRÃO: 0',1420,850,t-1.12,(20,150,80),6,170);treme_(T,t,.24,14,.25);treme_(T,t,1.24,14,.25);fim_(T,t)
def foge(T,t,g):# quando vê gente, o que ele faz é correr. De medo.
    palco(T,g,'verm' if 0 else 'roxo');c=T.c;c.drawRect(skia.Rect.MakeLTRB(-10,900,W+10,H+10),tin((60,34,92)));c.drawLine(-10,900,W+10,900,tin(ESC,1,12))
    P=ator('foge',4.2,[(0,dict(NEUTRO,vira=.6,ox=.8,te='aberta',mex=-110,mey=30,mer=-40)),(.8,dict(te='voce' if 'voce' in M.MAOS else 'aberta',mex=-90,mey=0,se=-14,sd=-14,boca=.3)),(2.2,dict(se=-20,sd=-8,boca=.1,vira=.9,ox=1,td='aberta',mdx=150,mdy=20,mdr=70)),(3.1,dict(se=6,sd=-14,te='aberta',mex=-70,mey=60))],[],semente=43,pisca=False);desenha(c,P(t),430,1030,.98)
    k=entra(r(t,1.0,2.6));x=mix(1080,2600,k)+(8*math.sin(g*50) if .55<t<1.05 else 0);y=690-22*abs(math.sin(t*22))*(t>1.0)
    if t>1.0:
        for i in range(9):u=(t*2.6+i/9)%1;c.drawCircle(x-260-200*u,900-40*u-(i%3)*26,46*(1-u)+8,tin((206,190,232),.75*(1-u)*(1-r(t,2.2,2.7))))
    if x<2500:amb(c,x,y,560,g*(4 if t>1 else 1),rot=(4*math.sin(t*30) if t>1 else 0))
    .5<t<1.3 and letreiro(c,'!',1090,330,300,t=t-.5,rot=6);t>2.75 and letreiro(c,'DE MEDO',1290,520,250,BRA,t=t-3.0,rot=-4);fim_(T,t)
def _olho(c,x,y,R,g,k=1.):
    c.save();c.translate(x,y);c.scale(k,k);c.drawCircle(0,0,R+16,tin(BRA));c.drawCircle(0,0,R+8,tin(ESC));c.drawCircle(0,0,R,tin(BRA));px,py=R*.34*math.sin(g*2.2),R*.30*math.cos(g*1.6);c.drawCircle(px,py,R*.52,tin(ESC));c.drawCircle(px-R*.2,py-R*.2,R*.16,tin(BRA));c.restore()
def saoolhos(T,t,g):# são os olhos dele
    ceu_(T,(30,26,70),(8,8,26));c=T.c;motas(c,g,30,(160,170,230));E=amb(c,W/2,560,620,g,luz=1.2)
    for i,p in enumerate(E):_olho(c,p[0],p[1],86,g+i*2,elast(t-.42-i*.14,2.8,7) if t>.42+i*.14 else 0)
    placa(c,'ENXERGA MUITO MAL',W/2,960,110,t-1.55,rot=-1,sem=4);fim_(T,t,.55)
def tateia(T,t,g):lento(T,'am_costas',t,.4,.8,1.25,1.42,d=2.2,cx=.55,cy=.2,brilho=1.7);luzinha(T,mix(760,1120,suave(r(t,0,1.8))),470,720,.86)
def _cor(c,x,y,e,a=1.,cor=(255,80,120)):
    h=skia.Path();h.moveTo(0,30);h.cubicTo(-44,0,-34,-34,-12,-30);h.cubicTo(-4,-28,0,-20,0,-16);h.cubicTo(0,-20,4,-28,12,-30);h.cubicTo(34,-34,44,0,0,30);c.save();c.translate(x,y);c.scale(e,e);c.drawPath(h,tin(BRA,a,16));c.drawPath(h,tin(ESC,a,9));c.drawPath(h,tin(cor,a));c.restore()
def namoro(T,t,g):# 390.85 -> 397.85 : a patinha encosta de leve; oito horas
    ceu_(T,(92,30,84),(30,12,50));c=T.c;halo(c,W/2,460,760,(255,120,170),.55);motas(c,g,34,(255,190,214));k=suave(r(t,.5,2.4));xa,xb=mix(300,520,k),1430;ya=560+8*math.sin(g*2);amb(c,xb,560+8*math.sin(g*2+2),560,g+1,ant=0,rot=6);amb(c,xa,ya,480,g,ant=0,rot=-6)
    k2=suave(r(t,1.6,2.8))
    for j in(0,1):# as patinhas dele tocam nela
        to=(1240-40*j+10*math.sin(g*5+j),430+190*j+16*math.sin(g*4+j*2));fr=(xa+110,470+60*j);e=(mix(fr[0]+160,to[0],k2),mix(260+520*j,to[1],k2));q=skia.Path();q.moveTo(*fr);q.cubicTo(fr[0]+160,fr[1]-250+430*j,e[0]-260,e[1]-230+420*j,*e)
        for w,co in((22,BRA),(14,ESC),(8,(178,112,84))):z=tin(co,1,w);z.setStrokeCap(skia.Paint.kRound_Cap);c.drawPath(q,z)
        if t>2.5:u=(t*1.3+j*.5)%1;c.drawCircle(*e,16+40*u,tin(BRA,.8*(1-u),6))
    for i in range(9):
        u=(t*.34+i/9)%1
        if t>2.2:_cor(c,W/2+60+190*math.sin(i*2.4+t),620-480*u,(.7+.5*((i*7)%3)/2)*min(1,u*6),(1-u)*r(t,2.2,2.6))
    if t>3.6:crono(c,8*suave(r(t,3.9,5.0)),t-3.6,g,W/2-150,930,1.55,uni='HORAS',cor=(255,190,214))
    fim_(T,t,.45)
def dezenas(T,m,t,g):t>4.65 and letreiro(T.c,'DEZENAS',480,900,230,t=t-4.65,rot=-4)
def fotomae(T,t,g):# olha essa foto: a mesma do começo, agora de perto
    k=suave(r(t,1.1,2.6));m=foto(T,'am_Heterophrynus00',t,mix(.5,.565,k),mix(.5,.46,k),1.02+1.35*k,1.10+1.45*k,5.6,vin=.5);c=T.c
    if t<1.0:
        a=1-r(t,.0,.12);flash(T.a,a*.8) if a>0 else 0
    t>1.7 and t<4.6 and laco(c,*m(.572,.462),330,300,t-1.85,fim=2.7);t>2.1 and t<4.5 and placa(c,'FILHOTES',1500,900,150,t-2.2,rot=-3,sem=4);dezenas(T,m,t,g)
def cansada(T,t,g):# era só uma mãe cansada
    ceu_(T,(48,40,104),(20,16,52));c=T.c;motas(c,g,26,(255,236,190));x,y=1120,600+6*math.sin(g*2.4);amb(c,x,y,800,g*.6,rot=3*math.sin(g*1.2));rg=np.random.default_rng(3)
    for i in range(11):# os filhotes por cima das costas
        a=float(rg.uniform(0,6.28));d=float(rg.uniform(0,1));bx=x-5+62*d*math.cos(a);by=y-135+86*d*math.sin(a)+3*math.sin(g*7+i);u=elast(t-.15-i*.05,3,8) if t>.15+i*.05 else 0;c.save();c.translate(bx,by);c.rotate(math.degrees(a));c.scale(u,u)
        for s in(-1,1):
            for j in(-1,0,1):c.drawLine(0,0,j*16+4*math.sin(g*8+i),s*30,tin(ESC,1,7));c.drawLine(0,0,j*16+4*math.sin(g*8+i),s*30,tin((255,214,190),1,3.5))
        c.drawPath(M.oval(0,0,21,14),tin(ESC));c.drawPath(M.oval(0,0,16,10),tin((255,226,204)));c.restore()
    P=ator('cansada',3.6,[(0,dict(NEUTRO,te='segura',td='segura',mex=-40,mey=30,mer=60,mdx=60,mdy=30,mdr=-20,vira=.6,ox=.9,se=8,sd=8)),(1.4,dict(se=12,sd=12,boca=.05,crot=6,abe=.8,abd=.8))],[],semente=44,pisca=True);p=P(t);E=.86;X,Y=360,1040;desenha(c,p,X,Y,E)
    q=skia.Path();fx,fy=X+30*E,Y-235*E;q.moveTo(fx-100,fy-56);q.quadTo(fx,fy-40,fx+100,fy-56);q.quadTo(fx+70,fy+10,fx+34,fy+66);q.quadTo(fx,fy+80,fx-34,fy+66);q.quadTo(fx-70,fy+10,fx-100,fy-56);q.close();c.drawPath(q,tin(BRA,1,24));c.drawPath(q,tin(ESC,1,14));c.drawPath(q,tin((250,250,255)));c.drawPath(q,tin((190,210,240),.5,5))
    for i in range(3):u=(t*.5+i/3)%1;letreiro(c,'z',1420+90*u+i*16,330-190*u,60+70*u,BRA,t=9 if t>1.6 else 0,rot=10)
    placa(c,'SÓ UMA MÃE CANSADA',1130,960,120,t-1.15,rot=-1.5,sem=5);fim_(T,t,.5)
def atencao(T,t,g):
    palco(T,g,'roxo');c=T.c;P=ator('atenc',2.2,[(0,dict(APONTA)),(.3,dict(te='punho' if 0 else 'aponta',se=-14,sd=4,boca=.25,crot=-4)),(1.1,dict(crot=4,boca=.1))],[],semente=45,pisca=False);desenha(c,P(t),W/2-260,1040,1.06);letreiro(c,'O PRÓXIMO...',1330,460,190,t=t-.75,rot=-4);fim_(T,t)
def galho(T,t,g):# a lanterna sobe pelo bambu e acha dois olhos
    k2=suave(r(t,2.0,4.3));m=lento(T,'lo_bambu2',t,.15,.33,1.05,1.05+.0*k2,d=4.6,cx=.62,cy=.25,wb=(2.0,1.95,2.4),brilho=1.15,cred=False);k=suave(r(t,.4,2.5));luzinha(T,mix(700,1235,k)+20*math.sin(g*1.4),mix(1060,mix(400,150,r(t,2.5,4.7)),k)+14*math.sin(g*1.9),mix(230,470,suave(r(t,2.4,3.4))),.985);credito(T.c,CR['lo_bambu2'],9)
CENAS=cenas_([(329.57,titulo3),(331.1,respira),(335.3,FT('am_Phrynus10',.22,.52,1.18,1.45,P_('ESPINHOS',1420,880,160,.95,rot=-3),O_(.20,.33,210,250,.55,rot=20),cx1=.18,cy1=.45,d=2)),(337.25,FT('am_Heterophrynus07',.5,.42,1.05,1.2,d=1.6)),(338.65,FT('am_Heterophrynus05',.5,.45,1.25,1.42,d=2.7)),(341.1,meio),(345.15,magia),(348.9,brasil),(351.5,IL('caverna',.5,.5,1.04,1.5,cy1=.52,d=2.2)),(353.55,escuro),(355.05,sobe),(358.6,deixaria),(364.0,podia),(365.6,RL('am_passa',2.2,.6,1.06,1.18,.4,.4,S_('O MAIS TRANQUILO',1330,860,1.35,(20,150,80),-5,130),d=2.7)),(368.3,FT('am_Phrynus00',.42,.38,1.05,1.2,L_('AMBLIPÍGIO',W/2,920,240,.12),d=2)),(370.2,carimbos),(373.5,FT('am_Phrynus08',.40,.62,1.35,1.55,O_(.44,.63,300,170,.7),P_('ESPINHOS',1430,250,130,1.1,rot=2),d=2.8)),(376.4,foge),(380.6,FT('am_Heterophrynus03',.42,.42,1.02,1.15,S_('NÃO É ARMA',1390,880,1.55,(255,60,64),-6,150),cy1=.45,d=2.6)),(383.2,saoolhos),(386.4,tateia),(388.3,IL('interruptor',.60,.42,1.10,1.32,cx1=.66,cy1=.36,d=2.4)),(390.85,namoro),(397.85,fotomae),(403.45,RL('am_tronco2',2.1,.62,1.05,1.22,.35,.5,P_('CARREGA TODOS',1380,900,120,.5,rot=-2),d=4.4)),(407.85,cansada),(411.3,atencao),(413.2,galho),(417.9,None)])
