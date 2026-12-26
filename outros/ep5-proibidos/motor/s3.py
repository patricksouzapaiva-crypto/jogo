"""Caso 3: Onkalo (t = tempo dentro da cena; g = tempo da narração)."""
from pec5 import *
def gato(c,x,y,e,g,cor=(246,150,54),canta=0.,vira=1,olho=1.):
    """gato sentado de frente; (x,y) = chão entre as patas"""
    esc=tuple(int(v*.74) for v in cor);cl=tuple(int(mix(v,255,.62)) for v in cor);c.save();c.translate(x,y);c.scale(e*vira,e)
    q=skia.Path();w=14*math.sin(g*3);q.moveTo(80,-30);q.cubicTo(200,-20,230,-120,176,-190+w);p=tin(ESC,1,58);p.setStrokeCap(skia.Paint.kRound_Cap);c.drawPath(q,p);p=tin(cor,1,36);p.setStrokeCap(skia.Paint.kRound_Cap);c.drawPath(q,p)
    b=skia.Path();b.moveTo(-58,-230);b.cubicTo(-130,-160,-150,-10,-96,0);b.lineTo(96,0);b.cubicTo(150,-10,130,-160,58,-230);b.close();b=une(b,oval(-44,-6,44,22),oval(44,-6,44,22));c.drawPath(b,tin(ESC,1,22));c.drawPath(b,tin(cor));c.save();c.clipPath(b,True);c.drawOval(skia.Rect.MakeLTRB(-54,-210,54,-20),tin(cl))
    for s in(-1,1):
        for yy in(-150,-110,-70):c.drawPath(seg((s*140,yy),(s*92,yy+12)),tin(esc,1,17))
    c.restore();c.drawPath(seg((0,-50),(0,8)),tin(ESC,1,8))
    for s in(-1,1):
        for k in(-14,8):c.drawPath(seg((s*44+k,6),(s*44+k,-8)),tin(ESC,1,5))
    c.save();c.translate(0,-300);c.rotate(5*math.sin(g*6)*canta)
    o=skia.Path()
    for s in(-1,1):o.addPoly([P2(s*118,-40),P2(s*112,-172),P2(s*24,-104)],True)
    h=une(oval(0,0,128,104),o);c.drawPath(h,tin(ESC,1,22));c.drawPath(h,tin(cor))
    for s in(-1,1):f=skia.Path();f.addPoly([P2(s*100,-66),P2(s*98,-138),P2(s*50,-98)],True);c.drawPath(f,tin((255,176,176)))
    for k in(-26,0,26):c.drawPath(seg((k,-98),(k*.7,-62)),tin(esc,1,13))
    for s in(-1,1):
        for yy in(-6,18):c.drawPath(seg((s*122,yy),(s*88,yy+5)),tin(esc,1,12))
    c.drawOval(skia.Rect.MakeLTRB(-52,10,52,70),tin(cl))
    for s in(-1,1):
        if canta>.5 or olho<.2:c.drawPath(seg((s*54-22,-8),(s*54,-24),(s*54+22,-8)),tin(ESC,1,10))
        else:c.drawOval(skia.Rect.MakeLTRB(s*54-27,-38,s*54+27,22),tin(ESC));c.drawOval(skia.Rect.MakeLTRB(s*54-20,-31,s*54+20,15),tin((250,250,210)));c.drawOval(skia.Rect.MakeLTRB(s*54-9,-28,s*54+9,12),tin(ESC));c.drawCircle(s*54+4,-18,5,tin(BRA))
        for yy,yb in((28,18),(40,44)):c.drawPath(seg((s*48,yy),(s*156,yb)),tin(ESC,1,5))
    n=skia.Path();n.addPoly([P2(-13,16),P2(13,16),P2(0,31)],True);c.drawPath(n,tin((240,110,130)));c.drawPath(n,tin(ESC,1,5))
    if canta>0:a=20+18*abs(math.sin(g*8));c.drawOval(skia.Rect.MakeLTRB(-22,38,22,38+a),tin((160,40,60)));c.drawOval(skia.Rect.MakeLTRB(-22,38,22,38+a),tin(ESC,1,8))
    else:c.drawPath(seg((-26,40),(-12,48),(0,36),(12,48),(26,40)),tin(ESC,1,7))
    c.restore();c.restore()
def nota(c,x,y,e,cor=BRA,dupla=False,rot=0):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);p=oval(0,0,24,18);p=une(p,grosso(seg((20,-4),(20,-104)),10))
    if dupla:p=une(p,oval(84,-14,24,18),grosso(seg((104,-18),(104,-118)),10),grosso(seg((20,-100),(104,-114)),20))
    else:p=une(p,grosso(seg((20,-100),(58,-66)),16))
    c.drawPath(p,tin(ESC,1,18));c.drawPath(p,tin(cor));c.restore()
def eiffel(c,x,y,h):
    """torre (silhueta preenchida com treliça) apontando para BAIXO: (x,y) = centro da base, h = altura até a ponta"""
    e=h/330;c.save();c.translate(x,y);c.scale(e,e);L=[(62,0),(38,57),(20,115),(9,200),(5,276),(3,300),(1.5,330)];q=skia.Path();q.moveTo(-L[0][0],0);[q.lineTo(-a,b) for a,b in L[1:]];[q.lineTo(a,b) for a,b in L[::-1]];q.lineTo(38,0);q.cubicTo(30,44,-30,44,-38,0);q.close();c.drawPath(q,tin(ESC,1,13));c.drawPath(q,tin((206,150,92)));c.save();c.clipPath(q,True)
    for i in range(34):b=i*11;c.drawLine(-64,b,64,b+30,tin(ESC,.45,1.8));c.drawLine(64,b,-64,b+30,tin(ESC,.45,1.8))
    c.restore()
    for b,a in((57,44),(115,26),(276,9)):c.drawRect(skia.Rect.MakeLTRB(-a,b-4,a,b+4),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-a+2,b-2,a-2,b+2),tin((240,190,120)))
    c.restore()
