"""Caso 2: o abraço (417,90 a 520,20)."""
from pecas5 import *
from q3 import luzinha,_cor
from q4 import _corpo_so,balao_
import q4
PELO=(196,140,84);CLA=(238,214,178);ESCP=(92,56,40)
def _osso(c,J,w,cor,contorno=True):
    q=skia.Path();q.moveTo(*J[0]);q.quadTo(*J[1],*J[2])
    for W_,co in(((w+34,BRA),(w+18,ESC),(w,cor)) if contorno else((w,cor),)):p=tin(co,1,W_);p.setStrokeCap(skia.Paint.kRound_Cap);c.drawPath(q,p)
    return q
def _maoL(c,x,y,a,cor=(222,170,140)):
    """mãozinha de lóris: quatro dedos e o polegar bem aberto"""
    c.save();c.translate(x,y);c.rotate(a)
    for w,co in((30,BRA),(22,ESC),(12,cor)):
        for dx,dy in((-34,-30),(-14,-48),(12,-48),(32,-32),(44,2)):p=tin(co,1,w);p.setStrokeCap(skia.Paint.kRound_Cap);c.drawLine(0,0,dx,dy,p)
    c.drawCircle(0,0,19,tin(cor));c.restore()
def lorisv(c,x,y,e,g,br=0.,medo=0.,olha=(0,0),pisca=0.,sil=None,lingua=0.,vira=0.,sem=0,brilho=0.):
    """nosso lóris desenhado, sentado num galho. br 0..1 levanta os braços; medo 0..1 encolhe a pupila e franze"""
    c.save();c.translate(x,y);c.rotate(vira);c.scale(e,e);tr=medo*3*math.sin(g*40);c.translate(tr,0);P_=PELO;C_=CLA
    if sil:P_=C_=sil
    corpo=skia.Path();corpo.moveTo(-120,-20);corpo.cubicTo(-190,-150,-150,-300,-70,-350);corpo.lineTo(70,-350);corpo.cubicTo(150,-300,190,-150,120,-20);corpo.quadTo(0,40,-120,-20);corpo.close()
    pe=skia.Op(M.oval(-96,-10,64,34),M.oval(96,-10,64,34),skia.PathOp.kUnion_PathOp);o=skia.Op(corpo,pe,skia.PathOp.kUnion_PathOp);c.drawPath(o,tin(BRA,1,34));c.drawPath(o,tin(ESC,1,18));c.drawPath(o,tin(P_))
    if not sil:c.drawPath(M.oval(0,-160,84,130),tin(C_))
    S=[]
    for s in(-1,1):
        b=suave(br);ho=(s*mix(66,176,b),mix(-120,-640,b)+10*math.sin(g*6+s)*b);co_=(s*mix(178,220,b),mix(-190,-360,b));J=[(s*104,-300),co_,ho];S.append(J)
        if s!=sem:_osso(c,J,50,P_);_maoL(c,ho[0],ho[1],mix(180+20*s,12*s,b),(222,170,140) if not sil else sil)
    hx,hy=0,-450;c.save();c.translate(hx,hy);c.rotate(3*math.sin(g*1.7)*(1-medo)+(14 if lingua else 0));cab=skia.Path();cab.moveTo(-186,10);cab.cubicTo(-196,-120,-110,-176,0,-176);cab.cubicTo(110,-176,196,-120,186,10);cab.cubicTo(170,110,80,140,0,140);cab.cubicTo(-80,140,-170,110,-186,10);cab.close();o=cab
    for s in(-1,1):o=skia.Op(o,M.oval(s*158,-126,44,50),skia.PathOp.kUnion_PathOp)
    c.drawPath(o,tin(BRA,1,34));c.drawPath(o,tin(ESC,1,18));c.drawPath(o,tin(P_))
    if not sil:
        for s in(-1,1):c.drawPath(M.oval(s*160,-128,24,30),tin((150,90,72)))
        c.save();c.clipPath(cab,True);c.drawPath(M.oval(0,92,128,76),tin(C_));f=skia.Path();f.addPoly([P2(-22,-180),P2(22,-180),P2(15,60),P2(-15,60)],True);c.drawPath(f,tin(C_))
        for s in(-1,1):c.save();c.translate(s*84,-6);c.rotate(s*-22);c.drawPath(M.oval(0,0,72,88),tin(ESCP));c.restore()
        c.restore()
        for s in(-1,1):
            X=s*82;R=58;c.drawCircle(X,0,R+7,tin(ESC))
            if pisca>.6:c.drawCircle(X,0,R,tin(PELO));c.drawArc(skia.Rect.MakeLTRB(X-40,-20,X+40,30),0,180,False,tin(ESC,1,9));continue
            c.drawCircle(X,0,R,tin((196,116,40)));pu=mix(43,17,medo);px,py=X+olha[0]*12,olha[1]*12;c.drawCircle(px,py,pu,tin(ESC));c.drawCircle(px-pu*.36,py-pu*.42,max(8,pu*.30),tin(BRA));c.drawCircle(px+pu*.34,py+pu*.4,max(4,pu*.14),tin(BRA,.8))
            medo>.3 and c.drawLine(X-s*52,-94+24*0,X+s*44,-72-0*medo,tin(ESC,1,11))
        n=skia.Path();n.moveTo(-26,64);n.quadTo(0,52,26,64);n.quadTo(16,92,0,94);n.quadTo(-16,92,-26,64);n.close();c.drawPath(n,tin((60,36,40)));c.drawCircle(-9,68,6,tin(BRA,.6))
        q=skia.Path()
        if medo>.4:q.moveTo(-34,122);q.quadTo(-17,108,0,120);q.quadTo(17,108,34,122)
        else:q.moveTo(-30,106);q.quadTo(0,126,30,106)
        c.drawPath(q,tin(ESC,1,8))
    if sil and brilho>0:# olhos que devolvem a luz da lanterna
        for s in(-1,1):halo(c,s*82,0,150*brilho,(255,150,40),.8);c.drawCircle(s*82,0,50*brilho,tin((255,176,60)));c.drawCircle(s*82,0,30*brilho,tin((255,232,170)));c.drawCircle(s*82,0,13,tin(ESC))
    c.restore();c.restore()
