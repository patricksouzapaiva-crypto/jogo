"""Peças novas dos casos 5 a 1: títulos, contagem, botões, rachadura, osso, bonequinhos, raio-X, brilho."""
from cenas import *
from cenas import _k,_eco,_rosto,_tela_busca,_mentira,_u_,_v_,_celulas
for n in('chaplin','samurai','riot1','52094','27529','45085','197486','139804','152798','49809','29162','107773','267','378726','85006','143567','34283','262188'):V[n]=Video(f'/dev/shm/ep2/v/{n}.mp4')
V['joy']=Video('/dev/shm/ep2/v/joy.webm')
def escurece(T,k,cor=(0,0,0)):vaza(T.a,cor,lim(k))
def corte(T,t,ang=0,px=80,d=.14):
    if t<d:borrao(T.a,px*(1-t/d),ang)
def pisca_(T,t,k=.8,d=.11,cor=BRA):
    if 0<=t<d:flash(T.a,k*(1-t/d),cor)
def grad(c,a,b,rad=False):c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H*.46),1200,[skia.Color(*a),skia.Color(*b)]) if rad else skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(*a),skia.Color(*b)])))
def titulo(T,t,num,nome,cor=AMAR,cn=VERM,cn2=(170,10,40),tam=260,x=W/2,teste=None):
    """estouro com o número do caso e o nome embaixo"""
    c=T.c;k=elast(t-.02,2.6,7);c.save();c.translate(x,400);c.scale(k,k);estouro(c,14,18,330,ESC,18,5,t*10,lb=0);estouro(c,0,0,320,cor,18,5,t*10,lb=16);estouro(c,0,0,240,tuple(min(255,int(v*.5+128)) for v in cor),18,7,-t*14,lb=0);letreiro(c,str(num),-6,150,430,cn,cn2,rot=-4,fundo=ESC);c.restore()
    letreiro(c,nome,x,860,tam,BRA,t=t-.3,passo=.04)
    if teste and t>1.0:carimbo(c,teste,x+580,330,t-1.0)
def carimbo(c,txt,x,y,t,rot=10,cor=VERM,tam=86):
    if t<=0:return
    k=elast(t,3,8);w=larg(txt,tam)/2+44;c.save();c.translate(x,y);c.rotate(rot);c.scale(k,k);c.drawRoundRect(skia.Rect.MakeLTRB(-w,-tam*.93,w+20,tam*1.16),18,18,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-w,-tam*1.05,w,tam*.95),18,18,tin(cor));c.drawRoundRect(skia.Rect.MakeLTRB(-w+15,-tam*.87,w-15,tam*.78),12,12,tin(BRA,1,6));letreiro(c,txt,0,tam*.33,tam,BRA,rot=0,fundo=None,borda=tuple(int(v*.45) for v in cor));c.restore()
def contagem(c,x,y,R,resta,total,t=9,cor=AMAR,cor2=VERM,baixo=3):
    """círculo que esvazia com o número dentro"""
    n=math.ceil(resta-1e-6);f=1-(n-resta) if n>0 else 0;f=resta-math.floor(resta-1e-6) if n>0 else 0
    if n<=0:return
    q=1-f;k=elast(t,2.4,7)*(1+.16*(1-sai(q/.25)));co=cor2 if n<=baixo else cor;c.save();c.translate(x,y);c.scale(k,k);c.drawCircle(6,10,R*1.06,tin(ESC,.5));c.drawCircle(0,0,R,tin(ESC));c.drawArc(skia.Rect.MakeLTRB(-R*.86,-R*.86,R*.86,R*.86),-90,360*resta/total,False,tin(co,1,R*.13));letreiro(c,str(n),-R*.02,R*.42,R*1.25,co if n>baixo else (255,120,90),rot=0,t=9,fundo=None);c.restore()
