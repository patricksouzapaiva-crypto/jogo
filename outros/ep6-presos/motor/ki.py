"""Intervalo: os ratos acusados na Argentina."""
from aux6 import *
KI=[(0,dict(NEUTRO,te='aponta',td='punho',mex=-120,mey=-120,mer=-10,cote=.4,boca=.4,luz=1,lampy=-40)),(1.7,dict(NEUTRO,te='aberta',td='aberta',mex=-150,mey=-10,mer=-40,mdx=150,mdy=-10,mdr=40,boca=.3,se=-10,sd=-10)),(3.0,dict(NEUTRO,te='punho',td='punho',crot=9,ox=.7,oy=-.3,se=-12,sd=4))]
def c_rapido(T,t,g,d):
    """289.97 -> 294.20 : rapidinho, antes do próximo: injustiça também tem ao contrário"""
    c=T.c;p=ator('kirap',d,KI,[(1.7,'y',-420)],semente=81)(t);delegado(c,p,520,1070,1.02)
    if t<1.75:letreiro(c,'RAPIDINHO!',1330,520,230,t=t-.10,rot=-4)
    else:
        k=volta(r(t,2.75,3.15),1.3);letreiro(c,'INJUSTIÇA',1330,400,210,BRA,t=t-1.80,rot=-2);c.save();c.translate(1330,640);c.rotate(180*k);c.translate(0,60);t>2.6 and letreiro(c,'AO CONTRÁRIO',0,0,170,t=t-2.55,rot=0);c.restore()
def x_dep(T,t,g,m,d):placa(T.c,'ARGENTINA',420,170,130,t+.4,rot=-2,sem=4);t<2.4 or letreiro(T.c,'6 TONELADAS',W/2,985,210,BRA,t=t-2.45,rot=-2)
def x_falta(T,t,g,m,d):x,y=m(.5,.42);laco(T.c,x,y,300,370,t-.10,cor=VERM);letreiro(T.c,'FALTAM 540 KG',W/2,985,210,VERM,(150,10,30),t=t-.85,rot=-2)
def x_juiz(T,t,g,m,d):placa(T.c,'4 POLICIAIS',520,960,130,t-.35,rot=-2,sem=5)
def x_foram(T,t,g,m,d):letreiro(T.c,'FORAM OS RATOS',W/2,985,190,t=t-.05,rot=-2);bate(T,t,.05,12)
def x_comeram(T,t,g,m,d):
    s=math.exp(-t*3);treme5(T,int(7*s*math.sin(t*80)),0);letreiro(T.c,'ELES COMERAM!',W/2,985,190,VERM,(150,10,30),t=t-.05,rot=-2)
def x_nojo(T,t,g,m,d):
    c=T.c;t>2.3 and selo_(c,'NÃO É COMIDA',560,890,t-2.35,cor=(214,40,60),rot=-6,tam=130)
def x_morto(T,t,g,m,d):
    x,y=m(.80,.42);placa(T.c,'RATOS MORTOS: 0',W/2,960,150,t-1.15,rot=-2,sem=5)
def c_oito(T,t,g,d):
    """315.95 -> 318.40 : oito policiais foram demitidos"""
    c=T.c
    for i in range(8):
        x=W/2+(i-3.5)*220;u=t-.05-i*.05;k=volta(r(u,0,.25),1.4);y=mix(H+500,820,k);pessoa(c,x,y,1.75,(20,12,48));c.save();q=t-1.05-i*.04;dy=-0 if q<0 else -260*q+900*q*q;c.translate(x,y-96+dy);c.rotate(0 if q<0 else 220*q*(1 if i%2 else -1));c.drawRoundRect(skia.Rect.MakeLTRB(-54,-34,54,12),20,20,tin(ESC,1));c.drawRoundRect(skia.Rect.MakeLTRB(-48,-29,48,6),16,16,tin((60,70,170)));c.drawRoundRect(skia.Rect.MakeLTRB(-62,4,62,20),8,8,tin(ESC));c.drawCircle(0,-12,9,tin(AMAR));c.restore()
    selo_(c,'DEMITIDOS',W/2,560,t-1.0,cor=(214,40,60),rot=-6,tam=230);letreiro(c,'8 POLICIAIS',W/2,240,190,t=t-.10,rot=-2)
def x_livres(T,t,g,m,d):selo_(T.c,'EM LIBERDADE',W/2,170,t-1.15,cor=(30,150,84),rot=-3,tam=150)
_L=[(289.97,pal('rapido',c_rapido,'azul')),(294.20,des('dep','i_deposito',(.5,.5,1.12,1.0),x_dep)),(299.55,des('falta','i_deposito',(.5,.45,1.5,1.75,.5,.42),x_falta)),(302.60,des('juiz','i_juiz',(.5,.5,1.04,1.14),x_juiz)),(305.05,des('foram','i_juiz',(.72,.62,1.75,2.05,.74,.64),x_foram)),(306.45,des('comeram','i_tribunal',(.5,.5,1.05,1.14),x_comeram)),(307.95,des('nojo','i_nojo',(.5,.5,1.04,1.28,.45,.52),x_nojo)),(312.90,des('morto','i_tribunal',(.6,.5,1.3,1.6,.70,.48),x_morto)),(315.95,pal('oito_',c_oito,'roxo')),(318.40,des('livres','i_livres',(.5,.5,1.22,1.04,.5,.5),x_livres)),(321.95,None)]
CENAS=fecha(_L)
