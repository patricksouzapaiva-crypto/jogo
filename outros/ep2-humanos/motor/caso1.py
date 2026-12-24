"""Caso 1: o rosto (475,50 a 567,45)."""
from extra import *
from extra import _k,_eco,_rosto,_tela_busca,_u_,_v_,_celulas
from caso2 import lente
def _gaveta(c,ab,txt='SÓ NO FINAL',dentro=None):
    """arquivo de aço; ab: 0 fechada, 1 aberta"""
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(44,30,92),skia.Color(14,8,34)])));metal(c,skia.Rect.MakeLTRB(270,-60,1650,H+60),(96,86,150),(52,42,100),20)
    for y0 in(-330,790):metal(c,skia.Rect.MakeLTRB(330,y0,1590,y0+480),(120,108,182),(74,62,132));puxador(c,960,y0+240,1.,'ARQUIVO MORTO' if y0>0 else 'CASOS')
    q=skia.Rect.MakeLTRB(330,200,1590,740);c.drawRoundRect(q,14,14,tin((8,5,18)))
    if ab>0:
        p=skia.Path();p.moveTo(350,212);p.lineTo(1570,212);p.lineTo(1650,212+300*ab);p.lineTo(270,212+300*ab);p.close();c.drawPath(p,tin((24,16,46)))
        for i in range(5):yy=226+i*30*ab;c.drawRect(skia.Rect.MakeLTRB(372-i*14*ab,yy,1548+i*14*ab,yy+14),tin((214-i*10,196-i*10,150)))
    if dentro:dentro()
    e=1+.16*ab;c.save();c.translate(960,470+250*ab);c.scale(e,e);metal(c,skia.Rect.MakeLTRB(-630,-270,630,270),(142,128,206),(84,70,148));puxador(c,0,30,1.35,txt);c.restore()
def c1_titulo(T,t,g):# 475.50 -> 477.05 a lente era de uma câmera de segurança
    V['107773'](T,1+t,z=1.05+.30*suave(r(t,.1,.7))+.05*t,cx=.5+.5*suave(r(t,.1,.7)),cy=.5,nit=.15);c=T.c;titulo(T,t-.12,1,'O ROSTO',AMAR,tam=250,x=1360) if t>.12 else None;lente(c,W/2,H/2,mix(300,1500,entra(r(t,0,.45))),1-r(t,.35,.5),g) if t<.5 else None
    p=int(t*2)%2;c.drawCircle(110,110,20,tin(VERM if p==0 else (90,20,30)));texto(c,'REC',190,126,48,BRA);vinheta(T.a,.55);abala(T.a,soco(t,.14,.07),*treme(t,.14,14))
