"""Peças comuns do episódio 3: usa base, mascote e pecas do episódio 2 (só leitura) e troca as pastas de imagem e vídeo."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../../ep2-humanos/motor')
import base;base.C='/dev/shm/ep3/c/'
from pecas import *
import pecas
SONS=[]
def som(g,nome,v=0.,**k):SONS.append((round(g,3),nome,v,k))
ATOR={}
def ator(nome,*a,**k):
    if nome not in ATOR:ATOR[nome]=Ator(*a,**k)
    return ATOR[nome]
def _k(**k):return k
def soco(t,t0,f=.05,d=.35):return 1+f*(1-sai(r(t,t0,t0+d))) if t>=t0 else 1.
def treme(t,t0,a=14,d=.45):
    u=t-t0
    if u<0 or u>d:return 0,0
    k=a*(1-u/d)**2;return math.sin(u*70)*k,math.cos(u*83)*k*.7
def mira(c,t,pad=70,l=90,cor=AMAR):# cantos de câmera
    k=sai(r(t,.0,.4));p=pad+(1-k)*120
    for x,y,a,b in((p,p,1,1),(W-p,p,-1,1),(p,H-p,1,-1),(W-p,H-p,-1,-1)):
        q=skia.Path();q.moveTo(x+a*l,y);q.lineTo(x,y);q.lineTo(x,y+b*l);c.drawPath(q,tin(ESC,.8*k,16));c.drawPath(q,tin(cor,k,7))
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
def luz_(T,m,x,y,esc,cor,ganho=1.,halo=0.):
    """soma uma máscara de luz na tela (centro x,y)"""
    h,w=m.shape;M=np.float32([[esc,0,x-w*esc/2],[0,esc,y-h*esc/2]]);f=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_LINEAR)
    if halo:p=cv2.GaussianBlur(cv2.resize(f,(W//6,H//6),interpolation=cv2.INTER_AREA),(0,0),5);f=f*ganho+cv2.resize(p,(W,H))*halo
    else:f=f*ganho
    q=T.a[...,:3];q[:]=np.clip(q+f[...,None]*np.array(cor,np.float32),0,255).astype(np.uint8)
def balao(c,x,y,w,h,ponta,t,cor=BRA):
    if t<=0:return
    k=elast(t,2.8,8);c.save();c.translate(*ponta);c.scale(k,k);c.translate(-ponta[0],-ponta[1]);b=skia.Path();b.addRoundRect(skia.Rect.MakeXYWH(x-w/2,y-h/2,w,h),70,70);q=skia.Path();s=1 if ponta[1]>y else -1;bx=min(max(ponta[0],x-w*.32),x+w*.32);q.moveTo(bx-46,y+s*h*.42);q.lineTo(*ponta);q.lineTo(bx+46,y+s*h*.42);q.close();b=une(b,q);d=skia.Path(b);d.offset(10,14);c.drawPath(d,tin(ESC,.7));c.drawPath(b,tin(ESC,1,16));c.drawPath(b,tin(cor));c.restore();return k
# ------------------------------------------------------------------ lâmpada (vida), igual à do personagem
_VID=skia.Path();_VID.moveTo(-34,-34);_VID.cubicTo(-38,-74,-78,-90,-78,-146);_VID.cubicTo(-78,-250,78,-250,78,-146);_VID.cubicTo(78,-90,38,-74,34,-34);_VID.close()
def _misc(a,b,k):return tuple(int(mix(u,v,k)) for u,v in zip(a,b))
def lampada(c,x,y,e,luz=1.,rot=0.,t=0.,raio=True,trinca=0.):
    """lâmpada em pé, centro do vidro em (x,y); luz 0 apagada .. 1 acesa"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);c.translate(0,140);l=lim(luz)
    if l>.02:
        c.drawCircle(0,-140,250,skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(0,-140),250,[skia.Color(255,214,40,int(185*l)),skia.Color(255,190,20,0)])))
        if raio:
            for k in range(9):
                a=math.radians(-90+(k-4)*27);r0=114+8*l;r1=r0+38*l*(1 if k%2 else .7)*(1+.12*math.sin(t*5+k));q=seg((math.cos(a)*r0,-146+math.sin(a)*r0),(math.cos(a)*r1,-146+math.sin(a)*r1));c.drawPath(q,tin(ESC,l,24));c.drawPath(q,tin(AMAR,l,12))
    rosca=skia.Path();rosca.addRoundRect(skia.Rect.MakeLTRB(-36,-36,36,14),10,10);pt=oval(0,18,17,10);tudo=une(_VID,rosca,pt);s=skia.Path(tudo);s.offset(7,10);c.drawPath(s,tin(ESC,.5));c.drawPath(tudo,tin(ESC,1,30))
    volume(c,_VID,_misc((92,86,108),(255,222,40),l),_misc((44,38,60),(240,150,0),l),dx=-14,dy=-10,blur=14,forca=.85)
    f=skia.Path();f.moveTo(-14,-40);f.lineTo(-20,-108);f.cubicTo(-46,-138,-4,-146,-6,-112);f.cubicTo(-2,-104,4,-104,6,-112);f.cubicTo(4,-146,46,-138,20,-108);f.lineTo(14,-40);c.drawPath(f,tin(_misc((40,34,52),(255,255,255),l),1,7));c.drawPath(oval(-40,-178,15,26,28),tin(BRA,mix(.35,.9,l)))
    if trinca>0:
        for p in(((-30,-228),(-8,-190),(-34,-168),(-2,-138)),((-8,-190),(26,-176),(40,-196)),((-34,-168),(-62,-156))):
            q=skia.Path();q.moveTo(*p[0]);[q.lineTo(*z) for z in p[1:]];c.drawPath(q,tin((14,10,20),trinca,6))
    c.drawPath(pt,tin(ESC));volume(c,rosca,(120,118,130),(40,38,50),dx=-10,dy=-4,blur=6)
    for yy in(-20,-4):c.drawPath(seg((-34,yy+3),(0,yy+8),(34,yy)),tin(ESC,1,6))
    c.restore()
