"""Caso 5: os castores de Brdy, os empreiteiros sem alvará (tempos da narração; t = tempo dentro da cena)."""
from aux7 import *
from aux6 import _f
_k=dict
def _tit(T,t,g,d):
    palco(T,g,'azul');c=T.c;onda(c,985,g);dique(c,960,1040,1.05,r(t,.1,1.4));bicho(c,'r_castor',1620,722+(1-volta(r(t,.35,.7),1.3))*900-pula(t,2.2,46)-pula(t,2.62,30),430,0,rot=2.2*math.sin(g*3.1)*r(t,1.,1.6));titulo(T,t,5,'OS EMPREITEIROS SEM ALVARÁ',tam=150)
def _map(T,t,g,d):
    on=mapa(T,t,(-30,0),(13.6,49.6),420,mix(1150,2100,suave(r(t,.6,1.7))),{'Czechia':1},ini=.0,dur=.9);x,y,z=on(13.87,49.70);c=T.c;t>.75 and ponto(c,x,y,t);placa(c,'REPÚBLICA TCHECA',620,900,140,t-.35,rot=-3,sem=5,alvo=(x-18,y+14) if t>.75 else None)
def _agua(T,t,g,m,d):
    c=T.c
    for i in range(5):
        u=(t*1.1-i*.22)%1.3
        if t<i*.12:continue
        x,y=m(.5+.0*i,mix(.45,.78,u/1.3));e=mix(.35,1.5,u/1.3);a=min(1,u*5)*min(1,(1.3-u)*4);c.save();c.translate(x,y);c.scale(e,e*.7);p=skia.Path();p.moveTo(-60,-40);p.lineTo(0,20);p.lineTo(60,-40);c.drawPath(p,tin(ESC,a,40));c.drawPath(p,tin((110,220,255),a,22));c.restore()
    letreiro(c,'A ÁGUA IA EMBORA',W/2,990,180,BRA,t=t-.15,rot=-2)
def _planta(T,t,g,d):# a solução era fazer umas barragens : planta azul se desenhando
    c=T.c;c.drawPaint(G_((0,0),(0,H),(26,78,150),(12,40,96)));[c.drawLine(x,0,x,H,tin((150,200,255),.16,2)) for x in range(0,W,60)];[c.drawLine(0,y,W,y,tin((150,200,255),.16,2)) for y in range(0,H,60)];c.save();zoomc(c,1+.08*r(t,0,d));p=skia.Path();q=skia.Path();p.moveTo(-40,430);p.cubicTo(420,300,700,700,1040,520);p.cubicTo(1300,380,1600,520,1960,360);q.addPath(p);q.offset(0,150);k=r(t,0,.8)
    for s in(p,q):pm=skia.PathMeasure(s,False);v=skia.Path();pm.getSegment(0,pm.getLength()*k,v,True);c.drawPath(v,tin((220,240,255),1,7))
    for i,(x,y) in enumerate(((400,470),(800,640),(1200,530),(1590,490))):
        u=t-.45-i*.24
        if u>0:e=elast(u,3,8);c.save();c.translate(x,y);c.scale(e,e);c.rotate(8);c.drawRect(skia.Rect.MakeLTRB(-20,-118,20,118),tin((255,206,20)));c.drawRect(skia.Rect.MakeLTRB(-20,-118,20,118),tin(BRA,1,6));[c.drawLine(-20,-100+j*34,20,-76+j*34,tin((26,78,150),1,5)) for j in range(6)];c.drawLine(46,-118,46,118,tin((220,240,255),.8,4));c.restore()
    c.restore();letreiro(c,'BARRAGENS',W/2,985,200,t=t-.75,rot=-2)
