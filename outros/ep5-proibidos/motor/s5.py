"""Caso 5: Okinoshima (t = tempo dentro da cena; g = tempo da narração)."""
from pec5 import *
def c_titulo(T,t,g):palco(T,g,'roxo');titulo(T,t,5,'BICO CALADO');abre_preto(T,t,.12)
def c_mapa(T,t,g):# okinoshima, no japão
    on=mapa(T,t,(-34,20),(130.1,35.2),420,2100,{'Japan':1},ini=.0,dur=.95);x,y,z=on(130.10,34.24);c=T.c
    if t>.62:
        u=t-.62;p=.5+.5*math.sin(u*9);c.drawCircle(x,y,34+26*p,tin(AMAR,.6*(1-p),8));c.drawCircle(x,y,20,tin(ESC));c.drawCircle(x,y,13,tin((255,84,50)));placa(c,'OKINOSHIMA',470,850,150,u-.02,rot=-3,sem=5,alvo=(x-18,y+14));letreiro(c,'JAPÃO',1480,300,170,BRA,t=t-.72,rot=2)
def sacer(c,x,y,e):
    """sacerdote em pé, túnica branca e chapéu preto; y = pés"""
    c.save();c.translate(x,y);c.scale(e,e);t_=skia.Path();t_.moveTo(-34,-130);t_.lineTo(-58,0);t_.lineTo(58,0);t_.lineTo(34,-130);t_.close();m=une(grosso(seg((-30,-112),(-58,-60)),30),grosso(seg((30,-112),(58,-60)),30));cab=oval(0,-160,33,37);go=skia.Path();go.addRoundRect(skia.Rect.MakeLTRB(-25,-222,25,-178),12,12);u=une(t_,m,cab,go,oval(-15,0,17,8),oval(15,0,17,8));c.drawPath(u,tin(ESC,1,16));c.drawPath(u,tin((40,34,52)));c.drawPath(une(t_,m),tin((248,248,252)));c.drawPath(cab,tin((240,196,158)));c.drawPath(go,tin((34,28,44)))
    for l in(-1,1):c.drawCircle(l*11,-160,4.5,tin(ESC))
    c.drawPath(seg((-9,-143),(0,-140),(9,-143)),tin(ESC,1,4));c.drawPath(seg((-20,-126),(0,-92),(20,-126)),tin((190,196,214),1,6));c.drawLine(0,-92,0,-6,tin((190,196,214),1,5));c.restore()
def c_uma(T,t,g):# aqui mora uma pessoa só
    m=fot(T,'okisat',t,.50,.50,1.2,3.0,2.2,.535,.50);c=T.c;x,y=m(.545,.50)
    u=t-1.0
    if u>0:
        p=(u*1.6)%1;c.drawCircle(x,y-30,40+90*p,tin(AMAR,1-p,9));k=elast(u,3,8);sacer(c,x,y+60,1.25*k)
        letreiro(c,'POPULAÇÃO: 1',W/2,960,180,BRA,t=u-.10,rot=-2)
def c_sacerdote(T,t,g):# um sacerdote. ele fica dez dias
    m=img4(T,'o_sacerdote',t,.5,.55,1.04,1.24,2.4,cx1=.5,cy1=.5);u=t-1.05;n=1+min(9,int(max(0,u)/.075))
    folhinha(T.c,str(n),1600,330,1.05,u,sub='DIA',rot=4)
def _bote(c,x,y,e,g,vira=1,sem=0):
    """barco pequeno com uma pessoa de túnica branca, de lado"""
    c.save();c.translate(x,y+5*math.sin(g*3+sem));c.rotate(2.5*math.sin(g*2.4+sem));c.scale(e*vira,e);r_=skia.Path();r_.addRoundRect(skia.Rect.MakeLTRB(-44,-150,40,-10),30,30);cab=oval(4,-182,34,38);go=skia.Path();go.addRoundRect(skia.Rect.MakeLTRB(-26,-236,30,-196),12,12);br=grosso(seg((16,-118),(70,-74)),24);u=une(r_,cab,go,br);c.drawPath(u,tin(ESC,1,18));c.drawPath(une(r_,br),tin((248,248,252)));c.drawPath(cab,tin((240,196,158)));c.drawPath(go,tin((34,28,44)));c.drawCircle(18,-182,4.5,tin(ESC));c.drawLine(-6,-146,16,-70,tin((190,196,214),1,6))
    c.drawLine(96,-150,40,50,tin(ESC,1,20));c.drawLine(96,-150,40,50,tin((190,130,72),1,10));b=skia.Path();b.moveTo(-210,-44);b.quadTo(0,-6,230,-64);b.quadTo(196,44,120,48);b.lineTo(-130,48);b.quadTo(-190,40,-210,-44);b.close();c.drawPath(b,tin(ESC,1,20));c.drawPath(b,tin((168,98,52)));q=skia.Path();q.moveTo(-196,-14);q.quadTo(0,22,208,-26);c.drawPath(q,tin((116,62,30),1,9));c.restore()
    for i in(-1,0,1):c.drawLine(x-150*e+i*70*e,y+52*e+6*math.sin(g*4+i),x+150*e+i*70*e,y+54*e-6*math.sin(g*4+i),tin(BRA,.35,6))
