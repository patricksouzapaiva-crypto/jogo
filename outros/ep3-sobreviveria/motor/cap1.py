"""Caso 1 — A mão (Harrison Okene, 2013). 604,67 a 745,70. O gancho visto do outro lado."""
from mais import *
from cenas import resgate,capacete,_braco,DCN,pisca_ as _pis
AP=(90,220,200)
def _agua(T,c,g,y0,a=.55,cor=(6,40,50),amp=14):
    """água escura na frente, com a borda ondulando"""
    p=skia.Path();p.moveTo(-20,H+20)
    for x in range(-20,W+41,24):p.lineTo(x,y0+amp*math.sin(x*.008+g*1.7)+amp*.5*math.sin(x*.019-g*2.3))
    p.lineTo(W+20,H+20);p.close();c.drawPath(p,tin(cor,a));q=skia.Path()
    for i,x in enumerate(range(-20,W+41,24)):(q.moveTo if i==0 else q.lineTo)(x,y0+amp*math.sin(x*.008+g*1.7)+amp*.5*math.sin(x*.019-g*2.3))
    c.drawPath(q,tin((190,240,240),.55,5))
PH,PHs=(122,82,58),(98,64,44)
def harri(c,x,y,e,ang=20,t=0.,chapeu=False,roupa=None,olho=1.,boca=0.,rot=0):
    """figura do cozinheiro: cabelo curto, short azul; y = pés. ang: abertura dos braços (graus, 0 = para baixo, 150 = para cima); roupa: cor do dólmã"""
    c.save();c.translate(x,y);c.scale(e,e);c.rotate(rot);r_=lambda s:(math.sin(math.radians(ang))*s,math.cos(math.radians(ang)));tor=skia.Path();tor.moveTo(-36,-122);tor.quadTo(0,-134,36,-122);tor.lineTo(28,-60);tor.lineTo(-28,-60);tor.close();tor=une(tor,grosso(tor,10))
    br=[grosso(seg((s*34,-114),(s*34+r_(s)[0]*30+s*5,-114+r_(s)[1]*30),(s*34+r_(s)[0]*60,-114+r_(s)[1]*60)),19) for s in(-1,1)];mao=[oval(s*34+r_(s)[0]*66,-114+r_(s)[1]*66,11,11) for s in(-1,1)];per=[grosso(seg((s*15,-60),(s*18,-8)),23) for s in(-1,1)];sh=skia.Path();sh.addPoly([P2(-34,-70),P2(34,-70),P2(36,-30),P2(5,-30),P2(0,-42),P2(-5,-30),P2(-36,-30)],True);k=une(oval(0,-166,31,35),oval(-31,-164,7,10),oval(31,-164,7,10));cb=skia.Path();cb.moveTo(-31,-170);cb.cubicTo(-36,-214,36,-214,31,-170);cb.cubicTo(24,-190,12,-192,0,-192);cb.cubicTo(-12,-192,-24,-190,-31,-170);cb.close()
    c.drawPath(une(tor,sh,k,cb,*br,*mao,*per),tin(ESC,1,15))
    for p in(*per,*br,*mao,tor):c.drawPath(p,tin(PH))
    c.drawPath(tor,tin(roupa or PH))
    if roupa:[c.drawPath(b,tin(roupa)) for b in br];[c.drawPath(m_,tin(PH)) for m_ in mao];[c.drawCircle(-8+16*j,-108+i*17,3,tin(ESC)) for i in range(3) for j in(0,1)]
    else:c.drawPath(seg((-20,-100),(-4,-96)),tin(PHs,1,5));c.drawPath(seg((4,-96),(20,-100)),tin(PHs,1,5));c.drawLine(0,-92,0,-76,tin(PHs,1,4))
    c.drawPath(sh,tin((52,110,190)));c.drawLine(-33,-66,33,-66,tin(BRA,.9,5));c.drawPath(k,tin(PH));c.drawPath(cb,tin((26,20,22)))
    for s in(-1,1):c.drawPath(oval(s*12,-164,8,8.5*olho),tin(BRA));c.drawCircle(s*12,-163,4.4*min(1,olho),tin(ESC));c.drawPath(seg((s*5,-179),(s*13,-183),(s*21,-179)),tin((26,20,22),1,5))
    c.drawPath(seg((-3,-158),(0,-152),(4,-153)),tin(PHs,1,4));c.drawPath(oval(0,-142,9,3+7*boca),tin((70,24,28))) if boca>.05 else c.drawPath(seg((-10,-143),(0,-139),(10,-143)),tin(ESC,1,5))
    if chapeu:h=une(oval(-20,-226,22,20),oval(20,-226,22,20),oval(0,-236,26,24));b=skia.Path();b.addRoundRect(skia.Rect.MakeLTRB(-32,-222,32,-190),6,6);h=une(h,b);c.drawPath(h,tin(ESC,1,15));c.drawPath(h,tin(BRA));c.drawLine(-28,-200,28,-200,tin((200,208,224),1,5))
    c.restore()
def c1_titulo(T,t,g):
    c=T.c;camera(T,'mao',.5,.5,1.12+.06*t,dy=8*math.sin(t*1.3),brilho=.55);bolhas(c,g,14,10,140,a=.5,rmax=12);titulo(T,t,1,'A MÃO',cor=AP,cn=AMAR,cn2=(255,140,0),tam=300);vinheta(T.a,.8);abala(T.a,soco(t,.06,.08),*treme(t,.06,18))