def solo(c,y0,ceu=((120,160,200),(226,232,226)),cam=((0,(92,140,74)),(22,(120,92,70)),(70,(112,112,124)),(420,(96,96,112)),(760,(78,78,96)))):
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,y0)],[skia.Color(*ceu[0]),skia.Color(*ceu[1])])));rg=np.random.default_rng(12)
    for i,(d,co) in enumerate(cam):
        p=skia.Path();p.moveTo(-60,3000)
        for x in range(-60,W+100,60):p.lineTo(x,y0+d+(4 if i<2 else 22)*math.sin(x*.0045*(1+i*.3)+i*2))
        p.lineTo(W+60,3000);p.close();c.drawPath(p,tin(ESC,1,10));c.drawPath(p,tin(co))
    for i in range(70):x,d=rg.uniform(-40,W+40),rg.uniform(120,1000);L_=rg.uniform(40,170);c.drawPath(seg((x,y0+d),(x+L_*.5,y0+d+rg.uniform(-14,14)),(x+L_,y0+d+rg.uniform(-10,24))),tin(ESC,.18,6))
def pinheiro(c,x,y,h,k=1.,cor=(44,110,70)):
    if k<=0:return
    c.save();c.translate(x,y);c.scale(k,k);e=h/200;c.scale(e,e);c.drawRect(skia.Rect.MakeLTRB(-10,-46,10,4),tin(ESC,1,10));c.drawRect(skia.Rect.MakeLTRB(-10,-46,10,4),tin((112,72,46)));q=skia.Path()
    for w,a,b in((62,-36,-110),(50,-84,-152),(36,-126,-204)):z=skia.Path();z.addPoly([P2(-w,a),P2(w,a),P2(0,b)],True);q=skia.Op(q,z,skia.PathOp.kUnion_PathOp)
    c.drawPath(q,tin(ESC,1,14));c.drawPath(q,tin(cor));c.restore()
def capsula(c,x,y,e,cor=(214,120,70)):
    c.save();c.translate(x,y);c.scale(e,e);r_=skia.Path();r_.addRoundRect(skia.Rect.MakeLTRB(-24,-90,24,90),12,12);c.drawPath(r_,tin(ESC,1,12));c.drawPath(r_,tin(cor));c.drawRect(skia.Rect.MakeLTRB(-14,-80,-4,80),tin(BRA,.4));c.drawLine(-24,-66,24,-66,tin(ESC,.7,5));c.drawLine(-24,66,24,66,tin(ESC,.7,5));c.restore()
def c_titulo(T,t,g):palco(T,g,'verm');titulo(T,t,3,'PRA SEMPRE');abre_preto(T,t,.12)
def c_obra(T,t,g):filme(T,'nobra',t,.95,2.4,1.,1.04,1.14,.45,.5);placa(T.c,'AINDA EM OBRA',W/2,950,130,t-1.05,rot=-2,sem=4)
def c_perfura(T,t,g):filme(T,'nperfura',t,2.5,1.2,1.,1.05,1.12,.5,.5,brilho=1.3)
def c_proibido(T,t,g):
    filme(T,'ncorredor',t,3.75,3.,.5,1.02,1.5,.62,.5,brilho=mix(1.,.62,r(t,.2,.5)));c=T.c;letreiro(c,'O MAIS PROIBIDO',W/2,520,240,(255,84,70),(180,14,30),t=t-.02,rot=-3);letreiro(c,'DE TODOS',W/2,790,240,BRA,t=t-1.10,rot=-3);s=max(0,1-t/.25);treme5(T,int(15*s*math.sin(t*80)),0)
def c_mapa(T,t,g):# finlândia
    on=mapa(T,t,(10,45),(24.5,62.5),420,2300,{'Finland':1},ini=.0,dur=.62);x,y,z=on(21.48,61.24);c=T.c
    if t>.42:u=t-.42;p=.5+.5*math.sin(u*9);c.drawCircle(x,y,34+26*p,tin(AMAR,.6*(1-p),8));c.drawCircle(x,y,20,tin(ESC));c.drawCircle(x,y,13,tin((255,84,50)));placa(c,'FINLÂNDIA',430,860,160,t-.10,rot=-3,sem=5,alvo=(x-18,y+14))
def c_torre(T,t,g):# 430 metros para baixo: a torre Eiffel de cabeça para baixo, em escala (2 px = 1 m)
    c=T.c;y0=150;k=suave(r(t,.04,1.0));solo(c,y0)
    for i in range(9):pinheiro(c,[60,170,300,470,620,1330,1500,1660,1830][i],y0+6,[96,120,88,110,92,120,96,126,100][i])
    p=skia.Path();p.addRect(skia.Rect.MakeLTRB(820,y0-14,1040,y0+860*k));c.drawPath(p,tin(ESC,1,16));c.drawPath(p,tin((26,22,40)))
    yy=mix(-760,y0,sai(r(t,.42,.95)));q=elast(t-.95,3,8) if t>.95 else 1;eiffel(c,930,yy+(6*(1-q)*20 if t>.95 else 0),660)
    if k>.98:qd=skia.Path();qd.addRoundRect(skia.Rect.MakeLTRB(300,y0+860-70,1560,y0+860+6),20,20);c.drawPath(qd,tin(ESC,1,16));c.drawPath(qd,tin((255,206,110)));[c.drawRect(skia.Rect.MakeXYWH(x,y0+812,60,10),tin(BRA,.9)) for x in range(350,1520,150)]
    x=1180;c.drawLine(x,y0,x,y0+860*k,tin(ESC,1,16));c.drawLine(x,y0,x,y0+860*k,tin(AMAR,1,8))
    for m in range(0,431,50):
        y=y0+m*2
        if y<=y0+860*k:c.drawLine(x-22,y,x+22,y,tin(ESC,1,14));c.drawLine(x-20,y,x+20,y,tin(AMAR,1,7));m%100==0 and m and texto(c,f'{m} m',x+90,y+16,44,BRA,'Outfit')
    letreiro(c,f'{int(430*k)} m',1640,480,190,t=9,rot=-3) if t>.04 else None;placa(c,'TORRE EIFFEL',400,430,110,t-1.0,rot=-3,sem=5,alvo=(850,360));vinheta(T.a,.4);corte(T,t,0,60,.1)
