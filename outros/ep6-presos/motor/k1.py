"""Caso 1: a ursa Katya. Luz fria que vai esquentando; ataques só contados (a mão perto da grade e corte)."""
from aux6 import *
def _frio(T,k):T.c.drawPaint(tin((20,50,130),.16*k))
def x_ilu(T,t,g,m,d):
    c=T.c;s='ilustração: outro urso';w=base.larg(s,30,'Outfit',0);a=r(t,.05,.25);c.drawRoundRect(skia.Rect.MakeLTRB(40,1008,40+w+36,1054),12,12,tin(ESC,.62*a));texto(c,s,58,1042,30,BRA,'Outfit','e',a=.95*a)
def x_lembra(T,t,g,m,d):_frio(T,1);neveca(T.c,g,60,60,.2)
def x_katya(T,t,g,m,d):_frio(T,1);letreiro(T.c,'KATYA',W/2,960,250,t=t-.65,rot=-2)
def x_divida(T,t,g,m,d):motas(T.c,g,16,(255,220,150),a=.35);placa(T.c,'UMA DÍVIDA',1130,140,115,t-1.05,rot=-2,sem=5)
def x_gar(T,t,g,m,d):placa(T.c,'GARANTIA: 1 URSA',W/2,960,130,t-1.55,rot=-2,sem=5)
def x_buscar(T,t,g,m,d):motas(T.c,g,20,(255,200,130),a=.4)
def x_nunca(T,t,g,m,d):
    neveca(T.c,t+5,40,40,.3);letreiro(T.c,'ELE NUNCA VOLTOU',W/2,975,190,BRA,(150,180,230),t=t-.10,rot=-2)
def x_camp(T,t,g,m,d):placa(T.c,'ATRAÇÃO DE TURISTA',W/2,965,125,t-3.0,rot=-2,sem=5);pisca_(T,t-1.4,.4,.1);pisca_(T,t-2.1,.4,.1);pisca_(T,t-4.0,.4,.1)
def x_2004(T,t,g,m,d):folhinha(T.c,'2004',400,430,1.15,t-.05,sub='ANO',rot=-4)
def x_mao(T,t,g,m,d):
    k=r(t,0,d);escuro(T,.10+.10*math.sin(t*5)**2);d-t<.10 and escuro(T,1)
def c_susto(T,t,g,d):
    """601.20 -> 604.70 : o corte seco; nada do ataque é mostrado"""
    c=T.c;c.drawPaint(tin((10,6,18)));s=math.exp(-t*2.2);c.drawRect(skia.Rect.MakeWH(W,H),tin((200,20,40),.55*s));grades(c,1,7,60);texto(c,'MENINO, 11 ANOS',W/2,560,130,BRA,'Bangers',a=r(t,.35,.6)) if 0 else None;placa(c,'UM MENINO DE 11 ANOS',W/2,470,130,t-.25,rot=-2,sem=5);placa(c,'AGARRADO PELA GRADE',W/2,680,120,t-1.0,rot=1,sem=4,cor=(255,110,100));treme5(T,int(22*s*math.sin(t*85)),int(14*s*math.cos(t*71)))
