"""Cenas da amostra do episódio 3: abertura + caso 6 (O raio). Cada cena: (início, função(T, t local, g global)); sons ao lado."""
from comum import *
VV='/dev/shm/ep3/v/';V={n:Video(f'{VV}{n}.mp4') for n in('okene','222308','283426','218910','211302','235177','930')}
AZ=(8,30,60)
# ======================================================================= ABERTURA
@functools.lru_cache(6)
def _ok(i):q=V['okene'].quadro((i+.5)/29.97);return q.astype(np.float32)
def resgate(T,t,z=1.12,cx=.6,cy=.2,frio=1.,brilho=1.):
    """vídeo real do resgate em câmera lenta (quadros vizinhos misturados), sem alterar o que mostra; só cor e contraste"""
    f=t*29.97;i=int(f);u=f-i;a=_ok(i)*(1-u)+_ok(i+1)*u;h,w=a.shape[:2];hh,ww=h/z,w/z;x0,y0=(w-ww)*cx,(h-hh)*cy
    M=np.float32([[W/ww,0,-x0*W/ww],[0,H/hh,-y0*H/hh]]);o=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);o=cv2.addWeighted(o,1.6,cv2.GaussianBlur(o,(0,0),5),-.6,0)
    m=o.mean(2,keepdims=True);o=(m+(o-m)*.92);o=(o/255).clip(0,1)**1.35*255*np.array([1-.18*frio,1.0,1-.02*frio],np.float32)*brilho;T.a[...,:3]=o.clip(0,255).astype(np.uint8)
    return lambda x,y:((x-x0)*W/ww,(y-y0)*H/hh)
def capacete(c,t,g):
    """o que a câmera do capacete mostraria: cantos e profundidade"""
    mira(c,t,54,80,BRA)
DCN='DCN Diving, resgate de 2013'
def c_mao(T,t,g):# 0 -> 3.3
    s=3.42+t*.30;m=resgate(T,s,1.10+.05*t/3);c=T.c;capacete(c,t+.4,g);bolhas(c,g,9,3,120,a=.35,rmax=11)
    if t<2.0:
        k=sai(r(t,.12,.5));pts=[(3.42,345,45),(3.62,345,75),(3.8,355,140),(4.1,350,155),(4.42,355,165)];ts=[p[0] for p in pts];x,y=m(np.interp(s,ts,[p[1] for p in pts]),np.interp(s,ts,[p[2] for p in pts]))
        x,y=max(260,min(W-260,x)),max(235,y);c.save();c.translate(x,y);c.rotate(-10)
        for w,co in((26,ESC),(13,AMAR)):
            p=skia.Path();p.addArc(skia.Rect.MakeLTRB(-330,-190,330,190),-70,359.8*k);c.drawPath(p,tin(co,1-r(t,1.7,2.0),w))
        c.restore()
    if t>1.62:placa(c,'30 METROS',520,860,150,t-1.68,cor=AMAR,rot=-4,sem=7,sub='de profundidade')
    credito(c,DCN,t);vinheta(T.a,.9)
som(1.75,'placa',-2)
def c_navio(T,t,g):# 3.3 -> 5.9
    camera(T,'navio',.5-.05*(1-t/2.6),.5,1.03+.13*suave(t/2.8),dx=-26+30*t/2.6,dy=8*math.sin(t),dz=.10*t/2.6);c=T.c;bolhas(c,g,16,8,120,a=.5,rmax=13)
    vinheta(T.a,.75);corte(T,t,90,60,.10)
som(3.3,'submerso',-2)
def c_corredor(T,t,g):# 5.9 -> 9.2
    camera(T,'corredor',.5,.52,1.02+.20*suave(t/3.6),dx=12*math.sin(t*1.1),dy=9*math.sin(t*1.7),dz=.16*t/3.3,rot=1.6*math.sin(t*.8));c=T.c;bolhas(c,g,14,9,140,a=.5,rmax=12)
    fl=.82+.18*math.sin(g*17)*math.sin(g*5.3);q=T.a[...,:3];q[:]=cv2.convertScaleAbs(q,alpha=fl);vinheta(T.a,1.0)
som(6.0,'regulador',0);som(8.0,'regulador',-1)
def _braco(T,t,g,av):
    """a mão parada no escuro e a luva que avança; av 0..1"""
    m=camera(T,'mao',.5,.5,1.04+.05*t,dx=10*math.sin(t*.9),dy=8*math.sin(t*1.3),dz=.05,brilho=.92);c=T.c;a=rec('luva');e=1080/a.shape[1]*1.0
    x=mix(-620,330,av)+6*math.sin(t*2.1);y=720+9*math.sin(t*1.6)-20*av;cola(T,a,x,y,e,-9+2*math.sin(t*1.4),mancha=26)
    bolhas(c,g,12,10,130,a=.45,rmax=12)
def c_alcanca(T,t,g):# 9.2 -> 11.72 : a luva chega perto, para, e tudo some
    _braco(T,t,g,.80*suave(r(t,.02,1.0))+.12*suave(r(t,1.0,2.4)));vinheta(T.a,.98);escurece(T,.62*suave(r(t,1.0,2.3)))
som(9.35,'regulador',-2);som(10.45,'coracao',1);som(11.15,'coracao',2)
def c_aperto(T,t,g):# 11.72 -> 13.4
    u=t-.16
    if u<0:T.fundo((0,0,0));return
    if u<.98:
        camera(T,'aperto',.5,.5,1.06+.30*(1-sai(r(u,0,.30)))+.05*u,dz=.10*sai(u*2));c=T.c;raios(c,W/2,H*.47,26,BRA,.30*(1-r(u,0,.5)),.1,2300,430);bolhas(c,g,22,12,520,a=.7,rmax=20)
        if u<.09:flash(T.a,1-u/.09)
        vinheta(T.a,.6);abala(T.a,1,*treme(u,0,34,.5))
    else:
        s=u-.98;resgate(T,10.72+s*.55,1.06,.35,.0,frio=.6);c=T.c;capacete(c,9,g);credito(c,DCN,s);vinheta(T.a,.85);pisca_(T,s,.6,.09)
som(11.88,'susto_grave',4)
def c_tres(T,t,g):# 13.4 -> 17.1
    k=suave(r(t,.1,2.6));c=T.c;camera(T,'navio',.60,.52,1.20-.14*t/3.7,dx=22-12*t,dz=.05,brilho=.62);bolhas(c,g,14,8,110,a=.4,rmax=12);h=int(60*sai(r(t,.55,1.75)))
    s=soco(t,1.78,.10,.4);c.save();c.translate(W/2,560);c.scale(s,s)
    if t>.35:letreiro(c,f'{h}',-60 if h>9 else -40,150,470,AMAR,t=9,rot=-3,treme=3 if t<1.75 else 0)
    c.restore()
    if t>.45:letreiro(c,'HORAS DEBAIXO DA ÁGUA',W/2,910,140,BRA,t=t-.5,rot=-2,passo=.014)
    if t<2.0:letreiro(c,'QUASE 3 DIAS',W/2,205,150,BRA,t=t-.32,rot=-2)
    else:letreiro(c,'QUASE 3 DIAS',W/2,205,150,BRA,t=9,rot=-2)
    vinheta(T.a,.8);corte(T,t,0,60,.1);abala(T.a,1,*treme(t,1.78,14,.35))
for i in range(9):som(13.95+i*.135,'tique',-3+i*.3)
som(15.18,'impacto',1)
def c_como(T,t,g):# 17.1 -> 19.3
    palco(T,g,'azul');c=T.c;bolhas(c,g,20,5,170,a=.55)
    P=ator('como',3,[(0,dict(NEUTRO,te='aberta',td='aberta',mex=-150,mey=-20,mer=-40,cote=.4,mdx=150,mdy=-20,mdr=40,cotd=-.4,abe=1.3,abd=1.3,se=-18,sd=-18,boca=.5,crot=-4,vira=0)),(.75,dict(PENSA,pisca=0,se=8,sd=-14)),(1.35,dict(cy=-6,crot=11))],[(0,'y',-420),(1.35,'cy',-150)],semente=4)
    for i,(x,y,s,a) in enumerate(((330,420,300,.5),(1610,350,360,.9),(1420,790,190,1.3),(480,840,200,.9))):letreiro(c,'?',x,y+18*math.sin(g*1.7+i),s,AMAR if i%2 else CIANO,t=t-a*.6,rot=(-12,10,-6,14)[i])
    desenha(c,P(t),960,1010,1.02);vinheta(T.a,.4)
    if t<.1:flash(T.a,.6*(1-t/.1))
som(17.15,'pop',0);som(17.75,'pop2',-2);som(18.5,'clique',-1)
def _cortica(c):
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H*.45),1250,[skia.Color(206,150,92),skia.Color(120,74,44)])));rg=np.random.default_rng(3)
    for x,y,s,k in zip(rg.uniform(0,W,900),rg.uniform(0,H,900),rg.uniform(2,8,900),rg.integers(0,2,900)):c.drawCircle(float(x),float(y),float(s),tin((86,50,30) if k else (236,190,130),.35))
@functools.lru_cache(1)
def _cort():s=skia.Surface(W,H);_cortica(s.getCanvas());return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3].copy()
def alfinete(c,x,y,e=1.):
    c.save();c.translate(x,y);c.scale(e,e);c.drawOval(skia.Rect.MakeLTRB(-22,-4,60,26),tin(ESC,.35));c.drawPath(seg((0,0),(14,-34)),tin((210,214,226),1,9));c.drawCircle(18,-48,34,tin(ESC));c.drawCircle(18,-48,27,tin(VERM));c.drawCircle(9,-58,9,tin(BRA,.85));c.restore()