def c_rocha(T,t,g):filme(T,'nrochafria',t,.62,1.4,.85,1.06,1.22,.6,.5,brilho=1.5);letreiro(T.c,'QUASE 2 BILHÕES',W/2,800,200,t=t-.02,rot=-2);letreiro(T.c,'DE ANOS',W/2,985,170,BRA,t=t-.65,rot=-2)
def c_licenca(T,t,g):
    filme(T,'nacima',t,.65,2.4,.72,1.04,1.16,.5,.5,brilho=.75);c=T.c;folhinha(c,'2026',420,430,1.5,t-.18,sub='OUT',rot=-4);p=elast(t-1.35,2.8,8)
    if p>.02:c.save();c.translate(1300,520);c.rotate(4);c.scale(p,p);q=skia.Path();q.addRoundRect(skia.Rect.MakeLTRB(-330,-250,330,250),14,14);c.drawPath(q,tin(ESC,1,18));c.drawPath(q,tin((252,248,236)));[c.drawRect(skia.Rect.MakeXYWH(-270,-120+i*54,540 if i%3<2 else 330,16),tin((120,116,140),.5)) for i in range(6)];texto(c,'GOVERNO DA FINLÂNDIA',0,-170,46,ESC,'Outfit');c.restore()
    carimbo(c,'LICENÇA',1300,540,t-2.05,rot=-9,tam=150)
def c_lixo(T,t,g):filme(T,'nluva',t,2.45,1.7,1.,1.03,1.1,.5,.5);placa(T.c,'LIXO NUCLEAR',W/2,950,140,t-.62,rot=-2,sem=4)
def c_guardar(T,t,g):# cápsulas descem para os poços da rocha
    c=T.c;c.drawPaint(tin((100,98,116)));rg=np.random.default_rng(4)
    for i in range(60):x,y=rg.uniform(-40,W+40),rg.uniform(0,H);L_=rg.uniform(50,190);c.drawPath(seg((x,y),(x+L_*.5,y+rg.uniform(-16,16)),(x+L_,y+rg.uniform(-10,26))),tin(ESC,.2,6))
    tn=skia.Path();tn.addRoundRect(skia.Rect.MakeLTRB(-60,130,W+60,470),40,40);po=[250+i*284 for i in range(6)];po_=skia.Path();[po_.addRoundRect(skia.Rect.MakeLTRB(x-62,440,x+62,930),16,16) for x in po];tn=une(tn,po_);c.drawPath(tn,tin(ESC,1,24));c.drawPath(tn,tin((34,28,48)));c.save();c.clipPath(tn,True);[halo(c,x,170,210,(255,214,130),.55) for x in range(100,W,430)];c.restore();[c.drawRect(skia.Rect.MakeXYWH(x-50,140,100,14),tin((255,240,190))) for x in range(100,W,430)]
    for i,x in enumerate(po):
        k=entra(r(t,.02+i*.13,.40+i*.13));y=mix(290,760,k);tp=r(t,.42+i*.13,.56+i*.13);capsula(c,x,y,1.28)
        if tp>0:q=skia.Path();q.addRect(skia.Rect.MakeLTRB(x-54,478,x+54,478+140*tp));c.drawPath(q,tin((176,140,96)));c.drawPath(q,tin(ESC,1,8))
    letreiro(c,'PRA SEMPRE',W/2,320,230,t=t-.55,rot=-2);vinheta(T.a,.45);corte(T,t,0,60,.1)
def c_nome(T,t,g):filme(T,'nentrada',t,.78,2.2,.5,1.03,1.24,.72,.42);letreiro(T.c,'ONKALO',W/2,950,290,t=t-.62,rot=-2)
def c_problema(T,t,g):
    P0=dict(NEUTRO,te='punho',td='aponta',mex=-70,mey=60,mdx=120,mdy=-150,mdr=10,abe=1.,abd=1.);fala(T,t,g,'azul','c_problema',[(0,P0),(.95,dict(P0,td='aberta',mdx=170,mdy=20,mdr=40,abe=.8,abd=.8,se=12,sd=12,sae=-14,sad=14,tomba=5,crot=6))],[(1.3,'y',220)],470,1060,1.12,linhas=[('PRA SEMPRE',1330,430,210,AMAR,.36,-3),('É MUITO TEMPO',1330,660,170,BRA,1.02,-3)],sem=33,dur=2.3)
def c_cem(T,t,g):filme(T,'nbosque',t,1.25,2.8,.52,1.04,1.2,.5,.6,brilho=.72);c=T.c;t>.25 and letreiro(c,f'{int(round(100*suave(r(t,.25,1.1)))):d}.000',W/2,560,370,t=9,rot=-2);letreiro(c,'ANOS PRA ACALMAR',W/2,800,170,BRA,t=t-1.45,rot=-2)
def c_piramides(T,t,g):filme(T,'piramides',t,3.0,1.3,1.1,1.05,1.14,.5,.5);placa(T.c,'4.500 ANOS',W/2,950,150,t-.62,rot=-2,sem=4)
def c_regua(T,t,g):# as pirâmides são um risquinho nos 100 mil anos
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(30,34,66),skia.Color(92,70,60)])));x0,x1,y=150,1770,600;c.drawRoundRect(skia.Rect.MakeLTRB(x0-14,y-74,x1+14,y+74),20,20,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(x0,y-60,x1,y+60),10,10,tin((64,60,104)));k=suave(r(t,.62,1.35));w=(x1-x0)*.045;c.drawRect(skia.Rect.MakeLTRB(x0+w,y-60,mix(x0+w,x1,k),y+60),tin((120,200,90)));c.drawRect(skia.Rect.MakeLTRB(x0,y-60,x0+w,y+60),tin(AMAR));c.drawRect(skia.Rect.MakeLTRB(x0,y-60,x0+w,y+60),tin(ESC,1,6))
    for i in range(11):c.drawLine(mix(x0,x1,i/10),y+72,mix(x0,x1,i/10),y+106,tin(BRA,.6,6));i%2==0 and texto(c,f'{i*10} MIL' if i else '0',mix(x0,x1,i/10),y+158,42,BRA,'Outfit',a=.85)
    for a,e in((x0+w*.5,1.),(x0+w*1.35,.7)):q=skia.Path();q.addPoly([P2(a-74*e,y-74),P2(a+74*e,y-74),P2(a,y-74-104*e)],True);c.drawPath(q,tin(ESC,1,14));c.drawPath(q,tin((236,196,110)));q=skia.Path();q.addPoly([P2(a,y-74),P2(a+74*e,y-74),P2(a,y-74-104*e)],True);c.drawPath(q,tin(ESC,.22))
    placa(c,'PIRÂMIDES',400,300,110,t-.03,rot=-3,sem=5,alvo=(x0+w*.5,y-180));0<k<1 and halo(c,mix(x0+w,x1,k),y,140,(200,255,160),.8);letreiro(c,'100 MIL ANOS',W/2,985,190,t=t-1.0,rot=-2);vinheta(T.a,.4);corte(T,t,0,60,.1)
