"""Caso 2 — A queda (Juliane Koepcke, 1971). 459,19 a 604,67."""
from mais import *
VD=(110,220,120)
def c2_titulo(T,t,g):
    real(T,'copareal',t,.2,1,1.05,1.15,1.,corta=False,brilho=1.35);titulo(T,t,2,'A QUEDA',cor=VD,cn=AMAR,cn2=(255,140,0),tam=290);vinheta(T.a,.5);t<.2 and flash(T.a,.9*(1-t/.2));abala(T.a,soco(t,.06,.08),*treme(t,.06,18))
som(459.3,'impacto',0)
def c2_natal(T,t,g):
    m=camera(T,'aviao2',.5,.5,1.05+.13*suave(t/3),dx=22-17*t,dz=.10*t/2);c=T.c;motas(c,g,30,(255,240,190));t>.15 and placa(c,'VÉSPERA DE NATAL',620,190,130,t-.2,cor=VERM,letra=BRA,rot=-3,sem=5);t>1.35 and letreiro(c,'1971',1560,940,230,t=t-1.4,rot=4);vinheta(T.a,.4);corte(T,t,0,60,.1)
som(460.25,'placa',-1);som(461.45,'estampa',-2);som(460.4,'sinoso',-4)
def c2_quem(T,t,g):
    real(T,'familia',t,.3,1,1.05,1.12,3.4);c=T.c;t>.25 and placa(c,'JULIANE KOEPCKE',W/2,930,150,t-.3,cor=VD,rot=-3,sem=6);t>1.2 and letreiro(c,'17 ANOS',400,250,180,BRA,t=t-1.25,rot=-5)
som(463.4,'camera',0);som(463.6,'placa',-1);som(464.3,'pop',-1)
def c2_formou(T,t,g):# capelo
    def fr(c,o):
        x,y=960,390+8*math.sin(g*2);c.save();c.translate(x,y-40*(1-min(1,elast(t-.1,2.4,6))));c.rotate(-6);p=skia.Path();p.addPoly([P2(0,-90),P2(300,0),P2(0,90),P2(-300,0)],True);b=skia.Path();b.addRoundRect(skia.Rect.MakeLTRB(-150,20,150,130),20,20);c.drawPath(b,tin(ESC,1,24));c.drawPath(b,tin((50,40,90)));c.drawPath(p,tin(ESC,1,24));c.drawPath(p,tin((70,56,130)));c.drawPath(seg((0,0),(230,30),(236,150)),tin(ESC,1,20));c.drawPath(seg((0,0),(230,30),(236,150)),tin(AMAR,1,9));c.drawCircle(236,164,20,tin(AMAR));c.restore()
    fala(T,t,g,'azul','formou',[(0,dict(NEUTRO,te='joia',mex=-150,mey=-40,mer=-10,cote=.4,pisca=1,luz=0,cy=40))],[(0,'y',-500)],e=1.0,y=1080,linhas=(('ONTEM: FORMADA',W/2,170,150,AMAR,.15,-2),),sem=50,dur=2.5,frente=fr)
som(465.3,'pop',0);som(465.5,'festa',-5)
def c2_embarque(T,t,g):
    m=camera(T,'aviao2',.5,.70,1.95-.16*suave(t/2.2),dx=14-13*t,dz=.08*t);c=T.c;motas(c,g,24,(255,240,190));t>.5 and placa(c,'ELA E A MÃE',430,190,130,t-.55,cor=VD,rot=-4,sem=5);vinheta(T.a,.45);corte(T,t,0,60,.1)
som(467.4,'placa',-2)
def c2_mapa(T,t,g):
    u=suave(r(t,.5,1.9));on=mapa(T,t,(-60,0),(-75.6,-10),500,1900,{'Peru':1},cor=(14,60,40),dur=.8);c=T.c;a,b=on(-77.03,-12.05),on(-74.53,-8.38);t>.55 and placa(c,'LIMA',560,850,110,t-.6,cor=AMAR,rot=-3,sem=5,alvo=a[:2]);t>1.1 and placa(c,'PUCALLPA',1370,260,110,t-1.15,cor=CIANO,rot=3,sem=6,alvo=b[:2],sub='o pai espera aqui')
    if u>0:
        x,y=mix(a[0],b[0],u),mix(a[1],b[1],u);p=tin(BRA,1,9);p.setPathEffect(skia.DashPathEffect.Make([26,18],0));c.drawLine(a[0],a[1],x,y,tin(ESC,1,20));c.drawLine(a[0],a[1],x,y,p);aviaozinho(c,x,y,.42,math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])))