som(475.64,'impacto',0)
KL=[(0,dict(NEUTRO,te='voce',mex=-60,mey=-20,mer=-10,cote=.4,vira=0,abe=1.2,abd=1.2)),(1.9,dict(te='punho',mex=-60,mey=130,mer=188,td='aponta',mdx=128,mdy=-150,mdr=6,cotd=-.4,crot=-6,se=-16)),(2.0,_k(mdx=112)),(2.18,_k(mdx=142)),(2.36,_k(mdx=112)),(2.54,_k(mdx=142)),(2.72,_k(mdx=112)),(2.9,_k(mdx=128)),(3.5,_k(pisca=1,boca=.4))]
def c1_lembra(T,t,g):# 477.05 -> 482.12 lembra daquele rosto? não volta o vídeo
    c=T.c
    if t<2.0:
        def foto():polaroid(c,'rosto',960,330-60*math.sin(math.pi*min(1,t*1.4)),.92,-7+3*math.sin(t*4));c.drawRect(skia.Rect.MakeLTRB(760,120,1160,540),tin(ESC,0))
        ab=.55+.12*math.sin(t*2);_gaveta(c,ab,dentro=None);c.save();c.clipRect(skia.Rect.MakeLTRB(330,-400,1590,212+300*ab+30));c.drawRect(skia.Rect.MakeXYWH(800,140+20*math.sin(t*3),330,420),tin(ESC));c.drawRect(skia.Rect.MakeXYWH(812,152+20*math.sin(t*3),306,400),tin(BRA));c.drawRect(skia.Rect.MakeXYWH(832,172+20*math.sin(t*3),266,300),tin((120,70,200)));letreiro(c,'?',965,430+20*math.sin(t*3),250,rot=0,t=9);c.restore();e=1+.16*ab;c.save();c.translate(960,470+250*ab);c.scale(e,e);metal(c,skia.Rect.MakeLTRB(-630,-270,630,270),(142,128,206),(84,70,148));puxador(c,0,30,1.35,'SÓ NO FINAL');c.restore()
        letreiro(c,'LEMBRA DO ROSTO?',W/2,150,150,t=t-.15,rot=-2);vinheta(T.a,.6);corte(T,t)
    else:
        u=t-2.;palco(T,g,'verm');desenha(c,ator('1lem',6,KL,semente=61)(t),440,1010,.95);X=1240
        if u<1.35:
            letreiro(c,'NÃO VOLTA',X,440,230,t=u-.02,rot=-4);letreiro(c,'O VÍDEO!',X,680,260,t=u-.45,rot=-4)
        else:
            c.save();c.translate(X,440);c.rotate(-3);q=skia.Rect.MakeLTRB(-470,-150,470,150);k=elast(u-1.38,2.6,7);c.scale(k,k);c.drawRoundRect(q.makeOutset(14,14),40,40,tin(ESC));c.drawRoundRect(q,30,30,tin((44,30,80)));[c.drawPath((lambda p:(p.moveTo(x,-70),p.lineTo(x-90,0),p.lineTo(x,70),p.close(),p)[4])(skia.Path()),tin(BRA)) for x in(-230,-130)];letreiro(c,'VOLTAR',150,48,150,BRA,rot=0,fundo=None,t=9);w=sai(r(u,1.75,1.95));c.drawLine(-440,-120,-440+880*w,-120+240*w,tin(ESC,1,50));c.drawLine(-440,-120,-440+880*w,-120+240*w,tin(VERM,1,28)) if w>0 else None;c.restore()
            letreiro(c,'PERDE O PONTO',X,820,200,t=u-1.6,rot=-3)
        vinheta(T.a,.4);corte(T,u)
som(477.15,'gaveta',-3);som(479.1,'estampa',-3);som(480.5,'pop',-5);som(480.95,'erro',-3)
def c1_londres(T,t,g):# 482.12 -> 487.55
    c=T.c
    if t<1.25:V['29162'](T,2+t,z=1.10+.04*t,cx=.5,cy=.5,nit=.2,cor=.15);letreiro(c,'LONDRES',W/2,H-200,240,t=t-.08,rot=-3);placa(c,'AGOSTO DE 2011',W/2,H-80,96,t-.65,sem=5,rot=-2);u=t
    elif t<2.45:u=t-1.25;V['riot1'](T,30.5+u*1.2,z=1.12+.05*u,cx=.5,cy=.5,nit=.2,cor=.1);credito(c,'LondonRiotsNews, 2011',9)
    elif t<4.15:
        u=t-2.45;m=camera(T,'londres',mix(.40,.50,suave(u/1.7)),.5,1.22,dx=14*math.sin(u-.8),dz=.04*u,brilho=1+.06*math.sin(t*23)+.04*math.sin(t*37))
        rg=np.random.default_rng(3)
        for i in range(46):# fagulhas do carro em chamas
            f=(t*rg.uniform(.25,.6)+rg.random())%1;x,y=m(CARRO[0]+rg.uniform(-.10,.12)+.05*math.sin(t*2+i)*f,CARRO[1]-.75*f);c.drawCircle(x,y,rg.uniform(2,6)*(1-f*.6),tin((255,int(210-110*f),50),1-f))
    else:u=t-4.15;V['riot1'](T,37.2+u*1.1,z=1.15+.05*u,cx=.5,cy=.5,nit=.2,cor=.1);credito(c,'LondonRiotsNews, 2011',9)
    vinheta(T.a,.5);corte(T,u)
