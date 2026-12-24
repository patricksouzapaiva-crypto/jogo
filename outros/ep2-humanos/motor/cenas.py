"""Cenas da amostra (abertura + O fôlego). Cada cena: (início, função(T, t local, g global)). Os sons ficam em SONS, ao lado das cenas."""
from pecas import *
SONS=[]
def som(g,nome,v=0.,**k):SONS.append((round(g,3),nome,v,k))
VOZ=json.load(open('/tmp/claude-0/outros/ep2-humanos/voz.json'))
ATOR={}
def ator(nome,*a,**k):
    if nome not in ATOR:ATOR[nome]=Ator(*a,**k)
    return ATOR[nome]
V={n:Video(f'/dev/shm/ep2/v/{n}.mp4') for n in('161946','47414','42207','26799','364463','b72','b822','b1300','b2950','b226','b2738')};V['cna']=Video('/dev/shm/ep2/v/cna.webm');V['kish']=Video('/dev/shm/ep2/v/kish.mp4')
SH='Superhumans, Movistar+ (RTHK)';CNA='CNA Insider, Aerial Malaysia'
R=dict(z=1.32,cx=.25,cy=.35,nit=.55,cor=.18)# documentário: enquadra mais perto, com um pouco de nitidez e cor
def soco(t,t0,f=.05,d=.35):return 1+f*(1-sai(r(t,t0,t0+d))) if t>=t0 else 1.
def treme(t,t0,a=14,d=.45):
    u=t-t0
    if u<0 or u>d:return 0,0
    k=a*(1-u/d)**2;return math.sin(u*70)*k,math.cos(u*83)*k*.7
def mira(c,t,pad=70,l=90,cor=AMAR):# cantos de câmera
    k=sai(r(t,.0,.4));p=pad+(1-k)*120
    for x,y,a,b in((p,p,1,1),(W-p,p,-1,1),(p,H-p,1,-1),(W-p,H-p,-1,-1)):
        q=skia.Path();q.moveTo(x+a*l,y);q.lineTo(x,y);q.lineTo(x,y+b*l);c.drawPath(q,tin(ESC,.8*k,16));c.drawPath(q,tin(cor,k,7))
# ======================================================================= ABERTURA
def _rosto(T,t,brilho=1.):
    z=1.02+.13*suave(t/9.2);m=camera(T,'rosto',.5,.47,z,dx=22*math.sin(t*.55),dy=7*math.sin(t*.9),dz=.10*suave(t/9),brilho=brilho);c=T.c
    # piscada desenhada (3 quadros)
    for tp in(1.55,4.55,6.75):
        if 0<=t-tp<.13:
            for ex,ey in((451,228),(583,224)):
                a=m((ex-6)/1024-.0,ey/576);s=z*W/1024;x,y=a;x+=6*s
                p=skia.Path();p.moveTo(x-37*s,y+3*s);p.cubicTo(x-20*s,y-17*s,x+22*s,y-17*s,x+37*s,y+1*s);p.cubicTo(x+20*s,y+14*s,x-18*s,y+15*s,x-37*s,y+3*s);p.close();c.drawPath(p,tin((206,134,92)));c.drawPath(p,tin((206,134,92),1,3*s))
                c.drawPath(seg((x-36*s,y+3*s),(x,y+16*s),(x+37*s,y+1*s)),tin(ESC,1,4.2*s));c.drawPath(seg((x-34*s,y-9*s),(x,y-19*s),(x+34*s,y-11*s)),tin((120,62,40),.8,1.6*s))
def c_rosto(T,t,g):
    _rosto(T,t);vinheta(T.a,.7);c=T.c;mira(c,t-.15)
    if t<2.9:placa(c,'OLHA BEM!',330,300,96,t-.05,rot=-6,sem=4)
    u=t-3.0
    if u>=0:
        n=5-int(u);f=u%1
        if n>0:
            x,y,R=1625,285,150;k=1+.18*(1-sai(f/.25));c.save();c.translate(x,y);c.scale(k,k);c.drawCircle(6,10,R*1.05,tin(ESC,.5));c.drawCircle(0,0,R,tin(ESC));c.drawArc(skia.Rect.MakeLTRB(-R*.86,-R*.86,R*.86,R*.86),-90,360*(1-f),False,tin(AMAR if n>2 else VERM,1,20));letreiro(c,str(n),-4,64,190,AMAR if n>2 else (255,120,90),rot=0,t=9,fundo=None);c.restore()
            placa(c,'DECORE',330,300,96,min(u+.1,9),rot=-6,sem=4)
for i in range(5):som(3.0+i,'tique',0)
som(.05,'placa',-6);som(8.28,'camera',0)
def c_arquivo(T,t,g):
    c=T.c;d0=t  # t=0 em 8.0
    if t<.28:_rosto(T,8+t);vinheta(T.a,.7);return
    u=t-.28
    # armário
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(44,30,92),skia.Color(14,8,34)])))
    ab=1-suave(r(u,1.55,1.98));bat=u-1.98
    metal(c,skia.Rect.MakeLTRB(270,-60,1650,H+60),(96,86,150),(52,42,100),20)
    for y0 in(-330,790):
        metal(c,skia.Rect.MakeLTRB(330,y0,1590,y0+480),(120,108,182),(74,62,132));puxador(c,960,y0+240,1.,'ARQUIVO MORTO' if y0>0 else 'CASOS')
    # boca da gaveta
    q=skia.Rect.MakeLTRB(330,200,1590,740);c.drawRoundRect(q,14,14,tin((8,5,18)));c.save();c.clipRect(q.makeOffset(0,0) if ab<.02 else skia.Rect.MakeLTRB(330,-400,1590,900))
    if ab>0:
        p=skia.Path();p.moveTo(350,212);p.lineTo(1570,212);p.lineTo(1650,212+300*ab);p.lineTo(270,212+300*ab);p.close();c.drawPath(p,tin((24,16,46)))
        for i in range(5):yy=226+i*30*ab;c.drawRect(skia.Rect.MakeLTRB(372-i*14*ab,yy,1548+i*14*ab,yy+14),tin((214-i*10,196-i*10,150)))
    # foto: congela, encolhe e cai lá dentro
    if ab>.02:
        k=suave(r(u,.0,.5));ca=entra(r(u,.85,1.35));x=mix(960,960,k);y=mix(540,300,k)-60*math.sin(math.pi*r(u,.6,.95))+ca*640;e=mix(1.95,.92,k)*(1-.1*ca)
        polaroid(c,'rosto',x,y,e,mix(0,-7,k)+ca*16)
    c.restore()
    # frente da gaveta
    e=1+.16*ab;cy=470+250*ab;c.save();c.translate(960,cy);c.scale(e,e);metal(c,skia.Rect.MakeLTRB(-630,-270,630,270),(142,128,206),(84,70,148));puxador(c,0,30,1.35,'SÓ NO FINAL');c.restore()
    if bat>0:
        c.save();k=sai(r(bat,0,.2));raios(c,960,470,20,AMAR,.5*(1-r(bat,0,.35)),0,1500,520+300*k);c.restore()
    vinheta(T.a,.7);x,y=treme(u,1.98,26,.4);abala(T.a,1+.05*suave(r(u,0,2)),x,y)
    if u<.12:flash(T.a,1-u/.12)
som(9.13,'papel',-4);som(8.28+1.55,'gaveta',0);som(8.28+1.96,'baque',2);som(8.28+2.02,'trinco',0)
def c_multidao(T,t,g):
    z=1.5;px=.30+.40*suave(t/3.2);m=camera(T,'multidao',px,.5,z,dx=-60+130*suave(t/3.2),dz=.10*t/3,brilho=.55)
    # lupa que procura
    c=T.c;tt=t*1.0;x=W*(.5+.27*math.sin(tt*1.9-.9));y=H*(.44+.14*math.sin(tt*2.7));R=215
    B=Tela();camera(B,'multidao',px,.5,z,dx=-60+130*suave(t/3.2),dz=.10*t/3,brilho=1.12);M=cv2.getRotationMatrix2D((x,y),0,1.45);o=cv2.warpAffine(B.a[...,:3],M,(W,H));mk=np.zeros((H,W),np.uint8);cv2.circle(mk,(int(x),int(y)),R,255,-1,cv2.LINE_AA);T.a[...,:3][mk>127]=o[mk>127]
    c.save();c.translate(x,y);c.drawLine(R*.76,R*.76,R*1.72,R*1.72,tin(ESC,1,74));c.drawLine(R*.8,R*.8,R*1.7,R*1.7,tin(AMAR,1,50));c.drawCircle(0,0,R+4,tin(ESC,1,44));c.drawCircle(0,0,R+4,tin((238,232,250),1,24));c.drawArc(skia.Rect.MakeLTRB(-R*.8,-R*.8,R*.8,R*.8),200,50,False,tin(BRA,.7,14));c.restore()
    if t>1.4:letreiro(c,'CADÊ ELE?',W/2,H-90,150,t=t-1.4)
    vinheta(T.a,.6)
    if t<.16:borrao(T.a,90*(1-t/.16))
