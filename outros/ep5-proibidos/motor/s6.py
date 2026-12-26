"""Caso 6: Surtsey (tempos da narração em voz.wav; t = tempo dentro da cena)."""
from pec5 import *
def c_titulo(T,t,g):palco(T,g,'azul');titulo(T,t,6,'A RECÉM-NASCIDA')
def c_mapa(T,t,g):# surtsey, na islândia
    mapa(T,t,(-34,20),(-19.5,63.6),420,1500,{'Iceland':1},rotulo='SURTSEY',lx=470,ly=850,tam=150,ini=.0,dur=1.0,tl=.62,sub='sul da Islândia') if 0 else None
    on=mapa(T,t,(-34,20),(-19.5,64.2),420,1750,{'Iceland':1},ini=.0,dur=1.05);x,y,z=on(-20.6,63.3);c=T.c
    if t>.75:
        u=t-.75;p=.5+.5*math.sin(u*9);c.drawCircle(x,y,34+26*p,tin(AMAR,.6*(1-p),8));c.drawCircle(x,y,20,tin(ESC));c.drawCircle(x,y,13,tin((255,84,50)));placa(c,'SURTSEY',430,860,150,u-.05,rot=-3,sem=5,alvo=(x-18,y+14));letreiro(c,'ISLÂNDIA',1450,300,150,BRA,t=t-1.0,rot=2)
_F={}
def _foto_no(c,q,arq='/tmp/claude-0/outros/ep5-proibidos/fotos/surtsey63.jpg',cx=.55,cy=.45,z=1.):
    if arq not in _F:im=cv2.imread(arq)[:,:,::-1];_F[arq]=skia.Image.fromarray(np.ascontiguousarray(np.dstack([im,np.full(im.shape[:2],255,np.uint8)])))
    s=_F[arq];e=max(q.width()/s.width(),q.height()/s.height())*z;c.save();c.clipRect(q,True);c.translate(q.centerX()-cx*s.width()*e,q.centerY()-cy*s.height()*e);c.scale(e,e);c.drawImage(s,0,0,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear));c.restore();c.drawRect(q,tin(ESC,1,7))
def c_rg(T,t,g):# ela é mais nova que muita avó : a carteirinha da ilha
    palco(T,g,'azul');c=T.c;k=elast(t,2.2,6);z=1+.04*r(t,.5,3.1);c.save();c.translate(W/2,mix(1300,520,min(k,1.06)));c.rotate(-3+1.0*math.sin(g*1.3));c.scale(1.12*z,1.12*z);q=skia.Rect.MakeLTRB(-620,-360,620,360);p=tin(ESC,.6);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,24));c.drawRoundRect(q.makeOffset(12,26),40,40,p);c.drawRoundRect(q.makeOutset(11,11),44,44,tin(ESC));c.drawRoundRect(q,36,36,tin((236,246,232)));c.save();c.clipRRect(skia.RRect.MakeRectXY(q,36,36),True)
    for i in range(-14,30):# linhas finas de documento
        l=skia.Path();l.moveTo(-640,i*34);l.cubicTo(-300,i*34-60,200,i*34+70,660,i*34-20);c.drawPath(l,tin((90,170,130),.20,3))
    c.drawRect(skia.Rect.MakeLTRB(-620,-360,620,-236),tin((30,112,90)));c.restore();texto(c,'CARTEIRA DE IDENTIDADE',0,-272,88,BRA,'Bangers');_foto_no(c,skia.Rect.MakeLTRB(-570,-196,-170,250),cx=.52,cy=.48);texto(c,'Foto: NOAA, 1963',-370,304,40,(24,60,50),'Outfit')
    for i,(a,b) in enumerate((('NOME','SURTSEY'),('NASCIMENTO','14/11/1963'),('MÃE','DONA VULCÃO'),('PAI','O MAR'))):
        y=-150+i*104;u=t-.10-i*.07
        if u>0:texto(c,a,-120,y,40,(24,84,66),'Outfit','e',a=min(1,u*8));texto(c,b,-120,y+58,68,ESC,'Bangers','e',a=min(1,u*8))
    c.restore();selo_(c,'63 ANOS',1420,850,t-1.12,rot=-9,tam=190);vinheta(T.a,.35);corte(T,t,0,60,.1)
def c_1963(T,t,g):# novembro de 1963
    filme(T,'porto',t,1.75,2.35,1.,1.04,1.12,.45,.5);folhinha(T.c,'1963',400,800,1.25,t-.28,sub='NOV',rot=-5)
def c_cozinheiro(T,t,g):# o cozinheiro de um barco de pesca olha pro mar e vê
    m=img4(T,'cozinheiro',t,.45,.55,1.04,1.30,2.5,cx1=.62,cy1=.42,dx=.25,rot=.6*math.sin(g*1.1))
def c_fumaca(T,t,g):filme(T,'coluna',t,2.5,1.2,1.,1.06,1.2,.6,.55);letreiro(T.c,'FUMAÇA PRETA',W/2-260,940,180,BRA,t=t-.12,rot=-2)
def c_navio(T,t,g):# o capitão acha que é um navio pegando fogo
    m=img4(T,'navio',t,.5,.5,1.06,1.20,2.3,rot=.8*math.sin(g*1.2));placa(T.c,'O CAPITÃO ACHOU QUE ERA ISTO',620,960,84,t-.45,rot=-1.5,sem=4)