CARRO=(.485,.60)
som(482.25,'estampa',-4);som(482.85,'placa',-7);som(484.6,'cacos_',-3);som(486.17,'fogo',-1)
def c1_horas(T,t,g):# 487.55 -> 490.2 200 mil horas
    m=camera(T,'monitores',.5,.42,1.10+.22*suave(t/2.7),dx=8*math.sin(t*.7),dz=.02*t/2.7,brilho=1+.05*math.sin(t*17));c=T.c;k=sai(r(t,.55,1.7));q=T.a[...,:3];q[:]=cv2.convertScaleAbs(q,alpha=1-.4*r(t,.4,.7))
    if t>.5:letreiro(c,f'{int(200000*k):,}'.replace(',','.'),W/2,600,330,t=t-.5,rot=-2,passo=.01,treme=4*(1-r(t,1.7,1.8)))
    if t>1.7:letreiro(c,'HORAS DE VÍDEO',W/2,810,160,BRA,t=t-1.7,rot=-2,passo=.014)
    vinheta(T.a,.6);corte(T,t);abala(T.a,soco(t,1.7,.06))
for i in range(11):som(488.1+i*.1,'clique',-7)
som(489.25,'baque',0)
def c1_programa(T,t,g):# 490.2 -> 496.25 o programa achou um
    ta=493.19-490.2;t1=495.53-490.2;m=camera(T,'computador',.5,.44,1.12+.16*suave(t/5),dx=16*math.sin(t),dz=.03*t,brilho=.96);c=T.c;_tela_busca(c,m,t,t-ta-.3);vinheta(T.a,.5)
    if t<1.2:placa(c,'O PROGRAMA PROCUROU...',W/2,H-90,92,t-.2,cor=(120,250,160),sem=5,rot=-1)
    if t>ta:placa(c,'E ACHOU...',430,H-110,120,t-ta-.05,sem=4,rot=-4) if t<t1-.05 else None
    if t>t1-.05:
        q=T.a[...,:3];q[:]=cv2.convertScaleAbs(q,alpha=.4);letreiro(c,'1',W/2,H/2+230,680,(120,250,160),(20,150,80),t=t-t1+.05,rot=0);u=t-t1
        if u>.15:placa(c,'SUSPEITO',W/2,H-80,110,u-.15,cor=(120,250,160),sem=6,rot=-2)
    corte(T,t)
for i in range(16):som(490.4+i*.18,'clique',-9)
som(493.5,'pop2',-3);som(495.5,'impacto',-2)
def c1_equipe(T,t,g):# 496.25 -> 502.1 policiais com um dom estranho
    e=suave(t/5.8);m=camera(T,'equipe',.5,mix(.55,.42,e),1.05+.13*e,dx=10*math.sin(t*.6-.6),dz=.03*e);c=T.c;td=497.93-496.25;tn=499.99-496.25
    if t<td-.1:placa(c,'AÍ CHAMARAM GENTE',W/2,H-90,110,t-.15,sem=5,rot=-2)
    elif t<tn-.05:letreiro(c,'UM DOM ESTRANHO',W/2,H-90,190,t=t-td-.35,rot=-3,passo=.018)
    else:letreiro(c,'NÃO ESQUECEM UM ROSTO',W/2,H-85,170,BRA,t=t-tn-.1,rot=-2,passo=.018)
    vinheta(T.a,.55);corte(T,t)
