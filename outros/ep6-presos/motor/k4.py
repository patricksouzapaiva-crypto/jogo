"""Caso 4: o pombo de Mumbai e o intervalo dos ratos fica em ki.py."""
from aux6 import *
def x_porto(T,t,g,m,d):
    motas(T.c,g,16,(255,220,170),a=.3);placa(T.c,'PORTO DE MUMBAI',560,180,120,t-1.05,rot=-2,sem=5)
def x_patas(T,t,g,m,d):
    c=T.c
    if t>.35:letreiro(c,'1 ANEL EM CADA PATA',W/2,975,160,t=t-.45,rot=-2)
ANEL=((60,66,86),(214,222,240),(120,128,152))
def c_anel(T,t,g,d):
    """209.65 -> 212.95 : uma escrita que parecia chinês (o anel girando, com os riscos)"""
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,480),1200,[skia.Color(150,52,60),skia.Color(40,10,34)])));z=1+.10*r(t,0,d);c.save();c.translate(W/2,500);c.scale(z,z);c.rotate(-6);q=skia.Rect.MakeLTRB(-560,-190,560,190);c.drawRoundRect(q.makeOffset(16,40),190,190,macio(ESC,.6,30));c.drawRoundRect(q.makeOutset(14,14),190,190,tin(ESC));c.drawRoundRect(q,176,176,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,-190),P2(0,190)],[skia.Color(90,98,122),skia.Color(236,240,250),skia.Color(168,176,198),skia.Color(76,82,106)],[0,.3,.62,1])));c.save();p=skia.Path();p.addRoundRect(q,176,176);c.clipPath(p,True);dx=-120*t
    ft=skia.Font(skia.Typeface.MakeFromFile('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'),230)
    for k in range(3):c.drawString('賽鴿 2023 台灣',-620+k*1500+dx+120,84,ft,tin((44,48,68)));c.drawString('賽鴿 2023 台灣',-620+k*1500+dx+123,88,ft,tin((255,255,255),.35))
    c.drawRect(skia.Rect.MakeLTRB(-560,-190,-400,190),macio(ESC,.45,60));c.drawRect(skia.Rect.MakeLTRB(400,-190,560,190),macio(ESC,.45,60));x=-700+900*t;c.save();c.rotate(18);c.drawRect(skia.Rect.MakeLTRB(x,-400,x+90,400),macio(BRA,.5,24));c.restore();c.restore();c.drawRoundRect(q,176,176,tin(ESC,1,8));c.restore();letreiro(c,'PARECIA CHINÊS...',W/2,960,180,BRA,t=t-1.0,rot=-2)
def x_expl(T,t,g,m,d):pass
def x_espiao(T,t,g,m,d):selo_(T.c,'ESPIÃO',1330,880,t-.10,rot=-6,tam=230);bate(T,t,.2,14)
def x_jornal(T,t,g,m,d):placa(T.c,'DISFARÇADO',560,960,130,t-.55,rot=-2,sem=5)
def x_guerra(T,t,g,m,d):
    motas(T.c,g,26,(210,200,190),a=.4,rmax=7);placa(T.c,'PRIMEIRA GUERRA',365,170,88,t-.25,rot=-2,sem=4);placa(T.c,'MENSAGEM NA PATA',1390,960,115,t-1.85,rot=2,sem=6)
def x_data15(T,t,g,m,d):folhinha(T.c,'2015',430,520,1.2,t-.05,sub='ANO',rot=-4)
def x_mesa(T,t,g,m,d):letreiro(T.c,'OUTRO POMBO SUSPEITO',W/2,975,150,t=t-.85,rot=-2)
def x_raiox(T,t,g,m,d):
    c=T.c;k=r(t,.0,.55);x=mix(-60,W+60,k);c.save()
    if k<1:c.drawRect(skia.Rect.MakeLTRB(x,0,W,H),tin((2,4,14),.92));c.drawRect(skia.Rect.MakeLTRB(x-8,0,x+8,H),macio((200,244,255),.95,8))
    c.restore();placa(c,'OSSINHOS',470,260,120,t-1.55,rot=-2,sem=4,alvo=m(.50,.45),cor=(120,214,255));placa(c,'MILHO',1560,640,130,t-2.15,rot=2,sem=5,alvo=m(.705,.415),cor=(255,206,60));letreiro(c,'E MAIS NADA',W/2,985,190,BRA,t=t-2.9,rot=-2)
