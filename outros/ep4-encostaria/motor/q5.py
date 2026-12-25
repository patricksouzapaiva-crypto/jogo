"""Caso 5: o casuar (118,27 a 215,07)."""
from pecas5 import *
VEG=((26,86,60),(8,26,30))
def titulo5(T,t,g):palco(T,g,'verde' if 0 else 'roxo');titulo(T,t,5,'O JARDINEIRO')
def dino(T,t,g):# a sombra do bicho na luz, sem mostrar o que é
    ceu_(T,(120,40,40),(20,6,24));c=T.c;halo(c,W*.56,520,760,(255,150,60),.9);k=suave(r(t,0,2.4));ator_(c,'casrec',W*.56+90*(1-k),1010,900+70*k,luz=1.3,cor=(14,6,18),borda=0,sombra=False);capim(c,985,t,(20,16,26),alt=130);motas(c,g,30,(255,190,120));letreiro(c,'ACABARAM?',560,250,170,t=t-1.25,rot=-4);fim_(T,t,.55)
def nome(T,t,g):foto(T,'casuar10',t,.44,.36,1.18,1.32,1.4,vin=.55);letreiro(T.c,'CASUAR',1360,930,260,t=t-.02,rot=-3)
def altura(T,t,g):# quase dois metros, ao lado de uma pessoa de 1,75 m
    ceu_(T,(60,150,140),(20,70,74));c=T.c;y=960;esc=4.05
    for i in range(5):yy=y-i*50*esc;k=sai(r(t,.05+i*.05,.3+i*.05));c.drawLine(250,yy,250+1420*k,yy,tin(BRA,.35,5));k>.5 and texto(c,('0','0,5 m','1 m','1,5 m','2 m')[i],190,yy+14,50,BRA,'Bangers',al='c')
    h=ator_(c,'casrec',1230+260*(1-sai(r(t,0,.3))),y+20,1070,luz=1.5);pessoa(c,560,y+6,175*esc*elast(t-.12,2.6,8) if t>.12 else .01);capim(c,y,t);placa(c,'QUASE 2 METROS',1330,150,120,t-1.05,rot=-2,sem=3);fim_(T,t)
def poeira(c,x,y,t,q=1.):# nuvem de poeira que cobre as pernas na corrida, com contorno de quadrinho
    L=[]
    for i in range(22):
        u=(t*1.9+i/22)%1;a=math.sin(i*12.9898)*43758.5453;a-=math.floor(a);L.append((x-u*760+40*a,y-30-150*u*(.4+a)-18*math.sin(t*20+i),(46+84*math.sin(math.pi*min(1,u*1.25+.18)))*(1-.55*max(0,u-.5)*2)*(.7+.5*a)*q))
    for j in range(7):L.append((x+130-j*78,y-26-26*abs(math.sin(t*19+j*1.7)),(74+16*math.sin(t*23+j*2.1))*q))
    if q>.05:
        for a,b,r_ in L:c.drawCircle(a,b,max(1,r_)+9,tin(ESC))
        for a,b,r_ in L:c.drawCircle(a,b,max(1,r_),tin((222,200,160)))
        for a,b,r_ in L:c.drawCircle(a-r_*.18,b-r_*.22,max(1,r_*.70),tin((246,232,202)))
def corre(T,t,g):# 50 por hora
    c=T.c;ceu_(T,(90,170,120),(24,80,60));f=t*2400
    for i in range(9):x=W-((f*.35+i*270)%(W+400))+200;c.drawOval(skia.Rect.MakeLTRB(x-190,250+40*(i%3),x+190,820),tin((20,86,58),.8))
    for i in range(26):x=W-((f*(1+.05*(i%5))+i*173)%(W+500))+250;yy=120+(i*137)%840;c.drawLine(x,yy,x+260,yy,tin(BRA,.30,6))
    p=abs(math.sin(t*17));ator_(c,'casrec',940+30*math.sin(t*4),985-46*p,900,rot=5*math.sin(t*17),vira=True,luz=1.5);poeira(c,930,930,t,suave(r(t,.0,.35)));capim(c,970,t*3,n=60,sem=int(t*18));letreiro(c,f'{int(50*suave(r(t,.05,.7)))} km/h',420,240,200,t=9,rot=-5);fim_(T,t)