som(496.4,'placa',-6);som(498.35,'estampa',-5);som(500.1,'estampa',-5)
def _rostinho(c,x,y,e,cor,a=1.):c.drawCircle(x,y-22*e,26*e,tin(cor,a));p=skia.Path();p.addArc(skia.Rect.MakeLTRB(x-46*e,y+10*e,x+46*e,y+90*e),180,180);p.close();c.drawPath(p,tin(cor,a))
def c1_collins(T,t,g):# 502.1 -> 505.95 Gary Collins, sozinho, 180
    palco(T,g,'azul');c=T.c;tn=504.51-502.1
    n=int(180*sai(r(t,tn-.35,tn+.55)))
    for i in range(180):
        x=80+(i%20)*93;y=120+(i//20)*105
        if i<n:_rostinho(c,x,y,.92,AMAR,.95)
        else:_rostinho(c,x,y,.92,(20,36,96),.55)
    q=T.a[...,:3]
    if t<tn-.2:letreiro(c,'GARY COLLINS',W/2,560,260,t=t-.12,rot=-3);placa(c,'SOZINHO',W/2,720,120,t-1.35,cor=(240,232,250),sem=5,rot=-3)
    else:letreiro(c,str(max(1,n)),W/2,760,640,BRA,t=t-tn+.2,rot=-3)
    vinheta(T.a,.45);abala(T.a,soco(t,tn+.5,.06));corte(T,t)
som(502.3,'estampa',-3);som(503.45,'placa',-6);som(505.05,'baque',0)
for i in range(9):som(504.2+i*.09,'clique',-6)
def c1_olhos(T,t,g):# 505.95 -> 513.3 gorro, lenço, só os olhos
    e=suave(t/7.2);tg=507.95-505.95;tl=509.49-505.95;to=511.09-505.95;m=camera(T,'olhos',.5,.5,1.05+.30*e,dx=20*math.sin(t*.5),dz=.06*e);c=T.c;y=int((t*330)%(H+200))-100;c.drawRect(skia.Rect.MakeLTRB(0,y,W,y+70),tin((160,220,255),.07));p=int(t*2)%2;c.drawCircle(90,90,18,tin(VERM if p==0 else (90,20,30)));texto(c,'CÂMERA 07',250,106,46,BRA)
    if t<tg-.1:placa(c,'UM DOS PIORES',W/2,H-100,120,t-.25,cor=(255,120,100),sem=5,rot=-2)
    for ti,n,yy in((tg,'GORRO',210),(tl,'LENÇO',880)):
        if t>ti and t<to+1.7:placa(c,n,1560,yy,120,t-ti-.05,alvo=m(.66,.20 if yy<500 else .74),sem=4,rot=3)
    if t>to+.3:
        k=suave(r(t,to+.3,to+.75));y0,y1=m(.5,FENDA[0])[1],m(.5,FENDA[1])[1];c.drawRect(skia.Rect.MakeLTRB(0,0,W,y0*k),tin(ESC,.93));c.drawRect(skia.Rect.MakeLTRB(0,H-(H-y1)*k,W,H),tin(ESC,.93));
    if t>to+1.0:letreiro(c,'SÓ ISSO.',W/2,H-90,180,BRA,t=t-to-1.05,rot=0)
    vinheta(T.a,.55);corte(T,t)
FENDA=(.31,.565)
som(506.25,'placa',-6);som(508.05,'placa',-6);som(509.6,'placa',-6);som(512.2,'estampa',-6)
def c1_nome(T,t,g):# 513.3 -> 517.65 entrou, olhou, disse o nome
    m=camera(T,'monitores',.5,mix(.40,.34,suave(t/4)),1.50+.10*t/4,dx=8*math.sin(t*.6),dz=.02*t/4);c=T.c;to=515.37-513.3;td=516.68-513.3
    if t<to:placa(c,'ENTROU NA SALA',W/2,H-100,110,t-.45,sem=6,rot=-2)
    elif t<td:
        d=int((t-to)/.35);letreiro(c,'OLHOU...',W/2,H-90,200,BRA,t=t-to-.02,rot=-2)
    else:balao(c,1540,170,680,220,(1200,335),t-td);letreiro(c,'JÁ SEI QUEM É!',1540,210,112,VERM,(170,10,40),t=t-td-.12,rot=-2,fundo=None,borda=BRA,passo=.014)
    vinheta(T.a,.5);corte(T,t)
som(513.45,'porta_',-2);som(513.95,'placa',-7);som(515.5,'estampa',-6);som(516.7,'pop',-2)
def c1_encontro(T,t,g):# 517.65 -> 523.85 um encontro rápido, seis anos antes
    ts=522.32-517.65;e=suave(t/6);m=camera(T,'encontro',mix(.45,.53,e),.5,1.18-.06*e,dx=10*math.sin(t*.45-.7),dz=.02*e);c=T.c;q=T.a[...,:3];q[:]=np.clip(q.astype(np.float32)@np.float32([[.52,.40,.30],[.36,.48,.30],[.12,.12,.40]]),0,255).astype(np.uint8)
    if 1.0<t<2.9:placa(c,'A ÚLTIMA VEZ',W/2,H-90,110,t-1.05,cor=(240,232,250),sem=5,rot=-2)
    elif 2.9<t<ts-.1:placa(c,'UM ENCONTRO RÁPIDO',W/2,H-90,110,t-2.95,sem=6,rot=-2)
    elif t>=ts-.05:
        q[:]=cv2.convertScaleAbs(q,alpha=.55);letreiro(c,'6 ANOS ANTES',W/2,H/2+90,330,t=t-ts,rot=-3,passo=.03)
    vinheta(T.a,.6);corte(T,t,0,50);abala(T.a,soco(t,ts+.05,.06))
som(518.75,'placa',-7);som(520.7,'placa',-7);som(522.35,'impacto',-2)
KQ=[(0,dict(PENSA,luz=.1,lampy=0,vira=.4,ox=.7,oy=-.7)),(2.0,dict(te='segura',mex=-30,mey=-10,mer=-10,cote=.4,td='punho',mdx=60,mdy=130,mdr=172,vira=-.1,ox=-.4,oy=.7,abe=1.2,abd=1.2,crot=-6)),(3.55,_k(ox=.6,oy=.6,vira=.5,crot=8,boca=.4,se=-14,sd=6)),(4.3,_k(pisca=1,boch=.6,boca=0))]
def c1_mercado(T,t,g):# 523.85 -> 528.75 a lista do mercado ele precisa anotar
    palco(T,g,'roxo');c=T.c;tl=526.10-523.85;ta=527.28-523.85;P=ator('1merc',6,KQ,semente=62)(t);o=desenha(c,P,430,1010,.95)
    if t<tl-.1:letreiro(c,'MEMÓRIA PRA TUDO?',1240,560,150,t=t-.6,rot=-3);_xis2(c,1240,520,r(t,1.5,1.8)) if t>1.5 else None
    else:
        u=t-tl+.1;k=elast(u,2.4,6);c.save();c.translate(1190,540);c.scale(k,k);c.rotate(3);q=skia.Rect.MakeLTRB(-330,-420,330,420);c.drawRect(q.makeOffset(16,20),tin(ESC,.6));c.drawRect(q.makeOutset(11,11),tin(ESC));c.drawRect(q,tin((255,252,236)));[c.drawLine(-290,-230+i*96,290,-230+i*96,tin((150,180,230),1,4)) for i in range(7)];letreiro(c,'MERCADO',0,-290,120,rot=0,t=9)
        for i,(n,ti) in enumerate((('OVO',.15),('PÃO',.4),('...',.7),('?',1.0))):
            if u>ti:texto(c,n,-150,-245+(i+1)*96,92,ESC,'Bangers')
        c.restore()
        if t>ta:placa(c,'PRECISA ANOTAR',1190,970,110,t-ta-.2,cor=(240,232,250),sem=5,rot=-3)
        # um ovo só, na mão dele
        x,y=o['mao0'];c.drawPath(oval(x+6,y-54,42,56),tin(ESC));c.drawPath(oval(x+6,y-54,33,47),tin((255,240,220)));c.drawPath(oval(x-4,y-72,9,14,20),tin(BRA))
    vinheta(T.a,.4);corte(T,t)
def _xis2(c,x,y,k):
    for q,(a,b) in enumerate((((-1,-1),(1,1)),((1,-1),(-1,1)))):
        u=sai(lim(k*2-q))
        if u>0:[c.drawLine(x+a[0]*430,y+a[1]*170,x+mix(a[0],b[0],u)*430,y+mix(a[1],b[1],u)*170,tin(co,1,w)) for w,co in((54,ESC),(30,VERM))]
som(524.45,'placa',-6);som(525.4,'risca',-4);som(526.05,'papel',-2);som(527.55,'placa',-6)
def c1_super(T,t,g):# 528.75 -> 531.85
    camera(T,'herois',.5,.5,1.04+.10*suave(t/3),dx=22*math.sin(t*.7),dz=.09*t/3);c=T.c;0;letreiro(c,'SUPER-',W/2,390,300,t=t-1.05,rot=-4);letreiro(c,'RECONHECEDORES',W/2,640,230,t=t-1.35,rot=-4,passo=.02);vinheta(T.a,.5);corte(T,t);abala(T.a,soco(t,1.1,.06))
som(529.85,'impacto',-3)
def c1_cem(T,t,g):# 531.85 -> 536.85 uma ou duas em cada cem; será que é você?
    palco(T,g,'azul');c=T.c;ti=533.0-531.85;tv=535.85-531.85
    for i in range(100):
        x=230+(i%20)*77;y=300+(i//20)*150;u=t-.05-(i%20)*.02-(i//20)*.03
        if u<=0:continue
        k=elast(u,3,9);on=(i==47 and t>ti) or (i==72 and t>ti+.45);e=1.05*k*(1.45+.08*math.sin(t*9) if on else 1)
        if on:c.drawCircle(x,y,120,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(x,y),120,[skia.Color(255,226,90,230),skia.Color(255,206,20,0)])));_rostinho(c,x,y,e*1.18,ESC)
        _rostinho(c,x,y,e,AMAR if on else (150,170,220))
    if t<tv-.1:letreiro(c,'1 OU 2 EM CADA 100',W/2,180,170,t=t-1.15,rot=-2,passo=.018)
    else:q=T.a[...,:3];q[:]=cv2.convertScaleAbs(q,alpha=.5);letreiro(c,'SERÁ VOCÊ?',W/2,H/2+90,330,t=t-tv+.02,rot=-4)
    vinheta(T.a,.4);corte(T,t)
