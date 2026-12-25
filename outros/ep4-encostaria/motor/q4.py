"""Caso 4: a concha (215,07 a 329,57)."""
from pecas5 import *
AZU=((20,96,140),(6,24,58));LAR=(255,150,80)
def titulo4(T,t,g):palco(T,g,'azul');titulo(T,t,4,'A CONCHA')
def _luzagua(T,m,t,g):
    c=T.c
    for i in range(7):
        x=(i*330+90*math.sin(g*.6+i))%W;p=tin(BRA,.05+.03*math.sin(g*2+i));p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,30));q=skia.Path();q.addPoly([P2(x,-40),P2(x+130,-40),P2(x-60,H+40),P2(x-320,H+40)],True);c.drawPath(q,p)
def hayman(T,t,g):mapa(T,t,(-81,20),(148.9,-20.05),420,860,{'Australia'},'ILHA HAYMAN',sub='junho de 1935',ini=.05,dur=1.6,tl=1.9,lx=1330,ly=330,tam=120)
def balao_(c,x,y,w,h,px,py,txt,t,tam=90,cor=ESC,fundo=BRA):
    """balão de fala com a ponta em (px,py)"""
    if t<=0:return
    e=elast(t,2.8,8);c.save();c.translate(px,py);c.scale(e,e);c.translate(-px,-py);q=skia.Path();q.addOval(skia.Rect.MakeLTRB(x-w,y-h,x+w,y+h));a=math.atan2(py-y,px-x);bx,by=x+math.cos(a)*w*.72,y+math.sin(a)*h*.72;f=skia.Path();f.moveTo(bx-math.sin(a)*46,by+math.cos(a)*46);f.lineTo(px,py);f.lineTo(bx+math.sin(a)*46,by-math.cos(a)*46);f.close();q=skia.Op(q,f,skia.PathOp.kUnion_PathOp);s=skia.Path(q);s.offset(10,14);c.drawPath(s,tin(ESC,.45));c.drawPath(q,tin(ESC,1,18));c.drawPath(q,tin(fundo));L=txt.split('\n')
    for i,l in enumerate(L):texto(c,l,x,y+tam*.34+(i-(len(L)-1)/2)*tam*1.02,tam,cor,'Bangers')
    c.restore()
def _maocone(c,x,y,g,tre=0.,cone=True):
    """a mão do nosso personagem com a concha real na palma"""
    bracom(c,x,y,74,'aberta',e=3.6,ombro=(x-1500,y+420));cone and ator_(c,'conrec',x+215,y-55,165,rot=-68+tre,luz=1.1,sombra=False,ancora=.5,borda=8)
def raspa(T,t,g):# começa a raspar a concha para ver o desenho
    palco(T,g,'azul');c=T.c;_maocone(c,820,690,g,1.5*math.sin(t*13));k=.5+.5*math.sin(t*13);x,y=mix(1010,1120,k),mix(560,610,k);rg=np.random.default_rng(5)
    for i in range(16):# farelo que cai
        u=(t*1.5+i/16)%1;a=float(rg.uniform(-2.6,-.5));X=x+math.cos(a)*170*u;Y=y+math.sin(a)*120*u+420*u*u;c.drawRect(skia.Rect.MakeXYWH(X-8,Y-8,17,14),tin(ESC,1-u));c.drawRect(skia.Rect.MakeXYWH(X-5,Y-5,11,8),tin((236,220,196),1-u))
    c.save();c.translate(x,y);c.rotate(-36);l=skia.Path();l.moveTo(0,0);l.quadTo(150,40,430,22);l.lineTo(430,-34);l.lineTo(60,-34);l.quadTo(16,-26,0,0);l.close();h=skia.Path();h.addRoundRect(skia.Rect.MakeLTRB(430,-48,700,36),30,30);o=skia.Op(l,h,skia.PathOp.kUnion_PathOp);c.drawPath(o,tin(BRA,1,32));c.drawPath(o,tin(ESC,1,18));c.drawPath(l,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,-34),P2(0,36)],[skia.Color(250,252,255),skia.Color(150,164,192)])));c.drawPath(h,tin((150,92,48)));c.drawLine(430,-40,430,28,tin(ESC,1,12));[c.drawCircle(500+j*66,-6,10,tin((250,214,120))) for j in range(3)];c.restore()
    letreiro(c,'raspa, raspa...',500,260,130,BRA,t=t-.35,rot=-4);fim_(T,t)
