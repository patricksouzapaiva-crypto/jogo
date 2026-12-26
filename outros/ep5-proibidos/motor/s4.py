"""Caso 4: Movile (t = tempo dentro da cena; g = tempo da narração)."""
from pec5 import *
TERRA=[(0,(120,170,74)),(26,(150,104,58)),(120,(178,130,78)),(250,(134,92,60)),(400,(150,132,112)),(620,(104,92,88))]
_QI={}
def quadro_img(n,ss):
    k=(n,ss)
    if k not in _QI:a=np.asarray(V[n].quadro(ss+.4/24));_QI[k]=skia.Image.fromarray(np.ascontiguousarray(np.dstack([a,np.full(a.shape[:2],255,np.uint8)])))
    return _QI[k]
def bicho(c,n,ss,x,y,R,cx=.5,cy=.5,z=1.,cor=AMAR,rot=0):
    """quadro real de vídeo dentro de um círculo com aro"""
    s=quadro_img(n,ss);e=2*R/s.height()*z;c.save();c.translate(x,y);c.rotate(rot);c.drawCircle(5,10,R+14,tin(ESC,.45));c.drawCircle(0,0,R+13,tin(ESC));c.drawCircle(0,0,R+7,tin(cor));c.drawCircle(0,0,R-1,tin(ESC));p=skia.Path();p.addCircle(0,0,R-4);c.save();c.clipPath(p,True);c.translate(-cx*s.width()*e,-cy*s.height()*e);c.scale(e,e);c.drawImage(s,0,0,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear));c.restore();c.restore()
def c_titulo(T,t,g):palco(T,g,'azul');titulo(T,t,4,'SEM SOL');abre_preto(T,t,.12)
def c_mapa(T,t,g):# romênia, 1986
    on=mapa(T,t,(-34,20),(27.2,45.2),420,2000,{'Romania':1},ini=.0,dur=1.0);x,y,z=on(28.56,43.83);c=T.c
    if t>.70:u=t-.70;p=.5+.5*math.sin(u*9);c.drawCircle(x,y,34+26*p,tin(AMAR,.6*(1-p),8));c.drawCircle(x,y,20,tin(ESC));c.drawCircle(x,y,13,tin((255,84,50)));placa(c,'ROMÊNIA',430,860,160,u-.02,rot=-3,sem=5,alvo=(x-18,y+14))
    folhinha(c,'1986',1560,330,1.2,t-1.22,sub='ANO',rot=5)
def c_operarios(T,t,g):# operários estão furando o chão pra ver se dá pra construir uma usina
    s=.35;m=img4(T,'r_broca',t,.5,.55,1.05,1.22,3.4,cx1=.5,cy1=.5);treme5(T,int(2.4*math.sin(t*70)),0);placa(T.c,'VAI TER USINA AQUI?',1370,190,105,t-1.95,rot=1.5,sem=4)
def _corte_terra(c,g,y0,cav=None,luz=0.,gas=0.):
    """corte do terreno: camadas, e a caverna com o lago lá embaixo. y0 = altura da superfície na tela"""
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,y0-700),P2(0,y0)],[skia.Color(84,132,180),skia.Color(214,226,226)])));rg=np.random.default_rng(3)
    for i,(d,co) in enumerate(TERRA):
        p=skia.Path();p.moveTo(-60,y0+3000);yy=y0+d*1.9
        for x in range(-60,W+100,60):p.lineTo(x,yy+(6 if i<2 else 26)*math.sin(x*.004*(1+i*.3)+i*2)+8*math.sin(x*.013+i))
        p.lineTo(W+60,y0+3000);p.close();c.drawPath(p,tin(ESC,1,10));c.drawPath(p,tin(co))
    for i in range(150):x,d=rg.uniform(-40,W+40),rg.uniform(70,1500);e=rg.uniform(8,34);c.drawOval(skia.Rect.MakeXYWH(x,y0+d,e*1.6,e),tin(ESC,.16));c.drawOval(skia.Rect.MakeXYWH(x,y0+d-4,e*1.5,e*.8),tin(BRA,.10))
    if cav:
        q=cav(0);c.drawPath(q,tin(ESC,1,26));c.drawPath(q,tin((22,14,26)));c.save();c.clipPath(q,True);b=q.getBounds();hl=b.bottom()-b.height()*.30
        if luz>0:c.drawPath(q,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(960,b.top()),b.width()*.6,[skia.Color(255,220,140,int(200*luz)),skia.Color(255,190,90,0)])))
        w=skia.Path();w.moveTo(b.left(),b.bottom()+20)
        for x in range(int(b.left()),int(b.right())+30,20):w.lineTo(x,hl+5*math.sin(x*.03+g*3))
        w.lineTo(b.right()+30,b.bottom()+20);w.close();c.drawPath(w,tin((34,104,112)));w2=skia.Path(w);c.drawPath(w2,tin((130,216,206),.8,6));c.restore();c.drawPath(q,tin(AMAR,luz,9))
def _cav(cx,cy,w,h):
    def f(_):
        p=skia.Path();N=40;rg=np.random.default_rng(6);R=[1+.10*math.sin(3*a+1)+.06*math.sin(7*a)+rg.uniform(-.03,.03) for a in np.linspace(0,2*math.pi,N,endpoint=False)];P=[(cx+math.cos(a)*w*q,cy+math.sin(a)*h*q) for a,q in zip(np.linspace(0,2*math.pi,N,endpoint=False),R)];p.moveTo((P[-1][0]+P[0][0])/2,(P[-1][1]+P[0][1])/2)
        for i in range(N):a,b=P[i],P[(i+1)%N];p.quadTo(*a,(a[0]+b[0])/2,(a[1]+b[1])/2)
        p.close();return p
    return f