def c_socorro(T,t,g):# e vai socorrer
    filme(T,'negra',t,2.75,1.,1.,1.06,1.22,.5,.45);letreiro(T.c,'SOCORRO!',W/2,960,210,t=t-.22,rot=-3)
def c_perto(T,t,g):# quando eles chegam perto... não tem navio
    filme(T,'espia',t,.1,2.75,1.,1.04,1.24,.45,.45);letreiro(T.c,'CADÊ O NAVIO?',W/2,960,210,t=t-1.62,rot=-2)
def c_corte(T,t,g):# 51.0 -> 52.4 : é o fundo do mar...  corte do mar visto de lado
    c=T.c;ym=330;p=skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,ym)],[skia.Color(40,60,96),skia.Color(170,190,206)]));c.drawRect(skia.Rect.MakeLTRB(0,0,W,ym+20),p);z=1+.10*r(t,0,1.4);c.save();c.translate(W/2,ym);c.scale(z,z);c.translate(-W/2,-ym)
    c.drawRect(skia.Rect.MakeLTRB(-60,ym,W+60,H+60),skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,ym),P2(0,H)],[skia.Color(26,120,160),skia.Color(6,34,80)])));k=entra(r(t,.18,.80));top=mix(540,ym-10,k)
    for i in range(7):l=skia.Path();x=120+i*300+30*math.sin(g+i);l.addPoly([P2(x,ym),P2(x+90,ym),P2(x-60,900),P2(x-260,900)],True);c.drawPath(l,tin(BRA,.05))
    b=skia.Path();b.moveTo(-60,900);b.cubicTo(340,880,560,880,720,820);b.quadTo(850,730,888,560+20*k);b.lineTo(1032,560+20*k);b.quadTo(1070,730,1200,820);b.cubicTo(1360,880,1580,880,W+60,900);b.lineTo(W+60,H+60);b.lineTo(-60,H+60);b.close();c.drawPath(b,tin(ESC,1,20));c.drawPath(b,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,560),P2(0,H)],[skia.Color(96,72,84),skia.Color(40,28,44)])))
    for i in range(16):x=60+i*124;a=skia.Path();a.moveTo(x,952+(i%3)*30);a.quadTo(x+40,940+(i%3)*30,x+84,956+(i%3)*30);c.drawPath(a,tin((150,116,120),.35,8))
    m=skia.Path();m.moveTo(900,H+60);m.cubicTo(930,900,930,760,926,560);m.lineTo(994,560);m.cubicTo(990,760,990,900,1020,H+60);m.close();q=tin((255,110,30),.8);q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,26));c.drawPath(m,q);c.drawPath(m,tin((255,120,30)));c.drawPath(m,tin((255,226,120),.8,12))
    rg=np.random.default_rng(3)
    for i in range(54):
        f=((t*1.5+i/54*1.0)%1);yy=mix(570,top,f) ;rr=rg.uniform(26,66)*(.42+1.23*f*(.25+.75*k));x=960+rg.uniform(-1,1)*(26+150*f*k);cc=(34,28,40) if i%3 else (230,226,238);c.drawCircle(x,yy,rr+6,tin(ESC));c.drawCircle(x,yy,rr,tin(cc))
    if k>=.98:
        u=t-.80;rg=np.random.default_rng(8)
        for i in range(34):a=math.radians(rg.uniform(-158,-22));v=rg.uniform(500,1500);x=960+math.cos(a)*v*u*.8;y=ym+math.sin(a)*v*u+900*u*u;rr=rg.uniform(20,72);c.drawCircle(x,y,rr+7,tin(ESC));c.drawCircle(x,y,rr,tin((46,38,52) if i%4 else (236,232,244)))
    w=skia.Path();w.moveTo(-60,ym)
    for x in range(-60,W+100,40):w.lineTo(x,ym+9*math.sin(x*.016+g*4)-70*math.exp(-((x-960)/190)**2)*r(t,.5,.8))
    c.drawPath(w,tin(ESC,1,16));c.drawPath(w,tin((210,244,255),1,8));c.restore();letreiro(c,'FUNDO DO MAR',480,720,150,BRA,t=t-.16,rot=-3);vinheta(T.a,.4);corte(T,t,0,60,.1)
    s=max(0,1-(t-.8)/.5) if t>.8 else 0;treme5(T,int(15*s*math.sin(t*80)),int(12*s*math.cos(t*93)))
def c_explode(T,t,g):# ...explodindo
    filme(T,'jato3',t,4.1,1.,1.,1.08,1.2,.5,.5) if t<.62 else filme(T,'jato2',t-.62,.9,1.,1.,1.06,1.16,.5,.5);s=.55+.45*math.exp(-t*3);treme5(T,int(9*s*math.sin(t*61)),int(8*s*math.cos(t*73)))
def c_dias(T,t,g):# em poucos dias tinha uma ilha ali
    m=filme(T,'aviao',t,6.6,2.1,1.,1.02,1.18,.6,.6);placa(T.c,'POUCOS DIAS DEPOIS',480,940,110,t-.20,rot=-2,sem=6)