def aviaozinho(c,x,y,e,rot):
    """avião de hélice visto de cima, bico para a direita"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);f=skia.Path();f.moveTo(230,0);f.cubicTo(220,-34,150,-36,120,-36);f.lineTo(-170,-24);f.lineTo(-240,-8);f.lineTo(-240,8);f.lineTo(-170,24);f.lineTo(120,36);f.cubicTo(150,36,220,34,230,0);f.close();a=skia.Path();a.addPoly([P2(70,-20),P2(20,-300),P2(-30,-300),P2(-40,-20),P2(-40,20),P2(-30,300),P2(20,300),P2(70,20)],True);r_=skia.Path();r_.addPoly([P2(-170,-10),P2(-205,-100),P2(-240,-100),P2(-230,0),P2(-240,100),P2(-205,100),P2(-170,10)],True);u=une(f,a,r_);c.drawPath(u,tin(ESC,1,34));c.drawPath(u,tin((226,232,240)))
    for q in(-200,-110,110,200):b=skia.Path();b.addRoundRect(skia.Rect.MakeLTRB(-20,q-16,84,q+16),14,14);c.drawPath(b,tin(ESC,1,12));c.drawPath(b,tin((150,160,176)));c.drawPath(oval(92,q,7,46),tin(BRA,.75))
    c.drawPath(seg((-150,0),(130,0)),tin((220,60,60),1,12));c.restore()
som(469.5,'placa',-3);som(470.1,'placa',-3)
def c2_nuvem(T,t,g):
    V['283426'](T,3+t,1.6,.80,1.75+.05*t,.5,.0,nit=.3);c=T.c;k=t/2.1;raio_t(c,t-1.35,1500,-40,1380,700,61,26,.5);x,y=mix(200,1250,suave(k)),mix(420,600,suave(k))+10*math.sin(g*9);c.save();c.translate(x,y);s=mix(1.25,.35,suave(k));c.scale(s,s);_lado(c,4+3*math.sin(g*7));c.restore()
    for i in range(9):# a nuvem fecha na frente
        q=skia.Paint(AntiAlias=True,Color=skia.Color(20,20,36,int(200*lim(k*1.4))));q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,60));c.drawCircle(W-(i%3)*260+300*(1-k),200+i*100,220+30*(i%4),q)
    clarao(T,t-1.35,.5,.35);chuva(c,g,150,40,a=.4);vinheta(T.a,.7);corte(T,t,0,60,.1)
def _lado(c,rot):
    """avião de hélice de lado, indo para a direita"""
    c.save();c.rotate(rot);f=skia.Path();f.moveTo(330,10);f.cubicTo(330,-40,260,-56,210,-56);f.lineTo(-230,-50);f.lineTo(-300,-170);f.lineTo(-352,-170);f.lineTo(-330,-10);f.cubicTo(-280,40,-100,56,120,56);f.cubicTo(250,56,330,46,330,10);f.close();c.drawPath(f,tin(ESC,1,30));c.drawPath(f,tin((222,228,238)));c.save();c.clipPath(f,True);c.drawRect(skia.Rect.MakeLTRB(-400,4,400,20),tin((220,50,50)));c.drawRect(skia.Rect.MakeLTRB(-400,20,400,80),tin((176,184,200)));c.restore()
    for i in range(9):c.drawPath(oval(-190+i*42,-22,11,13),tin((40,44,74)))
    j=skia.Path();j.addPoly([P2(236,-50),P2(288,-34),P2(292,-12),P2(236,-12)],True);c.drawPath(j,tin((40,44,74)));a=skia.Path();a.addPoly([P2(70,16),P2(-70,16),P2(-130,86),P2(-70,86)],True);c.drawPath(a,tin(ESC,1,18));c.drawPath(a,tin((200,206,220)))
    for x in(-20,60):b=skia.Path();b.addRoundRect(skia.Rect.MakeLTRB(x-50,22,x+50,58),18,18);c.drawPath(b,tin(ESC,1,16));c.drawPath(b,tin((140,150,168)));c.drawPath(oval(x+58,40,7,58),tin(BRA,.7))
    c.restore()
som(471.4,'aviao_dentro',2);som(472.65,'trovao_medio',1)
def c2_cabine(T,t,g):
    m=camera(T,'cabine2',.5,.5,1.10+.08*suave(t/2.6),dx=60*math.sin(t*2.3),dy=34*math.sin(t*3.1),dz=.12,rot=5*math.sin(t*2.1),brilho=.85+.15*(int(g*11)%5>0));c=T.c;t>.10 and t<1.3 and letreiro(c,'PRESENTES',470,200,150,BRA,t=t-.12,rot=-5);t>1.25 and letreiro(c,'VOANDO!',1430,930,210,t=t-1.3,rot=5);vinheta(T.a,.7);corte(T,t,90,80,.1);abala(T.a,1,7*math.sin(t*41),9*math.sin(t*33))
som(473.5,'cabine_treme',2);som(474.2,'baque',-2);som(475.1,'cacos_',-4)
def c2_asa(T,t,g):
    tr=.42;m=camera(T,'asa2',.5,.5,1.12+.10*t,dx=16*math.sin(t*9),dy=10*math.sin(t*13),brilho=.42 if t<tr else 1.05);c=T.c;clarao(T,t-tr,1.,.7);vinheta(T.a,.7);abala(T.a,1,*treme(t,tr,34,.6));corte(T,t,0,60,.08)
som(476.45,'trovao_perto',4)
def c2_maos(T,t,g):# tudo calmo; uma frase
    m=camera(T,'maos2',.5,.5,1.05+.12*suave(t/4),dx=10-5*t,dy=3*math.sin(t*7),dz=.06*t/3,brilho=.92-.35*r(t,2.2,3.2));c=T.c;t>1.55 and letreiro(c,'“É O FIM. ACABOU.”',W/2,960,150,BRA,t=t-1.6,rot=0,passo=.05,fundo=None);vinheta(T.a,.85);corte(T,t,0,60,.1);t>3.1 and escurece(T,r(t,3.1,3.35))
def c2_silencio(T,t,g):# preto; depois só o céu
    if t<1.9:T.fundo((4,6,16));c=T.c;t>.9 and texto(c,'silêncio.',W/2,560,64,BRA,a=.75*r(t,.9,1.4));return
    u=t-1.9;V['283426'](T,6+u,.5,1.0*r(u,0,.6),1.75,.6,.0,nit=.2);tinge(T,(150,170,230),.6);vinheta(T.a,.8)
som(482.75,'vento_alto',1)
def c2_semaviao(T,t,g):# o contorno do avião se apaga em volta dela
    V['283426'](T,7.3+t,.5,1.0,1.75+.03*t,.6,.0,nit=.2);tinge(T,(150,170,230),.6);c=T.c;a=1-suave(r(t,.8,1.9));c.save();c.translate(960,540);c.scale(2.1,2.1);f=skia.Path();f.moveTo(330,10);f.cubicTo(330,-40,260,-56,210,-56);f.lineTo(-230,-50);f.lineTo(-300,-170);f.lineTo(-352,-170);f.lineTo(-330,-10);f.cubicTo(-280,40,-100,56,120,56);f.cubicTo(250,56,330,46,330,10);f.close();q=tin(BRA,.9*a,6);q.setPathEffect(skia.DashPathEffect.Make([20,14],-t*60));c.drawPath(f,tin((200,220,255),.10*a));c.drawPath(f,q);c.restore();poltronas(c,960+6*math.sin(t*3),560+10*math.sin(t*2.2),.55,4*math.sin(t*1.7));vinheta(T.a,.7);corte(T,t,0,60,.1)
def poltronas(c,x,y,e,rot,menina=True):
    """fileira de três poltronas, de frente, com a menina na da direita"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e)
    for i in(-1,0,1):
        X=i*170;b=skia.Path();b.addRoundRect(skia.Rect.MakeLTRB(X-76,-210,X+76,40),34,34);s=skia.Path();s.addRoundRect(skia.Rect.MakeLTRB(X-80,20,X+80,90),26,26);c.drawPath(une(b,s),tin(ESC,1,24));c.drawPath(b,tin((60,110,170)));c.drawPath(s,tin((80,136,200)));c.drawRoundRect(skia.Rect.MakeLTRB(X-48,-200,X+48,-150),14,14,tin(BRA,.85))
    for i in(-1.5,-.5,.5,1.5):X=i*170;a=skia.Path();a.addRoundRect(skia.Rect.MakeLTRB(X-15,-40,X+15,60),12,12);c.drawPath(a,tin(ESC,1,16));c.drawPath(a,tin((44,50,76)))
    for X in(-150,150):c.drawLine(X,96,X,140,tin(ESC,1,26));c.drawLine(X,96,X,136,tin((150,156,170),1,12))
    if menina:
        X=170;v=skia.Path();v.moveTo(X-36,-110);v.lineTo(X+36,-110);v.lineTo(X+54,40);v.lineTo(X-54,40);v.close();k=oval(X,-150,34,38);cb=skia.Path();cb.moveTo(X-44,-120);cb.cubicTo(X-62,-250,X+62,-250,X+44,-120);cb.lineTo(X+28,-140);cb.cubicTo(X+26,-176,X-26,-176,X-28,-140);cb.close();pr=une(grosso(seg((X-22,40),(X-24,112)),20),grosso(seg((X+22,40),(X+24,112)),20));br=une(grosso(seg((X-34,-96),(X-78,-30)),18),grosso(seg((X+34,-96),(X+78,-30)),18));u=une(v,k,cb,pr,br);c.drawPath(u,tin(ESC,1,16));c.drawPath(pr,tin((240,200,166)));c.drawPath(br,tin((240,200,166)));c.drawPath(v,tin((250,232,150)));c.drawPath(k,tin((244,206,172)));c.drawPath(cb,tin((238,196,90)));c.drawLine(X-50,20,X+50,20,tin(ESC,1,20));c.drawLine(X-50,20,X+50,20,tin((170,176,190),1,9))
        for l in(-1,1):c.drawCircle(X+l*12,-150,4.5,tin(ESC))
    c.restore()