def vidas(c,t,g,acesas=6,quebra=-9.,pisca=-9.,x0=74,y0=92,e=.36,passo=92,entra_=0.,sexta=1.):
    """placar de seis lâmpadas no alto à esquerda. quebra: segundos desde que uma apagou"""
    for i in range(6):
        k=elast(entra_-i*.07,3,7) if entra_<3 else 1
        if k<=.01:continue
        l=1. if i<acesas else 0.
        if i==acesas-1+(1 if quebra>=0 else 0) and quebra>=0:l=max(0,(1 if quebra<.12 else (.35 if int(quebra*16)%2 else .05)) if quebra<.5 else 0)
        lampada(c,x0+i*passo,y0+(1-k)*-160,e*(1+.10*math.exp(-max(0,quebra)*6)*(quebra>=0)),l*(.93+.07*math.sin(g*2.3+i*1.7)),rot=4*math.sin(g*1.3+i),t=g+i,raio=False)
# ------------------------------------------------------------------ raio
def _zig(x0,y0,x1,y1,rg,n=6,amp=.20):
    p=[(x0,y0),(x1,y1)]
    for _ in range(n):
        q=[p[0]]
        for a,b in zip(p,p[1:]):
            L=math.hypot(b[0]-a[0],b[1]-a[1]);o=rg.normal(0,amp)*L;nx,ny=-(b[1]-a[1])/(L+1e-6),(b[0]-a[0])/(L+1e-6);q+=[((a[0]+b[0])/2+nx*o,(a[1]+b[1])/2+ny*o),b]
        p=q
    return p
def _fio(c,p,w0,w1,cor,a=1.,bl=0):
    n=len(p);E,D=[],[]
    for i,(x,y) in enumerate(p):
        a0=p[max(0,i-1)];b0=p[min(n-1,i+1)];L=math.hypot(b0[0]-a0[0],b0[1]-a0[1])+1e-6;nx,ny=-(b0[1]-a0[1])/L,(b0[0]-a0[0])/L;w=mix(w0,w1,i/(n-1))/2;E.append(P2(x+nx*w,y+ny*w));D.append(P2(x-nx*w,y-ny*w))
    q=skia.Path();q.addPoly(E+D[::-1],True);k=tin(cor,a)
    if bl:k.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,bl))
    c.drawPath(q,k)