def c_tres(T,t,g):m=img4(T,'reporteres',t,.5,.55,1.04,1.14,2.2);placa(T.c,'3 JORNALISTAS FRANCESES',620,950,96,t-.35,rot=-1.5,sem=2)
def c_franca(T,t,g):# declararam que ela era da frança
    m=img4(T,'reporteres',t+2.2,.46,.55,1.04,1.14,3.3,cx1=.42,cy1=.60);c=T.c;x,y=m(.17,.86) if callable(m) else (560,960);k=entra(r(t,.72,.90));u=t-.90
    if t>.62:
        yy=mix(y-900,y,k);z=skia.Path();z.addOval(skia.Rect.MakeLTRB(x-70,y-14,x+70,y+16));k>=1 and c.drawPath(z,tin(ESC,.55));bandeira(c,x,yy,1.5,g,rot=4+(12*math.exp(-u*5)*math.sin(u*30) if u>0 else 0),mole=1+.8*math.exp(-max(0,u)*3))
        if 0<u<.7:poeira(c,x,y,u,14,260,(120,110,120),sem=3)
    letreiro(c,'É DA FRANÇA!',1120,960,180,BRA,t=t-1.98,rot=-3)
def c_quinze(T,t,g):# quinze minutos depois
    filme(T,'fundo2',t,.05,1.2,.8,1.04,1.1,.5,.5,brilho=.72);c=T.c;k=elast(t-.05,2.4,7);c.save();c.translate(W/2,440);c.scale(k*1.25,k*1.25);R=210;c.drawCircle(8,14,R+22,tin(ESC,.5));c.drawCircle(0,0,R+20,tin(ESC));c.drawCircle(0,0,R,tin((252,248,236)))
    a=skia.Path();a.moveTo(0,0);a.arcTo(skia.Rect.MakeLTRB(-R+16,-R+16,R-16,R-16),-90,max(.1,90*suave(r(t,.12,.8))),False);a.close();c.drawPath(a,tin(VERM,.85))
    for i in range(12):b=math.radians(i*30);c.drawLine(math.cos(b)*(R-34),math.sin(b)*(R-34),math.cos(b)*(R-10),math.sin(b)*(R-10),tin(ESC,1,14 if i%3==0 else 7))
    b=math.radians(-90+90*suave(r(t,.12,.8)));c.drawLine(0,0,math.cos(b)*(R-46),math.sin(b)*(R-46),tin(ESC,1,18));c.drawCircle(0,0,20,tin(ESC));c.restore();letreiro(c,'15 MINUTOS DEPOIS',W/2,960,170,t=t-.18,rot=-2);vinheta(T.a,.4)
def c_foge(T,t,g):# o vulcão expulsou os três
    s=.4+.6*math.exp(-t*2);m=img4(T,'foge',t,.56,.5,1.10,1.22,2.1,cx1=.42,cy1=.52,dx=-.3);treme5(T,int(8*s*math.sin(t*57)),int(8*s*math.cos(t*71)));letreiro(T.c,'EXPULSOS!',385,235,155,(255,84,60),(170,14,30),t=t-.38,rot=-3)
def c_cient(T,t,g):# os cientistas perceberam uma coisa rara
    filme(T,'praia',t,1.75,2.2,1.1,1.05,1.18,.5,.6)
def c_zerado(T,t,g):# um pedaço do planeta zerado
    filme(T,'sozinho',t,.1,1.6,1.05,1.04,1.16,.45,.6);letreiro(T.c,'PLANETA ZERADO',W/2,960,190,t=t-.55,rot=-2)
def _folhinha_v(c,e,cor=(110,220,110)):
    p=skia.Path();p.moveTo(0,96);p.cubicTo(0,40,-4,10,0,-20);c.drawPath(p,tin(ESC,1,34));c.drawPath(p,tin(tuple(int(v*.7) for v in cor),1,16))
    for s in(-1,1):f=skia.Path();f.moveTo(0,10);f.cubicTo(s*20,-60,s*96,-84,s*122,-66);f.cubicTo(s*112,-6,s*58,26,0,10);f.close();c.drawPath(f,tin(ESC,1,18));c.drawPath(f,tin(cor));n=skia.Path();n.moveTo(0,8);n.quadTo(s*50,-28,s*96,-50);c.drawPath(n,tin(tuple(int(v*.55) for v in cor),1,6))
def _passaro(c):
    p=skia.Path();p.moveTo(-120,20);p.cubicTo(-90,-60,-10,-70,40,-34);p.cubicTo(60,-80,120,-74,120,-26);p.lineTo(158,-12);p.lineTo(118,4);p.cubicTo(100,70,0,92,-66,54);p.lineTo(-136,62);p.close();c.drawPath(p,tin(ESC,1,20));c.drawPath(p,tin((244,246,252)));a=skia.Path();a.moveTo(-60,-10);a.cubicTo(-20,-40,40,-20,50,14);a.cubicTo(10,40,-40,34,-60,-10);a.close();c.drawPath(a,tin((150,160,184)));c.drawPath(a,tin(ESC,1,7));b=skia.Path();b.addPoly([P2(120,-26),P2(160,-12),P2(118,4)],True);c.drawPath(b,tin((255,170,40)));c.drawCircle(90,-34,9,tin(ESC))
    for x in(-10,24):c.drawLine(x,70,x,104,tin(ESC,1,10))
