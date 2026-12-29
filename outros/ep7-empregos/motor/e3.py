"""Caso 3: Ronin, o fiscal de bomba (tempos da narração; t = tempo dentro da cena). Sem explosão e sem vítima."""
from aux7 import *
from aux6 import _f
_k=dict
from g7 import mina
from aux6 import pessoa
def _solo(c,g,y=430,claro=False):
    """corte da terra: céu e grama em cima, terra em camadas embaixo"""
    c.drawPaint(G_((0,0),(0,y),(120,190,226),(206,236,226)));[c.drawCircle((i*420+g*14)%2300-180+dx,90+(i%2)*60+dy,R,tin(BRA,.75)) for i in range(5) for dx,dy,R in((0,0,46),(54,10,36),(-50,12,34))]
    c.drawRect(skia.Rect.MakeLTRB(-10,y,W+10,H+10),G_((0,y),(0,H),(176,92,54),(74,34,30)))
    for j,(yy,co) in enumerate(((y+190,(140,68,44)),(y+400,(104,48,38)))):
        p=skia.Path();p.moveTo(-20,H+20);[p.lineTo(x,yy+16*math.sin(x/170+j*2)) for x in range(-20,W+60,40)];p.lineTo(W+40,H+20);p.close();c.drawPath(p,tin(co))
    rg=np.random.default_rng(7);[c.drawOval(skia.Rect.MakeXYWH(float(rg.uniform(0,W)),float(rg.uniform(y+60,H)),float(rg.uniform(14,40)),float(rg.uniform(10,22))),tin((222,160,110),.35)) for _ in range(60)]
    c.drawRect(skia.Rect.MakeLTRB(-10,y-8,W+10,y+26),tin((70,142,58)));c.drawLine(-10,y+27,W+10,y+27,tin(ESC,1,8))
    for i in range(60):
        x=i*33+7;h=26+(i*37)%26;q=skia.Path();q.moveTo(x-9,y+2);q.quadTo(x-4,y-h*.5,x+7*math.sin(g*1.4+i)*.5,y-h);q.quadTo(x+5,y-h*.5,x+10,y+2);q.close();c.drawPath(q,tin(ESC,1,7));c.drawPath(q,tin((96,176,70) if i%2 else (70,146,58)))
def disco(c,x,y,e,a=1.):# mina desenhada como disco simples, sem detalhe
    c.save();c.translate(x,y);c.scale(e,e);q=skia.Rect.MakeLTRB(-84,-26,84,30);c.drawRoundRect(q.makeOutset(9,9),24,24,tin(ESC,a));c.drawRoundRect(q,18,18,tin((96,116,70),a));c.drawRoundRect(skia.Rect.MakeLTRB(-40,-52,40,-22),12,12,tin(ESC,a));c.drawRoundRect(skia.Rect.MakeLTRB(-32,-46,32,-24),9,9,tin((140,160,96),a));c.drawRoundRect(skia.Rect.MakeLTRB(-74,-18,20,-8),5,5,tin((190,206,140),.6*a));c.restore()
def prego(c,x,y,e,rot=20,a=1.):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);[(c.drawLine(0,-46,0,46,tin(co,a,w)),c.drawLine(-22,-48,22,-48,tin(co,a,w))) for co,w in((ESC,24),((176,180,204),11))];c.restore()
def tampa(c,x,y,e,a=1.):
    c.save();c.translate(x,y);c.scale(e,e);p=skia.Path();[(p.moveTo if i==0 else p.lineTo)(math.cos(i*math.pi/16)*(48 if i%2 else 40),math.sin(i*math.pi/16)*(48 if i%2 else 40)) for i in range(32)];p.close();c.drawPath(p,tin(ESC,a,14));c.drawPath(p,tin(VERM,a));c.drawCircle(0,0,28,tin(BRA,.85*a));c.restore()
