"""Caso 3: as formigas do Maranhão. O trecho que é lenda aparece dentro de um livro antigo."""
from aux6 import *
def x_vela(T,t,g,m,d):motas(T.c,g,20,(255,214,130),a=.45)
def livro(T,t,k=1.):
    """moldura de livro velho por cima da cena (a parte contada pelo padre)"""
    c=T.c;q=skia.Path();q.addRect(skia.Rect.MakeLTRB(-20,-20,W+20,H+20));i=skia.Path();i.addRoundRect(skia.Rect.MakeLTRB(104,74,W-104,H-74),26,26);q=skia.Op(q,i,skia.PathOp.kDifference_PathOp);c.drawPath(i,macio((50,24,8),.75,26,34));c.drawPath(q,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(W,0)],[skia.Color(224,190,132),skia.Color(246,222,170),skia.Color(214,178,118)])));c.drawPath(i,tin((92,48,20),1,9));j=skia.Path();j.addRoundRect(skia.Rect.MakeLTRB(66,42,W-66,H-42),16,16);c.drawPath(j,tin((140,84,40),1,4))
    for x in(66,W-66):
        for y in(42,H-42):
            sx=1 if x<W/2 else -1;sy=1 if y<H/2 else -1;p=skia.Path();p.moveTo(x,y+sy*96);p.cubicTo(x+sx*8,y+sy*30,x+sx*30,y+sy*8,x+sx*96,y);p.moveTo(x+sx*30,y+sy*30);p.addCircle(x+sx*27,y+sy*27,13);c.drawPath(p,tin((140,84,40),1,6))
    c.drawRect(skia.Rect.MakeLTRB(W/2-34,-20,W/2+34,H+20),skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(W/2-34,0),P2(W/2+34,0)],[skia.Color(40,18,6,0),skia.Color(40,18,6,105),skia.Color(40,18,6,0)])))
def L_(fx=None):
    def h(T,t,g,m,d):fx and fx(T,t,g,m,d);livro(T,t)
    return h
def x_fav(T,t,g,m,d):letreiro(T.c,'O MEU FAVORITO',W/2,985,190,t=t-.55,rot=-2)
def x_nosso(T,t,g,m,d):letreiro(T.c,'E É NOSSO',W/2,985,210,BRA,t=t-.05,rot=-2)
def x_1713(T,t,g,m,d):motas(T.c,g,20,(255,214,130),a=.45);folhinha(T.c,'1713',400,430,1.2,t-.20,sub='ANO',rot=-4,cor=(150,84,40))
def x_farinha(T,t,g,m,d):x_vela(T,t,g,m,d);placa(T.c,'SUMIU A FARINHA',W/2,965,130,t-1.55,rot=-2,sem=5)
def x_par(T,t,g,m,d):
    c=T.c;motas(c,g,16,(230,200,150),a=.4)
    if t>2.0:u=t-2.0;treme5(T,int(9*math.sin(t*46)*math.exp(-u*.9)),int(5*math.cos(t*39)*math.exp(-u*.9)));poeira(T.c,900,300,min(.69,u*.45),18,600,(220,196,160),sem=6) if u<1.5 else None;letreiro(T.c,'PODE CAIR!',W/2,250,200,VERM,(150,10,30),t=u-.05,rot=-3)
def x_acusa(T,t,g,m,d):x_vela(T,t,g,m,d);t>.6 and laco(T.c,*m(.405,.88),250,125,t-.75)
FORM=(.62,.86)
def c_proc(T,t,g,d):
    """347.25 -> 349.05 : processam as formigas"""
    c=T.c;raios(c,W/2,560,18,(255,226,90),.22,g*.3);s=elast(t-.05,2.4,6)
    for i,x in enumerate((420,W/2,1500)):bicho(c,'r_formiga',x,860+(0 if i==1 else 20),(620 if i==1 else 460)*elast(t-.05-.1*(i!=1),2.4,6),0,rot=2*math.sin(g*5+i))
    selo_(c,'PROCESSADAS',W/2,900,t-.55,rot=-4,tam=210);bate(T,t,.65,18)
