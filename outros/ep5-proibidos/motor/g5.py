"""Gancho do episódio 5 (0 -> 32.3 s). t = tempo dentro da cena; g = tempo global da narração."""
from pec5 import *
# ---------------------------------------------------------------- a ilha nascendo
def g_lava(T,t,g):# 0 -> 1.30 : isso aqui...
    filme(T,'lavamar',t,.2,1.4,1.,1.08,1.2,.5,.55,vin=.4);t<.25 and T.a[...,:3].__setitem__(slice(None),(T.a[...,:3]*suave(r(t,-.05,.25))).astype(np.uint8))
def g_nasce(T,t,g):# 1.30 -> 2.84 : ...é uma ilha nascendo
    filme(T,'jato',t,.6,1.55,1.,1.05,1.16,.5,.5);k=soco(t,.10,.05,.4);T.a[...,:3]=cv2.warpAffine(np.ascontiguousarray(T.a[...,:3]),np.float32([[k,0,W/2*(1-k)],[0,k,H/2*(1-k)]]),(W,H));credito(T.c,KN,t+1)
    letreiro(T.c,'UMA ILHA NASCENDO',W/2,980,168,t=t-.16,rot=-2)
def g_pisar(T,t,g):# 2.84 -> 4.88 : e você nunca vai poder pisar nela: o personagem estica a ponta do pé
    filme(T,'lava4',t,3.2,2.,1.,1.10,1.18,.5,.7);c=T.c;q=1.36
    rocha=skia.Path();rocha.addPoly([P2(-40,H+40),P2(-40,800),P2(90,776),P2(260,790),P2(430,772),P2(496,800),P2(540,900),P2(580,H+40)],True);c.drawPath(rocha,tin((26,18,24)));c.drawPath(rocha,tin(ESC,1,12))
    for l in(((60,820),(210,836),(300,820)),((330,850),(420,842),(480,860)),((120,920),(300,940),(430,925)),((400,1010),(480,1000),(530,1030))):z=skia.Path();z.moveTo(*l[0]);z.quadTo(*l[1],*l[2]);c.drawPath(z,tin((96,60,62),1,8))
    b=skia.Path();b.moveTo(430,772);b.lineTo(496,800);b.lineTo(540,900);b.lineTo(580,H+40);c.drawPath(b,tin((255,130,50),.75,7))
    N=dict(NEUTRO,mex=-150,mey=10,mer=-70,te='aberta',mdx=130,mdy=-10,mdr=60,td='aberta',vira=.3,ox=.6,oy=.7)
    K=[(0,dict(N)),(.40,dict(N,pdx=170,pdy=-70,pdr=14,tomba=-10,abe=1.1,abd=1.1,se=-6,sd=-6)),(1.02,dict(N,pdx=240,pdy=30,pdr=22,tomba=-14,abe=.8,abd=.8,oy=1)),(1.30,dict(N,pdx=246,pdy=36,pdr=22,tomba=-13,abe=.8,abd=.8,oy=1)),(1.44,dict(N,x=-90,y=-64,pdx=130,pdy=-120,pdr=-20,pex=-70,pey=-40,tomba=-6,abe=1.45,abd=1.45,se=-26,sd=-26,sae=14,sad=-14,boca=1,mey=-130,mer=-20,mdy=-130,mdr=20,oy=.2)),(1.80,dict(N,x=-110,y=0,pdx=150,pdy=-110,pdr=-10,tomba=-8,abe=1.35,abd=1.35,se=-22,sd=-22,boca=.8,mey=-60,mdy=20,oy=.6))]
    P=ator('g_pisar',2.1,K,[(1.40,'y',-1500)],semente=3,pisca=False);p=P(t);X,Y,S=400,802,.88;pt=(X+(p.x+p.pdx)*S,Y+(p.y+p.pdy)*S)
    if .6<t<q:h_=tin((255,130,40),.55*r(t,.6,1.1));h_.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,34));c.drawOval(skia.Rect.MakeLTRB(pt[0]-70,pt[1]-20,pt[0]+130,pt[1]+60),h_)
    desenha(c,p,X,Y,S)
    if t>.95:
        h_=tin((255,70,30),.8*r(t,1.0,1.36));h_.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,12));c.drawOval(skia.Rect.MakeLTRB(pt[0]-10,pt[1]-40,pt[0]+56,pt[1]-2),h_);fumo(c,pt[0]+24,pt[1]-30,t-.9,9,3,34,(255,255,255),.6,250,40,40)
    letreiro(c,'PROIBIDO PISAR',1240,330,180,(255,84,60),(170,14,30),t=t-1.40,rot=-3,passo=.016);vinheta(T.a,.3)