def c_troca(T,t,g):# vai embora, e chega outro
    m=fot(T,'okimar',t,.5,.42,1.02,1.08,2.);c=T.c;x,y=m(.55,.44)
    _bote(c,mix(700,-380,suave(r(t,-.35,1.25))),800,1.0,g,-1,0);t>.45 and _bote(c,mix(2300,1120,sai(r(t,.45,1.75))),900,1.15,g,-1,2)
    letreiro(c,'TROCA DE TURNO',W/2,215,160,BRA,t=t-.55,rot=-2)
def c_regras(T,t,g):# e as regras são estas
    filme(T,'tempestade',t,2.,1.1,1.,1.05,1.12,.6,.5,brilho=.72);tabua(T.c,W/2,520,1150,430,'','AS REGRAS',t-.02,tam=250)
def c_antes(T,t,g):# primeira: antes de pisar
    fot(T,'okib',t,.48,.42,1.05,1.5,2.4,.47,.50);tabua(T.c,W/2,860,1050,230,'1','ANTES DE PISAR',t-.04,tam=130)
def barril(c,x,y,e,rot=0):
    """barril de madeira com aros; (x,y) = meio da base"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);b=skia.Path();b.moveTo(-190,0);b.cubicTo(-250,-140,-250,-300,-190,-430);b.lineTo(190,-430);b.cubicTo(250,-300,250,-140,190,0);b.close();s=tin(ESC,.5);s.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,16));c.drawOval(skia.Rect.MakeLTRB(-240,-26,260,36),s);c.drawPath(b,tin(ESC,1,26));c.save();c.clipPath(b,True);c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(-240,0),P2(240,0)],[skia.Color(150,88,42),skia.Color(218,146,82),skia.Color(124,70,34)],[0,.42,1])))
    for i in range(-3,4):p=skia.Path();p.moveTo(i*54,0);p.cubicTo(i*70,-140,i*70,-300,i*54,-430);c.drawPath(p,tin((70,36,14),.75,7))
    for yy in(-388,-300,-130,-44):
        for w,co in((44,ESC),(30,(126,134,156))):q=skia.Path();q.moveTo(-260,yy-12);q.quadTo(0,yy+34,260,yy-12);c.drawPath(q,tin(co,1,w))
        q=skia.Path();q.moveTo(-260,yy-20);q.quadTo(0,yy+26,260,yy-20);c.drawPath(q,tin((206,212,228),.8,6))
    c.restore();c.restore()
def _areia(c,g):
    """praia desenhada, com o mar e a ilha ao fundo"""
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,620)],[skia.Color(96,150,206),skia.Color(224,236,240)])));i=skia.Path();i.moveTo(1180,560);i.cubicTo(1260,420,1340,330,1420,340);i.cubicTo(1500,330,1560,430,1640,460);i.cubicTo(1700,480,1740,530,1770,560);i.close();c.drawPath(i,tin(ESC,1,14));c.drawPath(i,tin((52,104,72)));c.drawRect(skia.Rect.MakeLTRB(0,555,W,860),skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,555),P2(0,860)],[skia.Color(30,92,140),skia.Color(70,170,196)])));c.drawLine(0,555,W,555,tin(ESC,1,9))
    for k in range(16):x=(k*211+g*26)%(W+300)-150;y=590+(k%5)*46;c.drawLine(x,y,x+90,y,tin(BRA,.45,6))
    a=skia.Path();a.moveTo(-40,H+40);a.lineTo(-40,850)
    for x in range(-40,W+80,60):a.lineTo(x,846+12*math.sin(x*.006+g*1.6))
    a.lineTo(W+40,H+40);a.close();f=skia.Path(a);f.offset(0,-16);c.drawPath(f,tin(BRA,.85));c.drawPath(a,skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,850),P2(0,H)],[skia.Color(238,212,158),skia.Color(206,168,112)])));rg=np.random.default_rng(2)
    for k in range(60):c.drawOval(skia.Rect.MakeXYWH(rg.uniform(0,W),rg.uniform(880,H),rg.uniform(6,20),rg.uniform(3,8)),tin((150,112,70),.45))
def _roupa(c,x,y,e,rot,cor=(74,94,190)):
    """quimono dobrado no ar"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);p=skia.Path();p.moveTo(-60,-120);p.lineTo(-210,-70);p.lineTo(-196,60);p.lineTo(-96,34);p.lineTo(-116,190);p.lineTo(116,190);p.lineTo(96,34);p.lineTo(196,60);p.lineTo(210,-70);p.lineTo(60,-120);p.lineTo(0,-20);p.close();c.drawPath(p,tin(ESC,1,24));c.drawPath(p,tin(cor));c.drawPath(seg((-60,-120),(26,40)),tin(BRA,1,16));c.drawPath(seg((60,-120),(-26,40)),tin(BRA,1,16));c.drawRect(skia.Rect.MakeLTRB(-104,50,104,96),tin((236,190,60)));c.drawRect(skia.Rect.MakeLTRB(-104,50,104,96),tin(ESC,1,8));c.restore()