def botao(c,txt,x,y,w,h,cor,t,aperta=0.,rot=0,tam=None):
    if t<=0:return
    k=elast(t,2.6,7);tam=tam or h*.62;e=tuple(int(v*.55) for v in cor);d=26*(1-aperta);c.save();c.translate(x,y);c.rotate(rot);c.scale(k,k);q=skia.Rect.MakeXYWH(-w/2,-h/2,w,h)
    c.drawRoundRect(q.makeOutset(12,12).makeOffset(6,34),40,40,tin(ESC,.55));c.drawRoundRect(skia.Rect.MakeLTRB(-w/2-10,-h/2-10+26-d,w/2+10,h/2+10+26),40,40,tin(ESC));c.drawRoundRect(q.makeOffset(0,26),32,32,tin(e));c.translate(0,26-d);c.drawRoundRect(q,32,32,tin(ESC,1,16));c.drawRoundRect(q,32,32,tin(cor));c.drawRoundRect(skia.Rect.MakeLTRB(-w/2+20,-h/2+14,w/2-20,-h/2+h*.26),18,18,tin(BRA,.35));letreiro(c,txt,0,tam*.36,tam,BRA,rot=0,fundo=None);c.restore()
def rachaduras(c,x,y,R,k,sem=1,n=13,achata=.38,cor=ESC,larg_=13):
    """rachadura que se espalha no chão a partir do ponto da batida"""
    if k<=0:return
    rg=np.random.default_rng(sem)
    for i in range(n):
        a=2*math.pi*i/n+rg.uniform(-.2,.2);L=R*rg.uniform(.55,1.1)*sai(k);px,py=x,y;p=skia.Path();p.moveTo(px,py);m=7
        for j in range(1,m+1):
            a2=a+rg.uniform(-.55,.55);d=L/m;px+=math.cos(a2)*d;py+=math.sin(a2)*d*achata;p.lineTo(px,py)
            if j in(3,5):
                q=skia.Path();q.moveTo(px,py);b=a2+rg.choice([-1,1])*.9;q.lineTo(px+math.cos(b)*d*1.2,py+math.sin(b)*d*1.2*achata);c.drawPath(q,tin(cor,1,larg_*.45))
        c.drawPath(p,tin(cor,1,larg_*(1-.3*rg.uniform())))
def pedras(c,x,y,t,sem=1,n=16,R=520,cor=(150,120,190)):
    rg=np.random.default_rng(sem)
    for i in range(n):
        a=rg.uniform(-math.pi*.93,-math.pi*.07);v=rg.uniform(.5,1.15)*R*2.2;s=rg.uniform(12,34);xx=x+math.cos(a)*v*t;yy=y+math.sin(a)*v*t+1500*t*t
        if yy>H+60 or t<=0:continue
        c.save();c.translate(xx,yy);c.rotate(rg.uniform(0,360)+t*rg.uniform(-500,500));p=skia.Path();m=6;p.addPoly([P2(math.cos(6.283*j/m)*s*rg.uniform(.7,1.1),math.sin(6.283*j/m)*s*rg.uniform(.7,1.1)) for j in range(m)],True);c.drawPath(p,tin(cor));c.drawPath(p,tin(ESC,1,6));c.restore()
def poeira(c,x,y,t,n=18,R=520,cor=BRA,sem=1,achata=.22,a=.8):
    """nuvem de poeira de desenho: rolos que se fundem num contorno só, com a sombra embaixo de cada rolo"""
    if t<=0 or t>1.15:return
    rg=np.random.default_rng(sem);k=r(t,.35,1.15);U=skia.Path();S=skia.Path()
    for i in range(n):
        an=rg.uniform(0,6.283);d=sai(t/1.1)*R*rg.uniform(.4,1);s=mix(26,92,sai(t/.5))*rg.uniform(.5,1)*(1-k)**.8
        if s<4:continue
        xx,yy=x+math.cos(an)*d,y+math.sin(an)*d*achata-50*t;U.addCircle(xx,yy,s);S.addCircle(xx,yy+s*.30,s*.72)
    U=skia.Simplify(U);S=skia.Op(U,skia.Simplify(S),skia.PathOp.kIntersect_PathOp);sc=tuple(int(v*.84) for v in cor[:3]);c.drawPath(U,tin(ESC,1,13));c.drawPath(U,tin(cor));c.drawPath(S,tin(sc))
