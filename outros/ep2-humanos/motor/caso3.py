"""Caso 3: o cheiro (306,48 a 387,98). Sem piada com a doença."""
from extra import *
from extra import _k,_eco,_rosto,_tela_busca,_u_,_v_,_celulas
LIL=((190,130,255),(120,90,220));MOF=((170,150,70),(110,96,60));DOU=((255,206,20),(255,120,60))
CJ='BBC / La Biologie fait des Vidéos';CS='BBC / Scilabus'
def _joy(t):return V['joy'].quadro(t,0,.224,1,.60)# entrevista, sem a legenda
def _scil(t):return V['scil'].quadro(t,.108,.112,.892,.70)
def fundo_(T,im,k=.42):
    """a própria imagem real, desfocada, atrás da moldura"""
    h,w=im.shape[:2];q=cv2.resize(im,(96,54),interpolation=cv2.INTER_AREA);q=cv2.GaussianBlur(q,(0,0),4);q=cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC);T.a[...,:3]=cv2.convertScaleAbs(q,alpha=k);T.a[...,3]=255
def c3_ponte(T,t,g):# 306.48 -> 308.15 a fumaça do fogão vira fita colorida e puxa a câmera
    e=entra(t/1.75);m=camera(T,'fogao',mix(.56,.545,e),mix(.42,.22,e),mix(1.16,1.75,e),dx=20*math.sin(t),dz=.06);c=T.c;k=suave(r(t,.35,1.2));fumaca(c,*m(.668,.852),*m(.545,.16),t+2,(1-k)*.95,1.6)
    x0,y0=m(.668,.80);x1,y1=m(.545,.10)
    if k>0:fita(c,[(x0,y0),(x0+90,y0-260),(x1-60,y1+260),(x1,y1-500)],t,LIL,60+130*k,k*.9)
    vinheta(T.a,.5);corte(T,t)
K3=[(0,dict(NEUTRO,vira=.5,ox=.9,oy=-.3)),(.5,_k(crot=10,boch=-.2,pisca=1,cx=8)),(1.5,_k(pisca=0,crot=-4,abe=1.3,abd=1.3,se=-14,sd=-14,luz=1,lampy=-60,ox=.2,oy=-.6)),(2.35,dict(te='aponta',mex=-128,mey=-150,mer=-6,cote=.4,boca=.5))]
def c3_titulo(T,t,g):# 308.15 -> 311.62
    palco(T,g,'roxo');c=T.c;fita(c,[(W+60,300),(1500,140),(1000,980),(640,640)],t+1,LIL,110,.85);titulo(T,t,3,'O CHEIRO',(200,150,255),tam=230,x=1270);desenha(c,ator('3tit',4,K3,semente=41)(t),440,1010,.95)
    if t>2.25:placa(c,'MUITO MAIS DIFÍCIL',1270,985,84,t-2.3,sem=6,rot=-2)
    vinheta(T.a,.45);abala(T.a,soco(t,.03,.07));pisca_(T,t,.8,.12,(190,130,255))
som(308.2,'impacto',-1);som(309.75,'lampada',-6);som(310.5,'placa',-6)
def c3_joy(T,t,g):# 311.62 -> 314.05 Joy Milne de verdade
    im=_joy(.1+t*.95);fundo_(T,im);c=T.c;janela(c,cv2.resize(im,None,fx=1.6,fy=1.6,interpolation=cv2.INTER_CUBIC),W/2+330,H/2-20,1080+20*t,t,2);credito(c,CJ,t);letreiro(c,'JOY',400,430,250,t=t-.15,rot=-4);letreiro(c,'MILNE',400,640,220,t=t-.4,rot=-4)
    if t>1.35:placa(c,'ESCÓCIA',400,800,100,t-1.4,cor=(240,232,250),sem=6,rot=-3)
    vinheta(T.a,.35);corte(T,t)