def c_sem(T,t,g):# sem uma planta, sem um bicho
    filme(T,'areia',t,.2,2.1,1.,1.05,1.12,.5,.5,brilho=.70);c=T.c
    for i,(x,q,qx,d,nm) in enumerate(((560,.02,.62,_folhinha_v,'0 PLANTAS'),(1360,.98,1.42,lambda c,e:_passaro(c),'0 BICHOS'))):
        u=t-q
        if u<=0:continue
        k=elast(u,2.6,7);c.save();c.translate(x,430);c.scale(k*2.1,k*2.1);c.drawCircle(4,8,150,tin(ESC,.5));c.drawCircle(0,0,146,tin(ESC));c.drawCircle(0,0,132,tin((58,44,96)));c.scale(.80,.80);d(c,1);c.restore();v=t-qx
        for j,(a,b,cc,dd) in enumerate(((-1,-1,1,1),(1,-1,-1,1))):
            f=sai(r(v,j*.08,j*.08+.10))
            if f>0:
                for w,co in((62,ESC),(38,(255,54,60))):p=tin(co,1,w);p.setStrokeCap(skia.Paint.kRound_Cap);R=205;c.drawLine(x+a*R,430+b*R,x+a*R+(cc-a)*R*f,430+b*R+(dd-b)*R*f,p)
        letreiro(c,nm,x,950,165,BRA,t=u-.10,rot=-2)
def c_broto(T,t,g):# dava pra assistir à vida chegando do nada
    m=img4(T,'broto',t,.5,.52,1.04,1.42,3.1,cx1=.5,cy1=.56);motas(T.c,g,34,(255,246,200),a=.6);letreiro(T.c,'A VIDA CHEGANDO DO NADA',W/2,980,140,BRA,t=t-.95,rot=-1)
def c_tranca(T,t,g):# então, trancaram a ilha
    filme(T,'aerea',t,.4,1.7,1.,1.04,1.12,.5,.5,brilho=mix(1,.72,r(t,.4,.8)));tranca(T.c,t-.42,g);s=max(0,1-(t-.84)/.25) if t>.84 else 0;treme5(T,int(17*s*math.sin(t*80)),0)
def c_escova(T,t,g):# só entra pesquisador de roupa limpa, pra não levar nenhuma semente
    m=img4(T,'escova',t,.5,.42,1.05,1.40,4.0,cx1=.5,cy1=.70);c=T.c;placa(c,'BOTA ESCOVADA',430,150,108,t-.75,rot=-3,sem=3)
    if t>2.55:letreiro(c,'NEM UMA SEMENTE',W/2,975,170,t=t-2.55,rot=-2)
def c_lindo(T,t,g):# funcionou lindamente
    def flores(c):
        for i in range(9):
            u=t-.30-i*.05
            if u<=0:continue
            a=math.radians(-90+(i-4)*21);k=elast(u,2.4,6);x,y=W/2+math.cos(a)*620*k,640+math.sin(a)*470*k;halo(c,x,y,60*k,AMAR,.5);estouro(c,x,y,34*k,AMAR,8,i,g*30+i*20,lb=8)
    fala(T,t,g,'verm' if 0 else 'azul','c_lindo',[(0,dict(NEUTRO,y=600)),(.14,dict(NEUTRO,te='joia',td='joia',mex=-190,mey=-40,mer=-20,mdx=190,mdy=-40,mdr=20,y=0,abe=.75,abd=.75,se=-10,sd=-10,luz=.7,lampy=-12,enrola=.4,crot=0)),(1.0,dict(NEUTRO,te='joia',td='joia',mex=-200,mey=-90,mer=-20,mdx=200,mdy=-90,mdr=20,abe=.7,abd=.7,se=-12,sd=-12,luz=1,lampy=-20,enrola=.7,crot=-6))],[(.6,'y',-260)],W/2,1062,.90,linhas=[('LINDAMENTE',W/2,175,165,AMAR,.55,-2)],sem=11,dur=1.6,atras=flores)
def c_1969(T,t,g):# até 1969...
    filme(T,'bote2',t,.1,2.4,1.,1.04,1.16,.5,.5,brilho=.92);v=lim(t*5.2/1.0/5.2);n=[1963,1964,1965,1966,1967,1968,1969];f=r(t,.05,.78)*6;i=min(5,int(f));u=f-i;c=T.c
    folhinha(c,(str(n[i]),str(n[i+1])) if t<.80 else '1969',W/2,560,1.95,t+.3,sub='ANO',vira=lim(u*1.1) if t<.80 else 1,rot=-3);t>1.15 and vinheta(T.a,.25+.6*r(t,1.15,2.1))
def c_pensa(T,t,g):# quando acharam uma planta que ninguém conseguia explicar : os pesquisadores sentados
    filme(T,'sozinho',t,4.05,2.6,.78,1.03,1.14,.42,.12,cor=.08);c=T.c
    for i,(x,y,e,ro) in enumerate(((1330,420,220,-10),(1540,560,300,8),(1770,420,210,14))):letreiro(c,'?',x,y+18*math.sin(g*2+i),e,t=t-1.25-i*.20,rot=ro)
def c_especialista(T,t,g):# chamaram especialista. ele olhou, olhou
    if t<1.50:m=img4(T,'especialista',t,.5,.5,1.03,1.14,1.6);placa(T.c,'O ESPECIALISTA',430,945,120,t-.30,rot=-2,sem=5)
    elif t<2.18:m=img4(T,'especialista',t,.487,.46,1.75,1.85,2.2,corta=False)
    else:m=img4(T,'especialista',t,.485,.47,2.75,3.0,3.4,corta=False)
    u=t-1.50 if t<2.18 else t-2.18;t>1.5 and corte(T,u,0,40,.07)