def pula(T,t,g):# mais de um metro
    ceu_(T,(70,120,200),(24,40,96));c=T.c;y=960;k=r(t,.30,1.15);x=mix(1660,430,k);al=430*4*k*(1-k);ator_(c,'casrec',x,y-al+10,620,rot=mix(14,-10,k) if 0<k<1 else 0,luz=1.5,sombra=k in(0,1),ex=1+.06*(k in(0,1)))
    for s in(-1,1):c.drawLine(1050+s*120,y,1050+s*120,y-330,tin(ESC,1,34));c.drawLine(1050+s*120,y,1050+s*120,y-330,tin(BRA,1,18))
    c.drawLine(905,y-300,1195,y-300,tin(ESC,1,34));c.drawLine(912,y-300,1188,y-300,tin((255,70,70),1,18));capim(c,y,t,sem=5);letreiro(c,'+ DE 1 METRO',1500,250,140,t=t-.55,rot=-2);fim_(T,t)
def faca(T,t,g):# a faca que anda
    palco(T,g,'verm');c=T.c;x=mix(-380,W/2,sai(r(t,0,1.0)))+14*math.sin(t*9);p=t*11;y=905-26*abs(math.sin(p));c.save();c.translate(x,y);c.rotate(5*math.sin(p))
    for s,ph in((-1,0),(1,math.pi)):# pernas de ave
        a=math.sin(p+ph)*42;b=max(0,math.cos(p+ph))*46;J=[(s*50,-170),(s*50-a*.4+24,-80-b*.5),(s*50+a,20-b)]
        for w,co in((40,ESC),(24,(150,140,150))):
            q=skia.Path();q.addPoly([P2(*v) for v in J],False);k_=tin(co,1,w);k_.setStrokeCap(skia.Paint.kRound_Cap);k_.setStrokeJoin(skia.Paint.kRound_Join);c.drawPath(q,k_)
            for d in((70,14),(52,-14),(-42,10)):c.drawLine(J[2][0],J[2][1],J[2][0]+d[0],J[2][1]+d[1],k_)
    q=skia.Path();q.moveTo(-105,-170);q.lineTo(105,-170);q.lineTo(105,-560);q.cubicTo(105,-640,40,-720,-60,-800);q.cubicTo(-96,-660,-105,-560,-105,-170);q.close();c.drawPath(q,tin(BRA,1,50));c.drawPath(q,tin(ESC,1,30));c.drawPath(q,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(-105,0),P2(105,0)],[skia.Color(250,252,255),skia.Color(130,146,176)])))
    q=skia.Path();q.moveTo(44,-200);q.lineTo(44,-560);q.quadTo(20,-660,-46,-760);c.drawPath(q,tin(BRA,.8,9))
    for ex in(-34,40):c.drawPath(M.oval(ex,-420,25,34),tin(ESC));c.drawPath(M.oval(ex+7,-430,9,12),tin(BRA))
    c.drawLine(-74,-486,-12,-466,tin(ESC,1,15));c.drawLine(78,-486,18,-466,tin(ESC,1,15));c.restore();k=r((t*1.1)%1.1,.4,.6)
    if 0<k<1:c.save();c.translate(x+40,y-640);c.rotate(k*90);[c.drawLine(-90*math.sin(k*math.pi)*a_,-90*math.sin(k*math.pi)*b_,90*math.sin(k*math.pi)*a_,90*math.sin(k*math.pi)*b_,tin(BRA,1,14)) for a_,b_ in((1,0),(0,1))];c.restore()
    fim_(T,t)
def _onda(T,m,t,g):
    c=T.c;x,y=m(.33,.31)
    for i in range(6):f=(t*.42+i/6)%1;c.drawOval(skia.Rect.MakeLTRB(x-140-1200*f,y-100-820*f,x+140+1200*f,y+100+820*f),tin(BRA,.38*(1-f),20*(1-f)+4))
    k=r(t,.6,3)*(5 if t<4.2 else 11);T.a[...,:3]=np.roll(T.a[...,:3],(int(k*math.sin(g*2*math.pi*9)),int(.4*k*math.sin(g*2*math.pi*7))),(0,1))
    q=skia.Path()
    for i in range(241):
        X=i*8;a=(26+46*r(t,3.8,4.6))*math.sin(X/W*2*math.pi*3.2-g*9)*(.7+.3*math.sin(X*.004+g));q.lineTo(X,950+a) if i else q.moveTo(X,950+a)
    c.drawPath(q,tin(ESC,1,26));c.drawPath(q,tin(AMAR,1,12));t>1.75 and t<4.4 and placa(c,'NO LIMITE DO QUE A GENTE ESCUTA',1330,170,76,t-1.75,rot=-1.5,sem=6)
