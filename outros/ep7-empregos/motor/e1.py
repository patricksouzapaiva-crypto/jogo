"""Caso 1: o boto de Laguna, o patrão (tempos da narração; t = tempo dentro da cena). Da Caroba em diante: quieto, água e luz de fim de tarde."""
from aux7 import *
from aux6 import _f
import pec6 as _P
_k=dict
TURVA=((112,132,70),(44,60,36))
def _agua(c,g,cor=TURVA,raio=.10):
    c.drawPaint(G_((0,0),(0,H),*cor))
    for i in range(7):x=W*(i+.5)/7+70*math.sin(g*.6+i);p=skia.Path();p.addPoly([P2(x-40,-20),P2(x+50,-20),P2(x+210,H),P2(x-30,H)],True);c.drawPath(p,macio((240,250,200),raio,24))
    rg=np.random.default_rng(5)
    for i in range(40):x=(float(rg.uniform(0,W))+g*float(rg.uniform(8,26)))%W;y=float(rg.uniform(0,H))+8*math.sin(g+i);c.drawCircle(x,y,float(rg.uniform(3,8)),tin((236,236,190),.28))
def boto(c,x,y,alt,g,flip=False,rot=0.,op=1.):bicho(c,'r_boto',x,y+10*math.sin(g*2.2),alt,0,flip=flip,rot=rot+3*math.sin(g*2.2+.8),op=op)
def peixe(c,x,y,e,rot=0.,cor=(206,216,226),a=1.):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);p=skia.Path();p.moveTo(50,0);p.cubicTo(24,-24,-20,-22,-42,-3);p.lineTo(-68,-20);p.lineTo(-60,0);p.lineTo(-68,20);p.lineTo(-42,3);p.cubicTo(-20,22,24,24,50,0);p.close();c.drawPath(p,tin(ESC,a,9));c.drawPath(p,tin(cor,a));c.drawCircle(30,-5,4.5,tin(ESC,a));c.drawLine(-30,5,20,8,tin(BRA,.6*a,3));c.restore()
def cardume(c,x,y,n,g,R=(260,130),e=.8,sem=4,flip=False,a=1.):
    rg=np.random.default_rng(sem)
    for i in range(n):
        an=float(rg.uniform(0,6.28));q=math.sqrt(float(rg.uniform(0,1)));px=x+R[0]*q*math.cos(an)+10*math.sin(g*2+i);py=y+R[1]*q*math.sin(an)+8*math.cos(g*2.6+i);peixe(c,px,py,e*float(rg.uniform(.8,1.15)),(180 if flip else 0)+6*math.sin(g*5+i),a=a)
def barb(c,x,y,e,co=(110,132,160),a=1.,flip=True):# nadadeira de verdade (recorte de foto); flip: nadando para a esquerda
    f=skia.ColorFilters.Matrix([1.3*co[0]/118,0,0,0,.02, 0,1.3*co[1]/124,0,0,.02, 0,0,1.3*co[2]/140,0,.02, 0,0,0,1,0]);n='r_barb'
    if n not in _P._SL:_P._SL[n]=skia.Image.fromarray(np.ascontiguousarray(rec(n)),skia.ColorType.kRGBA_8888_ColorType,skia.AlphaType.kPremul_AlphaType)
    s=_P._SL[n];k=92*e/s.height();c.save();c.translate(x,y);c.scale(-k if flip else k,k);c.drawImage(s,-s.width()*.5,-s.height(),skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear),skia.Paint(Alphaf=a,ColorFilter=f));c.restore()
def _tit(T,t,g,d):
    c=T.c;grad(c,(255,206,120),(236,120,90));raios(c,W/2,700,14,(255,240,190),.22,g*.08);onda(c,820,g,((70,120,150),(20,50,90)));k=r(t,.25,1.35);h=math.sin(math.pi*k)
    if 0<k<1:bicho(c,'r_salta',1500+60*k,1330-440*h,470,0,rot=mix(-32,14,k))
    k2=r(t,2.0,3.10);h=math.sin(math.pi*k2)
    if 0<k2<1:bicho(c,'r_salta',420-60*k2,1330-440*h,470,0,rot=mix(32,-14,k2),flip=True)
    onda(c,930,g+1,((60,110,146),(14,40,80)));titulo(T,t,1,'O PATRÃO',tam=210)
