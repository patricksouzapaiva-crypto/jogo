"""Caso 2: Atol das Rocas (t = tempo dentro da cena; g = tempo da narração)."""
from pec5 import *
from s5 import proibe
def agua(c,yw,g,alto=(40,130,190),baixo=(12,60,110),amp=12,topo=None):
    q=skia.Path();q.moveTo(-20,H+40)
    for x in range(-20,W+41,20):q.lineTo(x,yw+amp*math.sin(x*.012+g*2.4)+amp*.5*math.sin(x*.031-g*3))
    q.lineTo(W+20,H+40);q.close();c.drawPath(q,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,yw),P2(0,H)],[skia.Color(*alto),skia.Color(*baixo)])));o=skia.Path()
    for x in range(-20,W+41,20):(o.moveTo if x==-20 else o.lineTo)(x,yw+amp*math.sin(x*.012+g*2.4)+amp*.5*math.sin(x*.031-g*3))
    c.drawPath(o,tin(ESC,1,10));o.offset(0,16);c.drawPath(o,tin((200,240,250),.8,6));return lambda x:yw+amp*math.sin(x*.012+g*2.4)+amp*.5*math.sin(x*.031-g*3)
def ceu_(c,a,b,h=H):c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,h)],[skia.Color(*a),skia.Color(*b)])))
def pescador(c,x,y,e,i,t=9):
    k=elast(t,2.8,8) if t<2 else 1
    if k<=0:return
    c.save();c.translate(x,y);c.scale(e*k,e*k);co=((60,150,190),(240,180,60),(120,170,90),(220,100,80))[i%4];pe=((206,150,110),(150,100,70),(236,190,150))[i%3];u=une(grosso(seg((0,-96),(0,-62)),52),grosso(seg((-26,-100),(-42,-56)),16),grosso(seg((26,-100),(42,-56)),16),grosso(seg((-13,-44),(-13,0)),22),grosso(seg((13,-44),(13,0)),22),oval(0,-146,26,28));c.drawPath(u,tin(ESC,1,14));c.drawPath(u,tin(co));c.drawPath(une(grosso(seg((-13,-42),(-13,0)),22),grosso(seg((13,-42),(13,0)),22)),tin((60,66,100)));c.drawPath(oval(0,-146,26,28),tin(pe));h=une(oval(0,-162,46,9),oval(0,-172,24,17));c.drawPath(h,tin(ESC,1,10));c.drawPath(h,tin((250,230,170)));[c.drawCircle(q,-144,3.6,tin(ESC)) for q in(-9,9)];c.restore()
def farol(c,x,y,e,luz=0.):
    c.save();c.translate(x,y);c.scale(e,e);q=skia.Path();q.addPoly([P2(-46,0),P2(46,0),P2(30,-300),P2(-30,-300)],True);c.drawPath(q,tin(ESC,1,16));c.drawPath(q,tin((244,240,232)))
    for a in(-250,-150,-50):w=30+16*(300+a)/300;c.drawRect(skia.Rect.MakeLTRB(-w,a-22,w,a+22),tin((214,84,70)))
    c.drawPath(q,tin(ESC,1,7));r_=skia.Rect.MakeLTRB(-46,-318,46,-300);c.drawRect(r_.makeOutset(6,6),tin(ESC));c.drawRect(r_,tin((120,120,140)));r_=skia.Rect.MakeLTRB(-24,-366,24,-318);c.drawRect(r_.makeOutset(6,6),tin(ESC));c.drawRect(r_,tin((255,236,150)));q=skia.Path();q.addPoly([P2(-38,-366),P2(38,-366),P2(0,-408)],True);c.drawPath(q,tin(ESC,1,14));c.drawPath(q,tin((214,84,70)));luz and halo(c,0,-342,150,(255,236,160),luz);c.restore()
def _rabo():# rabo de cavalo: gota que cai atrás da nuca
    q=skia.Path();q.moveTo(-14,-272);q.cubicTo(-46,-282,-62,-258,-60,-228);q.cubicTo(-58,-204,-66,-188,-72,-178);q.cubicTo(-46,-186,-36,-208,-34,-230);q.cubicTo(-33,-244,-26,-248,-18,-246);q.close();return q
def mulher(c,x,y,e,cor=(20,16,32),braco=0.):
    """silhueta em pé, de costas, com rabo de cavalo; (x,y) = pés"""
    c.save();c.translate(x,y);c.scale(e,e);u=une(grosso(seg((-13,-90),(-15,0)),24),grosso(seg((13,-90),(15,0)),24),grosso(seg((0,-190),(0,-100)),54),grosso(seg((-24,-200),(-44,-140),(-40,-96)),17),grosso(seg((24,-200),(44,-140-60*braco),(40+20*braco,-96-130*braco)),17),oval(0,-248,28,32),_rabo());c.drawPath(u,tin(cor));c.restore()