def _2018(T,t,g,d):c=T.c;folhinha(c,'2018',1330,500,1.9,t-.55,sub='ANO',rot=4);letreiro(c,'O PROJETO',1330,1010,160,BRA,t=t-.10,rot=-2)
def _coroas(T,t,g,d):
    c=T.c;raios(c,960,560,14,AMAR,.10,g*.2);[moedas(c,430+i*210,930,(9,13,17,20,14,10)[i]*suave(r(t,.05+i*.07,.75+i*.07)),1.) for i in range(6)];n=int(round(30*suave(r(t,.1,1.0))));letreiro(c,f'{n} MILHÕES DE COROAS',W/2,250,190,t=9 if t>.08 else -1,rot=-2)
def _dolar(T,t,g,d):
    c=T.c;raios(c,960,560,14,AMAR,.10,g*.2);[moedas(c,430+i*210,1010,(9,13,17,20,14,10)[i],1.) for i in range(6)];escuro(T,.35);k=volta(r(t,.05,.35),1.3);letreiro(c,'US$ 1,2 MILHÃO',W/2,600,300*max(.01,k),(120,240,140),(20,140,70),t=9,rot=-3)
def _donos(T,t,g,d):# o terreno era de um, o rio era de outro
    c=T.c;c.drawPaint(G_((0,0),(0,H),(150,200,96),(70,130,70)));reticula(c,0,0,W,H,(190,226,130),.35,30);p=skia.Path();p.moveTo(700,-40);p.cubicTo(1100,260,620,620,1010,1120);c.drawPath(p,tin(ESC,1,270));c.drawPath(p,tin((60,160,214),1,248));c.drawPath(p,tin((130,210,240),.8,120));[c.drawLine(700+90*math.sin(i*1.3)+i*18,((i*150+g*160)%1300)-100,712+90*math.sin(i*1.3)+i*18,((i*150+g*160)%1300)-30,tin(BRA,.6,8)) for i in range(9)]
    rg=np.random.default_rng(6)
    for i in range(16):x=float(rg.choice([rg.uniform(60,560),rg.uniform(1240,1880)]));y=float(rg.uniform(60,1040));R=float(rg.uniform(30,54));c.drawCircle(x+6,y+10,R,macio(ESC,.35,8));c.drawCircle(x,y,R+7,tin(ESC));c.drawCircle(x,y,R,tin((46,110,64)));c.drawCircle(x-R*.25,y-R*.3,R*.55,tin((84,154,80)))
    for s,x,y,q,co in(('TERRENO: DONO A',470,430,.35,AMAR),('RIO: DONO B',1330,650,1.35,(130,226,255))):placa(c,s,x,y,112,t-q,cor=co,rot=-3,sem=5)
def _anosf(num,txt,n0,n1,q=.1):
    def fx(T,t,g,d):
        c=T.c;n=mix(n0,n1,suave(r(t,.05,.7)));z=1+.05*r(t,0,d);c.save();zoomc(c,z,W/2,1000);sombra(c,560,985,220);pilha(c,560,985,n,1.35,sem=8,bal=.5);sombra(c,900,985,200);pilha(c,900,985,mix(max(0,round(n0*.7-4)),round(n1*.7-4),suave(r(t,.1,.75))),1.25,sem=9,bal=.4);c.restore();letreiro(c,str(num),1420,650,560,VERM,(150,10,40),t=t-q,rot=-4);letreiro(c,txt,1420,850,190,BRA,t=t-q-.1,rot=-2)
    return fx
def _2025(T,t,g,m,d):folhinha(T.c,'2025',1590,400,1.25,t-.30,sub='ANO',rot=-5)
def _zero(T,t,g,d):
    c=T.c;raios(c,560,560,12,AMAR,.12,g*.2);bicho(c,'r_castor',540,1010,840*volta(r(t,0,.26),1.4)+8*math.sin(g*3),0);k=volta(r(t,.16,.46),1.3);c.save();c.translate(mix(2500,1330,k),520);c.rotate(3+1.3*math.sin(g*2));q=skia.Rect.MakeLTRB(-370,-300,370,300);c.drawRect(q.makeOffset(12,22),macio(ESC,.5,18));c.drawRect(q.makeOutset(9,9),tin(ESC));c.drawRect(q,tin((252,248,232)));c.drawRect(skia.Rect.MakeLTRB(-370,-300,370,-160),tin((74,38,140)));texto(c,'ORÇAMENTO',0,-186,116,BRA,'Bangers');texto(c,'TOTAL',-320,130,110,ESC,'Bangers','e');texto(c,'0',320,150,240,(30,150,84),'Bangers','d');c.drawLine(-320,-70,320,-70,tin(ESC,.5,5));c.drawLine(-320,-20,200,-20,tin(ESC,.5,5));c.restore()
