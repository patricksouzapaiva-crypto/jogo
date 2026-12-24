"""Caso 2: o eco (387,98 a 475,50)."""
from extra import *
from extra import _k,_eco,_rosto,_tela_busca,_u_,_v_,_celulas
CK='TED, Daniel Kish';CB='The Blind Samurai (Hidgi Chuan)'
FR=dict(nit=.45,cor=.12)
_ce={}
def _bordas(n):
    """contornos dourados de uma ilustração: o mundo como o eco desenha"""
    if n not in _ce:
        g=np.asarray(img(n));q=cv2.GaussianBlur(cv2.cvtColor(g,cv2.COLOR_RGB2GRAY),(0,0),1.8);e=np.hypot(cv2.Sobel(q,cv2.CV_32F,1,0),cv2.Sobel(q,cv2.CV_32F,0,1));e=np.clip((e-40)/150,0,1);k=np.clip(e+cv2.GaussianBlur(e,(0,0),7)*.8,0,1);_ce.clear();_ce[n]=(np.dstack([k*255,k*214,k*50]).astype(np.uint8),g)
    return _ce[n]
def eco_(T,n,t,estalos,z=1.06,X=W/2,Y=H*.55,cx=.5,cy=.5,base=.05,cor=.34,vel=1750,dura=1.1):
    """só se vê onde a onda do estalo passou"""
    ed,co=_bordas(n);h,w=ed.shape[:2];s=min(w/W,h/H)/z;ox=np.clip(cx*w,W*s/2,w-W*s/2)-W*s/2;oy=np.clip(cy*h,H*s/2,h-H*s/2)-H*s/2;M=np.float32([[1/s,0,-ox/s],[0,1/s,-oy/s]]);E_=cv2.warpAffine(ed,M,(W,H),flags=cv2.INTER_LINEAR);G=cv2.warpAffine(np.asarray(co),M,(W,H),flags=cv2.INTER_LINEAR);R_=np.hypot(_u_()+W/2-X,_v_()*1.1+H/2-Y);m=np.zeros((H,W),np.float32);an=np.zeros((H,W),np.float32)
    for tc in estalos:
        u=t-tc
        if u>0:raio=u*vel;m=np.maximum(m,np.clip((raio-R_)/60,0,1)*np.exp(-np.clip((raio-R_)/(vel*dura),0,9)));an=np.maximum(an,np.exp(-((R_-raio)/24)**2)*max(0,1-u*.8))
    o=E_.astype(np.float32)*(m[...,None]*1.05+base)+G.astype(np.float32)*(m[...,None]*cor)+an[...,None]*np.array([255,226,130],np.float32)*.55;T.a[...,:3]=np.clip(o,0,255).astype(np.uint8);T.a[...,3]=255
def ondas(c,x,y,t,estalos,cor=AMAR,ang=None,vel=1300,n=3,larg_=16,R0=40,vida=.9,abre=70):
    for tc in estalos:
        for i in range(n):
            u=t-tc-i*.07
            if 0<u<vida:
                R_=R0+u*vel;a=(1-u/vida)
                if ang is None:c.drawCircle(x,y,R_,tin(cor,a,larg_*a+3))
                else:c.drawArc(skia.Rect.MakeLTRB(x-R_,y-R_,x+R_,y+R_),ang-abre/2,abre,False,tin(cor,a,larg_*a+3))
def c2_titulo(T,t,g):# 387.98 -> 390.75
    c=T.c;T.fundo((6,3,18));tt=.24
    if t<tt:return
    palco(T,g,'azul');ondas(c,W/2,430,t,(tt,tt+.55,tt+1.1),AMAR,vel=1500);titulo(T,t-tt,2,'O ECO',AMAR,tam=290)
    if t>1.3:placa(c,'TESTE VALENDO PONTO',W/2,985,86,t-1.4,sem=5,rot=-2)
    vinheta(T.a,.5);abala(T.a,soco(t,tt+.02,.07),*treme(t,tt+.02,14));pisca_(T,t-tt,.8)
som(388.24,'impacto',0);som(389.45,'placa',-5)
def fone(c,o,P,X,Y,S):
    """fone de ouvido grande por cima da cabeça do personagem"""
    x0,y0=o['olho0'] if 'olho0' in o else (X-60*S,Y-400*S);x1,y1=o['olho1'] if 'olho1' in o else (X+60*S,Y-400*S)