def x_olha(T,t,g,m,d):pass
def x_corte(T,t,g,m,d):
    x_vela(T,t,g,m,d);c=T.c;placa(c,'JUIZ',960,170,130,t-1.55,rot=-2,sem=3);placa(c,'PAPELADA',420,960,120,t-2.45,rot=-3,sem=5);placa(c,'TESTEMUNHA',1450,960,120,t-3.42,rot=3,sem=6)
def x_def(T,t,g,m,d):x_vela(T,t,g,m,d);placa(T.c,'DR. DEFENSOR DAS FORMIGAS' if 0 else 'O DEFENSOR DELAS',560,950,130,t-.75,rot=-2,sem=5)
def x_fof(T,t,g,m,d):x_vela(T,t,g,m,d);selo_(T.c,'SUSPEITO',1500,760,t-1.55,cor=(214,40,60),rot=6,tam=140)
def x_cap(T,t,g,m,d):x_vela(T,t,g,m,d);letreiro(T.c,'94 ANOS',W/2,985,220,t=t-1.95,rot=-2)
KN=[(0,dict(NEUTRO,te='punho',td='aponta',mdx=130,mdy=-130,mdr=6,mex=-90,mey=70,boca=.3,abe=1.1,abd=1.1)),(.95,dict(NEUTRO,te='aberta',td='aberta',mex=-140,mey=-20,mer=-40,mdx=140,mdy=-20,mdr=40,se=-14,sd=-14,abe=1.25,abd=1.25,boca=.5)),(1.95,dict(APONTA,te='punho',td='aponta',mdx=176,mdy=20,mdr=84,mex=-96,mey=80,vira=.6,ox=.9,luz=1,lampy=-40,abe=1.2,abd=1.2,se=-12,sd=-12))]
def c_nada(T,t,g,d):
    """370.50 -> 373.65 : mas nada, nada ganha disso aqui (o delegado mostra o processo)"""
    c=T.c;p=ator('k3nada',d,KN,[(.95,'y',-420)],semente=83)(t);delegado(c,p,520,1070,1.02);k=volta(r(t,1.45,1.85),1.5);c.save();c.translate(1360,mix(1500,540,k));c.rotate(4+1.1*math.sin(g*1.3));_processo(c);c.restore()
def _processo(c,w=400,h=460):
    q=skia.Rect.MakeLTRB(-w/2*1.3,-h/2*1.3,w/2*1.3,h/2*1.3);c.drawRect(q.makeOffset(14,30),macio(ESC,.6,22));c.drawRoundRect(q.makeOffset(16,14).makeOutset(9,9),8,8,tin(ESC));c.drawRoundRect(q.makeOffset(16,14),6,6,tin((206,170,110)));c.drawRoundRect(q.makeOutset(9,9),10,10,tin(ESC));c.drawRoundRect(q,7,7,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(0,-60),460,[skia.Color(248,226,172),skia.Color(212,172,106)])));letreiro(c,'PROCESSO',0,-170,120,(120,54,24),(80,30,14),rot=0,fundo=None,borda=(248,226,172));texto(c,'Os frades',0,-70,74,(80,40,20),'Bangers');texto(c,'contra',0,10,60,(120,70,40),'Outfit');texto(c,'as formigas',0,96,86,(80,40,20),'Bangers');c.drawCircle(0,206,58,tin(ESC));c.drawCircle(0,206,50,tin((190,30,40)));c.drawCircle(0,206,34,tin((226,70,70),1,5));c.save();c.translate(0,228);bicho(c,'r_formiga',0,0,46,1);c.restore()