def c_vazio(T,t,g):# e a broca cai no vazio
    c=T.c;q=1.36;k=t/q;yb=mix(150,725,lim(k)**.8) if t<q else mix(725,925,sai(r(t,q,q+.22)))
    z=1+.06*r(t,0,1.3);c.save();c.translate(960,500);c.scale(z,z);c.translate(-960,-500);y0=110;_corte_terra(c,g,y0,_cav(960,880,640,175),luz=r(t,q,q+.3)*.9)
    tr=5*math.sin(t*90)*(t<q);f=skia.Path();f.addRect(skia.Rect.MakeLTRB(918+tr*.3,y0-20,1002+tr*.3,yb-60));c.drawPath(f,tin((20,12,18)));c.drawRect(skia.Rect.MakeLTRB(940+tr,-60,980+tr,yb-110),tin(ESC,1,16));c.drawRect(skia.Rect.MakeLTRB(940+tr,-60,980+tr,yb-110),tin((180,188,206)));s=(t*900)%80
    for i in range(-1,int((yb+60)/80)):y=-60+i*80+s;c.save();c.clipRect(skia.Rect.MakeLTRB(940+tr,-60,980+tr,yb-110));c.drawLine(936+tr,y,984+tr,y+40,tin((100,108,130),1,10));c.restore()
    b=skia.Path();b.addPoly([P2(912+tr,yb-120),P2(1008+tr,yb-120),P2(1022+tr,yb-60),P2(960+tr,yb),P2(898+tr,yb-60)],True);c.drawPath(b,tin(ESC,1,18));c.drawPath(b,tin((250,190,50)))
    for i in(-28,0,28):c.drawLine(960+i+tr,yb-116,960+i*.5+tr,yb-30,tin(ESC,.8,8))
    if t<q:
        rg=np.random.default_rng(int(t*24))
        for i in range(18):a=rg.uniform(-2.8,-.3);d=rg.uniform(20,150);c.drawCircle(960+math.cos(a)*d*1.3,yb-40+math.sin(a)*d,rg.uniform(5,16),tin((226,180,120)))
    else:
        rg=np.random.default_rng(2);u=t-q
        for i in range(20):x=960+rg.uniform(-120,120);y=715+rg.uniform(0,60)+900*u*u+rg.uniform(0,160)*u;e=rg.uniform(8,26);y<960 and c.drawCircle(x,y,e+5,tin(ESC)) ;y<960 and c.drawCircle(x,y,e,tin((150,132,112)))
    c.restore();s=math.exp(-max(0,t-q)*6)*(t>=q);treme5(T,int((5*(t<q)+22*s)*math.sin(t*83)),int(14*s*math.cos(t*71)));letreiro(c,'VAZIO!',1420,560,260,t=t-q-.04,rot=-4);vinheta(T.a,.4);corte(T,t,0,60,.1)
def c_abrir(T,t,g):# eles tinham acabado de abrir uma caverna que estava lacrada
    m=img4(T,'r_buraco',t,.5,.5,1.35,1.05,3.0);motas(T.c,g,30,(255,240,200),a=.6);letreiro(T.c,'LACRADA',W/2,980,230,t=t-1.92,rot=-2)
def c_linha(T,t,g):# havia 5 milhões e meio de anos. a nossa espécie inteira tem uns 300 mil : régua em escala
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(36,22,52),skia.Color(96,60,40)])));x0,x1=130,1790;y=620;k=suave(r(t,.12,2.05));xx=mix(x0,x1,k);z=3.45;v=suave(r(t,z,z+.45))
    for i in range(12):c.drawLine(mix(x0,x1,i/11),y+70,mix(x0,x1,i/11),y+110,tin(BRA,.6,6));texto(c,f'{5.5-i*.5:.1f}'.replace('.',',') if i<11 else 'HOJE',mix(x0,x1,i/11),y+162,40,BRA,'Outfit',a=.8)
    c.drawRoundRect(skia.Rect.MakeLTRB(x0-14,y-74,x1+14,y+74),20,20,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(x0,y-60,x1,y+60),10,10,tin((60,44,80)));c.save();c.clipRect(skia.Rect.MakeLTRB(x0,y-60,xx,y+60));c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(x0,0),P2(x1,0)],[skia.Color(130,70,30),skia.Color(240,160,50)])))
    for i in range(-2,60):q=skia.Path();q.moveTo(x0+i*40,y+60);q.lineTo(x0+i*40+50,y-60);c.drawPath(q,tin(ESC,.10,12))
    c.restore();0<k<1 and halo(c,xx,y,150,(255,220,120),.8);n=5500000*k;s=f'{int(round(n/50000))*50000:,}'.replace(',','.') if k<1 else '5.500.000';letreiro(c,s,W/2,300,260,t=9,rot=-2) if t>.12 else None;letreiro(c,'ANOS NO ESCURO',W/2,455,120,BRA,t=t-1.6,rot=-2)
    if v>0:
        w=(x1-x0)*.3/5.5;c.drawRect(skia.Rect.MakeLTRB(x1-w*v,y-60,x1,y+60),tin(CIANO));c.drawRect(skia.Rect.MakeLTRB(x1-w*v,y-60,x1,y+60),tin(ESC,1,6));halo(c,x1-w/2,y,130,CIANO,.5+.2*math.sin(g*6));bonequinho(c,x1-w/2,y-70,.95,t=t-z-.2);placa(c,'NOSSA ESPÉCIE: 300 MIL',1240,900,110,t-z-.75,rot=-2,sem=5,alvo=(x1-w/2,y+72))
    vinheta(T.a,.4);corte(T,t,0,60,.1)