def g_respira(T,t,g):# 4.88 -> 6.38 : só a imagem e a música
    filme(T,'lavafonte',t,3.9,1.75,1.,1.04,1.14,.5,.55)
# ---------------------------------------------------------------- as duas que todo mundo já viu
_CT={}
def _cartao(c,n,x,y,w,rot,rasga=0.,sem=1,cx=.5):
    """cartão com a ilustração; rasga 0..1 separa as duas metades num rasgo irregular"""
    if n not in _CT:im=np.asarray(img(n));_CT[n]=skia.Image.fromarray(np.dstack([im,np.full(im.shape[:2],255,np.uint8)]))
    s=_CT[n];h=w*.72;rg=np.random.default_rng(sem);Y=np.linspace(-h/2-30,h/2+30,15);X=rg.uniform(-26,26,15)+np.linspace(46,-46,15)
    for l in((-1,1) if rasga>0 else (0,)):
        c.save();c.translate(x+l*rasga*w*.62,y+rasga**2*560);c.rotate(rot+l*rasga*34)
        if l:
            q=skia.Path();q.moveTo(l*w,-h);[q.lineTo(a,b) for a,b in zip(X,Y)];q.lineTo(l*w,h);q.close();c.clipPath(q,True)
        z=skia.Rect.MakeLTRB(-w/2-20,-h/2-20,w/2+20,h/2+20);p=tin(ESC,.5);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,18));l or c.drawRoundRect(z.makeOffset(10,20),16,16,p);c.drawRoundRect(z.makeOutset(8,8),20,20,tin(ESC));c.drawRoundRect(z,14,14,tin((252,248,236)));f=skia.Rect.MakeLTRB(-w/2,-h/2,w/2,h/2);c.save();c.clipRect(f,True);e=max(w/s.width(),h/s.height());c.translate(-cx*s.width()*e,-s.height()*e/2);c.scale(e,e);c.drawImage(s,0,0,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear));c.restore();c.drawRect(f,tin(ESC,1,7))
        if l:
            q=skia.Path();q.moveTo(X[0],Y[0]);[q.lineTo(a,b) for a,b in zip(X[1:],Y[1:])];c.drawPath(q,tin((252,248,236),1,20))
        c.restore()