def _ramo(c,y,g,cor=(120,78,48)):
    q=skia.Path();q.moveTo(-20,y+14);q.cubicTo(500,y-26,1300,y+34,W+20,y-10)
    for w,co in((86,ESC),(66,cor)):c.drawPath(q,tin(co,1,w))
    for i in range(16):x=60+i*124;c.drawLine(x,y-8+10*math.sin(i*2),x+60,y-6+10*math.sin(i*2),tin(ESC,.5,5))
def _coras(c,g,n=8,a=1.,x0=200,x1=1720):
    for i in range(n):u=(g*.3+i/n)%1;x=x0+(x1-x0)*((i*.381)%1);_cor(c,x+30*math.sin(g*2+i),1100-1100*u,(1.+.5*(i%3))*min(1,u*8),a*(1-u*.7))
def titulo2(T,t,g):palco(T,g,'verm');titulo(T,t,2,'O ABRAÇO')
def avisei(T,t,g):lento(T,'lo_olha',t,.2,.75,1.04,1.18,d=2.1,cx=.75,cy=.45,wb=LOR);c=T.c;_coras(c,g,7,.95,80,900);letreiro(c,'EU AVISEI',480,900,190,(255,150,190),t=t-.12,rot=-4)
def _fone(c,x,y,e,rot,dentro,g,n='',t=9):
    """celular em pé, com um vídeo dentro"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);q=skia.Rect.MakeLTRB(-250,-460,250,460);c.drawRoundRect(q.makeOffset(14,20),64,64,tin(ESC,.45));c.drawRoundRect(q.makeOutset(10,10),70,70,tin(BRA));c.drawRoundRect(q,62,62,tin(ESC));te=skia.Rect.MakeLTRB(-226,-430,226,430);c.save();c.clipRRect(skia.RRect.MakeRectXY(te,42,42),True);dentro(c);c.restore()
    for i,(s,co) in enumerate((('cor',(255,80,120)),('balao',BRA),('seta',BRA))):
        yy=60+i*110
        if s=='cor':_cor(c,180,yy,1.15+.12*max(0,math.sin(g*8)))
        elif s=='balao':
            b=skia.Op(M.oval(180,yy,36,30),_tri((158,yy+20),(150,yy+48),(184,yy+26)),skia.PathOp.kUnion_PathOp);c.drawPath(b,tin(ESC,1,14));c.drawPath(b,tin(BRA))
        else:b=_tri((146,yy+30),(146,yy-30),(216,yy));c.drawPath(b,tin(ESC,1,14));c.drawPath(b,tin(BRA))
    c.drawRoundRect(skia.Rect.MakeLTRB(-60,-448,60,-420),14,14,tin(ESC))
    n and letreiro(c,n,-20,380,92,BRA,t=t,rot=0);c.restore()
def _tri(*P):q=skia.Path();q.addPoly([P2(*p) for p in P],True);return q
def _dentro(g,br,medo=0.,cor=((255,190,214),(255,140,180)),mao=False):
    def f(c):
        c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,-430),P2(0,430)],[skia.Color(*cor[0]),skia.Color(*cor[1])])));lorisv(c,-20,330,.80,g,br=br,medo=medo)
    return f
def fone1(T,t,g):# você já deve ter visto um vídeo desses
    palco(T,g,'roxo');c=T.c;br=.5+.5*math.sin(g*3.2);br=br if t>3.3 else suave(r(t,2.9,3.3))*br;P=ator('fone2',4.0,[(0,dict(NEUTRO,vira=.8,ox=1,te='segura',td='segura',mex=-60,mey=20,mer=30,mdx=50,mdy=20,mdr=-30,se=-10,sd=-10)),(1.4,dict(se=-16,sd=-16,crot=6,boca=.25)),(2.6,dict(crot=-4,boca=.1))],[],semente=51,pisca=True)
    desenha(c,P(t),440,1040,1.0);_fone(c,1270,560,1.02*volta(r(t,0,.4),1.2),4+2*math.sin(g*1.2),_dentro(g,br),g);_coras(c,g,5,.9*r(t,.6,1),1500,1880);fim_(T,t)
def fone2(T,t,g):# levanta os bracinhos, como quem pede mais
    ceu_(T,(255,190,214),(255,132,172));c=T.c;c.save();c.translate(W/2,600);c.rotate(g*8)
    for i in range(14):a=i*2*math.pi/14;c.drawPath(_tri((0,0),(1500*math.cos(a),1500*math.sin(a)),(1500*math.cos(a+.22),1500*math.sin(a+.22))),tin(BRA,.14))
    c.restore();_ramo(c,960,g);lorisv(c,W/2,950,1.12,g,br=suave(r(t,.35,.95)),olha=(.3*math.sin(g*2),-.3),pisca=1 if 1.9<t<2.05 else 0);_coras(c,g,9,.95);balao_(c,1500,300,230,130,1180,470,'MAIS!',t-1.55,130);fim_(T,t,.25)
def fone3(T,t,g):
    palco(T,g,'roxo');c=T.c;n=int(1000000*suave(r(t,.0,1.5)));_fone(c,560,560,1.02,-5,_dentro(g,.5+.5*math.sin(g*3.2)),g);letreiro(c,('+ DE 1' if n>=1000000 else f'{n:,}'.replace(',','.')),1330,430,250 if n>=1000000 else 200,t=9,rot=-3);n>=1000000 and letreiro(c,'MILHÃO',1330,650,250,t=t-1.5,rot=-3);letreiro(c,'DE VISUALIZAÇÕES',1330,850,110,BRA,t=t-.2,rot=-3);fim_(T,t)
def naocar(T,t,g):# ele não está pedindo carinho: a cor vai embora
    k=suave(r(t,.9,2.2));lento(T,'lo_rosto3',t,2.2,.55,1.05,1.32,d=2.8,cx=.55,cy=.5,wb=LOR,cor=.12-.85*k,brilho=1-.25*k);t>.75 and placa(T.c,'NÃO É CARINHO',470,930,130,t-1.05,cor=BRA,rot=-3,sem=4)
def apavorado(T,t,g):# a música para; os olhos dele
    j=1.3*(1-r(t,.5,2.2));foto(T,'loris_r',t,.52,.42,1.75,2.25,2.9,cy1=.44,vin=.85,cred=False,dx=2*j*math.sin(g*47),dy=2*j*math.cos(g*43),brilho=.86);g_=T.a[...,:3].astype(np.float32);y=g_.mean(2,keepdims=True);T.a[...,:3]=(y+(g_-y)*.22).clip(0,255).astype(np.uint8);credito(T.c,CR['lo_rosto2'],t+.05);letreiro(T.c,'APAVORADO',W/2,975,170,(255,84,84),t=t-1.15,rot=-2)
def _vidro(c,x,y,e,cor,nome,t,nv=.6,g=0.):
    if t<=0:return
    k=elast(t,2.6,7);c.save();c.translate(x,y);c.scale(e*k,e*k);q=skia.Path();q.moveTo(-34,-190);q.lineTo(-34,-90);q.lineTo(-120,80);q.quadTo(-130,120,-84,120);q.lineTo(84,120);q.quadTo(130,120,120,80);q.lineTo(34,-90);q.lineTo(34,-190);q.close();c.drawPath(q,tin(BRA,1,30));c.drawPath(q,tin(ESC,1,18));c.drawPath(q,tin((214,232,250)));c.save();c.clipPath(q,True);yy=120-260*nv;l=skia.Path();l.moveTo(-140,130)
    for i in range(15):l.lineTo(-140+i*20,yy+6*math.sin(i+g*6))
    l.lineTo(140,130);l.close();c.drawPath(l,tin(cor));c.restore();c.drawRoundRect(skia.Rect.MakeLTRB(-50,-212,50,-182),10,10,tin(ESC));c.drawLine(-76,70,-50,16,tin(BRA,.85,11));c.restore();letreiro(c,nome,x,y+e*230,86*e,BRA,t=t-.1,rot=0)
def raiox(T,t,g):# 439.95 -> 448.75 : a glândula no braço, a lambida, a saliva, o veneno
    fundorx(T,g);c=T.c;x,y,e=600,1000,1.18;b=suave(r(t,2.55,3.2));lam=r(t,3.3,3.5)
    cm=skia.ColorFilters.Matrix([.10,.10,.08,0,.06,.20,.22,.14,0,.12,.40,.40,.34,0,.24,0,0,0,1,0]);la=skia.Paint();la.setColorFilter(cm);c.saveLayer(None,la);lorisv(c,x,y,e,g,br=.0,olha=(-.8*b,.1),sem=-1);c.restore()
    # o braço direito (nosso lado esquerdo) sobe até a boca
    Ja=[(-104,-300),(mix(-178,-300,b),mix(-190,-330,b)),(mix(-66,-96,b),mix(-120,-560,b))];pt=lambda p:(x+p[0]*e,y+p[1]*e);J=[pt(p) for p in Ja]
    for w,co in((96,BRA),(80,ESC),(60,(34,74,140))):q=skia.Path();q.moveTo(*J[0]);q.quadTo(*J[1],*J[2]);p=tin(co,1,w);p.setStrokeCap(skia.Paint.kRound_Cap);c.drawPath(q,p)
    _maoL(c,J[2][0],J[2][1],mix(180,20,b),(70,120,190));gl=noponto(q,.52);k=sai(r(t,.45,.9));pu=1+.12*math.sin(g*7)
    if k>0:halo(c,gl.x(),gl.y(),190*k*pu,(255,210,60),.9);c.drawPath(M.oval(gl.x(),gl.y(),40*k,24*k),tin(ESC));c.drawPath(M.oval(gl.x(),gl.y(),32*k,17*k),tin(AMAR))
    if t<2.5:placa(c,'GLÂNDULA',1330,420,170,t-.6,rot=-3,sem=3,alvo=(gl.x(),gl.y()))
    if lam>0:# a língua passa na glândula
        bo=(x+0,y-346*e);l=.5+.5*math.sin((t-3.3)*9);tx,ty=mix(bo[0]-40,gl.x()+18,lam*l),mix(bo[1]+10,gl.y()-12,lam*l);q=skia.Path();q.moveTo(bo[0]-6,bo[1]);q.quadTo((bo[0]+tx)/2,(bo[1]+ty)/2+34,tx,ty)
        for w,co in((40,ESC),(26,(255,120,140))):p=tin(co,1,w);p.setStrokeCap(skia.Paint.kRound_Cap);c.drawPath(q,p)
    if t>2.6:
        _vidro(c,1130,430,.92,(255,206,60),'GLÂNDULA',t-2.75,.45,g);letreiro(c,'+',1300,470,170,BRA,t=t-4.6,rot=0);_vidro(c,1470,430,.92,(150,220,255),'SALIVA',t-4.75,.45,g)
        if t>6.5:letreiro(c,'= VENENO',1330,880,250,VERDE,t=t-6.75,rot=-3)
    fim_(T,t,.55)
def pente(T,t,g):# 448.75 -> 453.9 : dentes finos como um pente; o veneno sobe por eles sozinho
    fundorx(T,g,(30,22,86));c=T.c;z=1+.04*t;c.save();c.translate(W/2,560);c.scale(z,z);c.translate(-W/2,-560);gm=skia.Path();gm.moveTo(380,900);gm.quadTo(960,760,1540,900);gm.lineTo(1540,1130);gm.lineTo(380,1130);gm.close();k=suave(r(t,2.6,4.4));up=[]
    for i in range(6):
        x=610+i*140;a=(i-2.5)*2.4;c.save();c.translate(x,860);c.rotate(a);u=volta(r(t,.05+i*.07,.35+i*.07),1.3);c.scale(1,u);d=skia.Path();d.moveTo(-50,40);d.lineTo(-38,-470);d.quadTo(0,-560,38,-470);d.lineTo(50,40);d.close();c.drawPath(d,tin(BRA,1,30));c.drawPath(d,tin(ESC,1,17));c.drawPath(d,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(-46,0),P2(46,0)],[skia.Color(255,255,250),skia.Color(206,206,226)])));c.restore()
    c.drawPath(gm,tin(ESC,1,18));c.drawPath(gm,tin((236,110,130)))
    for i in range(5):# o líquido sobe nos vãos
        x=680+i*140;kk=lim(k*1.25-abs(i-2)*.08);h=470*kk
        if h>4:
            q=skia.Rect.MakeLTRB(x-17,850-h,x+17,860);p=tin((90,255,120),.55,16);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,16));c.drawRoundRect(q,17,17,p);c.drawRoundRect(q,17,17,tin((70,225,110)));c.drawRoundRect(skia.Rect.MakeLTRB(x-9,856-h,x-2,840),4,4,tin(BRA,.6))
            for j in range(3):u=(g*.8+j/3+i*.2)%1;c.drawCircle(x+4,850-h*u,6,tin(BRA,.7))
    c.restore();t<2.6 and placa(c,'DENTES EM PENTE',W/2,170,140,t-.5,rot=-2,sem=3);t>=2.6 and placa(c,'O VENENO SOBE SOZINHO',W/2,170,130,t-2.75,cor=VERDE,rot=-2,sem=5);fim_(T,t,.55)
def borneu(T,t,g):mapa(T,t,(60,5),(114.5,2.5),420,840,{'Malaysia','Indonesia','Brunei'},'BORNÉU',sub='2012',ini=.02,dur=1.0,tl=.8,lx=1380,ly=300,tam=150)
def bracos(T,t,g):# na mata: a sombra dele contra a lanterna levanta os braços
    c=T.c;ceu_(T,(16,40,44),(4,10,16));R=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(W/2,480),760,[skia.Color(240,250,214),skia.Color(110,170,150,190),skia.Color(10,24,30,0)],[0,.42,1]));c.drawCircle(W/2,480,760,R);folhas(c,g,8,cor=((10,30,26),(14,38,30),(8,24,20)));_ramo(c,950,g,(16,20,22));lorisv(c,W/2,940,1.12,g,br=suave(r(t,.25,.85)),sil=(14,16,22),brilho=1);fim_(T,t,.7)
def morde(T,t,g):# 467.0 -> 471.45 : e morde; quase trinta segundos
    u=t-.95;c=T.c;ceu_(T,(70,16,34) if u>0 else (24,60,60),(14,6,16));R=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(900,560),820,[skia.Color(255,226,190) if u>0 else skia.Color(226,244,214),skia.Color(170,60,60,170) if u>0 else skia.Color(90,150,130,170),skia.Color(10,10,20,0)],[0,.45,1]));c.drawCircle(900,560,820,R);k=entra(r(t,.55,.95));j=4*math.sin(g*44)*(u>0);xh=mix(1420,960,k)
    q=skia.Path();SI=(16,12,22)# mão em sombra, com o indicador esticado
    for a,b,w0,w1 in(((-80,820),(330,700),92,74),((330,700),(520,690),84,70),((520,660),(800,600),31,25),((520,716),(640,742),31,28),((500,760),(610,790),30,27),((470,790),(570,830),27,24),((400,640),(520,560),32,26)):o=M.capsula(a,b,w0,w1);q=skia.Op(q,o,skia.PathOp.kUnion_PathOp)
    c.save();c.translate(j,0);c.drawPath(q,tin(BRA,1,14));c.drawPath(q,tin((52,30,46)));_ramo(c,1010,g,(16,12,22));lorisv(c,xh,1000,.98,g,br=mix(1,.25,k),sil=SI,vira=-5*k,brilho=1);c.restore()
    if u>0:
        if u<.1:flash(T.a,.9-u*8)
        x,y=826,640
        for i in range(9):a=i*2*math.pi/9;kk=sai(r(u,0,.14))*(1-r(u,.4,.8));kk>0 and c.drawLine(x+60*math.cos(a),y+60*math.sin(a),x+(60+130*kk)*math.cos(a),y+(60+130*kk)*math.sin(a),tin((255,240,120),kk,13))
        crono(c,30*suave(r(u,.55,2.7)),u-.45,g,330,180,1.35,uni='SEG',cor=(255,120,110));u>1.6 and placa(c,'NÃO SOLTA',1500,900,140,u-1.7,cor=(255,120,110),rot=3,sem=5)
    treme_(T,t,.95,22,.4);vinheta(T.a,.65)
Z2=dict(boca=((5,-158,8),),orelha=((-13,-167,7),),pe=((-14,-4,11),),rosto=((0,-164,19),),peito=((0,-122,24),),garganta=((0,-146,8),))
q4._ZON.update(Z2)
def _mata(T,t,g,esc,ss=0.):lento(T,'riachomata',t,ss,.5,1.1,1.2,d=5,brilho=.50-esc,cor=-.45,vin=.8)
def sint(T,t,g):# 471.45 -> 482.45 : 2 min, meia hora, 1 hora
    _mata(T,t,g,.0);c=T.c;X=420;t2,t3=4.75,7.6;Z=[('boca',2.5),('orelha',3.0),('pe',3.55)]
    if t>t2:Z=[('boca',-9),('orelha',-9),('pe',-9),('rosto',t2+1.05)]
    if t>t3:Z=[('rosto',-9),('pe',-9),('garganta',t3+1.15),('peito',t3+1.7)]
    q4._corpo(c,t,g,Z,x=X);mi=mix(0,2,suave(r(t,.1,.6))) if t<t2 else mix(2,30,suave(r(t,t2,t2+.5)))
    if t<t3:crono(c,mi,t,g,1290,250,1.7,cor=CIANO if t<t2 else (255,190,90))
    else:crono(c,1,t-t3,g,1290,250,1.7,uni='HORA',cor=(255,90,90))
    if t<t2:placa(c,'FORMIGAMENTO',1290,620,150,t-1.5,rot=-3,sem=3);letreiro(c,'MANDÍBULA, ORELHA E PÉ',1290,830,96,BRA,t=t-2.5,rot=-2)
    elif t<t3:placa(c,'ROSTO INCHANDO',1290,640,150,t-t2-1.1,cor=(255,190,90),rot=-3,sem=4)
    else:placa(c,'FALTA AR',1290,600,170,t-t3-1.15,cor=(255,120,110),rot=-3,sem=5);placa(c,'DOR NO PEITO',1290,820,130,t-t3-1.9,cor=(255,120,110),rot=2,sem=6)
    for a in(0,t2,t3):corte(T,t-a,0,60,.08) if 0<=t-a<.2 else 0
def morrido(T,t,g):
    lento(T,'amazonia',t,1.0,.5,1.05,1.15,d=3,brilho=.85,cor=-.5,vin=.75);letreiro(T.c,'"PODIA TER MORRIDO"',W/2,560,190,BRA,t=t-.25,rot=-2)
def cortam(T,t,g):# cortam os dentes dele
    c=T.c;c.drawPaint(tin((22,10,20)));halo(c,W/2,560,900,(150,40,50),.5);u=t-.85;gm=skia.Path();gm.moveTo(480,860);gm.quadTo(960,740,1440,860);gm.lineTo(1440,1130);gm.lineTo(480,1130);gm.close()
    for i in range(6):
        x=690+i*108;c.save();c.translate(x,820);c.rotate((i-2.5)*2.4);d=skia.Path();d.moveTo(-40,40);d.lineTo(-30,-340);d.quadTo(0,-410,30,-340);d.lineTo(40,40);d.close();base_=skia.Path();base_.addRect(skia.Rect.MakeLTRB(-60,-70,60,60));a=skia.Op(d,base_,skia.PathOp.kIntersect_PathOp);b=skia.Op(d,base_,skia.PathOp.kDifference_PathOp);ui=max(0,u-i*.09)
        for pth,cai in((b,1),(a,0)):
            c.save();cai and ui>0 and (c.translate(40*(i-2.5)*ui,900*ui*ui-120*ui),c.rotate(80*ui*(1 if i%2 else -1)));c.drawPath(pth,tin(ESC,1,17));c.drawPath(pth,tin((236,232,240)));c.restore()
        c.restore()
    c.drawPath(gm,tin(ESC,1,18));c.drawPath(gm,tin((190,80,100)));u>0 and u<.09 and flash(T.a,.7);treme_(T,t,.85,16,.35);fim_(T,t,.75)
def luzforte(T,t,g):# a luz forte machuca quem nasceu para o escuro
    k=suave(r(t,.1,1.3));lento(T,'lo_rosto',t,.5,.55,1.12,1.3,d=3,cx=.72,cy=.45,wb=LOR,brilho=.55+1.25*k,vin=.3);c=T.c;halo(c,1500,120,1500,(255,250,226),.85*k);x,y=330,360;c.drawCircle(x,y,190,tin(ESC,1,76));c.drawCircle(x,y,190,tin((255,252,236),1,52));halo(c,x,y,620,(255,248,214),.8*k*(.92+.08*math.sin(g*30)));q=skia.Rect.MakeLTRB(x-14,y+216,x+14,H+20);c.drawRect(q.makeOutset(10,0),tin(ESC));c.drawRect(q,tin((190,190,206)));t>1.2 and placa(c,'MACHUCA OS OLHOS',1330,940,120,t-2.6,cor=(255,120,110),rot=-2,sem=4)
def tela(T,t,g):# se um dia aparecer um desses na sua tela
    palco(T,g,'azul');c=T.c;m=suave(r(t,2.6,3.6));P=ator('tela2',4.9,[(0,dict(NEUTRO,vira=-.8,ox=-1,te='segura',mex=-90,mey=0,mer=-20,td='aberta',mdx=90,mdy=90,mdr=140)),(2.6,dict(se=10,sd=10,boca=.1,crot=-5)),(3.4,dict(se=14,sd=14,abe=.8,abd=.8))],[],semente=52,pisca=True)
    cz=lambda a,b:tuple(int(mix(i,j,m)) for i,j in zip(a,b));_fone(c,640,560,1.04,-4,_dentro(g,suave(r(t,1.7,2.4)),m,(cz((255,190,214),(120,130,170)),cz((255,140,180),(60,66,110)))),g);desenha(c,P(t),1420,1040,1.0);fim_(T,t)
def paraa(T,t,g):# ele está dizendo: PARA
    k=r(t,2.35,2.45);foto(T,'loris_r',t,.52,.44,1.30,1.75,3.8,vin=.8,cred=False,brilho=.95-.30*k);credito(T.c,CR['lo_rosto2'],t+.05);letreiro(T.c,'PARA.',400,640,300,BRA,t=t-2.38,rot=0)
def amanhece(T,t,g):# o escuro da mata clareia e aparece um tronco
    from cenas4 import musgo
    k=suave(r(t,.2,2.2));musgo(T,t,g,.16,.10,1.12,1.02,2.6,cred=False,brilho=.10+.85*k);T.a[...,:3]=(T.a[...,:3]*np.float32([mix(.62,1,k),mix(.76,1,k),mix(1.2,1,k)])).clip(0,255).astype(np.uint8);fcred(T.c,'lonomia17',t)
CENAS=cenas_([(417.9,titulo2),(419.2,avisei),(421.3,RL('lo_bambu',.05,.7,1.05,1.2,.72,.3,L_('LÓRIS LENTO',470,900,170,.18),d=1.6,wb=(2.0,1.95,2.4),brilho=1.1)),(422.7,fone1),(426.0,fone2),(429.25,fone3),(432.0,naocar),(434.7,apavorado),(437.5,RL('lo_maos',.2,.7,1.15,1.45,.72,.5,O_(.50,.45,190,250,1.0,rot=-20),d=2.6,wb=LOR,brilho=1.25)),(439.95,raiox),(448.75,pente),(453.9,RL('lo_galho2',.0,.42,1.04,1.18,.4,.4,S_('ÚNICO PRIMATA VENENOSO',W/2,900,1.25,(255,60,64),-3,140),d=4,wb=LOR)),(458.05,borneu),(459.95,IL('matanoite',.42,.55,1.05,1.22,P_('GEORGE MADANI',470,150,110,.15,sub='biólogo',ate=2.2),cx1=.58,cy1=.42,d=4.8)),(464.95,bracos),(467.0,morde),(471.45,sint),(482.45,IL('postinho',.52,.45,1.06,1.30,cy1=.36,d=3)),(485.4,IL('seringa',.45,.45,1.06,1.2,P_('ADRENALINA',1380,900,150,.35,rot=-3),d=2.8)),(488.2,morrido),(491.1,RL('lo_caixa',2.2,.5,1.08,1.2,.35,.4,d=2,wb=LOR,brilho=.72)),(493.1,IL('gaiola',.52,.60,1.15,1.62,cx1=.58,cy1=.66,d=2.7)),(495.8,cortam),(497.9,RL('lo_luva',.0,.5,1.25,1.4,.72,.45,E_(.8,1.7,.75),d=1.8,wb=LOR,cor=-.5)),(499.6,luzforte),(503.75,RL('lo_bambu2',.0,.25,1.05,1.12,.6,.4,d=2,wb=(2.0,1.95,2.4))),(505.7,RL('lo_perfil',.0,.5,1.05,1.2,.2,.4,S_('TODAS AMEAÇADAS',1330,860,1.35,(255,60,64),-5,130),d=3.6,wb=LOR,brilho=.74)),(509.4,tela),(514.1,paraa),(517.9,amanhece),(520.2,None)])