def barco(c,x,y,e,g=0.,cor=(226,90,60),vira=1,pesc=0,rede=False):
    """barco de pesca de lado; (x,y) = linha d'água"""
    c.save();c.translate(x,y);c.rotate(2.2*math.sin(g*2+x*.01));c.scale(e*vira,e);cb=skia.Path();cb.addRoundRect(skia.Rect.MakeLTRB(-100,-170,10,-60),10,10);c.drawPath(cb,tin(ESC,1,16));c.drawPath(cb,tin((246,242,232)));c.drawRoundRect(skia.Rect.MakeLTRB(-84,-148,-46,-108),6,6,tin((120,190,220)));c.drawRoundRect(skia.Rect.MakeLTRB(-34,-148,-4,-108),6,6,tin((120,190,220)));c.drawRect(skia.Rect.MakeLTRB(-116,-186,26,-166),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-110,-182,20,-170),tin(cor));c.drawLine(-45,-184,-45,-290,tin(ESC,1,14));c.drawLine(-45,-286,120,-70,tin(ESC,1,5))
    for i in range(pesc):xx=40+i*52;c.drawPath(une(grosso(seg((xx,-110),(xx,-70)),34),oval(xx,-140,17,19)),tin(ESC,1,12));c.drawPath(grosso(seg((xx,-110),(xx,-70)),34),tin(((60,150,190),(240,180,60),(120,170,90))[i%3]));c.drawPath(oval(xx,-140,17,19),tin((206,150,110)));c.drawPath(une(oval(xx,-152,20,5),oval(xx,-157,13,9)),tin(ESC,1,7));c.drawPath(une(oval(xx,-152,20,5),oval(xx,-157,13,9)),tin((250,230,180)))
    h=skia.Path();h.moveTo(-190,-74);h.lineTo(210,-86);h.cubicTo(190,-20,150,26,120,30);h.lineTo(-150,30);h.cubicTo(-176,10,-188,-30,-190,-74);h.close();c.drawPath(h,tin(ESC,1,18));c.drawPath(h,tin(cor));c.save();c.clipPath(h,True);c.drawRect(skia.Rect.MakeLTRB(-200,-60,220,-44),tin(BRA));c.restore();c.restore()
def radio(c,x,y,e,luz=(120,255,120),fio=True):
    c.save();c.translate(x,y);c.scale(e,e);q=skia.Path();q.addRoundRect(skia.Rect.MakeLTRB(-200,-110,200,110),22,22);c.drawPath(q,tin(ESC,1,22));c.drawPath(q,tin((112,120,140)));c.drawRoundRect(skia.Rect.MakeLTRB(-170,-80,30,-6),10,10,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-162,-72,22,-14),8,8,tin((60,120,90)));texto(c,'CANAL 16',-70,-30,34,(190,255,190),'Outfit');[c.drawLine(-160+i*26,20,-160+i*26,86,tin(ESC,1,12)) for i in range(8)]
    for a,b in((92,-44),(158,-44)):c.drawCircle(a,b,30,tin(ESC));c.drawCircle(a,b,22,tin((214,218,230)));c.drawLine(a,b,a+10,b-14,tin(ESC,1,7))
    c.drawCircle(124,40,17,tin(ESC));c.drawCircle(124,40,11,tin(luz));halo(c,124,40,44,luz,.7)
    if fio:
        p=skia.Path();p.moveTo(196,60)
        for i in range(1,40):u=i/39;p.lineTo(196+130*u,60+90*math.sin(u*math.pi)+13*math.sin(u*46)-60*u)
        c.drawPath(p,tin(ESC,1,14));q=skia.Path();q.addRoundRect(skia.Rect.MakeLTRB(292,-110,364,20),18,18);c.drawPath(q,tin(ESC,1,16));c.drawPath(q,tin((60,60,80)));[c.drawLine(308,-88+i*18,348,-88+i*18,tin(ESC,1,7)) for i in range(4)]
    c.restore()
def _gota(c):
    q=skia.Path();q.moveTo(0,-150);q.cubicTo(50,-70,96,-20,96,40);q.cubicTo(96,96,54,132,0,132);q.cubicTo(-54,132,-96,96,-96,40);q.cubicTo(-96,-20,-50,-70,0,-150);q.close();c.drawPath(q,tin(ESC,1,18));c.drawPath(q,tin((90,190,250)));c.drawPath(seg((-54,40),(-46,76),(-22,96)),tin(BRA,.8,14))
def _palma(c):
    q=skia.Path();q.moveTo(-10,140);q.cubicTo(-30,60,0,-10,20,-60);c.drawPath(q,tin(ESC,1,42));c.drawPath(q,tin((170,120,70),1,24))
    for a in(-160,-120,-60,-20,20):
        c.save();c.translate(20,-62);c.rotate(a);f=skia.Path();f.moveTo(0,0);f.cubicTo(50,-44,110,-34,146,18);f.cubicTo(100,14,50,20,0,0);f.close();c.drawPath(f,tin(ESC,1,14));c.drawPath(f,tin((80,180,90)));c.restore()
def _turista(c):
    u=une(grosso(seg((0,-20),(0,90)),104),grosso(seg((-44,-10),(-84,60)),30),grosso(seg((44,-10),(84,60)),30));c.drawPath(u,tin(ESC,1,16));c.drawPath(u,tin((255,150,60)))
    for x,y in((-24,0),(20,24),(-14,64),(30,80)):c.drawCircle(x,y,11,tin((255,226,120)))
    c.drawPath(oval(0,-88,46,50),tin(ESC,1,14));c.drawPath(oval(0,-88,46,50),tin((236,186,146)));h=une(oval(0,-116,86,17),oval(0,-134,44,30));c.drawPath(h,tin(ESC,1,14));c.drawPath(h,tin((250,226,150)));[c.drawRoundRect(skia.Rect.MakeLTRB(s*21-17,-98,s*21+17,-72),6,6,tin(ESC)) for s in(-1,1)];q=skia.Path();q.addRoundRect(skia.Rect.MakeLTRB(-38,20,38,72),9,9);c.drawPath(seg((-40,-28),(0,30),(40,-28)),tin(ESC,1,7));c.drawPath(q,tin(ESC,1,12));c.drawPath(q,tin((80,86,110)));c.drawCircle(0,46,17,tin(ESC));c.drawCircle(0,46,10,tin(CIANO))
def c_titulo(T,t,g):palco(T,g,'verde' if 'verde' in PALC else 'azul');titulo(T,t,2,'É NOSSO!')
try:
    from mais import palco as _p;import inspect;PALC=inspect.getsource(_p)