def x_19(T,t,g,m,d):folhinha(T.c,'19',430,470,1.3,t-.02,sub='JUNHO',rot=-4,cor=(150,84,40));letreiro(T.c,'1714',430,960,200,t=t-1.55,rot=-3)
def x_lei(T,t,g,m,d):letreiro(T.c,'AVISAR AS ACUSADAS',W/2,985,170,BRA,t=t-1.30,rot=-2)
def x_esc(T,t,g,m,d):motas(T.c,g,18,(255,236,170),a=.4)
def x_baixo(T,t,g,m,d):motas(T.c,g,18,(255,236,170),a=.4)
def c_frase(T,t,g,d):
    """391.95 -> 396.60 : citei as formigas em sua própria pessoa (letra por letra no papel velho)"""
    c=T.c;mesa(c);z=1.03+.07*r(t,0,d);c.save();c.translate(W/2,540);c.scale(z,z);c.rotate(-1.5);q=skia.Rect.MakeLTRB(-780,-400,780,400);c.drawRect(q.makeOffset(16,36),macio(ESC,.6,26));rg=np.random.default_rng(3);p=skia.Path();N=40;L=[(-780+1560*i/N,-400+rg.uniform(-9,9)) for i in range(N+1)]+[(780+rg.uniform(-9,9),-400+800*i/20) for i in range(1,20)]+[(780-1560*i/N,400+rg.uniform(-9,9)) for i in range(N+1)]+[(-780+rg.uniform(-9,9),400-800*i/20) for i in range(1,20)];p.addPoly([P2(*v) for v in L],True);c.drawPath(p,tin(ESC,1,18));c.drawPath(p,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(0,-40),900,[skia.Color(250,230,178),skia.Color(206,164,98)])));c.save();c.clipPath(p,True)
    for i in range(9):c.drawLine(-660,-330+i*22,(620 if i%3 else 380)*1.,-330+i*22,tin((110,64,34),.26,5)) if i<4 else None
    for i in range(3):c.drawLine(-660,300+i*24,(560 if i<2 else 120),300+i*24,tin((110,64,34),.26,5))
    c.drawRect(skia.Rect.MakeLTRB(-640,-52,mix(-640,650,suave(r(t,2.6,3.3))),40),tin((255,214,60),.55)) if t>2.6 else None
    n=int(t/.058);tot=0
    for i,l in enumerate(('“CITEI AS FORMIGAS','EM SUA PRÓPRIA','PESSOA.”')):
        v=l[:max(0,n-tot)];tot+=len(l);v and texto(c,v,-640,-120+i*150,150,(74,34,16),'Bangers','e')
    c.restore();c.restore();placa(c,'ESTÁ NO PROCESSO',1450,960,100,t-2.9,rot=-2,sem=5)
def x_padre(T,t,g,m,d):x_vela(T,t,g,m,d);placa(T.c,'PADRE E ESCRITOR',480,180,110,t-.65,rot=-2,sem=5)
def D_(tx,q0=.12,cor=AMAR,tam=165):
    def h(T,t,g,m,d):livro(T,t);letreiro(T.c,tx,W/2,960,tam,cor,t=t-q0,rot=-2)
    return h
def x_inv(T,t,g,m,d):livro(T,t);selo_(T.c,'INVASOR',W/2,900,t-1.0,rot=-5,tam=210);bate(T,t,1.1,14)
def fila(T,t,g,m,v=.75):
    """três filas de formigas andando para o portão: cada uma inteira, com vão entre elas, encolhendo com a distância e sumindo no capim"""
    c=T.c;yh=.35;q=.70;x0,ya=m(.5,.45);x1,yb=m(.5,.95);S=(yb-ya)/.5
    for i in range(9,-1,-1):
        for j in(-1.5,-.5,.5,1.5):
            w=.92*q**(i-(v*(g%40)+.37*(j+1.5))%1);y=yh+w
            if y>1.2 or w<.27:continue
            op=min(1,(w-.27)/.08);alt=S*w*.31;x,yy=m(.505+.205*j*w+.003*math.sin(g*7+i*2+j),y);f=i*1.7+j*2.3
            c.save();c.translate(x,yy);c.rotate(-j*9*w/.7);c.scale(1,.72);k=2.*math.sin(g*15+f)
            bicho(c,'r_formigav',alt*.05,alt*.08,alt,1,rot=k,op=.34*op);bicho(c,'r_formigav',0,0,alt,0,rot=k,op=op);c.restore()