som(10.98,'pop',-6);som(12.45,'estampa',-4)
def c_monitores(T,t,g):
    e=suave(r(t,0,6));m=camera(T,'monitores',.5,.42,1.02+.34*e,dx=34*math.sin(t*.5),dz=.22*e,brilho=1+.05*math.sin(t*17)*(1 if int(t*9)%7==0 else 0));c=T.c
    if 1.15<t<3.7:placa(c,'LONDRES',360,900,100,t-1.15,sem=6,rot=-5)
    u=t-(17.6-14.05)
    if u>0:
        k=sai(r(u,.25,1.35));n=int(180*k);a=T.a;q=a[...,:3];q[:]=cv2.convertScaleAbs(q,alpha=1-.45*r(u,0,.3));letreiro(c,str(n),W/2,640,470,t=u,passo=.02,treme=5*(1-r(u,1.3,1.4)));fk=soco(u,1.35,.10)
        if u>1.35:letreiro(c,'SUSPEITOS RECONHECIDOS',W/2,820,120,BRA,t=u-1.35,passo=.012);abala(a,fk,*treme(u,1.35,16))
    vinheta(T.a,.6)
    if t<.16:borrao(T.a,90*(1-t/.16))
for i in range(11):som(17.85+i*.1,'clique',-8)
som(18.95,'baque',1)
def _tela_busca(c,m,t,u):
    """tela verde do computador passando rostos, um por um"""
    x0,y0=m(.352,.222);x1,y1=m(.652,.60);w,h=(x1-x0)/6,(y1-y0-70)/3;V_,VC=(60,220,90),(150,255,160);sel=int(t*13)%18 if u<0 else 7
    c.save();c.clipRect(skia.Rect.MakeLTRB(x0,y0,x1,y1));texto(c,'PROCURANDO'+'.'*(1+int(t*5)%3) if u<0 else '1 ACHADO',(x0+x1)/2,y0+44,40,VC)
    for i in range(18):
        x=x0+(i%6+.5)*w;y=y0+70+(i//6+.5)*h;on=i==sel;cor=VC if on else V_;a=1. if on else (.55 if u<0 else .25);k=1.10 if on else 1
        r_=skia.Rect.MakeXYWH(x-w*.41*k,y-h*.43*k,w*.82*k,h*.86*k);c.drawRect(r_,tin((6,60,22),.9));c.drawRect(r_,tin(cor,a,7 if on else 3));c.drawCircle(x,y-h*.10,h*.17,tin(cor,a));p=skia.Path();p.addArc(skia.Rect.MakeLTRB(x-h*.31,y+h*.12,x+h*.31,y+h*.72),180,180);c.drawPath(p,tin(cor,a))
        if u<0 and i<sel:c.drawLine(x-w*.2,y-h*.2,x+w*.2,y+h*.2,tin((230,70,60),.8,5));c.drawLine(x+w*.2,y-h*.2,x-w*.2,y+h*.2,tin((230,70,60),.8,5))
    yy=y0+(t*420)%(y1-y0);c.drawRect(skia.Rect.MakeLTRB(x0,yy,x1,yy+5),tin(VC,.35));c.restore()
def c_computador(T,t,g):# 19.75
    m=camera(T,'computador',.5,.44,1.10+.10*suave(t/2.6),dx=16*math.sin(t),dz=.05*t,brilho=.96);c=T.c;u=t-(21.28-19.75);_tela_busca(c,m,t,u);vinheta(T.a,.5)
    if u>0:
        q=T.a[...,:3];q[:]=cv2.convertScaleAbs(q,alpha=1-.55*r(u,0,.2));letreiro(c,'180',560,640,330,t=9);letreiro(c,'X',960,600,170,BRA,t=u,rot=0);letreiro(c,'1',1330,640,330,(255,120,90),t=u-.12,treme=3)
        texto(c,'o policial',560,760,56,BRA);texto(c,'o computador',1330,760,56,BRA,a=r(u,.1,.3))
        desenha(c,ator('pc',2,[(0,dict(NEUTRO,luz=0,vira=-.6,ox=-.9,oy=-.6,crot=-4)),(.35,dict(se=-14,sad=10,crot=-12,cy=10,oy=-.3))],[(.0,'y',-300)],semente=4)(u),1700,1030,.50)
for k in range(6):som(19.9+k*.21,'clique',-6)
som(21.28,'boing',-5)
def nadador(T,x,y,comp,ang,t,amp=30,vel=5.5,op=1.,flip=False,escuro=0.):
    a=ondula(rec('mergulhador'),t*vel,amp,1.5,.62)
    if escuro>0:a=a.copy();a[...,:3]=(a[...,:3]*np.array([1-escuro,1-.55*escuro,1-.25*escuro])).astype(np.uint8)
    cola(T,a,x,y,comp/a.shape[1],ang,op,flip=flip)
def c_povo(T,t,g):# 22.4 : caçadores bajaus de verdade
    c=T.c
    if t<1.62:V['b72'](T,6.68+t*1.25,**{**R,'cx':0,'cy':.3});zz=1.02+.05*t
    else:V['b1300'](T,9.25+(t-1.62)*1.5,**R);zz=1.02+.05*(t-1.62)
    vinheta(T.a,.5);abala(T.a,zz*soco(t,1.62,.07));credito(c,SH,t)
    if t>2.5:letreiro(c,'SEM CILINDRO',W/2,H-85,150,t=t-2.5)
    if t<.14:borrao(T.a,80*(1-t/.14),90)
som(22.4,'mergulho',-3);som(24.95,'estampa',-4)
def c_osso(T,t,g):# 26.25
    tb=28.18-26.25;b=t-tb;u=r(t,.25,tb);tr_=u*5 if b<0 else 0
    m=camera(T,'osso',.5,.47,1.02+.05*t/2.6,dx=20*math.sin(t*1.1),dz=.04*t);c=T.c;q=T.a[...,:3];q0=q.copy();raios(c,W/2,620,18,(70,40,170),.5,t*.15,1500,330);k_=np.clip((q0.max(2).astype(np.float32)-14)/26.,0,1);b_=q0.max(2)>150;ch=((np.maximum.accumulate(b_,0)&np.maximum.accumulate(b_[::-1],0)[::-1])*255).astype(np.uint8);k_=np.maximum(k_,cv2.GaussianBlur(cv2.dilate(ch,np.ones((9,9))),(0,0),2)/255.)[...,None];q[:]=(q0*k_+q*(1-k_)).astype(np.uint8);x,y=m(.5,.450)
    desce=sai(r(t,0,.3));do=0 if b<0 else 250*elast(b,2.6,5)
    parafuso(c,x+math.sin(t*95)*tr_*.8,y+6-(1-desce)*620+math.cos(t*88)*tr_*.5,455,(t*3.2 if b<0 else tb*3.2),(18*u*math.sin(t*60) if b<0 else do))
    if .3<t<tb:
        for k in range(3):faiscas(c,x,y+4,((t*3+k/3)%1)*.45,int(t*3+k/3)*3+k,9,R=230)
    if b>0:faiscas(c,x,y,b,7,40,R=760);letreiro(c,'NÃO ENTRA!',W/2,H-95,190,t=b)
    vinheta(T.a,.4);tx,ty=treme(t,tb,22,.5);abala(T.a,soco(t,tb,.09),tx+math.sin(t*90)*tr_*.7,ty+math.cos(t*71)*tr_*.5)
    if t<.08:flash(T.a,.8-t*8)
som(26.3,'broca',-7);som(28.18,'metal',0)
def c_fogao(T,t,g):# 28.9
    m=camera(T,'fogao',.5+.02*t/3,.5,1.04+.12*suave(t/2.9),dx=36*math.sin(t*.8-.6),dz=.10*t/3);c=T.c;fumaca(c,*m(.668,.852),*m(.545,.20),t+.35,.95,1.5)
    if t>1.55:placa(c,'QUE CHEIRO É ESSE?',1500,170,88,t-1.55,sem=5,rot=3)
    vinheta(T.a,.55)
    if t<.14:borrao(T.a,80*(1-t/.14))
som(28.95,'fritura',-6);som(30.45,'placa',-5)
def c_cheiro(T,t,g):# 31.85
    m=camera(T,'cheiro',.5,.46,1.05+.14*suave(t/3.5),dx=-46*math.sin(t*.7-.6),dz=.12*t/3);c=T.c;u=t-(33.38-31.85)
    if u>0:letreiro(c,'12 ANOS ANTES',W/2,H-100,170,t=u)
    vinheta(T.a,.55);abala(T.a,soco(t,1.53,.05))
    if t<.14:borrao(T.a,80*(1-t/.14))
som(33.38,'estampa',-2)
@functools.lru_cache(1)
def _eco():
    g=np.asarray(img('bicicleta'));q=cv2.cvtColor(g,cv2.COLOR_RGB2GRAY);q=cv2.GaussianBlur(q,(0,0),1.6);e=np.hypot(cv2.Sobel(q,cv2.CV_32F,1,0),cv2.Sobel(q,cv2.CV_32F,0,1));e=np.clip((e-34)/150,0,1);b=cv2.GaussianBlur(e,(0,0),7);k=np.clip(e+b*.8,0,1);return np.dstack([k*255,k*214,k*50]).astype(np.uint8),g
def c_eco(T,t,g):# 35.45
    ed,co=_eco();z=1.04+.10*t/3.2
    def mapa(im,al):
        h,w=im.shape[:2];s=min(w/W,h/H)/z;M=np.float32([[1/s,0,W/2-w*.5/s],[0,1/s,H/2-h*.5/s]]);return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR)
    E_=mapa(ed,1);G=mapa(np.asarray(co),1);X,Y=W/2,H*.40;R=np.hypot(_u_(),_v_()*1.15+(H/2-Y));m=np.zeros((H,W),np.float32);an=np.zeros((H,W),np.float32)
    for tc in(.12,.85,1.6,2.3):
        u=t-tc
        if u>0:
            raio=u*1750;m=np.maximum(m,np.clip((raio-R)/60,0,1)*np.exp(-np.clip((raio-R)/1500,0,9))*1.0);an=np.maximum(an,np.exp(-((R-raio)/26)**2)*max(0,1-u*.9))
    cor_=suave(r(t,2.35,2.75));o=E_*m[...,None]+an[...,None]*np.array([255,206,20],np.float32)*.9;o=o*(1-cor_)+(G*.95)*cor_*np.clip((( t-2.35)*3000-R)/80,0,1)[...,None]+E_*m[...,None]*cor_*.35
    T.a[...,:3]=np.clip(o,0,255).astype(np.uint8);c=T.c
    if .25<t:placa(c,'CEGO',330,220,120,t-.35,sem=8,rot=-6)
    vinheta(T.a,.4);u=t-1.45
    if u>0:janela(c,V['kish'].quadro(12.75+u*1.1,.500,.055,.950,.638),375,650,600,u);credito(c,'TED, Daniel Kish',u)
