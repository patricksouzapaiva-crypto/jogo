"""Gancho do episódio 7 (0 -> 42.5 s). t = tempo dentro da cena; g = tempo global da narração."""
from pec7 import *
from g6 import _zoom
def bate(T,t,t0,f=16):
    s=max(0,1-(t-t0)/.3) if t>t0 else 0;s and treme5(T,int(f*s*math.sin(t*80)),int(f*.4*s*math.cos(t*67)))
def quica(t,t0,p=.40,a=.35):
    """altura 1->0 com quique, para coisa que cai"""
    u=(t-t0)/p
    if u<1:return 1-max(0,u)**2 if u>0 else 1.
    v=(t-t0-p)/(p*.7);return a*4*v*(1-v) if v<1 else 0.
def h_homem(T,t,g):# 0 -> 2.10 : esse aqui é o jack (só o homem aparece)
    fot(T,'jack',t,.60,.30,2.30,1.95,2.2,.66,.36,vin=.4,corta=False)
def h_alav(T,t,g):# 2.10 -> 3.60 : ele trabalhou nove anos
    fot(T,'jack',t,.86,.56,2.35,2.15,1.6,.84,.50,vin=.45);k=int(round(9*suave(r(t,.35,1.0))));t>.3 and letreiro(T.c,f'{k} ANO'+('S' if k!=1 else ''),500,930,210,t=9,rot=-4)
def h_ferro(T,t,g):# 3.60 -> 5.60 : numa ferrovia
    fot(T,'jack',t,.70,.38,1.55,1.62,2.2,.70,.36,vin=.4);placa(T.c,'NUMA FERROVIA',560,930,130,t-.16,rot=-2,sem=6)
def h_nao(T,t,g):# 5.60 -> 6.98 : não, não é o homem
    fot(T,'jack',t,.70,.36,1.62,1.68,1.5,.70,.35,vin=.45,corta=False);selo_(T.c,'NÃO É ELE',560,850,t-.14,rot=-9,tam=200);bate(T,t,.27,14)
def h_outro(T,t,g):# 6.98 -> 9.78 : é o outro. a câmera corre para o lado e acha o jack
    k=suave(r(t,.0,.36));u=suave(r(t,1.0,2.7));m=foto(T,'jack',9,mix(.70,.30,k)+.20*u,mix(.39,.66,k)-.105*u,mix(1.78,1.85,k)-.85*u,mix(1.78,1.85,k)-.85*u,1.,dz=0,vin=.4,cred=False,corta=False);0<k<1 and borrao(T.a,150*math.sin(math.pi*k),0)
    c=T.c;credito(c,FC['jack'],9);x,y=m(.262,.725);z=mix(1,.55,u)
    if t>.40:laco(c,x,y,250*z*1.25,390*z*1.05,t-.40);
    if t>1.55:placa(c,'JACK',250,190,160,t-1.55,rot=-3,sem=5,alvo=(x-120*z,y-400*z))
def h_funcao(T,t,g):# 9.78 -> 11.10 : ele tinha função
    m=fot(T,'jack',t,.36,.66,2.05,2.25,1.5,.34,.64,vin=.45);x,y=m(.322,.578);placa(T.c,'CUIDAR DA ALAVANCA',1330,250,120,t-.20,rot=2,sem=4,alvo=(x+30,y+30))
def _balcao(c,y=770,x0=-60,x1=W+60):
    q=skia.Rect.MakeLTRB(x0,y,x1,H+80);G=skia.GradientShader.MakeLinear;c.drawRect(q.makeOffset(0,-14),macio(ESC,.4,16));c.drawRect(skia.Rect.MakeLTRB(x0,y+44,x1,H+80),skia.Paint(Shader=G([P2(0,y),P2(0,H)],[skia.Color(150,88,50),skia.Color(84,46,36)])))
    for x in range(int(x0)+40,int(x1),310):a=skia.Rect.MakeXYWH(x,y+96,270,190);c.drawRoundRect(a,10,10,tin((70,36,30)));c.drawRoundRect(a.makeInset(9,9).makeOffset(4,5),7,7,tin((166,100,58)))
    a=skia.Rect.MakeLTRB(x0-20,y-10,x1+20,y+50);c.drawRect(a.makeOutset(0,8),tin(ESC));c.drawRect(a,skia.Paint(Shader=G([P2(0,y-10),P2(0,y+50)],[skia.Color(236,168,104),skia.Color(190,116,66)])));c.drawLine(x0,y-2,x1,y-2,tin((255,222,170),.8,6))
