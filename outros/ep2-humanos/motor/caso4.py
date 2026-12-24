"""Caso 4: a dor (217,62 a 306,51)."""
from extra import *
from extra import _k,_eco,_rosto,_tela_busca,_u_,_v_,_celulas
from caso5 import cabeca_par
FOCO=(.505,.49,.22)# centro e raio da lâmpada na ilustração `foco`
def c4_titulo(T,t,g):# 217.62 -> 218.80 a cabeça do parafuso virou a lâmpada da sala
    e=sai(t/.9);z=mix(2.4,1.04,e);m=camera(T,'foco',mix(FOCO[0],.5,e),mix(FOCO[1],.5,e),z,dx=10*math.sin(t),dz=.06);c=T.c;x,y=m(FOCO[0],FOCO[1])
    if t<.35:cabeca_par(c,x,y,mix(1250,FOCO[2]*z*W,sai(t/.33)),160+t*300,1-r(t,.12,.35))
    titulo(T,t-.18,4,'A DOR',CIANO,tam=290) if t>.18 else None
    vinheta(T.a,.5);abala(T.a,soco(t,.2,.07),*treme(t,.2,14))
som(217.68,'lampada',-2);som(217.82,'impacto',-1)
def c4_escocia(T,t,g):# 218.80 -> 219.90
    V['45085'](T,8+t*4,z=1.12+.05*t,cx=.55,cy=.55,nit=.25,cor=.25);c=T.c;vinheta(T.a,.5);letreiro(c,'ESCÓCIA',W/2,H-110,260,t=t-.05,rot=-3);corte(T,t)
som(218.88,'estampa',-4)
def c4_quarto(T,t,g):# 219.90 -> 223.55
    e=suave(t/3.6);m=camera(T,'cirurgia',mix(.54,.44,e),.5,1.06+.10*e,dx=34*math.sin(t*.6-.5),dz=.08*e);c=T.c
    if t>.5:placa(c,'66 ANOS',360,170,110,t-.55,sem=5,rot=-4)
    if t>1.4:placa(c,'VAI OPERAR A MÃO',W/2,H-85,104,t-1.5,cor=(240,232,250),sem=7,rot=-2)
    vinheta(T.a,.5);corte(T,t)
som(220.5,'placa',-6);som(221.45,'placa',-7)
for i in range(4):som(220.1+i*1.0,'bip',-6)
def c4_recusa(T,t,g):# 223.55 -> 226.0 "olha, não vou precisar de remédio para dor"
    m=camera(T,'cirurgia',ELA[0]+.13,ELA[1]+.04,1.75+.05*t,dx=16*math.sin(t),dz=.05*t);c=T.c;b=m(*ELA);X,Y=1330,300;balao(c,X,Y,980,330,(b[0]+150,b[1]+40),t-.12)
    if t>.22:letreiro(c,'NÃO VOU PRECISAR',X,Y-20,122,ESC,rot=0,t=t-.24,passo=.012,fundo=None,borda=BRA);letreiro(c,'DE REMÉDIO PARA DOR',X,Y+100,104,VERM,(170,10,40),rot=0,t=t-.95,passo=.012,fundo=None,borda=BRA)
    vinheta(T.a,.4);corte(T,t)
ELA=(.335,.435)
som(223.65,'pop',-3)
def c4_nao(T,t,g):# 226.0 -> 227.62 "ele não acreditou"
    k=entra(t/1.6);m=camera(T,'anestesista',.5,.42,1.05+.35*k,dx=12*math.sin(t),dz=.04*k);c=T.c
    if t>.6:letreiro(c,'NÃO ACREDITOU',W/2,H-90,200,t=t-.65,rot=-3,passo=.018)
    vinheta(T.a,.6+.25*k);corte(T,t)
som(226.05,'susto',-5);som(226.68,'estampa',-4)
def _regua(c,t,v,x0=300,x1=1620,y=560):
    """régua de 0 a 10 que vai do verde ao vermelho; v: valor do ponteiro"""
    k=sai(r(t,.0,.4));q=skia.Rect.MakeLTRB(x0-60,y-70,mix(x0,x1+60,k),y+70);c.drawRoundRect(q.makeOffset(10,16),36,36,tin(ESC,.7));c.drawRoundRect(q.makeOutset(12,12),44,44,tin(ESC));c.drawRoundRect(q,34,34,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(x0,0),P2(x1,0)],[skia.Color(50,200,100),skia.Color(255,214,30),skia.Color(255,120,20),skia.Color(220,20,40)])))
    for i in range(11):
        x=x0+(x1-x0)*i/10
        if x<q.right()-30:c.drawLine(x,y-70,x,y-36,tin(ESC,1,9));letreiro(c,str(i),x,y+50,78,BRA,rot=0,fundo=None,t=9)
    x=x0+(x1-x0)*v/10;p=skia.Path();p.moveTo(x,y-84);p.lineTo(x-58,y-200);p.lineTo(x+58,y-200);p.close();c.drawPath(p,tin(ESC,1,26));c.drawPath(p,tin(BRA));c.drawCircle(x,y-168,17,tin(VERM));return x
