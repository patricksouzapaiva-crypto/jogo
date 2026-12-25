"""Caso 6: o ornitorrinco (tempos em voz.wav; t é o tempo dentro da cena)."""
from pec4 import *
from cenas4 import img4,selo_,bracom,M
from mais import mapa,folhinha,ficha
ESPC='Wikimedia Commons (CC BY-SA 3.0)'
def c6_titulo(T,t,g):palco(T,g,'azul');titulo(T,t,6,'A PIADA')
def c6_piada(T,t,g):lento(T,'or_nada',t,3.85,.75,z0=1.04,z1=1.16,d=1.9,cx=.5,cy=.45);t>.9 and letreiro(T.c,'?',1560,520,420,t=t-.9,rot=9)
def _dupla(T,t,g,a,b,ra,rb,sa,sb):
    """tela dividida na diagonal: o bicho que todo mundo conhece e o pedaço igual no ornitorrinco"""
    c=T.c;b(T,t);B=T.a[...,:3].copy();a(T,t);A=T.a[...,:3];k=sai(r(t,0,.16));x=mix(-300,W/2,k);m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.int32([(x+90,0),(W,0),(W,H),(x-90,H)])],255);A[m>0]=B[m>0]
    c.drawLine(x+92,-10,x-92,H+10,tin(ESC,1,26));c.drawLine(x+92,-10,x-92,H+10,tin(AMAR,1,10));letreiro(c,sa,W*.24,960,ra,BRA,t=t-.1,rot=-2);letreiro(c,sb,W*.76,960,rb,t=t-.3,rot=-2);vinheta(T.a,.35)
def _meio(T,arq,cx,cy,z,lado,t,cr=None):
    """meia tela: centraliza o ponto da foto no meio da metade esquerda (-1) ou direita (1)"""
    g=img(arq);h,w=g.shape[:2];s=min(w/W,h/H)/z;m=cv2.warpAffine(np.asarray(g),np.float32([[1/s,0,W/2+lado*W/4-cx*w/s],[0,1/s,H/2-cy*h/s]]),(W,H),flags=cv2.INTER_LINEAR if s<1.3 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE);T.a[...,:3]=m
def c6_bico(T,t,g):
    _dupla(T,t,g,lambda T,t:_meio(T,'pato13',.655,.20,1.75+.1*t,-1,t),lambda T,t:_meio(T,'bico',.46,.55,1.02+.05*t,1,t),150,130,'PATO','ORNITORRINCO');credito(T.c,CR['or_bico3'],t)
def c6_rabo(T,t,g):
    def b(T,t):TEMP['_rb']=(V['or_nada4'].quadro(1.75+t*.45),None);_meio(T,'_rb',.52,.42,1.02+.04*t,1,t)
    _dupla(T,t,g,lambda T,t:_meio(T,'castor14',.68,.44,1.55+.08*t,-1,t),b,150,130,'CASTOR','ORNITORRINCO');credito(T.c,CR['or_nada4'],t)
def c6_ovo(T,t,g):
    lento(T,'or_toca',t,3.35,.62,z0=1.05,z1=1.12,cx=.7,cy=.6,cred=True);c=T.c
    for i,(x,y,e,ro) in enumerate(((300,860,1.35,-9),(520,905,1.5,7))):
        u=t-.10-i*.16
        if u>0:k=volta(r(u,0,.22),2.4);ovo(c,x,y+160*(1-k),e*k,ro+5*math.sin(u*16)*math.exp(-u*5))
    letreiro(c,'E BOTA OVO',470,420,170,t=t-.18,rot=-4)
def c6_mapa(T,t,g):
    k=suave(r(t,.25,1.9));mapa(T,t,(134,-22),(20,34),440,560,{'Australia':1,'United Kingdom':1},arco=((149,-34),(0,51.5),max(.02,k)),ini=.35,dur=1.7);c=T.c;letreiro(c,'INGLATERRA',430,250,140,BRA,t=t-1.75,rot=-3);t>1.75 and None
def c6_doca(T,t,g):m=img4(T,'doca',t,.5,.52,1.05,1.20,2.1,cx1=.52,cy1=.55);placa(T.c,'1799',300,150,170,t-.12,rot=-4,sem=3)
def c6_shaw(T,t,g):m=img4(T,'shaw',t,.5,.5,1.04,1.20,3.9,cx1=.56,cy1=.45);placa(T.c,'GEORGE SHAW',470,880,112,t-.55,rot=-2,sem=4,sub='cientista do Museu Britânico')
_COST=[(.213,.485),(.232,.535),(.252,.585),(.263,.640)]
_COS2=[(.655,.225),(.690,.275),(.715,.330)]
def _ponto(c,P,k,solto=0.):
    """linha de costura grossa: a linha comprida e os pontinhos atravessados"""
    q=vaso_(P)if len(P)>2 else None;L=skia.PathMeasure(q,False).getLength();n=int(L/46)
    if k<=0:return
    a=1-solto;pq=parcial(q,k);c.save();c.translate(0,260*solto*solto);c.drawPath(pq,tin(BRA,.95*a,15));c.drawPath(pq,tin((210,30,44),a,8))
    pm=skia.PathMeasure(q,False)
    for i in range(n+1):
        d=(i+.5)*L/(n+1)
        if d>L*k:break
        o=pm.getPosTan(d);p,tg=o;nx,ny=-tg.y(),tg.x();ro=solto*(140+i*37);c.save();c.translate(p.x(),p.y()+solto*solto*(120+i*31%90));c.rotate(ro);e=30;l_=(nx*e,ny*e);c.drawLine(-l_[0],-l_[1],l_[0],l_[1],tin(ESC,a,21));c.drawLine(-l_[0],-l_[1],l_[0],l_[1],tin(AMAR,a,11));c.restore()
    c.restore()