def c_tomate(T,t,g):# era um pé de tomate
    m=img4(T,'tomateiro',t,.5,.45,1.30,1.08,1.9,cx1=.5,cy1=.5,corta=False);c=T.c;letreiro(c,'UM PÉ DE TOMATE!',W/2,960,205,(255,96,70),(190,20,20),t=t-.42,rot=-2,passo=.02);pisca_(T,t,.8,.14)
def _cena_coco(T,t,g,rx,dy=0.):
    """close do pé do tomateiro: chão de cinza preta, o cocô e o caule saindo dele"""
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(150,166,186),skia.Color(74,78,98)])));c.save();c.translate(0,dy)
    for (y,co,am,f) in((560,(86,84,104),40,.004),(640,(58,54,72),30,.006)):
        p=skia.Path();p.moveTo(-40,H+900)
        for x in range(-40,W+80,40):p.lineTo(x,y+am*math.sin(x*f+y)+12*math.sin(x*.031+y))
        p.lineTo(W+40,H+900);p.close();c.drawPath(p,tin(ESC,1,12));c.drawPath(p,tin(co))
    c.drawRect(skia.Rect.MakeLTRB(-40,770,W+40,H+900),skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,770),P2(0,H)],[skia.Color(48,42,56),skia.Color(18,14,24)])));c.drawLine(-40,770,W+40,770,tin(ESC,1,14));rg=np.random.default_rng(6)
    for i in range(120):
        x,y=rg.uniform(-20,W+20),770+rg.uniform(10,330);e=(6+26*rg.random())*(.4+(y-770)/330);b=skia.Path();n=7;P_=[P2(x+math.cos(a*2*math.pi/n)*e*rg.uniform(.75,1.2),y+math.sin(a*2*math.pi/n)*e*.62*rg.uniform(.75,1.2)) for a in range(n)];b.addPoly(P_,True);v=int(rg.uniform(40,92));c.drawPath(b,tin(ESC,1,6));c.drawPath(b,tin((v,int(v*.9),int(v*1.1))))
    st=skia.Path();st.moveTo(962,560);st.cubicTo(950,380,978,180,960,-700);c.drawPath(st,tin(ESC,1,50));c.drawPath(st,tin((66,132,48),1,32));c.drawPath(st,tin((136,204,92),1,9))
    for y,s,e in((250,1,1.),(120,-1,1.15),(-70,1,1.3),(-220,-1,1.3)):
        c.save();c.translate(962,y);c.scale(s*e,e);c.rotate(-12+3*math.sin(g*2+y));h=skia.Path();h.moveTo(0,0);h.quadTo(120,-50,330,-34);c.drawPath(h,tin(ESC,1,26));c.drawPath(h,tin((84,156,60),1,13))
        for a,b_,ro,k in((90,-36,-62,.75),(120,-32,58,.8),(200,-48,-56,.9),(226,-40,60,.9),(330,-34,4,1.15)):c.save();c.translate(a,b_);c.rotate(ro);c.scale(k,k);f=skia.Path();f.moveTo(-6,0);[f.lineTo(px,py) for px,py in((24,-34),(40,-22),(66,-42),(80,-22),(112,-24),(140,2),(110,20),(82,18),(68,38),(42,22),(22,30))];f.close();c.drawPath(f,tin(ESC,1,14));c.drawPath(f,tin((96,180,66)));n_=skia.Path();n_.moveTo(0,0);n_.lineTo(116,0);c.drawPath(n_,tin((50,110,36),1,6));c.restore()
        c.restore()
    coco(c,960,840,1.02,g,rx)
    f=skia.Path();f.moveTo(944,500);f.quadTo(962,470,980,500);f.lineTo(984,524);f.lineTo(940,524);f.close();
    if rx<.5:
        for i in range(2):mosca(c,740+i*450,440+i*90,1.9,g,i*2.3)
    c.restore()
def c_coco(T,t,g):# 90.9 -> 94.8 : e o tomateiro tinha nascido em cima de um cocô... (silêncio)
    q=1.18;k=suave(r(t,q,q+.50));rx=r(t,2.55,2.95)
    if t<q+.20:
        m=img4(T,'tomateiro',t,.5,mix(.45,.62,suave(r(t,.1,q))),1.10,1.32,1.7,corta=False)
        if t>q:e=entra(r(t,q,q+.20));B=T.a[...,:3].copy();_cena_coco(T,t,g,0,mix(1000,700,e));A=T.a[...,:3];d=int(H*e);o=np.vstack([B[d:],np.asarray(A[:d])]);A[:]=o;borrao(T.a,60*e,90)
    else:
        _cena_coco(T,t,g,rx,mix(700,0,volta(r(t,q+.20,q+.56),1.1)));t<q+.42 and borrao(T.a,60*(1-r(t,q+.2,q+.42)),90)
    c=T.c
    if rx>0:
        if t<2.75:flash(T.a,.5*(1-(t-2.55)/.2),AMAR)
        placa(c,'SEMENTES DE TOMATE',440,300,96,t-2.80,rot=-3,sem=6,alvo=(905,800));letreiro(c,'MODO RAIO-X',1590,1010,86,CIANO,t=t-2.60,rot=0)
    vinheta(T.a,.45)