KF=[(0,dict(NEUTRO,vira=0,ox=0,oy=0,te='aberta',td='aberta',mex=-110,mey=-60,mer=-20,mdx=110,mdy=-60,mdr=20,cote=.4,cotd=-.4)),(1.05,_k(te='aponta',td='aponta',mex=-84,mey=-128,mer=30,mdx=84,mdy=-128,mdr=-30)),(2.15,dict(NEUTRO,pisca=2,vira=0,crot=0,boch=.1)),(4.0,_k(pisca=1,ox=.5,se=-8)),(4.5,_k(pisca=2,se=4,sd=4))]
def c2_fecha(T,t,g):# 390.75 -> 395.75 fone, olhos fechados, é sério
    palco(T,g,'azul');c=T.c;desenha(c,ator('2fecha',6,KF,semente=51,pisca=False)(t),470,1010,.98);X=1280
    if t<2.05:
        k=elast(t-.12,2.4,6) if t>.12 else 0;c.save();c.translate(X,470);c.scale(k*1.25,k*1.25);c.rotate(math.sin(t*5)*4);q=skia.Rect.MakeLTRB(-190,-210,190,190);c.drawArc(q,180,180,False,tin(ESC,1,64));c.drawArc(q,180,180,False,tin(AMAR,1,36))
        for s in(-1,1):
            r_=skia.Rect.MakeXYWH(s*190-58,-40,116,190);c.drawRoundRect(r_.makeOutset(14,14),52,52,tin(ESC));c.drawRoundRect(r_,42,42,tin((110,60,220)));c.drawRoundRect(skia.Rect.MakeXYWH(s*190-s*58-26,-20,52,150),24,24,tin(ESC))
        c.restore();letreiro(c,'COLOCA O FONE',X,900,150,BRA,t=t-.5,rot=-2)
    elif t<3.95:letreiro(c,'FECHA',X,480,300,t=t-2.4,rot=-4);letreiro(c,'OS OLHOS',X,740,260,t=t-2.7,rot=-4)
    else:letreiro(c,'É SÉRIO.',X,480,240,BRA,t=t-4.0,rot=0);letreiro(c,'FECHA!',X,780,330,VERM,(170,10,40),t=t-4.55,rot=-5,fundo=ESC,borda=BRA)
    vinheta(T.a,.4);corte(T,t)
som(390.95,'pop',-4);som(393.2,'placa',-6);som(395.35,'estampa',-3)
def c2_escuro(T,t,g):# 395.75 -> 410.05 tela preta: um, dois. O som é que mostra
    T.fundo((5,3,14));c=T.c;gg=g;u1=g-403.0;u2=g-405.9
    if g<401.9:
        for x,n,s,ti in((530,'1','LUGAR ABERTO?',395.95),(1390,'2','PAREDE NA FRENTE?',396.35)):
            letreiro(c,n,x,620,420,AMAR if x<900 else CIANO,(255,150,0) if x<900 else (30,120,220),t=g-ti,rot=0,fundo=(40,26,90))
        if g>397.4:texto(c,'um é no lugar aberto',W/2,800,62,(200,190,230),a=r(g,397.4,397.7)*(1-r(g,398.4,398.55)))
        if g>398.56:texto(c,'no outro, tem uma parede bem na sua frente',W/2,800,62,(200,190,230),a=r(g,398.6,398.9)*(1-r(g,400.8,400.95)))
        if g>400.98:texto(c,'qual é qual?',W/2,800,84,BRA,a=r(g,401,401.2))
    else:
        um=g<404.6;n,u=('1',u1) if um else ('2',u2);cor,c2=(AMAR,(255,150,0)) if um else (CIANO,(30,120,220));k=1+(.10*math.exp(-u*7) if u>0 else 0);c.save();c.translate(W/2,H/2);c.scale(k,k);letreiro(c,n,0,150,520,cor,c2,t=g-(402.1 if um else 404.68),rot=0,fundo=(40,26,90));c.restore()
        if u>0:ondas(c,W/2,H/2,u,(0,),cor,vel=1000,n=1,R0=300,vida=1.3)
        if g>407.0:texto(c,'e aí? um ou dois?',W/2,970,70,(200,190,230),a=r(g,407.,407.4))
som(403.0,'ESTALO_SECO',0);som(405.9,'ESTALO_PAREDE',0)
KA=[(0,dict(NEUTRO,vira=.5,ox=.9,oy=0,abe=1.35,abd=1.35,se=-16,sd=-16)),(1.3,_k(td='aponta',mdx=150,mdy=-60,mdr=70,cotd=.4,boca=.5)),(2.7,_k(boca=0,td='voce',mdx=60,mdy=-20,mdr=10,vira=0,ox=0,cotd=-.4)),(3.6,dict(te='aponta',mex=-128,mey=-150,mer=-6,cote=.4,luz=1,lampy=-90,pisca=1,td='punho',mdx=60,mdy=130,mdr=172))]
def _muro(c,x,y,w,h,k,sem=0):
    c.save();c.clipRect(skia.Rect.MakeLTRB(x,y,x+w,y+h));dy=-(1-sai(k))*h*1.05
    c.drawRect(skia.Rect.MakeLTRB(x,y+dy,x+w,y+h+dy),tin((92,34,40)));bw,bh=w/3.4,h/9
    for j in range(10):
        for i in range(-1,5):
            xx=x+(i+(.5 if j%2 else 0))*bw;q=skia.Rect.MakeXYWH(xx+5,y+dy+j*bh+5,bw-10,bh-10);s=((i*7+j*13)%5)/5;c.drawRoundRect(q,8,8,tin((int(206+30*s),int(84+24*s),int(62+16*s))));c.drawRoundRect(q,8,8,tin(ESC,1,5))
    c.restore();c.drawRect(skia.Rect.MakeLTRB(x,y+dy,x+w,y+h+dy),tin(ESC,1,14)) if k>=1 else None