som(531.95,'pop2',-6);som(533.0,'lampada',-6);som(533.45,'lampada',-7);som(535.88,'estampa',-2)
def _face(n,cache={}):
    if n not in cache:
        a=np.asarray(img(f'r{n}'));h,w=a.shape[:2]
        if n==7:# mesmo fundo dos outros, para não entregar a resposta
            x=int(w*.505-h*.5);a=cv2.resize(a[:,x:x+h],(640,640),interpolation=cv2.INTER_AREA);m=np.zeros((642,642),np.uint8)
            for p in((3,3),(636,3),(3,300),(636,300)):cv2.floodFill(a.copy(),m,p,0,(5,5,5),(5,5,5),4|(255<<8)|cv2.FLOODFILL_MASK_ONLY)
            m=cv2.morphologyEx(m[1:-1,1:-1],cv2.MORPH_CLOSE,np.ones((5,5)));m=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3))),(0,0),1.1)[...,None]/255.
            yy,xx=np.mgrid[0:640,0:640]/640.;f=np.clip(1.12-.34*xx-.14*yy,0,2)[...,None]*np.float32([88,38,92]);a=(a*(1-m)+f*m).clip(0,255).astype(np.uint8)
        else:d=int(h*.85);x=(w-d)//2;y=int(h*.068);a=a[y:y+d,x:x+d]
        cache[n]=skia.Image.fromarray(np.ascontiguousarray(np.dstack([cv2.resize(a,(640,640),interpolation=cv2.INTER_AREA),np.full((640,640),255,np.uint8)])))
    return cache[n]