grave=FT('casuar02',.40,.36,1.12,1.34,_onda,d=6.5,vin=.6)
def _mini(c,x,y,e,cor):ator_(c,'casrec',x,y,e,luz=1.6,sombra=False,borda=5,cor=cor)
def estudo(T,t,g):# 146.7 -> 153.9 : 150 ataques; três em cada quatro
    palco(T,g,'azul');c=T.c
    if t<3.0:n=int(150*suave(r(t,.55,1.45)));letreiro(c,str(n),W/2,650,520,(255,90,90),t=9,rot=-3);letreiro(c,'ATAQUES EM PESSOAS',W/2,880,150,BRA,t=t-1.55,rot=-2);placa(c,'UM ESTUDO CONTOU',560,170,80,t-.05,rot=-2,sem=4)
    else:
        u=t-3.0
        for i in range(4):x=300+i*440;k=r(u,.35+i*.22,.55+i*.22) if i<3 else 0;ator_(c,'casrec',x,720-30*math.sin(math.pi*k),380*elast(u+.2-i*.05,2.6,8),luz=1.6,borda=8 if not k else 14);k and letreiro(c,'!',x+30,400,190,AMAR,t=u-.45-i*.22,rot=6)
        letreiro(c,'3 EM CADA 4',W/2,190,190,t=u-.25,rot=-2);
        if u>1.6:
            placa(c,'GANHAVAM COMIDA DE GENTE',W/2,930,118,u-1.6,cor=(120,255,170),rot=-1.5,sem=5)
            for i in range(3):banana(c,108+i*440,512,elast(u-1.7-i*.1,3,8)*.62,-20+6*math.sin(g*5+i))
    fim_(T,t)
def banana(c,x,y,e,rot=0):
    if e<=0:return
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);q=skia.Path();q.moveTo(-86,-34);q.cubicTo(-50,40,40,52,96,-30);q.lineTo(108,-16);q.cubicTo(60,96,-70,92,-104,-26);q.close();c.drawPath(q,tin(BRA,1,26));c.drawPath(q,tin(ESC,1,14));c.drawPath(q,tin((255,214,50)));c.drawCircle(-94,-32,10,tin((90,60,20)));c.drawCircle(102,-24,9,tin((90,60,20)));c.restore()
def cobra(T,t,g):# mão vazia: ele vai cobrar
    ceu_(T,(70,150,110),(18,60,52));c=T.c;y=985
    P=ator('cobra5',2.6,[(0,dict(NEUTRO,te='aberta',td='aberta',mex=-120,mey=30,mer=-60,mdx=120,mdy=30,mdr=60,se=-8,sd=-8,vira=.3,ox=.6,boca=0)),(.95,dict(vira=.75,ox=1,abe=1.35,abd=1.35,se=-20,sd=-20,boca=.6,mex=-140,mey=-20,mer=-30)),(1.75,dict(tomba=-10,cx=-20,boca=.9,mex=-110,mey=-90,mdx=60,mdy=-90,mer=-10,mdr=-10))],[],semente=21,pisca=False);desenha(c,P(t),560,y,1.06)
    k=sai(r(t,.7,1.5));k2=sai(r(t,1.75,1.95));ator_(c,'casrec',mix(2500,1370,k)-150*k2,y+15,900,rot=2*math.sin(t*9)*(1-k)-5*k2,luz=1.5);capim(c,y-6,t,sem=7);letreiro(c,'CADÊ?',1290,230,220,t=t-1.95,rot=-5);fim_(T,t)