som(604.78,'impacto',0);som(604.7,'submerso',-2)
def c1_lembra(T,t,g):_braco(T,1+t*.6,g,.80-.25*t);t>.12 and letreiro(T.c,'LEMBRA DELA?',W/2,930,190,t=t-.15,rot=-3);vinheta(T.a,.9);corte(T,t,0,60,.1)
som(606.2,'regulador',-3)
def c1_volta(T,t,g):# a cena real ao contrário e o relógio voltando 60 horas
    k=suave(r(t,.15,1.6));resgate(T,7.2-3.6*k,1.10,brilho=1-.3*k);c=T.c;tinge(T,(120,170,220),.35)
    for i in range(3):q=tin(BRA,.18*(1-r(t,1.4,1.8)),5);R=250+i*120;c.drawArc(skia.Rect.MakeLTRB(W/2-R,540-R,W/2+R,540+R),-90-900*k+i*50,-90,False,q)
    c.drawCircle(W/2,540,232,tin(ESC));c.drawCircle(W/2,540,214,tin((246,242,230)))
    for i in range(12):a=i*math.pi/6;c.drawLine(W/2+math.cos(a)*170,540+math.sin(a)*170,W/2+math.cos(a)*198,540+math.sin(a)*198,tin(ESC,1,12 if i%3==0 else 7))
    for L,w,v in((104,26,-5*360),(160,16,-30*360)):a=math.radians(-90+k*v/6);c.drawLine(W/2,540,W/2+math.cos(a)*L,540+math.sin(a)*L,tin(ESC if L>110 else (60,40,110),1,w))
    c.drawCircle(W/2,540,18,tin(VERM));t>.55 and letreiro(c,f'-{int(60*k)} HORAS',W/2,960,190,AMAR,t=t-.58,rot=-3);credito(c,DCN,t);vinheta(T.a,.8);corte(T,t,0,60,.1)
for i in range(10):som(608.0+i*.15,'tique',-5+i*.4)
som(609.4,'baquinho',0)
def c1_mapa(T,t,g):
    on=mapa(T,t,(-8,14),(6,5.5),520,1700,{'Nigeria':1},cor=(12,60,70),dur=1.0);c=T.c;x,y,z=on(5.4,3.9);t>.75 and placa(c,'COSTA DA NIGÉRIA',560,850,116,t-.8,cor=AP,rot=-3,sem=5,alvo=(x,y),sub='maio de 2013')
som(610.5,'placa',-1)
def c1_rebocador(T,t,g):
    b=1.35
    if t<b:m=camera(T,'reboque1',.5,.5,1.05+.12*t/2,dx=-24+24*t,dy=12*math.sin(t*1.7),dz=.09*t,rot=1.2*math.sin(t*1.5))
    else:real(T,'reboc3d',t-b,.2,1,1.05,1.12,1.4)
    c=T.c;t<b and t>.3 and placa(c,'ANTES DO SOL NASCER',W/2,940,120,t-.35,cor=BRA,rot=-2,sem=5);vinheta(T.a,.5);corte(T,t,0,60,.1)
som(612.2,'mar_',1);som(612.3,'motor_',-8);som(612.6,'placa',-4)
def panela(c,x,y,e,rot=0):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);cb=skia.Path();cb.addRoundRect(skia.Rect.MakeLTRB(80,-20,300,14),16,16);p=skia.Path();p.moveTo(-110,-60);p.lineTo(110,-60);p.lineTo(100,50);p.quadTo(98,70,76,70);p.lineTo(-76,70);p.quadTo(-98,70,-100,50);p.close();u=une(cb,p);c.drawPath(u,tin(ESC,1,24));c.drawPath(cb,tin((90,60,50)));c.drawPath(p,tin((140,150,170)));c.drawPath(seg((-86,-40),(-78,40)),tin(BRA,.6,12));c.restore()
def c1_cozinha(T,t,g):
    b=1.5;c=T.c;m=camera(T,'cozinha1',.5,.52,1.06+.12*suave(t/3),dx=12-9*t,dz=.09*t/2);w=1.1*math.sin(t*1.6);abala(T.a,1.03,0,0,w);c=T.c
    if t<b+.6:placa(c,'HARRISON OKENE',W/2-120,230,140,t-.2,cor=AP,rot=-3,sem=6,sub='cozinheiro');
    vinheta(T.a,.45);corte(T,t,0,60,.1)