def x_fila(T,t,g,m,d):fila(T,t,g,m);motas(T.c,g,18,(255,236,170),a=.4)
def c_lenda(T,t,g,d):
    """423.00 -> 424.95 : só que essa parte é lenda (o livro fecha com força)"""
    c=T.c;k=entra(r(t,.45,.72));fila(T,t,g,img4(T,'a_partem',t+4,.5,.55,1.3,1.3,2.));escuro(T,.75*r(t,.3,.6))
    # as duas páginas dobram para o meio e a capa aparece
    if k<1:
        c.save();c.translate(W/2,0);c.scale(max(.02,1-k),1);c.translate(-W/2,0);T_=T.c;livro(T,t);c.restore()
    if t>.62:
        e=mix(1.5,1,sai(r(t,.62,.80)));c.save();c.translate(W/2,520);c.scale(e,e);c.rotate(-4);q=skia.Rect.MakeLTRB(-470,-400,470,400);c.drawRect(q.makeOffset(18,40),macio(ESC,.7,28));c.drawRoundRect(q.makeOutset(12,12),20,20,tin(ESC));c.drawRoundRect(q.makeOffset(10,8),14,14,tin((240,220,170)));c.drawRoundRect(q,14,14,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(-470,0),P2(470,0)],[skia.Color(90,34,22),skia.Color(156,66,38),skia.Color(112,44,28)])));c.drawRect(skia.Rect.MakeLTRB(-410,-400,-396,400),tin((60,22,14)));c.drawRoundRect(skia.Rect.MakeLTRB(-370,-350,430,350),10,10,tin((236,190,90),1,8));letreiro(c,'LENDA',30,70,300,rot=0,t=9);c.restore();poeira(c,W/2,900,min(.69,(t-.62)*.6),22,760,(226,200,160),sem=8) if t<1.7 else None
    bate(T,t,.72,20)
def x_hist(T,t,g,m,d):motas(T.c,g,44,(255,236,190),a=.6);placa(T.c,'HISTORIADOR, SÉCULO 19',560,950,110,t-1.05,rot=-2,sem=5)
def x_exist(T,t,g,m,d):selo_(T.c,'EXISTIU',W/2,560,t-.45,cor=(30,150,84),rot=-7,tam=240);bate(T,t,.55,12)
def c_para(T,t,g,d):
    """432.00 -> 437.35 : ele para no dia 20 de junho de 1714, um dia depois da leitura"""
    c=T.c;z=1+.05*r(t,0,d);c.save();c.translate(W/2,540);c.scale(z,z);c.translate(-W/2,-540);c.drawLine(150,700,1770,700,tin(ESC,1,34));k=suave(r(t,.2,1.5));x=mix(150,1130,k);c.drawLine(150,700,x,700,tin(AMAR,1,18))
    if t>1.6:
        for i in range(12):a=1170+i*52;c.drawLine(a,700,a+26,700,tin((130,110,170),1,12))
    folhinha(c,'19',470,410,.95,t-3.50,sub='JUNHO',rot=-3,cor=(150,84,40));folhinha(c,'20',1130,410,1.15,t-1.05,sub='JUNHO',rot=3,cor=(200,40,50));placa(c,'LEITURA',470,860,96,t-3.75,rot=-2,sem=4);placa(c,'O PROCESSO PARA',1150,860,104,t-1.65,rot=2,sem=5,cor=(255,110,100));c.restore()
def c_semsent(T,t,g,d):
    """437.35 -> 439.35 : sem sentença"""
    c=T.c;mesa(c);z=1.02+.08*r(t,0,d);c.save();c.translate(W/2,540);c.scale(z,z);c.rotate(2);q=skia.Rect.MakeLTRB(-620,-410,620,410);c.drawRect(q.makeOffset(16,36),macio(ESC,.6,26));c.drawRoundRect(q.makeOutset(10,10),10,10,tin(ESC));c.drawRoundRect(q,6,6,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(0,-40),800,[skia.Color(250,230,178),skia.Color(210,170,104)])));texto(c,'SENTENÇA:',-520,-210,150,(80,40,20),'Bangers','e');[c.drawLine(-520,-60+i*120,520,-60+i*120,tin((110,64,34),.35,5)) for i in range(4)];c.restore();letreiro(c,'EM BRANCO',W/2,700,210,VERM,(150,10,30),t=t-.45,rot=-4)