def c2_revela(T,t,g):# 410.05 -> 414.65 a parede estava no dois
    palco(T,g,'azul');c=T.c;tw=411.4-410.05;tp=412.76-410.05;tm=413.66-410.05
    desenha(c,ator('2rev',6,KA,[(0,'y',-500),(3.6,'y',-800)],semente=52)(t),400,1010,.92)
    # corte lateral: 1 aberto, 2 com parede
    for x,n,cor,c2 in((760,'1',AMAR,(255,150,0)),(1290,'2',CIANO,(30,120,220))):
        q=skia.Rect.MakeXYWH(x,250,470,560);c.drawRoundRect(q.makeOutset(14,14),36,36,tin(ESC));c.drawRoundRect(q,26,26,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,250),P2(0,810)],[skia.Color(120,210,255),skia.Color(226,246,255)])));c.save();c.clipRect(q);c.drawRect(skia.Rect.MakeXYWH(x,700,470,120),tin((90,190,100)));c.drawLine(x,700,x+470,700,tin(ESC,1,8))
        if n=='2' and t>tw-.1:_muro(c,x+300,330,170,380,r(t,tw-.1,tw+.1))
        yy=560;c.drawCircle(x+80,yy,46,tin(ESC));c.drawCircle(x+80,yy,36,tin(BRA));c.drawLine(x+104,yy+8,x+118,yy+8,tin(ESC,1,8))
        f=(t*1.1)%1
        if n=='1':c.drawArc(skia.Rect.MakeLTRB(x+80-60-500*f,yy-60-500*f,x+80+60+500*f,yy+60+500*f),-34,68,False,tin(AMAR,1-f,14))
        elif t>tw+.1:
            d=f*2
            if d<1:rr=60+130*d;c.drawArc(skia.Rect.MakeLTRB(x+80-rr,yy-rr,x+80+rr,yy+rr),-34,68,False,tin(CIANO,1,14))
            else:d-=1;rr=60+130*(1-d);c.drawArc(skia.Rect.MakeLTRB(x+300-(190-rr)-rr,yy-rr*.8,x+300-(190-rr)+rr*.0,yy+rr*.8),90,180,False,tin(VERM,1-d*.6,14))
        c.restore();letreiro(c,n,x+235,250,170,cor,c2,t=t-.1,rot=0)
    if tw+.15<t<tm:placa(c,'A PAREDE!',1525,920,110,t-tw-.2,cor=CIANO,sem=5,rot=-3)
    if t>tm:placa(c,'+1 PONTO: O OUVIDO',1270,930,110,t-tm,sem=6,rot=-3)
    vinheta(T.a,.4);escurece(T,1-t/.25);abala(T.a,soco(t,tw+.1,.05),*treme(t,tw+.1,14))
som(410.15,'pop',-4);som(411.45,'pedra',-2);som(413.7,'estampa',-3);som(413.75,'lampada',-6)
def c2_rua(T,t,g):# 414.65 -> 416.95 atravessar a rua assim
    ec=(.12,.75,1.4,1.95);eco_(T,'rua',t,ec,z=1.05+.16*t/2.3,Y=H*.62,cy=.5,base=.03);c=T.c;ondas(c,W/2,H*.62,t,ec,(255,236,170),vel=1500,n=1,R0=30,vida=.5)
    if t>.9:letreiro(c,'ATRAVESSAR A RUA ASSIM',W/2,H-80,150,BRA,t=t-1.0,rot=-2,passo=.015)
    vinheta(T.a,.5);corte(T,t)
for x in(.12,.75,1.4,1.95):som(414.65+x,'estalo_boca',0)
def c2_kish(T,t,g):# 416.95 -> 419.35 Daniel Kish, no palco do TED
    V['kish'](T,2.0+t,z=1.34+.05*t,cx=.46,cy=.95,**FR);c=T.c;vinheta(T.a,.5);credito(c,CK,t);letreiro(c,'DANIEL KISH',W/2,300,230,t=t-.12,rot=-3);corte(T,t)
som(417.1,'estampa',-4)
def c2_bebe(T,t,g):# 419.35 -> 426.0 bebê estalando
    e=suave(t/6.6);m=camera(T,'bebe',mix(.5,BOCA2[0],e*.6),mix(.5,BOCA2[1],e*.6),1.06+.24*e,dx=0,dz=0);c=T.c;x,y=m(*BOCA2);es=[2.45,2.95,3.45,3.95,5.2,5.7]
    ondas(c,x,y,t,es,(255,232,140),vel=900,n=3,R0=30,vida=.8)
    if t<2.4:placa(c,'1 ANO E 1 MÊS',W/2,H-100,120,t-.35,sem=5,rot=-2)
    elif t<4.9:letreiro(c,'TÁ!  TÁ!  TÁ!',W/2+20,H-90,190,t=t-2.45,rot=-3,passo=.10)
    else:placa(c,'NEM LEMBRA DE TER APRENDIDO',W/2,H-90,88,t-5.0,cor=(240,232,250),sem=6,rot=-1)
    vinheta(T.a,.5);corte(T,t)
for x in(2.45,2.95,3.45,3.95,5.2,5.7):som(419.35+x,'estalo_boca',1)
som(419.75,'placa',-6)
def _cabeca(c,x,y,e,t,boca=0.):
    """cabeça de perfil, de olhos fechados, virada para a direita"""
    c.save();c.translate(x,y);c.scale(e,e);p=skia.Path();p.moveTo(-96,250);p.cubicTo(-90,150,-130,110,-146,20);p.cubicTo(-168,-130,-60,-210,40,-196);p.cubicTo(140,-184,166,-110,158,-50);p.lineTo(196,24);p.cubicTo(200,40,180,48,164,46);p.lineTo(166,78);p.lineTo(150,90+boca*4);p.lineTo(166,106+boca*22);p.cubicTo(168,150,140,176,70,168);p.cubicTo(50,190,56,220,60,250);p.close();c.drawPath(p,tin(ESC,1,26));c.drawPath(p,tin((112,70,230)));c.drawPath(p,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(-150,0),P2(190,0)],[skia.Color(60,30,150),skia.Color(150,110,255)])));q=skia.Path();q.moveTo(92,-34);q.quadTo(116,-14,140,-34);c.drawPath(q,tin(ESC,1,11));c.drawPath(oval(-14,-2,34,46,8),tin(ESC,1,12));c.drawPath(oval(-14,-2,34,46,8),tin((176,140,255)))
    if boca>0:c.drawPath(oval(152,98,20*boca,15*boca),tin(ESC))
    c.restore()
