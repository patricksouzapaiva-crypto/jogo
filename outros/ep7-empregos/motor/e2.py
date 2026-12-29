"""Caso 2: Jack, o sinaleiro (tempos da narração; t = tempo dentro da cena). O acidente nunca é mostrado."""
from aux7 import *
from aux6 import _f
_k=dict
from g7 import garrafa
QUE=(255,214,140)
def _tit(T,t,g,d):
    c=T.c;grad(c,(255,176,90),(120,50,70));raios(c,W/2,620,14,(255,230,150),.18,g*.1);c.drawRect(skia.Rect.MakeLTRB(-10,900,W+10,H+10),tin((70,34,40)));alav(c,140,960,.76,[mix(-1,1,volta(r(t,.45+i*.2,.65+i*.2),1.5))-2*volta(r(t,2.0+i*.32,2.2+i*.32),1.5) for i in range(3)]);bicho(c,'r_babuino',1560,1030+(1-volta(r(t,.2,.5),1.3))*800-pula(t,2.95,40),560,0);titulo(T,t,2,'O SINALEIRO',tam=172)
def alav(c,x,y,e,pos,sel=None,num=True):
    """fila de alavancas de ferro; pos = -1 (para trás) .. 1 (puxada)"""
    c.save();c.translate(x,y);c.scale(e,e);n=len(pos);L_=200
    q=skia.Rect.MakeLTRB(-110,-70,(n-1)*L_+110,20);c.drawRoundRect(q.makeOutset(9,9),14,14,tin(ESC));c.drawRoundRect(q,8,8,tin((96,92,126)))
    for i,p in enumerate(pos):
        co=((226,60,60),(60,130,210),(255,206,20),(80,170,90),(230,230,240),(150,90,200))[i%6];c.save();c.translate(i*L_,-40);c.rotate(10.5*p);on=sel is not None and sel==i;on and c.drawCircle(0,-330,90,macio((255,240,170),.8,24));c.drawLine(0,0,0,-330,tin(ESC,1,38));c.drawLine(0,0,0,-330,tin((190,194,216),1,19));c.drawLine(0,-250,0,-350,tin(ESC,1,54));c.drawLine(0,-250,0,-350,tin(co,1,34));c.drawLine(-7,-262,-7,-344,tin(BRA,.5,6));c.restore();num and (c.drawCircle(i*L_,-26,34,tin(ESC)),c.drawCircle(i*L_,-26,27,tin(BRA)),texto(c,str(i+1),i*L_,-6,54,ESC,'Bangers'))
    c.restore()
def apito(c,x,y,e,k,g=0.):
    """apito do trem com o vapor saindo (k = força)"""
    c.save();c.translate(x,y);c.scale(e,e)
    for i in range(7):
        u=(g*1.6+i/7)%1;k>0 and c.drawCircle((i%3-1)*34*u*2,-250-190*u,30+66*u,tin((250,250,255),.85*k*(1-u)))
    q=skia.Rect.MakeLTRB(-60,-250,60,-60);c.drawRoundRect(q.makeOutset(10,10),50,50,tin(ESC));c.drawRoundRect(q,44,44,G_((-60,0),(60,0),(255,226,110),(196,120,30)));c.drawRect(skia.Rect.MakeLTRB(-46,-140,46,-116),tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-90,-66,90,-26),10,10,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-80,-58,80,-34),8,8,tin((226,160,50)));c.drawLine(0,-30,0,30,tin(ESC,1,50));c.drawLine(0,-30,0,30,tin((226,160,50),1,28));c.restore()
def _lembra(T,t,g,m,d):pass
def _map(T,t,g,d):
    on=mapa(T,t,(-10,-10),(24.5,-30),420,mix(1050,1750,suave(r(t,.6,1.7)))*(1+.10*suave(r(t,1.3,4.4))),{'South Africa':1},ini=.0,dur=.9);x,y,z=on(25.6,-33.8);c=T.c;t>.7 and ponto(c,x,y,t);placa(c,'ÁFRICA DO SUL',560,820,150,t-.20,rot=-3,sem=5,alvo=(x-18,y+14) if t>.75 else None);folhinha(c,'1880',1600,420,1.2,t-1.55,sub='ANO',rot=5)