FR=['“OS CASTORES SEMPRE SABEM','O QUE É MELHOR.”'];FR=['OS CASTORES SEMPRE SABEM','O QUE É MELHOR.']
def _cit(q):return lambda T,t,g,m,d:citacao(T.c,FR,W/2,800,120,t+q,'Responsável pela reserva')
MAN=('CASTORES FAZEM NUMA NOITE','O QUE O GOVERNO NÃO FEZ','EM 7 ANOS')
def _mundo(T,t,g,d):# a notícia rodou o mundo
    c=T.c;on=globo(c,960,560,430,-40+t*70,18,{},t=t);
    for i,(x,y,ro) in enumerate(((400,330,-9),(1520,300,8),(330,800,7),(1590,800,-7))):
        u=t-.25-i*.28
        if u>0:k=volta(r(u,0,.3),1.3);manchete(c,mix(960,x,k),mix(560,y,k),.40*k,ro+1.5*math.sin(g*2+i),'q_cast118',MAN)
def _manc(T,t,g,d):c=T.c;k=entra(r(t,0,.16));manchete(c,W/2,560,mix(1.9,1.10,k)*(1+.05*r(t,.2,d)),mix(9,-2,k),'q_cast118',MAN);bate(T,t,.16,12)
def _manc7(T,t,g,d):
    c=T.c;z=mix(1.28,1.50,suave(r(t,0,d)));c.save();c.translate(W/2,560);c.scale(z,z);c.rotate(-2);c.translate(20,120);manchete(c,0,0,1.,0,'q_cast118',MAN);u=suave(r(t,.75,1.25));u>0 and c.drawLine(-600,6,mix(-600,-230,u),3,tin(VERM,1,14));c.restore()
def _nao(T,t,g,d):c=T.c;manchete(c,W/2,560,1.10*(1.05+.05*r(t,0,d)),-2,'q_cast118',MAN);selo_(c,'NÃO É BEM ASSIM',W/2,620,t-.35,rot=-8,tam=230);bate(T,t,.45,18)
def _lupa(T,t,g,d):
    from e6 import lupa
    c=T.c;k=volta(r(t,.1,.4),1.2);c.save();c.translate(mix(2600,1330,k),560);c.rotate(4);q=skia.Rect.MakeLTRB(-380,-400,380,400);c.drawRect(q.makeOffset(12,24),macio(ESC,.5,20));c.drawRect(q.makeOutset(9,9),tin(ESC));c.drawRect(q,tin((240,232,212)));texto(c,'IMPRENSA TCHECA',0,-300,96,ESC,'Bangers');c.drawLine(-340,-270,340,-270,tin(ESC,1,6));from_=__import__('pec7')._linhas;from_(c,-340,-230,680,22,28,7);c.restore();lupa(c,1330+190*math.sin(t*2.1),560+90*math.cos(t*2.6),150)