def rato(c,x,y,alt,g,flip=False,anda=True,alto=0):sombra(c,x,y+4,alt*.62,14,.5);bicho(c,'r_rato',x,y-alto-(7*abs(math.sin(g*8)) if anda else 0),alt,0,flip=flip,rot=(1.6*math.sin(g*8) if anda else 0))
def _tit(T,t,g,d):
    c=T.c;_solo(c,g,560);[disco(c,x,y,1.) for x,y in((250,960),(1130,985),(1700,720))];rato(c,mix(-260,330,sai(r(t,.15,.95))),566,400,g,anda=t<.95 or 3.0<t,alto=pula(t,2.1,60)+pula(t,2.5,38));titulo(T,t,3,'O FISCAL DE BOMBA',tam=170)
def _map(T,t,g,d):
    on=mapa(T,t,(60,20),(105,12.5),420,mix(1100,1900,suave(r(t,.55,1.6))),{'Cambodia':1},ini=.0,dur=.8);x,y,z=on(104.9,12.6);c=T.c;t>.6 and ponto(c,x,y,t);placa(c,'CAMBOJA',560,860,170,t-.25,rot=-3,sem=5,alvo=(x-18,y+14) if t>.6 else None)
def _ent(T,t,g,d):# mas ficou enterrada : a câmera desce para a terra
    c=T.c;k=suave(r(t,.35,1.5));c.save();c.translate(0,mix(380,0,k));_solo(c,g,430);[disco(c,x,y,1.1*volta(r(t,.75+i*.12,1.05+i*.12),1.4)) for i,(x,y) in enumerate(((330,640),(820,790),(1290,610),(1640,840),(560,960),(1090,1000))) if t>.75+i*.12];c.restore();letreiro(c,'ENTERRADA',W/2,240,230,VERM,(150,10,40),t=t-.95,rot=-2)