som(614.55,'placa',0);som(614.6,'panela_',-6)
def c1_doze(T,t,g):
    c=T.c;palco(T,g,'azul')
    for i in range(12):
        x=W/2+(i%6-2.5)*285;y=430+(i//6)*400;q=t-.05-i*.055;k=elast(q,3,8)
        if i==8:k>.01 and harri(c,x,y,1.72*k,20,chapeu=True,roupa=(246,246,250))
        else:bonequinho(c,x,y,1.72,cor=(90,190,230),t=q)
    t>.55 and letreiro(c,'12 PESSOAS',W/2,1010,170,BRA,t=t-.6,rot=-2);vinheta(T.a,.4);corte(T,t,0,60,.1)
for i in range(12):som(615.95+i*.055,'pop',-9)
def c1_acorda(T,t,g):# vai ao banheiro: a porta
    c=T.c;palco(T,g,'verm' if False else 'azul');c.drawRect(skia.Rect.MakeLTRB(1120,120,1700,1000),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(1140,140,1680,1000),tin((120,132,150)));ab=suave(r(t,1.35,1.85));pw=520*(1-.75*ab)
    c.drawRect(skia.Rect.MakeLTRB(1150,150,1670,1000),tin((255,226,150) if ab>0 else ESC));p=skia.Path();p.addPoly([P2(1150,150),P2(1150+pw,150+60*ab),P2(1150+pw,1000-50*ab),P2(1150,1000)],True);c.drawPath(p,tin(ESC,1,14));c.drawPath(p,tin((70,120,140)))
    if ab<.5:letreiro(c,'WC',1150+pw/2,430,200*(1-.6*ab),BRA,t=9,rot=0,fundo=None);c.drawCircle(1150+pw-60,640,26,tin(ESC));c.drawCircle(1150+pw-60,640,18,tin(AMAR))
    P=ator('wc',3,[(0,dict(NEUTRO,abe=.35,abd=.35,vira=.2,luz=.05,casq=-.3)),(.9,dict(vira=.8,ox=.8,abe=.55,abd=.55,te='punho',mex=-90,mey=90,td='aponta',mdx=170,mdy=-20,mdr=80,cotd=-.4))],semente=61);x=mix(380,760,suave(r(t,.9,1.9)));desenha(c,P(t),x,1030-20*abs(math.sin(t*9))*(.9<t<1.9),.82);t<.95 and letreiro(c,'BOM DIA...',520,170,130,BRA,t=t-.1,rot=-4);vinheta(T.a,.4);corte(T,t,0,60,.1)
som(617.5,'passos_',-4);som(618.35,'porta_metal',0)
def c1_gira(T,t,g):# a cozinha inteira vira 180 graus
    k=entra(r(t,.35,1.55));a=180*k+(8*math.exp(-(t-1.55)*5)*math.sin((t-1.55)*22) if t>1.55 else 0);B=Tela();camera(B,'cozinha1',.5,.5,1.05,dx=30*math.sin(t*7)*(t<1.55));s=1.02+.62*math.sin(math.pi*min(1,k));M=cv2.getRotationMatrix2D((W/2,H/2),-a,s);T.a[...,:3]=cv2.warpAffine(B.a[...,:3],M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);c=T.c
    for i,(x,y,e) in enumerate(((560,300,1.0),(1250,360,.85),(960,720,.9))):
        u=max(0,t-.4-i*.08);G=1700*u*u*.5;ar=math.radians(a);panela(c,x+math.sin(ar)*200*u+60*math.sin(i*3+u*3),min(H-90-i*30,y+G),e,-200*u*(1 if i%2 else -1)) if u>0 and t<1.75+i*.1 or u>0 else None
    t>1.6 and letreiro(c,'DE VERDADE!',W/2,300,190,t=t-1.62,rot=3);vinheta(T.a,.5);corte(T,t,0,60,.1);abala(T.a,1,*treme(t,1.55,40,.5));t>1.55 and t<1.65 and flash(T.a,.4)
som(619.2,'metal_geme',2);som(620.45,'baque',2);som(619.7,'panela_',1);som(620.5,'cacos_',0)
def c1_onda(T,t,g):
    m=camera(T,'onda1',.5,.5,1.06+.12*suave(t/1.7),dx=-30+40*t,dy=20*math.sin(t*2.4),dz=.12*t,rot=-3+5*t);c=T.c;chuva(c,g,170,24,a=.45);t>.55 and letreiro(c,'CAPOTOU',W/2,960,220,VERM,cor2=(170,10,40),t=t-.6,rot=-4);vinheta(T.a,.55);corte(T,t,90,90,.12);abala(T.a,1,*treme(t,.62,24,.5))
som(622.3,'mar_bravo',3);som(622.9,'baque',2)
def c1_teto(T,t,g):
    B=Tela();camera(B,'cozinha1',.5,.45,1.12+.05*t);T.a[...,:3]=B.a[::-1,::-1,:3];tinge(T,(110,170,190),.55);c=T.c;y=mix(1000,760,suave(t/1.5));_agua(T,c,g,y,.62);t>.15 and placa(c,'TETO',W/2-60,900,130,t-.2,cor=BRA,rot=-3,sem=5);t>.65 and letreiro(c,'VIROU CHÃO',W/2,250,190,t=t-.7,rot=-2);vinheta(T.a,.55);corte(T,t,0,60,.1)
som(624.2,'placa',-3);som(624.0,'enche',2)
def c1_enxurrada(T,t,g):
    m=camera(T,'enxurrada1',.5,.52,1.08+.30*entra(t/3.8),dx=24*math.sin(t*5),dy=18*math.sin(t*6.3),dz=.16*t/3,rot=3*math.sin(t*3.3),brilho=.75+.25*(int(g*13)%4>0));c=T.c
    for i in range(34):rg=np.random.default_rng(i);f=(t*rg.uniform(.9,1.7)+rg.uniform(0,1))%1;an=rg.uniform(0,6.28);d=80+1300*f*f;c.drawCircle(W/2+math.cos(an)*d,H/2+math.sin(an)*d*.7,4+22*f,tin((214,246,244),.6*(1-f*.5)))
    vinheta(T.a,.7);corte(T,t,90,90,.1);abala(T.a,1,9*math.sin(t*37),9*math.sin(t*31))
som(625.2,'enxurrada_',3);som(626.7,'baque',1);som(627.8,'metal_geme',1)
def c1_escuro(T,t,g):
    k=suave(t/3);m=camera(T,'bolha1',mix(.5,HB[0],k*.5),mix(.5,HB[1],k*.5),1.05+.16*k,dx=8*math.sin(t*.7),dy=7*math.sin(t*1.1),dz=.07*k,brilho=.95);c=T.c;t>.25 and t<1.5 and placa(c,'NO ESCURO',470,900,130,t-.3,cor=BRA,rot=-3,sem=5);t>2.0 and placa(c,'ÁGUA NO PEITO',480,900,130,t-2.05,cor=AP,rot=-3,sem=6);vinheta(T.a,.9);corte(T,t,0,60,.1)
HB=(.5,.45)
som(629.6,'goteira',1);som(631.0,'goteira',0);som(631.8,'placa',-5)
def c1_respira(T,t,g):
    s=math.sin(t*2.6);m=camera(T,'bolha1',HB[0],HB[1],1.62+.03*s,dy=8*s,brilho=.9);c=T.c;t>.55 and letreiro(c,'E RESPIRA.',W/2,930,180,AP,t=t-.55,rot=-2);vinheta(T.a,.95);corte(T,t,0,60,.1)
som(633.3,'respira_gelo',2)
def c1_bolha(T,t,g):# corte do navio: água em volta e a bolha em cima
    c=T.c;grad(c,(6,40,60),(2,14,26));bolhas(c,g,18,5,110,a=.35,rmax=10);k=elast(t,1.9,6);c.save();c.translate(W/2,H/2+20);c.scale(k,k);cas=skia.Path();cas.addRoundRect(skia.Rect.MakeLTRB(-620,-330,620,330),40,40);c.drawPath(cas,tin(ESC,1,40));c.drawPath(cas,tin((90,100,116)));q=skia.Rect.MakeLTRB(-580,-290,580,290);c.save();c.clipRect(q,True);c.drawRect(q,tin((10,66,84)));y=-22;p=skia.Path();p.moveTo(-600,-300);p.lineTo(600,-300)
    for x in range(600,-601,-30):p.lineTo(x,y+7*math.sin(x*.02+g*2.4))
    p.close();c.drawPath(p,tin((170,232,240)));bo=skia.Path()
    for i,x in enumerate(range(-600,601,30)):(bo.moveTo if i==0 else bo.lineTo)(x,y+7*math.sin(x*.02+g*2.4))
    c.drawPath(bo,tin(BRA,1,8));harri(c,0,284,2.45,100+10*math.sin(g*2),olho=1.15,boca=.25+.25*math.sin(g*2.6));c.drawRect(skia.Rect.MakeLTRB(-600,y+10,600,300),tin((10,66,84),.35));c.restore();c.drawPath(cas,tin(ESC,1,10));c.restore()
    if t>.2:placa(c,'BOLHA DE AR',1480,130,120,t-.35,cor=AP,rot=3,sem=6,alvo=(W/2+300,H/2-160))
    vinheta(T.a,.6);corte(T,t,0,60,.1)
som(635.15,'pop',0);som(635.4,'placa',-2);som(635.9,'bolhas_',-2)
def c1_vozes(T,t,g):# quase preto. As vozes são ondas na água; depois param
    c=T.c;T.fundo((2,8,14));m=camera(T,'bolha1',HB[0],HB[1],1.35,dy=6*math.sin(t),brilho=.34);f=1-suave(r(t,2.4,3.9))
    for i,(x,y) in enumerate(((140,430),(1790,360),(1700,760),(210,800))):
        for j in range(4):
            u=((t*.9+i*.27+j*.25)%1);a=.75*(1-u)*f*(t>.2);c.drawArc(skia.Rect.MakeLTRB(x-60-260*u,y-60-260*u,x+60+260*u,y+60+260*u),(-50 if x<960 else 130),100,False,tin((160,220,235),a,8))
    vinheta(T.a,1.);t>4.4 and escurece(T,r(t,4.4,5.3),(0,0,0));corte(T,t,0,60,.1)
som(637.3,'metal_geme',-5);som(638.9,'metal_geme',-8)
def c1_silencio(T,t,g):T.fundo((0,0,0))
def c1_pergunta(T,t,g):
    c=T.c;b=646.05-643.75;m=camera(T,'bolha1',.5,.5,1.10+.05*t,dy=7*math.sin(t),brilho=.45);vidas(c,t,g,entra_=t+.1);t>.1 and t<b and letreiro(c,'ÚLTIMA PERGUNTA',W/2,560,220,t=t-.12,rot=-2)
    for i,(tx,q,co) in enumerate((('ESCURO',645.0,BRA),('ÁGUA GELADA',646.2,CIANO),('AR ACABANDO',647.7,VERM))):
        u=g-q
        if u>0 and t>b-.0:placa(c,tx,W/2,360+i*220,140,u if i else t-b,cor=co,letra=BRA if co==VERM else ESC,rot=(-3,2,-2)[i],sem=5+i)
    vinheta(T.a,.85);corte(T,t,0,60,.1)
som(643.95,'susto_grave',-5);som(646.2,'placa',-3);som(647.75,'placa',-2)
def _cl1(T,t):bolhas(T.c,t,10,6,120,a=.4,rmax=10)
A1=dict(n='corda1',cx=.55,brilho=.95,rot='PROCURA A SAÍDA',tl=.95,x=960,tam=130,t2=100);B1=dict(n='bolha1',cx=.5,brilho=1.05,rot='FICA NA BOLHA',tl=4.15,t2=106)
def c1_opcoes(T,t,g):
    opcoes(T,t,g,A1,B1,652.35-648.75,654.73-648.75,_cl1);n=t-(654.73-648.75)
    if n>0:# a tela vai apagando: sobram as letras e a contagem
        a=.80*suave(r(n,.2,2.6));q=T.a[...,:3];q[:]=cv2.convertScaleAbs(q,alpha=1-a);c=T.c;selo(c,'A',230,330,9,CA);selo(c,'B',1700,330,9,CB);contagem(c,960,560,205,max(0,5-n),5,9,baixo=2);vidas(c,t,g,entra_=9)
som(648.85,'selo',0);som(649.7,'placa',-2);som(652.4,'selo',1);som(653.05,'placa',-2);som(654.4,'estampa',-3)
for i in range(5):som(654.73+i,'tique',2);som(654.73+i,'coracao',0)
def c1_certa(T,t,g):certa(T,t,g,A1,B1,-1,_cl1,tv=.05)
som(659.7,'impacto',-3);som(660.1,'certo',0)
def c1_corda(T,t,g):
    k=suave(t/5.6);m=camera(T,'corda1',.5,.5,1.05+.26*k,dx=14*math.sin(t*.7),dy=10*math.sin(t*.9),dz=.16*k,rot=2*math.sin(t*.6));c=T.c;bolhas(c,g,18,8,150,a=.55,rmax=13)
    t<1.4 and t>.05 and placa(c,'PORQUE TENTOU A OUTRA',W/2,200,116,t-.1,cor=BRA,rot=-2,sem=5);t>2.6 and t<4.2 and placa(c,'CORDA DE MACACÃO',W/2,930,130,t-2.65,cor=CIANO,rot=-3,sem=6)
    if t>4.4:n=1+int((t-4.4)/.32);[letreiro(c,f'{i+1}ª',430+i*350,930,190,(AMAR,AMAR,AMAR,VERM)[i],t=t-4.45-i*.32,rot=-6+4*i) for i in range(min(4,n))]
    vinheta(T.a,.85);corte(T,t,0,60,.1)
som(662.5,'pano_',1);som(663.9,'placa',-3);som(665.0,'mergulho',-2)
for i in range(4):som(665.5+i*.32,'pop',-3+i*.5)
def c1_sardinha(T,t,g):
    m=camera(T,'sardinha1',.5,.5,1.05+.12*suave(t/3),dx=16*math.sin(t*.9),dy=14*math.sin(t*1.2),dz=.09*t/3,rot=3*math.sin(t*.8));c=T.c;bolhas(c,g,12,6,90,a=.5,rmax=11);t>.55 and placa(c,'1 REFRIGERANTE',470,900,120,t-.6,cor=VERM,letra=BRA,rot=-3,sem=5);t>1.55 and placa(c,'UMAS SARDINHAS',1430,900,120,t-1.6,cor=CIANO,rot=3,sem=6);vinheta(T.a,.7);corte(T,t,0,60,.1)
som(667.55,'garrafa',-1);som(668.6,'pop2',-2)
def c1_reza(T,t,g):m=camera(T,'reza1',.5,.46,1.04+.12*suave(t/2.6),dy=6*math.sin(t*1.1),dz=.07*t/2);c=T.c;halo(c,W*.5,40,900,(255,220,140),.18+.05*math.sin(g*1.2));motas(c,g,24,(255,226,150),a=.6);vinheta(T.a,.8);corte(T,t,0,60,.1)
som(671.0,'goteira',1);som(672.2,'goteira',-1)
def c1_ar(T,t,g):# cada respiração estraga um pouco o ar
    c=T.c;grad(c,(8,50,60),(3,18,28));k=r(t,.3,4.0);q=skia.Rect.MakeLTRB(260,180,1660,860);rr=skia.Path();rr.addRoundRect(q,50,50);c.drawPath(rr,tin(ESC,1,36));c.drawPath(rr,tin(tuple(int(mix(a,b,k*.8)) for a,b in zip((150,226,240),(150,140,60)))));c.save();c.clipPath(rr,True);rg=np.random.default_rng(9);ruim=int(46*k)
    for i in range(56):
        x=300+rg.uniform(0,1320)+22*math.sin(g*.9+i);y=230+rg.uniform(0,420)+18*math.cos(g*1.1+i*2);b=i<ruim;co=(70,60,50) if b else (255,255,255);c.drawCircle(x,y,24,tin(ESC));c.drawCircle(x,y,18,tin(co));b and (c.drawLine(x-7,y-7,x+7,y+7,tin(VERM,1,6)),c.drawLine(x-7,y+7,x+7,y-7,tin(VERM,1,6)))
    c.drawRect(skia.Rect.MakeLTRB(200,740,1700,900),tin((10,70,90)));s=.5+.5*math.sin(t*3.2);harri(c,960,1062,2.5,30,olho=1.1,boca=.2+.7*s);c.drawRect(skia.Rect.MakeLTRB(200,752,1700,900),tin((10,70,90)));c.restore();t>.4 and placa(c,'CADA RESPIRAÇÃO',W/2,140,130,t-.5,cor=BRA,rot=-2,sem=5);t>1.9 and placa(c,'ESTRAGA O AR',W/2,960,140,t-1.95,cor=VERM,letra=BRA,rot=-2,sem=6);vinheta(T.a,.5);corte(T,t,0,60,.1)
for a in(673.1,674.9):som(a,'respira_gelo',0)
def c1_horas(T,t,g):# o relógio corre até 56, treme, e passa
    t1,t2,t3=683.95-676.95,684.8-676.95,686.3-676.95;c=T.c;v=mix(0,56,suave(r(t,1.0,t1-.4)))+4*suave(r(t,t2,t3));peri=v>=55.5;grad(c,(110,16,30) if peri else (10,50,64),(24,2,10) if peri else (3,16,26));cx,cy,R=W/2,620,470
    for a0,a1,co in((180,180+180*56/72,(60,190,150)),(180+180*56/72,360,VERM)):c.drawArc(skia.Rect.MakeLTRB(cx-R,cy-R,cx+R,cy+R),a0,a1-a0,False,tin(ESC,1,96));c.drawArc(skia.Rect.MakeLTRB(cx-R,cy-R,cx+R,cy+R),a0+.6,a1-a0-1.2,False,tin(co,1,70))
    for h in range(0,73,8):a=math.radians(180+180*h/72);c.drawLine(cx+math.cos(a)*(R-60),cy+math.sin(a)*(R-60),cx+math.cos(a)*(R-84),cy+math.sin(a)*(R-84),tin(BRA,.8,8))
    w=v+(.6*math.sin(t*50) if t1-.3<t<t2 or t>t3-.4 else 0);a=math.radians(180+180*w/72);c.drawLine(cx,cy,cx+math.cos(a)*(R-20),cy+math.sin(a)*(R-20),tin(ESC,1,34));c.drawLine(cx,cy,cx+math.cos(a)*(R-26),cy+math.sin(a)*(R-26),tin(AMAR,1,18));c.drawCircle(cx,cy,44,tin(ESC));c.drawCircle(cx,cy,32,tin(BRA));s=soco(t,t1-.4,.15,.3) if t<t2 else soco(t,t3,.22,.4);c.save();c.translate(cx,900);c.scale(s,s);letreiro(c,f'{int(round(v))} HORAS',0,50,210,BRA if v<55.5 else AMAR if v<59.5 else VERM,t=9 if t>.8 else 0,rot=-2);c.restore()
    if t<3.6:placa(c,'AR DA BOLHA',W/2,120,130,t-.2,cor=AP,rot=-2,sem=5)
    elif v<55.9 or t<t2:placa(c,'AQUI COMEÇA A ENVENENAR',W/2,120,110,t-3.7,cor=VERM,letra=BRA,rot=-2,sem=6)
    else:placa(c,'ELE JÁ ESTAVA AQUI',W/2,120,120,t-t2-.2,cor=AMAR,rot=-2,sem=7)
    vinheta(T.a,.55);corte(T,t,0,60,.1);abala(T.a,1,*treme(t,t3,22,.5))
for i in range(22):som(678.0+i*.24,'tique',-6+i*.2)
som(683.55,'susto_grave',-1);som(686.3,'impacto',2);som(686.9,'coracao',2)
def c1_martelo(T,t,g):
    BT=(1.75,2.65,3.55,4.45,5.35);m0=camera(T,'martelo1',.5,.5,1.05+.02*t,dx=10*math.sin(t*.8),dy=8*math.sin(t*1.2),dz=.06*t/5,brilho=.62);u=min([t-a for a in BT if t>=a] or [9]);x,y=m0(*MA);c=T.c
    if u<.5:q=T.a[...,:3];q[:]=cv2.convertScaleAbs(q,alpha=1+.75*math.exp(-u*9));ondinhas(c,x,y,u);raios(c,x,y,14,BRA,.6*math.exp(-u*9),t,900,90)
    t<1.6 and t>.1 and placa(c,'UM MOTOR LÁ EM CIMA!',W/2,200,126,t-.15,cor=BRA,rot=-2,sem=5)
    for i,a in enumerate(BT[:3]):q=t-a;0<q<.75 and letreiro(c,'TÁM!',(1350,400,1300)[i],(330,230,880)[i],230,(AMAR,CIANO,VERM)[i],t=q,rot=(8,-8,5)[i])
    vinheta(T.a,.7);corte(T,t,0,60,.1);u<.5 and abala(T.a,1,*treme(u,0,24,.35))
def ondinhas(c,x,y,u):
    for j in range(3):R=80+1500*max(0,u-j*.07);c.drawCircle(x,y,R,tin(BRA,.7*math.exp(-u*5),12))
MA=(.81,.31)
som(687.4,'motor_',-10)
for i,a in enumerate((1.75,2.65,3.55,4.45,5.35)):som(687.4+a,'martelo_',4-i*.5)
def c1_some(T,t,g):# o motor se afasta: a onda de som encolhe até virar reta
    c=T.c;T.fundo((3,12,20));k=1-suave(r(t,.1,1.9));p=skia.Path()
    for i in range(241):x=i*W/240;(p.moveTo if i==0 else p.lineTo)(x,540+210*k*math.sin(x*.05-g*14)*math.sin(x*.0021+g*1.2))
    q=tin((120,220,230),.5,30);q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,14));c.drawPath(p,q);c.drawPath(p,tin((190,246,250),1,8));c.save();e=mix(1.2,.25,1-k);c.translate(mix(960,1700,1-k),240);c.scale(e,e);c.drawPath(oval(0,0,10,90),tin(BRA,.5*k));c.restore();vinheta(T.a,.9);corte(T,t,0,60,.1)