KR=[(0,dict(NEUTRO,vira=.2,ox=.5,oy=-.7)),(1.3,_k(te='segura',mex=72,mey=10,mer=12,cote=-.4,ox=.6,oy=-.8,crot=8)),(4.75,_k(te='aberta',td='aberta',mex=-130,mey=-60,mer=-30,mdx=130,mdy=-60,mdr=30,cote=.4,cotd=-.4,boca=.7,abe=1.35,abd=1.35,se=-18,sd=-18,crot=-4,ox=-.8,oy=-.8))]
def c4_regua(T,t,g):# 227.62 -> 233.72
    palco(T,g,'azul');c=T.c;tz=232.70-227.62;busca=5+3.6*math.sin(t*2.1)*math.cos(t*.9);u=t-tz+.35;v=busca if u<0 else mix(busca,0,volta(min(1,u/.35),1.2));v=max(-.0,v)
    desenha(c,ator('4regua',7,KR,[(4.75,'y',-700)],semente=31)(t),mix(W/2,620,suave(r(t,tz-.3,tz))),1050,.72)
    if t>1.3:_regua(c,t-1.3,v if t>2.6 else 5,y=300)
    if t<2.5:letreiro(c,'A PERGUNTA DE SEMPRE' if t<2.45 else '',W/2,190,150,BRA,t=t-.3,passo=.014,some=r(t,1.15,1.3))
    elif t<tz:letreiro(c,'QUANTO DÓI?',1480,850,150,t=t-3.6,rot=-4) if t>3.6 else None
    else:letreiro(c,'ZERO',W/2+330,830,380,(90,240,140),(20,150,80),t=t-tz,rot=-4);raios(c,300,300,16,(90,240,140),.25*math.exp(-(t-tz)),t,900,120)
    vinheta(T.a,.4);abala(T.a,soco(t,tz,.07),*treme(t,tz,12));corte(T,t)
som(228.95,'desliza',-4);som(231.3,'placa',-6);som(232.72,'impacto',-1);som(232.75,'pop',-3)
for i in range(5):som(230.4+i*.45,'clique',-7)
def _caixinha(c,x,y,e,t):
    k=elast(t,2.4,6);c.save();c.translate(x,y);c.rotate(-8+math.sin(t*3)*2);c.scale(e*k,e*k);q=skia.Rect.MakeLTRB(-330,-170,330,170);p=skia.Path();p.moveTo(330,-170);p.lineTo(410,-222);p.lineTo(410,118);p.lineTo(330,170);p.close();c.drawPath(p,tin((190,196,214)));c.drawPath(p,tin(ESC,1,13));p=skia.Path();p.moveTo(-330,-170);p.lineTo(-250,-222);p.lineTo(410,-222);p.lineTo(330,-170);p.close();c.drawPath(p,tin((226,230,242)));c.drawPath(p,tin(ESC,1,13));c.drawRect(q,tin(BRA));c.drawRect(skia.Rect.MakeLTRB(-330,60,330,170),tin((30,140,220)));c.drawRect(q,tin(ESC,1,13));letreiro(c,'PARACETAMOL',0,-20,112,(30,110,200),(16,60,150),rot=0,fundo=None,borda=BRA,t=9);texto(c,'só isso',0,136,64,BRA)
    c.restore()
def c4_remedio(T,t,g):# 233.72 -> 236.42
    palco(T,g,'azul');c=T.c;_caixinha(c,W/2+240,470,1.25,t-.75)
    if t>1.35:
        for i in(0,1):
            u=t-1.4-i*.14
            if u>0:
                y=min(905,470+1900*u*u);b=abs(math.sin(u*9))*70*math.exp(-u*4) if y>=905 else 0;c.save();c.translate(1000+i*330,y-b);c.rotate(u*200 if y<905 else 12+i*20);c.drawRoundRect(skia.Rect.MakeLTRB(-78,-36,78,36),36,36,tin(ESC,1,18));c.drawRoundRect(skia.Rect.MakeLTRB(-78,-36,78,36),36,36,tin(BRA));c.drawLine(0,-34,0,34,tin(ESC,.5,6));c.restore()
    desenha(c,ator('4rem',4,[(0,dict(PENSA,luz=.2,lampy=0,vira=.4,ox=.8,oy=-.2)),(1.5,_k(oy=.3,se=-8,sad=8))],semente=32)(t),400,1010,.94)
    if t<.75:letreiro(c,'E DE REMÉDIO?',W/2+240,470,170,BRA,t=t-.05,some=r(t,.6,.75))
    vinheta(T.a,.4);corte(T,t)
som(234.5,'pop',-2);som(235.45,'pop2',-3);som(235.6,'pop2',-5)
def c4_aperta(T,t,g):# 236.42 -> 239.35 o médico aperta o osso em volta do olho
    ta=237.54-236.42;k=suave(r(t,ta,ta+.4));m=camera(T,'aperta',DED[0]*.4+.5*.6,DED[1]*.4+.5*.6,1.04+.08*t/3+.16*k,dx=18*math.sin(t*.8),dz=.06*t);c=T.c
    if t<ta:placa(c,'O MÉDICO, DESCONFIADO...',W/2,H-85,92,t-.1,sem=6,rot=-2)
    else:
        x,y=m(*DED);u=t-ta
        for i in range(3):f=(u*1.3+i/3)%1;c.drawCircle(x,y,50+230*f,tin(VERM,.8*(1-f),12))
        placa(c,'APERTOU O OSSO DO OLHO',W/2,H-85,104,u-.3,sem=5,rot=-2)
    vinheta(T.a,.5);abala(T.a,1,*(treme(t,ta,10,.4)));corte(T,t)