som(311.72,'camera',-3);som(313.05,'placa',-6)
def c3_marido(T,t,g):# 314.05 -> 318.12 o cheiro mudou: mais forte, mofado
    e=suave(t/4);k1=r(t,2.07,2.5);k2=r(t,3.1,3.7);m=camera(T,'casal',mix(.5,NUCA3[0],.45*e),mix(.5,NUCA3[1],.35*e),1.06+.26*e,dx=22*math.sin(t*.7),dz=.08*e);c=T.c;a,b=m(*NUCA3),m(*NARIZ3);cor=tuple(tuple(int(mix(p,q,k2)) for p,q in zip(x,y)) for x,y in zip(DOU,MOF));dx,dy=b[0]-a[0],b[1]-a[1]
    fita(c,[m(.36,.66),m(.415,.52),m(.47,.445),m(.513,.385),b],t,cor,mix(22,70,k1),.9,10+10*k1,2.4,sai(r(t,.3,1.0)))
    if .9<t<2.0:placa(c,'MUDOU',420,H-120,120,t-.95,sem=4,rot=-4)
    if 2.07<t<3.1:placa(c,'MAIS FORTE',480,H-120,130,t-2.15,cor=(255,150,70),sem=5,rot=-4)
    if t>=3.1:placa(c,'MEIO MOFADO',500,H-120,130,t-3.2,cor=(196,180,96),sem=6,rot=-4)
    vinheta(T.a,.5);corte(T,t)
NUCA3,NARIZ3=(.487,.41),(.545,.315)
som(315.05,'placa',-7);som(316.25,'placa',-6);som(317.3,'placa',-6)
def c3_naosabia(T,t,g):# 318.12 -> 319.75
    m=camera(T,'cheiro',.5,.46,1.12+.10*suave(t/1.6),dx=16*math.sin(t),dz=.06*t);c=T.c;letreiro(c,'O QUE É ISSO?',W/2,H-90,180,t=t-.3,rot=-3);vinheta(T.a,.55);corte(T,t)
som(318.45,'estampa',-6)
def c3_anos(T,t,g):# 319.75 -> 321.32 doze anos: folhinha arrancando
    palco(T,g,'azul');c=T.c;n=min(12,1+int(max(0,t-.12)/.092));f=min(1,((max(0,t-.12)/.092)%1)) if n<12 else 1;x,y=W/2,560;q=skia.Rect.MakeXYWH(x-330,y-310,660,680)
    for k in(3,2,1):c.drawRoundRect(q.makeOffset(k*9,k*10),22,22,tin(ESC));c.drawRoundRect(q.makeOffset(k*9,k*10).makeInset(6,6),18,18,tin((230,224,214)))
    c.drawRoundRect(q.makeOutset(10,10),28,28,tin(ESC));c.drawRoundRect(q,22,22,tin(BRA));c.drawRect(skia.Rect.MakeXYWH(x-330,y-310,660,130),tin(VERM));c.drawRect(skia.Rect.MakeXYWH(x-330,y-184,660,10),tin(ESC));letreiro(c,'ANOS DEPOIS',x,y-212,92,BRA,rot=0,fundo=None,t=9);letreiro(c,str(n),x,y+270,430,rot=0,t=9)
    for i in(-200,200):c.drawRoundRect(skia.Rect.MakeXYWH(x+i-18,y-360,36,90),18,18,tin(ESC));c.drawRoundRect(skia.Rect.MakeXYWH(x+i-10,y-352,20,74),10,10,tin((190,190,206)))
    if n<12 and t>.12:
        c.save();c.translate(x+f*500,y-f*260);c.rotate(f*38);c.drawRect(skia.Rect.MakeXYWH(-300,-150,600,470),tin(ESC,1-f));c.drawRect(skia.Rect.MakeXYWH(-292,-142,584,454),tin(BRA,1-f));c.restore()
    vinheta(T.a,.4);abala(T.a,soco(t,1.13,.05));corte(T,t)