som(693.6,'motor_',-12)
def c1_luz(T,t,g):
    ta=.75;k=suave(r(t,ta,ta+1.6));m=camera(T,'luz1',.5,.5,1.05+.14*suave(t/3.6),dx=8*math.sin(t*.7),dy=8*math.sin(t*1.1),dz=.09*t/3,brilho=.22+.86*k);c=T.c;x,y=m(*LZ);halo(c,x,y,760*k*(1+.06*math.sin(g*7)),(200,255,226),.55*k);bolhas(c,g,8,6,80,a=.35*k,rmax=9);t>1.9 and letreiro(c,'UMA LUZ',W/2,970,200,(210,255,230),cor2=(90,220,170),t=t-1.95,rot=0);vinheta(T.a,.9)
LZ=(.51,.72)
som(696.9,'lua_',3);som(698.6,'susto_grave',-3)
def c1_quatro(T,t,g):# só água turva e a lanterna, imagem real; respeito
    s=8.0+t*.62;resgate(T,s,1.12,.5,.3,brilho=.62);c=T.c;capacete(c,9,g);credito(c,DCN,t);t>2.2 and texto(c,'ninguém esperava encontrar alguém vivo',W/2,900,58,BRA,a=r(t,2.2,2.6));vinheta(T.a,.9);corte(T,t,0,60,.1)