def c_homem(T,t,g,d):
    """604.70 -> 610.40 : um homem bêbado foi apertar a pata dela. ficou muito ferido (só silhueta e placa)"""
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,480),1200,[skia.Color(60,66,120),skia.Color(12,10,32)])));k=suave(r(t,0,2.4));z=1+.12*r(t,0,d);c.save();c.translate(W/2,540);c.scale(z,z);c.translate(-W/2,-540)
    if t<3.55:
        x=mix(330,560,k);b=10*math.sin(t*3.2);S=(8,5,22);c.save();c.translate(x,1080);c.rotate(3.5*math.sin(t*2.1))
        p=skia.Path();p.moveTo(-330,60);p.cubicTo(-330,-250,-250,-300,-86,-340);p.lineTo(-74,-430);p.lineTo(74,-430);p.lineTo(86,-340);p.cubicTo(250,-300,320,-250,330,60);p.close();c.drawPath(p,tin(S));h=skia.Path();h.addOval(skia.Rect.MakeLTRB(b-124,-690,b+124,-388));c.drawPath(h,tin(S))
        g_=skia.Path();g_.moveTo(b-134,-556);g_.cubicTo(b-140,-740,b+140,-740,b+134,-556);g_.lineTo(b+138,-520);g_.lineTo(b-138,-520);g_.close();c.drawPath(g_,tin(S));c.drawCircle(b,-722,30,tin(S));c.restore()
        q=suave(r(t,1.0,3.3));ax,ay=mix(880,1075,q),mix(960,705,q);p=skia.Path();p.moveTo(x+250,940);p.quadTo(mix(x+330,x+400,q),mix(1010,900,q),ax,ay);l=tin(S,1,96);l.setStrokeCap(skia.Paint.kRound_Cap);c.drawPath(p,l);c.save();c.translate(ax,ay);c.rotate(mix(-60,-24,q));c.drawRoundRect(skia.Rect.MakeLTRB(-20,-52,84,46),40,40,tin(S))
        for i in range(4):c.drawRoundRect(skia.Rect.MakeXYWH(50,-50+i*25,(74,86,82,64)[i],23),11,11,tin(S))
        c.rotate(-58);c.drawRoundRect(skia.Rect.MakeXYWH(26,-22,80,30),15,15,tin(S));c.restore()
        for i in range(6):xx=1190+i*150;c.drawRect(skia.Rect.MakeLTRB(xx-30,-100,xx+30,H+100),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(xx-20,-100,xx+20,H+100),tin((96,100,130)));c.drawRect(skia.Rect.MakeLTRB(xx-14,-100,xx-6,H+100),tin((190,196,220),.7))
        pk=1-math.exp(-((t-2.2)/.06)**2);[(c.drawOval(skia.Rect.MakeXYWH(1410+s*60-24,520-17*pk,48,34*pk),tin((255,206,80))),c.drawCircle(1410+s*60-4,520,8*pk,tin((10,6,20)))) for s in(-1,1)]
        placa(c,'APERTAR A PATA DELA?',W/2,190,120,t-1.6,rot=-2,sem=5)
    c.restore()
    if t>=3.55:u=t-3.55;c.drawPaint(tin((10,6,18)));s=math.exp(-u*2.2);c.drawRect(skia.Rect.MakeWH(W,H),tin((200,20,40),.5*s));grades(c,1,7,60);placa(c,'MUITO FERIDO',W/2,560,170,u-.15,rot=-2,sem=5,cor=(255,110,100));treme5(T,int(22*s*math.sin(u*85)),int(14*s*math.cos(u*71)))
def c_sobre(T,t,g,d):
    """610.40 -> 612.35 : os dois sobreviveram"""
    letreiro(T.c,'OS DOIS SOBREVIVERAM',W/2,560,190,(140,230,150),(40,140,80),t=t-.05,rot=-2)
def x_perig(T,t,g,m,d):_frio(T,1);selo_(T.c,'PERIGOSA',W/2,890,t-1.35,rot=-5,tam=230);bate(T,t,1.45,18)
def x_zoo(T,t,g,m,d):
    n=0
    for i,q in enumerate((2.3,2.85,3.4)):selo_(T.c,'NÃO',[330,700,1040][i],[300,520,250][i],t-q,rot=(-8,5,-4)[i],tam=190);bate(T,t,q+.1,9)
def x_unico(T,t,g,m,d):neveca(T.c,g,70,110,.5);_frio(T,.7)
def c_presidio(T,t,g,d):
    """625.35 -> 632.20 : um presídio de segurança máxima. de gente. (2 s de silêncio)"""
    m=img4(T,'u_portao',t,.5,.5,1.05,1.40,d,cx1=.5,cy1=.52);c=T.c;neveca(c,g,80,110,.5);_frio(T,.8);k=entra(r(t,2.6,2.95))
    if t<3.55:letreiro(c,'SEGURANÇA MÁXIMA',W/2,250,180,BRA,(150,180,230),t=t-1.05,rot=-2)
    if t>=3.55:letreiro(c,'DE GENTE.',W/2,250,260,t=t-3.72,rot=0)
