"""Final: a parede do RH com os seis crachás, o boto que vai embora e volta, a pergunta, o Larry e a tela do próximo vídeo."""
from aux7 import *
from aux6 import _f
_k=dict
from g7 import _mesinha
def _retmex(g):
    def f(c,q):c.drawRect(q,G_((0,q.top()),(0,q.bottom()),(54,184,200),(14,74,122)));mexilhao(c,q.centerX(),q.bottom()-90,1.0,.5+.35*math.sin(g*3),g)
    return f
CR6=[(0,0,'6','FELICIA',lambda g:fotinha('r_furao',400,8),'A GENTE COMPROU',832.09),(1,0,'3','RONIN',lambda g:fotinha('r_rato',400,6),'A GENTE TREINOU',834.55),(2,0,'2','JACK',lambda g:fotinha('r_babuino',470,60),'A GENTE CONTRATOU',836.80),(0,1,'5','CASTORES',lambda g:fotinha('r_castor',410,8),'SE CONTRATARAM',838.98),(1,1,'4','MEXILHÕES',_retmex,'SÓ ESTÃO ALMOÇANDO',841.35),(2,1,'1','O BOTO',lambda g:fotinha('r_boto',330,-60),'VAI EMBORA QUANDO QUER',844.40)]
_P6=lambda i,j:(-690+i*690,-235+j*500)
def _parede(c,G,g,x,y,z,rot=0,ent=9.):
    c.drawPaint(G_((0,0),(0,H),(74,46,140),(34,18,78)));c.save();c.translate(W/2,540);c.scale(z,z);c.rotate(rot);c.translate(-x,-y);q=skia.Rect.MakeLTRB(-1080,-545,1080,545);c.drawRoundRect(q.makeOutset(34,34),30,30,tin(ESC));c.drawRoundRect(q.makeOutset(24,24),24,24,tin((170,108,62)));c.drawRect(q,tin((214,160,104)));rg=np.random.default_rng(3);[c.drawCircle(float(rg.uniform(-1070,1070)),float(rg.uniform(-535,535)),float(rg.uniform(2,6)),tin((160,108,64),.6)) for _ in range(260)];c.drawRect(q,tin(ESC,1,8))
    for k,(i,j,num,nome,ret,pat,t0) in enumerate(CR6):
        u=ent-k*.10
        if u<=0:continue
        X,Y=_P6(i,j);s=mix(2.0,1,entra(r(u,0,.18)));c.save();c.translate(X,Y);c.scale(s,s);cracha(c,0,0,num,nome,[('PATRÃO',pat,G-t0-.45)],ret(g),(-2,1.5,-1,1.6,-1.6,2)[k],.445,g,cordao=False);c.drawCircle(0,-200,20,tin(ESC));c.drawCircle(-1,-202,13,tin(VERM));c.drawCircle(-5,-206,4,tin(BRA));c.restore()
    c.restore()
def _giro(T,t,g,d):
    G=832.09+t;c=T.c;x,y,z=0.,0.,.86
    for k,(i,j,_a,_b,_c,_d,t0) in enumerate(CR6):
        q=suave(r(G,t0-.02,t0+.50));X,Y=_P6(i,j);x,y,z=mix(x,X,q),mix(y,Y,q),mix(z,2.0,q)
    pul=sum(math.sin(math.pi*r(G,k[6],k[6]+.50))*.34 for k in CR6[1:]);_parede(c,G,g,x,y,z-pul+.05*math.sin(g*.9),.6*math.sin(g*.7),9)