def c_guarda(T,t,g):# 19.3 -> 21.9
    T.a[...,:3]=_cort();c=T.c;q=skia.Rect.MakeLTRB(-20,-20,W+20,H+20);c.drawRect(q,tin(ESC,1,120));c.drawRect(q,tin((112,62,34),1,92))
    k=sai(r(t,.0,.30));bt=.62;x,y=mix(-700,1180,k),mix(900,530,k);rot=mix(-40,5,k)+5*math.exp(-max(0,t-bt)*5)*math.sin(max(0,t-bt)*18)*(t>bt);polaroid(c,'aperto',x,y,1.12*(1+.05*(t<bt)),rot,(.24,.08,.80,.92),'ESSA MÃO')
    if t>bt-.10:alfinete(c,1190,mix(-60,238,entra(r(t,bt-.10,bt))),1.15)
    if t>bt:raios(c,1190,230,12,BRA,.5*(1-r(t,bt,bt+.25)),.2,330,70)
    if t>1.35:carimbo(c,'SÓ NO FINAL',1180,930,t-1.4,-5,tam=104)
    P=ator('guarda',4,[(0,dict(NEUTRO,te='punho',mdx=150,mdy=-60,mdr=50,td='punho',cotd=-.3,vira=.4,ox=.7,oy=-.2)),(.42,dict(mdx=185,mdy=-150,mdr=40,crot=-4)),(.62,dict(mdx=230,mdy=-70,mdr=66,crot=9)),(1.0,dict(APONTA,vira=.1,ox=0))],[(.62,'rot',30),(1.0,'y',-600)],semente=5,pisca=False);p=P(t);desenha(c,p,430,1035,.96)
    vinheta(T.a,.5);abala(T.a,soco(t,bt,.04),*treme(t,bt,12,.25));corte(T,t,0,70,.1)
som(19.32,'papel',-2);som(19.92,'alfinete',2);som(20.72,'carimbo',0)
# seis quadrinhos: colunas com divisória torta
_PN=[('estrada',.52,.52,1.5),('feixe',.52,.42,1.45),('gelo',.5,.5,1.35),('barco',.50,.42,1.55),('queda',.505,.52,2.1),('mao',.70,.50,1.35)]
_NP=(('O RAIO',AMAR),('O FEIXE',CIANO),('O GELO',BRA),('O MAR',CIANO),('A QUEDA',AMAR),('A MÃO',BRA))
_TP=(.36,.60,.84,1.05,1.26,1.47)
def _qpoly(i,f=14):
    co,li=i%3,i//3;d=70;cw=W/3;L=lambda j,y:cw*j+(d*(1-2*y/H) if 0<j<3 else (-60 if j==0 else 60));y0,y1=(li*H/2,(li+1)*H/2);g=f/2
    return [P2(L(co,y0)+g,y0+g),P2(L(co+1,y0)-g,y0+g),P2(L(co+1,y1)-g,y1-g),P2(L(co,y1)+g,y1-g)]
@functools.lru_cache(8)
def _mini(i):
    n,cx,cy,z=_PN[i];B=Tela();camera(B,n,cx,cy,z);return skia.Image.fromarray(B.a.copy(),skia.kRGBA_8888_ColorType)
def seis(T,t,g,nomes=True):
    c=T.c;c.clear(skia.Color(*ESC))
    for i in range(6):
        u=t-_TP[i]
        if u<=0:continue
        p=skia.Path();p.addPoly(_qpoly(i),True);b=p.getBounds();cx,cy=b.centerX(),b.centerY();k=1+.55*(1-sai(r(u,0,.13)));k=k if u>.13 else k;s=soco(u,.13,.07,.2)
        c.save();c.translate(cx,cy);c.scale(k*s,k*s);c.translate(-cx,-cy);c.save();c.clipPath(p,True);im=_mini(i);e=max(b.width()/W,b.height()/H)*(1.10+.05*u);c.translate(cx+14*math.sin(g+i),cy);c.scale(e,e);c.drawImage(im,-W/2,-H/2,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear));c.restore();c.drawPath(p,tin(BRA,1,9))
        if u<.1:c.save();c.clipPath(p,True);c.drawPaint(tin(BRA,1-u/.1));c.restore()
        if nomes and u>.1:letreiro(c,_NP[i][0],cx,b.bottom()-44,92,_NP[i][1],t=9,rot=-3)
        c.restore()
def c_seis(T,t,g):# 21.9 -> 24.3
    seis(T,t,g);j=max([_TP[i]+.13 for i in range(6) if t>=_TP[i]+.13] or [9]);abala(T.a,1,*treme(t,j,12,.2));corte(T,t,90,70,.09)
for i,k in enumerate(_TP):som(21.9+k+.12,'quadro',-1+.4*i)
_VX=[190,450,710,1210,1470,1730]
def _varal(c,t,g,luz,ys=250,e=1.05,trinca=0,bal=1.):
    p=skia.Path();p.moveTo(-40,60);p.cubicTo(500,170,1420,170,W+40,60);c.drawPath(p,tin(ESC,1,22));c.drawPath(p,tin((70,56,96),1,9))
    for i,x in enumerate(_VX):
        yy=60+110*3*.25*(1-((x-960)/1000)**2)+18;a=bal*4*math.sin(g*1.6+i*.9);c.save();c.translate(x,yy);c.rotate(a);c.drawLine(0,0,0,ys-150,tin(ESC,1,15));c.drawLine(0,0,0,ys-150,tin((120,104,150),1,6));c.save();c.translate(0,ys-150);c.rotate(180);lampada(c,0,-140*e-14,e,luz[i],t=g+i,trinca=trinca if i==5 else 0);c.restore();c.restore()
def c_vidas(T,t,g):# 24.3 -> 25.7 "você tem seis vidas"
    palco(T,g,'roxo');c=T.c;luz=[lim(elast(t-.10-i*.075,4,10)) for i in range(6)];_varal(c,t,g,luz)
    P=ator('vidas',2.5,[(0,dict(NEUTRO,te='voce',mex=-40,mey=20,mer=0,mez=1.3,cote=.4,td='punho',mdx=60,mdy=110,mdr=200,vira=0,luz=.2,ox=0,oy=0,crot=3)),(.38,dict(te='aberta',td='aberta',mex=-160,mey=-110,mer=-24,mez=1,mdx=160,mdy=-110,mdr=24,luz=1,lampy=-60,crot=0,boca=.5,se=-10,sd=-10))],[(0,'mey',-300),(.38,'y',-700)],semente=6,pisca=False);desenha(c,P(t),960,1040,.80)
    if t>.55:letreiro(c,'6 VIDAS',360,900,230,t=t-.55,rot=-6);letreiro(c,'SUAS',1590,900,190,BRA,t=t-.75,rot=5)
    vinheta(T.a,.4);pisca_(T,t,.5)
for i in range(6):som(24.42+i*.075,'lampada',-4+i*.6)
def c_ab(T,t,g):# 25.7 -> 29.3
    palco(T,g,'azul');c=T.c;ta,tb=2.30,2.92
    P=ator('ab',4.2,[(0,dict(NEUTRO,vira=0)),(.62,dict(te='aberta',mex=-205,mey=-40,mer=-10,mez=1.35,cote=.5,crot=6,abe=.8,abd=.8,se=6,sd=6)),(1.28,dict(APONTA,vira=0,pisca=0,mez=1,te='punho',mex=-60,mey=130,mer=188,luz=.4,abe=1,abd=1,se=-6,sd=-6,boca=.35)),(ta-.05,dict(ox=-1,vira=-.6,crot=-8,boca=0,te='aberta',mex=-140,mey=0,mer=-60,cote=.4)),(tb-.05,dict(ox=1,vira=.6,crot=9,td='aberta',mdx=140,mdy=0,mdr=60,cotd=-.4))],[(.62,'y',-250),(1.28,'cy',-200)],semente=8)
    if .62<t<1.6:
        kk=1-r(t,1.3,1.6);letreiro(c,'EU PARO',W/2,190,170,BRA,t=t-.66,rot=-3,some=1-kk)
    if t>1.30:letreiro(c,'E PERGUNTO',W/2,140,150,AMAR,t=t-1.34,rot=-3)
    carta(c,'A',None,370,600,1.12,t-ta,CA,rot=-6);carta(c,'B',None,1550,600,1.12,t-tb,CB,rot=6)
    if t>ta:letreiro(c,'OU',W/2,0,10,BRA) if False else None
    desenha(c,P(t),960,1030,.92);vinheta(T.a,.4);abala(T.a,1,*(treme(t,tb,12,.25) if t>tb else treme(t,ta,12,.25)));corte(T,t,0,60,.1)
som(26.35,'baquinho',0);som(28.03,'carta_',1);som(28.65,'carta_',2)
def c_cinco(T,t,g):# 29.3 -> 31.4
    palco(T,g,'verm');c=T.c;u=t-.12;contagem(c,W/2-330,540,300,max(.01,5-max(0,u-.25)*2.5),5,u,baixo=2)
    P=ator('cinco',3,[(0,dict(NEUTRO,te='punho',td='punho')),(.78,dict(te='punho',td='punho',mex=-150,mey=-20,mer=-40,cote=.5,mdx=60,mdy=130,mdr=172,cotd=-.35,boca=1.2,abe=.6,abd=.6,vira=-.5,se=-10,sd=-10,crot=-8,cy=-10))],[(.78,'y',-300),(.78,'cy',-240)],semente=9,pisca=False);q=P(t);o=desenha(c,q,1430,1040,.92)
    if t>.7:x,y=o['mao0'];megafone(c,x-10,y-16,.95*elast(t-.7,3,8),6*math.sin(g*22)*(t>.85)*.4)
    if t>.8:
        for i in range(3):R=150+((t*1.6+i/3)%1)*330;a=1-((t*1.6+i/3)%1);c.drawArc(skia.Rect.MakeLTRB(1120-R,590-R*.8,1120+R,590+R*.8),150,60,False,tin(AMAR,a,14))
        letreiro(c,'EM VOZ ALTA!',1330,215,170,t=t-.85,rot=-4,treme=3*math.exp(-(t-.85)*2))
    vinheta(T.a,.4);corte(T,t,0,60,.1)