def _apel(T,t,g,m,d):placa(T.c,'O PULADOR',W/2,950,190,t-.75,rot=-3,sem=5)
def _errou(T,t,g,d):# um dia ele errou o pulo : só a tela escura e o chapéu; perdeu as duas pernas, com respeito
    c=T.c;k=r(t,.0,1.3);c.drawPaint(G_((0,0),(0,H),(66,30,56),(14,6,26)));x=mix(700,960,suave(k));y=mix(240,760,entra(r(t,.35,1.5)));ro=-20+200*suave(r(t,.3,1.5));u=max(0,t-1.5);y-=26*abs(math.sin(u*9))*math.exp(-u*5);sombra(c,960,808,150*r(t,.5,1.5),18,.7);c.drawLine(-10,816,W+10,816,tin((150,110,120),.6,7))
    c.save();c.translate(x,y);c.rotate(ro*(1-r(t,1.3,1.5))+0);p=skia.Path();p.moveTo(-130,30);p.cubicTo(-150,-70,-70,-110,10,-104);p.cubicTo(100,-104,140,-50,130,30);p.close();v=skia.Path();v.moveTo(40,24);v.cubicTo(120,10,220,30,226,54);v.cubicTo(170,62,90,56,40,44);v.close();[c.drawPath(z,tin(ESC,1,20)) for z in(p,v)];c.drawPath(v,tin((40,36,60)));c.drawPath(p,tin((70,72,110)));c.drawLine(-120,10,120,10,tin((206,166,70),1,14));c.restore();escuro(T,.55*r(t,2.4,3.4))
def _apitos(T,t,g,d):# o número de apitos dizia qual alavanca puxar
    c=T.c;grad(c,(255,196,110),(150,70,70));reticula(c,0,0,W,420,(255,226,150),.35,26);c.drawRect(skia.Rect.MakeLTRB(-10,930,W+10,H+10),tin((70,34,40)));P=((.10,1),(1.05,2),(2.35,3));n=0;son=0
    for q,k in P:
        if t>q:n=k;u=t-q;son=max(son,max((1 if 0<u-j*.26<.17 else 0) for j in range(k)))
    apito(c,400,700,1.7,son,g);pos=[-1.]*3
    for q,k in P:
        a=t-q-k*.26-.05
        if a>0:pos[k-1]=mix(-1,1,volta(r(a,0,.16),1.5))*(1 if a<.75 or k==3 else 1-0)
    alav(c,1010,990,1.5,pos,sel=n-1 if n else None);
    if n:letreiro(c,'PIUÍ! '*1 if 0 else ('1 APITO' if n==1 else f'{n} APITOS'),420,240,170,t=t-[q for q,k in P if k==n][0],rot=-3);letreiro(c,f'ALAVANCA {n}',1270,240,170,BRA,t=t-[q for q,k in P if k==n][0]-n*.26,rot=-2)
def _comprou(T,t,g,m,d):selo_(T.c,'COMPROU',W/2,175,t-.05,cor=VERDE_,rot=-3,tam=175);bate(T,t,.15,18)
def _eele(T,t,g,m,d):
    x,y=m(.475,.66);laco(T.c,x,y,330,330,t-.70);letreiro(T.c,'É ELE!',420,250,220,t=t-1.05,rot=-2)
def _teste(T,t,g,d):# um apito atrás do outro, rápido, para ver se ele se confundia
    c=T.c;grad(c,(255,196,110),(150,70,70));c.drawRect(skia.Rect.MakeLTRB(-10,930,W+10,H+10),tin((70,34,40)));S=(2,1,3,1,2,3,3,1,2,1,3);tt=[.15,.75,1.25,1.7,2.1,2.45,2.78,3.08,3.36,3.62,3.88];i=max([k for k,q in enumerate(tt) if t>q],default=-1);u=t-tt[i] if i>=0 else 9
    pos=[-1.]*3
    if i>=0:pos[S[i]-1]=mix(-1,1,volta(r(u,.04,.14),1.5))
    son=1 if i>=0 and (u%.11)<.07 and u<.11*S[i] else 0;apito(c,300,640,1.25,son,g);bicho(c,'r_babuino',870,1010+6*math.sin(t*20)*(u<.2),760,0,rot=(3 if i%2 else -3)*math.exp(-u*7) if i>=0 else 0);alav(c,1250,980,1.2,pos,sel=S[i]-1 if i>=0 else None)
    if i>=0:letreiro(c,str(S[i]),300,960,250,t=u+.12,rot=-4)
    for k in range(i+1):x=560+k*104;certo_(c,x,150,.50*volta(r(t-tt[k],.12,.32),1.5))