def x_300(T,t,g,m,d):
    c=T.c;motas(c,g,22,(200,220,190),a=.35);k=suave(r(t,.9,2.6));n=int(mix(1714,2026,k))
    if t<3.9:placa(c,'ESPERANDO DESDE 1714' if t<.9 else f'{n}',1420,190,130 if t>=.9 else 100,9,rot=2,sem=5)
    t>3.9 and letreiro(c,'+ DE 300 ANOS NA FILA',W/2,985,170,t=t-3.95,rot=-2)
def c_ficha3(T,t,g,d):
    """446.35 -> 451.95 : a ficha das formigas; o carimbo desce, para no ar e volta"""
    c=T.c;z=1.0+.06*r(t,0,d);c.save();c.translate(W/2,540);c.scale(z,z);c.translate(-W/2,-540);mesa(c);k=entra(r(t,0,.20));e=mix(1.9,1.10,k);ficha6(c,W/2,520,'3',[('CRIME','FURTO DE FARINHA',t-.35),('SITUAÇÃO','AGUARDANDO DESDE 1714',t-1.35)],retrato=retrato_de('r_formiga',430,6),rot=mix(12,-2,k),e=e,culpado=t-2.2,g=g)
    y=mix(-420,520,suave(r(t,2.35,2.95)))-900*entra(r(t,3.75,4.15))+7*math.sin(t*26)*(2.95<t<3.75)
    if 2.3<t<4.2:
        s=lim((y+420)/940);c.drawOval(skia.Rect.MakeLTRB(1330-230*s,800,1330+230*s,880),macio(ESC,.45*s,24));c.save();c.translate(1330,y);c.rotate(-4)
        c.drawRoundRect(skia.Rect.MakeLTRB(-58,-260,58,80),40,40,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-44,-246,44,70),32,32,tin((176,96,54)));c.drawCircle(0,-290,96,tin(ESC));c.drawCircle(0,-290,82,tin((206,120,70)));c.drawCircle(-26,-318,22,tin((250,200,150),.7));c.drawRoundRect(skia.Rect.MakeLTRB(-250,70,250,190),24,24,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-234,84,234,172),16,16,tin((150,84,50)));c.drawRect(skia.Rect.MakeLTRB(-234,150,234,172),tin((30,150,84)));c.restore()
    selo_(c,'SEM SENTENÇA',1330,838,t-4.2,cor=(110,100,140),rot=-7,tam=135);c.restore();vinheta(T.a,.45);corte(T,t,0,60,.1)
def c_dmal(T,t,g,d):
    """400.80 -> 402.25 : a formiga se explica (dentro do livro)"""
    img4(T,'a_despensa',t,.72,.55,1.7,1.8,d,brilho=.55);c=T.c
    for x,h,a in((520,470,.12),(1400,470,.18)):bicho(c,'r_formiga',x,900,h*elast(t-a,2.4,6),0,rot=2*math.sin(g*5+x))
    bicho(c,'r_formiga',W/2,925,720*elast(t-.02,2.4,6),0,rot=2.5*math.sin(g*4));letreiro(c,'NÃO É POR MAL',W/2,925,170,t=t-.35,rot=-2);livro(T,t)