def _costura(T,t,g,solto=0.,k=1.):
    m=foto(T,'orni19',t,.40,.46,1.35,1.42,3,.40,.46,vin=.45,corta=False);c=T.c;P1=[m(*p) for p in _COST];P2_=[m(*p) for p in _COS2]
    _ponto(c,P1,k,solto);_ponto(c,P2_,r(k,.35,1),solto);return m
def c6_costura(T,t,g):# 51.94 -> 54.96
    m=_costura(T,t,g,k=suave(r(t,.15,1.5)));c=T.c;placa(c,'PATO',330,250,150,t-1.42,rot=-4,sem=3,alvo=m(.16,.56));placa(c,'OUTRO BICHO',1480,860,130,t-2.0,cor=CIANO,rot=3,sem=5,alvo=m(.48,.42));corte(T,t,0,60,.1)
def c6_zero(T,t,g):# 54.96 -> 56.42
    _costura(T,3+t,g,solto=suave(r(t,.0,.75)));selo_(T.c,'0 PONTOS',1290,830,t-.42,tam=210,rot=-7)
def c6_estranho(T,t,g):lento(T,'or_frente',t,7.0,.9,z0=1.05,z1=1.45,d=1.3,cx=.45,cy=.42)
def c6_teta(T,t,g):lento(T,'or_filhote',t,3.2,1.,z0=1.1,z1=1.2,d=1.6,cx=.5,cy=.4,cor=0);placa(T.c,'CÂMERA DENTRO DA TOCA',480,970,74,t-.1,rot=-1,sem=2)
def c6_leite(T,t,g):# 59.21 -> 61.99 : o leite sai pela pele
    m=lento(T,'or_filhote3',t,4.6,.9,z0=1.12,z1=1.24,d=2.8,cx=.72,cy=.62,cor=0);c=T.c;x,y=m(.74,.66);rg=np.random.default_rng(4)
    for i in range(16):
        a,b=rg.uniform(-250,250),rg.uniform(-60,150);d0=.15+i*.09;u=t-d0
        if u<=0:continue
        e=sai(r(u,0,.5));dy=34*r(u,.5,2.4)**2;px,py=x+a,y+b+dy;s=(8+9*rg.random())*e;p=tin((255,250,214),.35);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,12));c.drawCircle(px,py,s*2.1,p);gt=skia.Path();gt.moveTo(px,py-s*2.0);gt.cubicTo(px+s*.5,py-s,px+s,py-s*.2,px+s,py+s*.3);gt.cubicTo(px+s,py+s*1.3,px-s,py+s*1.3,px-s,py+s*.3);gt.cubicTo(px-s,py-s*.2,px-s*.5,py-s,px,py-s*2.0);gt.close();c.drawPath(gt,tin(ESC,.8,5));c.drawPath(gt,tin((255,252,232)));c.drawCircle(px-s*.3,py,s*.25,tin(BRA))
    laco(c,x-10,y+30,330,170,t-.30,rot=8);placa(c,'O LEITE SAI PELA PELE',560,190,92,t-.45,rot=-2,sem=6)
def c6_caca(T,t,g):# 61.99 -> 63.45
    lento(T,'or_frente',t,3.0,.9,z0=1.1,z1=1.25,d=1.5,cx=.6,cy=.4);placa(T.c,'OLHOS FECHADOS',470,940,110,t-.75,rot=-2,sem=3)
def _faisca(c,a,b,sem,cor=CIANO,w=7,amp=26,al=1.):
    rg=np.random.default_rng(sem);q=skia.Path();q.moveTo(*a);n=7;L=math.hypot(b[0]-a[0],b[1]-a[1])+1e-6;nx,ny=-(b[1]-a[1])/L,(b[0]-a[0])/L
    for i in range(1,n):o=rg.uniform(-amp,amp);u=i/n;q.lineTo(mix(a[0],b[0],u)+nx*o,mix(a[1],b[1],u)+ny*o)
    q.lineTo(*b);brilhante(c,q,cor,w,al)
def c6_poros(T,t,g):# 63.45 -> 64.95 : os sensores no bico
    m=lento(T,'or_poros',t,.6,.6,z0=1.1,z1=1.35,d=1.5,cx=.45,cy=.5);c=T.c;rg=np.random.default_rng(int(g*12))
    for i in range(4):x,y=m(rg.uniform(.25,.75),rg.uniform(.15,.85));_faisca(c,(x,y),(x+rg.uniform(-190,190),y+rg.uniform(-150,150)),int(g*12)*7+i,w=6)
    placa(c,'SENSORES DE ELETRICIDADE',620,945,84,t-.12,cor=CIANO,rot=-1.5,sem=5,sub='na pele do bico')
_BIC=[(4.6,(.79,.60)),(4.9,(.80,.60)),(5.2,(.76,.55)),(5.5,(.71,.61)),(5.8,(.67,.79)),(6.1,(.69,.89))]
def c6_lama(T,t,g):# 64.95 -> 66.41 : os bichinhos na lama e o bico captando
    ss=4.6+t*.72;m=lento(T,'or_fundo2',t,4.6,.72,z0=1.06,z1=1.12,d=1.5,brilho=1.35);c=T.c;x=float(np.interp(ss,[a for a,_ in _BIC],[p[0] for _,p in _BIC]));y=float(np.interp(ss,[a for a,_ in _BIC],[p[1] for _,p in _BIC]));bx,by=m(x,y)
    for i,(u,v) in enumerate(((.30,.90),(.52,.95),(.90,.88))):
        px,py=m(u,v);k=r(t,.05+i*.14,.3+i*.14)
        if k<=0:continue
        for j in range(3):f=((g*1.5+j/3+i*.2)%1);c.drawCircle(px,py,14+120*f,tin(CIANO,(1-f)*.95*k,8*(1-f)+2))
        c.drawCircle(px,py,13,tin(ESC,k));c.drawCircle(px,py,9,tin(AMAR,k));_faisca(c,(px,py-6),(bx,by),int(g*14)*5+i,al=.8*k,w=5,amp=34)