def c_corda(T,t,g):# pra entrar, é corda
    filme(T,'mdescida',t,3.2,1.5,1.,1.04,1.12,.5,.5,brilho=1.15);letreiro(T.c,'CORDA',420,960,200,t=t-.62,rot=-3)
def c_apertado(T,t,g):filme(T,'mapertado',t,3.4,1.1,1.15,1.10,1.2,.4,.4,brilho=1.35);letreiro(T.c,'TÚNEL APERTADO',W/2,960,190,t=t-.10,rot=-2)
def c_mergulho(T,t,g):filme(T,'mmergulho',t,.6,1.3,1.,1.06,1.22,.6,.5,brilho=1.2);letreiro(T.c,'MERGULHO',W/2,960,210,CIANO,(20,100,170),t=t-.58,rot=-2)
def _tubo(c,x,y0,alt,w,k,cor,nome,t,g):barra(c,x,y0,alt,w,k,cor,nome,t,g=g)
def c_oxi(T,t,g):# o ar tem menos da metade do oxigênio normal
    filme(T,'mlago',t,.5,2.2,.8,1.05,1.1,.5,.5,brilho=.42,cred=False);c=T.c;barra(c,520,880,600,230,suave(r(t,.05,.5)),(110,200,255),'AR NORMAL',t-.02,g=g);barra(c,980,880,600,230,mix(1,.45,suave(r(t,.55,1.25)))*suave(r(t,.12,.45)),(90,255,180) if t<.9 else (255,120,80),'CAVERNA',t-.10,g=g);letreiro(c,'OXIGÊNIO',1520,430,170,CIANO,(20,100,170),t=t-.42,rot=-3);letreiro(c,'MENOS DA',1520,640,130,BRA,t=t-.70,rot=-3);letreiro(c,'METADE',1520,800,190,(255,96,70),(180,20,30),t=t-1.0,rot=-3)