DED=(.577,.277)
som(236.6,'placa',-6);som(237.6,'espreme',-2);som(238.0,'placa',-7)
KP=[(0,dict(NEUTRO,vira=.5,ox=.9,oy=-.1,crot=2)),(.95,dict(te='aberta',td='aberta',mex=-150,mey=-150,mer=-30,mdx=150,mdy=-150,mdr=30,cote=.4,cotd=-.4,boca=1.1,abe=1.4,abd=1.4,se=-24,sd=-24,luz=1,lampy=-120,ox=0,oy=0,pex=-120,pdx=120))]
def c4_pula(T,t,g):# 239.35 -> 241.40 "um teste que faz qualquer um pular"
    palco(T,g,'verm');c=T.c;tj=.95;u=t-tj;P=ator('4pula',3,KP,semente=33,pisca=False)(t);y=0
    if u>0:y=-900*u+1050*u*u
    P.y=min(0,y);P.verm=.35*r(u,0,.15);desenha(c,P,W/2,1010,.92)
    # o dedo que aperta
    if t<1.35:
        x=mix(1900,W/2+235,suave(r(t,.15,.9)))+(260*sai((u-.05)/.3) if u>.05 else 0);from mascote import MAOS as M_;h,li=M_['aponta'];c.save();c.translate(x,470);c.rotate(-90);c.scale(2.0,2.0);volume(c,h,claro=(150,200,255),sombra=(50,90,170),dx=-5,dy=-7,blur=7);[c.drawPath(q,tin(ESC,1,5)) for q in li];c.restore()
    if u>0:estouro(c,W/2+250,420,120*elast(u,3,8)*(1-r(u,.3,.45)),AMAR,12,3,20) if u<.45 else None;letreiro(c,'AAAI!',400,430,270,t=u,rot=-8,treme=6)
    vinheta(T.a,.4);abala(T.a,soco(t,tj,.07),*treme(t,tj,20));corte(T,t)
som(240.3,'boing',2)
def c4_sentiu(T,t,g):# 241.40 -> 244.10 "ela sentiu... um aperto."
    m=camera(T,'aperta',.5,.45,1.30-.05*t,dx=10*math.sin(t*.7),dz=.04);c=T.c
    if t>1.6:letreiro(c,'UM APERTO.',W/2,H-85,170,BRA,t=t-1.6,rot=-2)
    vinheta(T.a,.7);corte(T,t)
som(243.1,'pop2',-8)
def _silhueta(c,x,y,e,cor,borda=ESC,cabelo=True):
    """busto sem rosto; cabelo=True: mulher de cabelo curto, com o cabelo num tom diferente do rosto"""
    c.save();c.translate(x,y);c.scale(e,e);om=skia.Path();om.moveTo(-230,190);om.cubicTo(-230,40,-130,10,-44,-6);om.lineTo(-44,-80);om.lineTo(44,-80);om.lineTo(44,-6);om.cubicTo(130,10,230,40,230,190);om.close()
    if not cabelo:
        u=une(oval(0,-168,98,122),om);c.drawPath(u,tin(borda,1,22));c.drawPath(u,tin(cor));c.restore();return
    cl=sum(cor[:3])>380;hc=tuple(int(v*.62) for v in cor[:3]) if cl else tuple(int(v+(255-v)*.45) for v in cor[:3]);tr=skia.Path();tr.moveTo(-104,-62);tr.cubicTo(-160,-300,160,-300,104,-62);tr.cubicTo(84,-40,58,-46,50,-66);tr.lineTo(-50,-66);tr.cubicTo(-58,-46,-84,-40,-104,-62);tr.close();u=une(tr,om)
    c.drawPath(u,tin(borda,1,22));c.drawPath(tr,tin(hc));c.drawPath(om,tin(cor));c.drawPath(oval(0,-132,74,94),tin(borda,1,9));c.drawPath(oval(0,-132,74,94),tin(cor));fr=skia.Path();fr.moveTo(-88,-112);fr.cubicTo(-104,-262,96,-266,88,-112);fr.cubicTo(70,-176,34,-196,8,-200);fr.cubicTo(-30,-168,-72,-160,-88,-112);fr.close();c.drawPath(fr,tin(hc));p=skia.Path();p.moveTo(-86,-116);p.cubicTo(-70,-160,-30,-168,8,-200);p.cubicTo(34,-196,70,-176,86,-116);c.drawPath(p,tin(borda,1,8));c.restore()
def _chama(c,x,y,L,u):
    """jato de fogo que sai da boca: três línguas, uma dentro da outra, com a borda ondulando para a frente"""
    k=sai(r(u,0,.28))*(1-r(u,1.45,1.75));L*=k
    if L<20:return
    for q,(co,l,a) in enumerate(((ESC,1.03,1.12),((235,60,20),1,1.),((255,150,20),.80,.68),((255,232,90),.56,.40))):
        up=[];lo=[]
        for i in range(25):
            f=i/24;w=(30+175*f**.8)*a*(1-f**5)*k;on=(.20+.55*f)*w*math.sin(f*11-u*19+max(q,1)*.6);on2=(.20+.55*f)*w*math.sin(f*10-u*17+2+max(q,1)*.5);px=x+L*l*f;up.append((px,y-w-on-20*f));lo.append((px,y+w+on2-20*f))
        p=skia.Path();p.moveTo(x-6,y);[p.lineTo(*z) for z in up];p.quadTo(x+L*l*1.10,y-20,*lo[-1]);[p.lineTo(*z) for z in lo[::-1]];p.close();c.drawPath(p,skia.Paint(AntiAlias=True,Color=skia.Color(*co),PathEffect=skia.CornerPathEffect.Make(40)));
        if q==0:c.drawPath(p,skia.Paint(AntiAlias=True,Color=skia.Color(*co),Style=skia.Paint.kStroke_Style,StrokeWidth=14,StrokeJoin=skia.Paint.kRound_Join))
def c4_jo(T,t,g):# 244.10 -> 246.35 ficha com o nome, em silhueta
    palco(T,g,'azul');c=T.c;k=elast(t,2.4,7);c.save();c.translate(560,520);c.rotate(-5+math.sin(t*2));c.scale(k,k);c.drawRoundRect(skia.Rect.MakeLTRB(-268,-322,292,352),24,24,tin(ESC,.6));c.drawRoundRect(skia.Rect.MakeLTRB(-290,-340,270,330),24,24,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-278,-328,258,318),18,18,tin((250,247,238)));q=skia.Rect.MakeLTRB(-248,-298,228,206);c.save();c.clipRect(q);c.drawRect(q,tin((40,190,210)));reticula(c,-248,-298,476,504,BRA,.3,24);_silhueta(c,-10,40,1.0,(44,24,84));c.restore();c.drawRect(q,tin(ESC,1,8));texto(c,'caso clínico, 2019',-10,276,44,ESC);c.restore()
    letreiro(c,'JO CAMERON',1370,570,196,t=t-1.05,rot=-3);vinheta(T.a,.4);corte(T,t)