_L=[(321.95,titulo_(3,'AS RÉS',300,'azul')),(323.95,vid('fav','formterra',.2,(1.05,1.18,.45,.6),x_fav)),(326.20,vid('nosso','formcorda',1.,(1.1,1.35,.62,.35),x_nosso)),(328.35,mapa_('mapa3',(-55,-20),(-45,-5),520,1650,{'Brazil':1},(-44.3,-2.53),'SÃO LUÍS',sub='Maranhão',lx=470,ly=850,tam=180)),(330.45,des('conv','a_convento',(.5,.5,1.05,1.18,.52,.46),x_1713)),(333.85,des('frades','a_frades',(.5,.5,1.05,1.2,.5,.55),x_farinha)),(337.15,des('despensa','a_despensa',(.5,.55,1.08,1.3,.55,.62),x_vela)),(338.70,des('parede3','a_parede',(.5,.62,1.35,1.02,.5,.5),x_par)),(342.70,des('acusa3','a_acusa',(.5,.5,1.0,1.07,.5,.5),x_acusa)),(345.10,vid('real3','formgrade',1.,(1.05,1.2,.5,.5),quieto_)),(347.25,pal('proc',c_proc,'roxo')),(349.05,fto('olha','formfoto',(.5,.5,1.08,1.5,.5,.45),x_olha)),
(350.90,des('corte3','a_tribunal',(.5,.5,1.04,1.14),x_corte)),(355.45,des('semdef','a_tribunal',(.66,.60,1.5,1.75,.70,.62),x_vela)),(357.70,des('def3','a_defensor',(.5,.5,1.05,1.2,.52,.48),x_def)),(361.70,des('fofoca','a_fofoca',(.5,.5,1.05,1.22,.5,.48),x_fof)),(366.20,des('capitao','a_capitao',(.5,.55,1.05,1.3,.5,.42),x_cap)),(370.50,pal('nada3',c_nada,'azul')),(373.65,des('d19','a_lupa',(.6,.5,1.15,1.05),x_19,b=.8)),(376.75,des('lei','a_lupa',(.5,.5,1.3,1.6,.55,.55),x_lei)),(380.45,des('escr','a_escrivao',(.5,.46,1.0,1.1,.5,.44),x_esc)),(386.10,des('baixo','a_baixo',(.5,.44,1.14,1.0,.5,.5),x_baixo)),(389.80,des('regis','a_escrivao',(.52,.30,1.5,1.62,.53,.29),x_esc)),(391.95,pal('frase',c_frase,None)),
(396.60,des('padre','a_padre',(.5,.5,1.05,1.3,.5,.5),x_padre)),(400.80,_f('dmal',c_dmal)),(402.25,des('dcom','a_despensa',(.5,.6,1.25,1.4,.55,.65),D_('SÓ QUEREM COMER'))),(403.70,des('ddorme','a_dormem',(.5,.5,.90,.95),D_('TRABALHAM MAIS QUE OS FRADES',.35,tam=125))),(405.65,des('dantes','a_antes',(.5,.5,1.25,1.05),D_('JÁ MORAVAM ALI',1.45))),(408.55,des('dinv','a_convento',(.5,.5,1.1,1.3,.52,.46),x_inv)),(410.85,des('dfim','a_padre',(.5,.45,1.12,1.22,.5,.43),L_())),(412.35,des('dterr','a_terreno',(.5,.5,.91,.95),L_(lambda T,t,g,m,d:placa(T.c,'TERRENO DELAS',W/2,905,125,t-1.4,rot=-2,sem=5)))),(415.30,des('dsent','a_baixo',(.5,.5,.98,.91),L_())),(417.65,des('dpart','a_partem',(.5,.5,1.05,1.18,.5,.52),L_(x_fila))),(421.45,des('lindo','a_partem',(.5,.52,1.18,1.3,.5,.55),L_(x_fila))),(423.00,_f('lenda',c_lenda)),(424.95,des('hist','a_historiador',(.5,.5,1.05,1.22,.52,.46),x_hist)),(430.10,des('exist','a_lupa',(.5,.5,1.2,1.35),x_exist)),(432.00,pal('para3',c_para,'azul')),(437.35,pal('sems',c_semsent,None)),(439.35,des('espera3','a_espera',(.5,.5,1.05,1.28,.5,.55),x_300)),(446.35,_f('ficha3',c_ficha3)),(451.95,None)]
CENAS=fecha(_L)