def c2_caindo(T,t,g):
    k=t/4.6;m=camera(T,'queda2',.5,mix(.46,.56,k),1.06+.16*suave(k),dx=26*math.sin(t*.9),dy=-40+80*k,dz=.16*k,rot=2.5*math.sin(t*.8));c=T.c
    for i in range(26):# ar passando
        rg=np.random.default_rng(i);x=rg.uniform(0,W);y=H+200-((rg.uniform(0,1)*1500+g*2600)%(H+500));c.drawLine(x,y,x,y+rg.uniform(90,260),tin(BRA,.35,4))
    h=int(3000-520*max(0,t-1.7)*.35);a=sai(r(t,1.5,1.9))
    if a>0:# régua de altura
        X=mix(-260,150,a);c.drawRoundRect(skia.Rect.MakeLTRB(X-60,150,X+60,960),24,24,tin(ESC,.75));y0=t*300
        for i in range(24):yy=960-((i*42+y0)%(24*42-200));160<yy<950 and c.drawLine(X-50,yy,X-50+(60 if i%4==0 else 34),yy,tin(BRA,.9,5))
        letreiro(c,f'{h//1000}.{h%1000:03d} m',X+330,560,190,AMAR,t=t-1.65,rot=-3)
    t>.12 and t<1.5 and letreiro(c,'CAINDO.',W/2,930,240,BRA,t=t-.15,rot=0);vinheta(T.a,.6);corte(T,t,90,70,.1)
som(487.35,'vento_queda',2)
def c2_gira(T,t,g):# a mata girando lá embaixo, imagem real
    k=t/3.6;c=T.c;V['copareal'](T,1+t*.6,1,1.4,1.0,nit=.3,cor=.1);q=T.a[...,:3];a=95*k+t*55;s=1.32+1.3*entra(k);M=cv2.getRotationMatrix2D((W/2,H/2),a,s);q[:]=cv2.warpAffine(q,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);credito(T.c,CR['copareal'],t);vinheta(T.a,.7+.25*k);corte(T,t,0,60,.1);t>2.45 and palpebras(T.c,suave(r(t,2.45,3.35)))
som(494.6,'abafado',1)
def c2_preto(T,t,g):T.fundo((0,0,0))
def c2_acorda(T,t,g):
    k=1-suave(r(t,.15,1.5))+(.5*math.sin(math.pi*r(t,1.7,2.0)) if 1.7<t<2.0 else 0);m=camera(T,'copa2',.5,.5,1.05+.10*t/3,dx=16*math.sin(t*.7),dy=10*math.sin(t*.9),dz=.08*t/2,rot=3*math.sin(t*.5));c=T.c;motas(c,g,60,(220,255,190),a=.8);q=T.a[...,:3];b=18*(1-r(t,.6,1.7));b>1 and q.__setitem__(slice(None),cv2.GaussianBlur(q,(0,0),b));vinheta(T.a,.5);palpebras(T.c,k);t>1.5 and placa(T.c,'NO DIA SEGUINTE',W/2,950,130,t-1.55,cor=BRA,rot=-2,sem=5)