def c6_brilha(T,t,g):# 66.41 -> 70.16 : luz ultravioleta (simulação)
    cam=dict(cx=mix(.50,.47,t/3.8),cy=.47,z=1.05+.09*t/3.8,dz=.05*t/3);ac=1.80;esc=suave(r(t,.1,1.1));camera(T,'orni19',**cam);A=T.a[...,:3].astype(np.float32);y=A.mean(2,keepdims=True);A=A*(1-esc)+y*np.float32([.16,.12,.50])*esc
    if t>ac-.35:
        camera(T,'orni19uv',**cam);B=T.a[...,:3].astype(np.float32);x=mix(-500,W+700,suave(r(t,ac-.35,ac+.55)));u=((x-(np.arange(W)+0))/380.).clip(0,1)[None,:,None];puls=1+.10*math.sin(g*3.2)*r(t,ac+.6,ac+1.2);A=A*(1-u)+(B*puls)*u;fe=np.exp(-((np.arange(W)-x)/120.)**2)[None,:,None];A+=fe*np.float32([120,60,255])*.75
    T.a[...,:3]=A.clip(0,255).astype(np.uint8);c=T.c;vinheta(T.a,.45);corte(T,t,0,60,.09);credito(c,fotos.credito('orni19')+', iNaturalist',t+.05)
    placa(c,'LUZ ULTRAVIOLETA',1390,950,92,t-.55,cor=(190,130,255),rot=-2,sem=4)
    if t>ac:placa(c,'SIMULAÇÃO',250,1010,50,t-ac,cor=(235,235,245),rot=0,sem=2);letreiro(c,'ELE BRILHA',620,250,190,BIO,t=t-ac-.05,rot=-4)
def c6_colo(T,t,g):lento(T,'or_colo',t,.0,.72,z0=1.02,z1=1.16,d=2,cx=.62,cy=.5,fim=1.42)
def c6_pegou(T,t,g):# 72.10 -> 74.13 : e um homem pegou (silêncio)
    img4(T,'pega',t,.5,.5,1.05,1.12,1.0,brilho=1-.35*r(t,.7,1.6),vin=.6+.3*r(t,.7,1.5));k=r(t,1.55,1.85)
    if k:T.a[...,:3]=(T.a[...,:3]*(1-k)).astype(np.uint8)
def c6_1991(T,t,g):img4(T,'pesca',t,.5,.5,1.03,1.13,2.4,dx=16*(t/2.3-.5));placa(T.c,'AUSTRÁLIA',1240,900,130,t-.05,rot=-3,sem=3,sub='1991')if t<1.06 else placa(T.c,'1991',1240,835,170,t-1.06,rot=-3,sem=5,sub='AUSTRÁLIA')
def c6_pescador(T,t,g):lento(T,'pescador',t,3.5,1,z0=1.2,z1=1.32,d=1.2,cx=.30,cy=.72)
def c6_tronco(T,t,g):# 77.45 -> 79.77
    lento(T,'or_tronco',t,2.45,.38,z0=1.03,z1=1.12,d=2.3,cx=.55,cy=.4)
def c6_ajuda(T,t,g):# 79.77 -> 82.13
    img4(T,'pega',t,.52,.42,1.12,1.32,2.4,cx1=.58,cy1=.40);u=t-.55;c=T.c
    if u>0:e=elast(u,2.6,7);c.save();c.translate(1500,215);c.scale(e,e);estouro(c,8,12,0.1,ESC,lb=0);q=skia.Path();q.addOval(skia.Rect.MakeLTRB(-250,-135,250,120));q.moveTo(-190,55);q.lineTo(-395,28);q.lineTo(-190,-55);q.close();q=skia.Op(q,q,skia.PathOp.kUnion_PathOp);c.drawPath(q,tin(ESC,1,16));c.drawPath(q,tin(BRA));texto(c,'coitadinho...',0,14,78,ESC,'Bangers');c.restore()
def c6_macho(T,t,g):# 82.13 -> 84.75 : a pata de trás do macho
    m=lento(T,'or_nada4',t,.9,.55,z0=1.12,z1=1.55,d=2.6,cx=.62,cy=.72,brilho=1-.12*r(t,1,2.4));c=T.c;laco(c,*m(float(np.interp(.9+t*.55,[.8,1.7,2.4],[.74,.73,.68])),float(np.interp(.9+t*.55,[.8,1.7,2.4],[.52,.63,.65]))),230,190,t-1.30,rot=-12)