def c_alguem(T,t,g):# alguém não segurou : o personagem espia de trás da pedra
    m=img4(T,'rocha',t,.5,.5,1.04,1.16,1.8,dz=0);c=T.c;TEMP_=T.a[...,:3].copy();k=volta(r(t,.10,.36),1.4)
    P=ator('c_alguem',1.8,[(0,dict(NEUTRO,ox=.9,vira=.4,te='punho',td='punho',abe=1.1,abd=1.1,se=-14,sd=-14,boca=0)),(.62,dict(NEUTRO,ox=-.9,vira=-.4,te='punho',td='punho',abe=1.1,abd=1.1,se=-14,sd=-14,boca=0)),(1.05,dict(NEUTRO,ox=.1,oy=0,vira=0,te='punho',td='punho',abe=1.3,abd=1.3,se=-22,sd=-22,boca=.25,luz=0)),(1.36,dict(NEUTRO,ox=.8,oy=-.6,vira=.3,te='punho',td='punho',abe=.8,abd=.8,se=-6,sd=-6,boca=.12))],[],semente=4,pisca=False);x,y=m(*ROCHA['topo']);S=.80;c.save();c.clipRect(skia.Rect.MakeLTRB(0,0,W,m(.5,.80)[1]));desenha(c,P(t),x,y+S*640-S*330*k,S,sombra=False);c.restore()
    # a pedra volta por cima: recorte pelo contorno medido na própria ilustração
    q=skia.Path();q.addPoly([P2(*m(*p)) for p in ROCHA['pedra']],True);c.save();c.clipPath(q,True);im=skia.Image.fromarray(np.dstack([TEMP_,np.full((H,W),255,np.uint8)]));c.drawImage(im,0,0);c.restore()
    if t>1.0:
        for i,(dx,dy) in enumerate(((330,-250),(430,-330))):u=t-1.05-i*.16;_nota(c,x+dx+20*math.sin(g*4+i),y+dy-60*u,1.3,8*math.sin(g*5+i),u)
    letreiro(c,'ALGUÉM NÃO SEGUROU',W/2,985,150,t=t-.25,rot=-1.5)
def _nota(c,x,y,e,ro,u):
    if u<=0:return
    k=elast(u,2.6,7)*e;c.save();c.translate(x,y);c.rotate(ro);c.scale(k,k)
    for w,co in((20,ESC),(0,BRA)):
        p=skia.Path();p.addOval(skia.Rect.MakeXYWH(-34,-14,44,30));p.addRect(skia.Rect.MakeXYWH(2,-86,9,88));f=skia.Path();f.moveTo(2,-90);f.cubicTo(20,-62,52,-58,44,-22);f.cubicTo(40,-46,20,-48,8,-54);f.close();p=skia.Op(p,f,skia.PathOp.kUnion_PathOp);w and c.drawPath(p,tin(co,1,w));w or c.drawPath(p,tin(co))
    c.restore()
ROCHA=dict(topo=(.5,.535),pedra=[(0.3369, 0.8767), (0.3252, 0.816), (0.3252, 0.7639), (0.3369, 0.7031), (0.3564, 0.651), (0.3857, 0.6042), (0.4199, 0.5642), (0.457, 0.5417), (0.4785, 0.5312), (0.5352, 0.533), (0.5664, 0.5486), (0.5957, 0.5729), (0.625, 0.6111), (0.6465, 0.6562), (0.6621, 0.7031), (0.6709, 0.7552), (0.6738, 0.8073), (0.6562, 0.8507), (0.6396, 0.8767)])
def c_saco(T,t,g):# o especialista botou tudo num saco plástico
    m=img4(T,'saco',t,.5,.5,1.05,1.24,2.4,rot=.8*math.sin(g*1.7));placa(T.c,'PROVA DO CRIME',440,950,120,t-1.05,rot=-3,sem=4)
def c_embora(T,t,g):m=img4(T,'segredo',t,.5,.5,1.04,1.24,4.8,cx1=.505,cy1=.47)
def c_45(T,t,g):# e só contou essa história 45 anos depois
    m=img4(T,'segredo',t+.95,.5,.5,1.04,1.24,4.8,cx1=.505,cy1=.47,corta=False,brilho=mix(1,.72,r(t,.7,1.2)));c=T.c
    if t>.85:
        k=suave(r(t,.92,2.35));a=int(round(1969+45*k));z=1+.12*math.exp(-max(0,t-2.35)*8)*(t>2.35);c.save();c.translate(W/2,270);c.scale(z,z);letreiro(c,str(a),0,60,330,t=9,rot=-2,cor=BRA);c.restore();letreiro(c,'45 ANOS CALADO',W/2,930,180,t=t-2.42,rot=-3)
def c_nao_so(T,t,g):# e não foi só ele
    fala(T,t,g,'verm','c_nao_so',[(0,dict(NEUTRO,abe=.7,abd=.7,se=0,sd=0,td='aponta',mdx=100,mdy=-120,mdr=0,te='punho',mex=-90,mey=90)),(.5,dict(NEUTRO,abe=.55,abd=1.25,se=6,sd=-26,sad=-10,td='aponta',mdx=112,mdy=-170,mdr=0,te='punho',mex=-90,mey=90,crot=-10,tomba=-3,enrola=.5,luz=.6))],[(.42,'y',-160)],W/2-420,1060,1.16,linhas=[('NÃO FOI',1330,400,230,BRA,.12,-3),('SÓ ELE',1330,730,290,AMAR,.42,-3)],sem=3,dur=1.3)