def nota(c,x,y,rot=0,e=1.):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);q=skia.Rect.MakeLTRB(-130,-70,130,70);c.drawRoundRect(q.makeOutset(8,8),12,12,tin(ESC));c.drawRoundRect(q,7,7,tin((250,240,210)));v=skia.Path();v.moveTo(-130,-70);v.lineTo(0,20);v.lineTo(130,-70);c.drawPath(v,tin(ESC,1,7));c.drawCircle(0,14,24,tin(ESC));c.drawCircle(0,14,17,tin(VERM));c.restore()
def h_salario(T,t,g):# 11.10 -> 12.50 : tinha salário : o envelope atravessa o balcão
    c=T.c;sala(c,None,g,relogio=False);bicho(c,'r_babuino',1330,1010,820+8*math.sin(g*3),0);P=ator('h_sal',1.6,[(0,dict(NEUTRO,te='punho',td='aberta',mdx=60,mdy=40,mdr=100,mex=-100,mey=90,vira=.4,ox=.7)),(.22,dict(NEUTRO,te='punho',td='aberta',mdx=176,mdy=72,mdr=96,mex=-100,mey=90,tomba=6,vira=.6,ox=.9,pisca=1,luz=1,lampy=-20))],[],semente=71,pisca=False);chefe(c,P(t),520,1010,.98);_balcao(c)
    k=sai(r(t,.30,.75));nota(c,mix(760,1190,k),748,-4+5*math.sin(k*9),1.15);letreiro(c,'SALÁRIO',W/2,1010,190,t=t-.12,rot=-2);vinheta(T.a,.35);corte(T,t,0,60,.1)