def _u_():
    from base import _u;return _u
def _v_():
    from base import _v;return _v
for k in(.12,.85,1.6,2.3):som(35.45+k,'estalo',0)
som(36.9,'camera',-3)
def c_herois(T,t,g):# 38.55
    camera(T,'herois',.5,.5,1.02+.05*sai(t/2.2),dx=18*math.sin(t),dy=14-12*t/2,dz=.07*t/2);c=T.c
    letreiro(c,'6 SUPERPODERES',W/2,215,205,t=t-.12);vinheta(T.a,.5);abala(T.a,soco(t,.12,.07),*treme(t,.12,12))
    if t<.1:flash(T.a,1-t*10,AMAR)
som(38.62,'impacto',1)
def c_placar(T,t,g):# 40.6  "e três testes para você fazer junto, valendo ponto"
    palco(T,g,'roxo');c=T.c;tq=(.42,.98,1.50);nm=(('folego','FÔLEGO'),('ouvido','OUVIDO'),('rosto','ROSTO'))
    for i,(a,b) in enumerate(nm):
        u=t-tq[i]
        if u>0:x=760+i*360;casinha(c,x,mix(-240,330,elast(u,1.7,4.6)),1.45,a,b,corda=420,giro=math.sin(u*7)*9*math.exp(-u*1.6))
    ks=[(0,dict(APONTA,pisca=0,luz=.5,mex=-120,mey=120,mer=190,te='punho'))]
    P=ator('placar',3.4,[(0,dict(NEUTRO,te='aberta',td='punho',vira=.5,ox=.8,oy=-.7,mex=-110,mey=70,mer=200)),(.3,dict(mdx=120,mdy=-130,mdr=20,td='aberta',crot=-5,luz=.6)),(.9,dict(mdx=150,mdy=-150,crot=2)),(1.45,dict(mdx=165,mdy=-120,crot=8)),(2.0,dict(te='punho',mex=-26,mey=108,mer=145,cote=.4,td='joia',mdx=130,mdy=-40,mdr=12,ox=0,oy=0,luz=1,lampy=-60,vira=.15))],[(0,'y',0),(.3,'y',-700),(2.0,'y',-600)],semente=2)
    desenha(c,P(t),330,1000,.98)
    if t>2.0:placa(c,'VALENDO PONTO!',1120,700,120,t-1.95,sem=9,rot=-3)
    vinheta(T.a,.4)
for k in(.42,.98,1.5):som(40.6+k,'corda',-3)
som(42.55,'placa',-2)
_PM=[(0,dict(NEUTRO,te='aberta',td='aberta',mex=-140,mey=-60,mer=-30,cote=.4,mdx=140,mdy=-60,mdr=30,cotd=-.4,crot=0,vira=0,luz=.3,se=-8,sd=-8)),(1.05,dict(APONTA,vira=-.1,ox=0,oy=0,lampy=-70))]
def _mentira(c,t,g):
    P=ator('mentira',6,_PM,[(1.05,'y',-900),(1.05,'cy',-300)],semente=6,pisca=False)(t);return desenha(c,P,1020,1000,.94)
def c_mentira(T,t,g):# 43.75
    palco(T,g,'roxo');c=T.c
    if t<1.12:
        letreiro(c,'PARECE',420,430,215,BRA,t=t,rot=-7);letreiro(c,'MENTIRA',1570,430,215,t=t-.28,rot=6)
    o=_mentira(c,t,g)
    if t>1.5:letreiro(c,'E SE FOR',400,400,190,BRA,t=t-1.55,rot=-5);letreiro(c,'VOCÊ?',430,705,270,t=t-1.8,rot=-5)
    vinheta(T.a,.4);abala(T.a,soco(t,1.05,.06))
som(43.8,'impacto',-4);som(44.95,'lampada',0)
def c_pupila(T,t,g):# 46.5 -> 49.45 : entra no olho, o brilho do olho vira bolha e sobe
    c=T.c;te=1.0
    if t<te:
        T2=2.75+t;k=entra(t/te)
        s=math.exp(k*math.log(62));tmp=Tela();o=_mentira(tmp.c,T2,g);px,py=o[1] if 1 in o else (W/2,H/2);bx,by=o['b1'] if 'b1' in o else (px,py);fx,fy=mix(px,bx,.55),mix(py,by,.55);ax,ay=mix(fx,W/2,suave(k*1.4)),mix(fy,H/2,suave(k*1.4))
        c.save();c.translate(ax,ay);c.scale(s,s);c.translate(-fx,-fy)
        import pecas;T.a[...,:3]=pecas._palco('roxo');q=T.a[...,:3];M=np.float32([[s,0,ax-fx*s],[0,s,ay-fy*s]])
        if s<14:q[:]=cv2.warpAffine(q.copy(),M,(W,H),borderMode=cv2.BORDER_REFLECT)
        _mentira(c,T2,g);c.restore()
        if t>.45:borrao(T.a,0)
        T.pup=(bx,by)
    if t>=te-.12:
        u=t-te;f=suave(r(u,-.12,.35));e=suave(r(u,.15,1.95));cy=mix(.80,.135,e)
        B=Tela();camera(B,'descida',.5,cy,1.0,dy=0,brilho=1);q=T.a[...,:3];base_=B.a[...,:3];esc=mix(.12,1,suave(r(u,0,.7)));q[:]=cv2.addWeighted(q,1-f,cv2.convertScaleAbs(base_,alpha=esc),f,0)
        bolhas(c,u*(1+e*3),30,4,260,a=.7*f,rmax=16)
        R=mix(150,120,e)*(1+.05*math.sin(u*9));yb=H/2-40*math.sin(e*math.pi);c.save();c.translate(W/2+math.sin(u*4)*26*f,yb);c.scale(1+.06*math.sin(u*11),1-.06*math.sin(u*11));bolha(c,0,0,R*(1 if u>-.02 else .8),min(1,f*1.3+.2));c.restore()
        if u>1.8:flash(T.a,entra(r(u,1.8,1.95)))
    vinheta(T.a,.35)