def c_linguas(T,t,g):# ninguém vai falar português. nem inglês.
    P0=dict(NEUTRO,te='aberta',td='aberta',mex=-150,mey=40,mdx=150,mdy=40,mer=-30,mdr=30,abe=.95,abd=.95);P1=dict(P0,se=14,sd=14,sae=-14,sad=14,boca=.35,tomba=-5)
    def tras(c):
        for (tx,x,y,a,b,t0) in(('OI, TUDO BEM?',1300,300,820,430,.20),('HELLO!',1230,680,850,540,1.62)):
            u=t-t0
            if u>0:
                balao(c,x,y,780 if t0<1 else 520,230,(a,b),u);letreiro(c,tx,x,y+36,120,ESC,cor2=ESC,borda=BRA,fundo=None,t=u-.12,rot=0);lw=(780 if t0<1 else 520)/2;xx,yy=x+lw-10,y+70
                for ff,sg in((sai(r(u,.62,.74)),1),(sai(r(u,.72,.84)),-1)):
                    if ff>0:
                        for w_,co in((60,ESC),(38,(255,54,60))):p=tin(co,1,w_);p.setStrokeCap(skia.Paint.kRound_Cap);c.drawLine(xx-80,yy-sg*80,mix(xx-80,xx+80,ff),mix(yy-sg*80,yy+sg*80,ff),p)
    fala(T,t,g,'roxo','c_linguas',[(0,P0),(1.0,P1),(1.62,dict(P0,mey=-60,mdy=-60)),(2.4,P1)],[(.1,'x',-200),(1.62,'y',-200)],440,1060,1.12,linhas=[],sem=35,dur=3.,atras=tras)
def c_avisa(T,t,g):img4(T,'n_futuro',t,.5,.55,1.04,1.16,3.4,cx1=.5,cy1=.45);letreiro(T.c,'NÃO CAVA AQUI!',W/2,975,190,t=t-1.02,rot=-2)
def c_eua(T,t,g):# anos 80, EUA
    on=mapa(T,t,(-40,45),(-98,39),420,1250,{'United States of America':1},ini=.0,dur=.95);c=T.c;folhinha(c,'80',300,300,1.15,t-.20,sub='ANOS',rot=-5);letreiro(c,'ESTADOS UNIDOS',W/2,790,150,BRA,t=t-1.1,rot=-2);placa(c,'CHAMEM OS ESPECIALISTAS',W/2,970,130,t-1.55,rot=-2,sem=4)
def c_longe(T,t,g):
    P0=dict(NEUTRO,te='aberta',td='aberta',mex=-60,mey=-70,mdx=60,mdy=-70,abe=1.3,abd=1.3,se=-20,sd=-20,boca=.5);fala(T,t,g,'verm','c_longe',[(0,dict(P0,boca=.1,mey=60,mdy=60)),(.35,P0),(.9,dict(P0,tomba=-5,crot=-7))],[(.4,'y',-260)],470,1060,1.14,linhas=[('FORAM',1330,430,230,BRA,.40,-3),('LONGE',1330,680,290,AMAR,.66,-3)],sem=36,dur=1.9)
PED=dict(x=.505,y0=.115,y1=.90,l=.24)# laje: centro, topo, base, meia largura (fração da ilustração)
def grava_pedra(c,m,L,t):
    """texto cavado na pedra: L = [(linha,y,tamanho,t0)] em frações da ilustração"""
    e=(m(1,0)[0]-m(0,0)[0])/W
    for tx,y,tam,t0 in L:
        n=len(tx);x,yy=m(PED['x'],y);k=lim((t-t0)/.9)
        if k<=0:continue
        F=skia.Font(face('Bangers'),tam*e);w=F.measureText(tx);c.save();c.clipRect(skia.Rect.MakeXYWH(x-w/2-20,yy-tam*e*1.2,(w+40)*k,tam*e*1.7));c.drawString(tx,x-w/2+3*e,yy+4*e,F,tin((236,240,248),.75));c.drawString(tx,x-w/2,yy,F,tin((26,22,36),.94));c.restore();0<k<1 and halo(c,x-w/2+w*k,yy-tam*e*.4,60*e,(255,220,150),.8)
LP=[('ESTE NÃO É',.30,150,1.80),('UM LUGAR DE HONRA.',.425,112,3.10),('NADA DE VALOR',.60,140,4.36),('ESTÁ AQUI.',.765,150,5.10)]
def c_pedra(T,t,g):m=img4(T,'n_pedra',t,.5,.52,1.04,1.42,4.6,cx1=.5,cy1=.45);grava_pedra(T.c,m,LP,t)
def c_pedra2(T,t,g):m=img4(T,'n_pedra',t,.5,.56,1.62,1.85,2.6,cx1=.5,cy1=.56,corta=False);grava_pedra(T.c,m,LP,t+4.36)
def c_tesouro(T,t,g):
    k=t>=2.45;m=img4(T,'n_cavador',t if not k else t-2.45,.5,.5,1.04 if not k else 1.4,1.14 if not k else 1.5,2.5 if not k else 2.1,cx1=.5,cy1=.5 if not k else .45,corta=not k);letreiro(T.c,'SE TIVESSE UM',W/2,800,140,BRA,t=t-2.0,rot=-2);letreiro(T.c,'TESOURO!',W/2,985,220,t=t-3.12,rot=-2)