def picada(T,t,g):# uma picadinha. nem dói.
    palco(T,g,'azul');c=T.c;_maocone(c,820,690,g,3*math.sin(t*30)*(0<t-.75<.3));u=t-.75
    if u>0:
        x,y=1210,560;k=sai(r(u,0,.12))*(1-r(u,.35,.7));
        for i in range(8):a=i*math.pi/4+.2;c.drawLine(x+math.cos(a)*40,y+math.sin(a)*40,x+math.cos(a)*(40+110*k),y+math.sin(a)*(40+110*k),tin(ESC,k,24)) if k>0 else 0;c.drawLine(x+math.cos(a)*40,y+math.sin(a)*40,x+math.cos(a)*(40+110*k),y+math.sin(a)*(40+110*k),tin((255,80,80),k,12)) if k>0 else 0
        letreiro(c,'tic',1430,430,150,BRA,t=u,rot=8)
    placa(c,'NEM DÓI',1390,880,150,t-1.85,cor=(120,255,170),rot=-3,sem=4);fim_(T,t)
def irritado(T,t,g):# essa coisa me picou
    ceu_(T,(120,210,235),(30,120,170));c=T.c;y=930
    for i in range(3):
        q=skia.Path();q.moveTo(-10,H+10)
        for j in range(49):q.lineTo(j*40,560+i*46+12*math.sin(j*.55+g*2.2+i*1.4))
        q.lineTo(W+10,H+10);q.close();c.drawPath(q,tin(((30,140,190),(24,116,170),(18,92,146))[i]))
    c.drawRect(skia.Rect.MakeLTRB(-10,820,W+10,H+10),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-10,832,W+10,H+10),tin((176,116,66)))
    for i in range(4):c.drawLine(-10,880+i*56,W+10,880+i*56,tin((96,56,32),1,7))
    P=ator('irr4',3.5,[(0,dict(NEUTRO,te='aberta',mex=-170,mey=-30,mer=-50,td='punho',mdx=80,mdy=100,mdr=200,se=8,sd=8,sae=-18,sad=18,vira=.5,ox=.6,boca=.1)),(1.75,dict(boca=.7,crot=-5,mex=-180,mey=-70)),(2.2,dict(boca=.5,crot=5)),(2.6,dict(boca=.8,crot=-3))],[],semente=31,pisca=False);p=P(t);desenha(c,p,800,1010,1.12)
    ator_(c,'conrec',800+(p.mex-72)*1.12,1010+(p.mey-330)*1.12,105,rot=20,luz=1.1,sombra=False,ancora=.5,borda=7);balao_(c,1370,300,430,185,960,520,'ESSA COISA\nME PICOU!',t-1.85,130);fim_(T,t)
def arrepio(T,t,g):
    palco(T,g,'roxo');c=T.c;k=r(t,1.25,1.5);P=ator('arr4',2.8,[(0,dict(NEUTRO,te='aberta',td='aberta',mex=-80,mey=20,mer=-20,mdx=80,mdy=20,mdr=20,se=-10,sd=-10,vira=0,abe=1.2,abd=1.2)),(1.25,dict(mex=40,mey=10,mer=60,mdx=-40,mdy=30,mdr=-60,abe=1.4,abd=1.4,se=-24,sd=-24,boca=.35,agacha=.25,enrola=.6))],[],semente=32,pisca=False);p=P(t);p.x+=9*k*math.sin(g*58);p.bigrot+=6*k*math.sin(g*50);desenha(c,p,W/2,1035,1.12)
    for s in(-1,1):
        for i in range(3):
            q=skia.Path();x=W/2+s*(330+i*70);q.moveTo(x,430);[q.lineTo(x+s*16*(-1)**j,430+j*46) for j in range(1,8)];k>0 and c.drawPath(q,tin(CIANO,k*(1-.25*i),11))
    fim_(T,t)