def c_chefe(T,t,g,d):
    """234.60 -> 238.25 : o chefe da polícia declarou: não encontramos nada"""
    c=T.c;z=1+.05*r(t,0,d);c.save();c.translate(W/2,540);c.scale(z,z);c.translate(-W/2,-540);parede(c,escala=False);p=ator('k4chefe',d,[(0,dict(NEUTRO,te='punho',td='punho',crot=0,ox=0,se=4,sd=4,sae=-10,sad=-10)),(1.75,dict(NEUTRO,te='aberta',td='aberta',mex=-140,mey=0,mer=-40,mdx=140,mdy=0,mdr=40,se=-8,sd=-8,boca=.4,abe=1.1,abd=1.1)),(3.0,dict(NEUTRO,te='punho',td='punho',se=4,sd=4))],[],semente=74)(t);delegado(c,p,520,1085,1.04)
    q=skia.Path();q.addPoly([P2(130,820),P2(910,820),P2(860,H+200),P2(180,H+200)],True);c.drawPath(q,tin(ESC,1,18));c.drawPath(q,tin((120,72,44)));c.drawRoundRect(skia.Rect.MakeLTRB(96,786,944,850),14,14,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(106,796,934,840),10,10,tin((168,108,64)));e_=skia.Path();e_.addCircle(520,985,84);c.drawPath(e_,tin(ESC));c.drawCircle(520,985,72,tin(AMAR));texto(c,'POLÍCIA',520,1004,50,ESC,'Bangers')
    for x0,x1,y1 in((300,372,716),(520,520,732),(740,668,716)):
        for w_,co in((20,ESC),(9,(150,154,176))):c.drawLine(x0,796,x1,y1,tin(co,1,w_))
        c.save();c.translate(x1,y1);c.rotate(math.degrees(math.atan2(x1-x0,796-y1)));c.drawRoundRect(skia.Rect.MakeLTRB(-31,-74,31,12),30,30,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-23,-66,23,4),22,22,tin((74,76,100)));[c.drawLine(-20,-52+i*15,20,-52+i*15,tin((150,154,176),.8,4)) for i in range(4)];c.restore()
    t<1.8 and placa(c,'O CHEFE DA POLÍCIA',1380,470,100,t-.25,rot=2,sem=5)
    c.restore();citacao(c,['NÃO ENCONTRAMOS','NADA.'],1375,470,122,t-1.85,'chefe da polícia, 2015')
def c_mas(T,t,g,d):
    """238.25 -> 241.70 : mas ele continua sob custódia (a grade desce na cara do pombo)"""
    img4(T,'o_mesa15',t,.5,.5,1.7,1.9,d,cx1=.5,cy1=.46);k=entra(r(t,.55,.82));grades(T.c,k,7);bate(T,t,.82,20);citacao(T.c,['MAS ELE CONTINUA','SOB CUSTÓDIA.'],W/2,800,140,t-.12,'chefe da polícia, 2015',.035)
def x_volta(T,t,g,m,d):letreiro(T.c,'VOLTANDO PRO NOSSO',W/2,975,150,BRA,t=t-.05,rot=-2)
def x_hosp(T,t,g,m,d):placa(T.c,'HOSPITAL DE BICHOS',W/2,965,125,t-.75,rot=-2,sem=6)
def _mes(n,sub='MÊS'):
    def fx(T,t,g,m,d):folhinha(T.c,(str(n-1) if n>1 else '0',str(n)),1560,360,1.25,t-.02,sub='MÊS' if n==1 else 'MESES',vira=entra(r(t,.35,.75)),rot=5)
    return fx
def x_otimo(T,t,g,m,d):placa(T.c,'SAÚDE: ÓTIMA',560,950,130,t-.45,rot=-2,sem=5,cor=(110,220,120))
def x_fila(T,t,g,m,d):letreiro(T.c,'LIBERA A GAIOLA!',W/2,975,170,t=t-1.55,rot=-2)
def x_oito(T,t,g,m,d):
    n=2+int(6*r(t,.12,1.0));folhinha(T.c,(str(max(2,n-1)),str(n)),1500,430,1.45,9,sub='MESES',vira=entra((t*7)%1) if t<1.0 else 1,rot=5);letreiro(T.c,'8 MESES',W/2,985,200,t=t-1.05,rot=-2) if t>1.05 else None
def c_verdade(T,t,g,d):
    """257.85 -> 259.45 : aí veio a verdade"""
    c=T.c;escuro(T,1);c.drawPaint(tin((12,8,26)));z=1+.1*r(t,0,d);ab=r(t,.35,.9);c.save();c.translate(W/2,560);c.scale(z,z);q=skia.Path();q.addPoly([P2(-60,-760),P2(60,-760),P2(420,330),P2(-420,330)],True);c.drawPath(q,macio((255,240,170),.30*ab,26));c.drawOval(skia.Rect.MakeLTRB(-420,270,420,390),macio((255,240,170),.5*ab,20));bicho(c,'r_pombo',0,330,640,1-ab);c.restore();letreiro(c,'A VERDADE',W/2,1010,190,t=t-.62,rot=-2)