_GL=(.365,.545)
def _anat(c,m,t,g,k,oco=0.,ven=0.):
    """ossos, esporão, canal e bolsa de veneno por cima da foto real"""
    e=abs(m(.2,.5)[0]-m(.1,.5)[0])/190.
    def L(P,w,a=1.):
        q=vaso_([m(*p) for p in P]) if len(P)>2 else skia.Path().addPoly([P2(*m(*p)) for p in P],False);p=tin((90,180,255),.35*a*k,w*2.2*e);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,w*.7*e));c.drawPath(q,p);c.drawPath(q,tin((190,226,255),.85*a*k,w*e));c.drawPath(q,tin((240,250,255),.8*a*k,w*.45*e))
    L([(.20,.42),(.29,.47),(.385,.60)],30);L([(.385,.60),(.47,.565),(.575,.455)],26);L([(.40,.635),(.49,.60),(.585,.475)],14)
    for P in ([(.60,.44),(.68,.40),(.735,.335)],[(.61,.44),(.71,.395),(.79,.345)],[(.615,.45),(.73,.42),(.825,.395)],[(.615,.465),(.72,.47),(.82,.46)],[(.61,.48),(.67,.54),(.735,.60)]):L(P,12)
    L([(.546,.414),(.584,.436)],15);L([(.584,.436),(.612,.452)],22);L([(.580,.462),(.612,.472)],20)
    for p in((.385,.60),(.58,.455),(.735,.335),(.79,.345),(.825,.395),(.82,.46),(.735,.60)):x,y=m(*p);c.drawCircle(x,y,17*e,tin((225,242,255),.9*k))
    # esporão
    A,B,C_=m(.545,.392),m(.548,.436),m(.474,.446);q=skia.Path();q.moveTo(*A);q.quadTo(*m(.505,.392),*C_);q.quadTo(*m(.515,.436),*B);q.close();kk=sai(r(t,.12,.45));p=tin(AMAR,.6*kk,26*e);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,18*e));c.drawPath(q,p);c.drawPath(q,tin((255,246,214),.96*kk));c.drawPath(q,tin(ESC,kk,13*e));c.drawPath(q,tin(AMAR,kk,7*e))
    can=vaso_([m(*p) for p in(_GL,(.43,.575),(.505,.545),(.548,.47),(.540,.414),(.505,.414),(.480,.443))])
    if oco>0:c.drawPath(vaso_([m(*p) for p in((.546,.414),(.515,.410),(.478,.443))]),tin(ESC,.9*oco,12*e))
    gk=sai(r(ven,0,.25))
    if gk>0:
        x,y=m(*_GL);b=1+.05*math.sin(g*7);c.save();c.translate(x,y);c.rotate(-28);c.scale(gk*b*e,gk*b*e);q=skia.Path();q.moveTo(-92,-6);q.cubicTo(-96,-66,-10,-74,34,-48);q.cubicTo(84,-22,104,24,70,46);q.cubicTo(40,64,26,22,-14,30);q.cubicTo(-60,40,-90,36,-92,-6);q.close();p=tin((90,255,120),.55,44);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,26));c.drawPath(q,p);c.drawPath(q,tin(ESC,1,18));c.drawPath(q,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(-10,-24),110,[skia.Color(214,255,170),skia.Color(40,186,84)])));c.drawPath(q,tin(AMAR,1,8))
        for i in range(5):c.drawCircle(-50+i*26,-22+10*math.sin(g*5+i*2),8,tin(BRA,.55))
        c.restore();c.drawPath(can,tin(ESC,gk,17*e));qq=parcial(can,r(ven,.15,1.1));brilhante(c,qq,(90,255,120),9*e)
        if ven>.6:
            for j in range(5):
                u=((g*.9+j/5)%1)*r(ven,.15,1.1);p=noponto(can,u);c.drawCircle(p.x(),p.y(),9*e,tin((225,255,200)))
        if ven>1.1:
            x,y=m(.474,.447);f=((ven-1.1)*1.05)%1;c.drawCircle(x,y+f*f*330*e,(9+7*(1-f))*e*min(1,f*5),tin(ESC));c.drawCircle(x,y+f*f*330*e,(6+6*(1-f))*e*min(1,f*5),tin((90,255,120)))
def c6_raiox(T,t,g):# 84.75 -> 89.81 : a foto real vira raio-X
    k1=suave(r(t,.65,1.55));k2=suave(r(t,2.75,3.6));z=mix(mix(1.10,2.25,k1),1.38,k2);cx=mix(mix(.50,.545,k1),.50,k2);cy=mix(mix(.46,.43,k1),.50,k2);m=camera(T,'esporao',cx,cy,z);k=suave(r(t,.10,.55));A=T.a[...,:3].astype(np.float32);y=A.mean(2,keepdims=True)
    X=(y*.62+14)*np.float32([.22,.52,1.05])+np.float32([4,10,34]);x=mix(-300,W+200,k);u=((x-np.arange(W))/200).clip(0,1)[None,:,None];T.a[...,:3]=(A*(1-u)+X*u+np.exp(-((np.arange(W)-x)/40.)**2)[None,:,None]*np.float32([90,220,255])*(k<1)).clip(0,255).astype(np.uint8);c=T.c
    for xx in range(0,W+1,96):c.drawLine(xx,0,xx,H,tin(CIANO,.05*k,2))
    for yy in range(0,H+1,96):c.drawLine(0,yy,W,yy,tin(CIANO,.05*k,2))
    _anat(c,m,t,g,k,oco=r(t,1.05,1.25),ven=max(0,t-3.15));vinheta(T.a,.55);corte(T,t,0,60,.09);credito(c,ESPC,t)
    if t<2.85:
        if t<1.1:placa(c,'ESPORÃO',400,880,140,t-.12,rot=-3,sem=3,alvo=m(.485,.44))
        elif t<2.0:placa(c,'OCO',430,790,170,t-1.12,rot=-3,sem=4,alvo=m(.51,.42),sub='como uma agulha')
        else:placa(c,'AFIADO',430,820,160,t-2.05,rot=2,sem=5,alvo=m(.476,.446))
    else:placa(c,'BOLSA DE VENENO',480,170,110,t-3.35,cor=VERDE,rot=-2,sem=6,alvo=m(*_GL))