def c_700(T,t,g,d):
    """632.20 -> 636.05 : mais de 700 presos. e ela."""
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,560),1200,[skia.Color(112,128,206),skia.Color(38,34,92)])));k=suave(r(t,2.35,2.9));z=mix(1,1.0+3.6,k);X,Y=W/2,612;c.save();c.translate(mix(W/2,W/2,k),mix(540,540,k));c.scale(z,z);c.translate(-mix(W/2,X,k),-mix(540,Y-10,k));multidao(c,37,19,51,56,52,int(703*suave(r(t,.02,1.3))),.42)
    if t>2.3:c.drawCircle(X,Y-6,46,macio((255,236,150),.95*k,12));bicho(c,'r_ursa',X,Y+32,mix(40,86,k),0)
    c.restore()
    if t<2.35:letreiro(c,'+ DE 700 PRESOS',W/2,985,200,t=t-.45,rot=-2)
    else:letreiro(c,'E ELA',W/2,985,220,t=t-2.75,rot=-2)
def x_perp(T,t,g,m,d):_frio(T,1);citacao(T.c,['PRISÃO PERPÉTUA'],W/2,850,150,t-.75,'como a imprensa chamou',.03)
def c_nenhuma(T,t,g,d):
    """638.35 -> 643.90 : sentença de juiz eu não achei nenhuma; ninguém tinha data para tirá-la dali"""
    c=T.c;mesa(c);z=1.02+.08*r(t,0,d);c.save();c.translate(W/2,540);c.scale(z,z);c.rotate(-2)
    q=skia.Rect.MakeLTRB(-640,-400,640,400);c.drawRect(q.makeOffset(16,36),macio(ESC,.6,26));c.drawRoundRect(q.makeOutset(10,10),10,10,tin(ESC));c.drawRoundRect(q,6,6,tin((250,246,232)))
    for i,(a,b) in enumerate((('SENTENÇA','não encontrada'),('JUIZ','não encontrado'),('DATA DE SAÍDA','ninguém tinha'))):
        yy=-190+i*205;u=t-(.35,.95,2.6)[i];u>0 and texto(c,a+':',-560,yy,104,ESC,'Bangers','e',a=min(1,u*8));u>.3 and texto(c,b[:max(1,int(len(b)*r(u,.3,.75)+.5))],-560,yy+86,80,(200,30,60),'Bangers','e')
    c.restore()
def x_inesp(T,t,g,m,d):motas(T.c,g,24,(255,220,150),a=.45)
def x_adot(T,t,g,m,d):motas(T.c,g,26,(255,220,150),a=.5);letreiro(T.c,'ADOTARAM A KATYA',W/2,975,180,t=t-.65,rot=-2)
def x_maca(T,t,g,m,d):
    motas(T.c,g,26,(255,220,150),a=.5);[placa(T.c,s,x,y,110,t-q,rot=ro,sem=4+i) for i,(s,x,y,q,ro) in enumerate((('MAÇÃ',1130,960,.45,-3),('BISCOITO',1500,850,1.0,2),('DOCE',1560,1000,1.45,-2)))]
def x_cuida(T,t,g,m,d):motas(T.c,g,24,(255,220,150),a=.45)
def x_pisc(T,t,g,m,d):placa(T.c,'PISCINA PRÓPRIA',W/2,960,125,t-1.3,rot=-2,sem=5)
def x_dorme(T,t,g,m,d):
    neveca(T.c,g,60,60,.2);c=T.c
    for i in range(3):u=(t*.6+i/3)%1;texto(c,'Z',1180+130*u+20*math.sin(u*6),430-300*u,int(90+90*u),BRA,'Bangers',a=math.sin(math.pi*u))
def x_ac(T,t,g,m,d):
    motas(T.c,g,30,(255,240,170),a=.6);c=T.c
    if t>3.0:letreiro(c,'A KATYA ACORDOU!',W/2,985,190,t=t-3.30,rot=-2)
def x_est(T,t,g,m,d):
    neveca(T.c,g,60,70,.2);c=T.c;t>1.6 and halo_(c,*m(.5,.4),t-1.6)
def halo_(c,x,y,u):
    for i in range(6):a=(u*1.3+i/6)%1;xx=x+330*math.cos(i*2.4);yy=y+230*math.sin(i*2.4);s=46*math.sin(math.pi*a);c.drawLine(xx-s,yy,xx+s,yy,tin((255,244,190),.95,7));c.drawLine(xx,yy-s,xx,yy+s,tin((255,244,190),.95,7))