def c_cem(T,t,g):# 100 vezes mais gás carbônico
    palco(T,g,'verm');c=T.c;rg=np.random.default_rng(5);n=int(100*suave(r(t,.25,1.2)))
    for i in range(100):
        if i>=n and i>0:break
        x=980+(i%10)*88;y=190+(i//10)*80;k=elast(t-.25-i*.009,3,9) if i else elast(t,3,8);p=6*math.sin(g*5+i);c.drawCircle(x,y+p,36*k,tin(ESC));c.drawCircle(x,y+p,30*k,tin((180,176,196)));k>.3 and (texto(c,'CO',x-5,y+p+10,27*k,ESC,'Outfit'),texto(c,'2',x+18,y+p+17,17*k,ESC,'Outfit'))
    letreiro(c,'100×',480,560,400,t=t-.05,rot=-4);letreiro(c,'MAIS GÁS CARBÔNICO',470,740,96,BRA,t=t-.62,rot=-4);vinheta(T.a,.4);corte(T,t,0,60,.1)
def c_ovo(T,t,g):# e cheiro de ovo podre
    def tras(c):
        for i in range(5):
            x=1130+i*170;p=skia.Path();p.moveTo(x,900)
            for j in range(1,40):y=900-j*17;p.lineTo(x+36*math.sin(j*.32+g*4+i),y)
            c.drawPath(p,tin((150,220,70),.55*r(t,.1,.4),20))
    P0=dict(NEUTRO,te='punho',td='punho',mex=70,mey=-70,mdx=-60,mdy=-60);fala(T,t,g,'azul','c_ovo',[(0,dict(NEUTRO,abe=1.1,abd=1.1)),(.22,dict(P0,abe=.35,abd=.35,se=14,sd=14,sae=-14,sad=14,tomba=-8,crot=-8,verm=.0,boca=.0)),(1.3,dict(P0,abe=.3,abd=.3,se=16,sd=16,sae=-14,sad=14,tomba=-10,crot=-10))],[(.2,'x',-300)],W/2-440,1060,1.12,linhas=[('OVO PODRE',1340,300,190,(190,240,90),.36,-3)],sem=13,dur=1.7,atras=tras,frente=lambda c,o:_ovo_podre(c,1330,780,2.0*elast(t-.05,2.4,7),g))
def _ovo_podre(c,x,y,e,g):
    if e<=0:return
    ovo(c,x,y,e,8*math.sin(g*3))
    c.save();c.translate(x,y);c.rotate(8*math.sin(g*3));c.scale(e,e);c.drawPath(seg((-40,-26),(-18,-6),(-26,14),(4,26),(-4,48)),tin(ESC,1,8))
    for a,b,q in((26,-30,13),(30,24,9),(-34,44,8)):c.drawCircle(a,b,q,tin((120,160,50),.8))
    c.restore()
def c_horas(T,t,g):# um pesquisador contou que não dá pra trabalhar mais de 5 ou 6 horas
    filme(T,'mcapacete',t,1.2,3.5,1.,1.05,1.18,.45,.5,brilho=mix(1.1,.62,r(t,1.7,2.1)));c=T.c
    if t>1.75:
        u=t-1.75;k=elast(u,2.4,7);c.save();c.translate(620,500);c.scale(k*1.35,k*1.35);R=210;c.drawCircle(8,14,R+22,tin(ESC,.5));c.drawCircle(0,0,R+20,tin(ESC));c.drawCircle(0,0,R,tin((252,248,236)));f=suave(r(u,.25,1.25));a=skia.Path();a.moveTo(0,0);a.arcTo(skia.Rect.MakeLTRB(-R+16,-R+16,R-16,R-16),-90,max(.1,180*f),False);a.close();c.drawPath(a,tin(VERM,.85))
        for i in range(12):b=math.radians(i*30);c.drawLine(math.cos(b)*(R-34),math.sin(b)*(R-34),math.cos(b)*(R-10),math.sin(b)*(R-10),tin(ESC,1,14 if i%3==0 else 7))
        for an,L_,w in((-90+180*f,R-92,22),(-90+2160*f,R-46,14)):b=math.radians(an);c.drawLine(0,0,math.cos(b)*L_,math.sin(b)*L_,tin(ESC,1,w))
        c.drawCircle(0,0,20,tin(ESC));c.restore();letreiro(c,'5 OU 6',1370,470,260,t=t-2.3,rot=-3);letreiro(c,'HORAS',1370,720,220,BRA,t=t-2.72,rot=-3)
def _rim(l):
    p=skia.Path();p.moveTo(l*58,-70);p.cubicTo(l*128,-78,l*150,30,l*96,82);p.cubicTo(l*60,104,l*40,64,l*62,34);p.cubicTo(l*78,8,l*70,-14,l*52,-26);p.cubicTo(l*36,-40,l*38,-68,l*58,-70);p.close();return p
def c_rins(T,t,g):# depois disso, os rins começam a falhar : raio-X
    c=T.c;fundorx(T,g);cx,cy=W/2+400,470;c.save();c.translate(cx,cy);c.scale(1.15,1.15);b=skia.Path();b.moveTo(-60,-400);b.cubicTo(-60,-330,-90,-320,-210,-290);b.cubicTo(-300,-260,-310,-160,-318,40);b.lineTo(-250,60);b.cubicTo(-236,-60,-226,-120,-210,-150);b.cubicTo(-190,0,-200,120,-226,260);b.lineTo(-236,560);b.lineTo(236,560);b.lineTo(226,260);b.cubicTo(200,120,190,0,210,-150);b.cubicTo(226,-120,236,-60,250,60);b.lineTo(318,40);b.cubicTo(310,-160,300,-260,210,-290);b.cubicTo(90,-320,60,-330,60,-400);b=une(b,oval(0,-470,96,118));c.drawPath(b,tin((90,150,230),.16));brilhante(c,b,AMAR,10,1,None)
    for i in range(12):y=-290+i*58;q=skia.Path();q.addRoundRect(skia.Rect.MakeLTRB(-22,y,22,y+44),10,10);c.drawPath(q,tin((200,226,255),.5));i<7 and i>0 and [c.drawPath(seg((s*24,y+10),(s*130,y+4),(s*168,y+66)),tin((200,226,255),.38,13)) for s in(-1,1)]
    p=r(t,.55,1.4);ap=.5+.5*math.sin(g*(8+8*p));cor=tuple(int(mix(a,b_,p)) for a,b_ in zip((255,150,120),(255,40,40)))
    for l in(-1,1):
        q=_rim(l);q.offset(0,170);hh=tin(cor,.35+.45*ap*p);hh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,34));c.drawPath(q,hh);c.drawPath(q,tin(ESC,1,12));c.drawPath(q,tin(cor));c.drawPath(q,tin(BRA,.5,4))
        if p>.4:rg=np.random.default_rng(4+l);pts=[(l*(56+i*16),110+i*28+rg.uniform(-8,8)+(16 if i%2 else -10)) for i in range(5)];c.drawPath(seg(*pts),tin(ESC,(p-.4)/.6,7))
    c.restore();letreiro(c,'OS RINS',480,460,240,BRA,t=t-.55,rot=-3);letreiro(c,'FALHAM',480,730,280,(255,84,70),(180,14,30),t=t-1.25,rot=-3);letreiro(c,'MODO RAIO-X',300,1010,80,CIANO,t=t-.15,rot=0);vinheta(T.a,.4);corte(T,t,0,60,.1)
def c_nada(T,t,g):# ali dentro não devia ter nada vivo
    filme(T,'mlago',t,1.,2.4,.8,1.04,1.16,.45,.5,brilho=mix(1.,.45,r(t,.9,1.9)));letreiro(T.c,'NADA VIVO',W/2,960,220,BRA,t=t-1.05,rot=-2);fecha_preto(T,t,1.92,2.18)
def c_bicho(T,t,g):# silêncio: o primeiro bicho de verdade
    filme(T,'mtransp',t,2.05,1.7,1.,1.02,1.22,.5,.5,brilho=1.05)
def c_mundo(T,t,g):# tem um mundo inteiro : a lanterna acende e os contornos aparecem
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H*.55),1200,[skia.Color(40,28,44),skia.Color(6,4,12)])));L_=[('mescorp',3.,270,330,150,.42,.5,1.5),('maranhasem',1.,1560,270,160,.5,.5,1.1),('mtatu',4.,300,760,150,.5,.5,1.15),('mescorpnada',2.0,1620,720,150,.58,.52,1.9),('mcentopeia2',8.0,700,230,140,.42,.58,1.05)]
    for i,(n,s,x,y,R,cx,cy,z) in enumerate(L_):
        k=elast(t-.10-i*.13,2.8,8)
        if k>.02:bicho(c,n,s,x+8*math.sin(g*2+i),y+8*math.cos(g*1.7+i),R*k,cx,cy,z,rot=6*math.sin(g*1.5+i))
    P=ator('c_mundo',1.6,[(0,dict(NEUTRO,te='aberta',td='aberta',mex=-120,mey=60,mdx=120,mdy=60,abe=1.0,abd=1.0,luz=0)),(.35,dict(NEUTRO,te='aberta',td='aberta',mex=-190,mey=-60,mer=-30,mdx=190,mdy=-60,mdr=30,abe=1.35,abd=1.35,se=-24,sd=-24,boca=.7,luz=1,lampy=-26))],[(.3,'y',-240)],semente=31,pisca=False);desenha(c,P(t),W/2,1075,.92);credito(c,KM,t);vinheta(T.a,.35);corte(T,t,0,60,.1)