CARDS=(6.38,9.55,11.45)
def g_cartas(T,t,g):# 6.38 -> 11.45 : não é a ilha das cobras, não é a Área 51. Essas todo mundo já te mostrou
    palco(T,g,'roxo');c=T.c;R0=4.36;ra=entra(r(t,R0,R0+.5))*.9+.1*r(t,R0,R0+.06)
    K=[(0,dict(NEUTRO,te='segura',td='segura',mex=-172,mey=30,mer=-34,mdx=172,mdy=250,mdr=150,ox=-.5,vira=-.2,se=-4,sd=-4)),(1.30,dict(NEUTRO,te='segura',td='segura',mex=-172,mey=-6,mer=-34,mdx=172,mdy=-6,mdr=34,ox=.5,vira=.2,se=-6,sd=-6)),(3.12,dict(SENT,te='segura',td='segura',mex=-172,mey=0,mer=-34,mdx=172,mdy=0,mdr=34,abe=.55,abd=.55,sae=0,sad=0,boca=0,crot=9,tomba=2)),(4.18,dict(NEUTRO,te='punho',td='punho',mex=-120,mey=-60,mer=-24,mdx=120,mdy=-60,mdr=24,abe=1.1,abd=1.1,se=-12,sd=-12)),(4.42,dict(NEUTRO,te='aberta',td='aberta',mex=-176,mey=60,mer=-96,mdx=176,mdy=60,mdr=96,abe=.75,abd=.75,se=2,sd=2,luz=.5))]
    P=ator('g_cartas',5.1,K,[(.12,'mey',-900),(1.45,'mdy',-900),(4.36,'y',-300)],semente=6,pisca=False);desenha(c,P(t),W/2,1052,1.02)
    a=sai(r(t,.02,.30));b=sai(r(t,1.36,1.62));_cartao(c,'cobra',mix(-520,470,a),mix(700,430,a),650,-7+2*math.sin(g*1.8),ra,3,.5);_cartao(c,'disco',mix(W+520,1450,b),mix(700,430,b),650,6+2*math.sin(g*1.7+1),ra,5,.5)
    if t<R0:
        letreiro(c,'ILHA DAS COBRAS',470,850,104,BRA,t=t-.42,rot=-3);letreiro(c,'ÁREA 51',1450,850,130,BRA,t=t-1.95,rot=3)
    t>3.5 and t<R0 and [selo_(c,'JÁ VIU',x_,y_,t-q,rot=ro,tam=130) for x_,y_,q,ro in((470,470,3.50,-10),(1450,470,3.72,8))]
    vinheta(T.a,.4);corte(T,t,0,60,.1);pisca_(T,t-R0,.35,.12)
# ---------------------------------------------------------------- as seis portas
def _portas(c,t,g,ap=lambda i:9.,foco=None,luz=lambda i:0.,ab=lambda i:0.,dentro=lambda i:None):
    for i in range(6):
        u=ap(i)
        if u<=0:continue
        q=sai(r(u,0,.16));y=mix(-560,838,entra(r(u,0,.13))) if u<.13 else 838-22*math.sin(math.pi*r(u,.13,.30))*(1-r(u,.13,.34));porta(c,W/2+(i-2.5)*296,y,212,500,i,ab(i),luz(i),dentro(i),g,luz(i)>.8)
def g_portas(T,t,g):# 11.45 -> 15.10 : hoje são seis lugares proibidos que quase ninguém conhece
    c=T.c;z=1.0+.05*r(t,.6,3.6);c.save();c.translate(W/2,600);c.scale(z,z);c.translate(-W/2,-600);corredor(c,g);_portas(c,t,g,lambda i:t-.10-i*.10,luz=lambda i:.35+.25*math.sin(g*3+i));c.restore();letreiro(c,'6 LUGARES PROIBIDOS',W/2,196,158,t=t-.86,rot=-2);
    s=max([0]+[1-(t-.23-i*.10)/.16 for i in range(6) if 0<=t-.23-i*.10<.16]);T.a[...,:3]=np.roll(T.a[...,:3],int(12*s*math.cos(t*90)),0)
    if t>2.0:letreiro(c,'QUASE NINGUÉM CONHECE',W/2,1010,110,BRA,t=t-2.0,rot=1)
    vinheta(T.a,.5);corte(T,t,0,60,.1);(e:=r(t,3.42,3.65))>0 and _zoom(T,1+.9*entra(e),W/2+(1-2.5)*296,560)