for i in range(11):som(319.87+i*.092,'papel',-8)
som(320.9,'estampa',-5)
def c3_diag(T,t,g):# 321.32 -> 323.85
    e=suave(t/2.5);m=camera(T,'consulta',.5,mix(.54,.46,e),1.16-.06*e,dx=20*math.sin(t*.6),dz=.07*e,brilho=.96);c=T.c
    if t>1.5:letreiro(c,'PARKINSON',W/2,H-110,210,BRA,t=9,rot=0,al='c',some=0,fundo=(40,50,110));vaza(T.a,(0,0,0),.0)
    vinheta(T.a,.6);corte(T,t,0,40)
def c3_coincid(T,t,g):# 323.85 -> 325.55 casal de mãos dadas, real
    V['152798'](T,2+t*.8,z=1.12+.03*t,cx=.5,cy=.5,nit=.15,cor=.05);c=T.c;vinheta(T.a,.5);placa(c,'COINCIDÊNCIA?',W/2,H-120,120,t-.75,sem=5,rot=-2);corte(T,t,0,40)
som(324.65,'placa',-7)
def c3_grupo(T,t,g):# 325.55 -> 331.52 o grupo de apoio: o mesmo cheiro em todos
    tg=328.86-325.55;e=suave(t/5.9);m=camera(T,'grupo',mix(.42,.5,e),.5,1.18-.10*e,dx=18*math.sin(t*.5-.6),dz=.05*e);c=T.c;n=m(*NARIZG)
    if t<1.7:placa(c,'GRUPO DE APOIO',W/2+200,H-100,104,t-1.0,sem=6,rot=-2)
    for i,(x,y) in enumerate(CADEIRAS):
        u=t-tg-i*.13
        if u>0:a=m(x,y);fita(c,[a,(a[0]-60,a[1]-220-30*(i%3)),(mix(a[0],n[0],.6),n[1]-200+60*(i%2)),n],t+i,MOF,46,.8,20,2.,sai(u/.7))
    if t>tg+.9:letreiro(c,'O MESMO CHEIRO',W/2+120,H-90,190,t=t-tg-.95,rot=-2,passo=.02)
    vinheta(T.a,.5);corte(T,t)
CADEIRAS=[(.41,.24),(.51,.225),(.675,.22),(.80,.225)];NARIZG=(.248,.29)
som(326.6,'placa',-7);som(327.4,'porta_',-4);som(328.9,'inspira',-2);som(329.85,'estampa',-4)
def c3_cientista(T,t,g):# 331.52 -> 334.22
    e=suave(t/2.7);m=camera(T,'cientista',.5,.46,1.05+.16*e,dx=22*math.sin(t*.7),dz=.08*e);c=T.c
    if t>1.5:letreiro(c,'VAMOS TESTAR',W/2,H-90,190,t=t-1.75,rot=-3,passo=.02)
    vinheta(T.a,.5);corte(T,t)
som(333.35,'estampa',-5)
SIM={2,4,5,8,10,11};ERR=9# posições no varal: as seis com Parkinson e a que ela "errou"
def _pos(i):return 175+((i-1)%6)*314,(150 if i<=6 else 590)
def _varal(T,t,g,cai=None,luz=None,alvo=None,foco=None,num=True,noite=0.):
    """varal com 12 camisetas. cai: tempo desde que começam a cair; luz: {i: 0..1}; alvo: 0..1 na que ela errou"""
    m=camera(T,'quintal',.5,.5,1.05,dx=20*math.sin(g*.35),dz=.05*math.sin(g*.3),brilho=1-.72*noite);c=T.c;a=rec('camiseta');esc=330/a.shape[0]
    for y in(150,590):
        p=skia.Path();p.moveTo(-20,y-14)
        for i in range(6):p.quadTo(18+314*i,y-14+26,175+314*i,y-10)
        p.quadTo(1920,y+16,1960,y-14);c.drawPath(p,tin(ESC,1,15));c.drawPath(p,tin((236,222,190),1,7))
    for i in range(1,13):
        x,y=_pos(i);u=9 if cai is None else cai-(i-1)*.062
        if u<0:continue
        dy=-760*(1-sai(u/.16)) if u<.16 else 0;bal=(9*math.exp(-max(0,u-.16)*3)*math.sin(u*13))+2.4*math.sin(g*1.3+i*.7);al=1.;l=(luz or {}).get(i,0)
        if foco is not None and i!=foco:al=.16
        r0=math.radians(bal);cx=x-math.sin(r0)*150;cy=y+dy+math.cos(r0)*150
        if l>0:
            c.drawCircle(cx,cy,250,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(cx,cy),250,[skia.Color(255,214,60,int(235*l)),skia.Color(255,190,30,0)])))
        cola(T,a,cx,cy,esc,bal,al,-.30 if (luz and l==0 and i!=ERR) else 0) if False else cola(T,a,cx,cy,esc,bal,al)
        if num and al>.5:c.save();c.translate(cx,cy+8);c.rotate(bal);letreiro(c,str(i),0,46,124,AMAR if l>.5 else (120,90,220),rot=0,t=9,fundo=None,borda=ESC if l>.5 else BRA);c.restore()
    return c