som(46.75,'mergulhograve',-2);som(47.5,'bolhas',-3)
# ======================================================================= CASO 6
def c_titulo(T,t,g):# 49.45
    camera(T,'descida',.5,.13+.03*t,1.04,dx=10*math.sin(t));c=T.c;q=T.a[...,:3];q[:]=cv2.convertScaleAbs(q,alpha=.8);bolhas(c,g,18,8,170,a=.6)
    k=elast(t-.05,2.6,7);c.save();c.translate(W/2,400);c.scale(k,k);estouro(c,14,18,330,ESC,18,5,t*10,lb=0);estouro(c,0,0,320,AMAR,18,5,t*10,lb=16);estouro(c,0,0,240,(255,232,120),18,7,-t*14,lb=0);letreiro(c,'6',-6,150,430,VERM,(170,10,40),rot=-4,fundo=ESC);c.restore()
    letreiro(c,'O FÔLEGO',W/2,860,260,BRA,t=t-.45,passo=.04)
    if t>1.85:
        kk=elast(t-1.85,3,8);c.save();c.translate(1540,330);c.rotate(10);c.scale(kk,kk);c.drawRoundRect(skia.Rect.MakeLTRB(-215,-80,235,100),18,18,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-215,-90,215,82),18,18,tin(VERM));c.drawRoundRect(skia.Rect.MakeLTRB(-200,-75,200,67),12,12,tin(BRA,1,6));letreiro(c,'TESTE 1 DE 3',0,28,86,BRA,rot=0,fundo=None,borda=(120,0,20));c.restore()
    vinheta(T.a,.5);abala(T.a,soco(t,.06,.08),*treme(t,.06,16));flash(T.a,1-t/.2)
som(49.5,'impacto',2);som(49.95,'estampa',-6);som(51.3,'carimbo',-1)
SENT=dict(senta=1,y=0,te='punho',td='punho',mex=-22,mey=150,mer=176,cote=.35,mdx=22,mdy=150,mdr=184,cotd=-.35,vira=0,pisca=0,luz=.15,ox=0,oy=0,crot=2)
def _k(**k):return k
KS=[(0,dict(SENT,tomba=13,cy=26,cx=26,crot=20,oy=.5,abe=.7,abd=.7)),(.42,_k(tomba=0,cy=-8,cx=0,crot=0,oy=0,abe=1.2,abd=1.2,se=-10,sd=-10)),
 (1.1,_k(te='aponta',mex=-100,mey=-90,mer=-14,cote=.4,crot=6,ox=-.7,abe=1,abd=1,se=6,sd=6)),(1.55,_k(mer=-34)),(1.75,_k(mer=4)),(1.95,_k(mer=-30,ox=.7)),(2.15,_k(mer=2)),(2.35,_k(mer=-30)),(2.6,_k(mer=-6)),
 (3.55,_k(te='punho',mex=-22,mey=150,mer=176,ox=0,se=0,sd=0,abe=.55,abd=.55,crot=0,peito=.5,cy=-14)),(4.35,_k(peito=0,cy=8,abe=.9,abd=.9)),
 (5.05,_k(te='aberta',td='aberta',mex=-150,mey=20,mer=-70,mdx=150,mdy=20,mdr=70,abe=1.2,abd=1.2,se=-16,sd=-16,boca=.8)),(5.35,_k(peito=1.1,cy=-26,casq=-.8,crot=-2)),
 (6.75,_k(te='punho',td='punho',mex=-22,mey=150,mer=176,mdx=22,mdy=150,mdr=184,boca=0,boch=1,peito=1.15,casq=.1,cy=-4,abe=1.35,abd=1.35,verm=.12)),
 (8.05,_k(luz=1,lampy=-50)),(8.9,_k(luz=.2,lampy=0,te='aponta',mex=-118,mey=-120,mer=-28,cote=.4,ox=-1,oy=-1,crot=-3)),(10.9,_k(te='punho',mex=-22,mey=150,mer=176,ox=0,oy=0,tom=.12)),(11.6,_k(td='joia',mdx=125,mdy=-30,mdr=14)),(12.3,_k(boch=1.05))]
def no_banco(c,P,x,chao=985,s=.88,xb=None,**k):
    e=1.36;banco(c,x if xb is None else xb,chao,s*e);return desenha(c,P,x,chao-(116*e-9)*s,s,sombra=False,**k)
def _sentado(c,t,x=960,**k):
    P=ator('sentado',14,KS,[(.42,'y',-420),(6.75,'cy',-200),(8.05,'y',-300)],semente=9,**k)(t);P.bal=7*math.sin(t*2.3);return no_banco(c,P,x)
def c_teste(T,t,g):# 52.45 -> 60.55
    palco(T,g,'azul');c=T.c;u1,u2=54.55-52.45,55.12-52.45;so=1-entra(r(t,3.6,3.85))
    if so>0:
        proibido(c,390,470-(1-so)*700,190,t-u1,'agua',-6);proibido(c,1530,470-(1-so)*700,190,t-u2,'volante',6)
    ar=57.87-52.45
    if ar<t<ar+1.35:# ar entrando em linhas de desenho
        for i in range(14):
            a=i/14*2*math.pi+.2;f=((t-ar)*1.6+i*.37)%1;R0=mix(640,170,f);x,y=960+math.cos(a)*R0*1.3,520+math.sin(a)*R0*.8;c.drawPath(seg((x,y),(x-math.cos(a+.25)*95,y-math.sin(a+.25)*60)),tin(BRA,.75*math.sin(math.pi*f),9))
        letreiro(c,'PUXA O AR...',W/2,165,150,BRA,t=t-ar,rot=-2,passo=.05)
    if 3.8<t<ar:letreiro(c,'RESPIRA NORMAL',W/2,165,130,BRA,t=t-3.8,rot=-1)
    se_=59.55-52.45
    if t>se_-.75:letreiro(c,'SEGURA!',W/2,185,190,t=t-(se_-.02),rot=-3)
    _sentado(c,t);
    if t>3.75:faixa(c,'SENTADO  ·  FORA DA ÁGUA  ·  FICOU RUIM? SOLTA',1040,t-3.75,32)
    vinheta(T.a,.4);abala(T.a,soco(t,se_,.05))
som(52.87,'boing',-6);som(54.55,'proibido',-1);som(55.12,'proibido',-1);som(57.75,'inspira',2);som(59.6,'estampa',0)
T0=60.59
def c_valendo(T,t,g):# 60.55 -> 65.4
    palco(T,g,'azul');c=T.c;ts=t+60.55-52.45
    if t<.5:raios(c,960,480,22,AMAR,.55*(1-t/.5),t,1700,200)
    _sentado(c,ts);
    if t<1.35:letreiro(c,'VALENDO!',450,380,210,t=t-.02,rot=-4,passo=.02,some=r(t,1.1,1.35))
    if t>3.1:placa(c,'FICOU RUIM? SOLTA!',1440,330,86,t-3.05,sem=12,rot=4)
    vinheta(T.a,.4);abala(T.a,soco(t,.05,.09),*treme(t,.05,14))
som(60.59,'valendo',2);som(61.95,'desliza',-6);som(63.6,'placa',-4)
def c_globo(T,t,g):# 65.4 -> 68.5
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H/2),1200,[skia.Color(52,24,110),skia.Color(10,5,30)])));rg=np.random.default_rng(1)
    for x,y,s in zip(rg.uniform(0,W,120),rg.uniform(0,H,120),rg.uniform(1,3.4,120)):c.drawCircle(float(x),float(y),float(s),tin(BRA,.35+.35*math.sin(g*2+x)))
    e=suave(r(t,.15,1.75));zz=suave(r(t,1.0,2.35));lo,la=mix(-48,118.5,e),mix(-12,5,e);R=mix(410,2050,zz);k=sai(r(t,1.7,2.2))
    onde=globo(c,W/2,H/2+30*(1-zz),R,lo,la,{'Philippines':k,'Malaysia':k,'Indonesia':k,'Brazil':1-e},((-47,-14),(120,5),suave(r(t,.2,1.8))) if t<2.05 else None,t,limite=True)
    if t<1.0:
        x,y,z=onde(-50,-11)
        if z>0:placa(c,'BRASIL',x+60,y-40,76,t-.02,sem=2)
    if t>1.95:
        for nm,lo_,la_,d in(('Filipinas',122.6,12.6,.1),('Malásia',114.6,3.6,.2),('Indonésia',113.6,-1.2,.3)):
            x,y,z=onde(lo_,la_);letreiro(c,nm,x,y,64,BRA,t=t-2.0-d,rot=0,fundo=None)
        for i in(0,1):
            x,y,z=onde(120.4,5.6);f=((t-1.95)*1.1+i*.5)%1;c.drawCircle(x,y,20+120*f,tin(VERM,1-f,9))
        c.drawCircle(x,y,17,tin(ESC));c.drawCircle(x,y,11,tin(VERM))
    if t>1.85:letreiro(c,'SUDESTE ASIÁTICO',W/2+90,H-90,170,t=t-1.85)
    vinheta(T.a,.5)
    if t<.16:borrao(T.a,90*(1-t/.16))
    if t>2.95:borrao(T.a,60*r(t,2.95,3.1),90)
som(66.9,'pop',-6);som(67.25,'estampa',-3)
def c_vila(T,t,g):# 68.5 -> 70.35 a vila de verdade, vista de cima
    V['cna'](T,24.3+t*1.3,z=1.16,cx=.3,cy=.8,nit=.3,cor=.15);c=T.c;vinheta(T.a,.45);abala(T.a,1.02+.05*t);letreiro(c,'BAJAUS',W/2,H-110,230,t=t-.2);credito(c,CNA,t)
    if t<.14:borrao(T.a,80*(1-t/.14),90)