ANOS=[(2018,'PROJETO',(255,206,20)),(2020,'CASTORES!',(255,150,90)),(2021,'BARRAGEM!',(255,150,90)),(2025,'TUDO PRONTO',(120,230,140))]
def crono_(c,t,g,foco,vis,andou=1.):
    """linha do tempo de 2018 a 2025; foco = ano no centro da câmera, vis = quantas marcas já apareceram"""
    X=lambda a:(a-2018)*560;c.save();c.translate(W/2-X(foco),0);c.drawLine(X(2017),620,X(2026.4),620,tin(ESC,1,44));c.drawLine(X(2017),620,X(foco),620,tin(AMAR,1,24))
    for a in range(2018,2026):
        ac=[k for k in ANOS if k[0]==a];c.drawLine(X(a),575,X(a),665,tin(ESC,1,26));c.drawLine(X(a),582,X(a),658,tin(BRA if not ac else ac[0][2],1,11))
        if not ac:texto(c,str(a),X(a),760,90,(190,170,226),'Bangers')
        else:
            i=ANOS.index(ac[0]);q=vis[i] if i<len(vis) else -1
            letreiro(c,str(a),X(a),810,170,ac[0][2],t=9 if q>9 else q+.05,rot=0);q>0 and placa(c,ac[0][1],X(a),440,102,q,cor=ac[0][2],rot=-3,sem=4+i%3)
    c.restore()
def _c2020(T,t,g,d):crono_(T.c,t,g,mix(2018,2020,suave(r(t,.15,.95))),[9.5,t-.85]);t>.95 and bicho(T.c,'r_castor',W/2,1040+(1-volta(r(t,.95,1.2),1.3))*500 if 0 else 372+(1-volta(r(t,.95,1.2),1.3))*60,300*volta(r(t,.95,1.2),1.3),0)
def _c2021(T,t,g,d):crono_(T.c,t,g,mix(2020,2021,suave(r(t,.1,.7))),[9.5,9.5,t-.65]);dique(T.c,W/2,1020,.72,r(t,.8,2.2))
def _c2025(T,t,g,d):crono_(T.c,t,g,mix(2021.3,2025,suave(r(t,.0,.95))),[9.5,9.5,9.5,t-.75])
def _riodiq(T,t,g,d):# e foi fazendo. mais uma, mais outra : o vale visto de cima
    c=T.c;c.drawPaint(G_((0,0),(0,H),(196,176,96),(120,120,66)));reticula(c,0,0,W,H,(226,206,130),.35,30);P=((330,400),(770,620),(1190,480),(1600,560));Q=(-9,.55,1.45,2.75);p=skia.Path();p.moveTo(-60,330);p.cubicTo(300,420,520,700,900,600);p.cubicTo(1200,500,1500,460,2000,640)
    for i,(x,y) in enumerate(P):# lago que enche atrás de cada barragem
        k=suave(r(t,Q[i]+.15,Q[i]+1.));k>0 and (c.drawOval(skia.Rect.MakeLTRB(x-250*k-20,y-150*k,x+10,y+150*k),tin(ESC)),c.drawOval(skia.Rect.MakeLTRB(x-250*k-10,y-150*k+9,x,y+150*k-9),tin((70,168,214))),c.drawOval(skia.Rect.MakeLTRB(x-210*k,y-110*k,x-60*k,y-20*k),tin((150,220,244),.5)))
    c.drawPath(p,tin(ESC,1,64));c.drawPath(p,tin((70,168,214),1,46));c.drawPath(p,tin((150,220,244),.6,14));rg=np.random.default_rng(3)
    for i in range(34):x=float(rg.uniform(0,W));y=float(rg.choice([rg.uniform(0,230),rg.uniform(860,H)]));R=float(rg.uniform(26,50));c.drawCircle(x+5,y+9,R,macio(ESC,.35,7));c.drawCircle(x,y,R+6,tin(ESC));c.drawCircle(x,y,R,tin((40,92,62)));c.drawCircle(x-R*.25,y-R*.3,R*.5,tin((70,130,76)))
    for i,(x,y) in enumerate(P):
        k=r(t,Q[i],Q[i]+.35);k>0 and (c.save(),c.translate(x,y),c.rotate(90+(i*17)%30-15),dique(c,0,60,.62,k,sem=i+3),c.restore())
    n=1+sum(t>q+.1 for q in Q[1:]);letreiro(c,f'{n} BARRAGE'+('M' if n==1 else 'NS'),W/2,1000,180,t=9,rot=-2)