def garrafa(c,x,y,e,cheio=.5,g=0.,rot=0.):
    """(x,y) = base; garrafa de vidro com a cerveja balançando"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);p=skia.Path();p.moveTo(-70,0);p.lineTo(-70,-250);p.cubicTo(-70,-330,-28,-340,-28,-400);p.lineTo(-28,-470);p.lineTo(28,-470);p.lineTo(28,-400);p.cubicTo(28,-340,70,-330,70,-250);p.lineTo(70,0);p.close();c.drawPath(p,tin(ESC,1,24));c.drawPath(p,tin((92,62,38)));c.save();c.clipPath(p,True);y0=-330*cheio;b=9*math.sin(g*6);q=skia.Path();q.moveTo(-80,y0+b);q.quadTo(0,y0-b,80,y0-b);q.lineTo(80,10);q.lineTo(-80,10);q.close();c.drawPath(q,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,y0),P2(0,0)],[skia.Color(255,214,70),skia.Color(224,130,24)])))
    for i in range(7):yy=-((g*70+i*47)%max(40,-y0));c.drawCircle(-44+i*15,yy,5,tin((255,246,200),.8))
    c.drawPath(q,tin((255,250,232),1,16));c.drawRect(skia.Rect.MakeLTRB(-54,-440,-40,-20),tin(BRA,.35));c.restore();c.drawRoundRect(skia.Rect.MakeLTRB(-58,-206,58,-92),6,6,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-58,-199,58,-99),4,4,tin((250,240,210)));c.restore()
def h_semana(T,t,g):# 12.50 -> 14.22 : e uma vez por semana : sete quadradinhos
    palco(T,g,'azul');c=T.c;D='DSTQQSS'
    for i in range(7):
        u=t-.04-i*.07
        if u<=0:continue
        k=elast(u,3,9);x=W/2+(i-3)*246;on=i==6 and t>.80;c.save();c.translate(x,520);c.scale(k,k);on and c.scale(1+.16*math.exp(-(t-.8)*7),1+.16*math.exp(-(t-.8)*7));q=skia.Rect.MakeLTRB(-106,-150,106,150);c.drawRoundRect(q.makeOutset(10,10).makeOffset(6,12),24,24,macio(ESC,.5,10));c.drawRoundRect(q.makeOutset(9,9),26,26,tin(ESC));c.drawRoundRect(q,18,18,tin(AMAR if on else (250,246,234)));c.save();c.clipRect(skia.Rect.MakeLTRB(-110,-150,110,-60));c.drawRoundRect(q,18,18,tin(VERM));c.restore();texto(c,D[i],0,-76,84,BRA,'Bangers');on and garrafa(c,0,134,.36,.8,g);c.restore()
    letreiro(c,'1 VEZ POR SEMANA',W/2,900,190,t=t-.30,rot=-2);vinheta(T.a,.4);corte(T,t,0,60,.1)
def h_cerveja(T,t,g):# 14.22 -> 16.38 : tinha cerveja
    palco(T,g,'roxo');c=T.c;raios(c,1250,600,12,AMAR,.10,g*.15);bicho(c,'r_babuino',620,1040+(1-volta(r(t,0,.28),1.6))*900,900+8*math.sin(g*3),0);q_=quica(t,.12);garrafa(c,1320,900-900*q_,1.55,.55,g,rot=5*math.sin(t*14)*math.exp(-max(0,t-.5)*4));c.drawOval(skia.Rect.MakeLTRB(1180,884,1460,934),macio((8,2,20),.35,12)) if q_<.4 else None
    letreiro(c,'CERVEJA!',1300,1020,190,t=t-.42,rot=-3);vinheta(T.a,.4);corte(T,t,0,60,.1)
def h_fila(T,t,g):# 16.38 -> 19.72 : hoje eu trouxe seis bichos que tiveram emprego de verdade
    c=T.c;z=1.0+.07*r(t,0,3.4);c.save();c.translate(W/2,600);c.scale(z,z);c.translate(-W/2,-600);TL=1.95;sala(c,f'0{min(6,1+int(max(0,t-.1)/.27))}',g,.42);lu=lambda i:lim((t-TL-i*.13)/.05)
    candidatos(c,lambda i:t-.02-i*.24,lu,g=g);u=t-1.25
    if u>0:k=volta(r(u,0,.34),1.3);poltrona(c,1775,1000+(1-k)*900,.80,0)
    c.restore();letreiro(c,'6 BICHOS',560,205,190,t=t-.70,rot=-3) if t<1.9 else letreiro(c,'EMPREGO DE VERDADE',W/2,205,180,t=t-1.98,rot=-2);vinheta(T.a,.45);corte(T,t,0,60,.1)
def h_cano(T,t,g):# 19.72 -> 22.95 : tem uma que limpava cano de laboratório de física
    c=T.c;grad(c,(255,190,96),(214,96,60));reticula(c,0,0,W,420,(255,226,150),.5,26);X=mix(-420,1330,suave(r(t,.02,3.0))**.92);an=t*330
    def d(c):
        sujeira(c,-40,W+40,712,46,lambda xx:1. if xx>X+190 else 0.,anda=0);corre(c,'r_corre',X,716,330,g)
        for i in range(6):q=(g*2.4+i*.31)%1;c.drawCircle(X-280-150*q-i*34,700-60*q,24*(1-q)+4,tin((236,226,214),.5*(1-q)))
    cano(c,-40,W+40,540,184,g,dentro=d,anda=60);placa(c,'LABORATÓRIO DE FÍSICA',W/2,930,130,t-1.35,rot=-2,sem=4);letreiro(c,'FAXINEIRA DE CANO',W/2,215,180,t=t-.45,rot=-2);vinheta(T.a,.4);corte(T,t,0,60,.1)
def h_fralda(T,t,g):# 22.95 -> 24.72 : usando fralda
    palco(T,g,'verm');c=T.c;k=volta(r(t,0,.26),1.5);z=mix(1,1.10,suave(r(t,.3,1.7)));c.save();c.translate(W/2,560);c.scale(z,z);c.translate(-W/2,-560);c.drawOval(skia.Rect.MakeLTRB(520,850,1420,920),macio((8,2,20),.5,18));bicho(c,'r_fralda',W/2,890,640*k,0,rot=2.*math.sin(t*20)*math.exp(-t*4));c.restore();letreiro(c,'DE FRALDA!',W/2,1020,210,t=t-.18,rot=-3);vinheta(T.a,.4);corte(T,t,0,60,.1)
def _mesinha(c,x,y,e):
    c.save();c.translate(x,y);c.scale(e,e);[(c.drawLine(s*118,0,s*118,150,tin(ESC,1,30)),c.drawLine(s*118,0,s*118,150,tin((150,88,50),1,15))) for s in(-1,1)];q=skia.Rect.MakeLTRB(-165,-14,165,18);c.drawRoundRect(q.makeOutset(8,8),10,10,tin(ESC));c.drawRoundRect(q,6,6,tin((226,152,92)));c.restore()
def h_oito(T,t,g):# 24.72 -> 26.62 : tem oito que passam o dia de boca aberta
    c=T.c;grad(c,(60,190,196),(20,92,132));reticula(c,0,0,W,360,(150,240,236),.4,26);c.drawRect(skia.Rect.MakeLTRB(-20,600,W+20,H+20),tin((22,66,104)));c.drawLine(-20,600,W+20,600,tin(ESC,1,7))
    for i in range(8):
        f=i//4;j=i%4;x=300+j*440;y=520+f*400;u=t-.05-i*.085
        if u<=0:continue
        k=elast(u,3,9);a=.5+.5*math.sin(g*4.4+i*1.3);c.drawOval(skia.Rect.MakeLTRB(x-170,y+118,x+170,y+158),macio((4,20,40),.45,10));_mesinha(c,x,y,.95);mexilhao(c,x-34,y-14,.86*k,.25+.75*a,g+i,0,pisca=float((g+i*.37)%2.3<.10));c.save();c.translate(x+118,y-14);c.drawRect(skia.Rect.MakeLTRB(-34,-62,34,-6),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-27,-55,27,-13),tin((190,240,255) if a>.3 else (120,200,230)));c.drawRect(skia.Rect.MakeLTRB(-8,-8,8,4),tin(ESC));c.restore()
    letreiro(c,'8 DE BOCA ABERTA',W/2,190,190,t=t-.55,rot=-2);vinheta(T.a,.4);corte(T,t,0,60,.1)
def h_cidade(T,t,g):# 26.62 -> 29.45 : e uma cidade inteira agradece
    m=img4(T,'f_cidade',t,.5,.52,1.04,1.18,2.9,cx1=.5,cy1=.47);motas(T.c,g,22,(255,220,140),a=.5)
    for i,(x,y,s_) in enumerate(((430,330,0),(1010,230,.18),(1540,360,.34))):
        u=t-1.25-s_
        if u>0:k=elast(u,3,8);c=T.c;q=skia.Path();e=k*(1+.07*math.sin(g*6+i));q.moveTo(0,44);q.cubicTo(-110,-30,-60,-104,0,-52);q.cubicTo(60,-104,110,-30,0,44);q.close();c.save();c.translate(x,y-26*sai(r(u,0,1.2)));c.scale(e*1.25,e*1.25);c.drawPath(q,tin(ESC,1,20));c.drawPath(q,tin((255,70,96)));c.drawCircle(-34,-46,10,tin(BRA,.8));c.restore()
    letreiro(T.c,'OBRIGADO!',W/2,960,220,t=t-1.05,rot=-3)
def mina(c,x,y,e,g):
    c.save();c.translate(x,y);c.scale(e,e);q=skia.Path();q.addPoly([P2(0,-150),P2(150,110),P2(-150,110)],True);c.drawPath(q,tin(ESC,1,34));c.drawPath(q,tin(VERM));q2=skia.Path();q2.addPoly([P2(0,-104),P2(108,84),P2(-108,84)],True);c.drawPath(q2,tin(BRA));texto(c,'!',0,72,170,ESC,'Bangers');c.restore()
def h_bomba(T,t,g):# 29.45 -> 31.32 : e tem um que trabalha em cima de bomba
    filme(T,'rato1',t,.15,1.9,1.,1.04,1.16,.4,.7);c=T.c;k=elast(t-.55,3,8) if t>.55 else 0;k and mina(c,1560,330,1.15*k*(1+.04*math.sin(g*8)),g);letreiro(c,'EM CIMA DE BOMBA',W/2,990,180,t=t-.85,rot=-2);bate(T,t,1.12,12)
def h_banana(T,t,g):# 31.32 -> 33.52 : e recebe em banana
    palco(T,g,'amar' if 0 else 'azul');c=T.c;raios(c,640,560,12,AMAR,.12,g*.2);bicho(c,'r_rato',540,1010,850*volta(r(t,0,.28),1.4)+8*math.sin(g*4),0);k=volta(r(t,.30,.58),1.4);c.save();c.translate(mix(2500,1370,k),500);c.rotate(3+1.5*math.sin(g*2));q=skia.Rect.MakeLTRB(-370,-330,370,330);c.drawRect(q.makeOffset(12,22),macio(ESC,.5,18));c.drawRect(q.makeOutset(9,9),tin(ESC));c.drawRect(q,tin((252,248,232)));c.drawRect(skia.Rect.MakeLTRB(-370,-330,370,-190),tin((74,38,140)));texto(c,'PAGAMENTO',0,-216,116,BRA,'Bangers');texto(c,'BANANA',-330,-60,96,ESC,'Bangers','e');texto(c,'1',330,-60,96,ESC,'Bangers','d');c.drawLine(-330,-24,330,-24,tin(ESC,.7,5));texto(c,'DINHEIRO',-330,84,96,(150,140,170),'Bangers','e');texto(c,'0',330,84,96,(150,140,170),'Bangers','d');c.drawLine(-330,120,330,120,tin(ESC,.7,5));u=t-.95;u>0 and selo_(c,'PAGO',60,236,u,cor=(30,150,84),rot=-7,tam=120);c.restore();vinheta(T.a,.35);corte(T,t,0,60,.1)
def h_um(T,t,g):# 33.52 -> 35.22 : mas o número um é diferente
    palco(T,g,'roxo');c=T.c;P=ator('h_um',1.9,[(0,dict(NEUTRO,te='punho',td='punho',mex=-90,mey=90,mdx=100,mdy=90)),(.18,dict(APONTA,crot=6,abe=1.15,abd=1.15,pisca=0,se=-10,sd=-10)),(1.05,dict(APONTA,crot=-5,vira=.3,abe=.8,abd=.8,pisca=0,se=4,sd=-14,sad=-10))],[(.2,'y',-320)],semente=72,pisca=False);chefe(c,P(t),560,1062,1.08);k=elast(t-.22,2.6,7);c.save();c.translate(1340,560);c.scale(k,k);estouro(c,14,18,390,ESC,18,5,t*10,lb=0);estouro(c,0,0,380,AMAR,18,5,t*10,lb=16);letreiro(c,'1',-6,180,520,VERM,(170,10,40),rot=-4,fundo=ESC);c.restore();vinheta(T.a,.4);corte(T,t,0,60,.1)
def h_brasil(T,t,g):# 35.22 -> 36.42 : ele é brasileiro
    filme(T,'laguna',t,3.02,1.3,1.,1.05,1.14,.4,.5);placa(T.c,'BRASIL',330,960,160,t-.16,rot=-3,sem=5)
def h_naofunc(T,t,g):# 36.42 -> 39.30 : e, nele, o bicho não é o funcionário
    palco(T,g,'azul');c=T.c;k=sai(r(t,0,.4));rt=9*math.exp(-t*2.2)*math.cos(t*6)-2
    def ret(c,q):
        c.drawRect(q,tin((40,92,140)));p=.5+.5*math.sin(g*5);texto(c,'?',q.centerX(),q.bottom()-90,430,AMAR,'Bangers',a=.7+.3*p)
    cracha(c,W/2,mix(-500,585,k),1,'????',[('CARGO','FUNCIONÁRIO',t-.55)],ret,rt,1.04,g)
    if t>1.72:
        u=sai(r(t,1.72,1.98));c.save();c.translate(W/2,585);c.scale(1.04,1.04);c.translate(0,-470);c.rotate(rt);c.translate(0,470);[c.drawLine(-210,-20,mix(-206,196,u),mix(-20,-30,u),tin(co,1,w_)) for co,w_ in((ESC,30),(VERM,17))];c.restore();selo_(c,'NÃO!',1420,800,t-1.96,rot=-10,tam=200)
    bate(T,t,2.09,16);vinheta(T.a,.4);corte(T,t,0,60,.1)
def h_patrao(T,t,g):# 39.30 -> 40.86 : é o patrão : a poltrona de costas e a barbatana
    c=T.c;z=1.04+.10*suave(r(t,0,1.6));c.save();c.translate(W/2,430);c.scale(z,z);c.translate(-W/2,-430);sala(c,'01',g,.50);k=1.;q=skia.Path();q.addPoly([P2(880,-60),P2(1040,-60),P2(1390,1050),P2(530,1050)],True);c.drawPath(q,macio((255,240,170),.40,26));poltrona(c,W/2,1010,.93,.5*math.sin(t*2.4)*math.exp(-t*.8),volta(r(t,.34,.72),1.2));c.restore();letreiro(c,'O PATRÃO',W/2,1010,230,t=t-.30,rot=-2);vinheta(T.a,.6);corte(T,t,0,60,.1)
def h_rola(T,t,g):# 40.86 -> 42.50 : o primeiro crachá cai e rola para dentro de um cano
    c=T.c;grad(c,(255,190,96),(214,96,60));reticula(c,0,0,W,420,(255,226,150),.5,26);z=1+2.6*entra(r(t,1.02,1.62));c.save();c.translate(1500,640);c.scale(z,z);c.translate(-1500,-640)
    c.drawRect(skia.Rect.MakeLTRB(-600,846,W+600,H+900),tin((112,44,48)));c.drawRect(skia.Rect.MakeLTRB(-600,846,W+600,866),tin((160,70,60)));c.drawLine(-600,846,W+600,846,tin(ESC,1,8))
    # boca do cano, de frente
    c.drawCircle(1512,660,214,macio(ESC,.5,18));c.drawCircle(1500,640,206,tin(ESC));c.drawCircle(1500,640,194,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(1380,460),P2(1620,820)],[skia.Color(232,238,250),skia.Color(110,118,160)])));c.drawCircle(1500,640,150,tin(ESC));c.drawCircle(1500,640,142,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(1500,640),142,[skia.Color(6,4,18),skia.Color(44,46,84)])))
    for i in range(8):a=i*math.pi/4+.2;c.drawCircle(1500+math.cos(a)*172,640+math.sin(a)*172,10,tin(ESC))
    h=quica(t,.0,.24,.22);k=entra(r(t,.36,1.12));x=mix(520,1500,k);y=mix(846-150,640,suave(r(t,.80,1.12)))-700*h;e=mix(.62,.16,suave(r(t,.62,1.14)))
    if t<1.16:c.save();c.translate(x,y);c.rotate(-8+430*k);c.scale(e,e);c.translate(0,0);cracha(c,0,0,6,'FELICIA',[],fotinha('r_furao',430),0,.62,g,cordao=False);c.restore()
    c.restore();0<t-.24<.6 and poeira(c,520,846,t-.24,12,300,(255,226,190),sem=3);t>1.40 and escuro(T,suave(r(t,1.40,1.62)));vinheta(T.a,.4);corte(T,t,0,60,.1)
_G=[(0,h_homem),(2.10,h_alav),(3.60,h_ferro),(5.60,h_nao),(6.98,h_outro),(9.78,h_funcao),(11.10,h_salario),(12.50,h_semana),(14.22,h_cerveja),(16.38,h_fila),(19.72,h_cano),(22.95,h_fralda),(24.72,h_oito),(26.62,h_cidade),(29.45,h_bomba),(31.32,h_banana),(33.52,h_um),(35.22,h_brasil),(36.42,h_naofunc),(39.30,h_patrao),(40.86,h_rola),(42.50,None)]
CENAS_H=[(a,_G[i+1][0],f) for i,(a,f) in enumerate(_G[:-1])]