def c_roupa(T,t,g):# tem que tirar toda a roupa : ele atrás do barril, só a cabeça e as mãos na borda
    c=T.c;_areia(c,g);N=dict(NEUTRO,te='punho',td='punho',mex=-40,mey=10,mdx=40,mdy=10)
    P=ator('c_roupa',1.5,[(0,dict(N,ox=.7,vira=.3,abe=1.1,abd=1.1,se=-10,sd=-10)),(.62,dict(N,ox=-.8,vira=-.35,abe=1.25,abd=1.25,se=-20,sd=-20,boca=.2)),(1.05,dict(N,ox=0,vira=0,abe=.8,abd=.8,se=-14,sd=-14,verm=.55,enrola=.4))],[(.1,'y',-240)],semente=8,pisca=False);X,Y=620,1040;c.save();c.clipRect(skia.Rect.MakeLTRB(0,0,W,Y-470));desenha(c,P(t),X,Y-185,.96,sombra=False);c.restore();barril(c,X,Y,1.16)
    for i,(vx,vy,w,co) in enumerate(((760,-900,300,(74,94,190)),(980,-640,-420,(214,80,90)))):
        u=t-.12-i*.22
        if u>0:_roupa(c,X+190+vx*u,Y-560+vy*u+900*u*u,.62-.1*i,w*u,co)
    letreiro(c,'TODA A ROUPA',1330,960,190,t=t-.34,rot=-3);vinheta(T.a,.35);corte(T,t,0,60,.1)
def c_gelado(T,t,g):# e entrar no mar gelado, pra se purificar : só a cabeça para fora da água
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,560)],[skia.Color(70,110,170),skia.Color(206,226,240)])));i=skia.Path();i.moveTo(1300,540);i.cubicTo(1400,360,1500,250,1610,270);i.cubicTo(1700,270,1780,400,1900,540);i.close();c.drawPath(i,tin(ESC,1,14));c.drawPath(i,tin((52,104,92)))
    tr=(5*math.sin(t*95),3*math.sin(t*83)) if t<1.45 else (0,0);k=suave(r(t,1.40,1.75))
    P=ator('c_gelado',2.9,[(0,dict(NEUTRO,abe=1.25,abd=1.25,se=-22,sd=-22,boca=.5,te='punho',td='punho')),(.6,dict(NEUTRO,abe=.5,abd=.5,se=8,sd=8,boca=.35,te='punho',td='punho')),(1.45,dict(NEUTRO,abe=.5,abd=.5,se=8,sd=8,boca=.35,te='punho',td='punho')),(1.75,dict(NEUTRO,abe=.06,abd=.06,se=-10,sd=-10,boca=0,luz=1,lampy=-24,enrola=.6,te='punho',td='punho'))],[(.05,'y',-400)],semente=12,pisca=False);X=W/2-100;Y=1165;yw=745
    c.drawRect(skia.Rect.MakeLTRB(0,540,W,yw+40),tin((40,112,160)));c.drawLine(0,540,W,540,tin(ESC,1,9))
    if k>0:halo(c,X,470,560*k,(255,240,190),.55);raios(c,X,470,16,(255,246,200),.18*k,g*12,900,260)
    c.save();c.clipRect(skia.Rect.MakeLTRB(0,0,W,yw+30));desenha(c,P(t),X+tr[0],Y+tr[1],1.12,sombra=False);c.restore();w=skia.Path();w.moveTo(-20,H+20)
    for x in range(-20,W+60,30):w.lineTo(x,yw+14*math.sin(x*.012+g*3)+7*math.sin(x*.031-g*4)-26*math.exp(-((x-X)/210)**2))
    w.lineTo(W+40,H+20);w.close();c.drawPath(w,tin(ESC,1,18));c.drawPath(w,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,yw),P2(0,H)],[skia.Color(70,176,214),skia.Color(12,52,110)])));w2=skia.Path(w);w2.offset(0,16);c.drawPath(w2,tin(BRA,.55,6))
    for j in range(2):f=(t*.6+j*.5)%1;c.drawOval(skia.Rect.MakeLTRB(X-240-260*f,yw+4-26*f,X+240+260*f,yw+44+30*f),tin(BRA,.5*(1-f),8))
    for a,b,e in((330,820,90),(1420,870,120),(760,980,70)):
        z=skia.Path();yy=b+8*math.sin(g*2+a);z.addPoly([P2(a-e,yy),P2(a-e*.5,yy-e*.6),P2(a+e*.4,yy-e*.7),P2(a+e,yy),P2(a+e*.6,yy+e*.25),P2(a-e*.6,yy+e*.25)],True);c.drawPath(z,tin(ESC,1,14));c.drawPath(z,tin((226,246,255)));c.drawLine(a-e*.5,yy-e*.6,a-e*.1,yy,tin((150,206,236),1,7))
    if t<1.5:letreiro(c,'MAR GELADO',W/2,985,200,(150,232,255),(30,110,190),t=t-.42,rot=-2)
    else:letreiro(c,'PURIFICADO',W/2,985,200,t=t-1.62,rot=-2)
    vinheta(T.a,.35);corte(T,t,0,60,.1)
def c_nada(T,t,g):# segunda: não pode levar nada embora
    filme(T,'yakushima',t,3.,2.2,1.,1.04,1.12,.4,.6,brilho=.85);tabua(T.c,W/2,500,1320,330,'2','NÃO LEVAR NADA',t-.10,tam=165)
def _galho(c):
    for w,co in((40,ESC),(22,(140,88,46))):
        for p in(seg((-120,60),(110,-60)),seg((-20,8),(20,-92)),seg((40,-24),(96,30))):c.drawPath(p,tin(co,1,w))
    for x,y,ro in((26,-104,-30),(104,40,50),(118,-66,10)):c.save();c.translate(x,y);c.rotate(ro);c.drawOval(skia.Rect.MakeLTRB(-10,-18,54,18),tin(ESC,1,12));c.drawOval(skia.Rect.MakeLTRB(-10,-18,54,18),tin((96,186,84)));c.restore()