som(244.15,'papel',-3);som(245.25,'estampa',-3)
def c4_decadas(T,t,g):# 246.35 -> 249.50 mais de seis décadas sem saber
    c=T.c;grad(c,(30,60,130),(8,10,40),True);k=suave(r(t,.1,2.0));n=int(65*k);cx=W/2
    # roda dos anos
    for i in range(66):
        a=math.radians(-90+(i-65*k)*11);x,y=cx+math.cos(a)*760,1180+math.sin(a)*760
        if y<H+60:on=i<=65*k+.5;c.save();c.translate(x,y);c.rotate(math.degrees(a)+90);c.drawLine(0,-30 if i%5 else -56,0,0,tin(AMAR if on else BRA,1 if on else .35,9));(texto(c,str(i),0,58,46,BRA,'Bangers') if i%5==0 else None);c.restore()
    p=skia.Path();p.moveTo(cx,372+40);p.lineTo(cx-30,330);p.lineTo(cx+30,330);p.close();c.drawPath(p,tin(VERM));c.drawPath(p,tin(ESC,1,7));letreiro(c,str(max(n,1))+(' ANO' if n<2 else ' ANOS'),cx,280,230,t=9,rot=-2);_silhueta(c,cx,840,1.15,AMAR if t>2.1 else (190,205,240))
    if t>1.75:letreiro(c,'SEM SABER',cx,H-60,190,BRA,t=t-1.85,rot=-2)
    vinheta(T.a,.5);corte(T,t)
for i in range(12):som(246.5+i*.155,'clique',-6)
som(248.25,'estampa',-4)
def c4_pimentas(T,t,g):# 249.50 -> 250.95 pimentas de verdade
    V['27529'](T,.3+t*1.6,z=1.2+.06*t,cx=.5,cy=.5,nit=.15,cor=.2);c=T.c;vinheta(T.a,.4);letreiro(c,'BEM ARDIDAS',W/2,H-90,200,VERM,(170,10,40),t=t-.75,rot=-3,fundo=ESC,borda=BRA);corte(T,t)
som(249.55,'pop',-5);som(250.4,'estampa',-6)
KM=[(0,dict(NEUTRO,vira=.2,td='segura',mdx=70,mdy=-6,mdr=-14,cotd=.4,boca=1,ox=.6,oy=.4)),(.35,_k(mdx=40,mdy=-30)),(.55,_k(td='punho',mdx=60,mdy=130,mdr=172,boca=0,boch=.7,ox=0,oy=0)),(.95,_k(verm=.95,boch=1.1,abe=1.4,abd=1.4,se=-22,sd=-22,te='aberta',td='aberta',mex=-140,mey=-80,mer=-25,mdx=140,mdy=-80,mdr=25,cote=.4,cotd=-.4,lampy=-90,luz=1)),(1.15,_k(boca=1.2,boch=0))]
def c4_ardido(T,t,g):# 250.95 -> 253.70 ele come e pega fogo; para ela, um calorzinho
    c=T.c;palco(T,g,'verm');c.save();c.clipRect(skia.Rect.MakeLTRB(W/2,0,W,H));grad(c,(40,150,170),(10,50,90),True);reticula(c,W/2,0,W/2,500,BRA,.12,28,-1);c.restore()
    P=ator('4pim',4,KM,semente=34,pisca=False)(t);u=t-1.0;o=desenha(c,P,480,1010,.92)
    if t<.6:cola(T,rec('pimenta'),o['mao1'][0]-34,o['mao1'][1]-50,.20,-20)
    if u>0:
        lx,ly=o['lamp'];fumaca(c,lx-70,ly+190,lx-190,ly-260,u,1.,1.7);fumaca(c,lx+80,ly+190,lx+210,ly-240,u+.4,1.,1.6);bx,by=o['boca']
        c.save();c.clipRect(skia.Rect.MakeLTRB(0,0,W/2,H));_chama(c,bx+4,by+4,430,u-.12);c.restore()
    _silhueta(c,1440,800,1.75,(226,240,250));
    for i in range(3):# calorzinho: ondinhas
        f=(t*.5+i/3)%1;p=skia.Path();x=1300+i*140;y=370-90*f;p.moveTo(x,y);p.cubicTo(x+34,y-30,x-34,y-60,x,y-90);c.drawPath(p,tin((255,170,60),1-abs(2*f-1),15))
    c.drawLine(W/2,0,W/2,H,tin(ESC,1,22));c.drawLine(W/2,0,W/2,H,tin(AMAR,1,8));placa(c,'QUALQUER UM',480,100,84,t-.1,sem=5,rot=-3);placa(c,'JO',1440,100,96,t-.2,cor=(240,232,250),sem=6,rot=2)
    if t>.75:placa(c,'“UM CALORZINHO AGRADÁVEL”',1440,H-70,58,t-.8,cor=(120,250,200),sem=4,rot=-1)
    vinheta(T.a,.35);abala(T.a,1,*treme(t,1.0,16,.5));corte(T,t)
som(251.3,'mordida',-1);som(251.95,'fogo',0)
def c4_vapor(T,t,g):# 253.70 -> 255.55 panela de verdade
    V['267'](T,3+t*1.2,z=1.12+.05*t,cx=.3,cy=.55,nit=.1);c=T.c;vinheta(T.a,.5);letreiro(c,'QUEIMADURA?',W/2,250,210,t=t-.08,rot=-3);corte(T,t)