except Exception:PALC=''
NAT,ATO=(-35.21,-5.79),(-33.80,-3.86)
def c_mapa(T,t,g):# 260 km de Natal
    on=mapa(T,t,(-50,-14),(-35.4,-4.9),420,7600,{'Brazil':1},ini=.0,dur=1.05);c=T.c;a=on(*NAT);b=on(*ATO);u=suave(r(t,1.0,1.75))
    if t>.85:
        k=u;[c.drawLine(a[0]+(b[0]-a[0])*i/14*k,a[1]+(b[1]-a[1])*i/14*k,a[0]+(b[0]-a[0])*(i+.5)/14*k,a[1]+(b[1]-a[1])*(i+.5)/14*k,tin(co,1,w_)) for w_,co in((20,ESC),(10,BRA)) for i in range(14)];c.drawCircle(a[0],a[1],20,tin(ESC));c.drawCircle(a[0],a[1],13,tin((255,84,50)));placa(c,'NATAL',a[0]-330,a[1]+190,130,t-.90,rot=-3,sem=5,alvo=(a[0]-14,a[1]+10))
        if u>.96:p=.5+.5*math.sin(t*9);c.drawCircle(b[0],b[1],34+26*p,tin(AMAR,.6*(1-p),8));c.drawCircle(b[0],b[1],22,tin(ESC));c.drawCircle(b[0],b[1],15,tin((90,240,220)))
        letreiro(c,f'{int(260*u)} KM',1450,820,230,t=9 if u>0 else 0,rot=-3)
def c_anel(T,t,g):
    m=fot(T,'rocas',t,.46,.5,1.1,2.3,2.6,cx1=.51,cy1=.53);letreiro(T.c,'ANEL DE CORAL',W/2,985,200,t=t-1.22,rot=-2)
def c_unico(T,t,g):# o único em todo o Atlântico Sul
    on=mapa(T,t,ATO,(-16,-22),2600,560,{'Brazil':1},ini=.0,dur=.95);c=T.c;x,y,z=on(*ATO);p=.5+.5*math.sin(g*8);c.drawCircle(x,y,40+34*p,tin((90,240,220),.7*(1-p),9));c.drawCircle(x,y,22,tin(ESC));c.drawCircle(x,y,15,tin((90,240,220)));letreiro(c,'O ÚNICO',W/2,860,280,t=t-.12,rot=-2);letreiro(c,'DO ATLÂNTICO SUL',W/2,1015,150,BRA,t=t-1.55,rot=-3)
def c_nome(T,t,g):m=fot(T,'rocasb',t,.51,.53,2.9,1.75,1.95);letreiro(T.c,'ATOL DAS ROCAS',W/2,985,220,t=t-.12,rot=-2)
def c_sem(T,t,g):
    filme(T,'recife',t,.5,4.4,1.,1.04,1.2,.5,.5,brilho=.55);c=T.c
    for i,(d,q,nm) in enumerate(((_turista,.42,'TURISTA'),(_gota,1.66,'ÁGUA DOCE'),(_palma,2.96,'SOMBRA'))):proibe(c,400+i*560,480,230,d,t-q,.34,(20,90,100));letreiro(c,nm,400+i*560,900,135,BRA,t=t-q-.10,rot=-2)
def c_banho(T,t,g):# o banheiro é o mar... e a barbatana passa
    c=T.c;ceu_(c,(120,200,240),(226,246,246),620);X=640;farol(c,1560,604,.62);q=skia.Path();q.moveTo(1240,620);q.cubicTo(1400,590,1700,586,1900,620);q.close();c.drawPath(q,tin(ESC,1,12));c.drawPath(q,tin((248,226,164)));c.drawRect(skia.Rect.MakeLTRB(0,600,W,H),tin((36,130,180)));c.drawLine(0,600,W,600,tin(ESC,1,10));yw=780
    P=ator('c_banho',1.6,[(0,dict(NEUTRO,abe=.7,abd=.7,se=10,sd=10,boca=.1)),(.7,dict(NEUTRO,abe=1.3,abd=1.3,mex=0,boca=.35,verm=.7)),(1.1,dict(NEUTRO,abe=1.35,abd=1.35,boca=.6,verm=.8,tomba=-5))],[(.75,'y',-120)],semente=52,pisca=False);desenha(c,P(t),X,1140+8*math.sin(g*2.4),.98,sombra=False)
    f=r(t,.55,1.6);x=mix(2050,980,f);z=skia.Path();z.moveTo(x-10,yw-10);z.cubicTo(x+30,yw-120,x+90,yw-180,x+140,yw-190);z.cubicTo(x+110,yw-120,x+120,yw-60,x+150,yw-10);z.close();c.drawPath(z,tin(ESC,1,20));c.drawPath(z,tin((110,124,146)));agua(c,yw,g,(44,150,196),(12,70,120))
    for i in range(3):e=(t*.7+i/3)%1;c.drawOval(skia.Rect.MakeLTRB(X-150-170*e,yw+22-26*e,X+150+170*e,yw+22+30*e),tin(BRA,.5*(1-e),6))
    letreiro(c,'O BANHEIRO',W/2,1000,190,t=t-.14,rot=-2);vinheta(T.a,.35);corte(T,t,0,60,.1)
def c_tub(T,t,g):fot(T,'limao4',t,.5,.62,1.7,1.9,1.6,cx1=.42);letreiro(T.c,'MATERNIDADE',W/2,985,220,CIANO,(20,100,170),t=t-.72,rot=-2)
def c_tub2(T,t,g):fot(T,'limao1',t,.42,.45,1.12,1.4,1.7);letreiro(T.c,'DE TUBARÃO',W/2,985,240,t=t-.0,rot=-2)
def _ilha(c,g,x=1350,y=640):
    q=skia.Path();q.moveTo(x-520,y+10);q.cubicTo(x-300,y-50,x+300,y-54,x+560,y+10);q.close();c.drawPath(q,tin(ESC,1,14));c.drawPath(q,tin((248,226,164)))