def _pedra(c):
    p=skia.Path();p.moveTo(-110,50);p.cubicTo(-130,-10,-70,-80,-6,-76);p.cubicTo(70,-84,126,-20,112,46);p.cubicTo(90,82,-90,84,-110,50);p.close();c.drawPath(p,tin(ESC,1,22));c.drawPath(p,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(-30,-40),170,[skia.Color(206,210,224),skia.Color(112,116,138)])));c.drawPath(seg((-20,-30),(16,2),(60,-6)),tin((70,72,92),.7,8))
def proibe(c,x,y,R,des,t,qx=.42,cor=(38,74,84)):
    """objeto num círculo que recebe um X"""
    if t<=0:return
    k=elast(t,2.6,7);c.save();c.translate(x,y);c.scale(k,k);c.drawCircle(6,12,R+8,tin(ESC,.5));c.drawCircle(0,0,R+6,tin(ESC));c.drawCircle(0,0,R-12,tin(cor));c.save();c.scale(R/190,R/190);des(c);c.restore();c.restore();v=t-qx;q=R*.72
    for j,(a,b,cc,dd) in enumerate(((-1,-1,1,1),(1,-1,-1,1))):
        f=sai(r(v,j*.08,j*.08+.10))
        if f>0:
            for w,co in((60,ESC),(37,(255,54,60))):p=tin(co,1,w);p.setStrokeCap(skia.Paint.kRound_Cap);c.drawLine(x+a*q,y+b*q,x+a*q+(cc-a)*q*f,y+b*q+(dd-b)*q*f,p)
def c_galho(T,t,g):# nenhum galho, nenhuma pedrinha
    filme(T,'yakushima',t,5.4,1.9,1.,1.10,1.18,.4,.6,brilho=.55);c=T.c;proibe(c,560,470,290,_galho,t-.02,.36);letreiro(c,'NEM GALHO',540,955,145,BRA,t=t-.12,rot=-2);proibe(c,1360,470,290,_pedra,t-.92,.40);letreiro(c,'NEM PEDRINHA',1380,955,145,BRA,t=t-1.02,rot=2)
def c_terceira(T,t,g):# e a terceira é a melhor
    fala(T,t,g,'roxo','c_terceira',[(0,dict(NEUTRO,td='aponta',mdx=100,mdy=-110,te='punho',mex=-90,mey=90)),(.62,dict(NEUTRO,td='aponta',mdx=116,mdy=-176,te='punho',mex=-90,mey=90,luz=1,lampy=-26,abe=1.2,abd=1.2,se=-18,sd=-18,boca=.4,enrola=.6)),(1.2,dict(NEUTRO,td='aponta',mdx=116,mdy=-170,te='punho',mex=-90,mey=90,luz=1,lampy=-22,abe=.7,abd=.7,se=-6,sd=-20,enrola=.8,crot=-6))],[(.55,'y',-260)],W/2-420,1060,1.14,linhas=[('A TERCEIRA',1310,400,190,BRA,.18,-3),('É A MELHOR',1310,680,230,AMAR,.62,-3)],sem=3,dur=1.8)
def c_contar(T,t,g):# você não pode contar pra ninguém o que viu lá dentro
    palco(T,g,'azul');c=T.c;Z=2.02;N=dict(NEUTRO,te='aberta',td='aberta',mex=-160,mey=20,mer=-60,mdx=160,mdy=20,mdr=60,vira=.2,ox=.3)
    P=ator('c_contar',3.6,[(0,dict(N,boca=.1)),(.30,dict(N,boca=.9,abe=1.1,abd=1.1)),(.55,dict(N,boca=.3)),(.80,dict(N,boca=.8,mey=-20,mdy=-20)),(1.05,dict(N,boca=.25)),(1.30,dict(N,boca=.9)),(1.55,dict(N,boca=.4)),(1.80,dict(N,boca=.8)),(Z,dict(N,boca=.8,abe=1.1,abd=1.1)),(Z+.14,dict(NEUTRO,te='punho',td='punho',mex=70,mey=-6,mdx=-70,mdy=-6,boca=0,abe=1.35,abd=1.35,se=-26,sd=-26,ox=0)),(2.9,dict(NEUTRO,te='punho',td='punho',mex=70,mey=-6,mdx=-70,mdy=-6,boca=0,abe=1.1,abd=1.1,se=-14,sd=-14,ox=.9,vira=.3))],[(Z,'y',-420)],semente=21,pisca=False);desenha(c,P(t),560,1060,1.16)
    balao(c,1300,400,900,470,(820,560),t-.06);u=t-.18
    if u>0:
        for i,s in enumerate(('LÁ DENTRO','TEM UM...')):letreiro(c,s,1300,360+i*170,150,ESC,cor2=ESC,borda=BRA,fundo=None,t=u-i*.42,rot=0)
    s=t-Z
    if s>0:
        e=1+1.2*(1-sai(r(s,0,.12)));c.save();c.translate(1300,410);c.rotate(-8);c.scale(e,e);c.drawRoundRect(skia.Rect.MakeLTRB(-520,-120,540,136),18,18,tin(ESC,.5));c.drawRoundRect(skia.Rect.MakeLTRB(-530,-130,530,120),16,16,tin((16,12,24)));letreiro(c,'CENSURADO',0,62,210,(255,70,64),(170,14,30),rot=0,fundo=None);c.restore();treme5(T,int(14*math.exp(-s*8)*math.sin(s*80)),0)
    placa(c,'REGRA 3: BICO CALADO',1310,900,120,t-2.45,rot=-2,sem=4);vinheta(T.a,.35);corte(T,t,0,60,.1)