def _vai(T,t,g,d):# é o único que pode ir embora a hora que quiser ... e volta
    c=T.c;grad(c,(255,206,130),(240,130,96));raios(c,W/2,560,14,(255,244,190),.18,g*.06);onda(c,640,g,((86,126,150),(24,56,92)));k=suave(r(t,.0,1.5));v=t-2.05;x=mix(900,2150,k)
    if v<0:barb(c,x,690,mix(1.9,1.2,k)) if x<W+100 else None
    else:
        u=r(v,.0,1.0);x=mix(2050,820,u);y=760-420*math.sin(math.pi*u)
        if u<1:bicho(c,'r_boto',x,y+160,420,0,rot=mix(38,-42,u),flip=True)
        else:barb_(c,mix(820,620,suave(r(v,1.,2.4))),700,1.7,True)
    onda(c,740,g+1,((74,112,140),(20,48,84)));t<2.05 and letreiro(c,'VAI EMBORA...',W/2,960,190,BRA,t=t-.35,rot=-2);v>0 and letreiro(c,'E VOLTA!',W/2,960,240,t=v-.05,rot=-3)
from e1 import barb
def barb_(c,x,y,e,flip):c.save();c.translate(x,y);flip and c.scale(-1,1);barb(c,0,0,e);c.restore()
def _170(T,t,g,m,d):letreiro(T.c,'HÁ MAIS DE 170 ANOS',W/2,300,165,t=t-.20,rot=-2)
def _qual(T,t,g,d):# qual deles você contratava amanhã? os seis em fila; as luzes passeiam
    from pec7 import sala
    c=T.c;z=1.02+.04*r(t,0,d);c.save();zoomc(c,z,W/2,700);sala(c,None,g,.45,relogio=False);f=(t*3.2)%6;B6=[('r_furao',330),('r_castor',370),(None,0),('r_rato',360),('r_babuino',470),('r_boto',300)]
    for i,(n,alt) in enumerate(B6):
        x=200+i*304;on=int(f)==i;on and (c.drawPath(_tri(x),macio((255,240,170),.45,24)));b=14*abs(math.sin(f*math.pi)) if on else 0;sombra(c,x,1000,120)
        if n is None:_mesinha(c,x,930,.9);mexilhao(c,x-26,916-b,.82,.3+.6*on,g)
        elif n=='r_boto':
            q=skia.Path();q.addPoly([P2(x-150,820),P2(x+150,820),P2(x+128,1000),P2(x-128,1000)],True);bicho(c,n,x,880-b,alt,0,rot=-8);c.drawPath(q,tin(ESC,1,22));c.drawPath(q,tin((80,170,214)));c.drawLine(x-146,846,x+146,846,tin((210,244,255),1,9))
        else:bicho(c,n,x,1004-b,alt,0)
    c.restore();letreiro(c,'QUAL VOCÊ CONTRATAVA?',W/2,230,165,t=t-1.0,rot=-2)
def _tri(x):p=skia.Path();p.addPoly([P2(x-50,-20),P2(x+50,-20),P2(x+170,1040),P2(x-170,1040)],True);return p
def _jack(T,t,g,d):c=T.c;raios(c,1330,600,14,AMAR,.14,g*.2);bicho(c,'r_babuino',1350,1050+(1-volta(r(t,.15,.42),1.4))*800,820+6*math.sin(g*4),0);t>.62 and selo_(c,'CONTRATADO',1350,840,t-.66,cor=VERDE_,rot=-7,tam=140)
def _larry(T,t,g,d):
    from pec7 import sala
    c=T.c;c.save();zoomc(c,1.04+.06*r(t,0,d),W/2,700);sala(c,None,g,.4,relogio=False);mesa_(c,g);b=1+.02*math.sin(g*2.4);c.save();c.translate(1300,770);c.scale(1,b);bicho(c,'r_larry',0,0,330,0);c.restore();[letreiro(c,'Z',1440+j*66,470-j*70-16*math.sin(g*2+j),90+j*22,BRA,t=t-.3-j*.2,rot=8) for j in range(3)];c.restore();letreiro(c,'VOU PENSAR...',1290,1010,150,t=t-.55,rot=-2)
def mesa_(c,g):
    c.drawRoundRect(skia.Rect.MakeLTRB(860,760,1760,830),16,16,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(870,770,1750,820),10,10,tin((176,108,62)))
    for x in(920,1690):c.drawRect(skia.Rect.MakeLTRB(x-26,828,x+26,1040),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(x-17,828,x+17,1032),tin((130,76,46)))