som(497.8,'mata_',2);som(499.2,'placa',-3)
def c2_chao(T,t,g):
    b=2.62;m=camera(T,'chao2',.5,.5,1.05+.10*suave(t/3),dx=14-9*t,dz=.08*t/2);c=T.c;motas(c,g,50,(220,255,190),a=.7);folhas(c,g,6,vel=70)
    if t<b:t>.15 and t<1.0 and placa(c,'AMAZÔNIA',480,220,140,t-.18,cor=VD,rot=-3,sem=5);t>.95 and placa(c,'CLAVÍCULA QUEBRADA',W/2,960,120,t-1.0,cor=VERM,letra=BRA,rot=-2,sem=6)
    else:u=t-b;placa(c,'1 SAPATO',430,930,140,u-.1,cor=BRA,rot=-4,sem=7);u>1.35 and placa(c,'SEM ÓCULOS',1450,240,140,u-1.4,cor=CIANO,rot=4,sem=8)
    vinheta(T.a,.5);corte(T,t if t<b else 9,0,60,.1)
som(499.9,'placa',-2);som(500.7,'placa',-2);som(502.95,'placa',-2);som(504.25,'placa',-2)
def c2_como(T,t,g):real(T,'poltrona',t,.5,1,1.04,1.12,2.);t>.2 and letreiro(T.c,'COMO?',W/2,960,260,t=t-.25,rot=-3)
som(505.7,'baquinho',1)
def c2_girou(T,t,g):# a fileira girando como semente
    real(T,'copa3',t,.5,1.4,1.05,1.3,3.4,corta=False,brilho=1.4);tinge(T,(170,190,210),.5);c=T.c;y=mix(-200,560,sai(t/1.4))+14*math.sin(t*3);x=W/2+90*math.sin(t*1.6);k=math.cos(g*7.5);c.save();c.translate(x,y);c.scale(k if abs(k)>.12 else .12*(1 if k>=0 else -1),1);poltronas(c,0,0,1.0,6*math.sin(t*2));c.restore()
    for s in(0,1):q=tin(BRA,.8,12);c.drawArc(skia.Rect.MakeLTRB(x-360,y+30,x+360,y+170),20+180*s+t*420,110,False,q)
    t>.6 and placa(c,'GIROU E FREOU?',W/2,960,130,t-.65,rot=-2,sem=6);vinheta(T.a,.5);corte(T,t,90,70,.1)
som(507.4,'helice',-5);som(509.2,'placa',-3)
def c2_arvores(T,t,g):m=camera(T,'arvores2',.5,mix(.40,.56,suave(t/1.6)),1.12+.06*t,dx=20*math.sin(t*5),dy=-50+60*t,dz=.10*t);c=T.c;folhas(c,g*1.5,22,vel=420);t>.6 and placa(c,'OU AS ÁRVORES?',W/2,960,130,t-.65,cor=VD,rot=-2,sem=7);vinheta(T.a,.45);corte(T,t,90,70,.1);abala(T.a,1,*treme(t,.9,14,.4))
som(511.5,'folha',3);som(511.8,'folha',2);som(512.1,'folha',1);som(511.3,'placa',-4)
def c2_busca(T,t,g):m=camera(T,'busca2',.5,.5,1.05+.12*suave(t/1.8),dx=-30+34*t,dz=.10*t);c=T.c;t>.4 and placa(c,'AVIÕES DE BUSCA',W/2,950,130,t-.45,cor=BRA,rot=-2,sem=5);vinheta(T.a,.4);corte(T,t,0,60,.1)
som(512.8,'helice',1);som(513.3,'placa',-3)
def c2_fechada(T,t,g):# a mesma mata, de cima (real), e o ponto que ninguém vê
    real(T,'copa3',t,.2,1,1.04,1.5,3.8,vin=.5,brilho=1.4);c=T.c;x,y=W*.52,H*.56
    if t>1.0:
        u=t-1.0;c.drawCircle(x,y,60+60*(1-sai(u/.3)),tin(ESC,1,18));c.drawCircle(x,y,60+60*(1-sai(u/.3)),tin(VERM,1,9));placa(c,'ELA ESTÁ AQUI',480,250,120,u-.1,cor=VERM,letra=BRA,rot=-3,sem=6,alvo=(x-50,y-36))
    t>2.4 and letreiro(c,'NINGUÉM VÊ',W/2,970,170,BRA,t=t-2.45,rot=-2)
som(515.6,'placa',-1);som(516.95,'baquinho',0)
A2=dict(n='chao2',cx=.5,rot='FICA E ESPERA',tl=.95,x=960,tam=140,t2=104);B2=dict(n='riacho2',cx=.5,rot='SEGUE O RIACHO',tl=4.75,t2=100)
def _cl2(T,t):motas(T.c,t,40,(220,255,190),a=.6)
def c2_opcoes(T,t,g):opcoes(T,t,g,A2,B2,521.9-518.35,525.59-518.35,_cl2)
som(518.45,'selo',0);som(519.35,'placa',-2);som(521.95,'selo',1);som(523.15,'placa',-2);som(525.2,'estampa',-3)
for i in range(5):som(525.59+i,'tique',2)
def c2_briga(T,t,g):
    fala(T,t,g,'verm','briga',[(0,dict(NEUTRO,te='aberta',td='aberta',mex=-150,mey=0,mer=-20,cote=.4,mdx=150,mdy=0,mdr=20,cotd=-.4,se=-10,sd=-10)),(.9,dict(mex=-120,mey=-150,mer=-6,mdx=120,mdy=-150,mdr=6,boca=.7,abe=1.3,abd=1.3,crot=-6))],[(0,'y',-300),(.9,'cy',-200)],e=1.03,linhas=(('CALMA!',400,430,220,BRA,.08,-6),('VAI DAR BRIGA',1490,440,116,AMAR,.95,5)),sem=51,dur=3)