def c_espinhos(T,t,g):m=img4(T,'n_espinhos',t,.5,.35,1.35,1.06,3.9,cx1=.5,cy1=.55);letreiro(T.c,'PRA DAR MEDO',W/2,985,190,(255,84,70),(180,14,30),t=t-2.42,rot=-2)
def c_religiao(T,t,g):m=img4(T,'n_sacerdotes',t,.5,.55,1.04,1.24,3.3,cx1=.5,cy1=.5);halo(T.c,*m(.5,.56),260,(255,206,110),.35+.12*math.sin(g*5));letreiro(T.c,'UMA RELIGIÃO',W/2,975,190,t=t-1.75,rot=-2)
def _monge(c,x,y,e,luz=0.):
    q=skia.Path();q.moveTo(-26,-330);q.cubicTo(-100,-320,-96,-220,-104,-190);q.cubicTo(-150,-120,-150,-20,-160,0);q.lineTo(160,0);q.cubicTo(150,-20,150,-120,104,-190);q.cubicTo(96,-220,100,-320,26,-330);q.cubicTo(10,-350,-10,-350,-26,-330);q.close();c.save();c.translate(x,y);c.scale(e,e);c.drawPath(q,tin(ESC,1,20));c.drawPath(q,tin(tuple(int(mix(a,b,luz)) for a,b in zip((28,58,50),(64,112,84)))));f=oval(0,-242,56,66);c.drawPath(f,tin((8,8,14)));c.drawPath(f,tin(ESC,1,8))
    for s in(-1,1):luz>.05 and c.drawCircle(s*20,-244,6,tin((255,214,130),luz))
    c.drawPath(seg((0,-150),(0,-10)),tin(ESC,.35,8));c.restore()
def c_passa(T,t,g):# o segredo passa de mão em mão, de época em época
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(14,14,26),skia.Color(44,34,40)])));xs=[230+i*365 for i in range(5)];k=lim((t-.30)/1.75)*4;i=min(3,int(k));f=suave(k-i) if k<4 else 1;lx=mix(xs[i],xs[i+1],f) if k<4 else xs[4];ly=765-60*math.sin(math.pi*(k-i)) if k<4 else 765;c.drawRect(skia.Rect.MakeLTRB(-10,905,W+10,H+10),tin((30,24,34)));c.drawLine(-10,905,W+10,905,tin(ESC,1,12))
    halo(c,lx,ly,560,(255,190,90),.55)
    for j,x in enumerate(xs):_monge(c,x,910,1.12,lim(1-abs(lx-x)/420));letreiro(c,('ANO 2.000','20.000','50.000','80.000','100.000')[j],x,1015,74,AMAR if abs(lx-x)<150 else BRA,t=9,rot=0)
    c.save();c.translate(lx,ly);q=skia.Path();q.addRoundRect(skia.Rect.MakeLTRB(-40,-56,40,56),16,16);c.drawPath(q,tin(ESC,1,16));c.drawPath(q,tin((255,226,120)));c.drawCircle(0,6,20,tin(BRA));c.drawPath(seg((-26,-60),(0,-96),(26,-60)),tin(ESC,1,12));c.drawRect(skia.Rect.MakeLTRB(-46,-64,46,-50),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-46,50,46,64),tin(ESC));c.restore();letreiro(c,'O SEGREDO',W/2,240,220,t=t-1.36,rot=-2);vinheta(T.a,.5);corte(T,t,0,60,.1)
def c_melhor(T,t,g):
    P0=dict(NEUTRO,te='punho',td='punho',mex=-40,mey=-60,mdx=40,mdy=-60,abe=1.2,abd=1.2,se=-14,sd=-14,boca=.3,luz=1);fala(T,t,g,'roxo','c_melhor',[(0,dict(P0,luz=0)),(.35,P0),(.8,dict(P0,te='aberta',td='aberta',mex=-190,mdx=190,mer=-30,mdr=30,boca=.6))],[(.4,'y',-240),(.8,'y',-200)],470,1060,1.12,linhas=[('A MELHOR',1330,430,240,AMAR,.36,-3),('DE TODAS',1330,680,220,BRA,.76,-3)],sem=37,dur=2.1)
def c_gatos(T,t,g):filme(T,'gatoolho',t,.3,1.7,1.,1.08,1.3,.5,.45);letreiro(T.c,'GATOS',W/2,960,330,t=t-.20,rot=-2)
def c_muda(T,t,g):# o gato em cima do barril muda de cor
    tv=1.72;m=img4(T,'n_gatov',t,.5,.55,1.05,1.24,3.5,cx1=.5,cy1=.48)
    if t<tv+.6:
        v=T.a.copy();m=img4(T,'n_gato',t,.5,.55,1.05,1.24,3.5,cx1=.5,cy1=.48);k=suave(r(t,tv,tv+.55))
        if k>0:x,y=m(.5,.45);yy,xx=np.mgrid[0:H:4,0:W:4];M=cv2.resize(np.clip((k*1500-np.hypot(xx-x,yy-y))/90,0,1).astype(np.float32),(W,H))[...,None];T.a[...,:3]=(T.a[...,:3]*(1-M)+v[...,:3]*M).astype(np.uint8)
    pul=(.5+.5*math.sin(g*7))*r(t,tv,tv+.4);halo(T.c,*m(.5,.45),420,(120,255,90),.32*pul);letreiro(T.c,'MUDAM DE COR',W/2,975,190,(170,255,100),(40,150,40),t=t-1.42,rot=-2);placa(T.c,'PERTO DE RADIAÇÃO',1440,170,96,t-2.2,rot=2,sem=5)