som(68.7,'estampa',-3)
def c_mar(T,t,g):# 70.35 -> 71.3
    V['cna'](T,29.9+t*1.5,z=1.16,cx=.3,cy=.8,nit=.3,cor=.15);c=T.c;vinheta(T.a,.45);abala(T.a,1.02+.08*t);letreiro(c,'OS NÔMADES DO MAR',W/2,H-110,150,BRA,t=t+.25);credito(c,CNA)
def c_busca(T,t,g):# 71.3 -> 72.85
    camera(T,'recife',.5,.55+.1*t/1.6,1.18,dx=-50*math.sin(t*.8-.5),dz=.2*t/1.6);c=T.c;bolhas(c,g,12,3,150,rmax=14,a=.6);nadador(T,mix(1700,780,suave(t/1.7)),mix(150,640,suave(t/1.7)),980,-22,t+3,32,5,flip=True);vinheta(T.a,.55)
    if t<.12:flash(T.a,.8-t*7)
som(71.3,'mergulho',-6)
def c_oculos(T,t,g):# 72.85 -> 74.05 os óculos feitos à mão
    V['b1300'](T,5.35+t,**R);c=T.c;vinheta(T.a,.45);abala(T.a,(1.03+.05*t)*soco(t,0,.07));credito(c,SH,t)
    if t>.35:placa(c,'UM PAR DE ÓCULOS',1330,900,96,t-.35,sem=5,rot=-3)
som(73.2,'placa',-4)
def c_cinto(T,t,g):# 74.05 -> 75.7
    q=T.a[...,:3];B=Tela();camera(B,'recife',.5,.2,1.6);q[:]=cv2.GaussianBlur(cv2.resize(B.a[...,:3],(480,270)),(0,0),8)[:,:,:].repeat(1,0) if False else cv2.resize(cv2.GaussianBlur(cv2.resize(B.a[...,:3],(480,270)),(0,0),7),(W,H));c=T.c
    a=ondula(rec('mergulhador'),2+t*3,22,1.5,.62);w=a.shape[1];e=mix(2.15,2.35,sai(t/1.6));bolhas(c,g,12,5,200,rmax=26,a=.7);cola(T,a,W/2+(.5-.52)*w*e+60-40*t,H/2+20,e,-6+3*t)
    if t>.2:placa(c,'CINTO DE PESO',660,190,110,t-.2,alvo=(985-40*t,440),sem=7,rot=-4)
    vinheta(T.a,.55);abala(T.a,soco(t,0,.05))
som(74.25,'metalzinho',-5);som(74.3,'placa',-6)
def c_melissa(T,t,g):# 75.7 -> 77.55 a própria cientista, em chamada de vídeo
    V['b226'](T,7.34+t*.85,**{**R,'cx':.28,'cy':.02});c=T.c;vinheta(T.a,.35);abala(T.a,1.02+.05*t);placa(c,'MELISSA ILARDO',620,880,110,t-.45,sem=8,rot=-3,sub='cientista');credito(c,SH,t)
    if t<.12:flash(T.a,.8-t*7)
som(76.2,'placa',-4)
def c_amigo(T,t,g):# 77.55 -> 78.9
    camera(T,'recife',.5,.35,1.3,dx=40*math.sin(t),dz=.1*t);c=T.c;bolhas(c,g,14,7,190,rmax=16,a=.7);nadador(T,mix(560,980,suave(t/1.5)),420+20*math.sin(t*2),1500,3+3*math.sin(t*2),t+1,30,4.4)
    if t>.35:placa(c,'O AMIGO BAJAU',1280,860,100,t-.35,sem=9,rot=-3)
    vinheta(T.a,.55)
som(77.9,'placa',-6)
def _concha(T,x,y,e,t,op=1.,esc_=0.):
    a=rec('concha');k=1+.025*math.sin(t*2.2)
    if esc_>0:a=a.copy();a[...,:3]=(a[...,:3]*np.array([1-esc_,1-.6*esc_,1-.35*esc_])).astype(np.uint8)
    cola(T,a,x,y,e*k,0,op)
ZD=1.0
def _plano(T,cy,g,brilho=1.):
    m=camera(T,'descida',.5,cy,ZD);c=T.c;x,y=m(.49,.862);R=1-suave(r(cy,.2,.8))
    if y<H+400:_concha(T,x,y,.34,g,esc_=.28)
    return m
def c_viu(T,t,g):# 78.9 -> 81.6 : a câmera olha para baixo
    e=suave(r(t,.35,1.9));cy=mix(.18,.80,e);m=_plano(T,cy,g);c=T.c;bolhas(c,g,20,6,160,rmax=15,a=.6);yy=mix(430,-900,e);nadador(T,820,yy,900,6+20*suave(r(t,0,.5)),t+2,24,3.5)
    if t<.9:letreiro(c,'!',1180,330,260,VERM,(150,0,30),t=t-.3,rot=8,some=r(t,.7,.9))
    if t>1.55:x,y=m(.49,.86);placa(c,'UM MOLUSCO ENORME',1330,300,96,t-1.6,alvo=(x+60,y-150),sem=5,rot=-3);c.drawOval(skia.Rect.MakeLTRB(x-330,y-210,x+330,y+190),tin(AMAR,.9*r(t,1.8,2.1),9))
    vinheta(T.a,.6)
som(79.25,'susto',-6);som(80.6,'placa',-5)
def _metros(c,y_m,t):
    x=1700;c.drawLine(x,120,x,960,tin(ESC,.9,16));c.drawLine(x,120,x,960,tin(BRA,1,6))
    for i in range(0,16):
        yy=120+i*56;g5=i%5==0;c.drawLine(x-(46 if g5 else 24),yy,x,yy,tin(ESC,.9,14));c.drawLine(x-(46 if g5 else 24),yy,x,yy,tin(AMAR if i<=y_m else BRA,1,6))
        if g5:letreiro(c,f'{i}',x+62,yy+20,58,AMAR if i<=y_m else BRA,rot=0,fundo=None)
    yy=120+y_m*56;p=skia.Path();p.moveTo(x-52,yy);p.lineTo(x-104,yy-32);p.lineTo(x-104,yy+32);p.close();c.drawPath(p,tin(VERM));c.drawPath(p,tin(ESC,1,7))
def c_descida(T,t,g):# 81.6 -> 85.7 : plano único, com o silêncio antes do "pegou"
    e=suave(r(t,.15,3.75));cy=mix(.17,.805,e);v=math.sin(math.pi*r(t,.15,3.75));m=_plano(T,cy,g);c=T.c
    xs,ys=m(.49,.862);yy=mix(300,ys-430,suave(r(t,2.2,3.85)));ang=mix(14,74,suave(r(t,.0,.7)));ang=mix(ang,58,suave(r(t,3.2,3.9)));bolhas(c,g+e*7,34,6,300,rmax=17,a=.65)
    q=T.a[...,:3];q[:]=cv2.convertScaleAbs(q,alpha=1-.18*e)
    nadador(T,860+30*math.sin(t*1.2),yy,1040,ang,t+1,40-14*r(t,3.2,4),mix(6.5,3.2,e),escuro=.42*e)
    if t>.75:_metros(c,15*e,t);letreiro(c,f'+{int(round(15*e))} m',1420,240 if e<.5 else 240,150,t=t-.75,rot=-4,passo=0)
    if v>.2:borrao(T.a,14*v,90)
    vinheta(T.a,.55+.25*e);
som(81.9,'mergulho',0);som(82.4,'submerso',-2)
def c_pegou(T,t,g):# 85.7 -> 86.5
    camera(T,'recife',.5,.9,1.5,brilho=.75);c=T.c;raios(c,W/2,H/2,20,AMAR,.45,t*.5,1600,200);_concha(T,W/2,H/2+40,.82*(1+.10*(1-sai(t/.25))),g);letreiro(c,'PEGOU!',W/2,H-100,240,t=t,rot=-4,passo=.02);vinheta(T.a,.5);abala(T.a,soco(t,0,.12),*treme(t,0,20))
    if t<.09:flash(T.a,1-t*11)