def _arvore(c,x,y,e):
    """árvore de desenho: copa em rolos com sombra, folhas soltas e casca riscada"""
    c.save();c.translate(x,y);c.scale(e,e);tr=skia.Path();tr.moveTo(-58,4);tr.cubicTo(-26,-20,-24,-150,-32,-270);tr.lineTo(32,-270);tr.cubicTo(24,-150,26,-24,66,4);tr.cubicTo(30,-8,14,-6,2,6);tr.cubicTo(-14,-8,-34,-6,-58,4);tr.close();gal=une(grosso(seg((0,-200),(-70,-290)),20),grosso(seg((4,-180),(76,-280)),18));cp=une(oval(0,-420,128,120),oval(-104,-370,92,84),oval(106,-372,94,86),oval(-60,-310,84,64),oval(58,-306,88,66),oval(-62,-470,84,72),oval(66,-468,86,74));som_=skia.Op(cp,une(oval(24,-296,190,60),oval(168,-360,70,110),oval(60,-330,80,44)),skia.PathOp.kIntersect_PathOp)
    c.drawPath(une(tr,gal),tin(ESC,1,24));c.drawPath(cp,tin(ESC,1,26));c.drawPath(une(tr,gal),tin((150,92,60)));c.save();c.clipPath(tr,doAntiAlias=True);c.drawRect(skia.Rect.MakeLTRB(8,-280,80,10),tin((112,66,46)));[c.drawPath(seg((xx,-60-i*54),(xx+3,-94-i*54)),tin(ESC,.7,5)) for i in range(4) for xx in(-14+(i%2)*10,)];c.restore();c.drawPath(cp,tin((70,186,96)));c.drawPath(som_,tin((40,140,84)));c.save();c.clipPath(cp,doAntiAlias=True)
    for ox,oy,R_ in((-62,-476,60),(-112,-376,58),(40,-440,66),(96,-386,46)):c.drawArc(skia.Rect.MakeLTRB(ox-R_,oy-R_,ox+R_,oy+R_),190,120,False,tin((170,240,140),.9,11))
    for i in range(15):
        f=i*2.4;q=30+13.5*i;xx,yy=math.cos(f)*q*.8,-380+math.sin(f)*q*.5;c.drawPath(seg((xx-9,yy),(xx,yy+8),(xx+10,yy-2)),tin(ESC,.45,5))
    c.restore();c.restore()
def _comoda(c,x,y,w,h):
    """cômoda de madeira com tampo, veios, duas gavetas e pés; (x,y) = quina de baixo, à esquerda"""
    def caixa(q,co):c.drawRect(q,tin(co));c.drawRect(q,tin(ESC,1,9))
    for xx in(x+20,x+w-74):p=skia.Path();p.moveTo(xx,y-120);p.lineTo(xx+54,y-120);p.lineTo(xx+44,y);p.lineTo(xx+10,y);p.close();c.drawPath(p,tin(ESC,1,18));c.drawPath(p,tin((112,64,38)))
    q=skia.Rect.MakeLTRB(x,y-h+40,x+w,y-96);c.drawRect(q.makeOutset(10,10),tin(ESC));c.drawRect(q,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,y-h),P2(0,y-90)],[skia.Color(196,122,68),skia.Color(148,84,48)])));c.save();c.clipRect(q)
    for i in range(9):yy=y-h+70+i*52;p=skia.Path();p.moveTo(x,yy);p.cubicTo(x+w*.3,yy-14,x+w*.6,yy+18,x+w,yy-4);c.drawPath(p,tin((104,56,34),.45,5))
    c.restore()
    for i in(0,1):
        lx=x+44+i*(w/2-10);r_=skia.Rect.MakeLTRB(lx,y-h+110,lx+w/2-78,y-136);c.drawRect(r_.makeOffset(6,8),tin((90,48,30)));caixa(r_,(206,134,78));r2=r_.makeInset(24,24);c.drawRect(r2,tin((120,66,38),.8,6));cx,cy=r_.centerX(),r_.centerY();c.drawCircle(cx+4,cy+7,24,tin(ESC,.5));c.drawCircle(cx,cy,24,tin(ESC));c.drawCircle(cx,cy,17,tin(AMAR));c.drawCircle(cx-5,cy-6,5,tin(BRA))
    p=skia.Path();p.moveTo(x-34,y-h+52);p.lineTo(x+w+34,y-h+52);p.lineTo(x+w+6,y-h-22);p.lineTo(x-6,y-h-22);p.close();c.drawPath(p,tin(ESC,1,20));c.drawPath(p,tin((222,152,92)));c.drawRect(skia.Rect.MakeLTRB(x-34,y-h+30,x+w+34,y-h+56),tin((170,100,56)));c.drawLine(x-34,y-h+30,x+w+34,y-h+30,tin(ESC,1,6))
    vx=x+w*.72;v=skia.Path();v.moveTo(vx-46,y-h-10);v.cubicTo(vx-80,y-h-90,vx-34,y-h-110,vx-34,y-h-140);v.lineTo(vx+34,y-h-140);v.cubicTo(vx+34,y-h-110,vx+80,y-h-90,vx+46,y-h-10);v.close()
    for a_,L_,co in((-24,120,(255,120,140)),(4,150,AMAR),(28,116,(200,150,255))):
        ex=vx+math.sin(math.radians(a_))*L_;ey=y-h-136-math.cos(math.radians(a_))*L_;c.drawPath(seg((vx,y-h-130),(ex,ey)),tin(ESC,1,16));c.drawPath(seg((vx,y-h-130),(ex,ey)),tin((70,186,96),1,7));fl=une(*[oval(ex+22*math.cos(k*1.2566),ey+22*math.sin(k*1.2566),19,19) for k in range(5)]);c.drawPath(fl,tin(ESC,1,14));c.drawPath(fl,tin(co));c.drawCircle(ex,ey,12,tin(ESC));c.drawCircle(ex,ey,8,tin(BRA))
    c.drawPath(v,tin(ESC,1,18));c.drawPath(v,tin((60,180,220)));c.drawPath(seg((vx-38,y-h-50),(vx-26,y-h-88)),tin(BRA,.7,9))