def c_chega(T,t,g):# 1991: chega de bote
    c=T.c;ceu_(c,(250,150,90),(255,226,160),640);c.drawCircle(980,560,120,tin((255,244,200)));halo(c,980,560,420,(255,230,150),.6);_ilha(c,g,1420,640);farol(c,1500,612,.8);[c.save() or c.translate(1290,560) or c.scale(.62,.62) or _palma(c) or c.restore()]
    c.drawRect(skia.Rect.MakeLTRB(0,636,W,H),tin((60,120,150)));c.drawLine(0,636,W,636,tin(ESC,1,10));x=mix(-260,560,sai(r(t,0,2.6)));y=860+8*math.sin(g*2.2);mulher(c,x+30,y-34,1.15);b=skia.Path();b.moveTo(x-250,y-96);b.cubicTo(x-240,y-20,x-200,y+30,x-160,y+34);b.lineTo(x+190,y+34);b.cubicTo(x+270,y+10,x+310,y-60,x+330,y-110);b.cubicTo(x+200,y-54,x-100,y-50,x-250,y-96);b.close();c.drawPath(b,tin(ESC,1,18));c.drawPath(b,tin((226,90,60)));agua(c,880,g,(70,140,160),(18,60,96),14);folhinha(c,'1991',300,270,1.05,t-.18,sub='ANO',rot=-5);letreiro(c,'25 ANOS',1330,985,230,t=t-2.32,rot=-2);vinheta(T.a,.4);corte(T,t,0,60,.1)
def c_zelinha(T,t,g):img4(T,'a_farol',t,.5,.35,1.35,1.55,1.5);letreiro(T.c,'ZELINHA',W/2,985,290,t=t-.12,rot=-2)
def c_barraca(T,t,g):img4(T,'a_barraca',t,.5,.55,1.05,1.24,2.3,cx1=.45);letreiro(T.c,'3 ANOS EM BARRACA',W/2,985,190,t=t-.32,rot=-2)
def c_43(T,t,g):# os dias passam: sol e lua giram, os riscos somam 43
    c=T.c;k=suave(r(t,.15,2.0))*43;d=k%1 if k<43 else .3;a=2*math.pi*(k if k<43 else 43.03);dia=.5+.5*math.cos(a);co=lambda u,v:tuple(int(mix(p,q,dia)) for p,q in zip(u,v));ceu_(c,co((14,16,46),(90,180,236)),co((40,44,90),(220,242,250)),720)
    for s,cor in((0,(255,220,90)),(math.pi,(236,240,250))):x,y=960+780*math.sin(a+s),760-620*math.cos(a+s);y<800 and (c.drawCircle(x,y,66,tin(ESC)),c.drawCircle(x,y,56,tin(cor)))
    _ilha(c,g,960,760);c.drawRect(skia.Rect.MakeLTRB(-10,770,W+10,H+10),tin(co((180,160,120),(248,226,164))));q=skia.Path();q.addPoly([P2(1310,850),P2(1790,850),P2(1550,560)],True);c.drawPath(q,tin(ESC,1,22));c.drawPath(q,tin(co((150,80,40),(240,130,60))));q=skia.Path();q.addPoly([P2(1470,850),P2(1630,850),P2(1550,640)],True);c.drawPath(q,tin(ESC,1,10));c.drawPath(q,tin(co((255,210,110),(90,46,30))))
    n=int(round(k));W0=170
    for i in range(n):
        b=i//5;j=i%5;x,y=W0+(b%5)*220,300+(b//5)*250
        for w_,cc in((26,ESC),(14,BRA)):p=tin(cc,1,w_);p.setStrokeCap(skia.Paint.kRound_Cap);c.drawLine(x+j*34,y-70,x+j*34,y+70,p) if j<4 else c.drawLine(x-24,y+50,x+126,y-50,p)
    letreiro(c,'43 DIAS',430,985,220,t=t-.62,rot=-3);v=t-1.75
    if v>0:bonequinho(c,960,960,1.35,t=v);mulher(c,1110,960,.95*elast(v-.1,2.4,7));placa(c,'SEM CONTATO',1560,985,115,t-2.75,rot=2,sem=5)
    vinheta(T.a,.4);corte(T,t,0,60,.1)
def c_farol(T,t,g):img4(T,'a_farol',t,.5,.6,1.05,1.3,2.8,cx1=.5,cy1=.35);placa(T.c,'TODO DIA',400,950,140,t-.35,rot=-3,sem=5)
def _bino(T,t):
    c=T.c;q=skia.Path();q.addRect(skia.Rect.MakeLTRB(-10,-10,W+10,H+10));o=une(oval(660,540,520,500),oval(1260,540,520,500));q=skia.Op(q,o,skia.PathOp.kDifference_PathOp);c.drawPath(q,tin((6,5,10)));c.drawPath(o,tin(ESC,1,26))