for i in range(4):som(29.75+i*.4,'tique',1)
som(30.15,'estampa',-1)
def c_errou(T,t,g):# 31.4 -> 33.6
    tq=1.40;palco(T,g,'roxo');c=T.c;a=r(t,tq,tq+.05);piscar=(0 if int((t-.7)*14)%3==0 else 1) if .7<t<tq else 1-a;_varal(c,t,g,[1]*5+[piscar*1.],trinca=a)
    P=ator('errou',3,[(0,dict(NEUTRO,vira=.5,ox=1,oy=-.9,crot=-6,luz=.6)),(tq,dict(te='aberta',td='aberta',mex=-165,mey=-215,mer=22,cote=.5,mdx=165,mdy=-215,mdr=-22,cotd=-.5,abe=1.4,abd=1.4,se=-22,sd=-22,boca=.9,luz=0,casq=.5))],[(tq,'y',-200)],semente=10,pisca=False);desenha(c,P(t),950,1040,.82)
    letreiro(c,'ERROU?',400,820,250,VERM,cor2=(170,10,40),t=t-.10,rot=-7)
    if t>tq:
        if t<tq+.5:faiscas(c,_VX[5],330,t-tq,3,16,AMAR,300,0,math.pi)
        fumaca(c,_VX[5],330,_VX[5]+50,40,t-tq,.8);letreiro(c,'-1',1640,820,260,AMAR,t=t-tq-.05,rot=6)
        escurece(T,.42*math.exp(-(t-tq)*3)+.12)
    vinheta(T.a,.5);corte(T,t,0,60,.1);abala(T.a,1,*treme(t,tq,10,.3))
som(31.5,'erro',-1);som(32.8,'queima',1)
def c_bora(T,t,g):# 33.6 -> 36.3 : o personagem aponta; a lâmpada dele pisca e vira raio
    te=1.75;palco(T,g,'roxo');c=T.c
    P=ator('bora',4,[(0,dict(NEUTRO,te='voce',mex=-50,mey=10,mer=0,mez=1.35,cote=.4,crot=5,vira=-.1,luz=.5,abe=.85,abd=.85)),(.62,dict(APONTA,mez=1)),(te,dict(ox=.2,oy=-1,abe=1.35,abd=1.35,pisca=0,se=-18,sd=-18,te='aberta',mex=-140,mey=-30,mer=-40,crot=-4,boca=.5))],[(.62,'y',-760),(te,'cy',-200)],semente=11,pisca=False);q=P(t)
    if t>te-.1:q.luz=.2 if int(t*17)%2 else 1.3
    letreiro(c,'ATÉ ONDE',400,400,190,BRA,t=t-.42,rot=-6,some=r(t,te-.1,te+.1));letreiro(c,'VOCÊ CHEGA?',1545,430,150,t=t-.75,rot=5,some=r(t,te-.1,te+.1))
    o=desenha(c,q,960,1040,1.0);escurece(T,.55*r(t,te-.05,te+.25));lx,ly=o['lamp']
    if t>te+.32:
        u=t-te-.32;raio_t(c,u,lx+260,-60,lx,ly+20,40,46,d=.7,ramos=6);clarao(T,u,.9,.34)
    vinheta(T.a,.5)
    if t>te+.6:flash(T.a,entra(r(t,te+.62,te+.90)))
    abala(T.a,1,*treme(t,te+.32,26,.4));corte(T,t,0,60,.1)
som(34.2,'boing',-5);som(35.3,'zumbido',-3);som(35.66,'trovao_perto',2)
# ======================================================================= CASO 6 — O RAIO
def ceu(T,t,vel=1.,brilho=.55):V['283426'](T,1+t,vel,brilho,1.05,nit=.3,cor=.1)
def c_titulo(T,t,g):# 36.3 -> 37.25
    ceu(T,t);c=T.c;raio_t(c,t-.02,300,-40,420,900,7,30,.5);raio_t(c,t-.30,1640,-40,1560,820,9,30,.5);chuva(c,t,90);titulo(T,t+.10,6,'O RAIO',tam=290);vinheta(T.a,.5)
    if t<.22:flash(T.a,1-t/.22)
    abala(T.a,soco(t,.06,.08),*treme(t,.06,18))
som(36.42,'impacto',0)
def c_parque(T,t,g):# 37.25 -> 38.8
    camera(T,'parque',.5,.5,1.03+.07*t/1.6,dx=-22+24*t,dz=.08*t);c=T.c;placa(c,'ROY SULLIVAN',1330,800,170,t-.12,sem=14,rot=-3,sub='guarda de parque')
    vinheta(T.a,.5);pisca_(T,t,.7)
som(37.38,'placa',0)
def c_mapa(T,t,g):# 38.8 -> 40.4
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H/2),1200,[skia.Color(52,24,110),skia.Color(10,5,30)])));rg=np.random.default_rng(1)
    for x,y,s in zip(rg.uniform(0,W,120),rg.uniform(0,H,120),rg.uniform(1,3.4,120)):c.drawCircle(float(x),float(y),float(s),tin(BRA,.35+.35*math.sin(g*2+x)))
    e=suave(r(t,.0,.75));zz=suave(r(t,.35,1.15));on=globo(c,960,560,mix(430,1500,zz),mix(-58,-79.5,e),mix(5,38,e),{'United States of America':r(t,.5,.8)},limite=True)
    x,y,z=on(-78.35,38.53)
    if t>.72:placa(c,'SHENANDOAH',1290,330,120,t-.72,rot=3,sem=5,alvo=(x,y),sub='parque nacional, EUA')
    vinheta(T.a,.5);corte(T,t,0,60,.09)
som(39.55,'placa',-1)
def c_torre(T,t,g):# 40.4 -> 43.85
    tr=1.86;m=camera(T,'torre',.5,.5,1.03+.09*suave(t/3.4),dx=14*math.sin(t*.8),dz=.10*t/3.4,brilho=.62 if t<tr else .95);c=T.c;chuva(c,t,170)
    if t<1.75:letreiro(c,'1942',420,960,300,BRA,t=t-.18,rot=-5,some=r(t,1.6,1.75))
    if t>tr-.02:
        x,y=m(.5,.93);raio_t(c,t-tr,W*.72,-60,x+40,y-10,21,40,.6,ramos=6);clarao(T,t-tr,.9)
        if t>tr+.25:contador(c,1,t-tr-.28,300,900)
        if t>tr+.75:placa(c,'NA PERNA!',930,960,140,t-tr-.78,rot=-4,sem=8,alvo=m(.725,.86))
    vinheta(T.a,.55);abala(T.a,1,*treme(t,tr,26,.5));corte(T,t,0,60,.1)
som(40.6,'estampa',-2);som(42.27,'trovao_perto',3);som(42.55,'contador',-2);som(43.05,'placa',-3)
def c_azar(T,t,g):# 43.85 -> 45.5
    palco(T,g,'roxo');c=T.c;P=ator('azar',2.6,[(0,dict(NEUTRO,luz=.3)),(.12,dict(te='aberta',td='aberta',mex=-175,mey=10,mer=-68,cote=.5,mdx=175,mdy=10,mdr=68,cotd=-.5,cy=14,se=-14,sd=-14,abe=.62,abd=.62,crot=-9,ox=.2)),(.86,dict(crot=10,cy=22,ox=-.3))],[(.12,'cy',220),(.86,'cy',160)],semente=12,pisca=False);desenha(c,P(t),960,1030,1.0)
    letreiro(c,'AZAR.',420,470,230,t=t-.16,rot=-6);letreiro(c,'ACONTECE.',1560,500,160,BRA,t=t-.80,rot=5);vinheta(T.a,.4);corte(T,t,0,60,.09)
som(44.0,'pop',0);som(44.65,'pop2',0)
def c_estrada(T,t,g):# 45.5 -> 51.3
    c=T.c;tv=3.55
    if t<tv:
        m=camera(T,'estrada',.44+.05*t/3.5,.5,1.10+.05*t/3.5,dx=60-34*t,dy=4*math.sin(t*15)*(.6+.4*math.sin(t*4)),dz=.05,brilho=.9);chuva(c,t,190,22)
        if t<2.15:
            a=int(round(mix(1942,1969,suave(r(t,.28,1.30)))));s=soco(t,1.32,.12,.4);c.save();c.translate(620,300);c.scale(s,s);letreiro(c,str(a),0,70,330,AMAR if t>1.3 else BRA,rot=-3,t=9 if t>.1 else t+.02,some=r(t,1.95,2.15),treme=3 if .28<t<1.3 else 0);c.restore()
        for tt,x,sm in((2.35,1500,31),(3.0,520,32)):raio_t(c,t-tt,x,-40,x-90,H*.42,sm,16,.5);clarao(T,t-tt,.45,.35)
    else:
        u=t-tv;V['222308'](T,1.05+u*.62,1,1.,1.04+.04*u,nit=.35,cor=.18);clarao(T,u-.16,.4,.3)
        credito(c,'AlexPhoto83, Pixabay',u);chuva(c,t,80,16,a=.3)
    vinheta(T.a,.55);corte(T,t,0,70,.1)
for i in range(8):som(45.80+i*.125,'tique',-2)
som(46.82,'impacto',-1);som(47.9,'trovao_longe',-1);som(49.25,'trovao_medio',2)
def c_agora(T,t,g):# 51.3 -> 53.05
    ceu(T,6+t,1,.5);c=T.c;raio_t(c,t-.72,1500,-40,1640,760,51,26,.5);clarao(T,t-.72,.5,.35);chuva(c,t,120);raios(c,W/2,H*.5,14,BRA,.05,g*.05)
    P=ator('agora',3,[(0,dict(NEUTRO,te='punho',mex=-40,mey=60,mer=180,crot=0,vira=0,luz=.4)),(.42,dict(te='voce',mex=-165,mey=40,mer=0,mez=1.7,cote=.3,crot=6,cesc=1.05,abe=.75,abd=.75,se=10,sd=10,luz=1,lampy=-40))],[(.42,'mez',5),(.42,'cy',160)],semente=13,pisca=False);desenha(c,P(t),960,1060,1.08)
    letreiro(c,'AGORA É',350,450,175,BRA,t=t-.16,rot=-6);letreiro(c,'COM VOCÊ',1575,450,165,t=t-.62,rot=5);vinheta(T.a,.6);corte(T,t,0,60,.09);abala(T.a,soco(t,.44,.06))