som(700.35,'regulador',0);som(702.8,'regulador',-1)
def c1_estica(T,t,g):k=suave(t/2.8);m=camera(T,'braco1',mix(.36,.56,k),mix(.46,.58,k),1.18+.14*k,dx=6*math.sin(t),dy=7*math.sin(t*1.1),dz=.08*k);c=T.c;bolhas(c,g,12,7,110,a=.5,rmax=11);vinheta(T.a,.8);corte(T,t,0,60,.1)
som(705.0,'splash_',-7);som(705.9,'coracao',0);som(706.6,'coracao',1)
def c1_ve(T,t,g):# a mesma cena do começo
    b=709.9-707.35
    if t<b:s=3.42+t*.45;resgate(T,s,1.10+.05*t);c=T.c;capacete(c,9,g);credito(c,DCN,t);vinheta(T.a,.9)
    else:u=t-b;_braco(T,1+u,g,.55+.42*suave(r(u,.1,1.5)));vinheta(T.a,.95);escurece(T,.5*suave(r(u,.9,1.7)))
    corte(T,t if t<b else t-b,0,60,.1)
som(707.5,'regulador',0);som(709.2,'regulador',-1)
for i,a in enumerate((709.95,710.65,711.25)):som(a,'coracao',1+i)
def c1_vivo(T,t,g):
    b=1.15
    if t<.10:T.fundo((0,0,0));return
    if t<b:u=t-.10;camera(T,'aperto',.5,.5,1.06+.30*(1-sai(r(u,0,.3)))+.05*u,dz=.1*sai(u*2));c=T.c;raios(c,W/2,H*.47,26,BRA,.3*(1-r(u,0,.5)),.1,2300,430);bolhas(c,g,22,12,520,a=.7,rmax=20);u<.09 and flash(T.a,1-u/.09);u>.12 and letreiro(c,'“ELE ESTÁ VIVO!”',W/2,960,230,t=u-.12,rot=-3);vinheta(T.a,.5);abala(T.a,1,*treme(u,0,40,.5));return
    u=t-b;resgate(T,31.0+u*.8,1.04,.4,.2,frio=.4);c=T.c;credito(c,DCN,u);u<3 and u>.2 and placa(c,'HARRISON, DEPOIS DE 60 HORAS',W/2,955,110,u-.3,cor=AP,rot=-2,sem=6);u>3.3 and letreiro(c,'“ELE ESTÁ VIVO!”',W/2,955,190,t=u-3.35,rot=-3);vinheta(T.a,.6);corte(T,u,0,60,.1)