def c2_volta(T,t,g):# 426.0 -> 430.65 o estalo bate e volta; ele lê a volta
    palco(T,g,'azul');c=T.c;per=1.15;hx,hy=400,560;ox=1500;_arvore(c,ox,960,1.35);f=(t-.25)%per;ab=max(0,1-f*5) if t>.25 else 0
    if t>.25:
        u=f/per;x0,x1=hx+240,ox-190
        if u<.45:
            q=u/.45;x=mix(x0,x1,q)
            for i in range(3):R_=70+i*46;c.drawArc(skia.Rect.MakeLTRB(x-R_*2+i*20-60,hy+130-R_*1.5,x+i*20-60+R_*0+60,hy+130+R_*1.5),-60,120,False,tin(AMAR,(1-.25*i),18-4*i))
        else:
            q=(u-.45)/.55;x=mix(x1,x0-150,sai(q))
            for i in range(3):R_=60+i*40;c.drawArc(skia.Rect.MakeLTRB(x+i*14-20,hy+20-R_*1.4,x+i*14+R_*2,hy+20+R_*1.4),120,120,False,tin(CIANO,(1-.25*i)*(1-.4*q),16-4*i))
    _cabeca(c,hx,hy,1.35,t,ab)
    if t<2.9:letreiro(c,'VAI...',900,250,170,t=t-.35,rot=-3);letreiro(c,'...E VOLTA',900,420,150,CIANO,(30,120,220),t=t-1.6,rot=-2)
    else:letreiro(c,'ELE LÊ A VOLTA',W/2,220,190,CIANO,(30,120,220),t=t-3.2,rot=-3)
    vinheta(T.a,.4);corte(T,t)
for i in range(4):som(426.25+i*1.15,'estalo_boca',0)
def c2_objeto(T,t,g):# 430.65 -> 435.55 onde começa, onde termina, dura ou macia
    T.fundo((8,5,22));c=T.c;t1,t2,t3=.9,2.28,3.3;w0,w1=520,1400;k=sai(r(t,t1,t1+.5))
    def caixa(x,y,w,h,macio,a):
        if macio:
            p=skia.Path();n=60
            for i in range(n+1):
                f=i/n*6.283;rr=1+.035*math.sin(f*7+t*2);p.moveTo(x+math.cos(f)*w/2*rr,y+math.copysign(abs(math.sin(f))**.7,math.sin(f))*h/2*rr) if i==0 else p.lineTo(x+math.cos(f)*w/2*rr,y+math.copysign(abs(math.sin(f))**.7,math.sin(f))*h/2*rr)
            for l_,al in((60,.10),(34,.18),(14,.7)):c.drawPath(p,tin((255,170,220),al*a,l_))
        else:
            q=skia.Rect.MakeXYWH(x-w/2,y-h/2,w,h)
            dx,dy=w*.16,-h*.30;q2=q.makeOffset(dx,dy)
            for l_,al in((60,.08),(34,.14),(14,1)):
                c.drawRect(q2,tin(AMAR,al*a*.45,l_*.7));[c.drawLine(X_,Y_,X_+dx,Y_+dy,tin(AMAR,al*a*.45,l_*.7)) for X_ in(q.left(),q.right()) for Y_ in(q.top(),q.bottom())];c.drawRoundRect(q,14,14,tin(AMAR,al*a,l_))
    if t<t3-.1:
        x=960;w,h=880,430
        if k>0:
            c.save();c.clipRect(skia.Rect.MakeLTRB(0,0,x-w/2-60+(w+300)*sai(r(t,t1,t2+.2)),H));caixa(x,560,w,h,False,1);c.restore()
        for xx,ti,n in((x-w/2,t1,'COMEÇA AQUI'),(x+w/2,t2,'TERMINA AQUI')):
            u=t-ti
            if u>0:pb=tin(CIANO,1,8);pb.setPathEffect(skia.DashPathEffect.Make([26,18],0));c.drawLine(xx,220,xx,900,pb);placa(c,n,xx,200,84,u,cor=CIANO,sem=4,rot=-2)
    else:
        u=t-t3;caixa(530,520,560,400,False,r(u,0,.2));letreiro(c,'DURA',530,570,170,t=u-.05,rot=0,fundo=None)
        if u>.55:caixa(1390,520,600,400,True,r(u,.55,.8));letreiro(c,'MACIA',1390,570,170,(255,190,230),(255,130,200),t=u-.6,rot=0,fundo=None)
        texto(c,'?',W/2,580,200,BRA)
    es=[.1,.9,2.28,3.3];ondas(c,W/2,H+60,t,es,(255,236,170),vel=1500,n=2,R0=60,vida=.8);vinheta(T.a,.5);corte(T,t)