som(530.6,'pop',0);som(531.75,'baquinho',1)
def _regra(T,t,g):# cartaz: a regra geral
    c=T.c;palco(T,g,'azul');k=elast(t,2.4,7);c.save();c.translate(W/2,540);c.scale(k,k);c.rotate(-1.5);q=skia.Rect.MakeLTRB(-700,-400,700,400);c.drawRoundRect(q.makeOffset(16,22),40,40,tin(ESC,.6));c.drawRoundRect(q.makeOutset(12,12),48,48,tin(ESC));c.drawRoundRect(q,38,38,tin((250,246,234)));c.save();rr=skia.Path();rr.addRoundRect(q,38,38);c.clipPath(rr,True);c.drawRect(skia.Rect.MakeLTRB(-700,-400,700,-220),tin((40,170,90)));c.restore();letreiro(c,'REGRA GERAL',0,-262,130,BRA,rot=0,t=9,fundo=None,borda=(16,90,46));c.restore();selo(c,'A',330,250,t-.55,CA,.9)
    for i,(tx,q_) in enumerate((('FIQUE PERTO DO AVIÃO',2.95),('ESPERE O RESGATE',4.05))):
        u=t-q_
        if u>0:y=560+i*190;c.save();c.translate(420,y-36);s=elast(u,2.8,7);c.scale(s,s);c.drawCircle(0,0,54,tin(ESC));c.drawCircle(0,0,46,tin((50,190,100)));c.drawPath(seg((-22,2),(-6,20),(26,-20)),tin(BRA,1,14));c.restore();letreiro(c,tx,500+larg(tx,110)/2,y,110,ESC,cor2=ESC,borda=(250,246,234),fundo=None,rot=0,t=u,passo=.012)
    t>.9 and t<2.9 and letreiro(c,'QUASE SEMPRE É A',W/2,640,170,(50,170,240),cor2=(30,100,200),t=t-.95,rot=-2,borda=ESC,fundo=None);vinheta(T.a,.35);corte(T,t,0,60,.1)
def c2_regra(T,t,g):_regra(T,t,g)
som(532.95,'selo',-1);som(535.4,'certo',-3);som(536.5,'certo',-3)
def c2_certa(T,t,g):certa(T,t,g,A2,B2,-1,_cl2,txt='SÓ QUE ALI...' if False else 'SALVOU!',tv=.55)
som(538.3,'impacto',-3);som(538.65,'certo',0)
def c2_pais(T,t,g):m=camera(T,'pais2',.5,.5,1.05+.14*suave(t/3.8),dx=18-10*t,dz=.10*t/3);c=T.c;motas(c,g,50,(255,226,140),a=.9);halo(c,W*.8,120,900,(255,220,130),.25);t>.6 and placa(c,'PAIS CIENTISTAS',470,930,120,t-.65,cor=VD,rot=-3,sem=5);t>1.95 and placa(c,'CASA: A FLORESTA',1390,930,120,t-2.0,rot=3,sem=6);vinheta(T.a,.4);corte(T,t,0,60,.1)
som(540.3,'placa',-2);som(541.65,'placa',-2)
@functools.lru_cache(400)
def _copa(q):
    rg=np.random.default_rng(int(q*10)%99991);R=rg.uniform(46,74);n=int(rg.integers(7,10));f0=rg.uniform(0,6);p=skia.Path();L=[]
    for i in range(n):a=f0+i*6.283/n;L.append((math.cos(a)*R*.62,math.sin(a)*R*.62,R*rg.uniform(.42,.54)))
    p.addCircle(0,0,R*.7)
    for x,y,r_ in L:p=une(p,oval(x,y,r_,r_))
    return p,R,L,int(rg.integers(0,4)),f0
def copa(c,x,y,q,g):
    '''copa de árvore vista de cima: sombra, folhagem em gomos e luz'''
    p,R,L,k,f0=_copa(q);A,B,D=(((34,122,58),(58,160,74),(110,204,96)),((26,104,64),(44,140,82),(92,190,112)),((60,134,40),(92,172,54),(156,214,88)),((22,92,52),(38,124,66),(78,170,92)))[k];c.save();c.translate(x+2.5*math.sin(g*1.3+q),y);c.save();c.translate(14,20);c.drawPath(p,tin((6,34,24),.45));c.restore();c.drawPath(p,tin(ESC,1,11));c.drawPath(p,tin(A));c.save();c.clipPath(p,True)
    for x_,y_,r_ in L:c.drawCircle(x_-r_*.16,y_-r_*.2,r_*.78,tin(B))
    c.drawCircle(-R*.1,-R*.12,R*.46,tin(B));q_=skia.Path()
    for i in range(9):a=f0+i*.7;d=R*(.25+.55*((i*37)%10)/10);u,v=math.cos(a)*d-R*.12,math.sin(a)*d-R*.16;q_.moveTo(u-R*.10,v+R*.05);q_.quadTo(u,v-R*.10,u+R*.10,v+R*.05)
    c.drawPath(q_,tin(D,1,6));c.restore();c.restore()