def x_chefe(T,t,g,m,d):citacao(T.c,['NÃO VAMOS DAR','PRA NINGUÉM.'],W/2,830,140,t-2.0,'um dos chefes do presídio',.035)
def c_noticia(T,t,g,d):
    """676.25 -> 680.45 : olha o que a notícia dizia, num cantinho (o foco desce para o cantinho do jornal)"""
    c=T.c;mesa(c);k=suave(r(t,1.0,3.4));z=mix(1.0,2.35,k);c.save();c.translate(W/2,540);c.scale(z,z);c.rotate(mix(-3,0,k));c.translate(-mix(0,330,k),-mix(0,262,k));q=skia.Rect.MakeLTRB(-640,-440,640,440);c.drawRect(q.makeOffset(16,36),macio(ESC,.6,26));c.drawRect(q.makeOutset(8,8),tin(ESC));c.drawRect(q,tin((240,234,216)));texto(c,'NOTÍCIAS DO PRESÍDIO',0,-340,120,ESC,'Bangers');c.drawLine(-600,-316,600,-316,tin(ESC,1,7));f=skia.Rect.MakeLTRB(-600,-290,40,120);c.save();c.clipRect(f,True);c.drawRect(f,tin((170,196,226)));bicho(c,'r_ursa',-280,130,380,0);c.restore();c.drawRect(f,tin(ESC,1,6))
    for i in range(14):y=-276+i*30;c.drawLine(80,y,600-(120 if i%5==4 else 0),y,tin((90,84,100),.55,9))
    for i in range(9):y=160+i*30;c.drawLine(-600,y,40-(160 if i%4==3 else 0),y,tin((90,84,100),.55,9))
    b=skia.Rect.MakeLTRB(86,196,590,330);c.drawRect(b,tin((255,228,120),r(t,2.2,2.6)));c.drawRect(b,tin(ESC,1,4));texto(c,'Em 15 anos, ela nunca',338,252,48,ESC,'Bangers');texto(c,'saiu da jaula.',338,308,48,ESC,'Bangers')
    for i in range(3):y=356+i*30;c.drawLine(86,y,590-(200 if i==2 else 0),y,tin((90,84,100),.55,9))
    c.restore()
def c_15(T,t,g,d):
    """680.45 -> 687.55 : em 15 anos ela nunca saiu da jaula. nenhuma vez. (quinze invernos passam na mesma imagem; depois silêncio)"""
    m=img4(T,'u_rosto',t,.5,.48,1.18,1.45,d,cx1=.5,cy1=.42);c=T.c;q=(t/3.55)*15;n=min(15,int(q)+1);f=q%1 if t<3.55 else 0.;inv=.5+.5*math.cos(f*2*math.pi)
    if t<3.55:c.drawPaint(tin((20,60,150),.34*inv));c.drawPaint(tin((255,190,80),.20*(1-inv)));neveca(c,g*1.6,90,240,.4) if inv>.45 else None;folhinha(c,str(n),1640,830,.72,9,sub='ANO' if n==1 else 'ANOS',rot=4)
    else:_frio(T,1);neveca(c,g,26,34,.1);folhinha(c,'15',1640,830,.72,9,sub='ANOS',rot=4)
    escuro(T,.30*r(t,3.5,4.2))
def x_2019(T,t,g,m,d):folhinha(T.c,'ABRIL',330,400,1.1,t-.05,sub='2019',rot=-4);_frio(T,.6)
def c_crime(T,t,g,d):
    """691.15 -> 696.0 : pera: qual foi o crime dela?"""
    m=img4(T,'u_rosto',t,.5,.40,1.6,1.95,d,cx1=.5,cy1=.36);c=T.c;_frio(T,.6)
    letreiro(c,'QUAL FOI O CRIME DELA?',W/2,975,170,t=t-2.60,rot=-2)
def x_sai(T,t,g,m,d):
    motas(T.c,g,40,(255,236,170),a=.7);T.c.drawPaint(tin((255,240,190),.75*(1-r(t,0,.8))))