def c_bino(T,t,g):filme(T,'redemar',t,1.,2.6,1.,1.35,1.5,.45,.55);_bino(T,t);placa(T.c,'BARCO PESCANDO',W/2,955,130,t-1.45,rot=-2,sem=4)
def c_bino2(T,t,g):filme(T,'redemar2',t,1.,1.2,1.,1.3,1.4,.45,.5);_bino(T,t);carimbo(T.c,'PROIBIDO',W/2,560,t-.30,rot=-8,tam=190)
def c_oito(T,t,g):# oito, dez barcos em volta do anel, cada um com oito homens
    m=fot(T,'rocas',t,.51,.53,1.25,1.4,3.6,brilho=.8);c=T.c;v=t-1.95
    for i in range(10):
        a=-2.6+i*2*math.pi/10;u=t-.10-i*(.075 if i<8 else .11)
        if u<=0:continue
        x,y=W/2+math.cos(a)*730,560+math.sin(a)*400;barco(c,x,y,.62*elast(u,2.4,7),g,((226,90,60),(60,140,200),(240,180,60),(110,170,90),(180,100,200))[i%5],1 if math.cos(a)<0 else -1)
        if v>i*.05:w=elast(v-i*.05,3,8);c.save();c.translate(x+58,y+16);c.scale(w,w);c.drawCircle(0,0,46,tin(ESC));c.drawCircle(0,0,37,tin(AMAR));texto(c,'8',0,20,58,ESC,'Bangers');c.restore()
    letreiro(c,'10 BARCOS',W/2,520,220,t=t-.80,rot=-3);letreiro(c,'8 HOMENS CADA',W/2,700,140,BRA,t=t-2.2,rot=-3)