for x in(.1,.9,2.28,3.3):som(430.65+x,'estalo_boca',-1)
def c2_moeda(T,t,g):# 435.55 -> 438.55 uma moeda a meio metro
    palco(T,g,'roxo');c=T.c;y=640;x0,x1=330,1500;k=sai(r(t,1.1,1.9))
    # régua de 50 cm
    if t>1.05:
        q=skia.Rect.MakeLTRB(x0,y+190,mix(x0,x1,k),y+290);c.drawRoundRect(q.makeOutset(12,12),16,16,tin(ESC));c.drawRoundRect(q,8,8,tin((250,214,120)))
        for i in range(51):
            x=mix(x0,x1,i/50)
            if x<q.right()-6:c.drawLine(x,y+190,x,y+(240 if i%10==0 else 222 if i%5==0 else 210),tin(ESC,1,6 if i%10==0 else 3))
        if k>.98:placa(c,'MEIO METRO',W/2-40,y+390,110,t-1.9,sem=4,rot=-1)
    giro=math.cos(t*3.2) if t<.9 else 1;e=elast(t-.05,2.4,6);c.save();c.translate(x1,y);c.scale(e*max(.12,abs(giro)),e);c.drawCircle(0,0,124,tin(ESC));c.drawCircle(0,0,112,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(-90,-90),P2(90,90)],[skia.Color(255,238,150),skia.Color(214,150,20)])));c.drawCircle(0,0,88,tin((190,126,10),1,7));letreiro(c,'1',0,58,150,(255,240,170),(230,170,40),rot=0,fundo=None,borda=(150,96,0),t=9);c.restore()
    _cabeca(c,x0-30,y-60,.95,t,max(0,1-((t-.3)%.8)*5) if t>.3 else 0);es=[.3,1.1,1.9];ondas(c,x0+130,y+34,t,es,AMAR,ang=0,vel=1500,n=2,R0=40,vida=.75,abre=34);letreiro(c,'DO TAMANHO DE UMA MOEDA',W/2,210,140,t=t-.35,rot=-2,passo=.014);vinheta(T.a,.4);corte(T,t)
som(435.7,'moeda',-2);som(437.55,'placa',-7)
for x in(.3,1.1,1.9):som(435.55+x,'estalo_boca',-1)
def c2_predio(T,t,g):# 438.55 -> 441.62
    e=suave(t/3);m=camera(T,'predio',.5,mix(.80,.36,e),1.42-.34*e,dx=0,dz=0);c=T.c;x,y=m(*HOM);ondas(c,x,y,t,(.2,1.0,1.8),(255,232,140),ang=-90,vel=1100,n=3,R0=30,vida=1.0,abre=90)
    if t>1.6:placa(c,'A CENTENAS DE METROS',W/2,H-90,106,t-1.7,sem=6,rot=-2)
    vinheta(T.a,.45);corte(T,t)
BOCA2=(.506,.578);HOM=(.496,.80)
for x in(.2,1.0,1.8):som(438.55+x,'estalo_boca',0)
som(440.3,'placa',-7)
def c2_trilha(T,t,g):# 441.62 -> 445.15 trilha, árvore, bicicleta: imagens dele
    c=T.c
    if t<1.15:V['kish'](T,16.6+t,z=1.10+.04*t,cx=.5,cy=.5,**FR);n,u,s='TRILHA',t-.1,0
    elif t<2.2:
        palco(T,g,'azul');h=volta(r(t,1.2,1.75),1.4);desenha(c,ator('2arv',3,[(0,dict(NEUTRO,te='aponta',mex=-90,mey=-130,mer=0,cote=.4,pisca=1,boch=.2)),(.4,_k(boca=.5,pisca=2))],semente=53)(t-1.15),1250,mix(1000,570,h),.56);_arvore(c,1250,1040,1.16);n,u,s='ÁRVORE',t-1.26,1
    else:V['kish'](T,12.2+(t-2.2),z=1.10+.04*t,cx=.5,cy=.5,**FR);n,u,s='E BICICLETA',t-2.35,2
    vinheta(T.a,.45)
    if s!=1:credito(c,CK,9);letreiro(c,n,W/2,H-90,220,t=u,rot=-3)
    else:letreiro(c,n,480,560,220,t=u,rot=-5)
    corte(T,t if t<1.15 else t-1.15 if t<2.2 else t-2.2)