def c_silencio(T,t,g):# tem gente da região que nem fala o nome da ilha
    m=img4(T,'o_silencio',t,.5,.52,1.04,1.26,3.0,cx1=.42,cy1=.45);placa(T.c,'NEM FALAM O NOME DELA',W/2,960,120,t-1.05,rot=-1.5,sem=4)
def c_oque(T,t,g):# e o que é que tem lá?
    fot(T,'okib',t,.48,.42,1.10,1.9,2.2,.47,.40,brilho=mix(.9,.5,r(t,.4,1.4)));c=T.c
    for i,(x,y,e,ro) in enumerate(((560,470,320,-10),(960,640,420,4),(1400,470,320,12))):letreiro(c,'?',x,y+18*math.sin(g*2+i),e,t=t-.42-i*.16,rot=ro)
def c_tesouro(T,t,g):# tesouro. por uns 500 anos...
    m=img4(T,'o_tesouro',t,.5,.5,1.30,1.04,2.7);motas(T.c,g,34,(255,226,140),a=.8);pisca_(T,t,.6,.14);letreiro(T.c,'TESOURO!',W/2,300,270,t=t-.24,rot=-3) if t<1.12 else placa(T.c,'POR 500 ANOS',W/2,950,150,t-1.18,rot=-2,sem=6)
def c_barco(T,t,g):# gente deixou presente ali pro mar deixar passar
    m=img4(T,'o_barco',t,.45,.52,1.05,1.22,3.0,cx1=.55,cy1=.48,rot=1.5*math.sin(g*1.6));placa(T.c,'UM PRESENTE PRO MAR',W/2,965,125,t-.72,rot=-1.5,sem=2)
def c_arqueo(T,t,g):# quando os arqueólogos entraram
    fot(T,'okipint',t,.5,.16,1.0,1.18,1.9,.5,.34,brilho=1.25);placa(T.c,'PINTURA ANTIGA DA ILHA',W/2,975,96,t-.35,rot=-1,sem=3)
_PC=[('espelho',.5,.5,1.25),('brinco2',.5,.5,1.05),('tigela',.5,.52,1.),('magatama',.5,.5,1.),('pulseira',.5,.5,1.),('brinco',.5,.5,1.15)]
def c_oitenta(T,t,g):# encontraram 80 mil peças : parede de peças da época que não para de crescer
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H/2),1200,[skia.Color(66,44,96),skia.Color(14,8,30)])));z=mix(1.9,.62,suave(r(t,0,2.0)));c.save();c.translate(W/2,H/2);c.scale(z,z);c.rotate(-5);n=0;cr=np.random.default_rng(4)
    O=sorted(((i,j) for i in range(-5,6) for j in range(-4,5)),key=lambda q:math.hypot(q[0],q[1]*.9))
    for n,(i,j) in enumerate(O):
        u=t-.018*n
        if u<=0:continue
        k=elast(u,2.8,8);p=_PC[(i*2+j*3)%6];c.save();c.translate(i*330+(j%2)*150,j*320);c.scale(k,k);c.scale(.5,.5);cartao(c,p[0],0,0,520,520,cr.uniform(-6,6),p[1],p[2],p[3]);c.restore()
    c.restore();k=suave(r(t,.35,1.55));v=int(round(80000*k/500))*500 if k<1 else 80000;s=f'{v:,}'.replace(',','.');e=1+.10*math.exp(-max(0,t-1.55)*9)*(t>1.55);c.drawPaint(tin((14,8,30),.35));c.save();c.translate(W/2,520);c.scale(e,e);letreiro(c,s,0,70,360,t=9,rot=-3);c.restore();letreiro(c,'PEÇAS',W/2,860,210,BRA,t=t-.30,rot=-3);credito(c,'Peças da mesma época: The Metropolitan Museum of Art',t);vinheta(T.a,.45);corte(T,t,0,60,.1)
def c_anel(T,t,g):# um anel de ouro puro da coreia
    m=img4(T,'o_anel',t,.5,.5,1.05,1.30,2.2);halo(T.c,*m(.5,.42),200+60*math.sin(g*6),(255,220,110),.35);placa(T.c,'OURO PURO DA COREIA',W/2,960,125,t-.55,rot=-2,sem=5)
def c_vidro(T,t,g):# vidro que veio da pérsia : tigela persa de verdade, da mesma época
    palco(T,g,'azul');c=T.c;k=elast(t,2.4,7);cartao(c,'tigela',W/2-330,mix(900,480,min(k,1.05)),620,720,-4,.5,.5,1.12+.1*t);letreiro(c,'VIDRO',1370,420,230,BRA,t=t-.10,rot=-3);letreiro(c,'DA PÉRSIA',1370,690,210,t=t-.70,rot=-3);credito(c,'Tigela persa da mesma época: The Metropolitan Museum of Art',t);vinheta(T.a,.4);corte(T,t,0,60,.1)
def c_chao(T,t,g):# muita coisa simplesmente no chão, entre as pedras
    if t<1.55:m=img4(T,'o_vidro',t,.5,.5,1.05,1.18,1.8)
    else:m=img4(T,'o_tesouro',t-1.55,.40,.62,1.75,1.45,2.0,cx1=.60,cy1=.62)
    placa(T.c,'LARGADO NO CHÃO',W/2,965,130,t-.75,rot=-2,sem=3)