def _esp(c,x,y,rot,e,g):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);q=skia.Path();q.moveTo(0,0);q.cubicTo(-60,-120,-210,-190,-560,-190);q.lineTo(-560,170);q.cubicTo(-330,140,-130,90,0,0);q.close();c.drawPath(q,tin(BRA,1,54));c.drawPath(q,tin(ESC,1,30));c.drawPath(q,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,-190),P2(0,170)],[skia.Color(255,248,222),skia.Color(214,178,112)])));h=skia.Path();h.moveTo(-60,-22);h.cubicTo(-180,-70,-320,-40,-560,-30);brilhante(c,h,(90,255,120),16)
    f=skia.Path();f.moveTo(-470,-230);f.lineTo(-900,-260);f.lineTo(-900,240);f.lineTo(-480,205);f.cubicTo(-520,60,-510,-90,-470,-230);f.close();c.drawPath(f,tin(BRA,1,54));c.drawPath(f,tin(ESC,1,30));c.drawPath(f,tin((92,64,46)))
    for i in range(6):c.drawLine(-520-i*56,-190+20*(i%2),-560-i*56,-110+20*(i%2),tin((48,30,24),1,10));c.drawLine(-540-i*56,40,-575-i*56,120,tin((48,30,24),1,10))
    c.restore()
def c6_entra(T,t,g):# 89.81 -> 93.37
    c=T.c
    if t<1.35:
        c.drawPaint(tin((34,8,44)));raios(c,W/2,H/2,20,(255,70,80),.35,g*40);k=entra(r(t,.35,1.30));a=sai(r(t,0,.28));d=mix(1500,760,a)-k*690;_esp(c,W/2-d,520,4,1.02,g);c.save();c.translate(W,0);c.scale(-1,1);_esp(c,W/2-d,600,-3,1.02,g);c.restore();letreiro(c,'DOIS',W/2,240,230,BRA,t=t-.12,rot=-3)if t<1.2 else None;vinheta(T.a,.5);return
    u=t-1.35
    if u<.09:T.a[...,:3]=255;raios(c,W/2,H/2,16,ESC,1);return
    s=14*(1-r(u,.09,.6));m=img4(T,'pega',u,.5,.6,1.75,1.85,1.2,dx=int(s*math.sin(g*61)),dy=int(s*math.cos(g*53)),corta=False,vin=.8);A=T.a[...,:3].astype(np.float32);k=1-r(u,.09,1.0);y=A.mean(2,keepdims=True);T.a[...,:3]=(A*(1-k)+y*np.float32([1.25,.22,.26])*k).clip(0,255).astype(np.uint8);q=suave(r(u,.85,1.25))
    if q:T.a[...,:3]=(T.a[...,:3]*(1-q)).astype(np.uint8)
    if q>.4:
        b=max(0,math.sin(g*6.6))**2
        for x in(-120,120):
            p=tin((255,50,60),.8*q*(.5+.5*b));p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,26));c.drawCircle(W/2+x,H/2,34+10*b,p);c.drawCircle(W/2+x,H/2,13,tin((255,120,120),q))
def c6_guerra(T,t,g):img4(T,'guerra',t,.5,.5,1.05,1.18,2.4,dx=14*(t-1),dz=.1)
def c6_dor(T,t,g):# 95.7 -> 98.29
    palco(T,g,'verm');c=T.c;k1=sai(r(t,.12,.6))*.52;k2=.12+1.1*entra(r(t,.75,1.45));est=r(t,1.42,1.5);j=(1-r(t,1.45,2.1))*est;x=8*j*math.sin(g*70)
    letreiro(c,'DOR',W/2-10,560,230,BRA,t=t-.02,rot=-2);barra(c,560,880,640,210,k1,(255,176,40),'ESTILHAÇO',t,g=g);barra(c,1330+x,880,640,210,min(k2,1),(255,52,60),'ORNITORRINCO',t-.08,g=g)
    if est:
        estouro(c,1330+x,250,215*elast(t-1.42,2.5,7),(255,52,60),16,4,g*18,lb=14);texto(c,'!!!',1330+x,300,150,BRA,'Bangers');rg=np.random.default_rng(3);u=t-1.42
        for i in range(16):a=rg.uniform(-math.pi,0);v=rg.uniform(500,1100);px=1330+math.cos(a)*v*u;py=250+math.sin(a)*v*u+900*u*u;c.drawCircle(px,py,rg.uniform(8,22),tin(ESC));c.drawCircle(px,py,rg.uniform(5,16),tin((255,90,70)))
    vinheta(T.a,.4);corte(T,t,0,60,.09)
def c6_hosp(T,t,g):img4(T,'hospital',t,.5,.5,1.04,1.16,1.6);placa(T.c,'MORFINA',420,900,140,t-.76,rot=-3,sem=3)
def c6_morfina(T,t,g):# 99.87 -> 101.71 : contador e seringa
    palco(T,g,'azul');c=T.c;k=suave(r(t,.12,1.15));c.save();c.translate(W/2-160,640);c.rotate(-8);q=skia.Rect.MakeLTRB(-430,-95,430,95);c.drawRoundRect(q.makeOffset(12,18),26,26,tin(ESC,.5));emb=mix(400,-330,k)
    c.drawLine(emb,0,760,0,tin(ESC,1,44));c.drawLine(emb,0,760,0,tin((214,220,236),1,24));c.drawRoundRect(skia.Rect.MakeLTRB(740-(400-emb)*.0,-86,785,86),14,14,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(749,-77,776,77),8,8,tin((214,220,236)));c.drawLine(-430,0,-760,0,tin(ESC,1,22));c.drawLine(-430,0,-752,0,tin((230,236,248),1,9));c.drawRoundRect(skia.Rect.MakeLTRB(-505,-40,-420,40),10,10,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-496,-31,-425,31),6,6,tin((96,190,255)))
    c.drawRoundRect(q.makeOutset(10,10),30,30,tin(ESC));c.drawRoundRect(q,24,24,tin((236,246,255)));c.save();c.clipRRect(skia.RRect.MakeRectXY(q,24,24),True);c.drawRect(skia.Rect.MakeLTRB(-430,-95,emb,95),tin((126,214,255)));c.drawRect(skia.Rect.MakeLTRB(emb-14,-95,emb+26,95),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-430,-74,430,-46),tin(BRA,.7));c.restore()
    for i in range(1,10):c.drawLine(-430+i*86,95,-430+i*86,95-(46 if i%5==0 else 28),tin(ESC,1,7))
    c.restore();letreiro(c,f'{int(round(30*k))} mg',W/2-60,360,300,t=9,rot=-4);letreiro(c,'EM UMA HORA',W/2+180,950,130,BRA,t=t-.95,rot=-2);vinheta(T.a,.4);corte(T,t,0,60,.09)