def _tudo(T,t,g,d):
    c=T.c;raios(c,W/2,560,16,AMAR,.16,g*.3);bicho(c,'r_babuino',W/2,1060,900*volta(r(t,0,.25),1.3)+8*math.sin(g*4),0);letreiro(c,'ACERTOU TUDO',W/2,995,250,t=t-.18,rot=-3);bate(T,t,.25,14)
def _cra(T,t,g,d):
    k=sai(r(t,0,.32));cracha(T.c,W/2,mix(-500,585,k),2,'JACK',[('CARGO','SINALEIRO',t-.18),('SALÁRIO','20 CENTAVOS + CERVEJA',t-.60),('PATRÃO','A FERROVIA',t-2.9)],fotinha('r_babuino',470,60),7*math.exp(-t*2.)*math.cos(t*6)-1.5,1.08,g)
    if t>1.95:e=volta(r(t,1.95,2.25),1.4);garrafa(T.c,1640,985,.56*e,.5,g,rot=6)
def _nunca(T,t,g,d):c=T.c;raios(c,W/2,560,14,AMAR,.12,g*.2);letreiro(c,'9 ANOS',W/2,430,260,BRA,t=t-.75,rot=-2);letreiro(c,'“NUNCA ERROU”',W/2,770,260,t=t-1.75,rot=-2)
def _papel(T,t,g,d):# não achei nenhum documento da época que prove
    c=T.c
    for i,(x,y,ro) in enumerate(((1180,430,-7),(1600,520,6),(1330,820,4))):
        k=volta(r(t,.15+i*.12,.45+i*.12),1.2);c.save();c.translate(mix(2700,x,k),y);c.rotate(ro);q=skia.Rect.MakeLTRB(-190,-230,190,230);c.drawRect(q.makeOffset(9,18),macio(ESC,.5,14));c.drawRect(q.makeOutset(8,8),tin(ESC));c.drawRect(q,tin((244,232,200)));__import__('pec7')._linhas(c,-150,-180,300,13,28,i+3,(110,80,60));t>1.75+i*.14 and certo_(c,0,20,1.0*volta(r(t,1.75+i*.14,1.95+i*.14),1.5),False);c.restore()
    letreiro(c,'"NUNCA"?' if 0 else 'NUNCA?',1400,215,190,VERM,(150,10,40),t=t-1.95,rot=-3)