def linha(T,t,g):# desde 1900, duas
    palco(T,g,'roxo');c=T.c;k=sai(r(t,.05,.8));c.drawLine(240,600,240+1440*k,600,tin(ESC,1,34));c.drawLine(240,600,240+1440*k,600,tin(BRA,1,16));letreiro(c,'1900',250,760,110,BRA,t=t-.1,rot=0);letreiro(c,'HOJE',1690,760,110,BRA,t=t-.6,rot=0)
    for i,(a,x) in enumerate((('1926',240+1440*.208),('2019',240+1440*.952))):
        u=t-1.25-i*.28
        if u>0:e=elast(u,2.6,7);c.drawCircle(x,600,46*e,tin(ESC));c.drawCircle(x,600,32*e,tin((255,70,70)));letreiro(c,a,x-(60 if i else 0),500,130,t=u,rot=-3)
    letreiro(c,'SÓ DUAS',W/2,280,230,(255,90,90),t=t-1.2,rot=-3);fim_(T,t)
def _data(s,x,y,t0,e=1.2):return lambda T,m,t,g:t>t0 and folhinha(T.c,s,x,y,e,t-t0,sub='ANO')
irm1=IL('irmaos',.5,.5,1.10,1.22,_data('1926',290,290,.15),d=2.6);irm2=IL('irmaos',.5,.50,1.7,1.35,d=2.8,cy1=.5,vin=.6)
def florida(T,t,g):mapa(T,t,(-60,20),(-81.5,28),420,900,{'United States of America'},'FLÓRIDA',sub='2019',ini=.05,dur=1.1,tl=.95,lx=1360,ly=320,tam=130)
criava=IL('flaquintal',.42,.52,1.08,1.24,_data('75',1640,300,99),d=3.5,cx1=.50,cy1=.50)
def tropeca(T,t,g):img4(T,'balde2',t,.5,.55,1.08,1.24,1.7);treme_(T,t,.75,22,.5)
def naoesp(T,t,g):# a ave que ele criou não esperou: só o olho, e tudo escurece
    lento(T,'ca_olhos',t,1.9,.55,1.05,1.32,d=4.0,cx=.72,cy=.45,brilho=1-.45*r(t,1.0,2.6),vin=.75);escurece_(T,suave(r(t,2.45,2.95)))
def anda1km(T,t,g):
    ceu_(T,(86,160,110),(20,74,56));c=T.c;f=t*700
    for i in range(8):x=W-((f*.4+i*300)%(W+500))+250;c.drawRect(skia.Rect.MakeLTRB(x-34,0,x+34,900),tin((44,62,48)));c.drawOval(skia.Rect.MakeLTRB(x-240,-190,x+240,220),tin((24,96,58)))
    ator_(c,'casrec',W/2+40,985-14*abs(math.sin(t*9)),860,rot=2.5*math.sin(t*9),vira=True,luz=1.5);poeira(c,W/2+30,945,t*.8,.62*suave(r(t,0,.3)));capim(c,972,t*2,sem=int(t*12)%7);placa(c,f'{suave(r(t,.05,1.0))*1.2:.1f} km'.replace('.',','),430,210,150,t+.2,rot=-3,sem=3);fim_(T,t)
def broto_(c,e,n=0):
    """broto vetorial: caule e duas folhas"""
    q=skia.Path();q.moveTo(0,0);q.quadTo(5,-24,0,-44);c.drawPath(q,tin(ESC,1,15*e));c.drawPath(q,tin((120,220,90),1,8*e))
    for s in(-1,1):f=skia.Path();f.moveTo(0,-42);f.cubicTo(s*10,-78,s*46,-78,s*52,-62);f.cubicTo(s*40,-34,s*14,-32,0,-42);f.close();c.drawPath(f,tin(ESC,1,10));c.drawPath(f,tin((110,226,96) if s<0 else (70,190,80)))