def c2_mapario(T,t,g):# riacho -> rio -> gente
    c=T.c;k1,k2,k3=suave(r(t,1.6,2.35)),suave(r(t,2.5,3.3)),r(t,3.45,3.9);c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(40,120,60),skia.Color(18,70,40)])));rg=np.random.default_rng(5);A=[(120,150),(300,240),(380,380),(560,430),(700,540)];B=[(700,540),(900,560),(1080,680),(1320,660),(1560,790)]
    pts=sorted([(float(rg.uniform(0,W)),float(rg.uniform(20,H+40))) for _ in range(210)],key=lambda q:q[1])
    def perto(x,y):return min(math.hypot(x-mix(p[0],q[0],s),y-mix(p[1],q[1],s)) for L in(A,B) for p,q in zip(L,L[1:]) for s in(0,.25,.5,.75,1))
    for L,k,w in((A,k1,34),(B,k2,96)):
        p=skia.Path();p.moveTo(*L[0]);[p.quadTo(L[i][0],L[i][1],(L[i][0]+L[i+1][0])/2,(L[i][1]+L[i+1][1])/2) for i in range(1,len(L)-1)];p.lineTo(*L[-1]);pm=skia.PathMeasure(p,False);s=skia.Path();pm.getSegment(0,pm.getLength()*k,s,True)
        if k>0:c.drawPath(s,tin(ESC,1,w+22));c.drawPath(s,tin((60,170,230),1,w));q=tin(BRA,.7,max(5,w*.10));q.setPathEffect(skia.DashPathEffect.Make([50,60],-g*160));c.drawPath(s,q)
    for x,y in pts:
        if perto(x,y)<112 or math.hypot(x-1640,y-800)<225:continue
        copa(c,x,y,x*.37+y*.11,g)
    if k3>0:
        for i,(x,y) in enumerate(((1600,700),(1740,770),(1680,880))):
            e=elast(t-3.45-i*.12,2.8,7);c.save();c.translate(x,y);c.scale(e,e);b=skia.Path();b.addRect(skia.Rect.MakeLTRB(-46,-30,46,44));tt=skia.Path();tt.addPoly([P2(-66,-28),P2(0,-86),P2(66,-28)],True);c.drawPath(une(b,tt),tin(ESC,1,18));c.drawPath(b,tin((250,230,190)));c.drawPath(tt,tin(VERM));c.drawRect(skia.Rect.MakeLTRB(-14,4,14,44),tin((110,66,40)));c.restore()
    t<1.6 and letreiro(c,'A REGRA DO PAI',W/2,560,190,t=t-.15,rot=-3,some=r(t,1.35,1.55));t>1.75 and placa(c,'RIACHO',560,200,130,t-1.8,cor=CIANO,rot=-3,sem=5);t>2.7 and placa(c,'RIO',1150,480,150,t-2.75,cor=(60,170,230),letra=BRA,rot=3,sem=6);t>3.6 and placa(c,'GENTE!',1580,560,130,t-3.6,rot=-4,sem=7);vinheta(T.a,.5);corte(T,t,0,60,.1)
som(543.65,'papel',-2);som(545.2,'riacho_',0);som(546.1,'riacho_',2);som(547.05,'pop',1);som(545.3,'placa',-4);som(546.2,'placa',-3)
def c2_apaga(T,t,g):apaga(T,t,g,'A',549.6-547.85,'verm','apaga2',reage=dict(te='aberta',td='aberta',mex=-165,mey=10,mer=-68,cote=.5,mdx=165,mdy=10,mdr=68,cotd=-.5),sem=52)
som(548.3,'selo',-3);som(549.6,'queima',0)
def c2_reclama(T,t,g):# ele tapa os ouvidos e deixa
    def at(c):
        for i,(x,y,w) in enumerate(((330,300,430),(1580,260,440),(300,620,360),(1640,640,380))):
            u=t-.25-i*.22
            if u>0:balao(c,x,y,w,150,(960+(-260 if x<960 else 260),560),u);[c.drawRoundRect(skia.Rect.MakeLTRB(x-w*.36,y-34+j*36,x-w*.36+w*(.72 if j==0 else .5),y-16+j*36),8,8,tin((150,140,180))) for j in(0,1)]
    fala(T,t,g,'roxo','reclama',[(0,dict(NEUTRO,te='aberta',td='aberta',mex=-150,mey=-40,mer=-20,cote=.4,mdx=150,mdy=-40,mdr=20,cotd=-.4)),(1.0,dict(mex=-92,mey=-190,mer=60,mdx=92,mdy=-190,mdr=-60,abe=.05,abd=.05,cy=16,crot=0,casq=.3,se=6,sd=6)),(1.62,dict(td='joia',mdx=170,mdy=-60,mdr=8,abd=1,abe=1,crot=8,pisca=1))],[(0,'y',-250)],e=1.0,atras=at,linhas=(('EU DEIXO.',W/2,985,170,AMAR,1.62,-2),),sem=53,dur=3)
for i in range(4):som(550.95+i*.22,'pop',-3+i*.5)
som(552.2,'baquinho',0)
BAL=[(.42,.55),(.52,.50),(.60,.58),(.48,.62),(.56,.66)]
def c2_balas(T,t,g):m=camera(T,'balas2',.5,.5,1.06+.12*suave(t/3),dx=12-8*t,dz=.08*t/2);c=T.c;motas(c,g,36,(220,255,190));t>.9 and placa(c,'TODA A COMIDA DELA',W/2,960,130,t-.95,rot=-2,sem=5);vinheta(T.a,.45);corte(T,t,0,60,.1)
som(554.4,'balinha',1);som(553.9,'placa',-2)
def c2_cobra(T,t,g):
    b1,b2=2.0,3.05;c=T.c
    if t<b1:m=camera(T,'cobra2',.42,.5,1.12+.10*t,dx=14-12*t,dz=.08*t);t>.35 and placa(c,'PÉ CALÇADO NA FRENTE',W/2,190,116,t-.4,cor=BRA,rot=-2,sem=6);vinheta(T.a,.5);corte(T,t,0,60,.1)
    elif t<b2:u=t-b1;m=camera(T,'cobra2',.66,.58,1.62+.10*u,dx=-10+12*u,dz=.07*u);vinheta(T.a,.6);corte(T,u,0,60,.1);t>b1+.1 and None
    else:u=t-b2;real(T,'cobrareal',u,2.,1,1.08,1.18,1.3);letreiro(c,'COBRAS',430,930,230,VERM,cor2=(170,10,40),t=u-.1,rot=-5)