def _painel(c,t,entra_=None,foco=None,k=0.):
    """12 rostos numerados, 6 por fila"""
    e=290;gx=318;gy=404;x0=W/2-gx*2.5;y0=235
    for i in range(12):
        u=9 if entra_ is None else entra_-i*.07
        if u<=0:continue
        x=x0+(i%6)*gx;y=y0+(i//6)*gy;s=elast(u,2.8,8);a=0 if foco is None or i+1==foco else .74*k;c.save();c.translate(x,y);c.scale(s,s);q=skia.Rect.MakeLTRB(-e/2,-e/2,e/2,e/2);c.drawRoundRect(q.makeOutset(13,13),22,22,tin(ESC));c.drawRoundRect(q.makeOutset(6,6),16,16,tin(AMAR if foco==i+1 else BRA));c.drawImageRect(_face(i+1),q,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear));c.drawRoundRect(q.makeOutset(6,6),16,16,tin((22,10,48),a));c.drawCircle(-e/2+20,e/2-6,44,tin(ESC));c.drawCircle(-e/2+20,e/2-6,36,tin(AMAR if foco in(None,i+1) else (150,150,170)));texto(c,str(i+1),-e/2+20,e/2+13,54,ESC,'Bangers');c.restore()
def c1_doze(T,t,g):# 536.85 -> 547.0 doze pessoas; uma é o rosto do começo
    palco(T,g,'roxo');c=T.c;_painel(c,t,t-.05);tu=540.34-536.85;td=543.37-536.85;tf=544.72-536.85
    if t<tu-.1:
        for i,(n,ti) in enumerate((('GORRO',538.03),('LENÇO',538.75),('ÓCULOS',539.4))):placa(c,n,480+i*480,H-60,86,t-(ti-536.85),sem=4+i,rot=-2)
    elif t<td-.05:placa(c,'UMA É O ROSTO DO COMEÇO DO VÍDEO',W/2,H-60,88,t-tu,sem=6,rot=-1)
    elif t<tf-.05:letreiro(c,'10 SEGUNDOS',W/2,H-30,170,t=t-td,rot=-2)
    else:placa(c,'FALA O NÚMERO EM VOZ ALTA!',W/2,H-60,96,t-tf-.1,sem=5,rot=-1)
    vinheta(T.a,.3);corte(T,t)
for i in range(12):som(536.92+i*.07,'pop2',-6)
for x in(538.03,538.75,539.4,540.4):som(x,'placa',-7)
som(543.4,'estampa',-4)
def c1_dez(T,t,g):# 547.0 -> 556.5 dez segundos no relógio
    palco(T,g,'roxo');c=T.c;_painel(c,t);res=max(.01,9.5-t);k=res/9.5;q=skia.Rect.MakeLTRB(120,H-86,W-240,H-36);c.drawRoundRect(q.makeOutset(11,11),36,36,tin(ESC));c.drawRoundRect(q,25,25,tin((44,30,80)));c.save();c.clipRect(skia.Rect.MakeLTRB(0,0,q.left()+(q.width())*k,H));c.drawRoundRect(q,25,25,tin(AMAR if res>3.2 else VERM));c.restore();letreiro(c,str(min(10,int(res/.95)+1)),W-120,H-14,190,AMAR if res>3.2 else (255,120,90),rot=0,t=1-(res/.95)%1);vinheta(T.a,.3)
    if res<3.2:pisca_(T,1-(res/.95)%1,.18,.2,VERM)
for i in range(10):som(547.0+i*.95,'tique',2 if i<7 else 5)
def _tira(T,t,tg,tl,z=1.12,dx=0):
    """o rosto 7 em tela cheia; tg: hora em que o gorro voa; tl: hora em que o lenço cai"""
    b=np.asarray(img('rosto'));a=np.asarray(img('r7'));h,w=b.shape[:2]
    if a.shape!=b.shape:a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)
    mg,ml=_masc();u,v=t-tg,t-tl;o=a.astype(np.float32)
    if u>0:o=o*(1-mg)+b*mg
    if v>0:o=o*(1-ml)+b*ml;kf=r(v,0,.35);o=o*(1-kf)+b*kf
    for f,mk,s in((u,mg,-1),(v,ml,1)):# a peça solta voa
        if 0<f<.55:M=cv2.getRotationMatrix2D((w*.5,h*(.2 if s<0 else .8)),s*70*f,1+f*.4);M[1,2]+=s*h*2.2*f*f+s*h*.35*f;M[0,2]+=w*.28*f;pa=cv2.warpAffine(a,M,(w,h));pm=cv2.warpAffine(mk[...,0],M,(w,h))[...,None];o=o*(1-pm)+pa*pm
    s_=max(W/w,H/h)*z;M=np.float32([[s_,0,W/2-w*.505*s_+dx],[0,s_,H/2-h*.47*s_]]);T.a[...,:3]=cv2.warpAffine(np.clip(o,0,255).astype(np.uint8),M,(W,H),flags=cv2.INTER_AREA if s_<1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);T.a[...,3]=255