def _xis(c,x,y,k,cor=VERM,R_=120):
    for q,(a,b) in enumerate((((-1,-1),(1,1)),((1,-1),(-1,1)))):
        u=sai(lim(k*2-q))
        if u>0:
            for w,co in((56,ESC),(32,cor)):c.drawLine(x+a[0]*R_,y+a[1]*R_,x+mix(a[0],b[0],u)*R_,y+mix(a[1],b[1],u)*R_,tin(co,1,w))
def _certo(c,x,y,k,cor=(60,210,110),R_=130):
    if k<=0:return
    pm=skia.PathMeasure((lambda p:(p.moveTo(-R_,0),p.lineTo(-R_*.3,R_*.72),p.lineTo(R_*1.05,-R_*.8),p)[3])(skia.Path()),False);o=skia.Path();pm.getSegment(0,pm.getLength()*sai(k),o,True);c.save();c.translate(x,y);c.drawPath(o,tin(ESC,1,62));c.drawPath(o,tin(cor,1,36));c.restore()
def c3_varal(T,t,g):# 334.22 -> 339.45 doze camisetas: seis de cada
    c=_varal(T,t,g,cai=t-.08,num=t>1.0)
    if t<.95:letreiro(c,'12 CAMISETAS',W/2,H/2+60,240,t=t-.12,rot=-3,passo=.015)
    if t>1.6:placa(c,'6  DE QUEM TEM PARKINSON',560,H-60,72,t-1.7,cor=(255,206,20),sem=4,rot=-1)
    if t>3.5:placa(c,'6  DE QUEM NÃO TEM',1450,H-60,72,t-3.6,cor=(240,232,250),sem=6,rot=1)
    vinheta(T.a,.35);corte(T,t)
for i in range(12):som(334.32+i*.062,'prendedor',-3)
som(335.95,'placa',-7);som(337.85,'placa',-7)
def c3_socheirar(T,t,g):# 339.45 -> 341.10 Joy cheirando, imagem real
    im=_scil(40.6+t*.9);fundo_(T,im);c=T.c;janela(c,cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC),W/2,H/2-60,1400,t,-1.5);credito(c,CS,t);placa(c,'SÓ PELO CHEIRO',W/2,H-80,110,t-.55,sem=5,rot=-2);vinheta(T.a,.35);corte(T,t)