def x_novo(T,t,g,m,d):motas(T.c,g,24,(255,240,180),a=.5);placa(T.c,'JUNHO DE 2019',420,170,110,t-.35,rot=-2,sem=5)
def x_queria(T,t,g,m,d):motas(T.c,g,20,(255,240,180),a=.45)
KP=[(0,dict(NEUTRO,te='punho',td='segura',mex=-104,mey=96,mer=188,mdx=66,mdy=20,mdr=10,ox=.2,oy=.4,se=-4,sd=-4,sae=8,sad=8,luz=.2,lampy=0,crot=4)),(2.9,dict(NEUTRO,te='punho',td='punho',ox=0,oy=.0,se=-6,sd=-6,sae=12,sad=12,crot=0,luz=.12,abe=.9,abd=.9)),(6.1,dict(NEUTRO,te='aberta',td='aberta',mex=-116,mey=40,mer=-18,mdx=116,mdy=40,mdr=18,se=-8,sd=-8,sae=12,sad=12,crot=3,luz=.12))]
def c_procurei(T,t,g,d):
    """708.60 -> 716.20 : procurei e não achei notícia confirmada. então prefiro te dizer a verdade: eu não sei"""
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,500),1250,[skia.Color(66,58,112),skia.Color(18,12,40)])));z=1+.09*r(t,0,d);c.save();c.translate(W/2,560);c.scale(z,z);c.translate(-W/2,-560);p=ator('k1proc',d,KP,[],semente=91)(t);delegado(c,p,560,1040,.98)
    k=volta(r(t,.1,.5),1.2);c.save();c.translate(1340,mix(1500,520,k));c.rotate(2);q=skia.Rect.MakeLTRB(-380,-330,380,330);c.drawRect(q.makeOffset(14,28),macio(ESC,.5,20));c.drawRoundRect(q.makeOutset(10,10),14,14,tin(ESC));c.drawRoundRect(q,10,10,tin((246,242,252)));texto(c,'KATYA, DEPOIS DE 2019',0,-240,62,(88,50,150),'Bangers');c.drawLine(-330,-206,330,-206,tin((88,50,150),.6,5))
    for i in range(4):
        u=t-.8-i*.5
        if u<=0:continue
        y=-140+i*108;w=[560,470,520,430][i]*min(1,u*3);c.drawRoundRect(skia.Rect.MakeXYWH(-330,y,w,24),10,10,tin((170,160,196)));c.drawRoundRect(skia.Rect.MakeXYWH(-330,y+38,w*.7,18),8,8,tin((206,198,224)));v=u-.35
        if v>0:a=min(1,v*8);[c.drawLine(300-22,y+30+s*22,300+22,y+30-s*22,tin((214,40,60),a,11)) for s in(-1,1)]
    c.restore();c.restore();t>5.9 and letreiro(c,'EU NÃO SEI.',1340,985,170,BRA,(200,196,226),t=t-6.05,rot=-2)
def x_unica(T,t,g,m,d):neveca(T.c,g,30,40,.15)
def x_tras(T,t,g,m,d):neveca(T.c,g,30,40,.15)
def c_ficha1(T,t,g,d):
    """722.70 -> 725.30 : três linhas em branco"""
    c=T.c;z=1.0+.07*r(t,0,d);c.save();c.translate(W/2,540);c.scale(z,z);c.translate(-W/2,-540);mesa(c);k=sai(r(t,0,.35));e=mix(1.4,1.10,k);ficha6(c,W/2,520,'1',[('CRIME','',t+1),('PENA','',t+1),('DATA DE SAÍDA','',t+1)],retrato=retrato_de('r_ursa',440,10),rot=-2,e=e,culpado=0,g=g);c.save();c.translate(W/2,520);c.rotate(-2);c.scale(e,e)
    for i in range(3):yy=-190+i*138;c.drawLine(-188,yy+74,640,yy+74,tin(ESC,.35,6))
    texto(c,'CULPADO',-188,-190+3*138-4,50,(210,30,60),'Bangers','e');c.drawLine(-188,-190+3*138+74,640,-190+3*138+74,tin(ESC,1,8));c.restore();u=sai(r(t,1.0,1.45));t>1.0 and (c.save(),c.translate(1320,838),c.rotate(-7),c.scale(mix(1.25,1,u),mix(1.25,1,u)),letreiro(c,'INOCENTE',0,0,170,(30,150,84),(14,100,54),t=9,al=u) if 0 else carimbao(c,'INOCENTE',0,0,t-1.0,rot=0,tam=170),c.restore());c.restore();vinheta(T.a,.45)