def osso_(c,x,y,L,rot=0,cor=(250,246,228),e=1.,brilho=0.):
    """osso desenhado"""
    p=une(grosso(seg((-L/2,0),(L/2,0)),44),*[oval(l*L/2+l*8,s*26,34,32) for l in(-1,1) for s in(-1,1)]);c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e)
    if brilho:
        g=tin(AMAR,.75*brilho,46);g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,24));c.drawPath(p,g)
    c.drawPath(p,tin(ESC,1,24));c.drawPath(p,tin(cor));c.drawPath(seg((-L*.42,-9),(L*.36,-9)),tin(BRA,.9,9));c.drawPath(seg((-L*.3,12),(L*.42,12)),tin((190,176,150),.8,7));c.restore()
PELES=((244,206,170),(230,170,130),(196,136,96),(140,92,64),(250,220,190));CABS=((60,36,24),(24,20,24),(200,150,70),(150,66,34),(96,60,36));ROUPAS=((226,60,70),(40,140,220),(255,190,30),(60,180,110),(150,80,220),(240,130,40),(40,190,190))
def bonequinho(c,x,y,e,cor=AMAR,t=9,idoso=False,brilho=0):
    """pessoinha de queixo quadrado; y = pés. AMAR: cada uma com sua pele, cabelo e roupa; outra cor: todas iguais, num tom só"""
    k=elast(t,3,8)
    if k<=.01:return
    n=int(x*7.3+round(y/70)*11);v=max(cor)>200 and cor[2]<100;pe=PELES[n%5] if v else cor;ca=(236,238,246) if idoso else (CABS[n//3%5] if v else tuple(int(q*.62) for q in cor));ro=ROUPAS[n//2%7] if v else tuple(int(q*.8) for q in cor);ca_=(52,60,110) if v else tuple(int(q*.6) for q in cor);lon=n%3==0 and not idoso
    c.save();c.translate(x,y);c.scale(e*k,e*k*(1 if t>.5 else 1+.2*math.sin(t*20)*(1-t*2)))
    corpo=skia.Path();corpo.addRoundRect(skia.Rect.MakeLTRB(-34,-118,34,-46),24,24);bra=une(grosso(seg((-30,-100),(-52,-62)),20),grosso(seg((30,-100),(52,-62)),20));per=une(grosso(seg((-15,-52),(-17,-8)),24),grosso(seg((15,-52),(17,-8)),24));cab=skia.Path();cab.moveTo(-28,-176);cab.cubicTo(-28,-204,28,-204,28,-176);cab.lineTo(28,-134);cab.lineTo(20,-124);cab.lineTo(-20,-124);cab.lineTo(-28,-134);cab.close()
    cl=skia.Path();f=-122 if lon else -160;cl.moveTo(-36,f);cl.cubicTo(-46,-222,46,-222,36,f);cl.lineTo(27,f);cl.cubicTo(28,-172,14,-178,-4,-182);cl.cubicTo(-16,-178,-28,-172,-27,f);cl.close();mao=une(oval(-53,-58,11,11),oval(53,-58,11,11));u=une(corpo,bra,per,cab,cl,mao)
    c.drawPath(u,tin(ESC,1,15));c.drawPath(per,tin(ca_));c.drawPath(mao,tin(pe));c.drawPath(une(corpo,bra),tin(ro));c.drawPath(cab,tin(pe));c.drawPath(cl,tin(ca))
    for l in(-1,1):c.drawCircle(l*10,-160,4.6,tin(ESC))
    c.drawPath(seg((-10,-142),(0,-138),(10,-142)),tin(ESC,1,5));c.drawLine(-18,-125,18,-125,tin(ESC,1,5))
    if idoso:c.drawPath(seg((56,-62),(62,0)),tin(ESC,1,15));c.drawPath(seg((56,-62),(62,0)),tin((176,104,50),1,7));c.drawPath(seg((-26,-186),(0,-200),(26,-186)),tin(BRA,1,14))
    c.restore()
def esqueleto(t,x0=.40,x1=.60):
    """esqueleto que gira (vídeo livre), só a luz: máscara 0..1"""
    q=V['85006'].quadro(t%11.5,x0,0,x1,1);return cv2.GaussianBlur(q.max(2),(0,0),.8).astype(np.float32)/255.
def luz_(T,m,x,y,esc,cor,ganho=1.,halo=0.):
    """soma uma máscara de luz na tela (centro x,y)"""
    h,w=m.shape;M=np.float32([[esc,0,x-w*esc/2],[0,esc,y-h*esc/2]]);f=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_LINEAR)
    if halo:p=cv2.GaussianBlur(cv2.resize(f,(W//6,H//6),interpolation=cv2.INTER_AREA),(0,0),5);f=f*ganho+cv2.resize(p,(W,H))*halo
    else:f=f*ganho
    q=T.a[...,:3];q[:]=np.clip(q+f[...,None]*np.array(cor,np.float32),0,255).astype(np.uint8)
def grade_rx(c,g,cor=(40,120,200)):
    for i in range(0,W,96):c.drawLine(i,0,i,H,tin(cor,.16,2))
    for i in range(0,H,96):c.drawLine(0,i,W,i,tin(cor,.16,2))
    y=(g*420)%(H+300)-150;c.drawRect(skia.Rect.MakeLTRB(0,y-90,W,y),skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,y-90),P2(0,y)],[skia.Color(*cor,0),skia.Color(*cor,70)])));c.drawLine(0,y,W,y,tin(CIANO,.7,4))