def _zoom(T,z,cx,cy):T.a[...,:3]=cv2.warpAffine(np.ascontiguousarray(T.a[...,:3]),np.float32([[z,0,cx-z*cx],[0,z,cy-z*cy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def _abre(T,t,g,i,cena,d=.42):
    """a porta i ocupa a tela, abre e a câmera entra: por baixo já está a imagem real"""
    if t>=d+.10:cena(t);return
    cena(t);B=T.a[...,:3].copy();c=T.c;c.save();corredor(c,g);k=entra(r(t,.10,d+.06));z=1.62+9.4*k;c.translate(W/2,H/2+30*(1-k));c.scale(z,z);c.translate(-W/2,-588);im=skia.Image.fromarray(np.dstack([cv2.resize(B,(960,540)),np.full((540,960),255,np.uint8)]))
    def den(cc,q):e=max(q.width()/960,q.height()/540);cc.save();cc.translate(q.centerX()-480*e,q.centerY()-270*e);cc.scale(e,e);cc.drawImage(im,0,0,skia.SamplingOptions(skia.FilterMode.kLinear));cc.restore()
    porta(c,W/2,838,212,500,i,suave(r(t,.02,.34)),.9*(1-k),den,g);c.restore()
    a=r(t,d-.02,d+.06);T.a[...,:3]=cv2.addWeighted(T.a[...,:3].copy(),1-a,B,a,0);vinheta(T.a,.3)
def g_ilha(T,t,g):# 15.10 -> 16.95 : tem uma ilha onde você fica proibido...
    def f(u):m=foto(T,'okimar',u,.45,.42,1.02,1.12,1.9,.55,.44,vin=.5,cred=False,corta=False,nit=.1);credito(T.c,KOKI if 0 else 'Yatekou, Wikimedia Commons',u-.4)
    _abre(T,t,g,1,f)
def _ziper(c,x,y,L,k,rot=0):
    """zíper de boca que se fecha da esquerda para a direita; k 0..1"""
    c.save();c.translate(x,y);c.rotate(rot);c.drawRoundRect(skia.Rect.MakeLTRB(-L/2-26,-46,L/2+26,46),44,44,tin(ESC));n=int(L/40);p_=mix(-L/2,L/2,k)
    c.drawRoundRect(skia.Rect.MakeLTRB(-L/2-12,-33,L/2+12,33),32,32,tin((96,60,150)))
    for i in range(n+1):
        u=-L/2+L*i/n;ab=0 if u<=p_ else min(24,(u-p_)*.16)
        for s in(-1,1):c.drawRoundRect(skia.Rect.MakeXYWH(u-9+(10 if s>0 else 0),s*(ab)-(17 if s<0 else -1),17,16),4,4,tin((246,214,96)))
    c.save();c.translate(p_,0);c.drawRoundRect(skia.Rect.MakeLTRB(-28,-34,28,34),12,12,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-19,-25,19,25),8,8,tin((214,220,234)));c.rotate(16);c.drawRoundRect(skia.Rect.MakeLTRB(-16,14,16,104),13,13,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-8,22,8,95),8,8,tin((214,220,234)));c.restore();c.restore()
def g_contar(T,t,g):# 16.95 -> 18.85 : ...proibido até de contar o que viu
    foto(T,'oki',t,.48,.40,1.05,1.22,1.9,.48,.46,vin=.55,cred=False,brilho=.92);c=T.c;credito(c,'MLIT, governo do Japão',t);k=suave(r(t,.42,1.12));_ziper(c,W/2,H/2+30,1180,k,-3);letreiro(c,'NEM CONTAR O QUE VIU',W/2,930,150,t=t-.86,rot=-2)
def g_buraco(T,t,g):# 18.85 -> 21.0 : tem um buraco que precisa ficar fechado
    def f(u):filme(T,'tunel',u,.0,.72,2.,1.02,1.16,.35,.55,brilho=1.35,corta=False,cred=False);credito(T.c,CR['tunel'],u-.4)
    _abre(T,t,g,2,f)
def g_cemmil(T,t,g):# 21.0 -> 22.85 : por cem mil anos
    filme(T,'tunel',t,1.5,.75,1.8,1.08,1.2,.5,.5,brilho=.95,cred=False);credito(T.c,CR['tunel'],1);c=T.c;k=suave(r(t,.05,1.0));n=int(round(100000*k/1000))*1000 if k<1 else 100000;s=f'{n:,}'.replace(',','.');z=1+.10*math.exp(-max(0,t-1.0)*9)*(t>1.0);c.save();c.translate(W/2,H/2);c.scale(z,z);letreiro(c,s,0,70,360,t=9,rot=-3);c.restore();letreiro(c,'ANOS',W/2,880,230,BRA,t=t-1.02,rot=-3)
def g_floresta(T,t,g):# 22.85 -> 25.55 : e tem uma floresta inteira, aqui no Brasil
    def f(u):filme(T,'mata',u,.5,1.,2.7,1.02,1.12,.5,.5,corta=False,cred=False,cor=.2);credito(T.c,CR['mata'],u-.4)
    _abre(T,t,g,5,f);letreiro(T.c,'AQUI NO BRASIL',W/2,960,190,(120,255,120),(20,140,70),t=t-1.72,rot=-2)
def g_tranca(T,t,g):# 25.55 -> 27.02 : que foi trancada por causa...
    filme(T,'mata',t,3.3,1.,1.5,1.12,1.16,.5,.5,cred=False,cor=.2,brilho=mix(1,.62,r(t,.3,.7)));credito(T.c,CR['mata'],1);tranca(T.c,t-.14,g);s=max(0,1-(t-.56)/.25) if t>.56 else 0;T.a[...,:3]=np.roll(T.a[...,:3],int(16*s*math.sin(t*80)),0)
def g_homem(T,t,g):# 27.02 -> 29.25 : de um homem só
    m=img4(T,'maloca',t,.5,.52,1.04,1.26,2.3,cx1=.5,cy1=.55);motas(T.c,g,26,(255,226,150),a=.5);letreiro(T.c,'UM HOMEM SÓ',W/2,975,190,BRA,t=t-.42,rot=-1)
def g_guarda(T,t,g):# 29.25 -> 32.30 : guarda esse homem. ele é o número um
    c=T.c;k=suave(r(t,1.15,1.95));z=mix(1.0,1.55,k);ox,oy=W/2+2.5*296,590;c.save();c.translate(mix(W/2,W/2+260,k),mix(600,600,k));c.scale(z,z);c.translate(-mix(W/2,ox,k),-600);corredor(c,g);_portas(c,t,g,luz=lambda i:(.35+.25*math.sin(g*3+i))*(1-k) if i<5 else mix(.4,1.0+.12*math.sin(g*7),k));c.restore()
    if k>0:c.drawPaint(tin((6,2,18),.0))
    P=ator('g_guarda',3.1,[(0,dict(NEUTRO,te='punho',td='aponta',mdx=60,mdy=-60,mdr=-8,mex=-90,mey=70,ox=0,se=-6,sd=-6,abe=1.1,abd=1.1)),(1.3,dict(APONTA,te='punho',td='aponta',mdx=170,mdy=-30,mdr=62,mex=-96,mey=80,vira=.55,ox=.8,luz=1,lampy=-20,abe=1.2,abd=1.2,se=-12,sd=-12))],[(1.55,'y',-260)],semente=9,pisca=False);desenha(c,P(t),520,1056,1.12)
    letreiro(c,'GUARDA ISSO',1290,300,190,t=t-.12,rot=-3) if t<1.25 else None;vinheta(T.a,.5);corte(T,t,0,60,.1)
_G=[(0,g_lava),(1.30,g_nasce),(2.84,g_pisar),(4.88,g_respira),(6.38,g_cartas),(11.45,g_portas),(15.10,g_ilha),(16.95,g_contar),(18.85,g_buraco),(21.0,g_cemmil),(22.85,g_floresta),(25.55,g_tranca),(27.02,g_homem),(29.25,g_guarda),(32.30,None)]
CENAS_H=[(a,_G[i+1][0],f) for i,(a,f) in enumerate(_G[:-1])]