def c_contra(T,t,g):# oitenta contra quatro
    c=T.c;ceu_(c,(18,70,110),(50,150,180));q=skia.Path();q.addPoly([P2(1210,-10),P2(W+10,-10),P2(W+10,H+10),P2(1090,H+10)],True);c.drawPath(q,tin((240,170,70)));c.drawLine(1210,-10,1090,H+10,tin(ESC,1,26));c.drawLine(1210,-10,1090,H+10,tin(BRA,1,10))
    for i in range(80):u=t+.1-i*.006;u>0 and pescador(c,90+(i%16)*66,230+(i//16)*158,.82,(i*7)%12,t=u)
    for i in range(3):bonequinho(c,1330+i*180,800,1.25,t=t-1.25-i*.09)
    mulher(c,1510,520,1.15*elast(t-.15,2.2,7));letreiro(c,'80',560,1015,230,BRA,t=t-.1,rot=-3);letreiro(c,'4',1520,1015,250,t=t-1.45,rot=-3);letreiro(c,'X',1150,620,200,(255,84,70),(180,14,30),t=t-.7,rot=0);vinheta(T.a,.35);corte(T,t,0,60,.1)
def c_ideia(T,t,g):
    P0=dict(NEUTRO,te='punho',td='aponta',mex=-60,mey=60,mdx=110,mdy=-190,mdr=6,abe=1.2,abd=1.2,se=-14,sd=-14,boca=.5,luz=1,lampy=-30);fala(T,t,g,'azul','c_ideia',[(0,dict(PENSA)),(.42,P0),(1.1,dict(P0,tomba=5,crot=6,boca=.25))],[(.45,'y',-260)],470,1060,1.12,linhas=[('UMA',1330,440,250,BRA,.38,-3),('IDEIA!',1330,700,300,AMAR,.55,-3)],sem=54,dur=1.7)
def c_radios(T,t,g):palco(T,g,'roxo');c=T.c;[radio(c,x-60,520+10*math.sin(g*3+i),1.45*elast(t-.05-i*.30,2.4,7),((120,255,120),(255,190,80))[i]) if t>.05+i*.3 else None for i,x in enumerate((520,1390))];letreiro(c,'2 RÁDIOS',W/2,960,260,t=t-.42,rot=-2);vinheta(T.a,.35);corte(T,t,0,60,.1)
def c_pesq(T,t,g):img4(T,'a_radio',t,.5,.55,1.04,1.24,3.5,cx1=.5,cy1=.45);placa(T.c,'SOTAQUE CARIOCA',W/2,955,130,t-2.1,rot=-2,sem=4)
def c_chama(T,t,g):
    m=img4(T,'a_radio',t,.5,.42,1.45,1.62,4.);c=T.c
    if t<2.22:balao(c,960,900,1500,230,m(.5,.52),t-.04);letreiro(c,'ATOL DAS ROCAS...',W/2,935,120,ESC,cor2=ESC,borda=BRA,fundo=None,t=t-.10,rot=0,passo=.02) if t<1.12 else letreiro(c,'ATOL DAS ROCAS...',W/2,935,120,(180,30,60),cor2=(180,30,60),borda=BRA,fundo=None,t=t-1.06,rot=0,passo=0)
    else:balao(c,960,900,1700,230,m(.5,.52),9);letreiro(c,'AQUI É A MARINHA DO BRASIL!',W/2,935,124,ESC,cor2=ESC,borda=BRA,fundo=None,t=t-2.26,rot=0,passo=.018)
def c_calada(T,t,g):
    m=img4(T,'a_calada',t,.5,.5,1.04,1.18,2.9);c=T.c
    for i in range(3):
        u=t-.55-i*.22
        if u>0:q=elast(u,3,8);c.drawCircle(860+i*100,930,40*q,tin(ESC));c.drawCircle(860+i*100,930,29*q,tin(BRA))
def c_nadar(T,t,g):palco(T,g,'azul');c=T.c;radio(c,W/2-70,470,1.9,(255,190,80) if (g*2)%1<.5 else (120,80,40));letreiro(c,'NADA.',W/2,960,280,BRA,t=t-.05,rot=-2);vinheta(T.a,.4);corte(T,t,0,60,.1)
def c_pesc(T,t,g):img4(T,'a_pescadores',t,.5,.5,1.05,1.26,2.2,cy1=.42);placa(T.c,'OUVINDO TUDO',W/2,955,140,t-.85,rot=-2,sem=4)
def c_volta(T,t,g):img4(T,'a_volta',t,.45,.55,1.3,1.08,1.9,cx1=.52,cy1=.48);letreiro(T.c,'FORAM EMBORA!',W/2,975,210,t=t-.10,rot=-2)
def _navio(c,x,y,e,a):
    q=skia.Path();q.moveTo(-430,0);q.lineTo(-400,-70);q.lineTo(-250,-70);q.lineTo(-250,-150);q.lineTo(-150,-150);q.lineTo(-150,-230);q.lineTo(-60,-230);q.lineTo(-60,-330);q.lineTo(-30,-330);q.lineTo(-30,-230);q.lineTo(60,-230);q.lineTo(60,-150);q.lineTo(170,-150);q.lineTo(170,-84);q.lineTo(230,-84);q.lineTo(236,-110);q.lineTo(330,-122);q.lineTo(332,-112);q.lineTo(270,-100);q.lineTo(272,-78);q.lineTo(460,-92);q.lineTo(410,0);q.close();c.save();c.translate(x,y);c.scale(e,e)
    for w_,co in((18,ESC),(9,BRA)):p=tin(co,a,w_);p.setPathEffect(skia.DashPathEffect.Make([34,22],0));c.drawPath(q,p)
    c.drawPath(q,tin(BRA,.10*a));c.restore()
def c_nenhuma(T,t,g):# não tinha Marinha nenhuma: o contorno do navio some, fica só o mar
    c=T.c;ceu_(c,(96,180,232),(224,244,250),700);[c.drawPath(une(oval(x+((g*8)%60),y,110,30),oval(x+50+((g*8)%60),y-24,70,34)),tin(BRA,.8)) for x,y in((300,170),(1450,250),(980,120))];c.drawRect(skia.Rect.MakeLTRB(0,700,W,H),tin((40,130,180)));c.drawLine(0,700,W,700,tin(ESC,1,10));a=1-r(t,1.0,1.4);a>0 and _navio(c,W/2,800+6*math.sin(g*2),1.5,a);agua(c,800,g,(44,150,196),(12,70,120),13);t<2.2 and letreiro(c,'NÃO TINHA MARINHA NENHUMA',W/2,1005,165,BRA,t=t-.10,rot=-2,some=r(t,1.9,2.2));vinheta(T.a,.3);corte(T,t,0,60,.1)
def c_serio(T,t,g):filme(T,'barcos',t,1.,2.,1.,1.04,1.16,.5,.5);placa(T.c,'NEM SEMPRE FOI ENGRAÇADO',W/2,950,120,t-.38,rot=-1,sem=4)
def c_arma(T,t,g):img4(T,'a_arma',t,.62,.5,1.12,1.34,2.4,cx1=.68,cy1=.45)
def c_rede(T,t,g):filme(T,'redemar2',t,4.,1.5,1.,1.1,1.24,.55,.5);letreiro(T.c,'TIRAVA REDE',W/2,975,200,t=t-.06,rot=-2)
def c_solta(T,t,g):img4(T,'a_rede',t,.5,.5,1.05,1.2,1.4);letreiro(T.c,'SOLTAVA BICHO',W/2,975,200,BRA,t=t-.0,rot=-2)
def c_semarma(T,t,g):# ela sobe sozinha no barco grande
    c=T.c;ceu_(c,(30,40,90),(240,130,90),700);c.drawRect(skia.Rect.MakeLTRB(0,690,W,H),tin((30,60,96)));c.drawLine(0,690,W,690,tin(ESC,1,10));barco(c,1250,850,2.1,g*.7,(120,60,60),-1,3);y=850+7*math.sin(g*2);x=mix(250,560,sai(r(t,0,1.2)));mulher(c,x+10,y-26,1.35);b=skia.Path();b.moveTo(x-200,y-70);b.cubicTo(x-190,y,x-150,y+30,x-120,y+30);b.lineTo(x+150,y+30);b.cubicTo(x+210,y+10,x+240,y-50,x+250,y-90);b.cubicTo(x+140,y-44,x-90,y-40,x-200,y-70);b.close();c.drawPath(b,tin(ESC,1,16));c.drawPath(b,tin((250,190,60)));agua(c,880,g,(40,90,130),(12,34,66),12);letreiro(c,'SEM ARMA NENHUMA',W/2,1005,170,t=t-.85,rot=-2);vinheta(T.a,.4);corte(T,t,0,60,.1)
def _galinha(c,x,y,e,g,s=0):
    c.save();c.translate(x,y-8*abs(math.sin(g*8+s)));c.scale(e,e);b=une(oval(0,-50,62,46),oval(46,-104,27,29),grosso(seg((40,-60),(46,-100)),34));q=skia.Path();q.addPoly([P2(-44,-70),P2(-100,-112),P2(-92,-64),P2(-104,-40),P2(-46,-34)],True);b=une(b,q);[c.drawPath(seg((k,-10),(k,22),(k+16,22)),tin(ESC,1,9)) for k in(-12,16)];cr=une(oval(34,-138,10,12),oval(50,-142,11,14),oval(64,-134,9,10));c.drawPath(cr,tin(ESC,1,12));c.drawPath(cr,tin((230,50,60)));c.drawPath(b,tin(ESC,1,15));c.drawPath(b,tin((180,104,56)));c.drawPath(seg((-30,-62),(0,-40),(26,-56)),tin(ESC,.6,8));q=skia.Path();q.addPoly([P2(70,-108),P2(96,-98),P2(70,-90)],True);c.drawPath(q,tin(ESC,1,9));c.drawPath(q,tin(AMAR));c.drawCircle(54,-108,6,tin(ESC));c.restore()
def c_humor(T,t,g):# "vou lá e fico com a mulher, com os filhos e com as galinhas"
    c=T.c;ceu_(c,(80,180,230),(214,242,248),760);c.drawRect(skia.Rect.MakeLTRB(0,760,W,H),tin((36,130,180)));c.drawLine(0,760,W,760,tin(ESC,1,10));barco(c,1480,910,1.45,g,(60,140,200),-1,3);y=900+7*math.sin(g*2);x=330;mulher(c,x+10,y-26,1.2,braco=.9);b=skia.Path();b.moveTo(x-190,y-70);b.cubicTo(x-180,y,x-140,y+30,x-110,y+30);b.lineTo(x+140,y+30);b.cubicTo(x+200,y+10,x+230,y-50,x+240,y-90);b.cubicTo(x+130,y-44,x-80,y-40,x-190,y-70);b.close();c.drawPath(b,tin(ESC,1,16));c.drawPath(b,tin((250,190,60)));agua(c,930,g,(44,150,196),(12,70,120),12)
    if t<3.75:u=t-1.9;balao(c,960,260,1500,300,(430,600),u);letreiro(c,'SE EU PEGAR VOCÊS',W/2,256,124,ESC,cor2=ESC,borda=BRA,fundo=None,t=u-.08,rot=0);letreiro(c,'AQUI DE NOVO...',W/2,378,124,ESC,cor2=ESC,borda=BRA,fundo=None,t=u-.75,rot=0)
    else:
        balao(c,1000,260,1560,400,(430,600),9);u=t-3.86
        for j,(q,nm) in enumerate(((.30,'A MULHER'),(.85,'OS FILHOS'),(1.45,'AS GALINHAS'))):
            X=470+j*510;v=u-q
            if v<=0:continue
            k=elast(v,2.6,7)
            if j==0:mulher(c,X,340,.88*k,(150,60,140))
            elif j==1:[bonequinho(c,X-60+i*120,320,(.85,.68)[i]*1.4,t=v) for i in range(2)]
            else:[_galinha(c,X-120+i*110,300,.95*k,g,i) for i in range(3)]
            letreiro(c,nm,X,420,80,ESC,cor2=ESC,borda=BRA,fundo=None,t=v-.05,rot=0)
    letreiro(c,'NO HUMOR',1250,560,200,t=t-.95,rot=-3) if t<1.85 else None;vinheta(T.a,.3);corte(T,t,0,60,.1)
def c_riam(T,t,g):img4(T,'a_galinhas',t,.5,.5,1.05,1.2,1.4)
def c_choro(T,t,g):m=img4(T,'a_choro',t,.5,.5,1.04,1.34,5.,cy1=.55)
def c_voltava(T,t,g):# outra manhã: o bote sai de novo
    c=T.c;k=suave(r(t,0,1.6));ceu_(c,tuple(int(mix(a,b,k)) for a,b in zip((60,50,100),(250,160,100))),tuple(int(mix(a,b,k)) for a,b in zip((200,110,110),(255,232,170))),720);c.drawCircle(1300,mix(860,520,k),130,tin((255,246,206)));halo(c,1300,mix(860,520,k),460,(255,230,150),.6);c.drawRect(skia.Rect.MakeLTRB(0,716,W,H),tin((50,110,146)));c.drawLine(0,716,W,716,tin(ESC,1,10));x=mix(240,1010,suave(r(t,.1,2.2)));y=880+8*math.sin(g*2.2);[c.drawPath(seg((x-250-i*90,y+24+i*6),(x-330-i*90,y+32+i*8)),tin(BRA,.7-.15*i,9)) for i in range(4)];mulher(c,x+30,y-34,1.15);b=skia.Path();b.moveTo(x-250,y-96);b.cubicTo(x-240,y-20,x-200,y+30,x-160,y+34);b.lineTo(x+190,y+34);b.cubicTo(x+270,y+10,x+310,y-60,x+330,y-110);b.cubicTo(x+200,y-54,x-100,y-50,x-250,y-96);b.close();c.drawPath(b,tin(ESC,1,18));c.drawPath(b,tin((226,90,60)));agua(c,900,g,(70,140,160),(18,60,96),14);letreiro(c,'E VOLTAVA',430,300,210,BRA,t=t-.28,rot=-3);vinheta(T.a,.4);corte(T,t,0,60,.1)
def c_trinta(T,t,g):
    i=min(2,int(t/.86));n,x,y=(('atoba1',.5,.42),('atoba3',.4,.4),('atoba2',.5,.6))[i];fot(T,n,t-i*.86,x,y,1.1,1.25,.9);t>.1 and letreiro(T.c,'MAIS DE',W/2,790,130,BRA,t=t-.1,rot=-2);letreiro(T.c,'30 ANOS',W/2,985,250,t=t-.75,rot=-2)
def c_xerife(T,t,g):
    if t<1.95:img4(T,'a_farol',t,.5,.35,1.7,1.45,2.);return
    u=t-1.95;palco(T,g,'azul');c=T.c;raios(c,W/2,480,20,(120,220,255),.16,g*6,1500,0);k=elast(u-.02,2.0,6);c.save();c.translate(W/2,430);c.rotate(-12*(1-min(1,u*2))+2*math.sin(g*1.5));c.scale(k,k)
    def est(R,ri):q=skia.Path();q.addPoly([P2(math.sin(i*math.pi/6)*(R if i%2==0 else ri),-math.cos(i*math.pi/6)*(R if i%2==0 else ri)) for i in range(12)],True);return q
    e=une(est(330,196),*[oval(math.sin(i*math.pi/3)*330,-math.cos(i*math.pi/3)*330,34,34) for i in range(6)]);c.drawPath(e,tin(ESC,1,34));c.drawPath(e,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(-300,-300),P2(300,300)],[skia.Color(255,236,140),skia.Color(232,160,30)])));c.drawCircle(0,0,170,tin(ESC));c.drawCircle(0,0,158,tin((30,120,180)));c.save();q=skia.Path();q.addCircle(0,0,158);c.clipPath(q,True)
    for j in range(3):
        p=skia.Path()
        for x in range(-180,181,12):y=10+j*52+16*math.sin(x*.045+g*3+j*1.4);p.moveTo(x,y) if x==-180 else p.lineTo(x,y)
        p.lineTo(180,200);p.lineTo(-180,200);p.close();c.drawPath(p,tin(((70,190,226),(40,150,206),(20,100,170))[j]));c.drawPath(p,tin(ESC,.9,7))
    z=skia.Path();z.moveTo(-50,14);z.cubicTo(-20,-60,20,-100,60,-108);z.cubicTo(44,-60,50,-20,66,14);z.close();c.save();c.clipRect(skia.Rect.MakeLTRB(-170,-170,170,20));c.drawPath(z,tin(ESC,1,14));c.drawPath(z,tin((120,134,156)));c.restore();c.restore();c.restore();letreiro(c,'XERIFE DO MAR',W/2,985,250,t=u-.50,rot=-2);vinheta(T.a,.35);corte(T,u,0,60,.1)