def c_lendas(T,t,g):# músicas e lendas : o livro abre e as notas sobem
    palco(T,g,'azul');c=T.c;k=elast(t-.02,2.2,7);c.save();c.translate(W/2,575);c.scale(k*1.25,k*1.25)
    for s in(-1,1):
        q=skia.Path();q.moveTo(0,-190);q.cubicTo(s*120,-240,s*300,-226,s*430,-190);q.lineTo(s*430,190);q.cubicTo(s*300,154,s*120,140,0,190);q.close();c.save();c.translate(0,22);c.drawPath(q,tin(ESC,1,30));c.drawPath(q,tin((150,60,40)));c.restore();c.drawPath(q,tin(ESC,1,14));c.drawPath(q,tin((252,244,222)))
        for i in range(5 if s>0 else 0):c.drawPath(seg((s*70,-120+i*54),(s*220,-140+i*54),(s*370,-124+i*54)),tin((150,130,110),.6,12))
    c.drawLine(0,-190,0,190,tin(ESC,1,10));u=r(t,1.6,2.4);co=tuple(int(mix(a,b,suave(u))) for a,b in zip((246,150,54),(120,236,80)));gato(c,-215,160,.72,g,co);c.restore()
    for i in range(12):
        u=(t-.75-i*.12)
        if u>0:f=(u*.42)%1;s=(-1,1)[i%2];nota(c,W/2+s*(120+i*46)+40*math.sin(u*3+i),mix(560,60,f),1.0*min(1,u*6),(AMAR,(255,130,170),CIANO,BRA)[i%4],i%3==0,10*math.sin(u*4+i))
    letreiro(c,'MÚSICAS E LENDAS',W/2,1005,170,t=t-1.25,rot=-2);vinheta(T.a,.35);corte(T,t,0,60,.1)
def c_mudou(T,t,g):# se o gato mudou de cor...
    k=suave(r(t,.62,.95));co=tuple(int(mix(a,b,k)) for a,b in zip((246,150,54),(120,236,80)));palco(T,g,'roxo');c=T.c;k and halo(c,520,620,520,(140,255,90),.5*k);gato(c,520,1010,1.75*elast(t,2.4,7) if t<1 else 1.75,g,co);letreiro(c,'SE O GATO',1390,420,200,BRA,t=t-.12,rot=-3);letreiro(c,'MUDOU DE COR...',1390,640,150,(170,255,100),(40,150,40),t=t-.72,rot=-3);vinheta(T.a,.35);corte(T,t,0,60,.1)
def c_corre(T,t,g):m=img4(T,'n_corre',t,.55,.5,1.06,1.22,1.2,cx1=.42,cy1=.5);letreiro(T.c,'CORRE!',W/2,960,300,(255,84,70),(180,14,30),t=t-.02,rot=-3);treme5(T,int(9*math.sin(t*60)),0)
def c_juro(T,t,g):
    P0=dict(NEUTRO,te='aberta',td='aberta',mex=118,mey=-10,mer=60,mdx=215,mdy=-215,abe=1.,abd=1.);fala(T,t,g,'azul','c_juro',[(0,dict(P0,mdy=0)),(.25,P0),(1.0,dict(P0,tomba=4,crot=5,boca=.25))],[(.3,'y',-160)],470,1060,1.12,linhas=[('EU JURO',1330,430,250,AMAR,.24,-3),('QUE EXISTE',1330,680,200,BRA,.66,-3)],sem=38,dur=1.8)
def c_musica(T,t,g):# cantam os dois e ficam verdes
    palco(T,g,'roxo');c=T.c;k=suave(r(t,.75,1.15));halo(c,W/2,640,820,(140,255,90),.35*k);b=8*math.sin(t*2*math.pi*2.3)
    P=ator('c_musica',2.,[(0,dict(NEUTRO,te='segura',td='aberta',mex=70,mey=-120,mdx=190,mdy=-40,mdr=30,abe=.1,abd=.1,boca=.8,luz=1)),(.5,dict(NEUTRO,te='segura',td='aberta',mex=70,mey=-120,mdx=200,mdy=-120,mdr=20,abe=.1,abd=.1,boca=.5,tomba=5,crot=6,luz=1)),(1.0,dict(NEUTRO,te='segura',td='aberta',mex=70,mey=-120,mdx=190,mdy=-60,mdr=30,abe=.1,abd=.1,boca=.9,tomba=-5,crot=-6,luz=1))],[(.1,'y',-160)],semente=39,pisca=False);p=P(t)
    if k>0:
        S=skia.Surface(W,H);sc=S.getCanvas();sc.clear(0);desenha(sc,p,560,1060+b,1.08,sombra=False);im=S.makeImageSnapshot();c.drawImage(im,0,0);pt=skia.Paint(ColorFilter=skia.ColorFilters.Blend(skia.Color(130,240,90,int(255*k)),skia.BlendMode.kModulate));pt.setAlphaf(1);c.drawImage(im,0,0,skia.SamplingOptions(),pt)
    else:desenha(c,p,560,1060+b,1.08)
    mx,my=572,560+b;c.drawPath(seg((mx-6,my+92),(mx-14,my+150)),tin(ESC,1,34));c.drawPath(seg((mx-6,my+92),(mx-14,my+146)),tin((70,70,90),1,20));c.drawCircle(mx,my+8,36,tin(ESC));c.drawCircle(mx,my+8,27,tin((190,196,210)));[c.drawLine(mx+k_*11-14,my-14,mx+k_*11-6,my+32,tin(ESC,.5,4)) for k_ in(-1,0,1,2)]
    co=tuple(int(mix(a,b_,k)) for a,b_ in zip((246,150,54),(120,236,80)));gato(c,1330,1030-b,1.65,g,co,canta=1)
    for i in range(10):
        u=t+.4-i*.08;f=(u*.55+i*.13)%1;x=[180,330,820,960,1080,1580,1720,1830,920,240][i];nota(c,x+30*math.sin(u*4+i),mix(760,70,f),1.15,(AMAR,(255,130,170),CIANO,BRA)[i%4],i%3==0,12*math.sin(u*5+i))
    vinheta(T.a,.35);corte(T,t,0,60,.1)