def mapa_tw(T,t,g,d):
    """260.95 -> 262.40 : era de Taiwan"""
    on=mapa(T,t,(90,20),(121,23.7),620,1650,{'Taiwan':1},ini=.0,dur=.9);x,y,z=on(121,23.7);c=T.c;t>.35 and (ponto(c,x,y,t-.35),placa(c,'TAIWAN',560,820,190,t-.40,rot=-3,sem=5,alvo=(x-18,y+14)))
def c_nchines(T,t,g,d):c_anel(T,t+1.2,g,d);selo_(T.c,'NÃO ERA',1300,320,t-.35,rot=-8,tam=190)
def c_atleta(T,t,g,d):
    """262.40 -> 265.60 : e ele não era espião. era atleta."""
    c=T.c;k=r(t,1.46,1.60);b=0
    if t<1.5:
        bicho(c,'r_pombo',W/2,960,720,.0);c.save();selo_(c,'ESPIÃO',W/2,560,t-.05,rot=-8,tam=190);c.restore()
        if t>.95:u=sai(r(t,.95,1.2));[c.drawLine(560,760,mix(560,1360,u),mix(760,340,u),tin(co,1,w)) for w,co in((44,ESC),(26,BRA))]
    else:
        u=t-1.5;raios(c,W/2,560,18,(255,226,90),.30,g*.4);s=elast(u,2.4,6);bicho(c,'r_atleta',W/2,960,760*s);letreiro(c,'ATLETA!',W/2+520,300,240,t=u-.08,rot=6);confete(c,u) 
        pisca_(T,u,.6,.12)
def x_corrida(T,t,g,m,d):placa(T.c,'POMBO DE CORRIDA',560,170,125,t-.15,rot=-2,sem=5)
_CM={}
def c_contramao(T,t,g,d):
    """266.96 -> 268.33 : o bando vai para um lado e ele vem vindo na contramão"""
    if not _CM:
        q=cv2.imread('/dev/shm/ep6/c/v_bando.png')[...,::-1];_CM['b']=np.ascontiguousarray(np.dstack([q,np.full(q.shape[:2],255,np.uint8)]));p=cv2.imread('/dev/shm/ep6/c/v_pombo.png',-1);al=p[...,3:]/255.;_CM['p']=skia.Image.fromarray(np.ascontiguousarray(np.dstack([p[...,2::-1]*al,p[...,3]]).astype(np.uint8)),skia.ColorType.kRGBA_8888_ColorType,skia.AlphaType.kPremul_AlphaType);_CM['s']=skia.Image.fromarray(_CM['b'],skia.ColorType.kRGBA_8888_ColorType)
    c=T.c;sm=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear);c.save();c.translate(-300+150*t,-120);c.drawImage(_CM['s'],0,0,sm);c.restore()
    x=mix(2150,1360,sai(r(t,0,.42)))-70*t;y=560+14*math.sin(g*5);e=.70+.03*t;c.save();c.translate(x,y);c.rotate(2.5*math.sin(g*3.1));c.scale(e,e);c.drawImage(_CM['p'],-608,-663,sm);c.restore()
    placa(c,'CONTRAMÃO',470,930,150,t-.42,rot=-3,sem=4)
def c_rota(T,t,g,d):
    """268.10 -> 272.10 : foi parar a 5 mil km de casa (a rota sai do trilho no mapa)"""
    k=suave(r(t,.5,2.3));on=mapa(T,t,(121,23),(97,20),1250,1250,{'Taiwan':1,'India':1},ini=.35,dur=2.2);c=T.c;P0,P1=(121.0,23.7),(72.85,18.95);pts=[]
    for i in range(61):
        u=i/60*k;lo=mix(P0[0],P1[0],u);la=mix(P0[1],P1[1],u)+5.5*math.sin(u*math.pi*3)*math.sin(u*math.pi);q=on(lo,la)
        if q[2]>0:pts.append(P2(q[0],q[1]))
    if len(pts)>1:
        p=skia.Path();p.addPoly(pts,False);c.drawPath(p,tin(ESC,1,22));pp=tin(AMAR,1,11);c.drawPath(p,pp);a=pts[-1];b=pts[-3] if len(pts)>3 else pts[0]
        dirx=a.x()-b.x();bicho(c,'r_pombo',a.x(),a.y()+20,170,0,rot=10*math.sin(t*12)) if k<1 else ponto(c,a.x(),a.y(),t)
    x,y,_=on(*P0);placa(c,'CASA',min(1700,x+60),y-190,90,t-.05,rot=3,sem=4,alvo=(x,y));letreiro(c,f'{int(5000*k):,} KM'.replace(',','.'),W/2,985,220,t=9 if t>.55 else -1,rot=-2) if t>.55 else None