_L=[(570.95,titulo_(1,'A QUE NINGUÉM VEIO BUSCAR',160,'azul')),(573.90,des('lembra','h_ursa',(.5,.5,1.12,1.3),x_lembra)),(576.05,des('katya','u_rosto',(.5,.5,1.08,1.22,.5,.46),x_katya)),(577.85,vid('ursa_','ursorosto',.3,(1.03,1.14,.5,.45),x_ilu)),(579.40,des('divida','u_trato',(.5,.5,1.05,1.22,.5,.5),x_divida)),(582.10,mapa_('mapa1',(30,40),(67,48),520,1300,{'Kazakhstan':1},(63.62,53.21),'CAZAQUISTÃO',lx=560,ly=850,tam=160)),(584.20,des('garantia','u_trato',(.6,.42,1.5,1.7,.64,.42),x_gar)),(587.25,des('buscar','u_circo',(.5,.5,1.05,1.18),x_buscar)),(590.0,des('nunca1','u_espera',(.5,.5,1.3,1.05),x_nunca)),(592.75,des('camp','u_acampa',(.5,.5,1.05,1.2),x_camp)),(597.80,des('a2004','u_acampa',(.5,.45,1.55,1.75,.5,.42),x_2004)),(599.30,des('mao','u_mao',(.5,.5,1.08,1.5,.56,.5),x_mao)),(601.20,pal('susto1',com_lento(c_susto),None)),(604.70,pal('homem1',c_homem,None)),(610.40,pal('sobre',c_sobre,'roxo')),(612.35,des('perig','u_rosto',(.5,.45,1.4,1.7,.5,.40),x_perig)),(615.10,des('zoo','u_recusa',(.5,.5,1.05,1.2),x_zoo)),(619.90,des('unico','u_portao',(.5,.5,1.7,1.35,.5,.52),x_unico)),(625.35,_f('presidio',c_presidio)),(632.20,pal('c700',c_700,None)),(636.05,des('perp','u_rosto',(.5,.48,1.15,1.3,.5,.44),x_perp)),(638.35,pal('nenhuma',c_nenhuma,None)),
(643.90,des('inesp','u_presos',(.72,.42,1.8,1.55,.70,.45),x_inesp)),(646.65,des('adot','u_presos',(.5,.5,1.25,1.05),x_adot)),(649.20,des('maca','u_presos',(.55,.5,1.2,1.4,.62,.48),x_maca)),(651.90,des('cuida','u_cuida',(.5,.48,1.0,1.12,.52,.45),x_cuida)),(656.20,des('pisc','u_piscina',(.5,.5,1.05,1.18),x_pisc)),(658.40,des('dorme','u_dorme',(.5,.5,1.05,1.18),x_dorme)),(660.40,des('acorda','u_acorda',(.5,.5,1.05,1.3,.5,.45),x_ac)),(666.05,des('estatua','h_estatua',(.5,.42,1.25,1.05,.5,.47),x_est)),(669.90,des('chefe1','u_cuida',(.62,.55,1.5,1.7,.66,.55),x_chefe)),(676.25,pal('noticia',c_noticia,None)),(680.45,_f('quinze',c_15)),(687.55,des('a2019','u_rosto',(.5,.5,1.05,1.2),x_2019)),(691.15,_f('crime1',c_crime)),(696.0,des('sai1','u_sai',(.5,.5,1.35,1.1),x_sai)),(698.95,des('novo1','u_novo',(.5,.5,1.05,1.2),x_novo)),(702.90,fto('real1','ursaflor',(.5,.5,1.05,1.22,.5,.46),x_ilu)),(706.30,vid('queria','ursosai',4.5,(1.03,1.12,.5,.5),x_ilu)),(708.60,pal('procurei',c_procurei,None)),(716.20,des('unica1','u_vazia',(.5,.5,1.05,1.18,.5,.5),x_unica)),(721.15,des('tras1','u_vazia',(.5,.52,1.25,1.33),x_tras)),(722.70,_f('ficha1',c_ficha1)),(725.30,None)]
CENAS=fecha(_L)