def c_finlandia(T,t,g):filme(T,'finlago',t,1.,2.2,1.6,1.04,1.12,.5,.5);letreiro(T.c,'E A FINLÂNDIA?',W/2,960,220,t=t-.36,rot=-2)
def c_caminho(T,t,g):filme(T,'finmata',t,1.,2.9,1.6,1.04,1.2,.5,.6);placa(T.c,'O CAMINHO É OUTRO',W/2,950,140,t-1.75,rot=-2,sem=4)
def c_fechar(T,t,g):# fechar, tampar, deixar a floresta crescer por cima
    c=T.c;y0=430;solo(c,y0,cam=((0,(92,140,74)),(22,(120,92,70)),(80,(112,112,124)),(330,(96,96,112))));cx=960;tn=skia.Path();tn.addRect(skia.Rect.MakeLTRB(cx-120,y0-6,cx+120,900));tn2=skia.Path();tn2.addRoundRect(skia.Rect.MakeLTRB(330,820,1590,980),30,30);tn=une(tn,tn2);c.drawPath(tn,tin(ESC,1,22));c.drawPath(tn,tin((34,28,48)));[capsula(c,430+i*132,900,.62) for i in range(9) if abs(430+i*132-cx)>30 or 1]
    f=suave(r(t,1.05,1.75))
    if f>0:# entulho enche o poço
        c.save();c.clipRect(skia.Rect.MakeLTRB(cx-112,mix(806,y0-2,f),cx+112,812));c.drawRect(skia.Rect.MakeLTRB(cx-130,y0-20,cx+130,820),tin((150,120,92)));rg=np.random.default_rng(5);[ (lambda x,y,e:(c.drawCircle(x,y,e+5,tin(ESC)),c.drawCircle(x,y,e,tin(((176,146,112),(128,112,110),(160,130,96))[i%3]))))(cx+rg.uniform(-112,112),rg.uniform(y0,815),rg.uniform(16,34)) for i in range(70)];c.restore()
    p=sai(r(t,.10,.42));
    for s in(-1,1):# as duas folhas da porta se fecham
        a=s*mix(260,62,p);q=skia.Path();q.addRect(skia.Rect.MakeLTRB(cx+a-64,y0-44,cx+a+64,y0-4));c.drawPath(q,tin(ESC,1,16));c.drawPath(q,tin((170,178,196)));[c.drawCircle(cx+a+k*40,y0-24,7,tin(ESC)) for k in(-1,1)]
    v=r(t,2.0,2.35)
    if v>0:q=skia.Path();q.moveTo(cx-330,y0+16);q.cubicTo(cx-180,y0+8-110*v,cx+180,y0+8-110*v,cx+330,y0+16);q.close();c.drawPath(q,tin(ESC,1,14));c.drawPath(q,tin((92,140,74)))
    rg=np.random.default_rng(3);X=sorted(rg.uniform(20,1900,26))
    for i,x in enumerate(X):
        d=abs(x-cx);k=elast(t-2.10-.9*(1-min(1,d/950))-rg.uniform(0,.12),2.2,6) if t>2.1 else 0;h=rg.uniform(190,330);yy=y0+10-(78*max(0,1-(d/300)**2) if d<300 else 0);pinheiro(c,x,yy,h,k,((44,110,70),(60,130,74),(36,96,66))[i%3])
    letreiro(c,'FECHAR',360,620,170,t=t-.10,rot=-3);letreiro(c,'TAMPAR',1560,620,170,t=t-1.10,rot=-3);vinheta(T.a,.4);corte(T,t,0,60,.1)
def c_esquecer(T,t,g):m=img4(T,'n_porta',t,.5,.5,1.24,1.04,2.7);motas(T.c,g,40,(255,250,210),a=.5);letreiro(T.c,'E ESQUECER',W/2,975,190,BRA,t=t-1.05,rot=-2);fecha_preto(T,t,2.25,2.5)
def c_pensa(T,t,g):# a única pergunta do vídeo
    P0=dict(PENSA);Q=dict(NEUTRO,te='punho',td='aponta',mex=-60,mey=80,mdx=90,mdy=-190,mdr=8,abe=1.1,abd=1.1,boca=.3,luz=1)
    fala(T,t,g,'azul','c_pensa',[(0,P0),(1.3,Q),(2.9,dict(P0,tomba=4,crot=5)),(4.2,dict(Q,luz=.6))],[(1.35,'y',-160)],430,1060,1.10,linhas=[('PENSA NISSO',1300,560,230,AMAR,.10,-3)] if t<1.18 else [('QUAL AVISO',1300,330,190,BRA,1.22,-2),('VOCÊ DEIXARIA?',1300,520,200,AMAR,1.78,-2),('DAQUI A 100 MIL ANOS',1300,730,130,BRA,2.9,-2)],sem=40,dur=5.)
    abre_preto(T,t,.2)
def c_pirata(T,t,g):m=img4(T,'n_pirata',t,.5,.4,1.05,1.2,3.4,cx1=.5,cy1=.42);letreiro(T.c,'SÓ UMA BANDEIRA?',W/2,975,190,t=t-1.75,rot=-2)
def caveira(c,x,y,e,cor=BRA):
    c.save();c.translate(x,y);c.scale(e,e)
    for a in(-32,32):
        c.save();c.translate(0,64);c.rotate(a);p=tin(cor,1,20);p.setStrokeCap(skia.Paint.kRound_Cap);c.drawLine(-104,0,104,0,p);[c.drawCircle(s*110,k*11,14,tin(cor)) for s in(-1,1) for k in(-1,1)];c.restore()
    h=une(oval(0,-20,72,66),oval(0,40,42,34));c.drawPath(h,tin(ESC,1,12));c.drawPath(h,tin(cor));[c.drawOval(skia.Rect.MakeLTRB(s*29-20,-32,s*29+20,10),tin(ESC)) for s in(-1,1)];n=skia.Path();n.addPoly([P2(0,8),P2(-10,26),P2(10,26)],True);c.drawPath(n,tin(ESC));[c.drawLine(k,46,k,70,tin(ESC,1,5)) for k in(-16,0,16)];c.restore()