som(712.0,'susto_grave',4);som(712.05,'mergulho',2);som(716.3,'certo',-1);som(713.3,'splash_',-6)
def c1_pressao(T,t,g):# por que não podia subir de uma vez
    c=T.c;grad(c,(40,170,210),(3,16,40));k=suave(r(t,.15,1.1));y0=170;ondas=skia.Path()
    for i in range(49):x=i*W/48;(ondas.moveTo if i==0 else ondas.lineTo)(x,y0+10*math.sin(x*.012+g*2))
    f=skia.Path(ondas);f.lineTo(W,-20);f.lineTo(0,-20);f.close();c.drawPath(f,tin((190,234,250)));c.drawPath(ondas,tin(BRA,1,10));x=560
    c.drawLine(x-190,y0,x-190,930,tin(BRA,.9,8));[c.drawLine(x-190,y0+i*76,x-150,y0+i*76,tin(BRA,.9,7)) for i in range(11)];letreiro(c,'30 m',x-270,900,110,BRA,t=t-.1,rot=0)
    ye=880-560*max(0,suave(r(t,1.6,3.0)))*(1 if t<3.2 else 1);bx,by=x+40,ye;harri(c,bx,by+150,1.35,150+8*math.sin(g*3),olho=1.1);rg=np.random.default_rng(2);z=mix(0,1.9,r(t,1.6,3.0))
    for i in range(12):q=(bx+rg.uniform(-28,28),by+rg.uniform(0,125));c.drawCircle(*q,6*z,tin(BRA,.9));c.drawCircle(*q,6*z,tin(ESC,1,3))
    t>1.65 and placa(c,'SUBIR DE UMA VEZ',1320,330,130,t-1.7,cor=BRA,rot=-3,sem=5);t>3.0 and carimbo(c,'PODIA MATAR',1320,560,t-3.05,-6,tam=150);vinheta(T.a,.5);corte(T,t,0,60,.1)