def _pior(T,t,g,d):pass
def _4anos(T,t,g,m,d):k=max(1,int(round(4*r(t,.35,1.6))));letreiro(T.c,f'{k} ANO'+('S' if k>1 else ''),1440,960,230,t=t-.30 if t<1 else 9,rot=-3)
def _cofre(T,t,g,d):
    c=T.c;raios(c,W/2,560,14,(120,240,140),.12,g*.2);[moedas(c,430+i*210,900,(9,13,17,20,14,10)[i],1.) for i in range(6)];letreiro(c,'US$ 1,2 MILHÃO',W/2,260,200,t=t-.05,rot=-2);selo_(c,'ECONOMIZADO',W/2,640,t-.55,cor=VERDE_,rot=-6,tam=220);bate(T,t,.65,14)
def _cra(T,t,g,d):
    k=sai(r(t,0,.32));cracha(T.c,W/2,mix(-500,585,k),5,'CASTORES',[('CARGO','ENGENHARIA',t-.35),('SALÁRIO','ZERO',t-.80),('PATRÃO','NENHUM',t-1.25)],retrato('q_cast125',1.25,.49,.40),7*math.exp(-t*2.)*math.cos(t*6)-1.5,1.08,g)
def _sobe(T,t,g,d):# a água represada enche a tela e, no fundo, uma concha abre
    c=T.c;c.drawPaint(G_((0,0),(0,H),(24,110,140),(6,34,70)));k=suave(r(t,0,.45))
    if k<1:foto_em('q_cast131')(c,skia.Rect.MakeLTRB(0,0,W,H))
    onda(c,mix(H+40,-80,k),g,((40,150,190),(6,40,80)),amp=16);rg=np.random.default_rng(2)
    for i in range(24):u=(t*1.6+i*.13)%1;c.drawCircle(float(rg.uniform(0,W)),H-u*H*1.1,float(rg.uniform(6,18)),tin((210,246,255),.5*k,5))
    if t>.25:e=mix(.8,1.7,suave(r(t,.3,d)));c.save();zoomc(c,1);sombra(c,W/2,900,320*e*.6);mexilhao(c,W/2,880,1.35*e,volta(r(t,.45,.85),1.6),g);c.restore()
