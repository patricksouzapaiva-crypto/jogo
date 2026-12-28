"""Intervalo: Larry, o pior funcionário."""
from aux7 import *
from aux6 import _f
_k=dict
def _exemplo(T,t,g,d):
    c=T.c;letreiro(c,'RAPIDINHO!',1350,430,210,t=t-.02,rot=-4);t>1.0 and selo_(c,'MAU EXEMPLO',1350,720,t-1.55,rot=6,tam=150)
def _map(T,t,g,m,d):placa(T.c,'LONDRES',480,930,170,t-.05,rot=-3,sem=5)
def _10(T,t,g,m,d):placa(T.c,'NÚMERO 10',W/2,840,150,t-.55,rot=-2,sem=5,sub='a casa do primeiro-ministro')
def _cargo(T,t,g,d):
    k=sai(r(t,0,.32));cracha(T.c,W/2,mix(-500,585,k),'?','LARRY',[('CARGO','CAÇADOR-CHEFE DE RATOS',t-.30),('CONTRATADO EM','2011',t-1.0)],foto_em('l_movel' if 0 else 'l_entrevista',.33,.52,2.4),7*math.exp(-t*2.)*math.cos(t*6)-1.5,1.08,g)
def _site(T,t,g,d):# no site do governo está escrito o que ele faz
    c=T.c;k=volta(r(t,.02,.36),1.15);z=1+.10*suave(r(t,.6,d));c.save();zoomc(c,z,W/2,600);c.translate(W/2,mix(1700,560,k));c.rotate(-1.2);q=skia.Rect.MakeLTRB(-760,-430,760,430);c.drawRoundRect(q.makeOffset(14,28),24,24,macio(ESC,.6,22));c.drawRoundRect(q.makeOutset(10,10),28,28,tin(ESC));c.drawRoundRect(q,20,20,tin((252,252,255)));c.save();rr=skia.Path();rr.addRoundRect(q,20,20);c.clipPath(rr,True);c.drawRect(skia.Rect.MakeLTRB(-760,-430,760,-350),tin((206,202,224)));[c.drawCircle(-716+i*42,-390,14,tin(co)) for i,co in enumerate(((255,90,90),(255,206,60),(90,210,110)))];c.drawRoundRect(skia.Rect.MakeLTRB(-560,-414,660,-366),22,22,tin(BRA));texto(c,'gov.uk',-530,-378,36,(90,80,120),'Outfit','e');c.drawRect(skia.Rect.MakeLTRB(-760,-350,760,-262),tin((16,14,24)));texto(c,'SITE DO GOVERNO BRITÂNICO',-720,-284,62,BRA,'Bangers','e');f=skia.Rect.MakeLTRB(-720,-220,-300,200);c.save();c.clipRect(f);foto_em('l_porta',.5,.80,2.6)(c,f);c.restore();c.drawRect(f,tin(ESC,1,5));texto(c,'Larry, Chief Mouser',-250,-150,72,ESC,'Outfit','e');texto(c,'Caçador-Chefe de Ratos',-250,-84,50,(110,60,180),'Outfit','e')
    for i,s in enumerate(('recebe os convidados','inspeciona a segurança','testa os móveis antigos')):
        u=t-.9-i*.38
        if u>0:x=-250;y=20+i*84;c.drawRoundRect(skia.Rect.MakeLTRB(x,y-40,x+44,y+4),6,6,tin(ESC,1,6));p=skia.Path();p.moveTo(x+8,y-18);p.lineTo(x+20,y-6);p.lineTo(x+42,y-44);c.drawPath(p,tin(VERDE_,1,9));texto(c,s,x+66,y,50,ESC,'Outfit','e',a=min(1,u*6))
    c.restore();c.restore()