def x_cara(T,t,g,m,d):pass
def x_acusa(T,t,g,m,d):
    s=math.exp(-t*3);treme5(T,int(6*s*math.sin(t*70)),0);t>1.25 and letreiro(T.c,'DERRUBAR UM GOVERNO?!',W/2,985,155,VERM,(150,10,30),t=t-1.30,rot=-2)
def x_jan(T,t,g,m,d):folhinha(T.c,'JAN',1560,330,1.1,t-.10,sub='2024',rot=5)
def x_livre(T,t,g,m,d):selo_(T.c,'LIVRE',1450,880,t-1.0,cor=(30,150,84),rot=-7,tam=210)
def x_desculpa(T,t,g,m,d):letreiro(T.c,'SEM PEDIDO DE DESCULPA',W/2,975,140,BRA,t=t-.10,rot=-2)
_L=[(200.0,titulo_(4,'O ESPIÃO',280,'roxo')),(201.10,mapa_('mapa4',(20,10),(76,17),520,1500,{'India':1},(72.85,18.95),'MUMBAI',sub='Índia, maio de 2023',lx=470,ly=850,tam=190)),(204.90,des('porto','o_patas',(.5,.55,1.05,1.12),x_porto,b=.95)),(207.40,des('patas','o_patas',(.5,.62,1.25,1.6,.5,.66),x_patas)),(209.65,pal('anel',c_anel,None)),(212.95,des('expl','o_jornal',(.5,.5,1.25,1.08,.5,.5),x_expl)),(216.30,des('espiao4','h_pombo',(.42,.5,1.15,1.45,.40,.46),x_espiao)),(218.25,des('jornal4','o_jornal',(.62,.5,1.35,1.5,.66,.48),x_jornal)),(220.10,des('guerra4','o_guerra',(.5,.5,1.05,1.24,.5,.42),x_guerra)),(223.55,mapa_('indo4',(100,10),(75,30),900,1700,{'India':1,'Pakistan':1},(74.9,31.9),'2015',sub='fronteira com o Paquistão',lx=560,ly=860,tam=190)),(228.40,des('mesa15','o_mesa15',(.5,.5,1.05,1.24,.5,.48),x_mesa)),(230.75,des('raiox4','o_raiox',(.51,.5,1.0,1.03,.51,.48),x_raiox)),(234.65,pal('chefe',c_chefe,None)),(238.25,pal('mas4',c_mas,None)),
(241.70,des('volta4','o_cadeia',(.5,.5,1.05,1.12),x_volta)),(242.95,vid('hosp4','pombomao',.0,(1.03,1.16,.30,.5),x_hosp)),(244.20,des('hospb','o_hospital',(.5,.5,1.25,1.4,.55,.45),quieto_)),(246.05,des('mes1','o_cadeia',(.45,.5,1.15,1.25,.42,.5),_mes(1))),(247.55,des('mes2','o_cadeia',(.42,.5,1.35,1.5,.42,.5),_mes(2))),(249.15,des('otimo','o_hospital',(.5,.5,1.05,1.2,.45,.5),x_otimo)),(251.10,des('fila4','o_filahosp',(.5,.5,1.04,1.18,.55,.5),x_fila)),(254.95,des('oito','o_cadeia',(.42,.5,1.5,1.7,.42,.48),x_oito)),(257.85,pal('verdade',c_verdade,None)),(259.45,pal('nchines',c_nchines,None)),(260.95,_f('taiwan',mapa_tw)),(262.40,pal('atleta',c_atleta,'azul')),(265.60,des('corrida4','o_corrida',(.5,.45,1.05,1.12,.45,.45),x_corrida)),(266.95,_f('perdeu',c_contramao)),(268.35,_f('rota',com_lento(c_rota))),(272.10,des('cara4','o_navio',(.5,.5,1.05,1.3,.48,.5),x_cara)),(273.55,des('acusado4','o_acusado',(.5,.5,1.06,1.3,.5,.52),x_acusa)),(278.70,vid('jan4','pombosolto',.0,(1.03,1.14,.5,.5),x_jan)),(281.10,des('livre4','o_ceu',(.5,.5,1.05,1.2,.5,.45),x_livre)),(283.40,vid('desculpa','pombosolto',4.2,(1.03,1.12,.5,.5),x_desculpa)),
(285.05,ficha_fim('ficha4','4',[('CRIME','ERRAR O CAMINHO',.40),('PENA','8 MESES DE GAIOLA',1.5)],retrato_de('r_pombo',440,10),3.0,2.4)),(289.97,None)]
CENAS=fecha(_L)