def _map(T,t,g,d):
    on=mapa(T,t,(-30,0),(-50,-26),420,mix(1050,2100,suave(r(t,.5,1.5))),{'Brazil':1},ini=.0,dur=.8);x,y,z=on(-48.78,-28.48);c=T.c;t>.55 and ponto(c,x,y,t);placa(c,'LAGUNA',620,820,180,t-.20,rot=-3,sem=5,alvo=(x-18,y+14) if t>.6 else None,sub='Santa Catarina')
def _chefe(T,t,g,d):
    from pec7 import poltrona,sala
    c=T.c;c.save();zoomc(c,1.04+.08*r(t,0,d),W/2,430);sala(c,'01',g,.45);poltrona(c,W/2,1010,.93,.4*math.sin(t*2.2),0);c.restore();letreiro(c,'CADÊ O CHEFE?',W/2,1010,190,t=t-.30,rot=-2)
def _naoprende(T,t,g,m,d):letreiro(T.c,'NINGUÉM PRENDEU',W/2,215,150,BRA,t=t-.20,rot=-2);letreiro(T.c,'NINGUÉM TREINOU',W/2,440,150,t=t-1.05,rot=-2)
def _sonar(T,t,g,m,d):# o boto (vídeo real) enxerga com o som : a varredura revela o cardume
    c=T.c;bx=float(np.interp(t,[0,.8,1.6,2.4,3.2],[1400,1370,1180,900,760]));by=float(np.interp(t,[0,1.6,2.4,3.2],[735,732,775,800]));vis=r(t,.45,1.1)
    for j in range(4):
        u=((t*.8+j/4)%1);R=60+1200*u
        if t>j*.18:q=skia.Rect.MakeLTRB(bx-R,by-R,bx+R,by+R);c.drawArc(q,-62,64,False,tin(ESC,.5*(1-u),22));c.drawArc(q,-62,64,False,tin((150,250,255),.95*(1-u),13))
    c.saveLayerAlpha(skia.Rect.MakeLTRB(0,0,W,H),int(255*vis));[c.drawPath(_halo(1470,470,360,190),macio((150,250,255),.32,40))];cardume(c,1470,470,26,g,(290,140),.95,flip=False);c.restore();letreiro(c,'ENXERGA COM O SOM',690,185,150,(170,246,255),t=t-.95,rot=-2)
def _halo(x,y,a,b):p=skia.Path();p.addOval(skia.Rect.MakeLTRB(x-a,y-b,x+a,y+b));return p
def homem_(c,x,y,e,cor=(236,206,120)):# pescador visto de cima: chapéu de palha e ombros
    c.save();c.translate(x,y);c.scale(e,e);c.drawOval(skia.Rect.MakeLTRB(-62,-30,62,34),tin(ESC));c.drawOval(skia.Rect.MakeLTRB(-53,-22,53,26),tin((60,96,130)));c.drawCircle(0,0,46,tin(ESC));c.drawCircle(0,0,38,tin(cor));c.drawCircle(0,0,20,tin(tuple(int(v*.84) for v in cor)));c.drawCircle(0,0,38,tin(ESC,.35,4));c.restore()
def _cerca(T,t,g,d):# vista de cima : acha, cerca e empurra o cardume para a margem, onde estão os homens
    c=T.c;_agua(c,g,((120,140,86),(76,104,70)),.0);p=skia.Path();p.moveTo(-20,H+20);p.lineTo(-20,930);[p.lineTo(x,930+22*math.sin(x/190+.4)) for x in range(-20,W+60,40)];p.lineTo(W+20,H+20);p.close();c.drawPath(p,tin(ESC,1,16));c.drawPath(p,tin((236,206,146)))
    k=suave(r(t,1.7,4.2));cx,cy=W/2+60,mix(500,620,k);ap=mix(1.25,.72,suave(r(t,.5,3.4)));cardume(c,cx,cy,30,g,(330*ap,150*ap),.72)
    a=mix(-2.8,-.35,suave(r(t,.25,1.6))) if t<1.7 else -math.pi/2+1.15*math.sin((t-1.7)*2.6+1.55);Rx,Ry=560*ap+70,250*ap+40;bx,by=cx+Rx*math.cos(a),cy+Ry*math.sin(a);ang=math.degrees(math.atan2(cy-by,cx-bx));rast=skia.Path()
    for i in range(16):
        b=a-.09*i*(1 if t<1.7 else math.copysign(1,math.cos((t-1.7)*2.6+1.55)));(rast.moveTo if i==0 else rast.lineTo)(cx+Rx*math.cos(b),cy+Ry*math.sin(b))
    c.drawPath(rast,tin(BRA,.35,26));botocima(c,bx,by,.95,ang if t>1.7 else math.degrees(a)+100,g)
    for i in range(5):homem_(c,300+i*330,880+12*math.sin(i*2+g*.7),1.15)
    if t>2.2:
        for i in range(3):u=(t*.9+i/3)%1;q=skia.Path();x,y=cx,cy+170*ap+30+130*u;q.moveTo(x-46,y);q.lineTo(x,y+36);q.lineTo(x+46,y);c.drawPath(q,tin(ESC,1-u,30));c.drawPath(q,tin(AMAR,1-u,15))
    letreiro(c,'ACHA' if t<1.55 else ('CERCA' if t<2.35 else 'EMPURRA PRA MARGEM'),W/2 if t>=2.35 else 270,170,170 if t>=2.35 else 150,t=t-(.35 if t<1.55 else 1.55 if t<2.35 else 2.35),rot=-2)