som(253.8,'estampa',-4)
def c4_pele(T,t,g):# 255.55 -> 260.30 só percebia pelo cheiro... (tudo some em "da própria pele")
    e=suave(t/2.3);ts=257.88-255.55;m=camera(T,'fogao',mix(.60,.57,e),mix(.50,.42,e),1.08+.10*e+.10*suave(r(t,ts,4.7)),dx=26*math.sin(t*.7),dz=.10*e);c=T.c;fumaca(c,*m(.668,.852),*m(.545,.20),t+1,.95,1.6)
    if .7<t<ts:placa(c,'PELO CHEIRO',1440,170,104,t-.75,sem=5,rot=3)
    k=suave(r(t,ts-.05,ts+.45));a=T.a[...,:3];a[:]=cv2.convertScaleAbs(a,alpha=1-.86*k)
    if k>.5:texto(c,'da própria pele.',W/2,H/2+30,104,BRA,a=r(t,ts+.05,ts+.3)*(1-r(t,4.45,4.7)))
    vinheta(T.a,.55);corte(T,t)
som(256.3,'placa',-7)
def c4_sucata(T,t,g):# 260.30 -> 264.70 DNA tratado como sucata
    e=suave(t/4.2);m=camera(T,'sucata',mix(.5,DNA_[0],e*.7),mix(.60,DNA_[1],e*.7),1.05+.35*e,dx=36*math.sin(t*.6-.6),dz=.12*e);c=T.c;x,y=m(*DNA_);p=.5+.5*math.sin(t*4);c.drawCircle(x,y,420,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(x,y),420,[skia.Color(255,226,90,int(60+70*p)),skia.Color(255,206,20,0)])))
    if t<1.7:placa(c,'A PISTA',420,220,120,t-.5,sem=4,rot=-4)
    if t>2.9:letreiro(c,'“SUCATA”',W/2,H-90,220,BRA,t=t-3.15,rot=-4)
    vinheta(T.a,.55);escurece(T,1-t/.35)
DNA_=(.503,.30)
som(260.9,'placa',-6);som(263.5,'metalzinho',-1)
def c4_falta(T,t,g):# 264.70 -> 266.45 faltava um pedacinho
    c=T.c;grad(c,(50,18,120),(12,6,34),True);reticula(c,0,0,700,H,(130,80,240),.18,30);c.save();c.translate(W/2,H/2);c.rotate(90);c.scale(1.6,1.6);dna(c,0,0,1500,130,1.0+t*.5);c.restore();u=t-.45
    if u>0:# pedaço que cai fora
        k=sai(u/.3);c.save();q=skia.Path();q.addRect(skia.Rect.MakeLTRB(W/2-150,H/2-330,W/2+150,H/2+330));c.drawRect(skia.Rect.MakeLTRB(W/2-150,H/2-300,W/2+150,H/2+300),skia.Paint(AntiAlias=True,Color4f=c4((30,12,76),k)));pb=tin(AMAR,k,9);pb.setPathEffect(skia.DashPathEffect.Make([28,20],-t*60));c.drawRoundRect(skia.Rect.MakeLTRB(W/2-150,H/2-300,W/2+150,H/2+300),24,24,pb);c.restore();letreiro(c,'FALTA',W/2,H/2+40,120,VERM,(170,10,40),t=u-.1,rot=-6,fundo=ESC,borda=BRA)
    vinheta(T.a,.5);corte(T,t)
som(265.2,'solta',-6)
def _mol(c,x,y,e,rot,a=1.):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);pts=[(-60,0),(-20,-34),(26,-12),(66,-40)];c.drawPath(seg(*pts),tin(ESC,a,22));c.drawPath(seg(*pts),tin(BRA,a,10))
    for (px,py),co,s in zip(pts,((90,240,190),(255,206,20),(90,240,190),(255,130,170)),(26,20,24,20)):c.drawCircle(px,py,s+6,tin(ESC,a));c.drawCircle(px,py,s,tin(co,a));c.drawCircle(px-s*.3,py-s*.35,s*.28,tin(BRA,.9*a))
    c.restore()
def c4_calmante(T,t,g):# 266.45 -> 270.72 sobra a substância calmante
    V['143567'](T,(t*.9)%5.4,z=1.1+.04*t,nit=.2,cor=.2);a=T.a[...,:3];a[:]=cv2.convertScaleAbs(a,alpha=.72);c=T.c;k=r(t,.5,3.6);rg=np.random.default_rng(5)
    for i in range(46):
        x,y,f,s=rg.uniform(60,W-60),rg.uniform(120,H-120),rg.uniform(0,1),rg.uniform(.7,1.35)
        if f<k:_mol(c,x+math.sin(t*.9+i)*26,y+math.cos(t*.7+i*2)*20,s*elast((k-f)*3.1,2.6,6),i*47+t*14)
    if .5<t<2.0:letreiro(c,'SOBRA',W/2,H/2+70,260,t=t-.62,rot=-4,some=r(t,1.8,2.0))
    if t>2.0:placa(c,'CALMANTE NATURAL DO CORPO',W/2,H-100,110,t-2.15,cor=(120,250,200),sem=6,rot=-2)
    vinheta(T.a,.5);corte(T,t)