def _cem(T,t,g,viva,t0,txt,sub,cor):
    ceu_(T,(96,62,40),(38,22,18));c=T.c;x0,y0,dx,dy=660,140,125,92
    for i in range(100):
        x=x0+(i%10)*dx;y=y0+(i//10)*dy;b=((i%10)+(i//10))*.028;k=elast(t-t0-b,2.4,7) if i in viva else 0
        c.drawOval(skia.Rect.MakeLTRB(x-24,y-9,x+24,y+19),tin((22,12,10)));c.drawOval(skia.Rect.MakeLTRB(x-15,y-8,x+15,y+12),tin((150,96,60) if i not in viva or k<.3 else (110,70,44)))
        if k>0:c.save();c.translate(x,y+4);c.scale(k*.86,k*.86);broto_(c,1);c.restore()
    letreiro(c,txt,300,560,330,cor,t=t-t0,rot=-4);letreiro(c,'EM 100',300,730,130,BRA,t=t-t0-.2,rot=-4);sub and placa(c,sub,310,930,74,t-t0-.5,rot=-2,sem=3);fim_(T,t)
Q4={27,52,68,91}
_esp=ator('espera5',3.2,[(0,dict(NEUTRO,te='punho',td='punho',mex=-60,mey=60,mer=170,mdx=60,mdy=60,mdr=-170,vira=.6,ox=.9,oy=.5,boca=0)),(1.1,dict(oy=.8,crot=8,se=-6)),(1.9,dict(oy=-.1,ox=0,vira=0,crot=0,se=-14,sd=-14,te='aberta',td='aberta',mex=-120,mey=10,mer=-50,mdx=120,mdy=10,mdr=50))],semente=55,pisca=True)
def quatro(T,t,g):# ele espera, espera, e quase nada nasce
    _cem(T,t,g,Q4,2.85,'4','SOZINHAS',(255,140,120))
    if t<2.85:desenha(T.c,_esp(t),330+(-900*entra(r(t,2.55,2.85))),1010,.86)
_fora={5,18,33,49,60,77,84,96};Q92=set(range(100))-_fora
def noventa(T,t,g):# o casuar atravessa a horta; atrás dele, tudo nasce
    _cem(T,t,g,Q92,1.95,'92','DEPOIS DO CASUAR',(130,255,150))
    if t<2.05:x=mix(-420,2350,r(t,.0,2.05));ator_(T.c,'casrec',x,800-30*abs(math.sin(t*13)),760,rot=4*math.sin(t*13),vira=True,luz=1.5);poeira(T.c,x-10,780,t,.72)
def jardim(T,t,g):# o jardineiro com duas facas no pé; o nosso personagem sai de fininho
    ceu_(T,(120,190,120),(28,90,60));c=T.c;y=975;x=1180;h=ator_(c,'casrec',x,y+20,1000,rot=1.5*math.sin(t*3),luz=1.5);e=1000/828.
    hx,hy=x+(72-414)*e+math.sin(t*3)*9,y+20-626*e+(6)*e;c.save();c.translate(hx,hy+20-420*(1-sai(r(t,0,.28))));c.rotate(-7);A=M.oval(0,14,190,38);c.drawPath(A,tin(BRA,1,34));c.drawPath(A,tin(ESC,1,20));c.drawPath(A,tin((236,190,92)));q=skia.Path();q.moveTo(-96,10);q.cubicTo(-92,-110,92,-110,96,10);q.close();c.drawPath(q,tin(ESC,1,16));c.drawPath(q,tin((246,206,112)));q=skia.Path();q.moveTo(-94,-12);q.quadTo(0,14,94,-12);c.drawPath(q,tin((214,50,60),1,20));c.restore()
    capim(c,y,t,sem=9)
    for i,(kx,ky) in enumerate(((x-60,y-50),(x+300,y-60))):
        u=t-1.45-i*.18
        if u>0:
            k=elast(u,2.6,7);c.save();c.translate(kx,ky);c.rotate(200+i*8);c.scale(k*1.2,k*1.2);q=skia.Path();q.moveTo(-22,0);q.lineTo(22,0);q.lineTo(20,-130);q.quadTo(6,-176,-14,-196);q.quadTo(-24,-120,-22,0);q.close();c.drawPath(q,tin(BRA,1,26));c.drawPath(q,tin(ESC,1,14));c.drawPath(q,tin((214,226,244)));c.drawRoundRect(skia.Rect.MakeLTRB(-24,0,24,84),12,12,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-16,8,16,76),8,8,tin((150,80,50)));c.restore()
    v=suave(r(t,1.75,2.9));pa=math.sin(t*15)*r(t,1.75,1.9);P=ator('jard5',3,[(0,dict(NEUTRO,te='aberta',td='joia',mdx=100,mdy=-10,mdr=10,mex=-60,mey=120,mer=190,vira=.5,ox=.7)),(1.5,dict(abe=1.35,abd=1.35,se=-18,sd=-18,vira=.6,ox=.9,oy=.8,td='aberta',mdx=90,mdy=-60,mdr=20)),(1.8,dict(vira=-.6,ox=.9,oy=.3))],[],semente=22,pisca=False)
    p=P(t);p.pey=-26*max(0,pa);p.pdy=-26*max(0,-pa);desenha(c,p,430-v*850,1010,1.0);fim_(T,t)