def _tat(T,t,g,m,d):citacao(T.c,['EM FASE DE PLANEJAMENTO','TÁTICO.'],W/2,800,130,t-1.55,'Governo britânico',.045)
def _crach(c,x,y,e,rot,i,fora):# retrato em silhueta (ninguém de verdade): cabeça, cabelo, ombros de paletó, camisa e gravata
    M=i in(1,3);c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);R=skia.Rect.MakeLTRB(-104,-132,104,132);c.drawRoundRect(R.makeOffset(8,14),18,18,macio(ESC,.6,12));c.drawRoundRect(R.makeOutset(7,7),22,22,tin(ESC));c.drawRoundRect(R,16,16,tin((250,248,240)));I=skia.Rect.MakeLTRB(-90,-118,90,118)
    c.save();rr=skia.Path();rr.addRoundRect(I,10,10);c.clipPath(rr,skia.ClipOp.kIntersect,True);c.drawRect(I,tin((150,138,176) if fora else AMAR));co=tin((26,18,46));q=skia.Path();q.moveTo(-86,130);q.cubicTo(-84,62,-62,46,-24,34);q.lineTo(24,34);q.cubicTo(62,46,84,62,86,130);q.close();c.drawPath(q,co);c.drawRoundRect(skia.Rect.MakeLTRB(-17,0,17,48),8,8,co)
    v=skia.Path();v.moveTo(-22,34);v.lineTo(0,96);v.lineTo(22,34);v.quadTo(0,48,-22,34);v.close();c.drawPath(v,tin((250,248,240)))
    if not M:g_=skia.Path();g_.moveTo(-7,44);g_.lineTo(7,44);g_.lineTo(4,56);g_.lineTo(9,84);g_.lineTo(0,96);g_.lineTo(-9,84);g_.lineTo(-4,56);g_.close();c.drawPath(g_,tin((214,40,60)))
    c.drawOval(skia.Rect.MakeLTRB(-35,-72,35,18),co);[c.drawOval(skia.Rect.MakeLTRB(o*35-7,-36,o*35+7,-12),co) for o in(-1,1)];h=skia.Path()
    if M:h.moveTo(-40,10);h.cubicTo(-62,-50,-44,-90,0,-90);h.cubicTo(44,-90,62,-50,40,10);h.cubicTo(30,26,18,18,22,4);h.lineTo(-22,4);h.cubicTo(-18,18,-30,26,-40,10);h.close()
    else:h.moveTo(-38,-30);h.cubicTo(-46,-74,-22,-88,4,-86);h.cubicTo(34,-86,44,-62,38,-30);h.lineTo(-38,-30);h.close()
    c.drawPath(h,co);c.restore();c.restore()
def _sete(T,t,g,m,d):# sete retratos entram, seis levam o carimbo de saída; o gato nem abre o olho
    c=T.c;n=0
    for i in range(7):
        u=t-.35-i*.30
        if u<=0:continue
        n+=1;k=volta(r(u,0,.26),1.5);x=W/2+(i-3)*236;y=mix(-200,455,k);f=0 if i==6 else r(u,.30,.40);_crach(c,x,y,1.06,(-2,1.5,-1,2,-1.5,1,-2)[i]+4*math.exp(-u*6)*math.sin(u*22),i,f>.5)
        if f>0:
            z=mix(1.9,1,f);c.save();c.translate(x,y);c.scale(z,z);[c.drawLine(-62,-62*o,62,62*o,tin(co_,f,w)) for co_,w in((ESC,34),((232,40,56),22)) for o in(1,-1)];c.restore()
    letreiro(c,f'{n} PRIMEIRO'+('S' if n>1 else '')+'-MINISTRO'+('S' if n>1 else ''),W/2,185,150,t=9 if n else -1,rot=-2)