som(51.8,'baquinho',1);som(52.02,'trovao_longe',-2)
_RA=((.12,300,560,61),(.52,1500,640,62),(.86,880,900,63),(1.22,1240,520,64),(1.55,460,960,65),(1.86,1700,980,66),(2.05,960,1080,67))
def c_raios(T,t,g):# 53.05 -> 55.45
    camera(T,'estrada',.5,.5,1.28+.05*t,dx=30-20*t,dy=3*math.sin(t*15),brilho=.62);c=T.c;chuva(c,t,210,22);j=9
    for tt,x,y,s in _RA:
        u=t-tt
        if u>=0:j=tt
        raio_t(c,u,x+(-1)**s*170,-60,x,y,s,20+22*y/1080,.42,ramos=5)
        if 0<=u<.4:faiscas(c,x,y,u,s,14,(236,220,255),330)
    clarao(T,t-j if j<9 else -1,.55,.25);vinheta(T.a,.6);abala(T.a,1,*treme(t,j,20,.25))
for i,(tt,x,y,s) in enumerate(_RA):som(53.05+tt,('trovao_longe','trovao_medio','raio_seco','trovao_medio','raio_seco','raio_seco','trovao_perto')[i],-5+i)
def _meia(T,n,lado,t,div,cx,z,cinza=0.,brilho=1.):
    """metade da tela com uma ilustração; div: x da divisória no meio da altura"""
    B=Tela();camera(B,n,cx,.5,z,dx=10*math.sin(t*.7+lado),dz=.05*math.sin(t*.4),brilho=brilho);o=B.a[...,:3]
    if cinza:m=o.mean(2,keepdims=True);o=(o*(1-.8*cinza)+m*.8*cinza)*(1-.45*cinza)
    return o
@functools.lru_cache(64)
def _masc(div):
    k=np.zeros((H,W),np.float32);d=90;cv2.fillPoly(k,[np.array([[int(div+d),0],[W+400,0],[W+400,H],[int(div-d),H]],np.int32)],1.,cv2.LINE_AA);return k[...,None]
T5=62.30
def _dilema(T,t,g,div=960.,certo=0.):
    sh=(div-960)/2;a=_meia(T,'opa',0,t,div,.5,1.0,0,1.05);b=_meia(T,'opb',1,t,div,.5,1.0,certo)
    dxa,dxb=min(-8,int(-470+sh*1.0)),int(480+sh);R=lambda o,d:cv2.warpAffine(o.astype(np.float32),np.float32([[1,0,d],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    k=_masc(int(div));T.a[...,:3]=(R(a,dxa)*(1-k)+R(b,dxb)*k).clip(0,255).astype(np.uint8);c=T.c
    for w,co in((34,ESC),(16,BRA)):c.drawLine(div+100,-60,div-100,H+60,tin(co,1,w))
def selo(c,L,x,y,t,cor,e=1.):
    if t<=0:return
    k=elast(t,2.6,6.5)*e;c.save();c.translate(x,y);c.scale(k,k);c.rotate(-4);c.drawCircle(10,14,138,tin(ESC,.7));c.drawCircle(0,0,140,tin(ESC));c.drawCircle(0,0,126,tin(cor));c.drawCircle(0,0,108,tin(BRA,.9,7));letreiro(c,L,-6,76,220,BRA,rot=0,t=9,fundo=None);c.restore()
def c_opcoes(T,t,g):# 55.45 -> 67.35
    c=T.c;tb=58.98-55.45;tc=T5-55.45
    if t<tb:
        k=0;camera(T,'opa',.5,.5,1.05+.05*t/3.5,dx=12*math.sin(t*.7),dz=.05*t,brilho=1.05);c=T.c;chuva(c,t,150)
        selo(c,'A',1000 if False else 230,360,t-.02,CA);placa(c,'DENTRO DO CARRO',620,900,150,t-1.2,cor=CA,letra=BRA,rot=-3,sem=5)
        if t>2.42:placa(c,'TUDO FECHADO',1440,760,110,t-2.45,cor=AMAR,rot=4,sem=8)
        vinheta(T.a,.5);corte(T,t,0,70,.1);vidas(c,t,g,entra_=t+.3);return
    u=t-tb;div=mix(W+200,960,suave(r(u,0,.32)));_dilema(T,t,g,div);chuva(c,t,170,16,a=.38)
    # relâmpago a cada segundo da contagem, cada vez mais perto
    n=t-tc
    if 0<=n<5:
        q=n%1;i=int(n);clarao(T,q,.16+.09*i,.32)
        x=(1500,360,1240,640,960)[i];raio_t(c,q,x+120,-50,x,(300,330,420,520,430)[i],70+i,12+5*i,.4,ramos=3)
    selo(c,'A',230,mix(360,330,r(u,0,.3)),9,CA);selo(c,'B',1690 if False else 1130+0,330,u-.12,CB) if False else selo(c,'B',1700,330,u-.12,CB)
    placa(c,'CARRO FECHADO',470,950,118,9 if u>.4 else u+.2,cor=CA,letra=BRA,rot=-3,sem=5)
    if u>1.55:placa(c,'DEBAIXO DA ÁRVORE',1410,850,104,u-1.58,cor=CB,letra=BRA,rot=3,sem=9)
    if n>-.35:pauseai(c,n+.35,960,118)
    if n>=0:contagem(c,960,560,205,max(0,5-n),5,n+.05,baixo=2)
    vinheta(T.a,.5);vidas(c,t,g,entra_=9);i6=.5+.5*math.sin(g*9)
    abala(T.a,1+.02*lim(n/5),*(treme(n%1,0,4+3*int(max(0,n)),.3) if 0<=n<5 else (0,0)))
som(55.5,'selo',0);som(56.7,'placa',-2);som(57.92,'porta_carro',0);som(59.0,'selo',1);som(60.57,'placa',-1);som(61.98,'estampa',-3)
for i in range(5):som(T5+i,'tique',2);som(T5+i+.02,('trovao_longe','trovao_medio','trovao_longe2','trovao_medio','trovao_longe')[i],-7+i)
def c_letraa(T,t,g):# 67.35 -> 68.6
    div=mix(960,W+260,suave(r(t,.30,.75)));_dilema(T,t,g,div,certo=lim(t*5));c=T.c;chuva(c,t,120,16,a=.35);selo(c,'A',mix(230,960,suave(r(t,.3,.7))),mix(330,480,suave(r(t,.3,.7))),9,CA,mix(1,2.1,volta(r(t,.3,.85))))
    if t>.62:raios(c,960,480,18,AMAR,.42*(1-r(t,.62,1.1)),t,1700,320);letreiro(c,'CERTA!',960,950,240,t=t-.62,rot=-3)
    vinheta(T.a,.5)
som(67.95,'certo',0);som(67.42,'impacto',-3)
# contorno do carro em fração da imagem (preenchido depois de ver a ilustração)
CARRO=dict(raio=(.50,.40),esq=[(.50,.40),(.40,.41),(.345,.52),(.235,.56),(.20,.66),(.235,.70),(.285,.735),(.285,.80)],dir=[(.50,.40),(.585,.42),(.655,.53),(.755,.58),(.79,.67),(.755,.70),(.715,.735),(.715,.80)],rosto=(.50,.50),chao=.80)
try:from pontos import CARRO
except ImportError:pass
def corrente(c,pts,t,larg_=1.,a=1.):
    """eletricidade que escorre por cima de um caminho: arcos vivos e contas de luz"""
    if t<=0 or a<=0:return
    p=np.array(pts,float);L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]);tot=L[-1]*sai(r(t,0,.55));n=max(2,int(tot/16));s=np.linspace(0,tot,n);q=np.stack([np.interp(s,L,p[:,0]),np.interp(s,L,p[:,1])],1);d=np.gradient(q,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-6;nn=np.stack([-d[:,1],d[:,0]],1);f=int(t*14)
    b=_pl([tuple(z) for z in q]);g=tin((90,170,255),.55*a,46*larg_);g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,16));c.drawPath(b,g);c.drawPath(b,tin((130,210,255),.9*a,15*larg_));c.drawPath(b,tin(BRA,a,6*larg_))
    for j in range(2):
        rg=np.random.default_rng(f*7+j);o=rg.normal(0,13*larg_,n);o[0]=0;z=q+nn*o[:,None];w=_pl([tuple(k) for k in z]);c.drawPath(w,tin(ESC,.55*a,8));c.drawPath(w,tin((214,236,255),a,4))
    for k in range(int(tot/120)+1):
        s0=(k*120+t*760)%max(1,tot);x,y=np.interp(s0,L,p[:,0]),np.interp(s0,L,p[:,1]);c.drawCircle(float(x),float(y),13*larg_,tin(ESC,a));c.drawCircle(float(x),float(y),9*larg_,tin(AMAR,a))
def _pl(P):
    q=skia.Path();q.moveTo(float(P[0][0]),float(P[0][1]))
    for x,y in P[1:]:q.lineTo(float(x),float(y))
    return q