def botocima(c,x,y,e,rot,g):# boto visto de cima, indo para +x
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);s=8*math.sin(g*7);f=skia.Path()
    f.moveTo(-10,0)
    for sy in(-1,1):f.moveTo(30,sy*26);f.cubicTo(10,sy*70,-24,sy*92,-44,sy*92);f.cubicTo(-34,sy*66,-22,sy*46,-10,sy*28);f.close()
    f.moveTo(-150,s);f.cubicTo(-176,s-20,-196,s-60,-214,s-66);f.cubicTo(-206,s-30,-196,s-10,-190,s);f.cubicTo(-196,s+10,-206,s+30,-214,s+66);f.cubicTo(-196,s+60,-176,s+20,-150,s);f.close()
    b=skia.Path();b.moveTo(160,-9);b.cubicTo(146,-17,134,-18,122,-22);b.cubicTo(88,-66,-60,-56,-160,s-6);b.lineTo(-160,s+6);b.cubicTo(-60,56,88,66,122,22);b.cubicTo(134,18,146,17,160,9);b.cubicTo(167,5,167,-5,160,-9);b.close()
    c.drawPath(f,tin(ESC,1,16));c.drawPath(b,tin(ESC,1,16));c.drawPath(f,tin((104,98,114)));c.drawPath(b,G_((0,-56),(0,56),(168,160,176),(108,102,118)));q=skia.Path();q.moveTo(20,0);q.lineTo(-50,-7);q.lineTo(-50,7);q.close();c.drawPath(q,tin(ESC));c.restore()
def _gesto(T,t,g,m,d):pass
def _antes(T,t,g,d):# jogou antes, não pega; jogou depois, não pega : três posições na mesma água
    c=T.c;_agua(c,g,((120,140,86),(76,104,70)),.0);Q=1.72;f=t>Q;u=t-(Q if f else 0);cardume(c,mix(1700,1150,u/1.7) if not f else mix(860,150,u/1.7),560,18,g,(200,110),.72,flip=True);rede(c,960,560,min(1,u/.5),.95 if u>.02 else 0);letreiro(c,'DEPOIS' if f else 'ANTES',W/2,170,190,t=u-.05,rot=-2);u>.8 and selo_(c,'NÃO PEGA',1520,880,u-.8,rot=-6,tam=170);homem_(c,960,880,1.4)
def rede(c,x,y,k,a=1.,cor=(240,250,255)):
    """tarrafa aberta vista de cima"""
    if k<=0 or a<=0:return
    R=300*sai(k)
    for w,co in((15,ESC),(6,cor)):
        [c.drawCircle(x,y,R*q,tin(co,a,w if q==1 else w*.55)) for q in(1,.75,.5,.25)];[c.drawLine(x,y,x+R*math.cos(i*math.pi/8),y+R*math.sin(i*math.pi/8),tin(co,a,w*.5)) for i in range(16)]
    [c.drawCircle(x+R*math.cos(i*math.pi/16),y+R*math.sin(i*math.pi/16),9,tin(ESC,a)) or c.drawCircle(x+R*math.cos(i*math.pi/16),y+R*math.sin(i*math.pi/16),5,tin((170,176,204),a)) for i in range(32)]