def raio(c,x0,y0,x1,y1,sem=1,larg_=26,a=1.,cresce=1.,ramos=4,cor=(150,110,255),nit=5):
    """raio desenhado: brilho violeta, contorno escuro, corpo claro e miolo branco; cresce 0..1 de cima para baixo"""
    if a<=0 or cresce<=0:return
    rg=np.random.default_rng(sem);p=_zig(x0,y0,x1,y1,rg,nit,.16);n=max(2,int(len(p)*cresce));L=math.hypot(x1-x0,y1-y0);R=[]
    for j in range(ramos):
        i=int(len(p)*rg.uniform(.15,.75));ang=math.atan2(y1-y0,x1-x0)+rg.choice([-1,1])*rg.uniform(.45,.9);l=L*rg.uniform(.16,.34);q=_zig(p[i][0],p[i][1],p[i][0]+math.cos(ang)*l,p[i][1]+math.sin(ang)*l,rg,4,.16)
        if i<n:R.append(q)
    p=p[:n];e=larg_
    _fio(c,p,e*4.2,e*2.6,cor,.55*a,e*1.1)
    for q in R:_fio(c,q,e*1.9,e*.6,cor,.4*a,e*.7)
    for q in R:_fio(c,q,e*.95,e*.25,ESC,a)
    _fio(c,p,e*1.75,e*1.05,ESC,a)
    for q in R:_fio(c,q,e*.55,e*.08,(236,226,255),a)
    _fio(c,p,e*1.05,e*.5,(214,190,255),a);_fio(c,p,e*.62,e*.26,BRA,a)
def raio_t(c,t,x0,y0,x1,y1,sem=1,larg_=26,d=.55,**k):
    """raio com vida: desce em 3 quadros, treme trocando de forma e some"""
    if t<0 or t>d:return 0
    f=int(t*12);a=1 if t<d*.45 else 1-r(t,d*.45,d);raio(c,x0,y0,x1,y1,sem+f*(1 if t<d*.7 else 0),larg_*(1.25 if t<.1 else 1)*(1-.4*r(t,.1,d)),a,cresce=lim((t+.045)/.12),**k);return a
def clarao(T,t,k=.85,d=.42,cor=(236,226,255)):
    """luz do raio: estala, falha e volta mais fraca, como relâmpago de verdade"""
    if t<0 or t>d:return
    f=1. if t<.05 else .15 if t<.09 else .75 if t<.14 else .55*(1-r(t,.14,d));flash(T.a,k*f,cor)
def chuva(c,t,n=150,ang=14,a=.45,comp=70,vel=2300,sem=3,cor=(210,222,255),larg_=2.6):
    rg=np.random.default_rng(sem);dx=math.tan(math.radians(ang));p1,p2=skia.Path(),skia.Path()
    for i in range(n):
        x,y,v,l=rg.uniform(-300,W+300),rg.uniform(0,H+200),rg.uniform(.75,1.3),rg.uniform(.6,1.4);yy=(y+t*vel*v)%(H+260)-130;xx=x-yy*dx+150;q=p1 if i%3 else p2;q.moveTo(xx,yy);q.lineTo(xx-dx*comp*l,yy+comp*l)
    c.drawPath(p1,tin(cor,a*.7,larg_));c.drawPath(p2,tin(BRA,a,larg_*1.5))
def pingos(c,t,y0,y1,n=26,sem=4,a=.7):
    rg=np.random.default_rng(sem)
    for i in range(n):
        f=(t*2.6+rg.uniform(0,1));k=f%1;rr=np.random.default_rng(sem*1000+i*37+int(f));x,y=rr.uniform(0,W),rr.uniform(y0,y1);s=8+26*k*(y-y0+80)/(y1-y0+80);c.drawOval(skia.Rect.MakeLTRB(x-s,y-s*.3,x+s,y+s*.3),tin(BRA,a*(1-k),3))