_T=[(172.42,pal('titulo5',_tit,None,.3)),(174.15,_f('mapa5',_map)),(175.88,vid('riacho','dwriacho',.1,(1.04,1.16,.5,.5),PL('RESERVA DE BRDY',560,930,130,.35))),(177.70,vid('canal','dwprojeto',.1,(1.02,1.10,.4,.5),L('ESTRAGADO',W/2,985,190,.55,VERM,c2=(150,10,40)))),
(179.76,des('soldados','g_soldados',(.4,.55,1.25,1.08,.5,.5))),(181.30,fto('canal2','q_vala',(.5,.55,1.30,1.12,.5,.6),_agua)),(183.28,vid('brejo5','dwbrejo',.1,(1.04,1.14,.5,.55),B('O BREJO DE VOLTA',.95,180))),
(185.42,pal('planta',_planta,None)),(186.92,vid('planoreal','dwplano',.3,(1.02,1.14,.5,.5),PL('O PROJETO REAL',560,170,120,.15))),
(188.10,func('2018',[(0,P_(**COMUM)),(.25,dict(MOSTRA))],[(.2,'y',-240)],x=520,e=1.05,esq='azul',sem=101,dur=1.9,frente=_2018)),(189.98,pal('coroas',_coroas,'roxo')),(191.92,pal('dolar',_dolar,'roxo')),
(194.58,pal('donos',_donos,None)),(197.30,fto('papel','q_papel',(.4,.6,1.04,1.24,.3,.7),B('FALTAVA PAPEL',.55,190))),
(199.96,pal('ano1',_anosf(1,'ANO',2,9),'verm')),(201.27,pal('ano2',_anosf(2,'ANOS',9,16),'azul')),(202.72,pal('ano7',_anosf(7,'ANOS',16,30,.12),'verm')),
(204.48,vid('fiscais','dwbarr',.0,(1.02,1.10,.3,.5),_2025,.8)),(206.95,vid('aerea5','dwaer',.8,(1.02,1.16,.5,.5),B('ESTÃO PRONTAS',.72,190))),(208.92,vid('olho5','dwcastor',.2,(1.05,1.12,.55,.45))),
(210.14,fto('equipe','q_cast125',(.5,.35,1.30,1.05,.5,.45),junta(B('FORAM OS CASTORES',.10,190),MO()))),
(212.20,vid('semproj','dwcorte',.05,(1.04,1.14,.6,.45),SE('SEM PROJETO',620,800,.18,tam=180))),(213.66,vid('semlic','dwroi2',.05,(1.03,1.12,.5,.4),SE('SEM LICENÇA',W/2,900,.18,rot=-5,tam=180))),(214.95,pal('semcob',_zero,'azul')),
(216.12,vid('lugar','dwbarr2',.03,(1.03,1.15,.45,.5),B('NO LUGAR CERTO',.45,190))),(218.36,vid('cit5a','dwdique',.1,(1.04,1.10,.5,.45),_cit(0))),(220.62,vid('cit5b','dwagua',.1,(1.08,1.18,.42,.62),_cit(2.26))),
(222.96,pal('mundo',_mundo,'azul')),(225.10,pal('manchete',_manc,'roxo')),(227.0,fto('noite','q_cast118',(.5,.5,1.25,1.06),B('NUMA NOITE',.15,190,(190,220,255)))),(228.45,pal('manc7',_manc7,'roxo')),(230.44,pal('naobem',_nao,'verm')),
(232.62,func('lupa',[(0,P_(**COMUM)),(.2,dict(MOSTRA)),(1.1,dict(PENSA))],[(.2,'y',-240)],x=470,e=1.05,esq='azul',sem=102,dur=2.3,frente=_lupa)),
(234.84,pal('c2020',_c2020,'azul')),(236.20,vid('v2020','dwnada',.05,(1.04,1.12,.45,.5),FO('2020',1590,740,1.05,.05))),(237.48,pal('c2021',_c2021,'azul')),(239.86,pal('riodiq',_riodiq,None)),(243.68,pal('c2025',_c2025,'azul')),
(244.84,fto('naonoite','q_cast118',(.5,.5,1.06,1.22,.55,.5),SE('NÃO FOI NUMA NOITE',W/2,900,.45,rot=-5,tam=190))),
(246.54,func('pior',[(0,P_(**COMUM)),(.12,dict(OPA,boca=.4))],[(.1,'y',-360)],x=520,e=1.08,esq='verm',linhas=[('FOI PIOR',1340,600,260,.10,BRA)],sem=103,dur=1.5)),
(247.97,vid('lado','dwtronco',.1,(1.03,1.14,.4,.5),_4anos)),(250.20,vid('tronco','dwcaido',.1,(1.03,1.14,.5,.5))),(251.55,fto('poeira5','q_papel2',(.5,.5,1.05,1.24,.5,.5),B('A PAPELADA PARADA',.25,180))),
(253.72,pal('cofre',_cofre,'azul')),(255.48,vid('voltou','dwvale',.1,(1.14,1.02,.5,.5),junta(B('O BREJO VOLTOU',.10,190),MO()))),(256.92,fto('multa','q_cast123',(.5,.5,1.04,1.14,.55,.45))),(258.10,fto('multa2','q_cast123',(.68,.42,1.75,1.9,.70,.42))),
(259.20,pal('cracha5',_cra,'azul')),(261.58,pal('sobe5',_sobe,None)),(262.56,None)]
CENAS=fecha(_T)