def c6_nada(T,t,g):# 101.71 -> 102.65
    palco(T,g,'verm');c=T.c;barra(c,1330,880,640,210,1-.05*sai(r(t,.1,.4)),(255,52,60),'DOR',9,g=g);P=ator('nada',1.1,[(0,dict(NEUTRO,te='aberta',td='aberta',mex=-130,mey=30,mer=-70,mdx=130,mdy=30,mdr=70,se=-10,sd=-10,abe=.75,abd=.75,cy=6,crot=-6))],[],semente=4,pisca=False);desenha(c,P(t),560,1050,1.05);letreiro(c,'QUASE NADA',1180,200,170,BRA,t=t-.02,rot=-3);vinheta(T.a,.4);corte(T,t,0,60,.09)
_MD=None
def _mao():
    global _MD
    if _MD is None:
        cp=lambda a,b,ra,rb:M.capsula(a,b,ra,rb);q=skia.Path();q.addRoundRect(skia.Rect.MakeLTRB(-130,-130,120,130),64,64);L=[q]
        for a,b,ra,rb in(((60,-92),(300,-150),39,31),((80,-34),(352,-58),41,32),((80,30),(338,34),40,31),((60,92),(284,118),36,27),((-60,-100),(116,-262),44,33)):L.append(cp((-a[0]+0,a[1]),(-b[0],b[1]),ra,rb) if 0 else cp(a,b,ra,rb))
        f=skia.Path();f.moveTo(-90,-104);f.cubicTo(-220,-92,-420,-120,-1300,-190);f.lineTo(-1300,200);f.cubicTo(-420,136,-220,100,-90,108);f.close();o=f
        for x in L:o=skia.Op(o,x,skia.PathOp.kUnion_PathOp)
        _MD=o
    return _MD
def c6_punhox(T,t,g):# 102.65 -> 106.05 : a dor viaja pelo nervo até anestesiarem o punho inteiro
    fundorx(T,g);c=T.c;blo=1.62;q=_mao();c.save();c.translate(1270,560);c.scale(1.12,1.12);c.drawPath(q,tin(AMAR,1,20));c.drawPath(q,tin((24,60,130)));c.save();c.clipPath(q,True);p=tin((120,190,255),.35,60);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,22));c.drawPath(q,p)
    os_=lambda P,w:[c.drawPath(vaso_(P) if len(P)>2 else skia.Path().addPoly([P2(*k_) for k_ in P],False),tin(co,al,wd)) for co,al,wd in(((120,190,255),.45,w*1.5),((214,236,255),.75,w))]
    os_([(-1300,-90),(-700,-60),(-150,-40)],56);os_([(-1300,96),(-700,66),(-150,46)],40)
    for a,b in(((-20,-70),(280,-146)),((-10,-26),(330,-57)),((-10,24),(318,34)),((-20,70),(268,116)),((-80,-66),(100,-248))):
        for i,(u,v) in enumerate(((0,.34),(.40,.62),(.68,.83),(.88,1.))):os_([(mix(a[0],b[0],u),mix(a[1],b[1],u)),(mix(a[0],b[0],v),mix(a[1],b[1],v))],24-4*i)
    c.restore();N=[vaso_([(150,-60+dy),(20,-14+dy*.4),(-140,6),(-600,-4),(-1320,10)]) for dy in(-30,40)]
    for n in N:c.drawPath(n,tin((255,214,120),.55,8))
    k=t-blo;lim_=.105 if k>0 else 1.
    for j in range(9):
        for i,n in enumerate(N):
            u=(g*.55+j/9+i*.05)%1
            if u<lim_ or (k>0 and u>lim_+ .0 and u<1 and (u-lim_)>k*.75+0 and u>.12):po=noponto(n,u);pp=tin((255,40,56),.75);pp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,16));c.drawCircle(po.x(),po.y(),30,pp);c.drawCircle(po.x(),po.y(),13,tin((255,170,150)))
    b=.5+.5*math.sin(g*9);pp=tin((255,40,56),.55+.35*b);pp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,30));c.drawCircle(150,-40,66+12*b,pp)
    if k>0:# faixa da anestesia fechando o punho
        z=sai(r(k,0,.22));rr=skia.Rect.MakeLTRB(-232,-250*z,-150,250*z);c.drawRoundRect(rr.makeOutset(12,12),24,24,tin(ESC));c.drawRoundRect(rr,16,16,tin((96,236,255)));c.drawRect(skia.Rect.MakeLTRB(-216,-220*z,-202,220*z),tin(BRA,.8))
    c.restore();letreiro(c,'DOR',300,330,170,(255,70,80),t=t-.15,rot=-4)if k<.0 else letreiro(c,'BLOQUEADA',430,330,150,CIANO,t=k-.05,rot=-3)
    if k>.9:placa(c,'PUNHO INTEIRO ANESTESIADO',600,955,86,k-.9,cor=CIANO,rot=-1.5,sem=4)
    vinheta(T.a,.5);corte(T,t,0,60,.09)