som(85.7,'impacto',0)
def c_sofa(T,t,g):# 86.5 -> 89.0
    m=camera(T,'sala',.5,.55,1.12+.04*t,dx=20*math.sin(t*.8),dz=.04*t);c=T.c;X,Y=m(.445,.668)
    P=ator('sofa',3,[(0,dict(SENT,vira=.3,ox=.7,oy=.4,luz=.1,tomba=-8,crot=10,cy=14,abe=.6,abd=.6,te='punho')),(.45,_k(tomba=15,mdx=128,mdy=122,mdr=130,td='aberta',crot=16)),(1.05,_k(td='segura')),(1.3,_k(tomba=-6,mdx=120,mdy=-50,mdr=25,ox=.4,oy=-.4,crot=2,abe=.8,abd=.8)),(1.8,_k(ox=0,oy=0,crot=6,se=-8))],semente=3)
    def ctrl(x,y,an):
        c.save();c.translate(x,y);c.rotate(an);c.drawRoundRect(skia.Rect.MakeLTRB(-24,-92,24,40),12,12,tin(BRA,1,14));c.drawRoundRect(skia.Rect.MakeLTRB(-24,-92,24,40),12,12,tin((40,36,52)));c.drawRoundRect(skia.Rect.MakeLTRB(-24,-92,24,40),12,12,tin(ESC,1,6));c.drawCircle(0,-74,8,tin(VERM))
        for j in range(3):
            for i in(-1,0,1):c.drawCircle(i*13,-46+j*18,4.6,tin(BRA,.85))
        c.restore()
    if t<=1.02:ctrl(*m(.540,.632),70)
    P=P(t);P.bal=9*math.sin(t*2.6);o=desenha(c,P,X,Y,.90)
    if t>1.02:ctrl(o['mao1'][0]+6,o['mao1'][1]-26,mix(70,18,sai(r(t,1.3,1.6))))
    vinheta(T.a,.55)
    if t<.05:flash(T.a,.4)
som(87.55,'clique',0);som(87.9,'pop2',-6)
def c_casas(T,t,g):# 89.0 -> 90.55
    z=1.35;ex=suave(t/1.7);m=camera(T,'vila',mix(.36,.62,ex),.62,z,dx=70*math.sin(t*1.1-.8),dz=.12*t);c=T.c;pts=[(.15,.60),(.40,.52),(.52,.47),(.68,.47),(.88,.55)];tt=[.12,.42,.72,1.02,1.32]
    for i in range(len(pts)):
        u=t-tt[i]
        if u>0:
            x,y=m(*pts[i])
            if i:
                a=m(*pts[i-1]);k=sai(u/.2);p=seg(a,((a[0]+x)/2,min(a[1],y)-190),(x,y));pm=skia.PathMeasure(p,False);s=skia.Path();pm.getSegment(0,pm.getLength()*k,s,True);q=tin(ESC,1,24);c.drawPath(s,q);q=tin(AMAR,1,11);q.setPathEffect(skia.DashPathEffect.Make([26,22],0));c.drawPath(s,q)
            k=elast(u,3.2,8);c.drawCircle(x,y,46*k,tin(ESC));c.drawCircle(x,y,37*k,tin(VERM));letreiro(c,str(i+1),x-2,y+20*k,58*max(.01,k),BRA,rot=0,fundo=None)
    vinheta(T.a,.5)
    if t<.12:flash(T.a,.7-t*6)
for k in(.12,.42,.72,1.02,1.32):som(89.0+k,'pop',-4)
def c_ultra(T,t,g):# 90.55 -> 92.45
    m=camera(T,'ultrassom',.52,.5,1.03+.12*suave(t/2),dx=-16*math.sin(t*.8-.5),dz=.03*t);c=T.c;placa(c,'ULTRASSOM PORTÁTIL',W/2,930,100,t-.25,sem=6,rot=-2);vinheta(T.a,.5)
som(90.8,'placa',-5);som(91.3,'coracao',-6)
# lugar do baço no torso: do lado esquerdo do corpo = direita de quem olha de frente
BX,BY=.590,.555
def _torso(T,t,z,cx=.5,cy=.5,**k):return camera(T,'torso',cx,cy,z,dx=22*math.sin(t*.6),dz=.06*math.sin(t*.4),**k)
def _baco(T,x,y,e,ap=0.,brilho=0.,rot=0,op=1.,t=0):
    a=rec('baco');c=T.c
    if brilho>0:
        g=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(x,y),a.shape[1]*e*.95,[skia.Color(255,70,60,int(170*brilho)),skia.Color(255,40,60,0)]));c.drawCircle(x,y,a.shape[1]*e*.95,g)
    c.save();c.translate(x,y);c.rotate(rot);c.scale(1-.16*ap,1-.24*ap);cola(c,a,0,0,e,0,op);c.restore()
def c_orgao(T,t,g):# 92.45 -> 95.95
    z=1.04+.22*suave(t/3.5);m=_torso(T,t,z,.5,.5,brilho=1);c=T.c;x,y=m(BX,BY)
    yy=((t*.55)%1)*H;c.drawRect(skia.Rect.MakeLTRB(0,yy-60,W,yy),tin(CIANO,.10));c.drawLine(0,yy,W,yy,tin(CIANO,.8,5))
    if t>1.05:
        for i,(a,b) in enumerate(((.42,.40),(.55,.44),(.46,.62),(.57,.72))):
            u=t-1.25-i*.28
            if u>0:letreiro(c,'?',*m(a,b),150,BRA,t=u,rot=(-1)**i*10,some=r(u,.9,1.2))
    if t>1.3:placa(c,'UM ÓRGÃO ESQUECIDO',W/2,955,100,t-1.45,sem=4,rot=-2)
    vinheta(T.a,.4)
    if t<.14:borrao(T.a,70*(1-t/.14))
for i in range(4):som(93.7+i*.28,'pop2',-7)
som(92.5,'raiox',-6)
def c_baco(T,t,g):# 95.95 -> 98.0 "o baço." + pausa
    k=suave(r(t,0,.45));m=_torso(T,t+3.5,mix(1.26,1.9,k),mix(.5,BX+.03,k),mix(.5,BY,k),brilho=.85);c=T.c;x,y=m(BX,BY);e=elast(t-.12,2.4,6);_baco(T,x,y,.27*max(e,.001),brilho=.8+.2*math.sin(t*6),rot=-12)
    if t>.2:placa(c,'BAÇO',1520,300,170,t-.2,alvo=(x+80,y-50),sem=5,rot=-4)
    vinheta(T.a,.5);abala(T.a,soco(t,.14,.07))
som(96.1,'impacto',-2)
def _celulas(c,t,n,sem,x,y,R,vel,a=1.,esp=1.):
    rg=np.random.default_rng(sem)
    for i in range(n):
        an=rg.uniform(0,2*math.pi);f=(rg.uniform(0,1)+t*vel*rg.uniform(.7,1.3))%1;d=R*f;xx,yy=x+math.cos(an)*d*esp,y+math.sin(an)*d*.72;s=mix(12,46,f)*rg.uniform(.7,1.2)
        hemacia(c,xx,yy,s,rg.uniform(0,180)+t*90,min(1,f*5)*min(1,(1-f)*5)*a)
def hemacia(c,x,y,s,rot,a=1.):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(1,.72+.2*math.sin(rot*.03));c.drawCircle(0,0,s*1.12,tin(ESC,a));c.drawCircle(0,0,s,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(-s*.3,-s*.4),s*1.6,[skia.Color(255,92,84,int(255*a)),skia.Color(180,12,40,int(255*a))])));c.drawCircle(0,0,s*.45,tin((150,8,34),.75*a));c.drawArc(skia.Rect.MakeLTRB(-s*.72,-s*.72,s*.72,s*.72),200,60,False,tin(BRA,.6*a,s*.12));c.restore()
def c_reserva(T,t,g):# 98.0 -> 100.75 guarda uma reserva de sangue cheio de oxigênio
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H/2),1200,[skia.Color(120,16,44),skia.Color(24,4,22)])));reticula(c,0,0,700,H,(255,80,90),.14,30);e=1.02+.08*suave(t/2.7);a=rec('baco');w=a.shape[1]
    f=min(1,t/2.0);rg=np.random.default_rng(3)
    for i in range(26):# entram na bolsa
        u=(t*1.1-i*.075)
        if 0<u<1:an=rg.uniform(0,6.28);d=mix(1100,120,suave(u));hemacia(c,W/2+math.cos(an)*d,500+math.sin(an)*d*.7,34,i*40+t*120)
        else:rg.uniform()
    _baco(T,W/2,480,.86*e,-.12*suave(t/2.4)-.03*math.sin(t*5),.7,-6)
    for i,(x,y) in enumerate(((-150,-60),(-40,-130),(80,-110),(150,0),(60,60),(-70,40),(10,-30),(-160,60))):
        u=t-.45-i*.16
        if u>0:hemacia(c,W/2+x*1.05,520+y*.9,40*elast(u,3,7),i*37+t*24,.96)
    if t>.75:placa(c,'RESERVA DE SANGUE',W/2,925,110,t-.75,sem=5,rot=-2)
    if t>1.55:
        for i,(x,y) in enumerate(((430,300),(1500,360),(1460,680),(400,660))):letreiro(c,'O₂' if False else 'O2',x,y+18*math.sin(t*2+i),110,CIANO,(20,120,200),t=t-1.6-i*.12,rot=(-1)**i*7)
    vinheta(T.a,.5)