som(267.1,'bolhas',-5);som(268.65,'placa',-6)
def c4_montanha(T,t,g):# 270.72 -> 275.35 quase sem ansiedade, quase sem medo
    e=t/4.6;j=7;m=camera(T,'montanha',.5-.05*suave(e),.5+.02*math.sin(t*3),1.10+.14*suave(e),dx=26*math.sin(t*2.2),dy=16*math.sin(t*5),dz=.05*e,rot=1.6*math.sin(t*2.1));c=T.c
    if t<1.75:letreiro(c,'PACOTE COMPLETO',W/2,190,180,t=t-.7,some=r(t,1.6,1.75))
    if t>2.3:placa(c,'QUASE SEM ANSIEDADE',560,H-228,84,t-2.35,cor=(120,250,200),sem=5,rot=-4)
    if t>3.6:placa(c,'QUASE SEM MEDO',560,H-75,104,t-3.75,cor=(120,250,200),sem=7,rot=-3)
    vinheta(T.a,.45);abala(T.a,1.02,math.sin(t*47)*j,math.cos(t*39)*j);corte(T,t,90,120)
som(270.8,'trilho',0);som(271.62,'estampa',-6);som(273.1,'placa',-5);som(274.5,'placa',-5)
def c4_ferida(T,t,g):# 275.35 -> 277.75 feridas que parecem fechar mais rápido
    palco(T,g,'azul');c=T.c;u=suave(r(t,.9,1.7));k=elast(t-.02,2.2,6);X,Y,R_=880,440,370;L=470;c.save();c.translate(X,Y);c.scale(max(.01,k),max(.01,k));cb=seg((R_*.72,R_*.72),(R_*1.42,R_*1.42));c.drawPath(cb,tin(ESC,1,104));c.drawPath(cb,tin(AMAR,1,74));c.drawPath(cb,tin((214,150,10),1,20));c.drawCircle(0,0,R_+34,tin(ESC));c.drawCircle(0,0,R_+22,tin((206,212,232)));c.drawCircle(0,0,R_+4,tin(ESC))
    ci=skia.Path();ci.addCircle(0,0,R_-8);c.save();c.clipPath(ci,doAntiAlias=True);c.drawPaint(tin((240,190,150)));rg=np.random.default_rng(4)
    for i in range(150):px,py=rg.uniform(-R_,R_,2);c.drawCircle(px,py,rg.uniform(2,5),tin((206,142,104),.55))
    for i in range(26):px,py=rg.uniform(-R_,R_,2);h=rg.uniform(26,54);q=skia.Path();q.moveTo(px,py);q.quadTo(px+h*.3,py-h*.6,px+h,py-h*.7);c.drawPath(q,tin((120,78,50),.7,4))
    c.rotate(-14+3*math.sin(t*2));an=1-u;in_=skia.Path();in_.moveTo(-L*.76,0);in_.quadTo(0,-230*an-50,L*.76,0);in_.quadTo(0,230*an+50,-L*.76,0);c.drawPath(in_,tin((236,120,104),.75*an+.2));p=skia.Path();p.moveTo(-L*.66,0);p.quadTo(0,-150*an-3,L*.66,0);p.quadTo(0,150*an+3,-L*.66,0);p.close();c.drawPath(p,tin((176,30,52)));c.drawPath(p,tin(ESC,1,10))
    for i in range(7):x=-L*.48+i*L*.16;kk=elast(t-.45-i*.06,3,8);h=30+92*an*(1-(x/(L*.66))**2);c.drawLine(x-6,-h*kk,x+6,h*kk,tin(ESC,1,22));c.drawLine(x-6,-h*kk,x+6,h*kk,tin(BRA,1,10))
    c.restore();c.drawArc(skia.Rect.MakeLTRB(-R_*.86,-R_*.86,R_*.86,R_*.86),200,58,False,tin(BRA,.75,20));c.restore();relogio(c,(t*22)%60,1560,270,140,9)
    placa(c,'PARECEM FECHAR MAIS RÁPIDO',W/2,H-90,106,t-.75,cor=(120,250,200),sem=5,rot=-2);vinheta(T.a,.4);corte(T,t)
som(276.2,'ziper',-2)
KG=[(0,dict(NEUTRO,te='aberta',td='aberta',mex=-90,mey=20,mer=-20,mdx=90,mdy=20,mdr=20,cote=.4,cotd=-.4,luz=1,lampy=-60,ox=.7,oy=.2,vira=.4,abe=1.2,abd=1.2)),(1.0,_k(luz=.1,lampy=0,se=8,sd=8,sae=12,sad=12,abe=.8,abd=.8,oy=.5))]
def c4_presente(T,t,g):# 277.75 -> 279.45
    palco(T,g,'roxo');c=T.c;k=elast(t-.05,2.4,6);x,y=1230,930;c.save();c.translate(x,y);c.scale(k*.86,k*.86);ab=elast(t-.75,2.4,5) if t>.75 else 0
    if ab>0:raios(c,0,-340,14,AMAR,.5*min(1,ab),t,620,10)
    def pol(co,*z,b=11):p=skia.Path();p.moveTo(*z[0]);[p.lineTo(*q) for q in z[1:]];p.close();c.drawPath(p,tin(ESC,1,b*2));c.drawPath(p,tin(co))
    pol((40,170,190),(-260,-330),(200,-330),(200,0),(-260,0));pol((24,120,150),(200,-330),(290,-380),(290,-50),(200,0));pol((14,70,96),(-260,-330),(-170,-380),(290,-380),(200,-330),b=5);pol(VERM,(-72,-330),(12,-330),(12,0),(-72,0),b=4);pol((160,14,40),(232,-348),(262,-364),(262,-34),(232,-18),b=4)
    if ab>0:c.drawCircle(15,-355,150*min(1.2,ab),skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(15,-355),150*min(1.2,ab)+1,[skia.Color(255,244,170,230),skia.Color(255,214,40,0)])))
    c.save();c.translate(0,-330-170*ab);c.rotate(-20*ab);pol((60,200,214),(-296,-90),(236,-90),(236,0),(-296,0));pol((30,136,166),(236,-90),(330,-142),(330,-52),(236,0));pol((120,230,236),(-296,-90),(-202,-142),(330,-142),(236,-90));pol(VERM,(-72,-90),(12,-90),(12,0),(-72,0),b=4);pol(VERM,(-72,-90),(22,-142),(106,-142),(12,-90),b=4);c.translate(16,-40)
    for s in(-1,1):c.save();c.rotate(s*28);c.drawPath(oval(s*70,-140,86,44),tin(ESC));c.drawPath(oval(s*70,-140,72,31),tin(VERM));c.restore()
    c.restore();c.restore();desenha(c,ator('4pres',3,KG,[(0,'y',-400)],semente=35)(t),520,1010,.92);letreiro(c,'UM PRESENTE?',W/2+150,200,190,t=t-.45,rot=-3);vinheta(T.a,.4);corte(T,t)