def _silencio(T,t,g,m,d):motas(T.c,g,26,(255,214,140),a=.5)
_T=[(519.35,pal('titulo2',_tit,None,.3)),(520.95,fto('lembra','jack',(.30,.62,2.0,1.45,.36,.56),B('LEMBRA DELE?',.35,190))),(522.45,_f('mapa2',_map)),
(526.35,vid('trem','tremalto',.5,(1.04,1.16,.5,.5),B('JAMES WIDE',.25,190))),(528.30,des('vagao','j_vagao',(.4,.5,1.10,1.30,.55,.42),None)),(530.85,des('pulador','j_vagao',(.55,.42,1.55,1.42,.55,.42),_apel)),
(533.10,pal('errou',_errou,None)),(536.80,des('janela','j_janela',(.5,.5,1.04,1.16,.55,.45),MO())),(538.90,des('pernas','j_pernas',(.5,.5,1.05,1.24,.5,.5),PL('ELE MESMO FEZ',960,990,112,.15))),(540.20,des('pedido','j_pedido',(.5,.45,1.05,1.22,.4,.42),None)),
(541.95,des('cabine','j_cabine',(.5,.5,1.05,1.24,.45,.5),B('CABINE DE SINAIS',.75,180))),(544.10,pal('apitos',_apitos,None)),
(548.30,des('caminho','j_caminho',(.5,.5,1.30,1.05,.5,.5),None)),(552.05,vid('trem2','tremverde',.6,(1.03,1.12,.5,.5),FO('1881',420,420,1.45,.55))),(554.60,des('feira','j_feira',(.5,.5,1.04,1.30,.5,.5),None)),(558.75,des('eele','j_feira',(.475,.62,1.65,1.85,.475,.66),_eele)),(561.42,des('comprou','j_feira',(.475,.66,1.85,1.9,.475,.66),_comprou)),
(562.70,des('carrinho','j_carrinho',(.45,.0,1.02,1.10,.55,.0),B('EMPURRA O CARRINHO',.95,165))),(566.10,des('chave2','j_chave',(.5,.5,1.05,1.28,.5,.48),B('BUSCA A CHAVE',.75,185))),
(569.15,des('olha','j_olha',(.5,.5,1.04,1.14,.5,.40),None)),(571.35,des('olha2','j_olha',(.62,.55,1.6,1.8,.62,.5),B('SÓ OLHANDO',.45,180))),(573.72,des('puxa','j_puxa',(.5,.5,1.05,1.20,.5,.45),None)),(576.38,des('certa','j_puxa',(.5,.4,1.55,1.75,.5,.38),B('A ALAVANCA CERTA',.12,180))),
(578.70,vid('trem3','tremverde',6.,(1.10,1.22,.5,.5),None)),(580.10,des('passag','j_passageira',(.5,.45,1.05,1.35,.5,.42),None)),(581.92,des('viu','j_puxa',(.5,.33,1.75,2.0,.5,.25),None)),(583.78,des('viu2','j_passageira',(.5,.42,1.7,2.05,.5,.38),None)),
(585.25,des('reclama','j_reclama',(.5,.5,1.05,1.24,.45,.45),SE('RECLAMAÇÃO',W/2,900,.10,rot=-4,tam=180))),(586.95 if 0 else 586.72,func('razao',[(0,P_(**COMUM)),(.1,dict(OPA,boca=.3,abe=1.,abd=1.,crot=8))],[(.1,'y',-220)],x=560,e=1.08,esq='roxo',linhas=[('COM RAZÃO',1360,600,210,.15,BRA)],sem=131,dur=2.)),
(588.55,des('investiga','j_investiga',(.48,.5,1.12,1.03,.5,.5),B('A INVESTIGAÇÃO',.55,185))),(590.75,des('investiga2','j_investiga',(.86,.55,1.85,2.0,.83,.52),B('UM TESTE',1.75,210))),(593.90,pal('teste',_teste,None)),(599.15,pal('tudo',_tudo,'roxo')),
(601.55,des('contrato','j_contrato',(.5,.5,1.05,1.20,.5,.45),None)),(605.75,des('contratado','j_contrato',(.52,.36,1.22,1.36,.52,.30),SE('CONTRATADO',W/2,880,.20,cor=VERDE_,rot=-6,tam=230))),(607.90,pal('cracha2',_cra,'azul')),
(612.30,pal('nunca',_nunca,'roxo')),(615.62,func('papel',[(0,P_(**COMUM)),(.2,dict(MOSTRA)),(1.8,dict(OPA,boca=.3))],[(.2,'y',-200)],x=460,e=1.02,esq='azul',sem=132,dur=3.4,frente=_papel)),
(618.95,func('melhor',[(0,P_(**COMUM)),(.1,dict(APONTA,boca=.3))],[(.1,'y',-300)],x=560,e=1.1,esq='roxo',linhas=[('ACHEI COISA MELHOR',1340,600,130,.35)],sem=133,dur=2.1)),
(620.95,des('escreve','j_escreve',(.5,.5,1.04,1.22,.55,.5),B('E ESCREVEU O QUE VIU',1.55,160))),(624.80,des('abraco','j_abraco',(.5,.5,1.04,1.16,.5,.5),_silencio)),(628.80,des('abraco2','j_abraco',(.5,.28,1.35,1.52,.5,.20),_silencio)),(631.90,des('carinho','j_carinho',(.5,.40,1.02,1.16,.52,.22),_silencio)),
(636.65,des('vazio','j_vazio',(.5,.5,1.05,1.18,.5,.5),junta(_silencio,FO('1890',330,330,1.1,.75,rot=-3,cor=(90,80,130))))),(641.20,des('func','j_vazio',(.5,.6,1.5,1.7,.5,.6),_silencio)),(643.90,des('sozinho','j_sozinho',(.5,.5,1.30,1.04,.5,.5),_silencio)),(647.40,vid('neblina','baer2',.1,(1.18,1.05,.5,.5),lambda T,t,g,m,d:(T.c.drawPaint(tin((255,240,214),1-suave(r(t,0,1.0)))),abre_preto(T,t,0,.0) if 0 else None))),(649.33,None)]
CENAS=fecha(_T)