som(556.3,'folha',0);som(557.1,'folha',-1);som(558.2,'passos_',-3);som(559.05,'susto_grave',-3)
def c2_acabou(T,t,g):# a conta dos dias, com ela de verdade andando no riacho
    real(T,'anda2',t,.4,1,1.04,1.10,2.7);c=T.c;n=max(0,5-int(max(0,t-.15)/.26))
    c.save();c.translate(1450,820);ficha(c,skia.Rect.MakeLTRB(-330,-110,330,110),(30,60,40),VD)
    for i in range(5):
        a=1 if i<n else .18;x=-232+i*116;co=(VERM,AMAR,CIANO,(120,220,110),(230,120,220))[i];c.save();c.translate(x,0);c.rotate(-18);q=skia.Path();q.addPoly([P2(-24,-12),P2(-52,-28),P2(-52,28),P2(-24,12)],True);q2=skia.Path();q2.addPoly([P2(24,-12),P2(52,-28),P2(52,28),P2(24,12)],True);cc=oval(0,0,30,26);u=une(q,q2,cc);c.drawPath(u,tin(ESC,a,12));c.drawPath(u,tin(co,a));c.drawPath(oval(-9,-9,9,6),tin(BRA,.8*a));c.restore()
    c.restore();n==0 and carimbo(c,'NADA',1450,815,t-1.5,-6,tam=110)
for i in range(5):som(560.4+i*.26,'balinha',-3)
som(561.75,'carimbo',-1)
def c2_dias(T,t,g):# 1 a 10 no real andando pelo rio
    b=1.7
    if t<b:real(T,'riachomata',t,1.,1,1.05,1.14,1.7,brilho=1.9);c=T.c;j=min(10,1+int(t/.13));folhinha(c,str(j),W/2,540,1.5,t+.2,sub='DIA',cor=(40,150,80),rot=-3)
    else:u=t-b;real(T,'rio1',u,1.0,1,1.04,1.10,2.3);c=T.c;q=T.a[...,:3];w=6*math.sin(u*2.4);abala(T.a,1.04,w,3*math.sin(u*3.1),1.2*math.sin(u*1.9));u>.3 and placa(T.c,'JÁ NEM FICAVA EM PÉ',W/2,950,116,u-.35,cor=BRA,rot=-2,sem=6)
for i in range(10):som(562.9+i*.13,'papel',-7+i*.3)
som(565.0,'placa',-3)
def c2_barco(T,t,g):
    k=suave(t/2.8);m=camera(T,'barcorio2',.5,.5,1.05+.14*k,dx=14-9*t,dz=.09*k);c=T.c;motas(c,g,50,(255,226,150),a=.9);halo(c,W*.5,H*.35,900,(255,220,140),.18+.05*math.sin(g*1.5));q=T.a[...,:3]
    if t>1.05:a=r(t,1.05,1.5);xx,yy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32));o=cv2.remap(q,xx+9*a*np.sin(yy*.012+g*2.2),yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);q[:]=o
    t<1.0 and t>.1 and letreiro(c,'UM BARCO?',W/2,190,190,BRA,t=t-.12,rot=-2);t>1.25 and letreiro(c,'IMAGINAÇÃO?',W/2,190,180,CIANO,t=t-1.3,rot=0);vinheta(T.a,.45);corte(T,t,0,60,.1)
som(566.8,'baquinho',-1);som(568.0,'baquinho',-2)
def c2_madeira(T,t,g):# a mão encosta; é de verdade
    m=camera(T,'madeira2',.5,.5,1.24-.10*sai(t/1.2),dx=8-4*t,dz=.06*t/2);c=T.c;motas(c,g,30,(255,226,150));halo(c,W*.7,H*.2,800,(255,220,140),.2);tq=1.35;t>tq and letreiro(c,'ERA DE VERDADE.',W/2,975,160,t=t-tq,rot=-2);vinheta(T.a,.5);corte(T,t,0,60,.1);abala(T.a,1,0,8*math.exp(-t*7))
som(569.85,'madeira_',2);som(570.95,'certo',-2)
def c2_donos(T,t,g):
    b=2.2;c=T.c
    if t<b:real(T,'barcoreal',t,.6,1,1.04,1.10,2.2);t>.15 and placa(c,'NO DIA SEGUINTE...',W/2,950,120,t-.2,cor=BRA,rot=-2,sem=5);return
    u=t-b;k=suave(u/2);m=camera(T,'homens2',.5,.5,1.05+.10*k,dx=14-10*u,dz=.08*k);c=T.c;chuva(c,g,90,8,a=.3);u>.35 and letreiro(c,'!!!',H2[0]*W,220,230,VERM,t=u-.4,rot=6);vinheta(T.a,.45);corte(T,u,0,60,.1)
H2=(.62,.3)
som(572.9,'motor_',-6);som(574.9,'baque',-1);som(575.25,'susto',1)
def c2_espirito(T,t,g):
    m=camera(T,'homens2',H2[0],H2[1]+.1,1.45+.08*t/3,dx=10*math.sin(t*.8),dz=.05);c=T.c;q=T.a[...,:3];k=suave(r(t,2.0,3.2));tinge(T,(120,190,230),.6*k);k>0 and halo(c,250,H*.6,700,(150,230,255),.45*k);k>0 and neveca(c,g,30,-60,10,a=.5*k,rmax=7);t<2.0 and placa(c,'LOIRA, SOZINHA, NO MEIO DO NADA',W/2,960,96,t-.1,cor=BRA,rot=-1.5,sem=5);t>2.95 and letreiro(c,'ESPÍRITO DAS ÁGUAS?',W/2,960,150,CIANO,t=t-3.0,rot=-2,passo=.02);vinheta(T.a,.55);corte(T,t,0,60,.1)