som(277.8,'pop',-3);som(278.5,'lampada',-5)
def c4_alarme(T,t,g):# 279.45 -> 281.35 a dor é um alarme
    e=suave(t/1.9);m=camera(T,'casafogo',mix(.5,SINO[0],e*.45),mix(.5,SINO[1],e*.45),1.06+.22*e,dx=24*math.sin(t*.8),dz=.03*e,brilho=1+.05*math.sin(t*19));c=T.c;letreiro(c,'A DOR É UM ALARME',W/2,H-90,180,t=t-.35,rot=-2,passo=.02);vinheta(T.a,.5);corte(T,t)
SINO=(.675,.69)
som(280.35,'sino',-1)
def c4_quadril(T,t,g):# 281.35 -> 284.20 o quadril se desgastou
    T.fundo((4,10,30));c=T.c;grade_rx(c,g);k=suave(r(t,.1,.7));m=esqueleto(10.6+math.sin(t)*.12);e=mix(1.05,2.7,k);luz_(T,m,W/2,mix(H/2,H/2+60,k),e,(90,180,255),1.7,.8);x,y=W/2+290*k,H/2+30*k;p=.5+.5*math.sin(t*10)
    if t>.35:c.drawCircle(x,y,230,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(x,y),230,[skia.Color(255,60,40,int(120+110*p)),skia.Color(255,40,40,0)])));c.drawCircle(x,y,104+12*p,tin(VERM,1,10))
    if t>.7:placa(c,'QUADRIL DESGASTADO',W/2,H-100,120,t-.8,cor=(255,120,100),sem=6,rot=-2,alvo=None)
    vinheta(T.a,.5);corte(T,t)
som(281.6,'raiox',-3);som(282.2,'placa',-5)
def c4_mudo(T,t,g):# 284.20 -> 285.75 e o alarme não tocou
    m=camera(T,'casafogo',SINO[0]*.75+.5*.25,SINO[1]*.75+.5*.25,1.7+.12*t,dx=14*math.sin(t),dz=.08*t,brilho=1+.06*math.sin(t*23));c=T.c;x,y=m(*SINO);u=t-.55
    if u>0:
        letreiro(c,'NÃO TOCOU',W/2,H-90,220,BRA,t=u,rot=-3)
        for i in range(3):
            f=u*1.4-i*.35
            if 0<f<1.2:letreiro(c,'z',x+130+f*150+i*20,y-120-f*150,90+40*f,BRA,rot=12,t=9,fundo=None,some=r(f,.9,1.2))
    vinheta(T.a,.6);corte(T,t)
som(284.85,'estampa',-4)
KB=[(0,dict(NEUTRO,vira=.5,ox=.9,oy=.1,abe=1.2,abd=1.2)),(1.0,dict(td='aponta',mdx=150,mdy=-40,mdr=62,cotd=.4,crot=8,se=-8,sd=-8)),(2.55,_k(mdx=168,mdy=0,mdr=78,ox=1,oy=.4,te='aberta',mex=-120,mey=30,mer=-40,cote=.4)),(5.3,_k(vira=0,ox=-.2,oy=.2,crot=0)),(6.3,_k(vira=.5,ox=.9,oy=.4,crot=8)),(8.7,_k(abe=1.4,abd=1.4,se=-18,sd=-18,boch=.7))]
def _botao_g(c,x,y,e,ap,t):
    """botão vermelho enorme numa base de metal"""
    c.save();c.translate(x,y);c.scale(e,e);c.drawPath(oval(16,60,430,110),tin(ESC,.45));c.drawPath(une(oval(0,20,400,110),oval(0,60,400,110)),tin(ESC,1,24));c.drawPath(une(oval(0,20,400,110),oval(0,60,400,110)),tin((120,112,150)));c.drawPath(oval(0,20,400,110),tin((206,200,226)));c.drawPath(oval(0,14,320,84),tin(ESC));h=120*(1-.72*ap);corpo=une(oval(0,8,290,74),oval(0,8-h,290,74),(lambda q:(q.addRect(skia.Rect.MakeLTRB(-290,8-h,290,8)),q)[1])(skia.Path()));c.drawPath(corpo,tin(ESC,1,22));c.drawPath(corpo,tin((160,10,34)));c.drawPath(oval(0,8-h,290,74),skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(-200,-h-60),P2(220,-h+80)],[skia.Color(255,96,90),skia.Color(224,20,44)])));c.drawPath(oval(-90,-h-14,130,24,-6),tin(BRA,.4));c.restore()