# ------------------------------------------------------------------ cartas A / B, contador e contagem
CA,CB=(40,150,240),(240,120,30)
def carta(c,L,txt,x,y,e,t,cor,escolha=0.,erra=0.,rot=0,txt2=None):
    if t<=0:return
    k=elast(t,2.5,6.5);c.save();c.translate(x,y);c.rotate(rot+(1-min(1,k))*14);c.scale(e*k,e*k);q=skia.Rect.MakeLTRB(-250,-330,250,330);esc=tuple(int(v*.55) for v in cor)
    c.drawRoundRect(q.makeOffset(16,22),46,46,tin(ESC,.75));c.drawRoundRect(q.makeOutset(10,10),52,52,tin(ESC));c.drawRoundRect(q,46,46,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,-330),P2(0,330)],[skia.Color(*tuple(min(255,int(v*1.12+16)) for v in cor)),skia.Color(*esc)])))
    c.save();c.clipRRect(skia.RRect.MakeRectXY(q,46,46),True);reticula(c,-250,-330,420,300,BRA,.18,26);c.restore();c.drawRoundRect(q.makeInset(20,20),32,32,tin(BRA,.9,7))
    letreiro(c,L,0,60 if txt else 130,400 if txt else 470,BRA,cor2=(255,236,150),rot=-3,t=9,fundo=esc)
    if txt:
        for i,s in enumerate([txt]+([txt2] if txt2 else [])):letreiro(c,s,0,(196 if txt2 else 232)+i*78,72,AMAR,rot=-2,t=9,fundo=None)
    if erra>0:c.drawRoundRect(q.makeOutset(10,10),52,52,tin((10,6,20),.62*min(1,erra)));u=sai(min(1,erra*1.2));c.drawLine(-170,-230,-170+340*u,-230+460*u,tin(ESC,1,74));c.drawLine(-170,-230,-170+340*u,-230+460*u,tin(VERM,1,46));u=sai(lim(erra*1.2-.35));u and(c.drawLine(170,-230,170-340*u,-230+460*u,tin(ESC,1,74)),c.drawLine(170,-230,170-340*u,-230+460*u,tin(VERM,1,46)))
    if escolha>0:c.drawRoundRect(q.makeOutset(20,20),60,60,tin(AMAR,min(1,escolha*3),20))
    c.restore()
def raiozinho(c,x,y,e,cor=AMAR,rot=8):
    """ícone de raio de quadrinho"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);p=skia.Path();p.addPoly([P2(*q) for q in((18,-100),(-52,14),(-8,14),(-30,100),(54,-26),(10,-26),(44,-100))],True);s=skia.Path(p);s.offset(9,12);c.drawPath(s,tin(ESC,.7));c.drawPath(p,tin(ESC,1,30));c.drawPath(p,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,-100),P2(0,100)],[skia.Color(255,238,110),skia.Color(*cor)])));c.drawPath(seg((14,-88),(-30,-6)),tin(BRA,.85,8));c.restore()
def contador(c,n,t,x=1640,y=905,e=1.):
    """placar de raios: o número novo cai com peso por cima do antigo"""
    u=t;k=1. if u>.6 else elast(u+.02,2.6,7);c.save();c.translate(x,y);c.scale(e,e);dy=-520*(1-entra(r(u,-.12,.06))) if n>1 and u<.06 else 0
    q=skia.Rect.MakeLTRB(-210,-112,210,118);c.save();c.rotate(-3+7*math.exp(-max(0,u)*5)*math.sin(max(0,u)*26));c.drawRoundRect(q.makeOffset(12,16),34,34,tin(ESC,.6));c.drawRoundRect(q.makeOutset(9,9),40,40,tin(ESC));c.drawRoundRect(q,34,34,tin((84,34,170)));c.drawRoundRect(q.makeInset(12,12),24,24,tin(AMAR,1,6));raiozinho(c,-118,2,.86)
    letreiro(c,(str(n-1) if dy and n>1 else str(n)),62,78,212,BRA,cor2=(255,232,140),rot=0,t=9,fundo=None);c.restore()
    if dy:letreiro(c,str(n),62,78+dy,212,BRA,cor2=(255,232,140),rot=0,t=9,fundo=None)
    if 0<=u<.3:raios(c,0,0,14,AMAR,.55*(1-u/.3),.2,430,150)
    c.restore()
def guardachuva(c,x,y,e,rot=0.,abre=1.,cor=ROXO,cor2=AMAR,ponta=0.):
    """guarda-chuva de desenho; (x,y) = mão no cabo. abre 0 fechado .. 1 aberto. ponta: brilho no metal"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);w=mix(34,300,abre);h=mix(300,190,abre);top=-430
    c.drawPath(seg((0,40),(0,top-46)),tin(ESC,1,26));c.drawPath(seg((0,40),(0,top-46)),tin((210,214,228),1,12));g=skia.Path();g.moveTo(0,40);g.cubicTo(0,120,-74,120,-70,60);c.drawPath(g,tin(ESC,1,40));c.drawPath(g,tin((176,104,50),1,24))
    d=skia.Path();d.moveTo(-w,top+h);d.cubicTo(-w*.9,top+10,-w*.35,top,0,top);d.cubicTo(w*.35,top,w*.9,top+10,w,top+h);n=4
    for i in range(n):a=w-2*w*i/n;b=w-2*w*(i+1)/n;d.quadTo((a+b)/2,top+h-46*abre,b,top+h)
    d.close();c.drawPath(d,tin(ESC,1,26));c.drawPath(d,tin(cor));c.save();c.clipPath(d,True)
    for i in(0,2):
        a=w-2*w*i/n;b=w-2*w*(i+1)/n;q=skia.Path();q.moveTo(0,top);q.quadTo(a*.8,top+h*.3,a,top+h);q.lineTo(b,top+h);q.quadTo(b*.8,top+h*.3,0,top);q.close();c.drawPath(q,tin(cor2))
    c.drawPath(seg((-w*.7,top+h*.5),(-w*.45,top+h*.16),(-w*.1,top+20)),tin(BRA,.5,14));c.restore();c.drawPath(d,tin(ESC,1,9));c.drawPath(seg((0,top),(0,top-52)),tin(ESC,1,24));c.drawPath(seg((0,top),(0,top-50)),tin((240,244,255),1,11))
    if ponta>0:
        for i in range(8):a=i*math.pi/4+ponta*2;l=60+30*math.sin(ponta*12+i);c.drawLine(math.cos(a)*20,top-50+math.sin(a)*20,math.cos(a)*l,top-50+math.sin(a)*l,tin(AMAR,min(1,ponta*4),9))
    c.restore()