som(719.8,'bolhas_',1);som(721.4,'carimbo',1);som(720.0,'placa',-4)
def c1_camara(T,t,g):
    k=suave(t/5);m=camera(T,'camara1',.5,.5,1.05+.18*k,dx=14-6*t,dz=.10*k);c=T.c;motas(c,g,24,(255,236,190),a=.6);t>.25 and t<2.6 and placa(c,'2 DIAS E MEIO AQUI',W/2,945,130,t-.3,cor=AP,rot=-2,sem=6);t>2.75 and letreiro(c,'DEVAGAR...',W/2,960,180,BRA,t=t-2.8,rot=-2,passo=.06);vinheta(T.a,.5);corte(T,t,0,60,.1)
som(723.25,'metal_fecha',0);som(723.5,'placa',-3)
def c1_doze2(T,t,g):# doze luzes; fica uma
    c=T.c;T.fundo((3,10,18))
    for i in range(12):alvo=i==8;x=W/2+(i%6-2.5)*250;y=360+(i//6)*280;a=lim((t+.2)*5)*(1 if alvo else 1-r(t,.75+(i*5%12)*.05,1.15+(i*5%12)*.05));R=38+(12*r(t,1.0,1.5) if alvo else 0);halo(c,x,y,R*3.6,(255,214,120),.6*a);c.drawCircle(x,y,R,tin((50,60,80),.5));c.drawCircle(x,y,R,tin((255,232,160),a))
    t>1.0 and letreiro(c,'SÓ ELE VOLTOU.',W/2,980,150,AMAR,t=t-1.05,rot=0,fundo=None);vinheta(T.a,.7);corte(T,t,0,60,.1)
def c1_nunca(T,t,g):m=camera(T,'praiaf1',.5,.5,1.05+.14*suave(t/3.4),dx=16-9*t,dz=.10*t/3);c=T.c;motas(c,g,30,(255,226,150));t>1.35 and letreiro(c,'“NUNCA MAIS!”',W/2,240,200,VERM,cor2=(170,10,40),t=t-1.4,rot=-3);vinheta(T.a,.45);corte(T,t,0,60,.1)
som(732.2,'baquinho',1);som(730.9,'mar_calmo',0)
def c1_ultima(T,t,g):
    def fr(c,o):pass
    fala(T,t,g,'roxo','ultima',[(0,dict(NEUTRO,te='punho',mex=-100,mey=60,mer=60,cote=.6,td='aponta',mdx=130,mdy=-170,mdr=0,cotd=-.4,crot=8,luz=.8,lampy=-30)),(.9,dict(crot=-4,vira=.5,ox=.8))],[(0,'y',-280)],e=1.02,linhas=(('ESPERA.',380,430,190,BRA,.08,-6),('TEM MAIS',1520,640,130,AMAR,.55,5),('UMA COISA',1520,790,130,AMAR,.75,5)),sem=63,dur=3)
som(734.3,'pop',0);som(734.35,'lampada',-1)
def c1_medo(T,t,g):real(T,'mergulhoreal',t,1.,1,1.06,1.20,2.6,cx=.6,cy=.3);t>1.2 and letreiro(T.c,'DE FRENTE',W/2,900,200,BRA,t=t-1.3,rot=-3);vinheta(T.a,.5)
som(736.2,'submerso',-1)
def c1_borda(T,t,g):m=camera(T,'borda1',.5,.5,1.05+.14*suave(t/2.8),dx=14-8*t,dy=8*math.sin(t*1.8),dz=.12*t/2.5);c=T.c;t>.25 and t<1.5 and placa(c,'FEZ UM CURSO',W/2,940,130,t-.3,cor=BRA,rot=-2,sem=5);vinheta(T.a,.3);corte(T,t,0,60,.1)
som(738.9,'mar_calmo',2);som(739.3,'placa',-3)
def c1_mergulho(T,t,g):
    k=suave(t/4);m=camera(T,'mergulho1',.5,mix(.38,.55,k),1.22-.10*k,dx=14*math.sin(t*.6),dy=-30+40*k,dz=.12*k);c=T.c;bolhas(c,g,46,12,300,a=.7,rmax=20);halo(c,W*.5,-60,1100,(220,250,255),.30+.05*math.sin(g*2));tm=743.05-741.6;t<.14 and flash(T.a,.6*(1-t/.14));t>tm-.98 and letreiro(c,'MERGULHADOR!',W/2,950,260,t=t-tm+.98,rot=-3);vinheta(T.a,.3);abala(T.a,1,*treme(t,0,16,.4))
som(741.6,'mergulho',4);som(741.75,'bolhas_',3);som(742.1,'impacto',0)
CENAS1=[(604.67,c1_titulo),(605.75,c1_lembra),(607.55,c1_volta),(609.5,c1_mapa),(612.0,c1_rebocador),(614.3,c1_cozinha),(615.85,c1_doze),(616.75,c1_acorda),(618.9,c1_gira),(622.15,c1_onda),(623.85,c1_teto),(625.05,c1_enxurrada),(628.95,c1_escuro),(632.8,c1_respira),(634.9,c1_bolha),(637.0,c1_vozes),(642.35,c1_silencio),(643.75,c1_pergunta),(648.75,c1_opcoes),(659.63,c1_certa),(660.95,c1_corda),(667.05,c1_sardinha),(670.2,c1_reza),(672.8,c1_ar),(676.95,c1_horas),(687.35,c1_martelo),(693.4,c1_some),(696.5,c1_luz),(700.2,c1_quatro),(704.45,c1_estica),(707.35,c1_ve),(711.75,c1_vivo),(717.6,c1_pressao),(723.1,c1_camara),(728.2,c1_doze2),(730.7,c1_nunca),(734.0,c1_ultima),(736.05,c1_medo),(738.75,c1_borda),(741.6,c1_mergulho)]