JANF=[(484,232),(578,234),(600,262),(626,301),(487,302)]
def motorista(c,m,t,u):
    """o personagem sentado ao volante, visto pela janela fechada"""
    p=skia.Path();p.addPoly([P2(*m(x/1024,y/576)) for x,y in JANF],True);c.save();c.clipPath(p,True);c.drawPath(p,tin((34,26,60)))
    a,b=m(.53,.52),m(.53,.62);e=(b[1]-a[1])/57.6*.212
    P=ator('volante',5,[(0,dict(NEUTRO,luz=.4,lampy=50,vira=.5,ox=.5,crot=2)),(1.10,dict(oy=-1,abe=1.4,abd=1.4,se=-20,sd=-20,boca=.6)),(1.95,dict(vira=.1,ox=0,oy=0,abe=1,abd=1,se=0,sd=0,boca=0,luz=.8,td='joia',mdx=170,mdy=-10,mdr=10,cotd=-.4,pisca=1))],semente=21,pisca=False);X,Y=m(.527,.665);desenha(c,P(t),X,Y-4,e,sombra=False)
    q=skia.Path();q.addPoly([P2(*m(x/1024,y/576)) for x,y in((500,232),(530,232),(505,302),(487,302),(484,262))],True);c.drawPath(q,tin(BRA,.16));c.restore();c.drawPath(p,tin(ESC,1,7))
def c_metal(T,t,g):# 68.6 -> 72.3
    tr=1.10;z=1.05+.10*suave(t/3.7);m=camera(T,'perfil',.5,.55,z,dx=6*math.sin(t*.6),brilho=mix(1,.48,r(t,.2,.55)));c=T.c;grade_rx(c,t,(60,130,220)) if t>.25 else None;chuva(c,t,60,8,a=.18);E=[m(*p) for p in CARRO['esq']];D=[m(*p) for p in CARRO['dir']];x,y=m(*CARRO['raio']);motorista(c,m,t,t-tr)
    u=t-tr
    if t>.35 and u<.3:# a casca do carro acende
        for q in(E,D):w=_pl(q);c.drawPath(w,tin(AMAR,sai(r(t,.35,.7))*(1-r(u,0,.3)),12))
    if u>0:
        for k in range(3):raio_t(c,u-k*.86,x+60*(-1)**k,-60,x,y,80+k,40,.55,ramos=4)
        corrente(c,E,u-.06);corrente(c,D,u-.06)
        for q in(E,D):
            X,Y=q[-1]
            if u>.5:
                for i in range(5):
                    a=math.pi*(.12+.76*i/4);l=60+90*(((u*2.2+i*.23)%1));c.drawLine(X+math.cos(a)*20,Y+math.sin(a)*8,X+math.cos(a)*l*1.6,Y+math.sin(a)*l*.55,tin((150,215,255),.9*(1-((u*2.2+i*.23)%1)),9))
        X,Y=m(*CARRO['rosto']);k=elast(u-1.0,2.2,6)
        if k>.02:c.drawCircle(X,Y,128*k,tin(ESC,.9,22));c.drawCircle(X,Y,128*k,tin((80,230,120),1,11));placa(c,'AQUI DENTRO, NADA',390,300,96,u-1.05,cor=(80,230,120),rot=-4,sem=6,alvo=(X-110,Y-60))
        if u>.35:placa(c,'POR FORA',1590,300,130,u-.4,cor=(130,210,255),rot=4,sem=5,alvo=D[2])
        if u>1.75:placa(c,'ATÉ O CHÃO',1560,980,120,u-1.8,cor=AMAR,rot=-2,sem=11,alvo=(D[-1][0]+40,D[-1][1]+10))
    clarao(T,u,.75,.35);vinheta(T.a,.6);abala(T.a,1,*treme(t,tr,18,.4));corte(T,t,0,60,.1)
def grade_rx(c,g,cor=(40,120,200)):
    for i in range(0,W,96):c.drawLine(i,0,i,H,tin(cor,.16,2))
    for i in range(0,H,96):c.drawLine(0,i,W,i,tin(cor,.16,2))
som(68.85,'raiox',0);som(69.7,'trovao_perto',2);som(69.8,'corrente_el',0);som(70.75,'placa',-4);som(71.5,'placa',-3)
ARV=(.5,.45)
try:from pontos import ARV
except ImportError:pass
def c_arvore(T,t,g):# 72.3 -> 74.75
    tr=.18;m=camera(T,'arvore',.5,.5,1.16-.10*sai(t/2),dx=14*math.sin(t),dz=.09*t,brilho=.45 if t<tr else 1.);c=T.c;x,y=m(*ARV);raio_t(c,t-tr,x+330,-60,x,y,180,62,.75,ramos=6);raio_t(c,t-tr-.95,x-420,-60,x-20,y,190,34,.5,ramos=4);chuva(c,t,130);clarao(T,t-tr,.95,.4)
    if t>1.05:placa(c,'UM DOS PIORES LUGARES',W/2,955,140,t-1.1,cor=VERM,letra=BRA,rot=-2,sem=9)
    vinheta(T.a,.5);abala(T.a,1,*treme(t,tr,28,.5))
som(72.48,'raio_seco',3);som(72.6,'arvore_racha',1);som(73.4,'placa',-2)
def c_apaga(T,t,g):# 74.75 -> 77.45
    tq=1.42;palco(T,g,'roxo');c=T.c;a=r(t,tq,tq+.05);pi=(0 if int((t-.8)*14)%3==0 else 1) if .8<t<tq else 1-a;_varal(c,t,g,[1]*5+[pi],trinca=a)
    P=ator('apaga',3.4,[(0,dict(NEUTRO,te='punho',td='punho',vira=.2,ox=.7,oy=-.8,luz=.6)),(tq-.22,dict(td='aberta',mdx=150,mdy=-120,mdr=26,cotd=-.4)),(tq,dict(mdy=-90,mdr=10,cy=12,abe=.6,abd=.6,se=4,sd=4,luz=.2)),(tq+.45,dict(vira=0,ox=0,oy=0,td='punho',mdx=60,mdy=130,mdr=172,crot=7))],[(tq,'cy',120)],semente=15,pisca=False);desenha(c,P(t),950,1040,.82)
    selo(c,'B',330,720,t-.45,CB,1.25)
    if t>tq:
        if t<tq+.5:faiscas(c,_VX[5],330,t-tq,3,16,AMAR,300,0,math.pi)
        fumaca(c,_VX[5],330,_VX[5]+50,40,t-tq,.8);letreiro(c,'-1',1620,800,260,AMAR,t=t-tq-.05,rot=6);escurece(T,.36*math.exp(-(t-tq)*3)+.10)
    vinheta(T.a,.5);corte(T,t,0,60,.1);abala(T.a,1,*treme(t,tq,10,.3))
som(75.2,'selo',-3);som(76.17,'queima',0)
JAN=(.62,.42)
def c_janela(T,t,g):# 77.45 -> 81.0
    k=suave(r(t,2.05,2.75));camera(T,'janela',mix(.5,JAN[0],k),mix(.5,JAN[1],k),mix(1.03,1.34,k)+.04*t/3.5,dx=14*math.sin(t*.8),dy=3*math.sin(t*14)*.5,dz=.06*t/3);c=T.c;chuva(c,t,130,20)
    if t<2.0:placa(c,'O ROY TAMBÉM',480,930,130,t-.42,rot=-4,sem=6,cor=CA,letra=BRA)
    if t>2.45:placa(c,'JANELA ABERTA!',1400,930,150,t-2.5,cor=VERM,letra=BRA,rot=-3,sem=7)
    vinheta(T.a,.5);corte(T,t,0,60,.1)
som(77.9,'placa',-2);som(79.98,'vidro_desce',0);som(80.0,'erro',-3)
def c_entrou(T,t,g):# 81.0 -> 83.5 : o raio entra; os olhos dele fecham
    tr=.45;tq=1.42
    if t>tq+.32:T.fundo((0,0,0));return
    m=camera(T,'janela',JAN[0],JAN[1],1.36+.12*sai(r(t,tr,tr+.3)),dx=10*math.sin(t),brilho=.8);c=T.c;chuva(c,t,130,20);x,y=m(.68,.30)
    raio_t(c,t-tr,1980,-80,x,y,91,60,.7,ramos=7,nit=5);clarao(T,t-tr,1.,.5)
    vinheta(T.a,.6);abala(T.a,1,*treme(t,tr,40,.5))
    if t>tq:# pálpebras
        k=suave(r(t,tq,tq+.30));h=H*.56*k
        for s in(0,1):p=skia.Path();y0=-20 if s==0 else H+20;y1=h if s==0 else H-h;p.moveTo(-50,y0);p.lineTo(-50,y1*(1 if s==0 else 1));p.quadTo(W/2,y1+(170 if s==0 else -170)*(1-k*.6),W+50,y1);p.lineTo(W+50,y0);p.close();c.drawPath(p,tin((0,0,0)))
som(81.45,'trovao_perto',4);som(82.55,'abafado',0)
def c_sobr(T,t,g):# 83.5 -> 85.4
    m=camera(T,'sobrancelha',.5,.46,1.05+.10*suave(t/2),dx=8*math.sin(t),dz=.06*t);c=T.c
    if t>.35:placa(c,'CADÊ?',1580,330,170,t-.4,cor=AMAR,rot=6,sem=9,alvo=m(*SOB[1]));placa(c,'AS SOBRANCELHAS!',1370,930,120,t-.85,cor=VERM,letra=BRA,rot=-3,sem=4)
    vinheta(T.a,.5)
    if t<.18:escurece(T,1-t/.18)
SOB=((.42,.40),(.58,.40),(.62,.16))
try:from pontos import SOB
except ImportError:pass
som(83.95,'pop',2);som(84.4,'placa',-2)
def c_preci(T,t,g):# 85.4 -> 88.6
    k=sai(r(t,.0,1.62));camera(T,'precipicio',mix(.30,.52,k),.5,mix(1.5,1.03,k),dx=mix(-50,10,k),dy=3*math.sin(t*22)*(1-k),dz=.05);c=T.c;chuva(c,t,120)
    if t>1.6:contador(c,2,t-2.35,300,900) if t>2.23 else None
    vinheta(T.a,.6);abala(T.a,1,0,0,1.8*math.exp(-max(0,t-1.5)*3)*math.sin(max(0,t-1.5)*11)*(t>1.5));corte(T,t,0,90,.12)