som(441.75,'placa',-5);som(442.88,'folha',-4);som(443.98,'placa',-5)
KD=[(0,dict(NEUTRO,vira=.6,ox=.6,oy=-.9,boch=.2,te='punho',td='punho',crot=4)),(1.05,_k(ox=.8,oy=-.7)),(1.45,dict(te='segura',td='segura',mex=60,mey=170,mer=170,mdx=96,mdy=176,mdr=190,agacha=.4,boca=1.2,abe=.25,abd=.25,se=16,sd=16,sae=20,sad=20,verm=.7,ox=0,oy=0,crot=10,lampy=-120,luz=1))]
def c2_dedinho(T,t,g):# 445.15 -> 449.30 tem gente que enxerga e bate o dedinho na quina
    palco(T,g,'verm');c=T.c;tb=446.98-445.15;x=mix(250,860,min(1,t/tb));P=ator('2dedo',5,[(a*(tb/1.45) if a<=1.45 else a,b) for a,b in KD],semente=54,pisca=False)(t);pul=0
    if t<tb:P.y-=abs(math.sin(t*7))*26;P.tomba=getattr(P,'tomba',0)+4*math.sin(t*7)
    else:u=t-tb;pul=-abs(math.sin(u*8.5))*150*math.exp(-u*.75);x=860-40*min(1,u*2)
    # quina do móvel
    mx=1010;_comoda(c,mx+10,1016,760,430)
    P.y+=pul;desenha(c,P,x,1010,.86)
    if t>tb:u=t-tb;estouro(c,mx-20,985,120*elast(u,3,8),AMAR,11,5,20) if u<.4 else None;letreiro(c,'AI! AI! AI!',1390,250,210,t=u,rot=-5,treme=5)
    elif t>.7:placa(c,'QUEM ENXERGA:',1390,190,100,t-.75,sem=5,rot=-3)
    if t>3.15:placa(c,'TODA SEMANA',1300,370,90,t-3.2,cor=(240,232,250),sem=6,rot=3)
    vinheta(T.a,.4);abala(T.a,soco(t,tb,.06),*treme(t,tb,22));corte(T,t)
som(445.9,'placa',-7);som(446.98,'dedinho',2);som(448.35,'placa',-6)
def c2_cientistas(T,t,g):# 449.30 -> 454.45 aparelho que mostra o cérebro
    V['49809'](T,1+t*.8,z=1.10+.02*t,cx=.5,cy=.4,nit=.2,cor=.12);c=T.c;vinheta(T.a,.5)
    if .7<t<2.5:placa(c,'2 PESSOAS CEGAS QUE ESTALAM',W/2,H-100,96,t-1.0,sem=6,rot=-1)
    if t>2.6:letreiro(c,'E OLHARAM O CÉREBRO',W/2,H-90,160,t=t-3.4,rot=-2,passo=.016)
    corte(T,t)
som(450.35,'placa',-7);som(452.75,'estampa',-5)
def c2_cerebro(T,t,g):# 454.45 -> 461.45 o eco acende a área da visão (atrás), não a do ouvido
    e=suave(t/7);tv=456.35-454.45;to=457.92-454.45;tp=459.52-454.45;m=camera(T,'cerebro',.5,.46,1.10+.10*e,dx=14*math.sin(t*.6),dz=.05*e);c=T.c;q=.5+.5*math.sin(t*6);V_=m(*VIS);O_=m(*OUV)
    def brilha(p,cor,k,R_):c.drawCircle(*p,R_,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(*p),R_,[skia.Color(*cor,int(245*k)),skia.Color(*cor,int(120*k)),skia.Color(*cor,0)],[0,.45,1])))
    es=[.15,.65,1.15,3.5,4.1];ondas(c,O_[0],O_[1],t,es,CIANO,vel=-520 if False else 420,n=2,R0=30,vida=.5,larg_=12)
    if t>tv:kk=sai(r(t,tv,tv+.4))*(.8+.2*q);brilha(V_,(255,190,0),kk,250);brilha(V_,(255,236,120),kk*.9,120)
    if t>to:brilha(O_,(230,250,255),.9,95)
    if .3<t<tv:placa(c,'OUVINDO OS ECOS...',W/2,H-90,100,t-.35,cor=CIANO,sem=5,rot=-1)
    if tv<t<to:letreiro(c,'ÁREA DA VISÃO',W/2,H-90,190,t=t-tv-.15,rot=-2)
    if t>to:
        placa(c,'ENTRA PELO OUVIDO',O_[0]-330 if VIS[0]>.5 else O_[0]+330,900,84,t-to-.1,cor=CIANO,sem=5,rot=-2)
        if t>tp:# seta que corre do ouvido para a área da visão
            k=sai(r(t,tp-.2,tp+.4));p=skia.Path();p.moveTo(*O_);p.quadTo((O_[0]+V_[0])/2,min(O_[1],V_[1])-150,*V_);pm=skia.PathMeasure(p,False);o=skia.Path();D=pm.getLength()*k*.88;pm.getSegment(0,D,o,True);q0,tg=pm.getPosTan(D);an=math.degrees(math.atan2(tg.fY,tg.fX));pt=skia.Path();pt.addPoly([P2(44,0),P2(-14,-34),P2(-14,34)],True)
            c.drawPath(o,tin(ESC,1,32));c.save();c.translate(q0.fX,q0.fY);c.rotate(an);c.drawPath(pt,tin(ESC,1,18));c.drawPath(pt,tin(BRA));c.restore();c.drawPath(o,tin(BRA,1,15));placa(c,'USA A PARTE DE VER',V_[0],150,92,t-tp-.25,sem=6,rot=2)
    vinheta(T.a,.5);corte(T,t)