som(577.2,'placa',-3);som(579.95,'sinoso',0)
def c2_92(T,t,g):# 92 luzes; fica uma. Sem piada
    c=T.c;T.fundo((6,8,20));n=0;ta=1.75
    for l in range(6):
        for q in range(16):
            if n<92:
                x=W/2+(q-7.5)*96;y=230+l*110;alvo=(l==3 and q==9);a=lim((t-.02-n*.007)*6)*(1 if alvo else 1-r(t,ta+((n*37)%92)/92*.9,ta+.3+((n*37)%92)/92*.9));a+=.0;R=16+(10*r(t,ta+.9,ta+1.4) if alvo else 0);halo(c,x,y,R*3.4,(255,214,120),.55*a);c.drawCircle(x,y,R,tin((60,56,80),.5));c.drawCircle(x,y,R,tin((255,232,160),a));n+=1
    t<1.7 and letreiro(c,'92 PESSOAS',W/2,1000,150,BRA,t=t-.2,rot=0,fundo=None,some=r(t,1.5,1.7));t>2.7 and letreiro(c,'SÓ ELA VOLTOU.',W/2,1000,150,AMAR,t=t-2.7,rot=0,fundo=None);vinheta(T.a,.6)
def c2_pai(T,t,g):
    k=suave(t/4.5);m=camera(T,'pai2',.5,.46,1.06+.18*k,dx=12-7*t,dz=.09*k);c=T.c;motas(c,g,44,(255,226,150),a=.9);halo(c,W*.75,150,900,(255,214,130),.28);t<2.0 and t>.1 and placa(c,'11 DIAS DEPOIS',480,930,130,t-.15,cor=VD,rot=-3,sem=5);vinheta(T.a,.45);corte(T,t,0,60,.1)
som(586.0,'placa',-3)
def c2_mae(T,t,g):m=camera(T,'maos2',.5,.5,1.16-.06*t/2,dx=6,brilho=.62);c=T.c;vinheta(T.a,.9);t<.25 and escurece(T,1-t/.25);t>1.6 and escurece(T,.8*r(t,1.6,1.95))
def c2_bio(T,t,g):
    k=suave(t/2.8);m=camera(T,'bio2',.5,.5,1.05+.12*k,dx=18-12*t,dz=.10*k);c=T.c;motas(c,g,40,(255,236,170),a=.8);t>.6 and placa(c,'CIENTISTA, IGUAL AOS PAIS',W/2,955,116,t-.65,cor=VD,rot=-2,sem=6);vinheta(T.a,.4);corte(T,t,0,60,.1)
som(593.0,'placa',-2)
def c2_cuida(T,t,g):real(T,'anda1',t,.5,1,1.04,1.10,3.);t>.8 and placa(T.c,'ELA MESMA, NA FLORESTA',W/2,950,110,t-.85,cor=BRA,rot=-2,sem=5)
som(595.8,'placa',-4)
def c2_inferno(T,t,g):
    b=600.75-598.05
    if t<b:real(T,'copa3',t,1.,1,1.04,1.12,2.7,brilho=1.35);c=T.c;tinge(T,(255,170,120),.35);t>.95 and letreiro(c,'“INFERNO VERDE”',W/2,600,190,VERM,cor2=(170,10,40),t=t-1.0,rot=-3)
    else:u=t-b;k=suave(u/2.8);m=camera(T,'riacho2',.5,.5,1.05+.14*k,dx=14-8*u,dz=.10*k);c=T.c;motas(c,g,60,(230,255,190),a=.9);halo(c,W*.5,100,900,(255,246,190),.3);u>.55 and letreiro(c,'A ESCOLA DELA',W/2,960,190,VD,cor2=(30,150,70),t=u-.6,rot=-2);vinheta(T.a,.35);corte(T,u,0,60,.1)
som(599.05,'baquinho',1);som(601.35,'certo',-3)
def c2_ponte(T,t,g):# a mão na madeira escurece e vira a mão do começo
    k=suave(r(t,.15,.95));m=camera(T,'madeira2',.5,.5,1.10+.25*k,brilho=1-.75*k);tinge(T,(70,120,170),k);a=T.a[...,:3].copy()
    if k>.3:B=Tela();camera(B,'mao',.5,.5,1.06+.05*t);T.a[...,:3]=cv2.addWeighted(a,1-r(k,.3,1),B.a[...,:3],r(k,.3,1),0)
    c=T.c;bolhas(c,g,int(12*k)+1,10,130,a=.5*k,rmax=12);vinheta(T.a,.9)
som(604.0,'submerso',-1)
CENAS2=[(459.17,c2_titulo),(459.98,c2_natal),(463.0,c2_quem),(465.12,c2_formou),(466.85,c2_embarque),(468.9,c2_mapa),(471.2,c2_nuvem),(473.35,c2_cabine),(476.02,c2_asa),(477.45,c2_maos),(480.85,c2_silencio),(484.1,c2_semaviao),(487.1,c2_caindo),(491.85,c2_gira),(495.4,c2_preto),(497.45,c2_acorda),(500.1,c2_chao),(505.4,c2_como),(507.1,c2_girou),(510.5,c2_arvores),(512.7,c2_busca),(514.45,c2_fechada),(518.35,c2_opcoes),(530.45,c2_briga),(532.42,c2_regra),(537.42,c2_certa),(539.6,c2_pais),(543.35,c2_mapario),(547.85,c2_apaga),(550.55,c2_reclama),(552.85,c2_balas),(555.9,c2_cobra),(560.25,c2_acabou),(562.88,c2_dias),(566.55,c2_barco),(569.35,c2_madeira),(572.6,c2_donos),(576.95,c2_espirito),(581.75,c2_92),(585.6,c2_pai),(590.15,c2_mae),(592.15,c2_bio),(595.0,c2_cuida),(598.05,c2_inferno),(603.6,c2_ponte)]