KZ=[(0,P_(te='punho',td='aponta',mdx=170,mdy=-90,mdr=60,vira=.5,ox=.9,oy=-.3,luz=1,lampy=-40,se=-10,sd=-10,boca=.3)),(3.2,P_(te='aberta',td='punho',mex=-140,mey=-60,mer=-40,vira=.2,ox=.3,luz=.8,lampy=-30,boca=.3)),(6.2,P_(te='punho',td='punho',vira=-.5,ox=-.8,oy=.5,luz=.5)),(8.3,P_(te='punho',td='aponta',mdx=170,mdy=-90,mdr=60,vira=.5,ox=.9,oy=-.3,luz=1,lampy=-40,se=-10,sd=-10,boca=.3)),(11.5,P_(te='aberta',td='aberta',mex=-150,mey=-90,mer=-40,mdx=150,mdy=-90,mdr=40,luz=1,lampy=-110,boca=.4,se=-14,sd=-14)),(13.6,P_(te='aberta',td='punho',mex=-140,mey=-60,mer=-40,vira=.3,ox=.4,luz=1,lampy=-30,boca=.4,crot=6))]
def _tela(T,t,g,d):# espaço do próximo vídeo; embaixo, os contratados passam indo para o trabalho; o larry dorme na mesa
    c=T.c;q=skia.Rect.MakeXYWH(1010,96,810,456);c.drawRoundRect(q.makeOffset(12,20),26,26,tin(ESC,.5));c.drawRoundRect(q.makeOutset(16,16),30,30,tin(ESC));c.drawRoundRect(q.makeOutset(9,9),24,24,tin(AMAR));c.drawRoundRect(q,16,16,tin((30,18,62)));pul=.5+.5*math.sin(g*3);c.save();c.translate(q.centerX(),q.centerY());c.scale(1+.05*pul,1+.05*pul);p=skia.Path();p.moveTo(-46,-62);p.lineTo(70,0);p.lineTo(-46,62);p.close();c.drawPath(p,tin(ESC,1,18));c.drawPath(p,tin(AMAR));c.restore();letreiro(c,'PRÓXIMO VÍDEO',q.centerX(),650,92,BRA,t=t-.4,rot=-2)
    chefe(c,ator('eftela',d,KZ,[(.1,'y',-300)],semente=151)(t),470,850,.86);c.drawRect(skia.Rect.MakeLTRB(0,900,W,H),tin((30,16,58),.62));c.drawLine(0,900,W,900,tin(ESC,1,7))
    for n,q0,alt in(('r_rato',1.6,170),('r_castor',3.7,200),('r_babuino',5.9,240),('r_furao',8.2,170),('r_rato',10.4,170),('r_castor',12.3,200)):
        x=-160+(t-q0)*560
        if -160<x<W+200:b=16*abs(math.sin(t*9+q0));c.drawOval(skia.Rect.MakeLTRB(x-80,1012,x+80,1036),macio((8,2,20),.6,8));bicho(c,n,x,1024-b,alt,0,rot=3*math.sin(t*9+q0))
    fecha_preto(T,t,d-.7,d-.05)
_T=[(832.09,pal('giro7',_giro,None)),(846.40,pal('vaivolta',_vai,None,.3)),(849.40,vid('170','banda',2.6,(1.02,1.10,.5,.5),_170)),(852.40,pal('qual7',_qual,None)),(856.10,func('jackf',[(0,P_(**COMUM)),(.1,dict(MOSTRA,boca=.4))],[(.1,'y',-240)],x=560,e=1.06,esq='roxo',sem=152,dur=1.7,frente=_jack)),
(857.74,func('larryf',[(0,P_(**COMUM)),(.35,dict(PENSA))],[],x=500,e=1.0,esq=None,sem=153,dur=1.8,atras=_larry)),(859.45,pal('tela7',_tela,'roxo',.3)),(875.87,None)]
CENAS=fecha(_T)