def _segue(T,t,g,m,d):letreiro(T.c,'SEGUE NO CARGO',W/2,1015,150,t=t-.15,rot=-2)
def rato_(c,x,y,alt,g,flip=False):c.drawOval(skia.Rect.MakeLTRB(x-alt*.9,y-8,x+alt*.9,y+12),macio((8,2,20),.5,8));corre(c,'r_ratinho',x,y+4,alt,g,amp=.05,freq=4.,flip=flip)
def _passa(T,t,g,m,d):# um ratinho passa na frente do larry; a câmera segue e o chão vira terra vermelha
    c=T.c;k=suave(r(t,.55,d-.25));X=mix(-160,1160,r(t,.05,1.15));
    if k>0:
        p=skia.Path();x=mix(W+260,-60,k);c.save();c.clipRect(skia.Rect.MakeLTRB(x,-10,W+10,H+10));foto_em('m_alcatrao',.5,.55,1.35)(c,skia.Rect.MakeLTRB(0,0,W,H)) if 0 else (c.drawPaint(G_((0,0),(0,H),(250,196,120),(176,72,40))),reticula(c,0,0,W,420,(255,226,160),.4,26));c.drawRect(skia.Rect.MakeLTRB(-10,760,W+10,H+10),G_((0,760),(0,H),(190,84,46),(110,40,30)));[c.drawLine((i*137)%W,800+(i*71)%260,(i*137)%W+50,800+(i*71)%260,tin((90,30,24),.6,7)) for i in range(26)];[c.drawPath(_capim(i),tin((70,120,50),1,8)) for i in range(26)];c.restore();[c.drawLine(x+dx,-10,x+dx+30*math.sin(dx),H+10,tin(ESC,1,16)) for dx in(0,)]
    rato_(c,X if t<1.15 else 1160+20*math.sin(t*7),930,150,g)
def _capim(i):
    p=skia.Path();x=(i*211)%W;y=764
    for j in(-1,0,1):p.moveTo(x+j*9,y);p.quadTo(x+j*12,y-30,x+j*26,y-44-(i%4)*8)
    return p
_T=[(365.68,func('mauex',[(0,P_(**COMUM)),(.1,dict(APONTA)),(1.4,P_(te='aberta',td='punho',mex=20,mey=70,mer=30,mdx=90,mdy=90,crot=8,vira=.3,ox=.6,boca=.35))],[(.1,'y',-320)],x=520,e=1.05,esq='roxo',sem=121,dur=3.4,frente=_exemplo)),
(369.05,vid('londres','larfach',.2,(1.02,1.10,.5,.5),_map)),(370.46,vid('casa','larporta',.2,(1.02,1.16,.45,.5),_10)),(372.94,des('entrev','l_entrevista',(.5,.5,1.05,1.24,.35,.5),PL('2011',330,190,170,.10,-4))),(375.10,vid('larry1','larpreta',.2,(1.02,1.12,.4,.45),PL('LARRY',1430,560,210,.02,-3))),(376.86,pal('cargo',_cargo,'azul')),
(380.70,pal('site',_site,'azul')),(384.20,vid('recebe','larfoto',.2,(1.02,1.12,.55,.5),B('RECEBE CONVIDADOS',.10,170,y=225))),(385.90,vid('seguranca','larmuro',.1,(1.02,1.08,.5,.6),B('CHECA A SEGURANÇA',.10,140,y=212))),(387.86,des('movel','l_movel',(.5,.5,1.05,1.22,.5,.52),B('TESTA OS MÓVEIS',.15,175,y=205))),(389.80,vid('cochilo','larsono',.3,(1.02,1.14,.5,.6),B('TESTE DO COCHILO',.60,170,y=225))),
(391.86,des('eosratos','l_ratos',(.5,.5,1.05,1.20,.5,.55),L('E OS RATOS?',W/2,190,180,.45))),(393.70,des('tatico','l_tatico',(.5,.42,1.35,1.15,.5,.565),_tat)),
(399.10,des('sete','l_porta',(.5,.5,1.0,1.05),_sete)),(402.95,vid('segue','larcara',.1,(1.0,1.08,.5,.75),_segue)),(405.0,des('passa','l_porta',(.5,.70,1.3,1.38,.5,.74),_passa)),(407.22,None)]
CENAS=fecha(_T)