VIS,OUV=(.677,.345),(.535,.585)
som(456.35,'lampada',-3);som(456.5,'estampa',-6);som(458.0,'placa',-7);som(459.8,'placa',-6)
for x in(.15,.65,1.15,3.5,4.1):som(454.45+x,'estalo_boca',-3)
KN=[(0,dict(NEUTRO,te='aponta',mex=-128,mey=-150,mer=-6,cote=.4,luz=1,lampy=-90,boca=.6,vira=.2,ox=.4)),(1.4,_k(pisca=1,boca=0))]
def c2_noticia(T,t,g):# 461.45 -> 463.95
    palco(T,g,'roxo');c=T.c;raios(c,1230,560,18,AMAR,.22,t*.5,1500,120);desenha(c,ator('2not',4,KN,[(.05,'y',-700)],semente=55)(t),440,1010,.95);letreiro(c,'A MELHOR',1230,420,230,t=t-.6,rot=-4);letreiro(c,'NOTÍCIA DO VÍDEO',1230,640,190,BRA,t=t-1.0,rot=-4);vinheta(T.a,.4);corte(T,t)
som(461.6,'lampada',-5);som(462.1,'estampa',-5)
def c2_aprender(T,t,g):# 463.95 -> 472.30 dá para aprender: gente treinando
    c=T.c
    if t<1.2:V['kish'](T,21.5+t,z=1.08+.04*t,cx=.5,cy=.35,**FR);cr=CK;letreiro(c,'DÁ PARA APRENDER!',W/2,H-90,200,t=t-.1,rot=-3,passo=.015);u=t
    elif t<4.1:V['kish'](T,23.0+(t-1.2)*.95,z=1.16+.02*t,cx=.5,cy=.3,**FR);cr=CK;u=t-1.2;placa(c,'26 PESSOAS',520,H-170,130,t-1.25,sem=5,rot=-3);placa(c,'cegas e com visão',1330,H-150,84,t-2.65,cor=(240,232,250),sem=4,rot=-1,n='Outfit')
    elif t<5.85:V['samurai'](T,112+(t-4.1),z=1.12,cx=.5,cy=.4,nit=.1,cor=.1);cr=CB;u=t-4.1;letreiro(c,'10 SEMANAS',W/2,H-90,230,t=t-4.25,rot=-3)
    else:V['samurai'](T,(24.0+t-5.85) if t<7.1 else 28.75+(t-7.1),z=1.12,cx=.5,cy=.4,nit=.1,cor=.1);cr=CB;u=t-5.85;placa(c,'OS DOIS GRUPOS MELHORARAM',W/2,H-100,106,t-5.95,cor=(120,250,200),sem=6,rot=-2)
    vinheta(T.a,.45);credito(c,cr,9);corte(T,u)
som(464.1,'estampa',-4);som(465.25,'placa',-6);som(466.65,'placa',-7);som(468.25,'estampa',-5);som(469.95,'placa',-6)
KZ=[(0,dict(NEUTRO,pisca=2,vira=.3,boch=.2)),(.5,_k(boca=.6)),(.62,_k(boca=0)),(1.0,_k(boca=.6)),(1.12,_k(boca=0,pisca=1,te='joia',mex=-125,mey=-40,mer=-12,cote=.4,luz=1,lampy=-60))]
def c2_fim(T,t,g):# 472.30 -> 475.50 não precisa vir de nascença; a onda se fecha e vira lente de câmera
    palco(T,g,'azul');c=T.c;desenha(c,ator('2fim',4,KZ,semente=56,pisca=False)(t),440,1010,.95);ondas(c,560,560,t,(.5,1.0),AMAR,ang=0,vel=1500,n=3,R0=60,vida=.8,abre=60);letreiro(c,'NÃO PRECISA',1250,470,190,BRA,t=t-.75,rot=-3);letreiro(c,'NASCER ASSIM',1250,680,200,t=t-1.2,rot=-3);vinheta(T.a,.4)
    u=t-2.12
    if u>0:lente(c,W/2,H/2,mix(1500,300,suave(u/.75)),r(u,.0,.3),g)
    corte(T,t)
som(472.8,'estalo_boca',0);som(473.3,'estalo_boca',0);som(473.55,'estampa',-6);som(474.6,'lente',-3)
def lente(c,x,y,R_,a,g,rec=True):
    """a tela escurece em volta e sobram os anéis de uma lente"""
    p=skia.Path();p.setFillType(skia.PathFillType.kEvenOdd);p.addRect(skia.Rect.MakeWH(W,H));p.addCircle(x,y,R_);c.drawPath(p,tin((10,8,18),a));c.drawCircle(x,y,R_,tin((60,62,84),a,34));c.drawCircle(x,y,R_-22,tin(ESC,a,12));c.drawCircle(x,y,R_*.82,tin((70,60,130),.35*a,R_*.10));c.drawArc(skia.Rect.MakeLTRB(x-R_*.8,y-R_*.8,x+R_*.8,y+R_*.8),205,50,False,tin(BRA,.45*a,16))
CENAS2=[(387.98,c2_titulo),(390.75,c2_fecha),(395.75,c2_escuro),(410.05,c2_revela),(414.65,c2_rua),(416.95,c2_kish),(419.35,c2_bebe),(426.0,c2_volta),(430.65,c2_objeto),(435.55,c2_moeda),(438.55,c2_predio),(441.62,c2_trilha),(445.15,c2_dedinho),(449.30,c2_cientistas),(454.45,c2_cerebro),(461.45,c2_noticia),(463.95,c2_aprender),(472.30,c2_fim)]