def c_semcor(T,t,g):filme(T,'mtatu',t,3.,1.3,1.,1.06,1.16,.5,.5);letreiro(T.c,'SEM COR',W/2,960,210,BRA,t=t-.36,rot=-2)
def c_semolho(T,t,g):filme(T,'mbranco',t,.75,1.8,1.,1.05,1.3,.62,.4);letreiro(T.c,'SEM OLHO',W/2,960,210,BRA,t=t-.46,rot=-2)
def c_aranha(T,t,g):# uma aranha que continua fazendo teia
    filme(T,'maranhasem',t,.4,1.9,1.,1.05,1.18,.5,.45);placa(T.c,'ARANHA',440,950,140,t-.35,rot=-3,sem=5)
def c_teia(T,t,g):# num lugar onde não existe mosca
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(700,500),1200,[skia.Color(98,72,58),skia.Color(20,12,18)])));cx,cy=700,520;sw=1+.012*math.sin(g*4)
    A=[i*2*math.pi/14+.12*math.sin(i*2) for i in range(14)];Rm=[760+90*math.sin(i*1.9) for i in range(14)];k=sai(r(t,-.2,.5))
    for a,R in zip(A,Rm):c.drawLine(cx,cy,cx+math.cos(a)*R*k,cy+math.sin(a)*R*k,tin(BRA,.75,4))
    for j in range(1,10):
        if k*10<j:break
        p=skia.Path()
        for i in range(15):
            a=A[i%14];d=j*64*sw;q=(cx+math.cos(a)*d,cy+math.sin(a)*d)
            if i==0:p.moveTo(*q)
            else:a0=A[(i-1)%14];m=(a+a0)/2 if i<14 else (a+2*math.pi+a0)/2;p.quadTo(cx+math.cos(m)*d*.86,cy+math.sin(m)*d*.86,*q)
        c.drawPath(p,tin(BRA,.6,3.5))
    tabua(c,1400,470,760,470,'','',t-.12);u=t-.30
    if u>0:letreiro(c,'MOSCAS',1400,410,130,BRA,rot=0,fundo=None,t=u);letreiro(c,'0',1400,640,240,(255,96,70),(180,20,30),rot=0,fundo=None,t=u-.35)
    vinheta(T.a,.45);corte(T,t,0,60,.1)
def c_escorp(T,t,g):# um escorpião-d'água que só existe ali
    filme(T,'mescorp',t,2.1,2.3,1.,1.05,1.24,.5,.5);placa(T.c,"ESCORPIÃO-D'ÁGUA",W/2,955,130,t-.30,rot=-2,sem=4)
def c_centopeia(T,t,g):# e uma centopeia que manda em tudo
    filme(T,'mcentopeia2',t,6.7,2.1,1.,1.04,1.16,.5,.55);placa(T.c,'CENTOPEIA',440,950,140,t-.45,rot=-3,sem=5)
def _cento(c,x,y,e,g,juba=1.):
    """centopeia de desenho com juba de leão, de frente para a direita"""
    c.save();c.translate(x,y);c.scale(e,e);S=[(-620+i*92,60*math.sin(i*.55-g*5)) for i in range(13)]
    for i,(a,b) in enumerate(S[:-1]):
        for s in(-1,1):f=26*math.sin(g*14+i*1.1+(s>0)*math.pi);c.drawPath(seg((a,b+s*30),(a+f*.6,b+s*84),(a-16+f,b+s*128)),tin(ESC,1,22));c.drawPath(seg((a,b+s*30),(a+f*.6,b+s*84),(a-16+f,b+s*128)),tin((240,196,140),1,10))
    for a,b in S[:-1]:c.drawOval(skia.Rect.MakeLTRB(a-66,b-54,a+66,b+54),tin(ESC));c.drawOval(skia.Rect.MakeLTRB(a-55,b-43,a+55,b+43),tin((246,214,166)));c.drawOval(skia.Rect.MakeLTRB(a-30,b-34,a+34,b-10),tin(BRA,.4))
    a,b=S[-1];b+=-20;c.translate(a+40,b);k=juba
    if k>0:estouro(c,0,0,205*k,(222,130,40),20,4,g*6,lb=16,dent=.78);estouro(c,0,0,160*k,(250,176,60),20,8,-g*5,lb=0,dent=.8)
    for s in(-1,1):q=skia.Path();q.moveTo(s*30,-90);q.cubicTo(s*60,-210,s*130,-260,s*190,-250+20*math.sin(g*6+s));c.drawPath(q,tin(ESC,1,26));c.drawPath(q,tin((240,196,140),1,12))
    c.drawCircle(0,0,124,tin(ESC));c.drawCircle(0,0,111,tin((246,214,166)))
    for s in(-1,1):c.drawPath(seg((s*22,-26),(s*70,-46)),tin(ESC,1,15))
    n=skia.Path();n.addPoly([P2(-22,8),P2(22,8),P2(0,32)],True);c.drawPath(n,tin((120,60,40)));c.drawPath(seg((-44,58),(-20,46),(0,60),(20,46),(44,58)),tin(ESC,1,10))
    for s in(-1,1):f=skia.Path();f.addPoly([P2(s*34,60),P2(s*20,58),P2(s*26,88)],True);c.drawPath(f,tin(BRA));c.drawPath(f,tin(ESC,1,6))
    cr=skia.Path();cr.addPoly([P2(-84,-112),P2(-100,-206),P2(-48,-164),P2(0,-226),P2(48,-164),P2(100,-206),P2(84,-112)],True);cy=-10*abs(math.sin(g*5));cr.offset(0,cy);c.drawPath(cr,tin(ESC,1,20));c.drawPath(cr,tin(AMAR));[c.drawCircle(q,-140+cy,11,tin(co)) for q,co in((-46,(230,50,60)),(0,(60,160,240)),(46,(230,50,60)))];c.restore()