def cai(T,t,g):# a semente cai na água e pousa ao lado de uma concha
    ceu_(T,(30,150,190),(6,40,84));c=T.c
    for i in range(5):
        p=skia.Path();x=200+i*380+40*math.sin(g*.7+i);p.addPoly([P2(x,-20),P2(x+110,-20),P2(x-170,H),P2(x-420,H)],True);q=tin(BRA,.07);q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,24));c.drawPath(p,q)
    bolhas(c,g,18);q=skia.Path();q.moveTo(-10,900);q.cubicTo(500,850,1300,950,W+10,880);q.lineTo(W+10,H+10);q.lineTo(-10,H+10);q.close();c.drawPath(q,tin(ESC,.5,14));c.drawPath(q,tin((236,206,150)));ator_(c,'conrec',1150,900,175,rot=72,luz=1.15,sombra=False,ancora=.5);k=suave(r(t,0,1.1));y=mix(-60,900,k);x=800+40*math.sin(t*5)*(1-k);c.save();c.translate(x,y);c.rotate(200*k);o=M.oval(0,0,34,25);c.drawPath(o,tin(ESC,1,14));c.drawPath(o,tin((150,84,48)));c.drawPath(M.oval(-10,-8,9,6),tin(BRA,.5));c.restore();fim_(T,t,.45)
CENAS=cenas_([(118.27,titulo5),(120.3,dino),(122.6,GP('ca_cabeca',0,.66,.45,fim=1.62)),(125.1,nome),(125.7,altura),(127.75,corre),(129.45,pula),(131.1,GP('ca_pe2',.95,.9,.98,d=2.0)),(132.5,RL('ca_garra2',1.75,.62,1.35,1.75,.55,.45,P_('ATÉ 12 cm',1330,860,150,.95,rot=-3),O_(.50,.52,210,250,.35),d=2.6)),(135.0,faca),(137.15,grave),(144.35,RL('ca_olhos',2.0,.6,1.05,1.25,.75,.5,d=2.4)),(146.7,estudo),(153.95,GP('ca_come',2.65,.9,.44,P_('GENTE = COMIDA',1270,900,110,1.0,rot=-2))),(156.35,cobra),(158.95,GP('ca_frente',3.3,.8,.5,z=1.32,d=1.2)),(160.1,GP('ca_perfil',1.2,.8,.46,P_('MUITO RARO',560,900,140,1.05,cor=(120,255,170)))),(162.35,linha),(165.65,irm1),(168.05,irm2),(171.2,florida),(173.95,criava),(177.6,tropeca),(179.0,naoesp),(183.7,GP('ca_ovos',4.05,.75,.98,z=1.24,d=2.5)),(185.95,FT('casuar00',.55,.42,1.05,1.18)),(187.55,GP('ca_ovos2',.1,.9,.98,P_('O PAI CHOCA',1370,250,120,.55),z=1.24)),(189.2,RL('ca_filhote',.85,.72,1.12,1.18,.9,.3,P_('9 MESES SOZINHO',620,930,110,1.75),d=4.2)),(193.55,GP('ca_folha',.05,.8,.46,z=1.31)),(195.0,FT('casuar21',.45,.55,1.1,1.22,vin=.4)),(196.05,anda1km),(197.35,FT('casuar14',.46,.48,1.15,1.35,P_('SEMENTES',1350,870,140,.45,alvo=(.50,.55)))),(198.85,quatro),(203.9,noventa),(207.95,IL('broto',.5,.55,1.25,1.04,d=3.0,vin=.55)),(210.85,jardim),(213.75,cai),(215.07,None)])