def c_hoje(T,t,g):filme(T,'tartaruga',t,.6,2.9,1.,1.05,1.16,.5,.5);letreiro(T.c,'HOJE',W/2,975,240,BRA,t=t-.36,rot=-2)
def c_nascem(T,t,g):i=0 if t<1.05 else 1;fot(T,('limao2','limao5')[i],t-i*1.05,(.5,.52)[i],(.42,.5)[i],1.25,(1.5,1.6)[i],1.2);letreiro(T.c,'CONTINUAM NASCENDO',W/2,985,175,CIANO,(20,100,170),t=t-.72,rot=-2)
_CP=[]
def copa(c,cx,cy,R):
    """floresta real vista do alto (vídeo livre), com uma clareira aberta em (cx,cy)"""
    if not _CP:
        a=np.asarray(V['mata'].quadro(.5))[420:1080,20:1194].astype(np.float32);a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC);a=np.clip(a*1.25+6,0,255);rg=np.random.default_rng(7);g=cv2.resize(rg.normal(0,1,(27,48)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);f=cv2.resize(rg.normal(0,1,(135,240)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);yy,xx=np.mgrid[0:H,0:W].astype(np.float32);d=np.hypot((xx-W/2),(yy-H/2)*1.12)+g*13+f*10;M=np.clip((R-d)/9,0,1)[...,None];s=np.clip((R-d)/150,0,1)[...,None];ch=np.float32([168,128,86])*(1+.05*g+.07*f)[...,None]*(.45+.55*s);a=a*(1-.55*np.clip(1-np.abs(d-R)/34,0,1)[...,None]);a=a*(1-M)+ch*M;_CP.append(skia.Image.fromarray(np.ascontiguousarray(np.dstack([np.clip(a,0,255).astype(np.uint8),np.full((H,W),255,np.uint8)]))))
    c.drawImage(_CP[0],cx-W/2,cy-H/2)
def casa_cima(c,x,y,e,ab=1.):
    """casinha de palha vista de cima, com o buraco escuro no meio aparecendo pela abertura"""
    c.save();c.translate(x,y);c.scale(e,e);c.drawOval(skia.Rect.MakeLTRB(-104,-84,124,112),tin(ESC,.35));q=oval(0,0,108,90);c.drawPath(q,tin(ESC,1,16));c.drawPath(q,tin((206,170,104)));[c.drawLine(math.cos(a)*26,math.sin(a)*22,math.cos(a)*102,math.sin(a)*85,tin((140,104,56),.8,6)) for a in np.linspace(0,2*math.pi,26)];c.drawCircle(0,0,30*ab,tin(ESC));c.restore()
def c_ponte(T,t,g):# o anel de coral vira uma clareira redonda na mata
    k=suave(r(t,.35,1.0));m=fot(T,'rocasb',t,.51,.53,2.0,2.3,1.5) if k<1 else None;c=T.c;cx,cy=(m(.51,.53) if m else (W/2,H/2));cx,cy=mix(cx,W/2,k),mix(cy,H/2,k)
    if k>0:
        S=skia.Surface(W,H);s=S.getCanvas();copa(s,cx,cy,350);casa_cima(s,cx,cy,1.0*elast(t-.75,2.,7) if t>.75 else 0,1.);p=skia.Paint();p.setAlphaf(k);c.drawImage(S.makeImageSnapshot(),0,0,skia.SamplingOptions(),p)
    for w_,co in((26,ESC),(14,BRA)):c.drawCircle(cx,cy,mix(430,356,k),tin(co,(1-abs(2*k-1)),w_))
    vinheta(T.a,.4);corte(T,t,0,60,.1);fecha_preto(T,t,1.15,1.45)
_T=[(387.30,c_titulo),(389.74,c_mapa),(392.36,c_anel),(394.90,c_unico),(397.82,c_nome),(399.86,c_sem),(404.26,c_banho),(405.68,c_tub),(407.12,c_tub2),(408.76,c_chega),(412.34,c_zelinha),(413.78,c_barraca),(416.02,c_43),(420.40,c_farol),(422.76,c_bino),(425.18,c_bino2),(426.18,c_oito),(429.82,c_contra),(432.70,c_ideia),(434.12,c_radios),(435.82,c_pesq),(439.36,c_chama),(443.36,c_calada),(446.18,c_nadar),(447.14,c_pesc),(449.24,c_volta),(451.06,c_nenhuma),(454.52,c_serio),(456.36,c_arma),(458.70,c_rede),(459.98,c_solta),(461.30,c_semarma),(463.76,c_humor),(469.94,c_riam),(471.34,c_choro),(476.26,c_voltava),(478.20,c_trinta),(480.78,c_xerife),(485.54,c_hoje),(488.10,c_nascem),(490.24,c_ponte),(491.72,None)]
CENAS=[(a,_T[i+1][0],f) for i,(a,f) in enumerate(_T[:-1])]