def c6_seis(T,t,g):# 106.05 -> 107.63
    palco(T,g,'azul');c=T.c;n=min(5,int(max(0,t-.06)/.17));v=r((t-.06)-n*.17,.0,.15) if t<1.08 else 1;folhinha(c,(str(n),str(n+1)),W/2-330,560,1.75,t+.3,vira=v if n<6 else 1.);letreiro(c,'DIAS',W/2+430,520,250,BRA,t=t-.25,rot=-4);letreiro(c,'INTERNADO',W/2+430,760,170,t=t-.5,rot=-4);vinheta(T.a,.4);corte(T,t,0,60,.09)
def c6_punho(T,t,g):# 107.63 -> 111.24 : três meses depois, a mão tenta fechar e não consegue
    fundorx(T,g);c=T.c;z=1+.06*suave(r(t,0,3.6));e1=suave(r(t,.75,1.3))*(1-suave(r(t,1.42,1.8)));e2=suave(r(t,1.95,2.45));f=max(.50*e1,.66*e2)+.022*(e1+e2)*math.sin(g*47)+.012*(e1+e2)*math.sin(g*71+1)
    c.save();c.translate(1130+3*e2*math.sin(g*53),585);c.scale(1.52*z,1.52*z)
    palma=skia.Path();palma.addRoundRect(skia.Rect.MakeLTRB(-150,-132,120,132),70,70);br=skia.Path();br.moveTo(-60,-112);br.cubicTo(-220,-92,-420,-120,-1300,-190);br.lineTo(-1300,200);br.cubicTo(-420,136,-220,100,-60,116);br.close();palma=skia.Op(palma,br,skia.PathOp.kUnion_PathOp)
    def dedo(ax,ay,bx,by,ra,rb,dob,ls=(.46,.31,.23)):
        L_=math.hypot(bx-ax,by-ay);ux,uy=(bx-ax)/L_,(by-ay)/L_;p=[(ax,ay)];an=0.;h=0.;P_=[1.]
        for i,l in enumerate(ls):an+=dob*(1.,1.15,.9)[i];p.append((p[-1][0]+ux*L_*l*math.cos(an),p[-1][1]+uy*L_*l*math.cos(an)));h+=l*math.sin(an);P_.append(1+.16*h)
        return p,[mix(ra,rb,i/3)*P_[i] for i in range(4)]
    D=[dedo(60,-92,300,-150,39,31,f*1.0),dedo(80,-34,352,-58,41,32,f*1.04),dedo(80,30,338,34,40,31,f*.98),dedo(60,92,284,118,36,27,f*.9)]
    pol=dedo(-60,-100,mix(116,150,f),mix(-262,-214,f),46,33,f*.45,(.40,.34,.26))
    def forma(d):
        p,R_=d;o=M.capsula(p[0],p[1],R_[0],R_[1])
        for i in(1,2):o=skia.Op(o,M.capsula((p[i][0],p[i][1]),(p[i+1][0]+.01,p[i+1][1]),R_[i],R_[i+1]),skia.PathOp.kUnion_PathOp)
        return o
    def osso(p,q,w):[c.drawLine(mix(p[0],q[0],.14),mix(p[1],q[1],.14),mix(p[0],q[0],.86),mix(p[1],q[1],.86),tin(co,al,wd)) for co,al,wd in(((120,190,255),.45,w*1.5),((214,236,255),.8,w))]
    FP=[forma(d) for d in D+[pol]];tudo=palma
    for x in FP:tudo=skia.Op(tudo,x,skia.PathOp.kUnion_PathOp)
    c.drawPath(tudo,tin(AMAR,1,20));c.drawPath(tudo,tin((24,60,130)));c.save();c.clipPath(palma,True);brl=tin((120,190,255),.3,56);brl.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,22));c.drawPath(palma,brl);c.restore()
    for P3,w in(([(-1300,-90),(-700,-60),(-160,-40)],56),([(-1300,96),(-700,66),(-160,46)],40)):
        for co,al,wd in(((120,190,255),.45,w*1.5),((214,236,255),.75,w)):c.drawPath(vaso_(P3),tin(co,al,wd))
    for d in D:osso((-90,d[0][0][1]*.55),d[0][0],25)
    for d,x in zip(D+[pol],FP):
        c.drawPath(x,tin((30,74,152)));c.save();c.clipPath(x,True);c.drawPath(x,brl);c.restore();c.drawPath(x,tin(AMAR,.35+.65*min(1,f*1.6),7));p,_=d
        for i in range(3):osso(p[i],p[i+1],22-4*i)
    k=max(e1,e2);b=.6+.4*math.sin(g*11);pp=tin((255,40,56),.75*k*b);pp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,20))
    for d in D+[pol]:
        for q in d[0][:3]:c.drawCircle(*q,34,pp);c.drawCircle(*q,9*k,tin((255,190,170),k))
    c.restore();placa(c,'3 MESES DEPOIS',470,160,120,t-.05,rot=-2,sem=4)
    if t>2.42:letreiro(c,'NÃO FECHA',520,930,190,(255,70,80),t=t-2.42,rot=-3)
    vinheta(T.a,.5);corte(T,t,0,60,.09)
def c6_naomata(T,t,g):lento(T,'or_bico3',t,2.6,.9,z0=1.03,z1=1.14,d=2.2,cx=.5,cy=.5);letreiro(T.c,'NÃO MATA',1340,950,190,(120,255,170),t=t-1.05,rot=-3)
def _recorte():
    if 'rec' not in TEMP:
        g=np.asarray(img('orni19'));k=np.load('/dev/shm/ep4/c/orni19.k.npy').copy();h_,w_=k.shape;cv2.fillPoly(k,[np.int32([(x/1100*w_,y/626*h_) for x,y in((60,398),(98,402),(125,416),(160,428),(212,428),(225,480),(60,490))])],0);k=cv2.GaussianBlur(cv2.erode((k>140).astype(np.uint8)*255,np.ones((7,7))),(0,0),1.6);g=((g.astype(np.float32)-70)*1.75+62).clip(0,255).astype(np.uint8);ys,xs=np.where(k>60);s=(slice(ys.min(),ys.max()),slice(xs.min(),xs.max()));a=k[s];a=np.where(a>0,a,0).astype(np.uint8);TEMP['rec']=skia.Image.fromarray(np.ascontiguousarray(np.dstack([g[s],a])),skia.ColorType.kRGBA_8888_ColorType,skia.AlphaType.kUnpremul_AlphaType)
    return TEMP['rec']