som(98.2,'sangue',-4);som(98.9,'placa',-6)
for i in range(4):som(99.6+i*.12,'pop',-9)
def c_aperta(T,t,g):# 100.75 -> 103.0
    ta,ts=101.51-100.75,102.33-100.75;V['26799'](T,2+t*(2.4 if t>ts else .7),1,.62+.7*r(t,ts,ts+.2),1.1);c=T.c;ap=suave(r(t,ta-.05,ta+.3))*(1-r(t,ts,ts+.14))*1.15;ap+=-.25*math.sin(math.pi*r(t,ts,ts+.5))
    if t>ts:_celulas(c,t-ts,46,8,W/2,500,1500,1.5,1.,1.2)
    x,y=treme(t,ts,12) if t>ts else ((math.sin(t*95)*5*ap,math.cos(t*80)*4*ap) if ap>.2 else (0,0));_baco(T,W/2+x,470+y,.90,ap,.8+.4*ap,-6)
    if ta-.1<t<ts+.1:
        k=suave(r(t,ta-.08,ta+.25))
        for l in(-1,1):# mãos do personagem espremendo
            c.save();c.translate(W/2+l*mix(980,400,k),490);c.scale(l,1);c.rotate(-90);c.scale(3.3,3.3);from mascote import MAOS as M_;h,li=M_['aberta'];volume(c,h,dx=-5,dy=-7,blur=7)
            for q in li:c.drawPath(q,tin(ESC,1,5))
            c.restore()
        letreiro(c,'APERTA',W/2,970,200,t=t-ta,treme=3)
    if t>ts:letreiro(c,'E SOLTA!',W/2,970,220,BRA,t=t-ts)
    vinheta(T.a,.5);abala(T.a,soco(t,ts,.1))
som(101.5,'espreme',0);som(102.33,'solta',1)
def c_tanque(T,t,g):# 103.0 -> 105.6
    palco(T,g,'azul');c=T.c;a=rec('tanque');k=elast(t-.1,2.2,5);rot=-10+math.sin(t*6)*8*math.exp(-t*1.4);raios(c,760,500,16,AMAR,.28,t*.4,900,0);cola(T,a,760,mix(-500,500,k),880/a.shape[0]*(1-.03*math.sin(t*4)),rot,mancha=18)
    P=ator('tanque',3,[(0,dict(NEUTRO,vira=-.5,ox=-.9,oy=-.2,abe=1.15,abd=1.15,se=-12,sd=-12)),(.3,_k(td='joia',mdx=130,mdy=-30,mdr=12,luz=1,lampy=-50)),(1.6,_k(te='aponta',mex=-160,mey=-30,mer=-78,cote=.4,pisca=1,ox=0,crot=8))],[(.3,'y',-500),(1.6,'cy',-260)],semente=8);desenha(c,P(t),1470,1000,.98)
    if t>.35:letreiro(c,'TANQUINHO EXTRA',830,180,138,t=t-.35)
    if t>1.55:
        kk=elast(t-1.55,2.8,7);c.save();c.translate(930,740);c.rotate(-12);c.scale(kk,kk);c.drawRoundRect(skia.Rect.MakeLTRB(-190,-64,202,78),14,14,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-190,-72,190,64),14,14,tin(VERM));c.drawRoundRect(skia.Rect.MakeLTRB(-178,-60,178,52),9,9,tin(BRA,1,5));letreiro(c,'DE FÁBRICA',0,28,82,BRA,rot=0,fundo=None,borda=(120,0,20));c.restore()
    vinheta(T.a,.4);abala(T.a,soco(t,1.6,.05))
som(103.1,'desliza',-8);som(103.35,'tanque',-3);som(104.6,'carimbo',0)
def c_dois(T,t,g):# 105.6 -> 110.4
    c=T.c;c.drawRect(skia.Rect.MakeLTRB(0,0,W/2,H),skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(10,120,190),skia.Color(6,30,90)])));c.drawRect(skia.Rect.MakeLTRB(W/2,0,W,H),skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(120,90,60),skia.Color(50,28,30)])));reticula(c,0,0,W/2,500,BRA,.10,28);reticula(c,W/2,0,W/2,500,BRA,.08,28,-1)
    ta=106.89-105.6;k=elast(t-ta,2.2,5) if t>ta else 0;tv=108.55-105.6;ps=.04*math.sin(t*5.5)
    _baco(T,490,530,.52*(1+.225*k)*(1+ps),0,.5+.4*k,-6);_baco(T,1430,530,.52*elast(t-.25,2.4,6)*(1+ps*.7) if t>.25 else .001,0,.2,-6)
    c.drawLine(W/2,0,W/2,H,tin(ESC,1,22));c.drawLine(W/2,0,W/2,H,tin(AMAR,1,8))
    placa(c,'BAJAUS',490,900,110,t-.45,sem=5,rot=-3);placa(c,'POVO VIZINHO',1430,900,110,t-tv,cor=(240,232,250),sem=7,rot=-2,sub='que não mergulha')
    if t>ta:letreiro(c,'+50%',W/2,255,240,t=t-ta,rot=-6)
    vinheta(T.a,.45);abala(T.a,soco(t,ta,.07),*treme(t,ta,12))
som(106.05,'pop',-5);som(106.9,'impacto',0);som(108.55,'placa',-4)
def c_rede(T,t,g):# 110.4 -> 114.85
    m=camera(T,'rede',.5,.52,1.04+.16*suave(t/4.4),dx=40*math.sin(t*.7),dy=8*math.sin(t*1.4),dz=.09*t/4,rot=.9*math.sin(t*1.4));c=T.c
    if t<1.4:letreiro(c,'O MAIS ESTRANHO...',W/2,200,140,BRA,t=t-.1,some=r(t,1.2,1.4))
    if 1.65<t:placa(c,'ESTE NEM MERGULHA',W/2,200,104,t-2.1,cor=(240,232,250),sem=7)
    u=t-(113.55-110.4)
    if u>0:
        x,y=m(*REDE);k=elast(u,2.6,6);pul=1+.07*math.sin(t*8);c.drawCircle(x,y,170*k,tin(ESC,.75));c.drawCircle(x,y,170*k,tin(AMAR,1,10));_baco(T,x,y,.30*k*pul,0,1,-10);placa(c,'BAÇO GRANDE TAMBÉM',W/2,960,110,u-.15,sem=5,rot=-2)
    vinheta(T.a,.5)
REDE=(.635,.63)
som(110.45,'rede',-5);som(112.5,'placa',-7);som(113.6,'impacto',-6)
def c_dna(T,t,g):# 114.85 -> 120.5
    palco(T,g,'roxo');c=T.c;tn=115.61-114.85;td_=117.85-114.85;ts=suave(r(t,1.55,2.05))
    c.save();c.translate(-ts*2300,0);letreiro(c,'SÓ TREINO?',1270,540,210,BRA,t=t-.05);u=t-tn-.12
    if u>0:q=sai(u/.16);c.drawLine(800,585,800+940*q,585-150*q,tin(ESC,1,52));c.drawLine(800,585,800+940*q,585-150*q,tin(VERM,1,32))
    c.restore()
    if t>1.6:
        k=suave(r(t,1.6,2.9));dna(c,mix(2300,1180,ts),540,1300,150,t*1.0)
    if t>td_-.05:letreiro(c,'ESTÁ NO DNA',1300,215,215,t=t-td_+.05,rot=-3);
    P=ator('dna',6,[(0,dict(NEUTRO,vira=.4,ox=.8)),(1.5,dict(PENSA,luz=.3,lampy=0,vira=.4,ox=.7,oy=-.3)),(2.95,_k(luz=1,lampy=-80,te='aberta',td='aponta',mex=-130,mey=-70,mer=-25,cote=.4,mdx=170,mdy=-60,mdr=60,cotd=.4,abe=1.2,abd=1.2,se=-14,sd=-14,boca=.7)),(4.2,_k(boca=0,td='punho',te='punho',mex=-60,mey=130,mer=188,mdx=60,mdy=130,mdr=172,abe=1,abd=1,ox=-.2,oy=-.2,se=0,sd=0))],[(2.95,'y',-800)],semente=12);desenha(c,P(t),480,1000,.98)
    if t<td_ and t>2.0:faixa(c,'ao que tudo indica...',880,0) if False else None
    vinheta(T.a,.4);abala(T.a,soco(t,td_,.06))