def c_batata(T,t,g):# os garotos da ilha vizinha também foram remando até lá
    m=img4(T,'batata',t,.5,.55,1.10,1.28,2.6,cx1=.5,cy1=.52,rot=1.3*math.sin(g*2.1));placa(T.c,'CARGA SUSPEITA',460,945,120,t-.45,rot=-3,sem=5)
def _batatinha(c,x,y,e,ro,cara=False):
    c.save();c.translate(x,y);c.rotate(ro);c.scale(e,e);p=skia.Path();p.moveTo(-86,6);p.cubicTo(-92,-56,-30,-66,14,-60);p.cubicTo(76,-54,98,-14,86,22);p.cubicTo(72,66,14,64,-24,60);p.cubicTo(-60,56,-82,42,-86,6);p.close();c.drawPath(p,tin(ESC,1,18));c.drawPath(p,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(-24,-26),130,[skia.Color(236,196,126),skia.Color(170,116,60)])))
    for a,b in((-46,-10),(30,-30),(46,20),(-8,34),(-20,-40)):c.drawOval(skia.Rect.MakeXYWH(a-8,b-4,16,8),tin((116,74,36),.9))
    c.restore()
def c_planta(T,t,g):# e plantaram batata : corte da cinza preta com as batatas entrando na terra
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,560)],[skia.Color(96,176,224),skia.Color(214,236,246)])));c.drawRect(skia.Rect.MakeLTRB(0,470,W,580),tin((34,104,150)));c.drawLine(0,470,W,470,tin(ESC,1,9))
    v=skia.Path();v.moveTo(1180,580);v.lineTo(1480,300);v.lineTo(1610,290);v.lineTo(1960,580);v.close();c.drawPath(v,tin(ESC,1,14));c.drawPath(v,tin((52,44,60)));fumo(c,1545,290,g*.5,8,5,46,(255,255,255),.7,180,60,20)
    ch=skia.Path();ch.moveTo(-40,H+40);ch.lineTo(-40,570)
    for i in range(5):x=180+i*390;ch.cubicTo(x-150,570,x-110,520,x,520);ch.cubicTo(x+110,520,x+150,570,x+195,572)
    ch.lineTo(W+40,H+40);ch.close();c.drawPath(ch,tin(ESC,1,16));c.drawPath(ch,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,520),P2(0,H)],[skia.Color(70,58,72),skia.Color(26,20,32)])));rg=np.random.default_rng(9)
    for i in range(70):x,y=rg.uniform(0,W),rg.uniform(620,H);c.drawOval(skia.Rect.MakeXYWH(x,y,rg.uniform(8,34),rg.uniform(6,18)),tin((112,96,116),.4))
    for i in range(5):
        x=180+i*390;u=t-.06-i*.13;yy=760+(i%2)*16
        if u<=0:continue
        y=mix(-160,yy,entra(r(u,0,.26)));co=skia.Path();co.addOval(skia.Rect.MakeLTRB(x-116,yy-88,x+116,yy+92));c.drawPath(co,tin((14,10,18)));_batatinha(c,x,y,1.02,mix(-120,(-14,10,-6,16,-10)[i],r(u,0,.26)))
        if 0<u-.24<.6:poeira(c,x,536,(u-.24)*1.5,8,90,(150,130,150),sem=i)
        b=u-.55
        if b>0:k=elast(b,2.4,6);l=skia.Path();l.moveTo(x,yy-64);l.quadTo(x+10,620,x,530);c.drawPath(l,tin(ESC,1,24));c.drawPath(l,tin((150,206,110),1,12));c.save();c.translate(x,498);c.rotate(4*math.sin(g*3+i));c.scale(.92*k,.92*k);_folhinha_v(c,1);c.restore()
    letreiro(c,'BATATA!',W/2,300,260,t=t-.86,rot=-3);vinheta(T.a,.35);corte(T,t,0,60,.1);s=max([0]+[1-(t-.32-i*.13)/.12 for i in range(5) if 0<=t-.32-i*.13<.12]);treme5(T,int(9*s),0)
def c_lab(T,t,g):# o laboratório mais puro do mundo...
    filme(T,'paredao',t,3.6,1.75,1.1,1.04,1.14,.5,.55);letreiro(T.c,'LABORATÓRIO MAIS PURO',W/2,880,150,BRA,t=t-.12,rot=-2);letreiro(T.c,'DO MUNDO',W/2,1020,130,BRA,t=t-1.16,rot=-2)
def _chapeu(c,o):
    pass