def c4_botao(T,t,g):# 285.75 -> 297.50 imagina um botão na sua frente
    palco(T,g,'roxo');c=T.c;tb=286.74-285.75;ta=288.35-285.75;k=elast(t-tb,2.0,6) if t>tb else 0;_botao_g(c,1230,860,max(k,.001)*1.05,0,t)
    P=ator('4bot',13,KB,semente=36)(t);j=2.5*r(t,2.6,3.2);P.mdx+=math.sin(t*37)*j;desenha(c,P,560,1010,.95)
    if ta<t<ta+1.0:letreiro(c,'APERTOU?',1230,330,230,t=t-ta,rot=-3,some=r(t,ta+.85,ta+1.))
    for i,(tt,n,cor,ok) in enumerate(((289.36,'NUNCA MAIS SENTE DOR',(120,250,200),1),(290.72,'NEM MEDO',(120,250,200),1),(292.7,'NUNCA MAIS RECEBE UM AVISO',(255,120,100),0))):
        u=t-(tt-285.75)
        if u>0:placa(c,n,1330,130+i*140,92,u,cor=cor,sem=4+i,rot=-2 if i%2 else 1)
    vinheta(T.a,.4);corte(T,t)
som(286.76,'baque',-6);som(288.36,'estampa',-6);som(289.4,'placa',-6);som(290.75,'placa',-6);som(292.75,'estampa',-3)
def c4_pausa(T,t,g):# 297.50 -> 300.95 aperta ou não aperta? 3, 2, 1
    palco(T,g,'verm');c=T.c;res=3-t-.02;_botao_g(c,W/2,890,1.25*(1+.02*math.sin(t*14)),0,t);letreiro(c,'APERTA',420,330,220,t=9,rot=-5);letreiro(c,'OU NÃO?',1500,330,220,BRA,t=9,rot=4)
    if res>0:contagem(c,W/2,390,215,res,3,t,baixo=1)
    P=ator('4dedo',4,[(0,dict(NEUTRO))],semente=37)(t);from mascote import MAOS as M_;h,li=M_['aponta'];c.save();c.translate(1370+math.sin(t*43)*4,560+math.sin(t*5)*10);c.rotate(218);c.scale(2.3,2.3);volume(c,h,dx=-5,dy=-7,blur=7);[c.drawPath(q,tin(ESC,1,5)) for q in li];c.restore()
    vinheta(T.a,.45);abala(T.a,1+.015*max(0,1-((3-res)%1)*5));pisca_(T,t,.6)
for i in range(3):som(297.52+i,'tique',4);som(297.55+i,'coracao',0)
def _sino_i(c,x,y,e,rot):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);p=skia.Path();p.moveTo(-70,40);p.cubicTo(-44,20,-54,-70,0,-76);p.cubicTo(54,-70,44,20,70,40);p.close();b=une(p,oval(0,-80,12,14),oval(0,52,22,16));c.drawPath(b,tin(ESC,1,16));c.drawPath(b,tin(BRA));c.restore()
KI4=[(0,dict(NEUTRO,vira=0,te='voce',mex=-60,mey=-20,mer=-10,cote=.4)),(1.5,dict(te='punho',mex=-60,mey=130,mer=188,td='aponta',mdx=140,mdy=60,mdr=120,cotd=-.4,vira=.4,ox=.9,oy=.6,crot=6)),(3.0,_k(mdx=165,mdy=84,mdr=128)),(3.15,_k(mdx=140,mdy=60)),(4.45,dict(td='joia',mdx=130,mdy=-40,mdr=12,vira=.1,ox=0,oy=0,luz=1,lampy=-70,pisca=1))]
def c4_inscreva(T,t,g):# 300.95 -> 306.48 tem outro botão: esse não dói
    palco(T,g,'roxo');c=T.c;tc=304.48-300.95;ap=1. if tc<t<tc+.16 else 0.;fe=t>tc+.05
    if t<1.6:letreiro(c,'APERTOU SEM PENSAR?',W/2+240,330,140,BRA,t=t-.45,some=r(t,1.45,1.6),passo=.014)
    if t>1.6:
        k=t-1.62;botao(c,'INSCRITO' if fe else 'INSCREVER-SE',1210,640,900,250,(110,104,130) if fe else (230,20,40),k,ap,tam=130)
        if fe:_sino_i(c,1210,370,1.5,22*math.sin((t-tc)*22)*math.exp(-(t-tc)*2.2))
        # cursor
        x,y=mix(1750,1390,suave(r(t,2.4,3.4))),mix(1050,720,suave(r(t,2.4,3.4)));p=skia.Path();p.moveTo(0,0);p.lineTo(0,116);p.lineTo(28,90);p.lineTo(48,134);p.lineTo(70,124);p.lineTo(50,82);p.lineTo(88,80);p.close();c.save();c.translate(x,y);c.scale(1-.15*ap,1-.15*ap);c.drawPath(p,tin(ESC,1,18));c.drawPath(p,tin(BRA));c.restore()
    if t>4.45:letreiro(c,'ESSE NÃO DÓI',1210,930,170,(120,250,200),(30,170,110),t=t-4.5,rot=-3)
    desenha(c,ator('4insc',7,KI4,[(4.45,'y',-700)],semente=38)(t),420,1010,.95);vinheta(T.a,.4);corte(T,t)
som(301.4,'placa',-6);som(302.6,'pop',-3);som(304.5,'cliquao',2);som(304.62,'sino',-5);som(305.45,'pop2',-4)
CENAS4=[(217.62,c4_titulo),(218.80,c4_escocia),(219.90,c4_quarto),(223.55,c4_recusa),(226.0,c4_nao),(227.62,c4_regua),(233.72,c4_remedio),(236.42,c4_aperta),(239.35,c4_pula),(241.40,c4_sentiu),(244.10,c4_jo),(246.35,c4_decadas),(249.50,c4_pimentas),(250.95,c4_ardido),(253.70,c4_vapor),(255.55,c4_pele),(260.30,c4_sucata),(264.70,c4_falta),(266.45,c4_calmante),(270.72,c4_montanha),(275.35,c4_ferida),(277.75,c4_presente),(279.45,c4_alarme),(281.35,c4_quadril),(284.20,c4_mudo),(285.75,c4_botao),(297.50,c4_pausa),(300.95,c4_inscreva)]