def pauseai(c,t,x=960,y=150):
    if t<=0:return
    k=elast(t,2.6,7);c.save();c.translate(x,y);c.scale(k,k);c.rotate(-3);w=300;q=skia.Rect.MakeLTRB(-w,-74,w,74);c.drawRoundRect(q.makeOffset(10,14),30,30,tin(ESC,.7));c.drawRoundRect(q.makeOutset(9,9),36,36,tin(ESC));c.drawRoundRect(q,30,30,tin(VERM));c.drawRoundRect(q.makeInset(11,11),22,22,tin(BRA,1,6))
    for i in(0,1):c.drawRoundRect(skia.Rect.MakeXYWH(-250+i*44,-42,28,84),6,6,tin(BRA))
    letreiro(c,'PAUSA AÍ!',55,38,104,BRA,rot=0,t=9,fundo=None,borda=(120,0,20));c.restore()

def megafone(c,x,y,e,rot=0):
    """megafone na mão, boca larga para a esquerda"""
    if e<=.01:return
    c.save();c.translate(x,y);c.rotate(rot-4);c.scale(e,e);p=skia.Path();p.moveTo(70,-26);p.lineTo(-120,-92);p.lineTo(-120,92);p.lineTo(70,26);p.close();b=skia.Path();b.addRoundRect(skia.Rect.MakeLTRB(60,-34,120,34),12,12);cab=grosso(seg((10,30),(14,88)),26);u=une(p,b,cab)
    c.drawPath(u,tin(ESC,1,24));c.drawOval(skia.Rect.MakeLTRB(-156,-104,-84,104),tin(ESC));c.drawPath(cab,tin((60,50,80)));c.drawPath(p,tin(BRA));q=skia.Path();q.moveTo(-60,-71);q.lineTo(-10,-54);q.lineTo(-10,54);q.lineTo(-60,71);q.close();c.drawPath(q,tin(VERM));c.drawPath(b,tin(VERM));c.drawOval(skia.Rect.MakeLTRB(-146,-93,-94,93),tin(AMAR));c.drawOval(skia.Rect.MakeLTRB(-132,-66,-104,66),tin((90,50,10)));c.drawPath(seg((-80,-66),(50,-20)),tin((214,208,232),1,8));c.restore()