def c_roubado(T,t,g):# e ninguém tinha roubado?
    fala(T,t,g,'verm','c_roubado',[(0,dict(NEUTRO,abe=.6,abd=.6,se=6,sd=6,te='punho',td='punho',mex=-80,mey=80,mdx=80,mdy=80)),(.45,dict(PENSA,abe=.55,abd=1.3,se=8,sd=-28,sad=-10,crot=8,tomba=3)),(1.2,dict(PENSA,abe=.5,abd=1.3,se=8,sd=-28,sad=-10,crot=10,tomba=4,ox=.7))],[(.4,'y',-140)],W/2-430,1060,1.14,linhas=[('NINGUÉM',1330,410,220,BRA,.16,-3),('ROUBOU?',1330,700,240,AMAR,.56,-3)],sem=7,dur=1.8)
def c_umavez(T,t,g):# uma vez.
    img4(T,'o_torre',t,.5,.35,1.6,1.7,1.8,brilho=.42);letreiro(T.c,'UMA VEZ',W/2,640,360,t=t-.14,rot=-3)
def _castelo(c,x,y,e,cor=(40,22,20)):
    """silhueta de castelo japonês sobre base de pedra; (x,y) = meio da base"""
    c.save();c.translate(x,y);c.scale(e,e);p=skia.Path();p.addPoly([P2(-260,0),P2(-190,-150),P2(190,-150),P2(260,0)],True);yy=-150;w=170
    for i in range(4):
        q=skia.Path();q.addRect(skia.Rect.MakeLTRB(-w,yy-70,w,yy));t_=skia.Path();t_.moveTo(-w-66,yy-52);t_.quadTo(-w-10,yy-70,-w*.72,yy-122);t_.lineTo(w*.72,yy-122);t_.quadTo(w+10,yy-70,w+66,yy-52);t_.close();p=une(p,q,t_);yy-=106;w*=.78
    t_=skia.Path();t_.addPoly([P2(-w*1.05,yy-6),P2(0,yy-76),P2(w*1.05,yy-6)],True);p=une(p,t_);c.drawPath(p,tin(cor));c.restore();return p
def _figura(c,x,y,e,vira=1,cor=(40,22,20),lord=False):
    """silhueta de pessoa de túnica; lord = leque e coque"""
    c.save();c.translate(x,y);c.scale(e*vira,e);p=skia.Path();p.moveTo(-26,-150);p.cubicTo(-60,-90,-64,-30,-70,0);p.lineTo(70,0);p.cubicTo(64,-30,60,-90,26,-150);p.close();p=une(p,oval(0,-180,30,34),oval(-6 if lord else 0,-222,12,18));p=une(p,grosso(seg((20,-128),(84,-150 if lord else -96)),24));c.drawPath(p,tin(cor))
    if lord:l=skia.Path();l.moveTo(84,-150);l.arcTo(skia.Rect.MakeLTRB(24,-210,144,-90),-90,100,False);l.close();c.drawPath(l,tin((176,40,34)))
    c.restore()
def _bau(c,x,y,e,g):
    c.save();c.translate(x,y);c.scale(e,e);halo(c,0,-80,150,(255,214,90),.6+.15*math.sin(g*7));p=skia.Path();p.addRoundRect(skia.Rect.MakeLTRB(-90,-90,90,0),10,10);c.drawPath(p,tin((40,22,20)));m=une(oval(-44,-98,34,30),oval(10,-108,40,36),oval(56,-94,26,26));c.drawPath(m,tin((240,184,50)));c.drawPath(p,tin((40,22,20)));c.drawRect(skia.Rect.MakeLTRB(-90,-62,90,-50),tin((176,40,34)));c.restore()
def _papel(c):
    """pergaminho de teatro de sombras"""
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H*.5),1150,[skia.Color(250,226,170),skia.Color(206,150,84),skia.Color(110,58,30)],[0,.62,1])));rg=np.random.default_rng(7)
    for i in range(170):x,y=rg.uniform(0,W),rg.uniform(0,H);c.drawLine(x,y,x+rg.uniform(30,150),y+rg.uniform(-6,6),tin((120,70,30),.09,2))
def _rolo(c):
    for y,s in((34,1),(H-34,-1)):c.drawRect(skia.Rect.MakeLTRB(0,y-40,W,y+40),skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,y-40),P2(0,y+40)],[skia.Color(120,60,30),skia.Color(196,120,66),skia.Color(80,36,18)],[0,.4,1])));c.drawLine(0,y+s*42,W,y+s*42,tin(ESC,1,10))