def _milh(T,t,g,d):# de quatro a seis milhões
    c=T.c;n=int(900*suave(r(t,.1,4.2)));c.drawPaint(G_((0,0),(0,H),(120,58,40),(50,22,24)));z=mix(1.5,1.0,suave(r(t,0,d)));c.save();zoomc(c,z)
    for i in range(n):
        j=(i*389)%900;x=(j%36+.5)*W/36+7*math.sin(j*3.1);y=(j//36+.5)*H/25+6*math.cos(j*1.7);c.drawCircle(x,y,17,tin(ESC));c.drawCircle(x,y,12,tin((236,90,60)));c.drawCircle(x-3,y-3,4,tin((255,200,160)))
    c.restore();c.drawRect(skia.Rect.MakeLTRB(-10,380,W+10,800),macio((20,6,16),.78,40));letreiro(c,'4 A 6 MILHÕES',W/2,620,290,t=t-1.95,rot=-2);t>3.1 and letreiro(c,'DE MINAS',W/2,790,150,BRA,t=t-3.2,rot=-2)
    if t<1.95:letreiro(c,'QUANTAS AINDA?',W/2,640,190,BRA,t=t-.25,rot=-2)
def _apita(T,t,g,d):# mina, prego, tampinha : o detector passa e apita para os três
    c=T.c;_solo(c,g,470);X=(380,960,1540);Q=(1.02,1.85,2.62);kx=X[0]-330;x=mix(kx,X[0],suave(r(t,.2,.95)));x=mix(x,X[1],suave(r(t,1.3,1.75)));x=mix(x,X[2],suave(r(t,2.1,2.55)));disco(c,X[0],690,1.3);prego(c,X[1],690,1.6);tampa(c,X[2],690,1.5)
    c.save();c.translate(x,430);c.drawLine(20,0,430,-520,tin(ESC,1,34));c.drawLine(20,0,430,-520,tin((255,206,20),1,17));c.drawOval(skia.Rect.MakeLTRB(-150,-30,150,34),tin(ESC,1,40));c.drawOval(skia.Rect.MakeLTRB(-150,-30,150,34),tin((120,126,160),1,20));c.restore()
    for i,(xx,q,n) in enumerate(zip(X,Q,('MINA','PREGO','TAMPINHA'))):
        u=t-q
        if u>0:
            for j in range(3):v=(u*1.7+j/3)%1;u<.75 and c.drawCircle(xx,600,70+250*v,tin((255,90,60),1-v,10))
            letreiro(c,'BIP!',xx-40,310,130,VERM,(150,10,40),t=u,rot=-6);letreiro(c,n,xx,930,130,BRA,t=u-.05,rot=-2)
def quadra(c,x,y,w,h,k,cor,g):
    c.save();c.translate(x,y);q=skia.Rect.MakeLTRB(-w/2,-h/2,w/2,h/2);c.drawRect(q.makeOutset(12,12),tin(ESC));c.drawRect(q,tin((190,96,60)));c.save();c.clipRect(q);c.drawRect(skia.Rect.MakeLTRB(-w/2,-h/2,w/2,-h/2+h*k),tin(cor,.8));c.restore();[c.drawRect(z,tin(BRA,1,7)) for z in(q.makeInset(26,26),skia.Rect.MakeLTRB(-w/2+90,-h/2+26,w/2-90,h/2-26))];c.drawLine(-w/2+90,-h*.2,w/2-90,-h*.2,tin(BRA,1,6));c.drawLine(-w/2+90,h*.2,w/2-90,h*.2,tin(BRA,1,6));c.drawLine(0,-h*.2,0,h*.2,tin(BRA,1,6));c.drawLine(-w/2-30,0,w/2+30,0,tin(ESC,1,16));c.drawLine(-w/2-30,0,w/2+30,0,tin(BRA,1,7));c.restore()
def _tenis(T,t,g,d):# até quatro dias; o ronin em meia hora
    c=T.c;grad(c,(96,170,110),(34,92,70));reticula(c,0,0,W,H,(150,210,140),.3,30);k=suave(r(t,3.55,3.95));x=mix(W/2,520,k);z=mix(1.,.86,k);dia=1+3*r(t,.9,2.9);c.save();c.translate(x,mix(560,528,k));c.scale(z,z);quadra(c,0,0,560,800,min(1,dia/4)*r(t,.5,.8),(255,206,20),g);hx=200*math.sin(t*3.2);hy=-400+800*min(1,dia/4)*r(t,.5,.8);pessoa(c,hx,hy-60,1.0);c.restore()
    if t<3.55:letreiro(c,f'{int(dia)} DIA'+('S' if dia>=2 else ''),1590,600,210,t=t-1.3,rot=-3);t<1.9 and letreiro(c,'1 QUADRA DE TÊNIS',W/2,1040,120,BRA,t=t-.55,rot=-2)
    else:
        letreiro(c,'4 DIAS',520,1035,150,t=9,rot=-2);u=t-3.75;c.save();c.translate(1400,528);c.scale(.86*volta(r(u,0,.3),1.2),.86*volta(r(u,0,.3),1.2));kk=r(u,.5,2.1);quadra(c,0,0,560,800,kk,(120,240,140),g);c.restore()
        if u>.3:lin=kk*6;xx=1400+200*(1-4*abs((lin%1)-.5));rato(c,xx,528+.86*(-400+800*kk)+30,150,g,flip=(lin%1)>.5)
        letreiro(c,'30 MINUTOS',1400,1035,150,(120,240,140),t=u-1.0,rot=-2)
def _tanz(T,t,g,d):
    on=mapa(T,t,(60,10),(35,-6.4),420,mix(1050,1750,suave(r(t,.5,1.5))),{'Tanzania':1,'United Republic of Tanzania':1},ini=.0,dur=.8);x,y,z=on(37.6,-6.8);c=T.c;t>.55 and ponto(c,x,y,t);placa(c,'TANZÂNIA',560,860,160,t-1.15,rot=-3,sem=5,alvo=(x-18,y+14) if t>1.2 else None);bicho(c,'r_rato',1600,1040+(1-volta(r(t,.1,.4),1.4))*600,520,0)
def _cheiro(T,t,g,d):# não procura metal; procura o cheiro; prego para ele não existe
    c=T.c;_solo(c,g,470);c.drawRect(skia.Rect.MakeLTRB(0,0,W,H),tin((8,14,50),.55));k=1-r(t,3.95,4.4);prego(c,620,700,1.7,20,.12+.88*k);disco(c,1380,730,1.6)
    if t>1.75:
        a=r(t,1.75,2.3)
        for i in range(11):u=(g*.35+i/11)%1;x=1380+70*math.sin(u*7+i*2.3)-u*260;y=690-u*300;c.drawCircle(x,y,34+60*u,macio((255,170,60),.6*a*math.sin(math.pi*u),14))
        placa(c,'CHEIRO DO EXPLOSIVO',1390,985,110,t-1.95,rot=-2,sem=5)
    x=mix(-250,980,suave(r(t,.1,2.6)));x+=0;rato(c,x,476,400,g,anda=t<2.6);t<1.7 and letreiro(c,'METAL? NEM LIGA',W/2,250,170,BRA,t=t-.3,rot=-2)
    if k<1:letreiro(c,'PREGO? QUE PREGO?',560,880,120,t=t-4.15,rot=-2);c.drawCircle(620,700,110+30*math.sin(g*5),tin(BRA,.35*(1-k),6))
def _pata(T,t,g,m,d):letreiro(T.c,'PARA...',500,250,190,BRA,t=t-.15,rot=-3);letreiro(T.c,'E ARRANHA',1330,985,190,t=t-1.75,rot=-3)
def _emcima(T,t,g,d):# em cima da mina ... silêncio
    c=T.c;k=suave(r(t,0,2.8));c.save();zoomc(c,mix(1.05,1.42,k),W/2,130);_solo(c,g*.4,470);p=.5+.5*math.sin(g*3);c.drawCircle(W/2,560,mix(150,190,p),macio(VERM,.35+.25*p,40));disco(c,W/2,610,1.35);fr=t<.7;rato(c,W/2-20,476,400,g if fr else 0,anda=fr)
    c.restore();vinheta(T.a,.55+.35*k);t<1.2 and letreiro(c,'EM CIMA DA MINA',W/2,960,170,VERM,(150,10,40),t=t-.05,rot=-2)
def _leve(T,t,g,d):# e não acontece nada, porque ele é leve demais
    c=T.c;palco(T,g,'azul');u=t-1.55
    if u<0:raios(c,W/2,560,12,AMAR,.12,g*.2);bicho(c,'r_rato',W/2,1010,680+10*math.sin(g*3),0);letreiro(c,'...NADA',W/2,220,230,BRA,t=t-.25,rot=-2);return
    # balança: o rato de um lado, a mina precisa de muito mais
    a=math.radians(mix(0,9,volta(r(u,.15,.6),1.6)));cx,cy=W/2,470;c.drawLine(cx,cy,cx,990,tin(ESC,1,44));c.drawLine(cx,cy,cx,990,tin((255,206,20),1,24));c.drawLine(cx-200,990,cx+200,990,tin(ESC,1,44));c.drawLine(cx-196,990,cx+196,990,tin((255,206,20),1,24));dx,dy=520*math.cos(a),520*math.sin(a);c.drawLine(cx-dx,cy-dy,cx+dx,cy+dy,tin(ESC,1,40));c.drawLine(cx-dx,cy-dy,cx+dx,cy+dy,tin((255,206,20),1,20));c.drawCircle(cx,cy,34,tin(ESC));c.drawCircle(cx,cy,20,tin(VERM))
    for s in(-1,1):
        x,y=cx+s*dx,cy+s*dy;[c.drawLine(x,y,x+k*170,y+270,tin(ESC,1,9)) for k in(-1,1)];q=skia.Path();q.moveTo(x-200,y+262);q.quadTo(x,y+370,x+200,y+262);q.close();c.drawPath(q,tin(ESC,1,22));c.drawPath(q,tin((206,210,232)))
        if s<0:bicho(c,'r_rato',x,y+272,270,0)
        else:
            z=skia.Path();z.addPoly([P2(x-110,y+262),P2(x-84,y+70),P2(x+84,y+70),P2(x+110,y+262)],True);c.drawPath(z,tin(ESC,1,22));c.drawPath(z,tin((90,90,124)));c.drawCircle(x,y+46,30,tin(ESC,1,22));c.drawCircle(x,y+46,30,tin((90,90,124),1,8));texto(c,'PESO',x,y+160,64,BRA,'Bangers');texto(c,'QUE DISPARA',x,y+214,40,BRA,'Bangers')
    letreiro(c,'LEVE DEMAIS',W/2,250,220,t=t-1.65,rot=-2)
def _109(T,t,g,d):# de 2021 a 2025 achou 109 minas
    c=T.c;_solo(c,g,560);k=suave(r(t,.6,4.0));n=int(round(109*k));
    for i in range(109):
        if i>=n:break
        x=70+(i%22)*85;y=650+(i//22)*88;u=k*109-i;e=.42*volta(min(1,u*.25+.4),1.3);c.save();c.translate(x,y);c.scale(e,e);q=skia.Path();q.addPoly([P2(0,-84),P2(84,62),P2(-84,62)],True);c.drawPath(q,tin(ESC,1,30));c.drawPath(q,tin(VERM));texto(c,'!',0,48,120,BRA,'Bangers');c.restore()
    rato(c,mix(-150,W-190,r(t,.3,4.2)),566,230,g);letreiro(c,'2021 A 2025',420,190,120,BRA,t=t-.35,rot=-2);t>.6 and letreiro(c,str(n)+(' MINAS' if n==109 else ''),1300,230,220,t=9,rot=-2)
def pegada(c,x,y,e,rot,cor,a=1.):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);p=une(*[_ov(*v) for v in((0,-14,17,24),(0,24,13,15),(-15,-46,6,8),(-5,-51,6,8),(6,-50,5.5,7.5),(15,-45,5,7))]);c.drawPath(p,tin(ESC,.8*a,8));c.drawPath(p,tin(cor,a));c.restore()
def _ov(x,y,a,b):p=skia.Path();p.addOval(skia.Rect.MakeLTRB(x-a,y-b,x+a,y+b));return p
def _passos(T,t,g,d):# 109 lugares em que alguém ia pisar
    c=T.c;grad(c,(196,116,66),(120,60,44));reticula(c,0,0,W,H,(226,150,90),.25,30);z=1+.06*r(t,0,d);c.save();zoomc(c,z)
    for i in range(109):
        x=(i%14+.5)*W/14+22*math.sin(i*2.1);y=(i//14+.6)*H/8.3+16*math.cos(i*1.3);k=r(t,.35+(i%14)*.05+(i//14)*.03,.7+(i%14)*.05+(i//14)*.03)
        if k<1:c.drawCircle(x,y,26*(1-k),tin(ESC));c.drawCircle(x,y,20*(1-k),tin(VERM))
        if k>0:pegada(c,x,y,1.0*k,(-16 if i%2 else 14),(255,240,214))
    c.restore();c.drawRect(skia.Rect.MakeLTRB(-10,820,W+10,H+40),macio((30,10,20),.75,40));letreiro(c,'ALGUÉM IA PISAR',W/2,985,190,t=t-1.0,rot=-2)
def _cra(T,t,g,d):
    k=sai(r(t,0,.30));cracha(T.c,W/2,mix(-500,585,k),3,'RONIN',[('CARGO','DETECÇÃO DE EXPLOSIVOS',t-.22),('SALÁRIO','BANANA, AMENDOIM E ABACATE',t-1.42),('PATRÃO','UMA ONG',t-2.9)],fotinha('r_rato',400,6),7*math.exp(-t*2.)*math.cos(t*6)-1.5,1.08,g)
    if t>1.6:e=volta(r(t,1.6,1.9),1.4);c=T.c;c.save();c.translate(1590,900);c.scale(e,e);[_bolinha(c,n,-150+i*150,(20,-30,30)[i],92,z) for i,(n,z) in enumerate((('q_banana',1.25),('q_amend',1.5),('q_abac',1.7)))];c.restore()
def _bolinha(c,n,x,y,R,z):# comida de verdade numa foto redonda
    p=skia.Path();p.addCircle(x,y,R);c.drawCircle(x+4,y+10,R+8,macio(ESC,.5,8));c.drawCircle(x,y,R+9,tin(ESC));c.drawCircle(x,y,R+4,tin((255,250,236)));c.save();c.clipPath(p,skia.ClipOp.kIntersect,True);retrato(n,z,.5,.5)(c,skia.Rect.MakeLTRB(x-R,y-R,x+R,y+R));c.restore()
def _dia(c,tx,t,co):
    k=elast(t,2.6,7)*2.2;c.save();c.translate(W/2,560);c.scale(k,k);c.rotate(-4);q=skia.Rect.MakeLTRB(-215,-190,215,190);c.drawRoundRect(q.makeOffset(12,16),22,22,tin(ESC,.55));c.drawRoundRect(q.makeOutset(9,9),28,28,tin(ESC));c.drawRoundRect(q,20,20,tin((250,246,234)));c.save();c.clipRect(skia.Rect.MakeLTRB(-215,-190,215,-100));c.drawRoundRect(q,20,20,tin(co));c.restore();texto(c,'FIM DA SEMANA',0,-122,58,BRA,'Bangers');texto(c,tx,0,85,170 if len(tx)<6 else 132,ESC,'Bangers');[(c.drawLine(x,-215,x,-170,tin(ESC,1,22)),c.drawLine(x,-215,x,-170,tin((200,200,214),1,12))) for x in(-120,120)];c.restore()
def _sexta(T,t,g,d):_dia(T.c,'SEXTA',t-1.15,VERM) if t>1.15 else _dia(T.c,'QUINTA',9,VERM);t>1.15 and bate(T,t,1.2,10)
def _arranha(T,t,g,d):# o rato arranha ou não arranha
    c=T.c;ESQ=skia.Rect.MakeLTRB(0,0,W/2,H);DIR=skia.Rect.MakeLTRB(W/2,0,W,H)
    for q,n,q0,x,co in((ESQ,'ARRANHA',.45,480,VERM),(DIR,'NÃO ARRANHA',1.45,1440,(120,240,140))):
        c.save();c.clipRect(q);c.translate(q.left(),0);a=t>q0;c.save();zoomc(c,1.0,480,540);_solo(c,g,520);e_=x==480;disco(c,480,650,1.3) if e_ else None;tr=(3.5*math.sin(t*46) if e_ and a else 0);rato(c,480+tr,526,360,g,anda=not e_);
        if e_ and a:[c.drawCircle(560+j*24+50*((t*3+j*.3)%1),520-70*math.sin(math.pi*((t*3+j*.3)%1)),10,tin((176,92,54))) for j in range(5)]
        c.restore();a or c.drawRect(skia.Rect.MakeLTRB(0,0,W/2,H),tin((8,4,30),.55));c.restore();letreiro(c,n,x,1000,140,co,t=t-q0,rot=-3);a and certo_(c,x+(250 if x==480 else 0),770,1.0*volta(r(t,q0+.1,q0+.35),1.5),x!=480)
    c.drawLine(W/2,0,W/2,H,tin(ESC,1,26));c.drawLine(W/2,0,W/2,H,tin(AMAR,1,11))
def _trilho(T,t,g,d):# a cordinha vira trilho
    c=T.c;k=suave(r(t,.55,1.7));_solo(c,g,480) if k<1 else None;k>0 and (c.saveLayerAlpha(skia.Rect.MakeLTRB(0,0,W,H),int(255*k)),c.drawPaint(G_((0,0),(0,560),(255,190,96),(255,232,170))),c.drawRect(skia.Rect.MakeLTRB(-10,480,W+10,H+10),G_((0,480),(0,H),(206,150,86),(120,74,50))),c.restore())
    x=mix(300,2300,entra(r(t,.2,1.3)));y=640;cordao(c,-40,W+40,y,g,cor=(235,60,70),onda=8*(1-k)) if k<1 else None;k<1 and rato(c,x,y+6,240,g)
    if k>0:
        e=mix(.0,1.,k)
        for i in range(22):xx=i*100-60;c.drawRoundRect(skia.Rect.MakeLTRB(xx-26,y-70*e,xx+26,y+190*e),6,6,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(xx-18,y-62*e,xx+18,y+182*e),4,4,tin((130,80,50)))
        for yy in(y,y+120*e):c.drawLine(-40,yy,W+40,yy,tin(ESC,1,38));c.drawLine(-40,yy-4,W+40,yy-4,tin((170,176,204),1,20));c.drawLine(-40,yy-9,W+40,yy-9,tin(BRA,.7,5))
        u=r(t,1.5,d)
        if u>0:c.drawCircle(mix(W+400,980,u),y-160,150+80*u,macio((255,240,180),.8,50))
_T=[(407.22,pal('titulo3',_tit,None,.3)),(408.70,_f('mapa3',_map)),(410.10,fto('campo','q_arroz',(.5,.5,1.05,1.28,.55,.55),B('NÃO PISE NA GRAMA',.95,175))),(412.35,vid('placa3','rfaplaca',.1,(1.02,1.16,.55,.45))),(414.60,_f('enterrada',_ent)),
(416.60,_f('milhoes',_milh)),(423.45,fto('roca','q_roca2',(.5,.5,1.04,1.18),PL('NA ROÇA',360,930,150,.12))),(424.85,fto('trilha','q_trilha',(.5,.5,1.04,1.20,.45,.6),PL('NA TRILHA',380,930,150,.12))),(426.12,fto('escola','q_escola',(.5,.5,1.04,1.24,.55,.7),PL('NO CAMINHO DA ESCOLA',W/2,960,140,.15))),
(428.05,vid('det','rfadet',.1,(1.03,1.14,.5,.5),L('DETECTOR DE METAL',W/2,985,170,1.35))),(431.10,vid('passo','rfaplaca',2.4,(1.12,1.24,.3,.5),L('UM PASSO DE CADA VEZ',W/2,985,155,.35))),(433.90,pal('apita',_apita,None)),(438.18,pal('tenis',_tenis,None)),
(445.05,vid('eumrato','rato1',.45,(1.04,1.20,.45,.6),B('É UM RATO!',.55,215,y=255))),(447.20,_f('tanz',_tanz)),(450.30,pal('cheiro',_cheiro,None)),(456.45,vid('corda1','rfalinha',.1,(1.02,1.12,.5,.5),B('PRESO NUMA CORDINHA',.75,165))),(458.35,fto('corda2','q_apcorda',(.40,.5,1.45,1.35,.55,.45),None)),
(459.95,vid('arranha1','rfaarr',.1,(1.03,1.22,.5,.55),_pata)),(463.70,pal('emcima',_emcima,None)),(467.05,pal('leve',_leve,None)),(471.25,fto('grupo','q_jones',(.5,.5,1.04,1.24,.55,.5),None)),(474.0,fto('grupo2','q_apcampo',(.5,.5,1.16,1.02,.5,.5),SE('NENHUM RATO PERDIDO',W/2,930,.45,cor=VERDE_,rot=-4,tam=170))),
(476.10,pal('109',_109,None)),(481.40,vid('recorde','rfabraco',2.9,(1.04,1.18,.4,.4),junta(MO(40),B('LIVRO DOS RECORDES',.35,175)))),(483.68,pal('passos',_passos,None)),(486.62,pal('cracha3',_cra,'azul')),
(490.0,fto('comida','q_abac',(.5,.5,1.05,1.28,.5,.45),B('O FAVORITO',.10,180))),(491.42,pal('sexta',_sexta,'roxo')),(493.35,fto('bochecha','q_amend',(.5,.5,1.05,1.32,.5,.45),B('BOCHECHA CHEIA',.75,190))),(495.65,fto('banquete','q_banana',(.5,.5,1.22,1.04,.5,.45),None)),
(497.40,vid('tratador','rfabraco',.1,(1.02,1.12,.5,.5),None)),(500.0,vid('cordinha','rfalinha',1.8,(1.10,1.20,.5,.5))),(502.35,vid('equip','rfabota',.1,(1.02,1.10,.4,.6),CIT(['“ELE NÃO É UM EQUIPAMENTO.”'] if 0 else ['ELE NÃO É UM EQUIPAMENTO.'],W/2,850,125,.60,'Tratador do Ronin'))),(505.45,vid('parceiro','rfabraco',.2,(1.20,1.30,.4,.4),B('PARCEIRO',.10,220))),(506.90,vid('colega','rfabraco',4.2,(1.12,1.22,.5,.5),B('COLEGA',.08,220))),
(508.20,vid('confianca','rato1',.75,(1.14,1.04,.5,.4))),(510.80,pal('arrnao',_arranha,None)),(513.95,vid('pisa','rfabota',3.4,(1.03,1.14,.5,.4),None)),(516.55,pal('trilho',_trilho,None,.3)),(519.35,None)]
CENAS=fecha(_T)