def c_leao(T,t,g):# ela é o leão daquele lugar
    palco(T,g,'verm');c=T.c;_cento(c,mix(-900,980,sai(r(t,0,.5))),470,1.05,g,elast(t-.5,2.4,6) if t>.5 else 0);letreiro(c,'O LEÃO DAQUI',W/2,975,210,t=t-.66,rot=-2);vinheta(T.a,.4);corte(T,t,0,60,.1)
_ES=[('mescorp',3.,.42,.5,1.5),('maranhasem',1.,.5,.5,1.1),('mtatu',4.,.5,.5,1.15),('mescorpnada',2.0,.58,.52,1.9),('mcentopeia2',8.0,.42,.58,1.05),('mtransp',3.,.5,.5,1.),('mbranco',1.2,.6,.45,1.),('maranha2',4.2,.3,.45,1.2),('mcentopeia3',6.0,.42,.55,1.0)]
def c_dezenas(T,t,g):# são dezenas de espécies. e 37 não existem em nenhum outro ponto da terra
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H/2),1200,[skia.Color(74,48,40),skia.Color(12,8,16)])));n=0
    for j in range(5):
        m=8 if j%2 else 7;m=(8,7,7,7,8)[j]
        for i in range(m):
            u=t-.08-n*.045;n+=1
            if u<=0:continue
            b=_ES[(i*2+j*4)%9];bicho(c,b[0],b[1],W/2+(i-(m-1)/2)*232,120+j*214,98*elast(u,2.8,8),b[2],b[3],b[4],cor=AMAR,rot=5*math.sin(g*2+n))
    c.drawPaint(tin((10,6,14),.30+.28*r(t,1.7,2.2)))
    if t<1.80:letreiro(c,'DEZENAS',W/2,560,260,BRA,t=t-.40,rot=-3);letreiro(c,'DE ESPÉCIES',W/2,760,170,BRA,t=t-.95,rot=-3)
    else:letreiro(c,'37',W/2,620,480,t=t-1.98,rot=-4);letreiro(c,'SÓ EXISTEM AQUI',W/2,890,170,BRA,t=t-2.75,rot=-2)
    credito(c,KM,t);vinheta(T.a,.4);corte(T,t,0,60,.1)
def _sol(c,g):
    estouro(c,0,0,170,AMAR,16,3,g*20,lb=12);c.drawCircle(0,0,104,tin((255,226,110)));c.drawCircle(0,0,104,tin(ESC,1,10))
def _planta(c):
    for w,co in((30,ESC),(14,(70,150,60))):c.drawPath(seg((0,130),(0,-60)),tin(co,1,w))
    for s,y in((-1,40),(1,0),(-1,-50),(1,-80)):c.save();c.translate(0,y);c.rotate(-34*s);f=skia.Path();f.moveTo(0,0);f.cubicTo(s*30,-56,s*110,-56,s*142,0);f.cubicTo(s*110,40,s*30,40,0,0);f.close();c.drawPath(f,tin(ESC,1,16));c.drawPath(f,tin((96,200,84)));c.restore()
def _prato(c):
    c.drawOval(skia.Rect.MakeLTRB(-150,-50,150,90),tin(ESC));c.drawOval(skia.Rect.MakeLTRB(-138,-42,138,78),tin((240,242,250)));c.drawOval(skia.Rect.MakeLTRB(-88,-18,88,54),tin((200,206,222)))
def c_comem(T,t,g):# e o que eles comem, se não tem sol, não tem planta, não tem nada?
    filme(T,'mlago',t,.2,4.3,.8,1.04,1.12,.5,.5,brilho=.40,cred=False);c=T.c
    from s5 import proibe
    letreiro(c,'E COMEM O QUÊ?',W/2,235,170,t=t-.25,rot=-2)
    for i,(d,q,nm) in enumerate(((lambda c:_sol(c,g),1.30,'SOL'),(_planta,2.10,'PLANTA'),(_prato,2.90,'NADA'))):proibe(c,400+i*560,600,215,d,t-q,.30,(36,40,90));letreiro(c,nm,400+i*560,985,140,BRA,t=t-q-.12,rot=-2)
def c_bacteria(T,t,g):# bactéria
    filme(T,'mfilamento',t,2.4,1.4,1.,1.1,1.5,.4,.5);letreiro(T.c,'BACTÉRIA',W/2,640,330,t=t-.24,rot=-3)
def c_nata(T,t,g):# uma nata que boia na água
    filme(T,'mnatapega',t,4.0,1.7,1.,1.05,1.18,.4,.4,brilho=1.1);placa(T.c,'NATA DE BACTÉRIA',W/2,955,125,t-.35,rot=-2,sem=4)
