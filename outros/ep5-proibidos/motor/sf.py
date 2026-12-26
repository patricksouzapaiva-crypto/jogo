"""Encerramento (595,0 a 629,0): as seis portas se fecham; a melhor coisa é não ir; ele quase pisa e desiste; espaço do próximo vídeo."""
from pec5 import *
from g5 import _portas
import mais
ORD=(0,1,2,4,5) # todas menos a 3 (índice 3), que é a única trancada por fora
def _den(cor):
    def d(c,q):c.drawRect(q,skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(q.centerX(),q.centerY()),q.height()*.6,[skia.Color(255,250,220),skia.Color(*cor)])))
    return d
_D=[_den(c) for c in((255,150,60),(120,200,250),(120,90,60),(150,230,140),(110,230,230),(90,190,110))]
def _ferrolho(c,x,y,e,k,fora):
    """cadeado: por fora (na folha) ou por dentro (visto num vão ao lado da porta)"""
    if k<=0:return
    s=elast(k,2.6,8);c.save();c.translate(x,y);c.scale(e*s,e*s);a=skia.Path();a.addArc(skia.Rect.MakeLTRB(-30,-78,30,-10),180,180);a.moveTo(-30,-44);a.lineTo(-30,-16);a.moveTo(30,-44);a.lineTo(30,-16);c.drawPath(a,tin(ESC,1,30));c.drawPath(a,tin((214,220,234),1,14));q=skia.Path();q.addRoundRect(skia.Rect.MakeLTRB(-50,-22,50,58),14,14);c.drawPath(q,tin(ESC,1,16));c.drawPath(q,tin(VERM if fora else (90,210,130)));c.drawCircle(0,10,11,tin(ESC));c.drawLine(0,12,0,36,tin(ESC,1,10));c.restore()
def _cena(T,t,g,ab,luz,z=1.,ox=W/2,k=0.,cad=lambda c:None):
    c=T.c;c.save();c.translate(mix(W/2,W/2,k),600);c.scale(z,z);c.translate(-mix(W/2,ox,k),-600);corredor(c,g);_portas(c,t,g,luz=luz,ab=ab,dentro=lambda i:_D[i]);cad(c);c.restore()
PX=lambda i:W/2+(i-2.5)*296
def f_repara(T,t,g):# repara numa coisa: as seis portas entreabertas
    k=suave(r(t,.2,3.));_cena(T,t,g,lambda i:.42+.03*math.sin(g*1.3+i),lambda i:.7+.1*math.sin(g*2+i),z=mix(1.0,1.08,k));letreiro(T.c,'REPARA',W/2,1010,170,BRA,t=t-1.85,rot=-2);vinheta(T.a,.5);abre_preto(T,t,.6)
def f_um(T,t,g):# um deles foi fechado pra proteger a gente
    k=suave(r(t,0,.6));f=entra(r(t,.65,.95));_cena(T,t,g,lambda i:.42*(1-f) if i==3 else .42,lambda i:(.7 if i!=3 else mix(.8,1.,f)),z=mix(1.08,1.75,k),ox=PX(3),k=k,cad=lambda c:_ferrolho(c,PX(3)+4,838-44,.80,t-1.0,True));s=max(0,1-(t-.95)/.2) if t>.95 else 0;treme5(T,int(14*s*math.cos(t*90)),0);letreiro(T.c,'PRA PROTEGER A GENTE',W/2,190,150,t=t-1.12,rot=-2);vinheta(T.a,.5)
def f_cinco(T,t,g):# os outros cinco foram fechados pra se proteger da gente
    c=T.c;K=(.45,.80,1.15,1.50,1.85);fe={j:entra(r(t,q,q+.22)) for j,q in zip(ORD,K)};_cena(T,t,g,lambda i:0. if i==3 else .42*(1-fe[i]),lambda i:.35 if i==3 else mix(.7,.45,fe[i]),z=1.04,cad=lambda c:([_ferrolho(c,PX(j)+4,838-44,.62,t-q-.22,False) for j,q in zip(ORD,K)],_ferrolho(c,PX(3)+4,838-44,.62,9,True)));s=max([0]+[1-(t-q-.2)/.14 for q in K if 0<=t-q-.2<.14]);treme5(T,int(10*s*math.cos(t*90)),0);letreiro(c,'PRA SE PROTEGER',W/2,196,150,BRA,t=t-2.0,rot=-2);letreiro(c,'DA GENTE',W/2,1015,190,t=t-3.0,rot=-2);vinheta(T.a,.5)
def f_melhor(T,t,g):# às vezes, a melhor coisa que dá pra fazer por um lugar... é não ir
    i=0 if t<1.35 else (1 if t<2.65 else 2);n,x0,d=(('atoba1',0,1.4),('tartaruga',1.35,1.3),('mataverde',2.65,3.6))[i];u=t-x0
    if i==0:fot(T,n,u,.5,.42,1.08,1.2,d)
    else:filme(T,n,u,.6,d,1.,1.03,1.14,.5,.5)
    c=T.c
    if i==2 and u>1.0:escuro(T,.25*r(u,1.2,1.7));letreiro(c,'NÃO IR.',W/2,600,330,t=t-4.13,rot=-2)