som(115.75,'risca',-2);som(117.85,'impacto',0);som(117.9,'lampada',-5)
KE=[(0,dict(SENT,te='punho',td='punho',mex=-22,mey=150,mer=176,mdx=22,mdy=150,mdr=184,boch=1.1,peito=1.15,tom=.95,abe=1.4,abd=1.4,se=-18,sd=-18,ox=-.7)),(.8,_k(ox=.7)),(1.5,_k(ox=0,tom=1.15)),(2.42,_k(boch=0,boca=1.1,tom=0,peito=0,tomba=10,cy=20,crot=14,casq=.5,abe=.35,abd=.35)),(3.7,_k(boca=.6,tomba=0,peito=.5,cy=-6,crot=2,casq=0,abe=.8,abd=.8,se=0,sd=0)),(4.5,_k(boca=0,peito=.1,cy=4)),(5.2,_k(te='joia',mex=-130,mey=-50,mer=-10,cote=.4,abe=1.1,abd=1.1,luz=1,lampy=-70,crot=7,pisca=1,td='punho'))]
def c_eai(T,t,g):# 120.5 -> 127.6
    palco(T,g,'azul');c=T.c;tr=2.42;x=mix(960,760,suave(r(t,4.3,4.8)))
    if t<tr:letreiro(c,'E AÍ?',W/2+40,190,200,t=t-.15,treme=2);j=math.sin(t*60)*3*r(t,.8,2.3)
    else:j=0
    letra_=0;P=ator('eai',8,KE,[(2.42,'crot',500),(5.2,'y',-500)],semente=5,pisca=False)(t);P.bal=7*math.sin(t*2.3);o=no_banco(c,P,x+j,xb=x);u=t-tr
    if 0<u<1.1:# sopro
        bx,by=o['boca'];rg=np.random.default_rng(2)
        for i in range(34):
            an=rg.uniform(-.5,.95);d=sai(u/1.1*rg.uniform(.7,1.2))*rg.uniform(300,1300);s=mix(20,110,u/1.1)*rg.uniform(.5,1.1);al=1-r(u,.35,1.1);xx,yy=bx+math.cos(an)*d,by+math.sin(an)*d*.55;c.drawCircle(xx,yy,s,tin(ESC,.35*al,8));c.drawCircle(xx,yy,s,tin(BRA,.8*al))
        letreiro(c,'SOLTA!',W/2+430,260,240,t=u,rot=5,some=r(u,.95,1.1))
    if t>4.2:
        q=elast(t-4.25,1.9,5);casinha(c,1330,mix(-400,430,q),2.1,'folego','FÔLEGO',marcado=max(0,t-(125.83-120.5)),corda=460,giro=math.sin(t*5)*5*math.exp(-(t-4.25)))
    if t>5.45:letreiro(c,'+1 PONTO',1330,850,190,t=t-5.45,rot=-4)
    vinheta(T.a,.4);abala(T.a,soco(t,tr,.09),*treme(t,tr,18))
som(120.7,'susto',-9);som(122.92,'expira',3);som(122.95,'impacto',-5);som(124.75,'corda',-3);som(125.85,'carimbo',1);som(125.95,'moeda',-6)
def c_barras(T,t,g):# 127.6 -> 134.15
    c=T.c;tb=130.95-127.6;e=suave(r(t,tb,tb+2.0));c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(22,120,200),skia.Color(8,16,70)])));bolhas(c,g,22,4,120,a=.4,rmax=22)
    # escala em minutos: a câmera recua quando a barra dos bajaus passa do quadro
    mx=mix(2.6,6.4,suave(r(t,tb+.4,tb+1.5)));px=lambda m_:360+m_/mx*1440
    for i in range(0,7):
        x=px(i)
        if x<1900:c.drawLine(x,250,x,860,tin(BRA,.28,4));letreiro(c,str(i),x,935,74,BRA,rot=0,fundo=None)
    texto(c,'minutos sem respirar',px(0)+470,1010,40,BRA,a=.9)
    k=sai(r(t,.35,1.3));q=lambda a,b,y,cor:(c.drawRoundRect(skia.Rect.MakeLTRB(px(0)-9,y-79,max(px(b),px(0)+30)+9,y+79),20,20,tin(ESC)),c.drawRoundRect(skia.Rect.MakeLTRB(px(0),y-70,max(px(b),px(0)+30),y+70),14,14,tin(cor)),c.drawRoundRect(skia.Rect.MakeLTRB(px(0)+14,y-58,max(px(b),px(0)+44)-14,y-38),9,9,tin(BRA,.35)))
    b1=mix(0,1,sai(r(t,.3,1.4)))+mix(0,1,suave(r(t,1.95,2.5)));q(0,b1,390,(170,120,245))
    if t>1.95:c.save();c.clipRect(skia.Rect.MakeLTRB(px(1),320,px(b1),460));[c.drawLine(px(1)+i*44-140,460,px(1)+i*44,320,tin(ESC,.35,12)) for i in range(40)];c.restore()
    if t>tb-.1:
        b2=5.35*e;q(0,b2,690,AMAR);nadador(T,px(b2)-60,690,520,0,t,16,8)
    placa(c,'MAIORIA',190,390,72,t-.1,cor=(224,206,255),sem=5,rot=-4);placa(c,'BAJAUS',190,690,80,t-tb+.1,sem=7,rot=-4)
    if t>2.0:letreiro(c,'1 A 2 MIN',min(px(2)+280,1655),420,96,BRA,t=t-1.95,rot=-3)
    if t>132.65-127.6:letreiro(c,'+5 MINUTOS',1270,586,160,t=t-(132.65-127.6),rot=-4)
    vinheta(T.a,.45);abala(T.a,soco(t,132.65-127.6,.07))
som(127.95,'enche',-6);som(131.0,'enche',-3);som(132.7,'impacto',0)
def c_cacando(T,t,g):# 133.9 -> 134.75
    V['b2950'](T,9.62+t*1.5,**R);c=T.c;vinheta(T.a,.45);abala(T.a,1.02+.09*t);letreiro(c,'...CAÇANDO!',W/2,H-100,210,t=t-.08,rot=-3);credito(c,SH)
    if t<.08:flash(T.a,.8)
som(133.95,'mergulho',-4)
def c_pausa(T,t,g):# 134.75 -> 137.3
    palco(T,g,'roxo');c=T.c;k=elast(t,2.4,6);c.save();c.translate(560,440);c.scale(k,k);c.drawCircle(10,16,262,tin(ESC));c.drawCircle(0,0,250,tin(AMAR));c.drawCircle(0,0,250,tin(ESC,1,16))
    for l in(-1,1):c.drawRoundRect(skia.Rect.MakeLTRB(l*70-40,-120,l*70+40,120),14,14,tin(ESC))
    c.restore();letreiro(c,'PAUSA AÍ',1260,400,250,t=t-.12);letreiro(c,'QUANTO VOCÊ AGUENTOU?',1290,650,108,BRA,t=t-.4,passo=.014,rot=-3);placa(c,'conta nos comentários',1130,800,66,t-.8,sem=4,rot=-2,n='Outfit');vinheta(T.a,.4)
som(134.78,'impacto',-2);som(135.15,'placa',-6)
def c_fim(T,t,g):# 137.3 -> 138.84 o mergulhador afunda com calma (o próximo caso começa afundando)
    m=camera(T,'descida',.5,mix(.34,.50,t/1.55),1.0,brilho=.95);c=T.c;bolhas(c,g,20,6,200,rmax=15,a=.6);nadador(T,960,460+60*t,1000,52,t,26,3);vinheta(T.a,.7);flash(T.a,entra(r(t,.75,1.5)),(0,0,0))
    if t<.14:borrao(T.a,80*(1-t/.14),90)
som(137.3,'submerso',-3)
CENAS=[(0,c_rosto),(8.0,c_arquivo),(10.95,c_multidao),(14.05,c_monitores),(19.75,c_computador),(22.4,c_povo),(26.25,c_osso),(28.9,c_fogao),(31.85,c_cheiro),(35.45,c_eco),(38.55,c_herois),(40.6,c_placar),(43.75,c_mentira),(46.5,c_pupila),(49.45,c_titulo),(52.45,c_teste),(60.55,c_valendo),(65.4,c_globo),(68.5,c_vila),(70.35,c_mar),(71.3,c_busca),(72.85,c_oculos),(74.05,c_cinto),(75.7,c_melissa),(77.55,c_amigo),(78.9,c_viu),(81.6,c_descida),(85.7,c_pegou),(86.5,c_sofa),(89.0,c_casas),(90.55,c_ultra),(92.45,c_orgao),(95.95,c_baco),(98.0,c_reserva),(100.75,c_aperta),(103.0,c_tanque),(105.6,c_dois),(110.4,c_rede),(114.85,c_dna),(120.5,c_eai),(127.6,c_barras),(133.9,c_cacando),(134.75,c_pausa),(137.3,c_fim)]
FIM=138.84
def hud(T,g):
    """relógio do fôlego: nasce grande no centro e vai para o alto à esquerda"""
    if T0<=g<127.6:
        s=min(g,123.0)-T0;t=g-T0;k=suave(r(t,1.25,1.75));x,y,R=mix(1470,165,k),mix(600,180,k),mix(215,112,k);y-=170*math.sin(math.pi*k)
        some=entra(r(g,127.2,127.6));y-=some*420
        a=(s%1);relogio(T.c,s,x,y,R,t,puls=max(0,1-a*6) if g<123.0 else max(0,1-(g-123)*2)*2)
def quadro(T,g):
    i=max(k for k,(a,_) in enumerate(CENAS) if a<=g+.0209);T.c.resetMatrix();T.c.restoreToCount(1);CENAS[i][1](T,max(0.,g-CENAS[i][0]),g);hud(T,g);return T.a[...,:3]