def c_gas(T,t,g):# e se alimenta do gás que sai da rocha
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(26,20,30),skia.Color(20,84,88),skia.Color(10,46,58)],[0,.35,1])));ro=skia.Path();ro.moveTo(-40,H+20);ro.lineTo(-40,860);rg=np.random.default_rng(8)
    for x in range(0,W+120,120):ro.lineTo(x,870+rg.uniform(-46,40))
    ro.lineTo(W+40,H+20);ro.close()
    for i in range(46):
        f=(t*.55+rg.random())%1;x=[300,820,1330,1700][i%4]+rg.uniform(-26,26)+22*math.sin(f*9+i);y=mix(880,360,f);e=rg.uniform(9,24)*(.6+f*.6);c.drawCircle(x,y,e+4,tin(ESC,.8));c.drawCircle(x,y,e,tin((206,240,120)));c.drawCircle(x-e*.3,y-e*.3,e*.28,tin(BRA,.9))
    c.drawPath(ro,tin(ESC,1,18));c.drawPath(ro,tin((112,94,86)))
    for x in(300,820,1330,1700):p=seg((x-14,880),(x+10,930),(x-10,980),(x+14,H+10));c.drawPath(p,tin(ESC,1,30));c.drawPath(p,tin((206,240,120),.9,10))
    for i in range(13):# a nata, com carinhas
        x=70+i*150;y=318+8*math.sin(g*3+i);a=1+.09*math.sin(g*8+i*1.7);b=skia.Rect.MakeLTRB(x-92*a,y-46,x+92*a,y+46);c.drawRoundRect(b.makeOutset(9,9),52,52,tin(ESC));c.drawRoundRect(b,46,46,tin(((250,232,170),(240,214,140),(255,244,200))[i%3]))
        for s in(-1,1):c.drawPath(seg((x+s*22-9,y-8),(x+s*22,y-16),(x+s*22+9,y-8)),tin(ESC,1,6))
        c.drawOval(skia.Rect.MakeLTRB(x-13,y+4,x+13,y+4+22*abs(math.sin(g*9+i))+3),tin((160,50,60)));c.drawOval(skia.Rect.MakeLTRB(x-13,y+4,x+13,y+4+22*abs(math.sin(g*9+i))+3),tin(ESC,1,5))
    letreiro(c,'COME O GÁS DA ROCHA',W/2,640,150,t=t-.72,rot=-2);vinheta(T.a,.4);corte(T,t,0,60,.1)
def c_cadeia(T,t,g):# é uma cadeia alimentar inteira que não precisa do sol
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H/2),1200,[skia.Color(74,48,40),skia.Color(12,8,16)])))
    L_=[('GÁS',None),('BACTÉRIA',('mfilamento',3.,.5,.5,1.2)),('BICHINHO',('mtatu',4.,.5,.5,1.15)),('CAÇADOR',('mescorp',3.,.42,.5,1.5)),('REI',('mcentopeia2',8.0,.42,.58,1.05))]
    for i in range(5):
        x=210+i*375;u=t-.06-i*.20
        if i and u>0:k=sai(r(u,-.02,.16));a,b=x-262,x-262+92*k;[c.drawLine(a,520,b,520,tin(co,1,w)) for w,co in((38,ESC),(20,AMAR))];q=skia.Path();q.addPoly([P2(b-6,480),P2(b+36,520),P2(b-6,560)],True);c.drawPath(q,tin(ESC,1,18));c.drawPath(q,tin(AMAR))
        if u<=0:continue
        k=elast(u,2.6,7);b=L_[i][1]
        if b:bicho(c,b[0],b[1],x,520,136*k,b[2],b[3],b[4])
        else:
            c.drawCircle(x,520,149*k,tin(ESC));c.drawCircle(x,520,142*k,tin(AMAR));c.drawCircle(x,520,132*k,tin((30,70,60)));[c.drawCircle(x+q[0]*k,520+q[1]*k+6*math.sin(g*4+q[0]),q[2]*k,tin((206,240,120))) for q in((-50,30,30),(20,-10,42),(52,56,22),(-20,-66,20))]
        letreiro(c,L_[i][0],x,790,92,BRA,t=u-.1,rot=-2)
    v=t-1.55
    if v>0:
        k=elast(v,2.6,7);c.save();c.translate(W/2-200,190);c.scale(k*.72,k*.72);_sol(c,g);c.restore()
        for j,(a,b,cc,dd) in enumerate(((-1,-1,1,1),(1,-1,-1,1))):
            f=sai(r(v,.28+j*.08,.38+j*.08))
            if f>0:
                for w,co in((52,ESC),(32,(255,54,60))):p=tin(co,1,w);p.setStrokeCap(skia.Paint.kRound_Cap);c.drawLine(W/2-200+a*120,190+b*120,W/2-200+a*120+(cc-a)*120*f,190+b*120+(dd-b)*120*f,p)
        letreiro(c,'SEM PRECISAR DO SOL',W/2,985,160,t=v-.2,rot=-2)
    credito(c,KM,t);vinheta(T.a,.4);corte(T,t,0,60,.1)
def c_apaga(T,t,g):# se ele apagasse amanhã
    m=img4(T,'r_sol',t,.5,.5,1.05,1.20,1.9);t<.5 and flash(T.a,.8*(1-t/.5),(255,200,90));letreiro(T.c,'E SE APAGASSE?',W/2,975,190,BRA,t=t-.30,rot=-2)