def _masc(cache={}):
    if not cache:
        b=np.asarray(img('rosto')).astype(np.float32);a=np.asarray(img('r7'));h,w=b.shape[:2]
        if a.shape!=b.shape:a=cv2.resize(a,(w,h))
        d=cv2.GaussianBlur(np.abs(a.astype(np.float32)-b).max(2),(0,0),6);k=(d>26).astype(np.uint8);k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((41,41)));k=cv2.dilate(k,np.ones((15,15)));corte_=int(h*CORTE);sup=k.copy();sup[corte_:]=0;inf=k.copy();inf[:corte_]=0
        cache['m']=tuple(cv2.GaussianBlur(q.astype(np.float32),(0,0),5)[...,None] for q in(sup,inf))
    return cache['m']
CORTE=.48
def c1_sete(T,t,g):# 556.5 -> 564.35 é o sete... tira o gorro, tira o lenço
    ts=557.0-556.5;tz=558.3-556.5;tg=560.95-556.5;tl=562.0-556.5;te=562.89-556.5;c=T.c
    if t<tz:
        palco(T,g,'roxo');k=sai(r(t,.25,.6));_painel(c,t,None,7,k)
        if t>.35:letreiro(c,'É O 7!',W/2+240,H/2+430,300,t=t-ts+.15,rot=-4)
        z=1+2.6*entra(r(t,tz-.45,tz));x,y=W/2-318*2.5,235+404;M=np.float32([[z,0,W/2-x*z+(x-W/2)*(1-(z-1)/2.6)],[0,z,H/2-y*z+(y-H/2)*(1-(z-1)/2.6)]])
        vinheta(T.a,.3)
        if z>1.001:T.a[...]=cv2.warpAffine(T.a,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
        abala(T.a,soco(t,ts-.1,.07),*treme(t,ts-.1,14))
    else:
        u=t-tz;_tira(T,t,tg,tl,1.10+.04*u/6)
        if .3<u<tg-tz-.1:placa(c,'OLHA DE NOVO',W/2,H-90,120,u-1.2,sem=5,rot=-2)
        if tg<t<tl-.1:placa(c,'SEM O GORRO',W/2,H-90,110,t-tg-.05,sem=6,rot=-2)
        if tl<t<te-.05:placa(c,'SEM O LENÇO',W/2,H-90,110,t-tl-.05,sem=7,rot=-2)
        if t>te:letreiro(c,'ERA ELE!',W/2,H-80,270,t=t-te,rot=-3)
        vinheta(T.a,.5);pisca_(T,t-tg,.35);pisca_(T,t-tl,.35);pisca_(T,u,.5)
        if t>te:abala(T.a,soco(t,te,.07),*treme(t,te,12))
som(556.85,'impacto',0);som(558.0,'desliza',-6);som(559.7,'placa',-7);som(560.95,'pano',1);som(562.0,'pano',1);som(562.9,'impacto',0)
KW=[(0,dict(NEUTRO,te='voce',mex=-60,mey=-20,mer=-10,cote=.4,abe=1.2,abd=1.2)),(.95,dict(te='joia',td='joia',mex=-125,mey=-40,mer=-12,mdx=125,mdy=-40,mdr=12,cote=.4,cotd=-.4,luz=1,lampy=-90,pisca=1,boca=.5))]
def c1_acertou(T,t,g):# 564.35 -> 566.4 marca o último ponto
    palco(T,g,'azul');c=T.c;desenha(c,ator('1ace',3,KW,[(.95,'y',-800)],semente=63)(t),470,1010,.95);casinha(c,1280,520,2.6,'rosto','ROSTO',marcado=max(0,t-1.0),corda=560,giro=math.sin(t*4)*5*math.exp(-t));letreiro(c,'ACERTOU?',1280,960,180,t=t-.08,rot=-3) if t<.95 else placa(c,'+1 PONTO',1280,950,130,t-1.05,sem=5,rot=-3);vinheta(T.a,.4);corte(T,t)
som(564.5,'pop',-4);som(565.35,'estampa',-1);som(565.4,'lampada',-6)
def c1_gaveta(T,t,g):# 566.4 -> 567.45 a gaveta fecha de novo: caso encerrado
    c=T.c;ab=.7*(1-entra(r(t,.12,.5)));_gaveta(c,ab,'RESOLVIDO');vinheta(T.a,.65);abala(T.a,soco(t,.5,.05),*treme(t,.5,22,.3));corte(T,t)
som(566.55,'gaveta',0);som(566.9,'baque',2);som(566.95,'trinco',0)
CENAS1=[(475.50,c1_titulo),(477.05,c1_lembra),(482.12,c1_londres),(487.55,c1_horas),(490.2,c1_programa),(496.25,c1_equipe),(502.1,c1_collins),(505.95,c1_olhos),(513.3,c1_nome),(517.65,c1_encontro),(523.85,c1_mercado),(528.75,c1_super),(531.85,c1_cem),(536.85,c1_doze),(547.0,c1_dez),(556.5,c1_sete),(564.35,c1_acertou),(566.4,c1_gaveta)]