som(85.45,'motor_',0);som(86.95,'freio',0);som(87.4,'pedrinhas',1);som(87.72,'contador',-1)
def c_quintal(T,t,g):# 88.6 -> 90.9
    tr=.72;m=camera(T,'quintal',.5,.5,1.03+.07*t/2.3,dx=16*math.sin(t),dz=.07*t,brilho=1 if t>tr else .97);c=T.c;clarao(T,t-tr,.9);x,y=m(.153,.13);X,Y=m(.565,.40);raio_t(c,t-tr,x+150,-60,x,y,61,40,.5,ramos=2);raio_t(c,t-tr-.06,x+30,y+10,X,Y,62,46,.75,ramos=5)
    contador(c,3,t-.30,300,900);vinheta(T.a,.4);corte(T,t,0,60,.1);abala(T.a,1,*treme(t,tr,24,.45))
som(88.88,'contador',0);som(89.3,'raio_seco',2)
def chamas(c,x,y,e,t,n=5,sem=2):
    """foguinho de desenho que dança"""
    y+=34*e;c.saveLayer(None,None)
    for cam,(co,es) in enumerate((((ESC),1.22),((255,96,20),1.),((255,190,20),.66),((255,246,180),.34))):
        p=skia.Path()
        for i in range(n):
            u=(i+.5)/n;X=x+(u-.5)*230*e;h=(150+60*math.sin(math.pi*u))*e*es*(.82+.24*math.sin(t*13+i*2.1)+.14*math.sin(t*21+i*3.7));w=58*e*es*(1.05);o=22*e*math.sin(t*9+i*1.7);q=skia.Path();q.moveTo(X-w,y);q.cubicTo(X-w*1.15,y-h*.45,X-w*.1+o*.4,y-h*.55,X+o,y-h);q.cubicTo(X+w*.25+o*.3,y-h*.6,X+w*1.15,y-h*.4,X+w,y);q.cubicTo(X+w*.6,y+22*e*es,X-w*.6,y+22*e*es,X-w,y);p=q if i==0 else une(p,q)
        c.drawPath(p,tin(co)) if cam else (c.drawPath(p,tin(ESC)),)
    p=skia.Paint(BlendMode=skia.BlendMode.kDstIn);p.setShader(skia.GradientShader.MakeLinear([(0,y-62*e),(0,y-6*e)],[skia.ColorWHITE,skia.Color(255,255,255,0)]));c.drawPaint(p);c.restore()
def c_posto(T,t,g):# 90.9 -> 94.6
    m=camera(T,'posto',.5,mix(.5,.42,suave(r(t,1.9,2.8))),1.03+.16*suave(r(t,1.9,2.8))+.02*t,dx=12*math.sin(t*.8),dz=.06);c=T.c;contador(c,4,t-.28,300,900) if t<2.3 else None
    if POSTO and t>2.3:chamas(c,*m(*POSTO),1.05*elast(t-2.3,3,7),t)
    if t>2.45:letreiro(c,'FOGO NO CABELO!',W/2,960,170,t=t-2.5,rot=-2,cor=(255,150,30))
    vinheta(T.a,.45);corte(T,t,0,60,.1)
POSTO=None
try:from pontos import POSTO
except ImportError:pass
som(91.16,'contador',1);som(91.3,'raio_seco',0);som(93.35,'fosforo',1);som(93.7,'foguinho',0)
def c_lata(T,t,g):# 94.6 -> 97.6
    m=camera(T,'lata',.5,.5,1.02+.16*suave(t/3),dx=10*math.sin(t*.9),dy=4*math.sin(t*13)*.7,dz=.07*t/3);c=T.c
    if t>1.55:placa(c,'LATA DE ÁGUA',1440,250,140,t-1.6,rot=4,sem=5,alvo=m(*LATA))
    if t>2.25:placa(c,'DE CINTO E TUDO',430,930,110,t-2.3,cor=CIANO,rot=-4,sem=8)
    vinheta(T.a,.45);corte(T,t,0,60,.1)
LATA=(.55,.42)
try:from pontos import LATA
except ImportError:pass
som(96.2,'lata_agua',0);som(96.95,'cinto',0)
@functools.lru_cache(4)
def _morro(k):
    rg=np.random.default_rng(k);N=int(W*2.2);x=np.arange(N);y=np.zeros(N)
    for f,a in((1.,90),(2.3,46),(5.1,20)):y+=a*np.sin(6.2832*x/ (N)*round(f*2)+rg.uniform(0,6))
    return y
def _fundo_fuga(c,t,vel):
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H*.8)],[skia.Color(66,150,232),skia.Color(206,236,255)])))
    for k,(y0,co,v) in enumerate(((560,(96,140,190),.12),(650,(70,124,120),.28),(740,(56,140,80),.55))):
        y=_morro(k+3);N=len(y);o=int(t*vel*v)%N;ix=(np.arange(0,W+20,16)+o)%N;p=skia.Path();p.addPoly([P2(0,H)]+[P2(float(i*16),float(y0-y[j])) for i,j in enumerate(ix)]+[P2(W+20,H)],True);c.drawPath(p,tin(co));c.drawPath(p,tin(ESC,.85,8))
        if k==2:
            for i in range(9):
                x=((i*331-t*vel*v)%(W+500))-220;j=int(x+o)%N;Y=y0-y[j]+30;h=110+40*(i%3)
                for q in range(3):
                    w=(74-18*q);tri=skia.Path();tri.addPoly([P2(x-w,Y-h*.27*q),P2(x+w,Y-h*.27*q),P2(x,Y-h*.27*q-h*.62)],True);c.drawPath(tri,tin(ESC,1,12));c.drawPath(tri,tin((30,104,66)))
    c.drawRect(skia.Rect.MakeLTRB(-10,820,W+10,H+10),tin((70,66,84)));c.drawLine(-10,820,W+10,820,tin(ESC,1,12))
    for i in range(9):x=((i*270-t*vel)%(270*9))-150;c.drawRoundRect(skia.Rect.MakeXYWH(x,945,150,22),6,6,tin(AMAR))
    for i in range(14):x=((i*170-t*vel)%(170*14))-150;c.drawRect(skia.Rect.MakeXYWH(x,770,22,76),tin(ESC));c.drawRect(skia.Rect.MakeXYWH(x+5,775,12,70),tin((226,228,238)))
    c.drawRect(skia.Rect.MakeLTRB(-10,784,W+10,812),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-10,789,W+10,807),tin((200,204,220)))
@functools.lru_cache(1)
def _camio():
    """a caminhonete recortada, com vidro escuro e o Roy ao volante"""
    b=rec('camc').copy();h,w=b.shape[:2];s=skia.Surface(w,h);c=s.getCanvas();f=lambda x,y:((x-49)*w/928,(y-85)*h/382)# medidas da ilustração de 1024x576
    vid=(b[...,:3].min(2)>205)&(b[...,3]>200);jan=np.zeros((h,w),bool);(x0,y0),(x1,y1)=f(474,120),f(626,206);jan[int(y0):int(y1),int(x0):int(x1)]=True;vid&=jan;vid=cv2.dilate(vid.astype(np.uint8),np.ones((5,5)))>0
    k=w/928;c.scale(k,k);c.translate(-49,-85);o=skia.Paint(Color=skia.Color(38,34,66),AntiAlias=True);c.drawRect(skia.Rect.MakeLTRB(470,115,630,210),o)
    def P(co,st=0):return skia.Paint(Color=skia.Color(*co),AntiAlias=True,Style=skia.Paint.kStroke_Style if st else skia.Paint.kFill_Style,StrokeWidth=st or 0)
    for d,co in((4,ESC),(0,(128,132,140))):c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(518-d,180-d,572+d,230),16,16),P(co))
    for d,co in((3.5,ESC),(0,(236,176,134))):c.drawOval(skia.Rect.MakeLTRB(530-d,150-d,562+d,190+d),P(co))
    c.drawOval(skia.Rect.MakeLTRB(551,163,555,168),P(ESC));c.drawOval(skia.Rect.MakeLTRB(552,178,560,183),P(ESC));c.drawLine(547,158,557,156,P((90,90,96),2.5))
    for d,co in((3.5,ESC),(0,(206,164,100))):c.drawOval(skia.Rect.MakeLTRB(518-d,146-d,574+d,157+d),P(co));c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(530-d,133-d,562+d,152),8,8),P(co))
    c.drawRect(skia.Rect.MakeLTRB(530,146,562,151),P((70,52,36)))
    im=s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType);b[vid,:3]=im[vid,:3];return b
def c_nuvem(T,t,g):# 97.6 -> 101.05 : a nuvem espia e depois persegue
    tv=2.42;c=T.c
    if t<tv:
        k=suave(r(t,.75,1.9));camera(T,'nuvem',.5,mix(.62,.42,k),mix(1.35,1.06,k),dx=12*math.sin(t),dy=mix(-60,0,k),dz=.07*k)
        if t<1.0:letreiro(c,'1 ANO DEPOIS',W/2,960,190,BRA,t=t-.18,rot=-3,some=r(t,.85,1.0))
        if t>1.95:letreiro(c,'ELA VIU ELE.',W/2,960,170,t=t-1.95,rot=-2) if False else None
        vinheta(T.a,.4);corte(T,t,0,60,.1);return
    u=t-tv;_fundo_fuga(c,g,1900);a=rec('nuvemc');b=_camio();e=900/b.shape[1];x=mix(1050,1290,suave(u))
    cola(T,a,mix(-420,560,volta(r(u,.05,.85)))+22*math.sin(g*2.2),mix(300,330,u)+20*math.sin(g*3.1),760/a.shape[1],5*math.sin(g*2.4),flip=NUVF)
    c.drawOval(skia.Rect.MakeLTRB(x-430,905,x+430,955),tin(ESC,.45));cola(T,b,x,930-b.shape[0]*e/2+7*abs(math.sin(g*14)),e,1.6*math.sin(g*14.5)-1)
    for i in range(5):
        f=(g*3+i/5)%1;X=x-430-260*f;c.drawCircle(X,925-40*f,40*f+10,tin(ESC,.8*(1-f)));c.drawCircle(X,925-40*f,33*f+7,tin((214,204,196),1-f))
    for i in range(7):y=200+i*90;x0=((i*577-g*4200)%(W+900))-500;c.drawLine(x0,y,x0+320,y,tin(BRA,.5,7))
    raio_t(c,(u-.55)%.6 if u>.55 else -1,560,520,mix(640,860,r(u,.5,1.3)),935,int(u*10)+100,20,.35,ramos=3);corte(T,u,0,120,.12);vinheta(T.a,.35)