def cutuca(T,t,g):img4(T,'anzol',t,.40,.42,1.10,1.32,4.2,cx1=.46,cy1=.40)
_HX=(1190,600)
def _concharx(c,g,dy=0):
    """a concha real em radiografia, ponta fina para a direita"""
    ator_(c,'conrec',760,600+dy,440,rot=-90,cor=(26,66,134),borda=10,sombra=False,ancora=.5,luz=1.);q=tin(AMAR,.0)
def _arpao(c,x,y,e,rot=0,ven=0.,g=0.):
    """dente oco com farpas; ponta em (x,y), corpo para a esquerda"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);q=skia.Path();q.moveTo(0,0);q.lineTo(-90,-26);q.lineTo(-74,-12);q.lineTo(-190,-20);q.lineTo(-214,-52);q.lineTo(-228,-20);q.lineTo(-560,-28);q.quadTo(-590,-48,-616,-40);q.lineTo(-616,40);q.quadTo(-590,48,-560,28);q.lineTo(-150,20);q.lineTo(-176,48);q.lineTo(-122,16);q.close()
    c.drawPath(q,tin(BRA,1,34/max(e,.5)));c.drawPath(q,tin(ESC,1,18/max(e,.5)));c.drawPath(q,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,-40),P2(0,40)],[skia.Color(255,250,226),skia.Color(206,170,108)])));h=skia.Path();h.moveTo(-606,0);h.lineTo(-40,0);c.drawPath(h,tin((70,44,30),1,17))
    if ven>0:brilhante(c,parcial(h,ven),(90,255,120),11)
    c.restore()
def arpao(T,t,g):# 255.5 -> 263.4 : raio-X da concha, depois o dente de perto
    c=T.c;z=suave(r(t,1.35,2.0))*(1-suave(r(t,5.2,5.8)));fundorx(T,g)
    c.save();s=1+1.5*z;c.translate(W/2,H/2);c.scale(s,s);c.translate(-mix(W/2,1290,z),-mix(H/2,600,z))
    _concharx(c,g);du=vaso_([(560,600),(640,540),(700,660),(770,540),(840,660),(910,545),(985,640),(1050,585),(1130,600)]);k=sai(r(t,.15,.7));c.drawPath(du,tin(ESC,k,26));brilhante(c,parcial(du,k),(90,255,120),14)
    b=1+.06*math.sin(g*6);c.save();c.translate(480,600);c.scale(b*k,b*k);q=M.oval(0,0,104,66,-14);p=tin((90,255,120),.5,40);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,24));c.drawPath(q,p);c.drawPath(q,tin(ESC,1,18));c.drawPath(q,tin((70,210,110)));c.drawPath(q,tin(AMAR,1,8));c.restore()
    tr=vaso_([(1130,600),(1230,596),(1300,612),(1380,600)]);c.drawPath(tr,tin(ESC,1,74));c.drawPath(tr,tin((255,150,90),1,52));_arpao(c,1470+8*math.sin(g*3),600,.42,ven=r(t,3.75,4.6));c.restore()
    if t<1.35:placa(c,'UM ARPÃO',1450,300,150,t-.45,rot=-3,sem=3,alvo=(1400,590))
    elif t<5.2:
        if t<2.35:placa(c,'DENTE OCO',520,250,140,t-1.65,rot=-3,sem=4,alvo=(860,520))
        elif t<3.5:placa(c,'CHEIO DE FARPAS',1350,860,130,t-2.35,rot=-2,sem=5,alvo=(1250,560))
        else:placa(c,'CARREGADO DE VENENO',620,890,120,t-3.5,cor=VERDE,rot=-2,sem=6,alvo=(900,545))
    else:placa(c,'NUM PARENTE DELE',560,200,96,t-5.75,rot=-2,sem=3)
    fim_(T,t,.55)
def tiro(T,t,g):# 90 km/h em câmera lenta
    fundorx(T,g,(40,24,96));c=T.c;k=r(t,.10,1.5)**.62;x=mix(560,1760,k)
    for i in range(18):yy=110+i*53;L=260+(i*97)%500;xx=W-((t*1500*(1+.1*(i%4))+i*211)%(W+900))+400;c.drawLine(xx,yy,xx+L,yy,tin(CIANO,.22,5))
    ator_(c,'conrec',150,600,440,rot=-90,cor=(26,66,134),borda=10,sombra=False,ancora=.5,luz=1.);q=skia.Path();q.moveTo(560,600);q.quadTo((560+x)/2,600+90*math.sin(t*7)*(1-k),x-330,600);c.drawPath(q,tin(ESC,1,54));c.drawPath(q,tin((255,150,90),1,34));_arpao(c,x,600,.62,ven=1)
    letreiro(c,f'{int(round(90*sai(r(t,.0,.9))))} km/h',W/2,300,300,t=9,rot=-3);t<.1 and flash(T.a,.6);fim_(T,t,.5)
def _peixe(c,x,y,e,rot=0,tonto=0.,g=0.,cor=(255,196,60)):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);ra=9*math.sin(g*(4 if tonto>.5 else 11));f=skia.Path();f.moveTo(96,0);f.lineTo(190,-72+ra);f.quadTo(160,0,190,72+ra);f.close();b=skia.Path();b.moveTo(-128,4);b.cubicTo(-80,-94,54,-92,122,0);b.cubicTo(54,92,-80,90,-128,4);b.close();o=skia.Op(f,b,skia.PathOp.kUnion_PathOp);d=skia.Path();d.moveTo(-30,-64);d.quadTo(20,-128,66,-52);d.close();o=skia.Op(o,d,skia.PathOp.kUnion_PathOp)
    co=tuple(int(mix(a,b_,tonto)) for a,b_ in zip(cor,(150,170,190)));c.drawPath(o,tin(BRA,1,30));c.drawPath(o,tin(ESC,1,16));c.drawPath(o,tin(co))
    for i in range(3):c.drawArc(skia.Rect.MakeLTRB(-20+i*40,-48,20+i*40,48),-70,140,False,tin(BRA,.6,10))
    c.drawCircle(-74,-14,27,tin(ESC));c.drawCircle(-74,-14,21,tin(BRA))
    if tonto>.5:
        q=skia.Path()
        for i in range(40):a=i*.42+g*5;R_=i*.48;q.lineTo(-74+R_*math.cos(a),-14+R_*math.sin(a)) if i else q.moveTo(-74,-14)
        c.drawPath(q,tin(ESC,1,5))
    else:c.drawCircle(-80,-14,10,tin(ESC))
    c.restore()
def insulina(T,t,g):# 266 -> 274.05
    ceu_(T,*AZU);c=T.c;_luzagua(T,None,t,g);q=skia.Path();q.moveTo(-10,930);q.cubicTo(500,880,1300,980,W+10,910);q.lineTo(W+10,H+10);q.lineTo(-10,H+10);q.close();c.drawPath(q,tin(ESC,.6,14));c.drawPath(q,tin((224,190,132)))
    ven=r(t,1.7,2.6);ton=suave(r(t,4.6,5.5));eng=r(t,6.35,7.45);k=sai(r(eng,0,.55));fe=suave(r(eng,.62,1))
    # a rede da boca: abre, engole e fecha
    a=k*(1-fe);bx,by=735,770;fx=mix(1330+30*math.sin(g*1.3)*(1-ton),860,suave(r(eng,.4,.8)));fy=mix(610+26*math.sin(g*2)*(1-ton),770,suave(r(eng,.4,.8)))
    if fe<.55:_peixe(c,fx,fy,1.25*(1-.75*suave(r(eng,.5,.8))),8*ton*math.sin(g*2.4)+10*ton,ton,g)
    if eng>0 and a>.02:
        q=skia.Path();q.moveTo(bx-30,by-34);q.cubicTo(bx+160,by-60,bx+300*a,by-300*a,bx+440*a+40,by-430*a);q.quadTo(bx+640*a+40,by-160*a,bx+440*a+40,by+120*a);q.cubicTo(bx+300*a,by+90,bx+160,by+60,bx-30,by+34);q.close();c.drawPath(q,tin(ESC,1,20));c.drawPath(q,tin((255,170,110),.80));c.drawPath(q,tin((255,214,170),.9,7))
    else:tr=vaso_([(700,770),(790,762),(850,750+8*math.sin(g*3)),(900,730+10*math.sin(g*3))]);c.drawPath(tr,tin(ESC,1,52));c.drawPath(tr,tin((255,160,100),1,32))
    ator_(c,'conrec',470,790,240,rot=-94,luz=1.15,sombra=False,ancora=.5,ex=1+.12*math.sin(math.pi*fe))
    if ven>0 and eng<.4:
        for i in range(26):
            f=(g*.32+i/26)%1;x=mix(880,1500,f)+20*math.sin(i*3+g*2);y=mix(730,600,f)+130*math.sin(i*2.4)*f;al=math.sin(math.pi*f)*ven*(1-eng/.4);c.drawCircle(x,y,11+(i%3)*5,tin(ESC,al*.6));c.drawCircle(x,y,8+(i%3)*5,tin((120,255,170),al))
        eng<=0 and placa(c,'INSULINA',830,470,120,t-2.0,cor=(120,255,170),rot=-3,sem=3)
    if t>3.55 and eng<.3:
        v=mix(1,.08,suave(r(t,4.0,5.0)));x=1770;al=560;c.save();c.translate(x,800);e=elast(t-3.55,2.6,7);c.scale(e,e);ficha(c,skia.Rect.MakeLTRB(-52,-al-10,52,10),bor=BRA,rr=26);c.drawRoundRect(skia.Rect.MakeLTRB(-32,-al*v,32,-8),12,12,tin((255,int(60+140*v),70)));c.restore();letreiro(c,'AÇÚCAR',x-40,900,88,BRA,t=t-3.65,rot=0)
    if ton>.6 and eng<=0:letreiro(c,'zzz',1190,380,120,BRA,t=t-5.3,rot=-8)
    fe>.8 and letreiro(c,'GLUP!',760,430,220,t=eng*1.1+.0 if 0 else t-7.25,rot=-6);bolhas(c,g,14,a=.5);fim_(T,t,.45)
def _pov(T,t,g,bor,des,esc=0.,ss=0.):
    """o mar visto pelos olhos dele; a vista vai embora"""
    m=lento(T,'marescuro',t,ss,.8,1.08,1.2,d=6,cor=.1-des,brilho=1.5-.6*esc,vin=.6,cred=True);q=T.a[...,:3]
    if bor>.4:q[:]=cv2.resize(cv2.GaussianBlur(cv2.resize(q,(W//3,H//3),interpolation=cv2.INTER_AREA),(0,0),bor/3),(W,H),interpolation=cv2.INTER_LINEAR);credito(T.c,CR['marescuro'],9)
    return m
_ZON=dict(boca=((0,-160,9),),mao=((27,-86,13),(-27,-86,13)),olhos=((-5,-169,6),(5,-169,6)),pernas=((-9,-50,16),(9,-50,16),(-10,-14,12),(10,-14,12)))
def _corpo(c,t,g,zonas,x=1500,y=1022,alt=870):
    """silhueta de raio-X com as partes que ele deixa de sentir acesas"""
    e=alt/180.;c.save();ficha(c,skia.Rect.MakeLTRB(x-260,112,x+260,1050),cor=(12,26,66),bor=CIANO,rr=40);c.restore();pessoa(c,x,y,alt,cor=(40,86,160),borda=(14,20,50))
    for n,t0 in zonas:
        k=sai(r(t,t0,t0+.4))
        if k<=0:continue
        for (zx,zy,ra) in _ZON[n]:X,Y,R_=x+zx*e,y+zy*e,ra*e*k;p=tin((255,60,80),.55+.25*math.sin(g*7));p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,R_*.45));c.drawCircle(X,Y,R_*1.05,p);c.drawCircle(X,Y,R_*.42,tin((255,190,190),k))
def min20(T,t,g):# 278.8 -> 287.1
    _pov(T,t,g,2.5*r(t,2,8),0);c=T.c;_corpo(c,t,g,[('boca',2.0),('mao',4.4)]);crono(c,20*suave(r(t,.1,.9)),t+.1,g,330,190,1.25);t>2.1 and t<4.4 and placa(c,'LÁBIOS',760,560,150,t-2.1,rot=-3,sem=3);t>4.5 and placa(c,'MÃO DORMENTE',700,640,140,t-4.6,rot=-2,sem=5);fim_(T,t,.35)
def min30(T,t,g):# 287.1 -> 291.2
    k=suave(r(t,1.2,3.4));_pov(T,t,g,3+34*k,.4*k,.2*k,ss=3);c=T.c;palpebras(c,.42*k+.35*max(0,math.sin(t*5))**6*k);_corpo(c,t+9,g,[('boca',0),('mao',0)]);_corpo_so(c,t,g,[('olhos',1.7)]);crono(c,mix(20,30,suave(r(t,0,.5))),t+9,g,330,190,1.25);t>1.75 and placa(c,'VISÃO',700,640,160,t-1.75,rot=-3,sem=4);fim_(T,t,.35)
def _corpo_so(c,t,g,z,x=1500,y=1022,alt=870):
    e=alt/180.
    for n,t0 in z:
        k=sai(r(t,t0,t0+.4))
        for (zx,zy,ra) in _ZON[n]:
            if k>0:X,Y,R_=x+zx*e,y+zy*e,ra*e*k;p=tin((255,60,80),.55+.25*math.sin(g*7));p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,R_*.45));c.drawCircle(X,Y,R_*1.05,p);c.drawCircle(X,Y,R_*.42,tin((255,190,190),k))
def riem(T,t,g):# os amigos riem
    img4(T,'anzol',t,.72,.30,1.9,2.05,2.7);letreiro(T.c,'HA HA',1650,470,190,BRA,t=t-.55,rot=-8);letreiro(T.c,'HA!',1660,720,230,t=t-1.0,rot=6)
def min45(T,t,g):# 293.9 -> 296.8
    _pov(T,t,g,30,.6,.4,ss=6);c=T.c;palpebras(c,.40);_corpo(c,t+9,g,[('boca',0),('mao',0),('olhos',0)]);_corpo_so(c,t,g,[('pernas',1.45)]);crono(c,mix(30,45,suave(r(t,0,.4))),t+9,g,330,190,1.25,cor=(255,90,90));t>1.5 and placa(c,'PERNAS',700,640,160,t-1.5,rot=-3,sem=6);fim_(T,t,.35)
def ninguem(T,t,g):# agora ninguém ri
    lento(T,'marescuro',t,9,.5,1.1,1.25,d=2.5,brilho=.75,cor=-.5,vin=.8)
def rota(T,t,g):# 32 km de mar: vista de cima
    c=T.c;ceu_(T,(16,92,140),(8,50,96))
    for i in range(46):x=(i*271+g*26)%(W+200)-100;y=(i*157)%H;q=skia.Path();q.moveTo(x-34,y);q.quadTo(x-17,y-14,x,y);q.quadTo(x+17,y+14,x+34,y);c.drawPath(q,tin(BRA,.16,6))
    def terra(P,cor=(70,150,82)):
        q=skia.Path();q.moveTo(*P[0]);n=len(P)
        for i in range(n):a,b=P[i],P[(i+1)%n];q.quadTo(*a,(a[0]+b[0])/2,(a[1]+b[1])/2)
        q.close();c.drawPath(q,tin((240,214,150),1,46));c.drawPath(q,tin(ESC,1,12));c.drawPath(q,tin(cor))
    terra([(1690,110),(1790,150),(1800,260),(1700,300),(1610,240),(1610,150)]);terra([(-80,420),(150,470),(230,620),(420,700),(470,860),(600,960),(620,1200),(-80,1200)])
    a,b=(1590,280),(480,800);ro=skia.Path();ro.moveTo(*a);ro.cubicTo(1300,420,900,430,*b);L=skia.PathMeasure(ro,False).getLength();k=suave(r(t,.6,4.9))*.93
    d=skia.PathMeasure(ro,False)
    for i in range(34):
        u=(i+.5)/34;p=noponto(ro,u);c.drawCircle(p.x(),p.y(),8,tin(AMAR if u<k else BRA,1 if u<k else .55))
    p=noponto(ro,k);o=noponto(ro,min(1,k+.01));an=math.degrees(math.atan2(o.y()-p.y(),o.x()-p.x()));c.save();c.translate(p.x(),p.y());c.rotate(an)
    for i in range(12):u=i/12;s=(g*3+u)%1;c.drawCircle(-90-170*s,(1 if i%2 else -1)*(12+46*s),13*(1-s),tin(BRA,.8*(1-s)))
    q=skia.Path();q.moveTo(104,0);q.cubicTo(60,-48,-50,-46,-90,-36);q.lineTo(-90,36);q.cubicTo(-50,46,60,48,104,0);q.close();c.drawPath(q,tin(BRA,1,26));c.drawPath(q,tin(ESC,1,15));c.drawPath(q,tin((250,246,236)));q=skia.Rect.MakeLTRB(-52,-22,26,22);c.drawRoundRect(q,10,10,tin(ESC));c.drawRoundRect(q.makeInset(6,6),7,7,tin((176,116,66)));c.restore()
    placa(c,'ILHA HAYMAN',1500,70,64,t+.3,rot=-1,sem=3);placa(c,'COSTA',210,930,80,t+.2,rot=-2,sem=4);letreiro(c,f'{int(round(32*(1-k/.93*.93)))} km',1360,800,230,BRA,t=9 if t>.7 else t-.4,rot=-4);t>3.4 and placa(c,'BARCO NO MÁXIMO',1370,950,90,t-3.45,cor=(255,120,110),rot=-2,sem=5);fim_(T,t)
def cinco(T,t,g):# 304.4 -> 311.6 : cinco horas; o coração para
    c=T.c;c.drawPaint(tin((6,14,24)));u=t-4.95
    from mais import grade_mon
    grade_mon(c,g=g);bat=[.2+i*.72+.02*i*i for i in range(6)];coracao_linha(c,100,W-100,600,230,t,vel=262.,batidas=[b for b in bat if b<4.35],cor=(90,255,140) if u<0 else (255,80,90))
    if u<0:letreiro(c,f'{int(1+4*suave(r(t,.05,.9)))} HORAS',W/2,290,230,BRA,t=9,rot=-3);t>2.2 and placa(c,'CHEGANDO AO HOSPITAL',W/2,930,100,t-2.2,rot=-1.5,sem=4)
    vinheta(T.a,.6);corte(T,t,0,60,.09);escurece_(T,suave(r(t,6.2,7.0)))
def _spot(T,t,g,esc=.0):
    c=T.c;c.drawPaint(tin((7,5,14)));q=skia.Path();q.addPoly([P2(W/2-90,-20),P2(W/2+90,-20),P2(W/2+470,930),P2(W/2-470,930)],True);p=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,940)],[skia.Color(255,236,190,120),skia.Color(255,236,190,26)]));p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,18));c.drawPath(q,p);o=skia.Rect.MakeLTRB(W/2-480,840,W/2+480,1010);p=tin((120,34,60));c.drawOval(o,p);p=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(W/2,900),480,[skia.Color(230,90,120),skia.Color(90,20,44)]));c.drawOval(o,p);motas(c,g,22,(255,236,190))
def semdor(T,t,g):_spot(T,t,g);c=T.c;z=1+.05*t;ator_(c,'conrec',W/2,935,330*z,rot=0,luz=1.25,borda=0);letreiro(c,'DOR: 0',1480,560,190,BRA,t=t-1.05,rot=-4);fim_(T,t,.3)
def semanti(T,t,g):_spot(T,t,g);c=T.c;ator_(c,'conrec',W/2,935,370,luz=1.25,borda=0);selo_(c,'SEM ANTÍDOTO',W/2+20,600,t-1.45,tam=190,rot=-8);fim_(T,t,.3)
def serve(T,t,g):
    palco(T,g,'roxo');c=T.c;P=ator('serve4',2.4,[(0,dict(PENSA,luz=.2,lampy=-10)),(1.2,dict(luz=.6,lampy=-40,se=-14,sd=-6,vira=.3))],[],semente=33,pisca=False);desenha(c,P(t),W/2-330,1040,1.08)
    x,y=W/2+400,860;e=elast(t-.1,2.4,7);c.save();c.translate(x,y);c.scale(e*1.5,e*1.5);q=skia.Path();q.addRoundRect(skia.Rect.MakeLTRB(-100,-260,100,30),34,34);n=skia.Path();n.addRoundRect(skia.Rect.MakeLTRB(-50,-330,50,-230),16,16);o=skia.Op(q,n,skia.PathOp.kUnion_PathOp);c.drawPath(o,tin(BRA,1,34));c.drawPath(o,tin(ESC,1,20));c.drawPath(o,tin((206,236,255)));c.save();c.clipPath(q,True);c.drawRect(skia.Rect.MakeLTRB(-100,-150+6*math.sin(g*3),100,40),tin((90,190,255)));c.restore();c.drawRoundRect(skia.Rect.MakeLTRB(-60,-372,60,-300),14,14,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-52,-364,52,-308),10,10,tin((255,214,70)));letreiro(c,'?',0,-40,190,AMAR,t=9,rot=0);c.drawLine(-70,-230,-70,-20,tin(BRA,.8,11));c.restore();fim_(T,t)
def pradorr(T,t,g):
    palco(T,g,'verm' if t<1.3 else 'azul');c=T.c;raios(c,W/2,560,18,BRA,.10,g*20);letreiro(c,'PRA DOR',W/2,650 if t<1.3 else 480,400 if t<1.3 else 330,t=t-.02,rot=-3)
    if t>=1.3:letreiro(c,'A QUE NENHUM OUTRO SEGURA',W/2,800,150,BRA,t=t-1.5,rot=-2)
    t<.12 and flash(T.a,.8*(1-t/.12));fim_(T,t)
def boca(T,t,g):# a abertura escura da concha vira a boca de uma caverna
    m=foto(T,'cone09',t,.60,.45,1.25,1.25+3.2*entra(r(t,0,1.35)),1.4,.62,.50,vin=.6);escurece_(T,suave(r(t,.85,1.35)))
CENAS=cenas_([(215.07,titulo4),(216.85,FT('textil02',.45,.50,1.02,1.16,_luzagua,d=3.2)),(219.9,hayman),(224.25,IL('barco35',.42,.55,1.05,1.18,P_('CHARLES GARBUTT',1330,170,110,.15,sub='27 anos'),d=4)),(228.3,IL('barco35',.80,.72,2.1,1.9,d=2.0)),(230.2,FT('cone10',.52,.50,1.05,1.18)),(231.5,FT('cone09',.52,.46,1.25,1.42,S_('LINDA!',1500,850,1.45,cor=(255,150,40)))),(233.55,raspa),(236.1,picada),(239.05,irritado),(242.5,arrepio),(245.25,cutuca),(249.42,None)])
def denovo(T,t,g):# e ela atira de novo: clarão, congela
    u=t-.55;m=foto(T,'cone18',min(t,.55),.55,.50,1.5,1.62,1.2,vin=.6);c=T.c
    if u>0:
        if u<.10:flash(T.a,1-u*6)
        x,y=m(.74,.47);k=sai(r(u,0,.10));_arpao(c,x+760*k,y-150*k,.60,rot=-11);q=skia.Path();q.moveTo(x,y);q.lineTo(x+760*k-360,y-150*k+72);c.drawPath(q,tin(ESC,1,34));c.drawPath(q,tin((255,150,90),1,20));T.a[...,:3]=(T.a[...,:3]*np.float32([1,.86,.86])).astype(np.uint8);treme_(T,t,.55,26,.45);letreiro(c,'DE NOVO!',520,900,190,(255,90,90),t=u-.15,rot=-4)
CENAS+=cenas_([(249.42,denovo),(252.1,FT('cone14',.45,.52,1.1,1.45,O_(.38,.52,330,260,1.0),cx1=.40,d=2.4)),(254.4,FT('cone22',.55,.50,1.3,1.42,P_('UM CARAMUJO',1360,880,130,.12))),(255.5,arpao),(263.45,tiro),(265.95,insulina),(274.05,FT('textil01',.42,.48,1.05,1.22,P_('INSULINA COMO ARMA',620,910,120,2.35),d=4.6)),(278.8,min20),(287.1,min30),(291.2,riem),(293.9,min45),(296.85,ninguem),(298.95,rota),(304.45,cinco),(311.7,semdor),(315.7,semanti),(318.15,IL('remedio2',.5,.5,1.05,1.22,d=4.4)),(322.8,serve),(325.05,pradorr),(328.2,boca),(329.57,None)])