def f_conta(T,t,g):# qual dessas portas você teria vontade de abrir?
    c=T.c;corredor(c,g);_portas(c,t,g,luz=lambda i:(1. if int(t*4)%6==i else .25));c.drawPaint(tin((10,4,26),.45));P=ator('f_conta',3.2,[(0,dict(APONTA,vira=.3)),(.9,dict(se=-16,sd=2,boca=.35,crot=-5)),(1.9,dict(crot=4,boca=.15))],[],semente=71,pisca=True);desenha(c,P(t),470,1046,1.06);e=elast(t-.25,2.6,8) if t>.25 else 0
    c.save();c.translate(1290,470);c.scale(e,e);q=skia.Path();q.addRoundRect(skia.Rect.MakeLTRB(-500,-230,500,210),70,70);z=skia.Path();z.addPoly([P2(-300,180),P2(-450,350),P2(-130,190)],True);q=skia.Op(q,z,skia.PathOp.kUnion_PathOp);c.drawPath(q,tin(ESC,1,26));c.drawPath(q,tin(BRA));texto(c,'QUAL PORTA',0,-40,170,(124,58,220),'Bangers');texto(c,'VOCÊ ABRIRIA?',0,120,160,ESC,'Bangers');c.restore();vinheta(T.a,.4);corte(T,t,0,60,.1)
def f_caverna(T,t,g):filme(T,'mlago',t,.6,1.8,1.,1.04,1.16,.5,.5);letreiro(T.c,'EU? A CAVERNA!',W/2,960,200,t=t-.45,rot=-2)
_CARD=skia.Rect.MakeLTRB(1000,250,1840,722)
def onda(c,y,g,j):
    q=skia.Path()
    for x in range(-20,W+41,20):yy=y+8*math.sin(x*.012+g*2+j);q.moveTo(x,yy) if x==-20 else q.lineTo(x,yy)
    c.drawPath(q,tin((150,210,230),.5,6))
def aviso(c,x,y,e):
    c.save();c.translate(x,y);c.rotate(4);c.scale(e,e);q=skia.Rect.MakeLTRB(-14,-150,14,20);c.drawRect(q.makeOutset(8,8),tin(ESC));c.drawRect(q,tin((150,104,66)));q=skia.Rect.MakeLTRB(-150,-240,150,-110);c.drawRoundRect(q.makeOutset(9,9),14,14,tin(ESC));c.drawRoundRect(q,9,9,tin((214,160,100)));[c.drawLine(-140,-240+k*43,140,-238+k*43,tin((150,104,66),1,4)) for k in(1,2)];texto(c,'NÃO PISA!',0,-150,74,ESC,'Bangers');c.restore()