def c_lenda(T,t,g):# conta a lenda que um senhor feudal mandou buscar o tesouro e guardou na torre do castelo : teatro de sombras
    c=T.c;_papel(c);S=(40,22,20);c.drawCircle(1480,300,110,tin((206,70,44),.75))
    for i in range(6):q=skia.Path();x=(i*420+g*16)%(W+500)-250;y=210+(i%3)*60;q.addRoundRect(skia.Rect.MakeXYWH(x,y,240,22),11,11);c.drawPath(q,tin(BRA,.35))
    ch=skia.Path();ch.moveTo(-40,H);ch.lineTo(-40,860);ch.cubicTo(300,850,560,850,760,820);ch.cubicTo(980,760,1120,640,1280,640);ch.lineTo(1700,640);ch.cubicTo(1800,660,1880,740,1960,760);ch.lineTo(1960,H);ch.close();c.drawPath(ch,tin(S));_castelo(c,1490,644,.86)
    k=suave(r(t,1.35,3.4));pts=[(230,852),(620,846),(800,806),(1010,744),(1180,656),(1330,640)];u=k*(len(pts)-1);i=min(len(pts)-2,int(u));f=u-i;x,y=mix(pts[i][0],pts[i+1][0],f),mix(pts[i][1],pts[i+1][1],f);b=abs(math.sin(t*9))*8*(0<k<1)
    if t>.55:_figura(c,1230 if False else 980,770,1.0,-1,S,True) if t<1.7 else _figura(c,980-0,770,1.0,1,S,True)
    if t>.95:
        if k<1:_figura(c,x-110,y+4-b,.8,1,S);_figura(c,x+110,y+4-b*.5,.8,-1,S);_bau(c,x,y-60-b*.7,.95,g)
        else:pass
    if k>=.98:
        for yy in(-196,-300):q=tin((255,214,90),.75+.25*math.sin(g*8));q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,5));c.drawRect(skia.Rect.MakeXYWH(1490-34,644+yy*.86,68,34),q)
    _rolo(c)
    if t<1.35:letreiro(c,'DIZ A LENDA',520,430,200,BRA,t=t-.16,rot=-3)
    placa(c,'SENHOR FEUDAL',560,300,100,t-1.42,rot=-2,sem=4,alvo=(970,590)) if 1.42<t<2.6 else None;letreiro(c,'TORRE DO CASTELO',640,330,140,BRA,t=t-2.86,rot=-2);vinheta(T.a,.4);corte(T,t,0,60,.1)
def c_torre(T,t,g):# a torre começou a tremer. luzes riscaram o céu
    m=img4(T,'o_torre',t,.5,.52,1.10,1.24,3.3);c=T.c
    for i in range(7):
        u=t-1.55-i*.17
        if 0<u<.7:x0=200+i*270;a=(x0+900*u,60+ (i%3)*70+520*u);b=(x0+900*max(0,u-.16),60+(i%3)*70+520*max(0,u-.16));q=tin((255,240,150),.9*(1-u/.7),26);q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,12));q.setStrokeCap(skia.Paint.kRound_Cap);c.drawLine(*a,*b,q);q=tin(BRA,(1-u/.7),8);q.setStrokeCap(skia.Paint.kRound_Cap);c.drawLine(*a,*b,q)
    s=.35+.65*r(t,.4,.9);treme5(T,int(9*s*math.sin(t*61)),int(9*s*math.cos(t*73)));letreiro(T.c,'A TORRE TREMEU',W/2,985,170,t=t-.50,rot=-2) if t<1.6 else letreiro(T.c,'LUZES NO CÉU',W/2,985,170,t=t-1.66,rot=-2)
def c_doenca(T,t,g):# veio doença
    fala(T,t,g,'verde' if 0 else 'azul','c_doenca',[(0,dict(NEUTRO,abe=.45,abd=.45,se=10,sd=10,sae=-12,sad=12,te='aberta',td='punho',mex=-150,mey=120,mer=-160,mdx=70,mdy=-20,tom=.25)),(.6,dict(NEUTRO,abe=.3,abd=.38,se=12,sd=12,sae=-14,sad=14,te='aberta',td='punho',mex=-150,mey=126,mer=-160,mdx=70,mdy=-10,tomba=-5,crot=-8,tom=.5,boca=.2))],[],W/2-380,1060,1.12,linhas=[('VEIO DOENÇA',1330,520,190,(150,255,130),.24,-3)],sem=9,dur=1.4)
def c_devolve(T,t,g):# ele devolveu tudo
    m=img4(T,'o_senhor',t,.5,.5,1.05,1.22,2.3,cx1=.52,cy1=.52,rot=.8*math.sin(g*5));letreiro(T.c,'DEVOLVEU TUDO',W/2,985,190,t=t-.40,rot=-2)
def _mulher(c):
    p=skia.Path();p.addPoly([P2(0,-66),P2(-74,76),P2(74,76)],True);p=une(p,oval(0,-96,32,34),grosso(seg((-24,-40),(-70,16)),20),grosso(seg((24,-40),(70,16)),20),grosso(seg((-20,70),(-20,120)),22),grosso(seg((20,70),(20,120)),22));c.drawPath(p,tin(ESC,1,20));c.drawPath(p,tin((255,170,196)))
def _homem(c):
    p=skia.Path();p.addRoundRect(skia.Rect.MakeLTRB(-44,-58,44,40),22,22);p=une(p,oval(0,-96,32,34),grosso(seg((-36,-40),(-66,24)),20),grosso(seg((36,-40),(66,24)),20),grosso(seg((-20,36),(-20,120)),26),grosso(seg((20,36),(20,120)),26));c.drawPath(p,tin(ESC,1,20));c.drawPath(p,tin((150,206,255)))
def c_mulher(T,t,g):# mulher nunca pôde entrar. os homens podiam
    fot(T,'okimar',t,.5,.42,1.05,1.14,2.9,brilho=.62);c=T.c;proibe(c,560,470,290,_mulher,t-.24,.46);letreiro(c,'NUNCA',560,955,190,(255,96,84),(180,20,30),t=t-.62,rot=-2);u=t-1.95
    if u>0:
        k=elast(u,2.6,7);c.save();c.translate(1360,470);c.scale(k,k);c.drawCircle(6,12,298,tin(ESC,.5));c.drawCircle(0,0,296,tin(ESC));c.drawCircle(0,0,278,tin((38,74,84)));c.scale(290/190,290/190);_homem(c);c.restore();letreiro(c,'PODIAM',1360,955,190,(120,255,150),(20,140,70),t=u-.12,rot=2)