def balao(c,x,y,w,h,ponta,t,cor=BRA):
    if t<=0:return
    k=elast(t,2.8,8);c.save();c.translate(*ponta);c.scale(k,k);c.translate(-ponta[0],-ponta[1]);b=skia.Path();b.addRoundRect(skia.Rect.MakeXYWH(x-w/2,y-h/2,w,h),70,70);q=skia.Path();s=1 if ponta[1]>y else -1;bx=min(max(ponta[0],x-w*.32),x+w*.32);q.moveTo(bx-46,y+s*h*.42);q.lineTo(*ponta);q.lineTo(bx+46,y+s*h*.42);q.close();b=une(b,q);d=skia.Path(b);d.offset(10,14);c.drawPath(d,tin(ESC,.7));c.drawPath(b,tin(ESC,1,16));c.drawPath(b,tin(cor));c.restore();return k
def fita(c,pts,t,cor=((255,206,20),(255,120,60)),larg_=70,a=.9,amp=26,vel=2.2,ate=1.):
    """rastro de cheiro: fita colorida e viva que segue uma curva (pts) até a fração `ate`"""
    p=np.array(pts,float);n=len(p);N=70;u=np.linspace(0,1,N)*(n-1);i=np.clip(u.astype(int),0,n-2);f=(u-i)[:,None];g=lambda k:p[np.clip(i+k,0,n-1)];q=.5*((2*g(0))+(-g(-1)+g(1))*f+(2*g(-1)-5*g(0)+4*g(1)-g(2))*f**2+(-g(-1)+3*g(0)-3*g(1)+g(2))*f**3)
    m=max(2,int(N*lim(ate)));q=q[:m];d=np.gradient(q,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-6;nn=np.stack([-d[:,1],d[:,0]],1);s=np.linspace(0,1,N)[:m]
    for k,(fa,ap,wd) in enumerate(((0,1.,1.),(2.2,1.5,.5),(4.1,.7,.34))):
        o=np.sin(s*9-t*vel*2+fa)*amp*ap;w=larg_*wd*np.sin(np.pi*np.clip(np.linspace(.04,1,m),0,1))**.5*(.75+.35*np.sin(s*7+t*2+fa))/2;E=q+nn*(o+w)[:,None];D=q+nn*(o-w)[:,None];pa=skia.Path();pa.addPoly([P2(float(x),float(y)) for x,y in np.vstack([E,D[::-1]])],True);co=cor[k%2];
        if k==0:b=tin(cor[1],.45*a,34);b.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,20));c.drawPath(pa,b)
        c.drawPath(pa,tin(tuple(min(255,v+30) for v in co),a*(.62,.8,.9)[k]));c.drawPath(pa,tin(BRA,a*.55,2.5))
    return q[-1]

V['scil']=Video('/dev/shm/ep2/v/scil.mp4')