NUVF=False
try:from pontos import NUVF
except ImportError:pass
som(97.85,'estampa',-3);som(98.9,'nuvem_',0);som(100.02,'motor_',1);som(100.6,'trovao_medio',-1)
def c_escapou(T,t,g):# 101.05 -> 103.8
    k=suave(r(t,1.35,2.4));camera(T,'escapou',mix(.5,max(ESCA[0],.40),k),mix(.5,max(ESCA[1],.40),k),mix(1.04,1.32,k),dx=12*math.sin(t),dz=.05*t);c=T.c
    if t<1.5:placa(c,'UFA!',1500 if ESCA[0]<.5 else 420,300,190,t-.45,cor=(90,220,120),rot=5,sem=7)
    vinheta(T.a,.35);corte(T,t,0,60,.1)
ESCA=(.30,.38)
try:from pontos import ESCA
except ImportError:pass
som(101.55,'expira',-3);som(102.75,'porta_carro',0);som(103.35,'trovao_longe',-3)
def c_quinto(T,t,g):# 103.8 -> 104.95
    tr=.12;m=camera(T,'escapou',max(ESCA[0],.40),max(ESCA[1],.40),1.36,dx=8*math.sin(t),brilho=.55 if t>tr+.1 else 1.);c=T.c;x,y=m(ESCA[0],ESCA[1]-.10);raio_t(c,t-tr,x+50,-60,x,y,120,64,.75,ramos=6);clarao(T,t-tr,1.,.45);contador(c,5,t-.30,960,860,1.35);vinheta(T.a,.6);abala(T.a,1,*treme(t,tr,36,.5))
som(103.92,'raio_seco',4);som(104.12,'contador',1)
def c_banho(T,t,g):# 104.95 -> 107.9
    if t<1.32:
        m=camera(T,'fogo7',.5,.42,1.16+.05*t,dx=8*math.sin(t),dz=.05);c=T.c
        if FOGO7:chamas(c,*m(*FOGO7),1.5,g)
        letreiro(c,'CABELO EM CHAMAS',W/2,1000,135,(255,150,30),t=t-.22,rot=-2);vinheta(T.a,.45);corte(T,t,0,60,.1);return
    u=t-1.32;camera(T,'banho',.5,.5,1.14-.08*sai(u),dx=10*math.sin(u*2),dz=.07*u);c=T.c;rg=np.random.default_rng(4)
    for i in range(26):
        a=rg.uniform(-2.9,-.2);v=rg.uniform(300,900);f=(u*1.5+rg.uniform(0,1))%1;x,y=W*.5+math.cos(a)*(v*f+190),H*.27+math.sin(a)*v*f*.6+900*f*f;s=rg.uniform(8,22)*(1-f*.4);c.drawCircle(x,y,s+4,tin(ESC));c.drawCircle(x,y,s,tin((130,214,255)));c.drawCircle(x-s*.3,y-s*.3,s*.3,tin(BRA))
    if u>.25:letreiro(c,'TSSSSS!',1500,300,190,CIANO,t=u-.28,rot=7,treme=3)
    vinheta(T.a,.4);corte(T,u,90,90,.1)
FOGO7=None
try:from pontos import FOGO7
except ImportError:pass
som(105.05,'fosforo',2);som(106.32,'balde_',-4);som(107.05,'vapor',0)
def c_sexto(T,t,g):# 107.9 -> 109.1
    ceu(T,9+t,1,.5);c=T.c;tr=.20;raio_t(c,t-tr,1230,-60,1120,640,130,58,.6,ramos=6)
    P=ator('sexto',2,[(0,dict(NEUTRO,vira=.4,ox=1,oy=-.6,abe=1.2,abd=1.2)),(tr,dict(te='aberta',td='aberta',mex=-160,mey=-130,mer=-30,cote=.4,mdx=120,mdy=-150,mdr=20,cotd=-.4,boca=1,abe=1.4,abd=1.4,se=-24,sd=-24,vira=.6,crot=-14,pdx=130,pex=-20))],[(tr,'y',-1100),(tr,'rot',-60),(tr,'x',-500)],semente=16,pisca=False);desenha(c,P(t),560,1010,.92)
    chuva(c,t,120);clarao(T,t-tr,.9);contador(c,6,t-.34,1250,700,1.75);vinheta(T.a,.55);abala(T.a,1,*treme(t,tr,26,.4))
som(108.0,'raio_seco',-6);som(108.26,'contador',-5)
def c_pesca(T,t,g):# 109.1 -> 111.15
    camera(T,'pesca',.5,.5,1.03+.08*t/2,dx=14*math.sin(t*.8),dz=.07*t);c=T.c;q=T.a[...,:3];k=suave(r(t,.6,1.6))*.25;q[:]=cv2.convertScaleAbs(q,alpha=1-k);contador(c,7,t-.38,300,900) if t>.26 else None;vinheta(T.a,.4);corte(T,t,0,60,.1)
    if t>1.66:clarao(T,t-1.70,1.,.4)
som(109.48,'contador',-1);som(110.92,'trovao_perto',2)
def c_denovo(T,t,g):# 111.15 -> 113.45
    m=camera(T,'fogo7',.5,.45,1.04+.10*suave(t/2.3),dx=6*math.sin(t),dz=.05);c=T.c
    if FOGO7:chamas(c,*m(*FOGO7),1.45,g)
    letreiro(c,'DE NOVO.',W/2,985,165,BRA,t=t-1.42,rot=-2)
    vinheta(T.a,.45)
    if t<.2:flash(T.a,1-t/.2)
som(111.2,'fosforo',1);som(111.5,'foguinho',1);som(112.6,'baquinho',-1)
def c_urso(T,t,g):# 113.45 -> 116.7 : chicote para o lado, urso de verdade, e os dois se encarando
    c=T.c
    if t<.80:
        k=entra(r(t,.45,.80));camera(T,'pesca',mix(.42,.60,k),.52,1.2,dx=-30*k);borrao(T.a,170*k,0);return
    u=t-.80
    if u<1.75:V['930'](T,URS+u,1,1.03,1.03+.03*u,nit=.5,cor=.2);credito(c,'Pixabay',u);corte(T,u,0,150,.14);vinheta(T.a,.5);return
    v=u-1.75;m=camera(T,'urso',.5,.5,1.03+.02*v)
    c=T.c
    for x in(.42,.56):X,Y=m(x,.22);letreiro(c,'!' ,X,max(170,Y),190,VERM if x>.5 else AMAR,t=v-.10,rot=8 if x>.5 else -8)
    vinheta(T.a,.4);pisca_(T,v,.7)
URS=3.
try:from pontos import URS
except ImportError:pass
som(113.95,'agua_pe',-1);som(115.2,'peixe',1);som(116.05,'silencio_urso',0)
def c_galho(T,t,g):# 116.7 -> 119.85
    tp=1.78;m=camera(T,'galho',.5,.5,1.03+.07*suave(t/3),dx=14*math.sin(t),dz=.07*t);c=T.c
    if t<1.4:placa(c,'SEGUNDO O ROY...',960,960,130,t-.15,rot=-3,sem=6)
    if t>tp:
        x,y=m(*GALHO);k=elast(t-tp,3,7);c.save();c.translate(x,y);c.scale(k,k);estouro(c,10,14,250,ESC,15,4,0,lb=0);estouro(c,0,0,240,AMAR,15,4,0,lb=14);estouro(c,0,0,170,BRA,15,6,12,lb=0);letreiro(c,'POU!',0,62,190,VERM,cor2=(170,10,40),rot=-7,t=9,fundo=None);c.restore()
    vinheta(T.a,.4);corte(T,t,0,60,.1);abala(T.a,soco(t,tp,.06),*treme(t,tp,26,.4))
GALHO=(.52,.36)
try:from pontos import GALHO
except ImportError:pass
som(118.48,'paulada',3);som(118.75,'urso_',2)
def c_livro(T,t,g):# 119.85 -> 121.8
    palco(T,g,'verm');c=T.c;k=elast(t,2.0,6);ab=suave(r(t,.15,.65));c.save();c.translate(960,560);c.scale(k,k);c.rotate(-3)
    for l in(-1,1):
        wx=560 if l>0 else mix(-0,560,ab);q=skia.Rect.MakeLTRB(0,-350,wx,340) if l>0 else skia.Rect.MakeLTRB(-wx,-350,0,340);c.drawRoundRect(q.makeOutset(26,26).makeOffset(8,14),20,20,tin(ESC));c.drawRoundRect(q.makeOutset(14,14),16,16,tin((170,30,50)));c.drawRect(q,tin((252,246,226)))
        for i in range(4):c.drawLine(l*14,-350+6,l*14,340,tin((180,160,120),.12,30-i*7))
    if ab>.9:
        for i in range(9):c.drawLine(-500,-150+i*48,-70-(i*53)%130,-150+i*48,tin((150,140,130),.7,9))
        texto(c,'RECORDES',-285,-215,84,ESC,'Bangers')
    raiozinho(c,190,-120,1.35);letreiro(c,'7',385,-20,330,VERM,cor2=(170,10,40),rot=0,t=t-.35,fundo=None);letreiro(c,'RAIOS',280,150,150,ESC,cor2=ESC,borda=(252,246,226),rot=0,t=9,fundo=None);texto(c,'o homem mais atingido',280,225,42,(70,56,60));texto(c,'por raios no mundo',280,272,42,(70,56,60));c.restore();vinheta(T.a,.4);corte(T,t,0,60,.1)
    if t>.75:carimbo(c,'RECORDE MUNDIAL',670,770,t-.8,-8,tam=84)