def c6_solta(T,t,g):# 113.42 -> 115.75 : o personagem devolve o bicho bem devagar e sai na ponta dos pés
    palco(T,g,'roxo');c=T.c;b=suave(r(t,.25,1.35));so=r(t,1.35,1.45);v=suave(r(t,1.5,2.35));P=ator('solta4',2.5,[(0,dict(NEUTRO,te='segura',td='segura',mex=-150,mey=40,mer=-30,mdx=150,mdy=40,mdr=30,abe=1.25,abd=1.25,oy=.6,se=-12,sd=-12)),(.25,dict(agacha=.75,mex=-150,mey=120,mdx=150,mdy=120)),(1.40,dict(agacha=.15,te='aberta',td='aberta',mex=-120,mey=-60,mer=-20,mdx=120,mdy=-60,mdr=20,vira=.6,ox=-.8,oy=.5))],[],semente=9,pisca=False)
    p=P(t);pa=math.sin(t*15)*r(t,1.5,1.6);p.pey=-30*max(0,pa);p.pdy=-30*max(0,-pa);desenha(c,p,W/2+v*1150,1000,1.02);im=_recorte();e=760/im.width();y=mix(690,930,b);s=tin(ESC,.45*r(b,.5,1));s.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,14));c.drawOval(skia.Rect.MakeLTRB(W/2-360,985,W/2+360,1040),s);c.save();c.translate(W/2,y);c.rotate(17+1.6*math.sin(t*9)*(1-so));c.scale(e,e)
    pt=skia.Paint(AntiAlias=True);pt.setImageFilter(skia.ImageFilters.Dilate(9/e,9/e,skia.ImageFilters.ColorFilter(skia.ColorFilters.Blend(skia.Color(255,255,255,255),skia.BlendMode.kSrcIn))));o=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
    for _ in range(1):c.drawImage(im,-im.width()/2,-im.height()/2,o,pt)
    c.drawImage(im,-im.width()/2,-im.height()/2,o);c.restore();letreiro(c,'INESQUECÍVEL',W/2,190,190,t=t-1.62,rot=-2);vinheta(T.a,.4);corte(T,t,0,60,.09)
def _pegada(c,x,y,e,rot,a=1.):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e)
    for co,w,al in((ESC,26,.6),(None,0,1)):
        for (X,Y),(X2,Y2),r0,r1 in(((0,46),(0,-205),58,34),((-14,46),(-150,-112),48,28),((14,46),(146,-104),46,27)):
            q=M.capsula((X,Y),(X2,Y2),r0,r1);c.drawPath(q,tin((28,16,12),a*al,w) if w else tin((38,22,16),a))
        q=skia.Path();q.moveTo(-24,-215);q.quadTo(-10,-290,4,-318);q.quadTo(18,-280,24,-215);q.close();c.drawPath(q,tin((28,16,12),a*al,w) if w else tin((38,22,16),a))
    c.restore()
def c6_proximo(T,t,g):# 115.75 -> 118.27 : a pegada e o olho do próximo
    c=T.c
    if t<1.3:
        c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H/2),1150,[skia.Color(150,104,66),skia.Color(44,26,18)])));rg=np.random.default_rng(2)
        for x,y,s in zip(rg.uniform(0,W,300),rg.uniform(0,H,300),rg.uniform(2,9,300)):c.drawCircle(float(x),float(y),float(s),tin((74,46,30) if s<6 else (178,130,86),.5))
        for i,(x,y,ro) in enumerate(((640,720,14),(1240,470,20))):
            u=t-.10-i*.55
            if u>0:_pegada(c,x,y,1.35*(1+.25*(1-sai(r(u,0,.08)))),ro,min(1,u/.04))
        s=max(0,1-min([t-.10-i*.55 for i in(0,1) if t>.10+i*.55] or [9])/.22);T.a[...,:3]=np.roll(T.a[...,:3],int(16*s*math.sin(g*70)),0);vinheta(T.a,.8);return
    u=t-1.3;foto(T,'casuar10',u,.40,.42,2.3,3.0,1.3,.392,.43,vin=.7)
_T=[(36.88,c6_titulo),(38.14,c6_piada),(40.04,c6_bico),(41.18,c6_rabo),(42.36,c6_ovo),(43.56,c6_mapa),(45.95,c6_doca),(48.02,c6_shaw),(51.94,c6_costura),(54.96,c6_zero),(56.0,c6_estranho),(57.67,c6_teta),(59.21,c6_leite),(61.99,c6_caca),(63.45,c6_poros),(64.95,c6_lama),(66.41,c6_brilha),(70.16,c6_colo),(72.10,c6_pegou),(74.13,c6_1991),(76.39,c6_pescador),(77.45,c6_tronco),(79.77,c6_ajuda),(82.13,c6_macho),(84.75,c6_raiox),(89.81,c6_entra),(93.37,c6_guerra),(95.70,c6_dor),(98.29,c6_hosp),(99.87,c6_morfina),(101.71,c6_nada),(102.65,c6_punhox),(106.05,c6_seis),(107.63,c6_punho),(111.24,c6_naomata),(113.42,c6_solta),(115.75,c6_proximo),(118.27,None)]
CENAS=[(a,_T[i+1][0],f) for i,(a,f) in enumerate(_T[:-1])]