def c_sabendo(T,t,g):# esse pessoal ia demorar pra ficar sabendo
    filme(T,'mcentopeia2',t,1.9,2.6,.8,1.03,1.08,.45,.4);c=T.c;q=[4*float(np.interp(t,[.33,.67,1,1.33,1.67,2,2.33,2.6],v)) for v in([190,186,176,190,142,110,106,104],[62,54,54,64,84,116,132,140])];balao(c,1340,560,780,270,tuple(q),t-.30);letreiro(c,'APAGOU O QUÊ?',1340,602,130,ESC,cor2=ESC,borda=BRA,fundo=None,t=t-.45,rot=0)
def c_fechada(T,t,g):# por isso a caverna continua fechada
    filme(T,'mtunel',t,.2,2.4,.9,1.05,1.12,.5,.5,brilho=mix(1.2,.7,r(t,1.0,1.5)));tranca(T.c,t-.92,g);s=max(0,1-(t-1.34)/.25) if t>1.34 else 0;treme5(T,int(17*s*math.sin(t*80)),0)
def c_trinta(T,t,g):# em 2013, só umas 30 pessoas tinham entrado ali
    fot(T,'movsat',t,.55,.5,1.1,1.5,3.3,brilho=.5);c=T.c;folhinha(c,'2013',250,300,1.0,t-.10,sub='ATÉ',rot=-5)
    for i in range(30):bonequinho(c,560+(i%10)*132,300+(i//10)*220,1.0,t=t-.9-i*.028)
    letreiro(c,'30 PESSOAS',W/2,985,210,t=t-1.42,rot=-2)
def c_espaco(T,t,g):# naquela altura, muito mais gente já tinha ido pro espaço
    m=img4(T,'r_astronauta',t,.5,.42,1.03,1.14,3.2,cy1=.36,rot=1.6*math.sin(g*.9));n=int(500*suave(r(t,1.05,2.0)));t>1.02 and letreiro(T.c,f'ESPAÇO: MAIS DE {max(1,n)}',W/2,975,160,t=9,rot=-2)
def c_desce(T,t,g):# ponte: o poço continua descendo e vira um túnel de concreto
    c=T.c;k=r(t,0,1.8);p0=t*3.2+4*entra(k);i0=int(p0);f0=p0-i0;ang=np.linspace(0,2*math.pi,29)[:-1]
    def anel(id_):
        d=id_-p0
        z=1/(max(d,-.9)*.34+.42);con=lim((id_-6)/3);rg=np.random.default_rng(id_+3);e=430*z;P=[]
        for a in ang:sq=1/max(abs(math.cos(a)),abs(math.sin(a)));R=mix(1+rg.uniform(-.09,.09),min(sq,1.2),con);P.append((W/2+math.cos(a)*e*R*1.3,H/2+math.sin(a)*e*R))
        q=skia.Path();n=len(P)
        if con>.9:q.addPoly([P2(*u) for u in P],True)
        else:
            q.moveTo((P[-1][0]+P[0][0])/2,(P[-1][1]+P[0][1])/2)
            for j in range(n):q.quadTo(*P[j],(P[j][0]+P[(j+1)%n][0])/2,(P[j][1]+P[(j+1)%n][1])/2)
            q.close()
        return q,con,z,e,d
    def co(id_,d,con):v=lim(1.12-max(0,d)*.085);w=.9 if id_%2 else 1.;return tuple(int(v*w*mix(a,b,con)) for a,b in zip((142,98,62),(150,158,168)))
    q,con,z,e,d=anel(i0-1);c.drawPaint(tin(co(i0-1,0,con)))
    for id_ in range(i0-1,i0+17):
        q,con,z,e,d=anel(id_)
        if d<-.95:continue
        c.drawPath(q,tin(co(id_+1,d+1,lim((id_-5)/3))));c.drawPath(q,tin(ESC,.8,4+z*4))
        if con>.6 and id_%2==0:
            v=lim(1.1-max(0,d)*.07)
            for s in(-1,1):hh=tin((255,238,186),.95*v);hh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,2+3*z));c.drawRect(skia.Rect.MakeXYWH(W/2+s*e*.62-e*.11,H/2-e*.9,e*.22,e*.05),hh)
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H/2),480,[skia.Color(0,0,0,240),skia.Color(0,0,0,0)])));vinheta(T.a,.5);corte(T,t,0,60,.1);escuro(T,suave(r(t,1.45,1.78)))
_T=[(197.88,c_titulo),(199.40,c_mapa),(202.02,c_operarios),(205.40,c_vazio),(208.36,c_abrir),(211.36,c_linha),(217.26,c_corda),(218.70,c_apertado),(219.76,c_mergulho),(221.06,c_oxi),(223.24,c_cem),(225.44,c_ovo),(227.06,c_horas),(230.60,c_rins),(233.30,c_nada),(235.50,c_bicho),(237.14,c_mundo),(238.60,c_semcor),(239.84,c_semolho),(241.72,c_aranha),(243.68,c_teia),(245.86,c_escorp),(248.18,c_centopeia),(250.26,c_leao),(252.56,c_dezenas),(257.80,c_comem),(261.98,c_bacteria),(263.22,c_nata),(264.86,c_gas),(267.02,c_cadeia),(270.24,c_apaga),(272.02,c_sabendo),(274.60,c_fechada),(276.98,c_trinta),(280.26,c_espaco),(283.36,c_desce),(285.16,None)]
CENAS=[(a,_T[i+1][0],f) for i,(a,f) in enumerate(_T[:-1])]