def c_vira(T,t,g):# ponte: a placa de caveira vira uma bandeira velha num banco de areia (respiro de 3 s)
    c=T.c;k=suave(r(t,.75,1.35));s0=mix(1.25,.78,suave(r(t,.6,2.6)));cx,cy=960,mix(470,430,k);kc=suave(r(k,.42,.60))
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(*[int(mix(a,b,k)) for a,b in zip((30,30,44),(110,190,236))]),skia.Color(*[int(mix(a,b,k)) for a,b in zip((66,62,76),(214,240,246))])])))
    if k>0:
        yh=760;c.drawRect(skia.Rect.MakeLTRB(0,mix(H,yh,k),W,H+10),skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,yh),P2(0,H)],[skia.Color(22,120,180),skia.Color(70,206,206)])));c.drawLine(0,mix(H,yh,k),W,mix(H,yh,k),tin(ESC,.7,6));q=skia.Path();yb=mix(H+260,960,k);q.moveTo(260,H+260);q.cubicTo(420,yb-20,700,yb-70,960,yb-70);q.cubicTo(1260,yb-70,1500,yb-10,1680,H+260);q.close();c.drawPath(q,tin(BRA,.9,40));c.drawPath(q,tin(ESC,1,12));c.drawPath(q,tin((248,224,160)))
        for i in range(7):x=(i*330+g*26)%2200-120;c.drawPath(seg((x,800+i%3*40),(x+60,794+i%3*40),(x+120,800+i%3*40)),tin(BRA,.6*k,6))
    c.save();c.translate(cx,cy);c.scale(s0,s0);yp=mix(700,600,k);xp=mix(0,-270,k);c.drawLine(xp,mix(200,-280,k),xp,yp,tin(ESC,1,44));c.drawLine(xp,mix(200,-280,k),xp,yp,tin(tuple(int(mix(a,b,k)) for a,b in zip((150,156,170),(150,104,64))),1,24))
    N=26;tri=[];fl=[]# contorno do triângulo da placa → retângulo da bandeira ondulando
    onda=lambda u:30*math.sin(u*5.5-g*6)*u**.8
    T3=[(0,-290),(300,230),(-300,230),(0,-290)]
    for i in range(4*N):
        u=i/(4*N)*3;j=min(2,int(u));f=u-j;tri.append((mix(T3[j][0],T3[j+1][0],f),mix(T3[j][1],T3[j+1][1],f)))
        v=i/(4*N)*4
        if v<1:a=(.5+v*.5,0)
        elif v<2:a=(1-.04*(int((v-1)*8)%2),v-1)
        elif v<3:a=(1-(v-2),1)
        else:a=(0,1-(v-3)*1) if v<3.7 else ((v-3.7)/.3*.5,0)
        fl.append((-262+a[0]*600,-260+a[1]*380+onda(a[0])))
    pt=[(mix(a[0],b[0],k),mix(a[1],b[1],k)) for a,b in zip(tri,fl)];q=skia.Path();q.addPoly([P2(*u) for u in pt],True);c.drawPath(q,tin(ESC,1,40));co=tuple(int(mix(a,b,kc)) for a,b in zip((255,206,30),(38,34,48)));c.drawPath(q,tin(co));k<.5 and c.drawPath(q,tin(ESC,(1-k*2),14))
    if k>.4:c.save();c.clipPath(q,True);[c.drawPath(seg((-262+u*600,-300),(-262+u*600+16,160)),tin(BRA,.10*k,26)) for u in(.25,.52,.8)];c.restore()
    cc=tuple(int(mix(a,b,kc)) for a,b in zip(ESC,(236,230,214)));caveira_(c,mix(0,38,k),mix(60,-74+onda(.5),k),mix(1.45,1.35,k),cc,co);c.restore();vinheta(T.a,.35);corte(T,t,0,60,.1)
def caveira_(c,x,y,e,cor,fu):
    c.save();c.translate(x,y);c.scale(e,e)
    for a in(-32,32):
        c.save();c.translate(0,58);c.rotate(a);p=tin(cor,1,18);p.setStrokeCap(skia.Paint.kRound_Cap);c.drawLine(-88,0,88,0,p);[c.drawCircle(s*94,k*10,13,tin(cor)) for s in(-1,1) for k in(-1,1)];c.restore()
    h=une(oval(0,-20,64,60),oval(0,36,38,30));c.drawPath(h,tin(fu,1,14));c.drawPath(h,tin(cor));[c.drawOval(skia.Rect.MakeLTRB(s*26-18,-32,s*26+18,8),tin(fu)) for s in(-1,1)];n=skia.Path();n.addPoly([P2(0,6),P2(-9,22),P2(9,22)],True);c.drawPath(n,tin(fu));[c.drawLine(k,42,k,64,tin(fu,1,5)) for k in(-14,0,14)];c.restore()
_T=[(285.16,c_titulo),(287.22,c_obra),(289.66,c_perfura),(290.60,c_proibido),(293.56,c_mapa),(294.88,c_torre),(296.92,c_rocha),(298.60,c_licenca),(301.94,c_lixo),(303.44,c_guardar),(305.16,c_nome),(307.34,c_problema),(309.54,c_cem),(312.26,c_piramides),(313.42,c_regua),(315.78,c_linguas),(318.50,c_avisa),(321.66,c_eua),(325.24,c_longe),(327.02,c_pedra),(331.44,c_pedra2),(333.86,c_tesouro),(338.52,c_espinhos),(342.40,c_religiao),(345.44,c_passa),(348.16,c_melhor),(350.14,c_gatos),(351.72,c_muda),(355.18,c_lendas),(358.18,c_mudou),(360.00,c_corre),(360.98,c_juro),(362.68,c_musica),(364.54,c_finlandia),(366.66,c_caminho),(369.52,c_fechar),(373.60,c_esquecer),(376.10,c_pensa),(381.10,c_pirata),(384.30,c_vira),(387.30,None)]
CENAS=[(a,_T[i+1][0],f) for i,(a,f) in enumerate(_T[:-1])]