som(339.5,'camera',-4);som(340.05,'placa',-7)
KJ=[(0,dict(NEUTRO,vira=0,te='voce',mex=-70,mey=-20,mer=-10,cote=.4,crot=4)),(1.1,dict(PENSA,vira=.4,ox=.8,oy=-.6))]
def c3_joga(T,t,g):# 341.10 -> 343.90
    palco(T,g,'roxo');c=T.c;desenha(c,ator('3joga',4,KJ,[(0,'y',-500)],semente=42)(t),450,1010,.95)
    if t<1.05:letreiro(c,'JOGA COMIGO',1220,560,220,t=t-.08,rot=-4)
    else:letreiro(c,'DE 12,',1230,400,230,BRA,t=t-1.12,rot=-3);letreiro(c,'QUANTAS ELA',1230,610,190,t=t-1.6,rot=-3);letreiro(c,'ACERTOU?',1230,810,220,t=t-1.95,rot=-3)
    vinheta(T.a,.4);corte(T,t)
som(341.2,'pop',-3);som(342.25,'placa',-6);som(342.75,'placa',-6)
def c3_pausa(T,t,g):# 343.90 -> 347.80
    c=_varal(T,t,g);res=3.75-t
    q=T.a[...,:3];q[:]=cv2.convertScaleAbs(q,alpha=.62);contagem(c,W/2,H/2,250,max(res,.01),3.75,t,baixo=1);letreiro(c,'QUANTAS?',W/2,190,190,t=t-.02,rot=-3);placa(c,'fala um número',W/2,H-110,70,t-.4,sem=4,rot=-1,n='Outfit');vinheta(T.a,.5);pisca_(T,t,.5)
