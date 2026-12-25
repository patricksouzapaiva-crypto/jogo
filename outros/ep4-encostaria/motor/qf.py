"""Encerramento (636,10 a 664,10): a cara e a verdade; ele quase encosta de novo; espaço para o próximo vídeo."""
from pecas5 import *
from cenas4 import musgo,_tira as _t6
from q2 import LOR
def _vira(base_,cara,verd,tv,cor=(255,84,84),x=W/2,y=900):
    def f(T,t,g):
        base_(T,t,g);c=T.c
        if t<tv:letreiro(c,cara,x,y,220,BRA,t=t-.08,rot=-3)
        else:u=t-tv;letreiro(c,verd,x,y,200,cor,t=u,rot=-2);u<.09 and flash(T.a,.45);treme_(T,t,tv,12,.2)
    return f
def natureza(T,t,g):# a natureza não mente; a gente é que olha rápido demais
    c=T.c;c.drawPaint(tin((14,8,34)))
    for i in range(6):_t6(c,i,1,g,z=1.05+.025*t,foco=(1 if int(t*5.5)%6==i else 0) if t>1.55 else 0)
    p=tin((14,8,34),.55);c.drawRect(skia.Rect.MakeLTRB(0,0,W,H),p)
    if t<1.5:letreiro(c,'A NATUREZA NÃO MENTE',W/2,590,190,t=t-.12,rot=-2)
    else:letreiro(c,'A GENTE É QUE',W/2,500,180,BRA,t=t-1.55,rot=-2);letreiro(c,'OLHA RÁPIDO DEMAIS',W/2,700,200,t=t-2.2,rot=-2)
    vinheta(T.a,.45);corte(T,t,0,60,.08)
def comenta(T,t,g):# me conta nos comentários em qual dessas você teria caído
    palco(T,g,'roxo');c=T.c;P=ator('coment',2.7,[(0,dict(APONTA,vira=.3)),(.9,dict(se=-16,sd=2,boca=.35,crot=-5)),(1.7,dict(crot=4,boca=.15))],[],semente=71,pisca=True);desenha(c,P(t),520,1040,1.06)
    e=elast(t-.25,2.6,8) if t>.25 else 0;c.save();c.translate(1290,480);c.scale(e,e);q=skia.Path();q.addRoundRect(skia.Rect.MakeLTRB(-470,-230,470,210),70,70);z=skia.Path();z.addPoly([P2(-300,180),P2(-420,350),P2(-130,190)],True);q=skia.Op(q,z,skia.PathOp.kUnion_PathOp);c.drawPath(q,tin(ESC,1,26));c.drawPath(q,tin(BRA));texto(c,'EM QUAL VOCÊ',0,-40,150,ESC,'Bangers');texto(c,'TERIA CAÍDO?',0,120,170,(124,58,220),'Bangers');c.restore();fim_(T,t)
def eu(T,t,g):# eu teria caído no ornitorrinco
    lento(T,'or_nada',t,3.5,.75,1.08,1.24,d=2,cx=.5,cy=.45);letreiro(T.c,'EU? NESSE AQUI',W/2,930,180,t=t-.25,rot=-2)
_CARD=skia.Rect.MakeLTRB(1000,250,1840,722)
def tela_final(T,t,g):# 653,70 -> 664,10 : vai se despedir encostado na árvore, olha o tronco e desiste
    m=musgo(T,min(t,9),g,.66,.60,1.12,1.20,10,ar=.35,cx0=.5,cx1=.5,cred=False,brilho=.80);c=T.c;x0=560;k=dict(NEUTRO)
    keys=[(0,dict(k,te='aberta',mex=-90,mey=-90,mer=-20,td='aberta',mdx=90,mdy=70,mdr=130,boca=.3,vira=.4)),(.6,dict(mex=-120,mey=-110,mer=10)),(1.2,dict(mex=-90,mey=-90,mer=-20)),
          (2.5,dict(tomba=-14,te='aberta',mex=-190,mey=-20,mer=-80,vira=.5,ox=.6,boca=.1,cote=.3)),(3.3,dict(tomba=-14,ox=-1,vira=-.7,crot=-8,abe=1.1,abd=1.1,boca=0)),(4.0,dict(tomba=6,mex=-60,mey=10,mer=-20,td='aberta',mdx=110,mdy=-10,mdr=40,abe=1.4,abd=1.4,se=-22,sd=-22,boca=.6,crot=5,ox=-1)),(4.7,dict(tomba=0,te='punho',mex=-50,mey=70,mer=170,td='aponta',mdx=150,mdy=-40,mdr=70,abe=1.,abd=1.,se=0,sd=-8,boca=.1,ox=.9,vira=.8,crot=0,luz=1.,lampy=-50)),(6.2,dict(mdx=160,mdy=-60,mdr=75,se=-10)),(7.4,dict(mdx=150,mdy=-40,mdr=70,se=0))]
    P=ator('fimq',10.4,keys,[(3.9,'y',-500)],semente=72,pisca=True);p=P(t);v=suave(r(t,4.1,4.8));desenha(c,p,x0+110*v,1040,1.10)
    if 3.35<t<4.5:letreiro(c,'!',850,330,230,t=t-3.4,rot=-8)
    e=elast(t-1.9,2.2,7) if t>1.9 else 0
    if e>0:# moldura do próximo vídeo
        c.save();c.translate(_CARD.centerX(),_CARD.centerY());c.rotate(-1.2*math.sin(g*1.2)*.4);c.scale(e,e);q=skia.Rect.MakeXYWH(-_CARD.width()/2,-_CARD.height()/2,_CARD.width(),_CARD.height());c.drawRoundRect(q.makeOffset(12,18).makeOutset(18,18),30,30,tin(ESC,.45));c.drawRoundRect(q.makeOutset(26,26),34,34,tin(ESC));c.drawRoundRect(q.makeOutset(16,16),28,28,tin(AMAR));c.drawRoundRect(q,14,14,tin((24,14,50)));u=.5+.5*math.sin(g*3);z=skia.Path();z.addPoly([P2(-46,-64),P2(74,0),P2(-46,64)],True);c.drawPath(z,tin(AMAR,.35+.25*u));c.restore()
    letreiro(c,'PRÓXIMO VÍDEO',_CARD.centerX(),870,150,t=t-2.3,rot=-2);t>9.4 and escurece_(T,.0);vinheta(T.a,.35);corte(T,t,0,60,.09);fcred(c,'lonomia17',t)
def loris_(T,t,g):foto(T,'loris_r',t,.55,.80,1.18,1.32,2.2,vin=.55,cred=False);credito(T.c,CR['lo_rosto2'],t+.05)
CENAS=cenas_([(636.1,_vira(loris_,'A FOFA','CARREGAVA VENENO',.95)),(638.3,_vira(FT('am_Heterophrynus00',.53,.45,1.25,1.5,d=2.2),'O MONSTRO','CARREGAVA OS FILHOS',.85,(120,255,170))),(640.5,_vira(FT('cone14',.45,.50,1.02,1.2,d=1.8),'A CONCHA','ATIRAVA',.92)),(642.25,_vira(lambda T,t,g:musgo(T,t,g,.42,.44,1.25,1.4,2.4,ar=.8),'E O MUSGO','ERA UMA MULTIDÃO',.80)),(644.55,natureza),(649.1,comenta),(651.7,eu),(653.7,tela_final),(664.1,None)])