def c_duzentos(T,t,g):# 200, um dia por ano
    fot(T,'okisat',t,.545,.50,2.6,2.9,2.4,brilho=.6);c=T.c
    if t<.86:
        for i in range(200):
            x=150+(i%25)*67.5;y=270+(i//25)*96;u=t-.03-i*.0024;sacer(c,x+(i//25%2)*20,y,.42*elast(u,3,8)) if u>0 else None
        letreiro(c,'200 HOMENS',W/2,620,280,t=t-.10,rot=-3)
    else:folhinha(c,'1',560,540,1.95,t-.86+.12,sub='DIA',rot=-4);letreiro(c,'POR ANO',1340,620,250,BRA,t=t-1.16,rot=-3)
def c_unesco(T,t,g):# aí, em 2017, a ilha virou patrimônio da humanidade
    fot(T,'okib',t,.48,.42,1.04,1.22,4.6,.48,.42);folhinha(T.c,'2017',330,330,1.05,t-.42,sub='JUL',rot=-5);letreiro(T.c,'PATRIMÔNIO',W/2,860,200,t=t-1.78,rot=-2);letreiro(T.c,'DA HUMANIDADE',W/2,1025,150,BRA,t=t-2.62,rot=-2)
def c_fecharam(T,t,g):# e fecharam ela para a humanidade
    fot(T,'okib',t+4.4,.48,.42,1.04,1.22,4.6,.48,.42,corta=False,brilho=mix(1,.62,r(t,.3,.8)));tranca(T.c,t-.16,g,y=470);s=max(0,1-(t-.58)/.25) if t>.58 else 0;treme5(T,int(17*s*math.sin(t*80)),0);letreiro(T.c,'FECHADA PARA A HUMANIDADE',W/2,985,165,(255,96,84),(180,20,30),t=t-.86,rot=-1.5)
_RT=[]
def rocha_tex(sem=5,cor=(92,80,84)):
    """parede de rocha: relevo de ruído em várias escalas, iluminado de lado"""
    if not _RT:
        rg=np.random.default_rng(sem);h=np.zeros((H,W),np.float32)
        for k,a in((5,1.),(11,.6),(24,.34),(52,.2),(120,.11),(260,.05)):q=cv2.resize(rg.normal(0,1,(k*9//16+3,k+3)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);h+=a*(1-np.abs(q))
        gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=5)/14;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=5)/14;l=np.clip(.62-gx*5-gy*6,.12,1.6)*(.62+.24*h);_RT.append(np.clip(l[...,None]*np.float32(cor),0,255).astype(np.uint8))
    return _RT[0]
def c_fresta(T,t,g):# ponte: um raio de luz entra numa fresta da rocha e apaga
    c=T.c;k=suave(r(t,.05,.45));ap=suave(r(t,.75,1.25));T.a[...,:3]=rocha_tex()
    z=1+2.6*entra(r(t,.55,1.4));c.save();c.translate(1000,600);c.scale(z,z);c.translate(-1000,-600);f=skia.Path();f.addPoly([P2(960,160),P2(1010,300),P2(990,430),P2(1052,560),P2(1016,720),P2(1040,930),P2(980,760),P2(960,600),P2(930,470),P2(958,320)],True);c.drawPath(f,tin(ESC,1,22));c.drawPath(f,tin((4,2,8)))
    if k>0 and ap<1:
        l=skia.Path();l.addPoly([P2(-200,-260),P2(140,-300),P2(1040,560),P2(960,640)],True);p=skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kScreen,Shader=skia.GradientShader.MakeLinear([P2(0,-200),P2(1000,600)],[skia.Color(255,240,190,int(210*k*(1-ap))),skia.Color(255,230,160,int(120*k*(1-ap)))]));p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,18));c.drawPath(l,p);halo(c,1000,590,240,(255,236,170),.7*k*(1-ap))
    c.restore();vinheta(T.a,.5);corte(T,t,0,60,.1);escuro(T,suave(r(t,1.0,1.42)))
_T=[(122.42,c_titulo),(123.80,c_mapa),(125.30,c_uma),(127.50,c_sacerdote),(129.76,c_troca),(131.64,c_regras),(132.62,c_antes),(134.90,c_roupa),(136.24,c_gelado),(139.12,c_nada),(141.52,c_galho),(143.36,c_terceira),(144.92,c_contar),(148.52,c_silencio),(151.70,c_oque),(153.62,c_tesouro),(156.30,c_barco),(159.12,c_arqueo),(160.86,c_oitenta),(163.50,c_anel),(165.52,c_vidro),(167.06,c_chao),(170.26,c_roubado),(171.98,c_umavez),(173.62,c_lenda),(177.80,c_torre),(181.06,c_doenca),(182.36,c_devolve),(184.50,c_mulher),(187.42,c_duzentos),(189.68,c_unesco),(194.08,c_fecharam),(196.46,c_fresta),(197.88,None)]
CENAS=[(a,_T[i+1][0],f) for i,(a,f) in enumerate(_T[:-1])]