for i in range(4):som(343.98+i*.95,'tique',2)
def c3_resposta(T,t,g):# 347.80 -> 355.45 achou as seis; e "errou" uma
    te=350.80-347.80;tz=351.94-347.80;L_={i:sai(r(t,.42+k*.14,.6+k*.14)) for k,i in enumerate(sorted(SIM))};c=_varal(T,t,g,luz=L_);n=sum(v>.4 for v in L_.values());x,y=_pos(ERR);y+=150
    if t<te:letreiro(c,f'{n} DE 6',W/2,H-30,150,t=t+.5-.45,rot=-2) if .4<t<2.05 else None
    if 2.1<t<te:letreiro(c,'TODAS!',W/2,H/2+70,320,t=t-2.14,rot=-4)
    if t>te:_xis(c,x,y,r(t,te,te+.25))
    if t>tz:
        z=1+.9*suave(r(t,tz,tz+.6))*(1-.0);placa(c,'ESTA PESSOA NÃO TINHA A DOENÇA',W/2+20,H/2-30,78,t-tz-1.0,cor=(255,140,120),sem=5,rot=-1)
    vinheta(T.a,.4)
    if t>tz:
        k=suave(r(t,tz,tz+.7));z=1+.55*k;M=np.float32([[z,0,-(x-W/2)*z*k*.55-(W/2)*(z-1)],[0,z,-(y-H/2)*z*k*.75-(H/2)*(z-1)]]);T.a[...]=cv2.warpAffine(T.a,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
    abala(T.a,soco(t,2.12,.06) if t<te else soco(t,te,.05),*treme(t,te,14))
for i in range(6):som(348.24+i*.14,'pop2',-3)
som(349.95,'estampa',-1);som(350.85,'erro',-1);som(353.0,'placa',-6)
def c3_placar(T,t,g):# 355.45 -> 358.70 onze de doze
    c=_varal(T,t,g,luz={i:1 for i in SIM});q=T.a[...,:3];x,y=_pos(ERR);_xis(c,x,y+150,1);q[:]=cv2.convertScaleAbs(q,alpha=.45);raios(c,W/2,H/2,18,AMAR,.25,t*.4,1800,300)
    letreiro(c,'11 DE 12',W/2,H/2+90,400,t=t-.05,rot=-3,passo=.03)
    if t>1.3:placa(c,'IMPRESSIONANTE',430,H-130,86,t-1.35,sem=4,rot=-4)
    if t>2.3:placa(c,'SÓ QUE NÃO PERFEITO',1400,H-110,86,t-2.35,cor=(255,140,120),sem=6,rot=3)
    vinheta(T.a,.4);abala(T.a,soco(t,.03,.07));pisca_(T,t,.8,.12,AMAR)
som(355.5,'impacto',0);som(356.8,'placa',-5);som(357.8,'placa',-5)
def c3_fimteste(T,t,g):# 358.70 -> 360.68 apaga a luz
    c=_varal(T,t,g,luz={i:1 for i in SIM},noite=0);x,y=_pos(ERR);_xis(c,x,y+150,1);vinheta(T.a,.4);escurece(T,1 if t>.95 else 0)
    if t>1.05:texto(T.c,'fim do teste.',W/2,H/2+20,84,(150,140,170),a=min(1,(t-1.05)*4)*(1-r(t,1.7,1.95)))
som(359.6,'interruptor',2)
def c3_carta(T,t,g):# 360.68 -> 364.22 menos de um ano depois
    e=suave(t/3.5);m=camera(T,'carta',.5,.46,1.05+.16*e,dx=16*math.sin(t*.6),dz=.09*e);c=T.c
    if t<1.75:placa(c,'MENOS DE 1 ANO DEPOIS',W/2,H-110,104,t-.15,cor=(240,232,250),sem=6,rot=-1)
    vinheta(T.a,.65);escurece(T,1-t/.4)
som(362.7,'carta',-1)
def c3_virada(T,t,g):# 364.22 -> 373.05 aquela camiseta
    tp=368.18-364.22;tc=369.55-364.22;tn=370.80-364.22;ta=371.85-364.22;x,y=_pos(ERR);y+=150;lz={ERR:sai(r(t,tc,tc+.5))} if t>tc else None;c=_varal(T,t,g,foco=ERR,noite=1,luz=lz,num=False);kx=1-r(t,tc-.15,tc+.05)
    if kx>0:c.saveLayerAlpha(None,int(255*kx));_xis(c,x,y,1);c.restore()
    _certo(c,x,y,r(t,tc,tc+.35));k=suave(r(t,.1,1.6));z=1+1.15*k;M=np.float32([[z,0,W/2-x*z+(x-W/2)*(1-k)-0*(1-k)],[0,z,H/2-(y+20)*z+(y+20-H/2)*(1-k)]]);T.a[...]=cv2.warpAffine(T.a,M,(W,H),borderMode=cv2.BORDER_REPLICATE);c=T.c
    if tp<t<tn-.1:texto(c,'tinha Parkinson.',W/2,H-80,96,BRA,a=r(t,tp,tp+.35)*(1-r(t,tn-.35,tn-.1)))
    if t>tn:letreiro(c,'ELA NÃO ERROU.',W/2,200,170,BRA,t=t-tn,rot=0,passo=.02)
    if t>ta:letreiro(c,'CHEGOU ANTES.',W/2,H-70,200,t=t-ta,rot=0,passo=.025)
    vinheta(T.a,.6)
som(369.58,'risca',-9);som(371.9,'sinoso',-6)
def c3_nuca(T,t,g):# 373.05 -> 377.32
    e=suave(t/4);m=camera(T,'nuca',.5,mix(.38,.52,e),mix(1.30,1.10,e),dx=18*math.sin(t*.6),dz=.06*e);c=T.c;q=.5+.5*math.sin(t*4)
    for (x,y,R_,ti,n) in((.5,.36,190,1.55,'NUCA'),(.5,.70,330,3.0,'ALTO DAS COSTAS')):
        k=sai(r(t,ti,ti+.4))
        if k>0:a=m(x,y);c.drawCircle(*a,R_*1.5,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(*a),R_*1.5,[skia.Color(255,206,20,int((130+50*q)*k)),skia.Color(255,190,30,0)])));placa(c,n,1500,300 if ti<2 else 720,92,t-ti-.05,sem=5 if ti<2 else 7,rot=-2)
    if t<1.5:letreiro(c,'NO ÓLEO DA PELE',W/2,H-90,170,t=t-.55,rot=-2,some=r(t,1.35,1.5))
    vinheta(T.a,.5);corte(T,t)