def f_tela(T,t,g):# 615,95 -> 629,0: vai pisar na areia preta, olha o próprio pé no ar, desiste e sai na ponta dos pés
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,760)],[skia.Color(70,46,130),skia.Color(255,170,110)])));c.drawCircle(860,560,110,tin((255,236,180)));halo(c,860,560,420,(255,220,150),.5);c.drawRect(skia.Rect.MakeLTRB(0,640,W,H),tin((40,96,140)));c.drawLine(0,640,W,640,tin(ESC,1,9))
    # ilha preta de vulcão ao fundo
    q=skia.Path();q.moveTo(1130,646);q.cubicTo(1280,600,1330,470,1420,440);q.lineTo(1500,440);q.cubicTo(1590,480,1640,600,1800,646);q.close();c.drawPath(q,tin(ESC,1,16));c.drawPath(q,tin((44,34,48)));fumo(c,1460,446,g,16,4,64,(240,236,244),.7,300,90,30)
    for j in range(3):onda(c,716+j*50,g,j)
    a=skia.Path();a.moveTo(-20,H+20);a.lineTo(-20,900);a.cubicTo(300,868,520,930,760,936);a.cubicTo(1100,944,1500,930,W+20,960);a.lineTo(W+20,H+20);a.close();o=skia.Path();o.addPath(a);o.offset(0,-22);c.drawPath(o,tin(BRA,.9));c.drawPath(a,tin((34,28,38)));c.drawPath(a,tin(ESC,1,8));rg=np.random.default_rng(6);[c.drawCircle(float(rg.uniform(0,W)),float(rg.uniform(965,H)),float(rg.uniform(1.5,5)),tin((96,84,104),.7)) for _ in range(150)]
    pd=skia.Path();pd.addPoly([P2(-20,H+20),P2(-20,868),P2(90,850),P2(380,858),P2(472,880),P2(510,960),P2(530,H+20)],True);c.drawPath(pd,tin(ESC,1,16));c.drawPath(pd,tin((120,104,140)));[c.drawPath(seg(*l),tin((78,66,98),1,8)) for l in(((40,900),(180,916),(300,898)),((260,960),(350,950),(410,980)),((60,1000),(200,1010)))]
    aviso(c,790,1006,.92)
    k=dict(NEUTRO,ox=.4,vira=.3);K=[(0,dict(k,te='aberta',mex=-96,mey=-90,mer=-20,td='aberta',mdx=90,mdy=70,mdr=130,boca=.3)),(.7,dict(k,te='aberta',mex=-124,mey=-110,mer=10,td='aberta',mdx=90,mdy=70,mdr=130,boca=.2)),(1.7,dict(k,te='aberta',td='aberta',mex=-90,mey=-90,mer=-20,mdx=90,mdy=70,mdr=130,boca=.25)),
     (2.6,dict(k,te='aberta',td='aberta',mex=-140,mey=0,mer=-70,mdx=150,mdy=-10,mdr=60,pdx=150,pdy=-80,pdr=6,tomba=-8,oy=.7,ox=.7)),(3.5,dict(k,te='aberta',td='aberta',mex=-150,mey=-20,mer=-70,mdx=150,mdy=-30,mdr=60,pdx=170,pdy=-30,pdr=14,tomba=-10,oy=1,ox=.8,abe=1.1,abd=1.1)),
     (4.4,dict(k,te='aberta',td='aberta',mex=-160,mey=-30,mer=-70,mdx=160,mdy=-40,mdr=60,pdx=170,pdy=-60,pdr=0,tomba=-6,crot=6,oy=1,ox=.9,abe=1.45,abd=1.45,se=-24,sd=-24,boca=.5)),(5.4,dict(k,te='aberta',td='aberta',mex=-150,mey=-20,mer=-70,mdx=150,mdy=-20,mdr=60,pdx=150,pdy=-60,pdr=0,ox=0,oy=0,vira=0,abe=.7,abd=.7,se=4,sd=4,boca=0)),
     (6.0,dict(NEUTRO,te='punho',td='punho',mex=-80,mey=-50,mer=0,mdx=80,mdy=-50,mdr=0,vira=-.6,ox=-1,oy=0,abe=1,abd=1,se=-8,sd=-8,boca=.05)),(13.2,dict(NEUTRO,te='punho',td='punho',mex=-80,mey=-50,mer=0,mdx=80,mdy=-50,mdr=0,vira=-.6,ox=-1,boca=.05))]
    P=ator('f_tela',13.2,K,[(4.35,'y',-420)],semente=77,pisca=True);p=P(t);u=max(0,t-6.3);an=mix(0,-660,r(u,0,3.6));ph=u*2.2*2*math.pi*.55
    if 0<u<3.7:# ponta dos pés: um pé de cada vez, com o corpo subindo
        s1,s2=max(0,math.sin(ph)),max(0,-math.sin(ph));p=p.copia() if hasattr(p,'copia') else p;p.pey-=54*s1;p.pdy-=54*s2;p.y-=16*abs(math.sin(ph));p.per=getattr(p,'per',0)+26;p.pdr+=26
    X=385+an;desenha(c,p,X,866,.98,sombra=False) if X>-250 else None
    if 4.35<t<5.35:letreiro(c,'!',720,330,240,t=t-4.4,rot=-8)
    e=elast(t-3.4,2.2,7) if t>3.4 else 0
    if e>0:
        c.save();c.translate(_CARD.centerX(),_CARD.centerY());c.rotate(-.5*math.sin(g*1.2));c.scale(e,e);q=skia.Rect.MakeXYWH(-_CARD.width()/2,-_CARD.height()/2,_CARD.width(),_CARD.height());c.drawRoundRect(q.makeOffset(12,18).makeOutset(18,18),30,30,tin(ESC,.45));c.drawRoundRect(q.makeOutset(26,26),34,34,tin(ESC));c.drawRoundRect(q.makeOutset(16,16),28,28,tin(AMAR));c.drawRoundRect(q,14,14,tin((24,14,50)));u_=.5+.5*math.sin(g*3);z=skia.Path();z.addPoly([P2(-46,-64),P2(74,0),P2(-46,64)],True);c.drawPath(z,tin(AMAR,.35+.25*u_));c.restore()
    letreiro(c,'PRÓXIMO VÍDEO',_CARD.centerX(),880,150,t=t-3.7,rot=-2)
    if t<3.0:letreiro(c,'PARECE MENTIRA?',1330,330,170,t=t-1.05,rot=-3)
    vinheta(T.a,.35);corte(T,t,0,60,.09);fecha_preto(T,t,12.4,13.02)
_T=[(595.0,f_repara),(598.05,f_um),(600.62,f_cinco),(605.12,f_melhor),(610.95,f_conta),(614.22,f_caverna),(615.95,f_tela),(629.0,None)]
CENAS=[(a,_T[i+1][0],f) for i,(a,f) in enumerate(_T[:-1])]