def _4x(T,t,g,d):# quem acerta a hora do boto pega quase quatro vezes mais tainha
    c=T.c;palco(T,g,'azul');c.drawLine(180,900,W-180,900,tin(ESC,1,16));c.drawLine(180,900,W-180,900,tin(BRA,1,6))
    for i in range(3):u=t-.15-i*.06;u>0 and peixe(c,560,850-i*62-300*(1-sai(r(u,0,.25))),1.7,cor=(180,190,206))
    n=int(11.5*suave(r(t,.9,2.3)))
    for i in range(n):peixe(c,1240+(i%2)*230,850-(i//2)*102+(i%2)*6,1.9,cor=(255,214,90))
    letreiro(c,'SEM O BOTO',560,1010,110,BRA,t=t-.2,rot=-2);letreiro(c,'COM O BOTO',1355,1010,110,t=t-.9,rot=-2);t>1.9 and letreiro(c,'QUASE 4X MAIS',W/2,205,190,t=t-1.95,rot=-2)
def _123(T,t,g,d):# mostra uma, duas, três vezes; o cara não joga; larga o peixe e vai embora
    c=T.c;grad(c,(255,214,140),(236,150,100));y0=560;onda(c,y0,g,((92,130,130),(26,60,70)));Q=(2.35,2.95,3.35);n=sum(t>q for q in Q);fora=t-6.75
    bicho(c,'r_pescador',1500,1090,760,0) if 0 else None
    c.save();c.clipRect(skia.Rect.MakeLTRB(1100,0,W+10,y0+240));bicho(c,'r_pescador',1500,y0+500,900,0);c.restore()
    if fora<0:
        u=max([-9]+[t-q for q in Q if t>q]);h=(math.sin(math.pi*min(1,u/.62)) if 0<u<.62 else 0) if n<3 else (1 if 0 else math.sin(math.pi*min(1,u/.62)) if u<.62 else 0);yb=y0+300-250*h;c.save();c.clipRect(skia.Rect.MakeLTRB(0,0,1080,H));h=max(h,.46+.03*math.sin(t*3)) if n else .46+.05*math.sin(t*3);h*=sai(r(t,.15,.7));yb=1330-520*h;bicho(c,'r_espia',520,yb,600,0,flip=True,rot=3*math.sin(t*4));peixe(c,775,yb-650-30*math.sin(t*4),1.5,-62);c.restore()
    else:k=suave(r(fora,.15,1.6));peixe(c,775+20*math.sin(t*5),mix(y0-20,H+80,entra(r(fora,0,1.1))),1.5,-62+150*r(fora,0,1.));c.save();c.clipRect(skia.Rect.MakeLTRB(-400,0,W,y0+6));barb(c,mix(520,-260,k),y0+30,1.7);c.restore()
    onda(c,y0+190,g+1.2,((72,112,120),(14,44,58)));
    if 0<n and t<4.3:letreiro(c,str(n),1010,330,300,t=t-Q[n-1],rot=-4)
    elif 4.45<t<6.6:
        k=volta(r(t,4.5,4.8),1.3);c.save();c.translate(1150,250);c.scale(k,k);b=skia.Path();b.addRoundRect(skia.Rect.MakeLTRB(-150,-95,130,75),50,50);r_=skia.Path();r_.addPoly([P2(70,40),P2(190,92),P2(120,-10)],True);b=une(b,r_);c.drawPath(b,tin(ESC,1,20));c.drawPath(b,tin(BRA));[c.drawCircle(-80+i*70,-10-10*max(0,math.sin(t*7-i*.8)),19,tin(ESC)) for i in range(3)];c.restore()
    elif fora>.15:letreiro(c,'FUI!',560,330,260,t=fora-.3,rot=-5)
    t<2.2 and letreiro(c,'O PEIXE TÁ AÍ',560,280,170,BRA,t=t-.9,rot=-3)
def _confere(T,t,g,d):# prancheta com as três perguntas
    c=T.c;palco(T,g,'roxo');k=sai(r(t,0,.35));z=1+.05*suave(r(t,0,d));c.save();zoomc(c,z,W/2,560);c.translate(W/2,mix(1800,560,k));c.rotate(-1.5+.6*math.sin(g));q=skia.Rect.MakeLTRB(-720,-440,720,440);c.drawRoundRect(q.makeOffset(14,28),30,30,macio(ESC,.6,22));c.drawRoundRect(q.makeOutset(22,22),36,36,tin(ESC));c.drawRoundRect(q.makeOutset(14,14),30,30,tin((168,108,62)));c.drawRect(q.makeInset(16,16),tin((252,248,232)));c.drawRoundRect(skia.Rect.MakeLTRB(-150,-486,150,-410),20,20,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-140,-478,140,-418),16,16,tin((190,196,220)));texto(c,'VAMOS CONFERIR',0,-300,140,(74,38,140),'Bangers')
    for i,(s,q0,q1) in enumerate((('QUEM DECIDE A HORA?',1.58,3.50),('QUEM DÁ A ORDEM?',4.72,6.47),('QUEM VAI EMBORA?',7.50,10.42))):
        u,v=t-q0,t-q1;y=-140+i*200
        if u>0:texto(c,s,-650,y+34,104,ESC,'Bangers','e',a=min(1,u*7))
        c.drawLine(-650,y+70,650,y+70,tin((120,100,140),.4,4));v>0 and selo_(c,'O BOTO',480,y,v,cor=VERDE_,rot=-5,tam=110)
    c.restore();[bate(T,t,q+.1,9) for q in(3.50,6.47,10.42)]
def _vira(T,t,g,d):# o crachá vira: a foto agora é a do pescador, e o patrão é o boto
    c=T.c;palco(T,g,'azul');k=sai(r(t,0,.3));v=r(t,1.0,1.42);lado=math.cos(math.pi*v);b=lado<0;c.save();c.translate(W/2,mix(-500,585,k));c.scale(max(.02,abs(lado)),1);c.translate(-W/2,0);f1=retrato('p_b1',1.,.40,.45);f2=fotinha('r_pescador',520,30)
    cracha(c,W/2,0,1,'O PESCADOR' if b else '????',[('CARGO','FUNCIONÁRIO',9),('SALÁRIO','TAINHA',9)] if b else [('CARGO','FUNCIONÁRIO',t-.25)],f2 if b else f1,3*math.exp(-t*2)*math.cos(t*6)-1,1.08,g,patrao=t-1.5 if b else None)
    if b and t>1.95:c.save();c.translate(0,0);selo_(c,'O BOTO',W/2+230,322,t-1.95,rot=-5,tam=150);c.restore()
    c.restore();bate(T,t,2.05,20)
def _60(T,t,g,d):# vivem uns sessenta ali, e só uns vinte e cinco pescam com a gente
    c=T.c;grad(c,(150,206,220),(96,160,186));onda(c,300,g,((70,130,156),(16,50,86)),brilho=False);k=r(t,2.0,3.1)
    for i in range(60):
        x=150+(i%12)*148+(i//12%2)*50;y=400+(i//12)*138+7*math.sin(g*2+i);e=volta(r(t,.1+i*.018,.35+i*.018),1.4)*.86
        if e<=0:continue
        o=(i*37)%60;on=o<25 and k>o/25*.9;ap=k>0 and not on and o>=25;c.drawOval(skia.Rect.MakeLTRB(x-60*e,y-6,x+60*e,y+12),tin(BRA,.4));barb(c,x,y+4,e*(.92 if on else .80),AMAR if on else (110,132,160),.45 if ap else 1.)
    if t<2.0:letreiro(c,'UNS 60 BOTOS',W/2,215,190,BRA,t=t-.4,rot=-2)
    else:letreiro(c,'UNS 25 PESCAM COM A GENTE',W/2,215,150,t=t-2.05,rot=-2)
def _vad(T,t,g,m,d):placa(T.c,'VADIO',430,250,180,t-2.25,rot=-5,sem=5);placa(T.c,'TURISTA',500,560,180,t-3.35,rot=4,sem=6,cor=(130,226,255))
def _nomes(T,t,g,d):# os bons têm nome : três retratos
    c=T.c;palco(T,g,'azul')
    for i,(n,q0,co,ro) in enumerate((('SCOOBY',1.50,(150,214,226),-3),('BATMAN',2.55,(255,214,120),2),('FIGUEIREDO',3.85,(255,170,190),-2))):
        u=t-q0+.25
        if u<=0:continue
        x=370+i*590;k=volta(r(u,0,.25),1.3);c.save();c.translate(x,540+(1-k)*700);c.rotate(ro+1*math.sin(g*2+i));q=skia.Rect.MakeLTRB(-260,-340,260,340);c.drawRect(q.makeOffset(10,22),macio(ESC,.6,16));c.drawRect(q.makeOutset(9,9),tin(ESC));c.drawRect(q,tin((250,248,240)));f=skia.Rect.MakeLTRB(-230,-310,230,190);c.save();c.clipRect(f);c.drawRect(f,G_((0,-310),(0,190),co,tuple(int(v*.7) for v in co)));retrato(('p_b1','p_b2','p_b3')[i],1.04+.05*math.sin(g*.8+i),(.40,.36,.38)[i],(.45,.5,.5)[i])(c,f);c.restore();c.drawRect(f,tin(ESC,1,6));tm=120
        while base.larg(n,tm,'Bangers',0)>470:tm-=4
        texto(c,n,0,302,tm,ESC,'Bangers')
        if i==2 and t>5.6:v=volta(r(t,5.6,5.85),1.4);c.save();c.translate(0,-250);c.scale(v,v);c.rotate(-6);w=base.larg('ERA FÊMEA!',92,'Bangers',0)/2+30;c.drawRoundRect(skia.Rect.MakeLTRB(-w,-70,w,40),14,14,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-w+9,-61,w-9,31),10,10,tin((255,96,140)));texto(c,'ERA FÊMEA!',0,18,92,BRA,'Bangers');c.restore()
        c.restore()
    t>1.3 and texto(c,'Fotos ilustrativas: Luciano Silveira, CC BY-SA 4.0',W/2,1040,30,BRA,'Outfit',a=min(1,(t-1.3)*4))
    t<1.3 and letreiro(c,'OS BONS TÊM NOME',W/2,600,210,t=t-.2,rot=-2)
CAL=(255,226,160)
def _quieto(T,t,g,m,d):motas(T.c,g,24,CAL,a=.45)
def _57(T,t,g,m,d):_quieto(T,t,g,m,d);k=int(57*suave(r(t,.3,1.7)));t>.3 and letreiro(T.c,f'{k} ANOS',W/2,985,220,CAL,t=9,rot=-2)
def _cit69(T,t,g,m,d):citacao(T.c,['QUANDO ELA PULAVA, VOCÊ PODIA','CONTAR QUE O PEIXE ESTAVA','EMBAIXO DA SUA TARRAFA.'],W/2,640,104,t-.45,'Pescador, 69 anos')
def _placac(T,t,g,m,d):# a placa da Caroba, letra por letra na hora da fala
    c=T.c
    for i,(s,q0,tm) in enumerate((('CAROBA',.3,110),('Amigos para sempre.',2.30,74),('Nunca vamos te esquecer.',5.22,74),('Lutaremos pela sobrevivência',7.38,66),('da sua família.',9.0,66))):
        u=t-q0
        if u<=0:continue
        x,y=m(.5,.30+(0,.12,.22,.32,.40)[i]);z=(m(1,.5)[0]-m(0,.5)[0])/W;n='Bangers' if i==0 else 'Outfit';a=min(1,u*2.2);texto(c,s,x+2*z,y+3*z,tm*z*.62,(30,16,10),n,a=a);texto(c,s,x,y,tm*z*.62,(255,226,160),n,a=a)
    motas(c,g,20,CAL,a=.4)
def _vaziof(T,t,g,m,d):# o boto novo dá o sinal; não tem peixe nenhum ali (foto real)
    c=T.c;x,y=m(.785,.415)
    for j in range(3):w=((t*.8+j/3)%1);R=60+620*w;q=skia.Rect.MakeLTRB(x-R,y-R,x+R,y+R);c.drawArc(q,-22,64,False,tin(ESC,.45*(1-w),20));c.drawArc(q,-22,64,False,tin((150,250,255),.95*(1-w),12))
    t>.45 and letreiro(c,'NENHUM PEIXE',W/2,975,190,BRA,t=t-.55,rot=-2)
def _anel(T,t,g,d):# a rede redonda na água vira a borda da lâmpada do personagem
    c=T.c;k=suave(r(t,.5,1.9));c.drawPaint(tin((255,206,20)));_co=((mix(120,250,k),mix(140,206,k),mix(86,60,k)),(mix(76,236,k),mix(104,150,k),mix(70,30,k)));c.drawPaint(G_((0,0),(0,H),*[tuple(int(v) for v in q) for q in _co]))
    for i in range(3):u=(t*.45+i/3)%1;c.drawCircle(W/2,540,300+500*u,tin(BRA,.4*(1-u)*(1-k),8))
    if k<1:rede(c,W/2,540,1.,1-k)
    R=300*mix(1,.62,k);y=mix(540,430,k)
    if k>0:
        halo(c,W/2,y,520*k,(255,250,200),.9*k);b=skia.Path();b.addCircle(W/2,y,R);n=skia.Path();n.addPoly([P2(W/2-90,y+R*.80),P2(W/2+90,y+R*.80),P2(W/2+80,y+R*1.36),P2(W/2-80,y+R*1.36)],True);q=une(b,n);c.drawPath(q,tin(ESC,k,34));c.drawPath(q,tin((255,226,70),k));c.drawCircle(W/2-R*.35,y-R*.35,R*.2,tin(BRA,.8*k));k>.5 and [(c.drawRoundRect(skia.Rect.MakeLTRB(W/2-100,y+R*1.32+j*36,W/2+100,y+R*1.32+j*36+30),12,12,tin(ESC,r(k,.5,1))),c.drawRoundRect(skia.Rect.MakeLTRB(W/2-90,y+R*1.32+j*36+6,W/2+90,y+R*1.32+j*36+25),8,8,tin((190,194,216),r(k,.5,1)))) for j in range(3)];z=skia.Path();z.moveTo(W/2-60,y+30);[z.lineTo(W/2-60+j*30,y+(-30 if j%2 else 30)) for j in range(1,5)];c.drawPath(z,tin((200,110,10),k,13))
_T=[(649.33,pal('titulo1',_tit,None,.3)),(650.95,_f('mapa1',_map)),(652.95,vid('manha','bave',.05,(1.02,1.10,.5,.5))),(654.75,vid('cintura','bhom',.1,(1.02,1.14,.55,.5))),(657.20,vid('lado','baer6',.1,(1.02,1.12,.4,.5),L('UM DO LADO DO OUTRO',1240,520,150,.25))),(658.62,vid('tarrafa','bprep',.1,(1.02,1.12,.5,.5),None)),(660.0,vid('ninguem','blin2',.1,(1.04,1.12,.5,.6),L('E NINGUÉM JOGA',1230,620,175,.15))),
(661.60,pal('cadeira',_chefe,None)),(664.55,fto('boto1','p_revela',(.42,.55,1.0,1.17,.40,.54),L('É UM BOTO!',1290,985,230,.20))),(666.02,vid('selvagem','bpulo',.15,(1.02,1.10,.5,.5),B('SELVAGEM E LIVRE',.15,190))),(668.45,vid('naopr','bbot',.4,(1.02,1.14,.5,.55),_naoprende)),
(670.95,fto('turva','p_turva',(.42,.45,1.0,1.10,.40,.44),L('NÃO SE VÊ NADA',W/2,985,180,1.9))),(675.10,vid('sonar','bsonar',.0,(1.02,1.06,.5,.5),_sonar,.5)),(678.25,fto('cardume','p_corre',(.45,.5,1.12,1.40,.58,.52),None)),(679.95 if 0 else 679.70,pal('cerca',_cerca,None)),
(683.95,vid('gesto','bsalto',.1,(1.02,1.12,.5,.5),B('UM GESTO',.25,190))),(685.95,vid('salto','bpulo',.1,(1.10,1.22,.5,.5),B('UM SALTO DIFERENTE',.15,170))),(687.52,fto('cabeca','p_cabeca',(.42,.45,1.02,1.25,.38,.46),L('CABEÇADA NA ÁGUA',1130,985,165,.15))),(689.45,des('olho','b_olho',(.5,.45,1.05,1.35,.52,.42),None)),(691.60,vid('agora','baerea',.25,(1.02,1.12,.5,.5),B('AGORA!',.10,240,y=275),1.0)),
(693.38,pal('antes',_antes,None)),(697.20,pal('4x',_4x,None)),(701.15,vid('ganha','bsplash',.02,(1.02,1.10,.5,.5),None,.63)),(703.55,fto('ganha2','p_come',(.52,.45,1.10,1.75,.56,.42),B('OS QUE SE PERDEM',.35,170))),
(706.25,func('relacao',[(0,P_(**COMUM)),(.1,dict(MOSTRA,boca=.3))],[(.1,'y',-240)],x=560,e=1.08,esq='azul',linhas=[('OLHA SÓ',1360,600,260,.20)],sem=141,dur=1.8)),(708.05,pal('123',_123,None)),(717.20,pal('confere',_confere,None)),(728.75,pal('vira',_vira,None)),
(732.02,vid('ontem','baer1',.2,(1.02,1.10,.5,.5),None)),(733.45,fto('1847','p_laguna',(.45,.42,1.02,1.16,.58,.45),FO('1847',330,300,.82,.55,sub='REGISTRO DE',cor=(150,96,50)))),(736.45,des('pai','b_pai',(.5,.45,1.05,1.15,.5,.38),B('APRENDE COM O PAI',.45,170))),(738.55,fto('mae','p_mae',(.48,.5,1.02,1.30,.52,.46),B('APRENDE COM A MÃE',.55,170))),
(741.75,vid('nemtodo','bbot',2.2,(1.10,1.20,.5,.55),B('NEM TODO BOTO QUER',.20,165,y=250))),(743.45,pal('60',_60,None)),(747.35,fto('turista','p_turista',(.5,.42,1.0,1.30,.55,.45),_vad)),(752.50,pal('nomes',_nomes,None)),
(759.55,fto('caroba','p_caroba',(.52,.42,1.22,1.04,.5,.40),junta(_quieto,L('CAROBA',W/2,985,220,.55,CAL)))),(761.45,fto('57','p_caroba',(.50,.36,1.40,1.62,.52,.36),_57)),(763.85,vid('antiga','bbelo',.05,(1.02,1.10,.5,.5),_quieto,.8)),
(765.95,vid('velho69','brosto',.1,(1.02,1.10,.5,.5),None)),(768.10,des('menino','b_menino',(.85,.285,2.34,2.50,.85,.275),_quieto)),(770.95,vid('cit69','bdin',.3,(1.02,1.12,.5,.5),_cit69)),(775.0 if 0 else 775.10,vid('fio','banda',5.6,(1.02,1.08,.5,.5),_quieto)),
(776.20,fto('rio','p_rio',(.5,.45,1.02,1.28,.60,.50),junta(_quieto,FO('2022',330,330,1.1,.35,rot=-3,cor=(90,80,130))))),(781.60,des('cemit','b_cemiterio',(.5,.5,1.24,1.04,.5,.5),_quieto)),(786.10,des('cruz','b_cemiterio',(.35,.6,1.6,1.5,.65,.6),_quieto)),(789.25,des('placa1','b_placa',(.5,.5,1.05,1.22,.5,.48),_placac)),
(801.55,vid('luta','baer5',.2,(1.02,1.10,.5,.5),None)),(803.10,des('menos','b_velho',(.5,.5,1.04,1.20,.45,.5),None)),(807.10,des('cient','b_cient',(.5,.38,1.30,1.38,.5,.37),None)),(809.0,vid('acabar','bfin5',.05,(1.02,1.10,.5,.5),B('ISSO PODE ACABAR',.45,180),.6)),
(811.10,func('cabeca1',[(0,P_(**COMUM)),(.15,dict(PENSA))],[(.15,'y',-160)],x=W/2,e=1.12,esq='azul',sem=142,dur=3.3,linhas=[])),(814.45,fto('novo','p_novo',(.62,.74,1.28,1.50,.64,.73),_quieto)),(816.45,fto('novo2','p_novo',(.66,.73,2.1,2.45,.66,.74),junta(_quieto,L('SEM EXPERIÊNCIA',W/2,985,165,.75)))),(818.55,vid('errado','bperto',.4,(1.04,1.14,.5,.55),L('SINAL NA HORA ERRADA',W/2,265,160,.55))),(820.45,fto('vaziof','p_vazio',(.5,.55,1.04,1.16,.56,.58),_vaziof)),(822.45,des('sabe','b_sabe',(.5,.42,1.05,1.25,.5,.40),_quieto)),
(824.95,vid('joga','baer7',.75,(1.02,1.10,.5,.5),_quieto)),(827.15,fto('feliz','p_feliz',(.46,.46,1.02,1.12,.44,.44),_quieto)),(829.95,pal('anel1',_anel,None,.3)),(832.09,None)]
CENAS=fecha(_T)