som(373.65,'estampa',-6);som(374.65,'placa',-6);som(376.1,'placa',-6)
def c3_exame(T,t,g):# 377.32 -> 381.10 Manchester, o cotonete
    if t<2.55:V['197486'](T,2+t,z=1.12+.03*t,cx=.5,cy=.4,nit=.2,cor=.12)
    else:V['262188'](T,1+t-2.55,z=1.12+.03*t,cx=.5,cy=.4,nit=.2,cor=.12)
    c=T.c;vinheta(T.a,.5)
    if t<2.5:placa(c,'MANCHESTER, INGLATERRA',W/2,H-110,100,t-.55,sem=6,rot=-2)
    else:
        k=elast(t-2.6,2.2,6);c.save();c.translate(1420,430);c.rotate(-38);c.scale(k,k);c.drawRoundRect(skia.Rect.MakeLTRB(-430,-15,330,15),15,15,tin(ESC,1,22));c.drawRoundRect(skia.Rect.MakeLTRB(-430,-15,330,15),15,15,tin((236,240,250)));ct=oval(-425,0,74,30);c.drawPath(ct,tin(ESC,1,22));c.drawPath(ct,tin(BRA));c.restore();placa(c,'UM COTONETE',W/2,H-110,110,t-2.8,sem=5,rot=-2)
    corte(T,t if t<2.55 else t-2.55)
som(377.95,'placa',-7);som(380.05,'pop',-5)
def c3_pesquisa(T,t,g):# 381.10 -> 383.45
    V['262188'](T,2.3+t,z=1.25+.03*t,cx=.5,cy=.4,nit=.2,cor=.12);c=T.c;q=T.a[...,:3];q[:]=cv2.convertScaleAbs(q,alpha=.7);carimbo(c,'AINDA É PESQUISA',W/2,H/2,t-.05,-6,cor=(110,60,220),tam=170)
    if t>1.1:placa(c,'não está nos consultórios',W/2,H-140,76,t-1.2,sem=4,rot=-1,n='Outfit')
    vinheta(T.a,.5);corte(T,t)
som(381.2,'carimbo',-2);som(382.35,'placa',-8)
def c3_final(T,t,g):# 383.45 -> 387.98 porque uma mulher prestou atenção no marido
    e=suave(t/3);m=camera(T,'casal',.5,.48,1.22-.12*e,dx=14*math.sin(t*.5),dz=.05*e);c=T.c;vinheta(T.a,.55+.2*r(t,1.6,2.6));k=r(t,2.55,2.62);a=T.a[...,:3]
    if k>0:# luz apagada: sobram dois olhos no escuro, olhando para um lado e para o outro
        a[:]=0;u=t-2.95
        if u>0:
            ab=elast(u,3,9)*(0.06 if .78<u<.90 or 1.02<u<1.10 else 1);ox=-26 if u<.40 else (26 if u<.75 else 0)
            for l in(-1,1):x=W/2+l*78;c.drawPath(oval(x,H/2,58,80*ab),tin(BRA));c.save();c.clipPath(oval(x,H/2,58,80*ab),doAntiAlias=True);c.drawPath(oval(x+ox,H/2,30,46),tin(ESC));c.drawCircle(x+ox+10,H/2-18,11,tin(BRA));c.restore()
som(386.42,'pop2',-6);som(386.05,'interruptor',0)
CENAS3=[(306.48,c3_ponte),(308.15,c3_titulo),(311.62,c3_joy),(314.05,c3_marido),(318.12,c3_naosabia),(319.75,c3_anos),(321.32,c3_diag),(323.85,c3_coincid),(325.55,c3_grupo),(331.52,c3_cientista),(334.22,c3_varal),(339.45,c3_socheirar),(341.10,c3_joga),(343.90,c3_pausa),(347.80,c3_resposta),(355.45,c3_placar),(358.70,c3_fimteste),(360.68,c3_carta),(364.22,c3_virada),(373.05,c3_nuca),(377.32,c3_exame),(381.10,c3_pesquisa),(383.45,c3_final)]