def c_horta(T,t,g):# ...quase virou uma horta
    m=img4(T,'horta',t,.5,.5,1.04,1.12,2.2);c=T.c
    P=ator('c_horta',2.2,[(0,dict(NEUTRO,y=26,te='punho',mex=-190,mey=30)),(.12,dict(NEUTRO,y=0,te='punho',td='joia',mdx=170,mdy=-20,mdr=20,mex=-190,mey=30,luz=.8,lampy=-10,enrola=.5,abe=.8,abd=.8)),(1.4,dict(NEUTRO,y=0,te='punho',td='joia',mdx=180,mdy=-60,mdr=24,mex=-190,mey=30,luz=1,lampy=-16,enrola=.8,abe=.8,abd=.8,crot=-4))],[(.9,'y',-160)],semente=5,pisca=False);p=P(t);X,Y,S=970,1100,1.0
    # enxada na mão esquerda
    hx,hy=X+(p.x+p.mex-66)*S,Y+(p.y-165-196+30+p.mey)*S;c.save();c.translate(hx,hy);c.rotate(-14);c.drawLine(0,-330,0,560,tin(ESC,1,38));c.drawLine(0,-326,0,560,tin((186,124,66),1,22));l=skia.Path();l.addPoly([P2(-16,-338),P2(120,-300),P2(112,-248),P2(-16,-296)],True);c.drawPath(l,tin(ESC,1,16));c.drawPath(l,tin((186,194,210)));c.restore();desenha(c,p,X,Y,S);letreiro(c,'QUASE VIROU',395,190,150,t=t-.34,rot=-3);letreiro(c,'UMA HORTA',1530,190,160,(120,240,110),(30,140,60),t=t-.80,rot=3)
def c_mar(T,t,g):# é bom assistir logo
    filme(T,'ilha',t,7.15,1.3,1.,1.04,1.14,.5,.5)
def c_encolhe(T,t,g):# 115.2 -> 120.5 : o mar já comeu quase metade... em 2100 some quase toda
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H/2),1200,[skia.Color(34,132,176),skia.Color(8,44,96)])));rg=np.random.default_rng(3);x0,y0=W/2,555;R0=350
    for i in range(46):
        x,y=rg.uniform(0,W),rg.uniform(0,H);z=skia.Path();s=rg.uniform(24,60);dx=14*math.sin(g*1.2+i);z.moveTo(x-s+dx,y);z.quadTo(x-s*.5+dx,y-14,x+dx,y);z.quadTo(x+s*.5+dx,y+14,x+s+dx,y);c.drawPath(z,tin(BRA,.16,5))
    A=mix(1,.51,suave(r(t,.25,1.55)));A=mix(A,.10,suave(r(t,2.85,4.55))) if t>2.8 else A;z=1+.05*r(t,0,5.3);c.save();c.translate(x0,y0);c.scale(z,z);c.translate(-x0,-y0)
    o=contorno(1.,R0,x0,y0);d=tin(BRA,.9,7);d.setPathEffect(skia.DashPathEffect.Make([26,18],g*12));c.drawPath(o,tin((90,190,214),.30));q=contorno(A,R0,x0,y0+10)
    for k_,al in((46,.20),(26,.38)):c.drawPath(q,tin(BRA,al*(.8+.2*math.sin(g*4+k_)),k_*2))
    c.drawPath(q,tin(ESC,1,18));c.drawPath(q,tin((60,50,66)));c.save();c.clipPath(q,True);c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(x0-60,y0-80),R0*1.1,[skia.Color(124,104,116),skia.Color(44,36,52)])))
    for e,co in((.62,(94,78,92)),(.36,(150,96,70)),(.17,(52,30,34))):
        b=contorno(max(.02,A*e*e),R0,x0-10,y0-10);c.drawPath(b,tin(ESC,.6,9));c.drawPath(b,tin(co))
    c.restore();c.drawPath(o,d);c.restore()
    if t<2.75:letreiro(c,'1967',430,300,150,BRA,t=t-.05,rot=-3);letreiro(c,'HOJE',1500,300,190,t=t-1.35,rot=3)
    ano=2026+74*suave(r(t,2.85,4.55))
    if t>=2.75:letreiro(c,str(int(round(ano))),1500,320,230,(255,96,70),(180,20,24),t=t-2.75,rot=3)
    placa(c,'QUASE METADE JÁ FOI',520,960,100,t-1.10,rot=-2,sem=4) if t<2.75 else None;letreiro(c,'SOME QUASE TODA',620,985,150,BRA,t=t-4.15,rot=-2);vinheta(T.a,.45);corte(T,t,0,60,.1)
def c_nevoa(T,t,g):# ponte: a névoa cobre a tela
    filme(T,'vapor',t,.6,1.9,1.,1.05,1.3,.5,.5,brilho=.95);T.a[...,:3]=(T.a[...,:3]*(1-suave(r(t,1.25,1.88)))).astype(np.uint8)
_T=[(32.30,c_titulo),(34.42,c_mapa),(36.30,c_rg),(39.38,c_1963),(41.70,c_cozinheiro),(44.15,c_fumaca),(45.15,c_navio),(47.28,c_socorro),(48.28,c_perto),(51.02,c_corte),(52.40,c_explode),(53.62,c_dias),(55.68,c_tres),(57.84,c_franca),(61.12,c_quinze),(62.28,c_foge),(64.44,c_cient),(66.66,c_zerado),(68.24,c_sem),(70.32,c_broto),(73.44,c_tranca),(75.08,c_escova),(79.12,c_lindo),(80.66,c_1969),(82.95,c_pensa),(85.64,c_especialista),(89.02,c_tomate),(90.92,c_coco),(94.80,c_alguem),(96.54,c_saco),(98.90,c_embora),(99.86,c_45),(103.76,c_nao_so),(105.0,c_batata),(107.50,c_planta),(109.94,c_lab),(111.72,c_horta),(113.96,c_mar),(115.22,c_encolhe),(120.52,c_nevoa),(122.42,None)]
CENAS=[(a,_T[i+1][0],f) for i,(a,f) in enumerate(_T[:-1])]