som(119.95,'papel',0);som(120.68,'carimbo',1)
_CH=[123.30-121.8+i*.265 for i in range(7)]
def c_chefe(T,t,g):# 121.8 -> 126.35
    j=[x for x in _CH if t>=x];u=t-j[-1] if j else 9;camera(T,'chefe',.5,.5,1.03+.05*t/4.5+.02*math.exp(-u*9),dx=10*math.sin(t*.7),dz=.05*t/4);c=T.c;n=len(j)
    for i in range(n):
        x,y=330+i*210,mix(930,930,1);v=t-_CH[i];k=1+.9*(1-sai(r(v,0,.10)));c.save();c.translate(x,y);c.scale(k,k);c.rotate((-9,6,-4,10,-7,4,-10)[i]);c.drawCircle(6,9,92,tin(ESC,.5));c.drawCircle(0,0,92,tin((250,246,236)));c.drawCircle(0,0,82,tin(VERM,1,10));raiozinho(c,0,2,.62,cor=VERM);c.restore()
    if t>3.55:placa(c,'E ELE VIU? ZERO',470,300,130,t-3.6,cor=VERM,letra=BRA,rot=-4,sem=10)
    vinheta(T.a,.4);corte(T,t,0,60,.1);abala(T.a,1,*(treme(u,0,7,.14)))
for x in _CH:som(121.8+x,'carimbo_leve',0)
som(125.4,'erro',0)
def c_acredita(T,t,g):# 126.35 -> 129.4
    palco(T,g,'azul');c=T.c;P=ator('acredita',4,[(0,dict(PENSA,pisca=0,luz=.35,lampy=0,vira=0,ox=0,oy=0,se=8,sd=-14,abd=1.15,abe=.7)),(1.2,dict(ox=-1,vira=-.4)),(1.9,dict(ox=1,vira=.4)),(2.55,dict(ox=0,vira=0,crot=12))],[(0,'y',-300)],semente=17,pisca=False);desenha(c,P(t),960,985,.84)
    letreiro(c,'VOCÊ ACREDITA?',W/2,155,160,t=t-.12,rot=-2);botao(c,'SIM',370,600,440,220,(40,180,90),t-.62,.5+.5*math.sin(max(0,t-1.4)*5) if 1.4<t<2 else 0,rot=-5);botao(c,'NÃO',1550,600,440,220,(230,50,60),t-.85,.5+.5*math.sin(max(0,t-2.0)*5) if 2<t<2.6 else 0,rot=5)
    if t>1.55:placa(c,'CONTA NOS COMENTÁRIOS',W/2,985,84,t-1.55,rot=-1.5,sem=8)
    vinheta(T.a,.4);corte(T,t,0,60,.1)
som(126.95,'pop',0);som(127.2,'pop2',0)
def c_trilha(T,t,g):# 129.4 -> 132.75
    tr=.86;m=camera(T,'trilha',.5,.5,1.03+.08*t/3.3,dx=16*math.sin(t*.6),dy=4*math.sin(t*5.5),dz=.07*t/3);c=T.c;clarao(T,t-tr,.30,.4);x,y=m(*TRI);raio_t(c,t-tr,x+14,y-170,x,y,140,9,.6,ramos=2)
    if t>2.3:placa(c,'O CHEFE',1420,930,120,t-2.35,cor=CIANO,rot=3,sem=7,alvo=m(*TRI2))
    if .2<t:placa(c,'O ROY',470,930,120,t-1.95,rot=-4,sem=6,alvo=m(*TRI1)) if t>1.95 else None
    vinheta(T.a,.4);corte(T,t,0,60,.1)
TRI,TRI1,TRI2=(.75,.30),(.38,.45),(.60,.45)
try:from pontos import TRI,TRI1,TRI2
except ImportError:pass
som(130.35,'trovao_longe',1);som(131.4,'passos_',-2)
def c_tchau(T,t,g):# 132.75 -> 135.85
    k=suave(r(t,1.4,2.4));camera(T,'tchau',mix(.5,TCH[0],k),mix(.5,TCH[1],k),mix(1.03,1.22,k),dx=mix(-24,20,t/3),dy=5*abs(math.sin(t*9)),dz=.06*t/3);c=T.c
    if t>1.62:balao(c,*TCHB,t-1.65);letreiro(c,'ATÉ MAIS TARDE, ROY!',TCHB[0],TCHB[1]+32,92,ESC,cor2=ESC,borda=BRA,fundo=None,rot=0,t=t-1.75) if t>1.75 else None
    vinheta(T.a,.4);corte(T,t,0,60,.1)
TCH=(.6,.45);TCHB=(700,210,860,190,(1080,400))
try:from pontos import TCH,TCHB
except ImportError:pass
som(134.4,'pop',1);som(133.0,'passos_',1)
def c_fim(T,t,g):# 135.85 -> 138.93 : o guarda-chuva com ponta de metal; o clarão fecha num ponto e vira o feixe
    tj=1.62;tr=2.02;c=T.c
    if t<tr+.18:
        ceu(T,8.5+t,1,.55);c=T.c;chuva(c,t,150)
        P=ator('fim',3.2,[(0,dict(NEUTRO,te='segura',mex=-110,mey=30,mer=-4,cote=.4,vira=-.1,luz=.5,crot=4)),(.62,dict(ox=-.4,oy=-1,crot=-6,abe=1.1,abd=1.1)),(1.02,dict(abe=1.45,abd=1.45,se=-24,sd=-24,boca=.7,ox=-.3)),(tj-.14,dict(mex=-60,mey=-10)),(tj,dict(te='aberta',td='aberta',mex=-190,mey=-110,mer=-60,mdx=120,mdy=-60,mdr=30,cotd=-.4,crot=8,tomba=8))],[(1.02,'cy',-220),(tj,'x',500)],semente=18,pisca=False);q=P(t);o=desenha(c,q,960,1030,.92)
        x,y=o['mao0'];u=t-tj
        if u<0:guardachuva(c,x,y+10,.80,-6+3*math.sin(g*3),elast(t+.03,2.6,6) if t<1 else 1,ponta=max(0,t-.70) if t>.70 else 0)
        else:gx,gy=x-1150*u-60,y-900*u+1500*u*u;guardachuva(c,gx,gy+10,.80,-6-560*u,1,ponta=1)
        if t>tr:
            u=t-tr;gx,gy=300,260;raio_t(c,u,gx+80,-60,gx,gy,150,70,.6,ramos=5);clarao(T,u,.9,.5)
        vinheta(T.a,.5);abala(T.a,1,*treme(t,tr,34,.4));corte(T,t,0,60,.1);flash(T.a,entra(r(t,tr+.02,tr+.18)));return
    u=t-tr-.18;k=suave(r(u,.04,.50));T.fundo((4,16,14))
    for i in range(5):# corredor de metal que se adivinha no escuro
        s=.16*(1.8**i);c.drawOval(skia.Rect.MakeLTRB(W/2-960*s,H/2-600*s,W/2+960*s,H/2+600*s),tin((30,96,84),.55*k*(1-i*.12),5+i*2))
    h=mix(1300,5,k);w=mix(2300,2300,k)*(1-suave(r(u,.55,.86))*.985);p=tin((200,240,255),.8);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,18+h*.05));c.drawOval(skia.Rect.MakeLTRB(W/2-w/2-10,H/2-h/2-12,W/2+w/2+10,H/2+h/2+12),p);c.drawOval(skia.Rect.MakeLTRB(W/2-w/2,H/2-h/2,W/2+w/2,H/2+h/2),tin(BRA))
som(135.95,'guardachuva',1);som(136.6,'metalzinho',-2);som(137.45,'pano',0);som(137.87,'trovao_perto',4);som(138.12,'feixe_',0)
CENAS=[(0,c_mao),(3.3,c_navio),(5.9,c_corredor),(9.2,c_alcanca),(11.72,c_aperto),(13.4,c_tres),(17.1,c_como),(19.3,c_guarda),(21.9,c_seis),(24.3,c_vidas),(25.7,c_ab),(29.3,c_cinco),(31.4,c_errou),(33.6,c_bora),
(36.3,c_titulo),(37.25,c_parque),(38.8,c_mapa),(40.4,c_torre),(43.85,c_azar),(45.5,c_estrada),(51.3,c_agora),(53.05,c_raios),(55.45,c_opcoes),(67.35,c_letraa),(68.6,c_metal),(72.3,c_arvore),(74.75,c_apaga),(77.45,c_janela),(81.0,c_entrou),(83.5,c_sobr),(85.4,c_preci),
(88.6,c_quintal),(90.9,c_posto),(94.6,c_lata),(97.6,c_nuvem),(101.05,c_escapou),(103.8,c_quinto),(104.95,c_banho),(107.9,c_sexto),(109.1,c_pesca),(111.15,c_denovo),(113.45,c_urso),(116.7,c_galho),(119.85,c_livro),(121.8,c_chefe),(126.35,c_acredita),(129.4,c_trilha),(132.75,c_tchau),(135.85,c_fim)]
INI,FIM=0.,138.93
def quadro(T,g):
    i=max(k for k,(a,_) in enumerate(CENAS) if a<=g+.0209);T.c.resetMatrix();T.c.restoreToCount(1);CENAS[i][1](T,max(0.,g-CENAS[i][0]),g);return T.a[...,:3]
