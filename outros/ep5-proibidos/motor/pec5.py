"""Peças do episódio 5: usa o motor dos episódios 2, 3 e 4 (só leitura) e acrescenta portas, corrente e cadeado, bandeira, carteira de identidade, cocô com raio-X, corte do fundo do mar e a ilha que encolhe."""
import sys,os
_A=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[_A,_A+'/../../ep4-encostaria/motor']
from pec4 import *
import mais,base
from cenas4 import img4,selo_,bracom,M
from mais import mapa,folhinha,ficha
base.C='/dev/shm/ep5/c/';mais.VV='/dev/shm/ep5/v/';V.clear()
KN='Surtur fer sunnan, Ósvaldur Knudsen, 1964'
for n in 'lavamar lavario lavafonte lava4 lava5 porto coluna fundo1 fundo2 aviao aviao2 jato espia bote bote2 praia cone jato2 jato3 negra duna sozinho paredao areia ilha vapor mar aerea'.split():CR[n]=KN
CR['amanhece']='haruudu, Pixabay';CR['mataverde']='Kililla, Pixabay';CR['tunel']='Into Eternity, Michael Madsen, 2010';CR['mata']='Drone_Aventura, Pixabay'
KOKI='National Land Image Information (Japão)'
def filme(T,n,t,ss=0.,d=2.,vel=1.,z0=1.05,z1=1.14,cx=.5,cy=.5,**k):return lento(T,n,t,ss,vel,z0=z0,z1=z1,d=d,cx=cx,cy=cy,**k)
def fumo(c,x,y,t,n=12,sem=1,R=90,cor=(236,232,244),a=.55,sobe=260,abre=150,larg_=60):
    """fumaça macia que sobe e abre"""
    rg=np.random.default_rng(sem)
    for i in range(n):
        f=(t*.42*rg.uniform(.8,1.25)+i/n)%1
        if t*.55<i/n*0:continue
        px=x+rg.uniform(-1,1)*larg_+(rg.uniform(-1,1)*abre)*f+14*math.sin(t*2+i);py=y-sobe*f;rr=R*(.35+f)*rg.uniform(.7,1.2);al=a*math.sin(math.pi*min(1,f*1.05))*min(1,t*2)
        c.drawCircle(px,py,rr,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(px,py),rr,[skia.Color(*cor,int(255*max(0,al))),skia.Color(*cor,0)])))
# ---------------------------------------------------------------- portas
PORTAS=[((230,84,40),'6'),((70,150,210),'5'),((226,166,40),'4'),((120,190,90),'3'),((40,176,176),'2'),((126,74,190),'1')]
def folha_porta(c,w,h,cor,num,aceso=0.):
    """folha da porta de metal, com rebites, faixa e número"""
    e=tuple(int(v*.52) for v in cor);cl=tuple(min(255,int(v*1.18+14)) for v in cor);q=skia.Rect.MakeLTRB(0,-h,w,0);c.drawRect(q,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(w,0)],[skia.Color(*cl),skia.Color(*cor),skia.Color(*e)],[0,.5,1])))
    for a,b in((.06,.30),(.74,.95)):
        z=skia.Rect.MakeLTRB(w*.11,-h*b,w*.89,-h*a);c.drawRoundRect(z,10,10,tin(e));c.drawRoundRect(z.makeOffset(0,5).makeInset(6,6),8,8,tin(cor))
    for y in(.03,.33,.71,.975):
        for x in(.06,.94):c.drawCircle(w*x,-h*y,w*.026,tin(ESC));c.drawCircle(w*x-1.5,-h*y-1.5,w*.017,tin(cl))
    c.drawRoundRect(skia.Rect.MakeLTRB(w*.20,-h*.68,w*.80,-h*.37),14,14,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(w*.23,-h*.665,w*.77,-h*.385),10,10,tin((255,246,224)));letreiro(c,num,w*.5,-h*.425,h*.30,cor=(60,40,80) if aceso<.5 else VERM,cor2=(24,14,40) if aceso<.5 else (150,10,30),rot=0,fundo=None,borda=(255,246,224))
    c.drawRect(q,tin(ESC,1,8))
def porta(c,x,y,w,h,i,ab=0.,luz=0.,dentro=None,g=0.,aceso=0.):
    """porta com batente; (x,y) = meio da base; ab 0..1 abre para fora girando na dobradiça da esquerda; dentro(c,rect) pinta o que há atrás"""
    cor,num=PORTAS[i];c.save();c.translate(x,y);b=w*.10;luminaria(c,0,-h-b-46,cor,.35+.65*lim(luz));c.drawRect(skia.Rect.MakeLTRB(-w/2-b,-h-b,w/2+b,0),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-w/2-b+8,-h-b+8,w/2+b-8,0),tin((74,62,96)));vao=skia.Rect.MakeLTRB(-w/2,-h,w/2,0);c.drawRect(vao,tin((6,3,14)))
    if ab>0 and dentro:c.save();c.clipRect(vao,True);dentro(c,vao);c.restore()
    if luz>0:
        p=tin(cor,.55*luz,w*.10);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,w*.09));c.drawRect(vao,p);pl=skia.Path();pl.addPoly([P2(-w/2,0),P2(w/2,0),P2(w*.85,h*.22),P2(-w*.85,h*.22)],True);p=tin(cor,.35*luz);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,w*.08));c.drawPath(pl,p)
    an=ab*1.95;co=math.cos(an);inc=math.sin(an)*.16*h
    MP=skia.Matrix();L=w*co;ok=MP.setPolyToPoly([P2(0,-h),P2(w,-h),P2(w,0),P2(0,0)],[P2(-w/2,-h),P2(-w/2+L,-h-inc*.6),P2(-w/2+L,inc),P2(-w/2,0)])
    c.save();c.concat(MP)
    if co>0:folha_porta(c,w,h,cor,num,aceso)
    else:c.drawRect(skia.Rect.MakeLTRB(0,-h,w,0),tin(tuple(int(v*.45) for v in cor)));c.drawRect(skia.Rect.MakeLTRB(0,-h,w,0),tin(ESC,1,8))
    if co>0:c.drawRoundRect(skia.Rect.MakeLTRB(w*.82,-h*.56,w*.90,-h*.40),8,8,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(w*.835,-h*.55,w*.885,-h*.41),6,6,tin((255,214,90)))
    c.restore();c.restore()
def luminaria(c,x,y,cor,k):
    """arandela com grade em cima da porta"""
    q=tin(cor,.45*k);q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,34));c.drawCircle(x,y+10,58,q);c.drawRoundRect(skia.Rect.MakeLTRB(x-36,y-30,x+36,y-10),6,6,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(x-30,y-26,x+30,y-14),4,4,tin((120,112,150)));d=skia.Path();d.addArc(skia.Rect.MakeLTRB(x-28,y-42,x+28,y+24),0,180);d.close();c.drawPath(d,tin(ESC,1,12));c.drawPath(d,tin(tuple(int(mix(v*.4,min(255,v*1.1+30),k)) for v in cor)));c.drawPath(d,tin(BRA,.35*k,4))
    for u in(-12,0,12):c.drawLine(x+u,y-10,x+u*.9,y+20,tin(ESC,.9,4))
def corredor(c,g,brilho=1.):
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(30,18,58),skia.Color(70,44,118),skia.Color(24,14,46)],[0,.72,1])));rg=np.random.default_rng(4)
    for y in range(-20,640,74):# tijolos de luz baixa
        for x in range(-160+(y//74%2)*82,W+900,164):
            if rg.random()<.42:c.drawRoundRect(skia.Rect.MakeXYWH(x+5,y+5,154,64),5,5,tin((255,255,255) if rg.random()<.5 else ESC,.035+.045*rg.random()));c.drawRoundRect(skia.Rect.MakeXYWH(x+5,y+5,154,64),5,5,tin(ESC,.22,4))
    for y,w,co in((66,42,(86,74,128)),(122,26,(150,70,60))):# canos no teto
        c.drawLine(-20,y,W+900,y,tin(ESC,1,w+14));c.drawLine(-20,y,W+900,y,tin(co,1,w));c.drawLine(-20,y-w*.22,W+900,y-w*.22,tin(BRA,.22,w*.16))
        for x in range(120,W+900,480):c.drawRoundRect(skia.Rect.MakeLTRB(x-16,y-w/2-10,x+16,y+w/2+10),6,6,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(x-10,y-w/2-4,x+10,y+w/2+4),4,4,tin(tuple(min(255,v+34) for v in co)))
    c.drawRect(skia.Rect.MakeLTRB(-20,838,W+900,H+20),skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,838),P2(0,H)],[skia.Color(66,44,104),skia.Color(12,7,28)])))
    for i in range(-10,20):c.drawLine(W/2+(i*150-W/2)*.95+60,838,W/2+(i*150-W/2)*2.4+60,H+20,tin(ESC,.45,5))
    for y in(872,930,1020):c.drawLine(-20,y,W+900,y,tin(ESC,.4,4))
    c.drawRect(skia.Rect.MakeLTRB(-20,790,W+900,838),tin(ESC));c.save();c.clipRect(skia.Rect.MakeLTRB(-20,797,W+900,831));c.drawPaint(tin((240,184,40)))
    for x in range(-60,W+900,74):z=skia.Path();z.addPoly([P2(x,831),P2(x+34,797),P2(x+70,797),P2(x+36,831)],True);c.drawPath(z,tin((34,22,48)))
    c.restore()
def foto_em(n,cx=.5,cy=.5,z=1.):
    def f(c,q):
        k=n
        if k not in _SI:im=np.asarray(img(n));_SI[k]=skia.Image.fromarray(np.dstack([im,np.full(im.shape[:2],255,np.uint8)]))
        s=_SI[k];e=max(q.width()/s.width(),q.height()/s.height())*z;c.save();c.translate(q.centerX()-cx*s.width()*e,q.centerY()-cy*s.height()*e);c.scale(e,e);c.drawImage(s,0,0,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear));c.restore()
    return f
_SI={}
# ---------------------------------------------------------------- corrente e cadeado
def elo(c,x,y,rot,e,fino=False):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e)
    if fino:c.drawRoundRect(skia.Rect.MakeLTRB(-30,-8,30,8),8,8,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-25,-4,25,3),4,4,tin((206,212,228)))
    else:
        q=skia.Rect.MakeLTRB(-32,-17,32,17);c.drawRoundRect(q,17,17,tin(ESC,1,19));c.drawRoundRect(q,17,17,tin((150,158,182),1,10));c.drawRoundRect(q.makeOffset(-1,-2),17,17,tin((232,236,248),.9,3.5))
    c.restore()
def corrente_(c,a,b,k,e=1.25,treme_=0.):
    """corrente esticada de a até b; k 0..1 = quanto já passou"""
    L=math.hypot(b[0]-a[0],b[1]-a[1]);an=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]));n=int(L/(42*e))
    for i in range(n+1):
        u=i/n
        if u<=k:elo(c,mix(a[0],b[0],u),mix(a[1],b[1],u)+treme_*math.sin(u*9+treme_)*math.sin(math.pi*u),an,e,fino=i%2==1)
def cadeado(c,x,y,e,fecha=1.,rot=0.,cor=(255,198,40)):
    """fecha 0 = aberto (alça levantada), 1 = trancado"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);up=-64*(1-fecha);al=skia.Path();al.moveTo(-62,-60);al.lineTo(-62,-120+up);al.cubicTo(-62,-214+up,62,-214+up,62,-120+up);al.lineTo(62,-60+up*.9)
    s=tin(ESC,.5);s.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,14));c.drawRoundRect(skia.Rect.MakeLTRB(-112,-62,128,126),30,30,s);c.drawPath(al,tin(ESC,1,54));c.drawPath(al,tin((176,184,206),1,32));c.drawPath(al,tin((240,244,252),.8,8));q=skia.Rect.MakeLTRB(-115,-78,115,112);c.drawRoundRect(q.makeOutset(11,11),36,36,tin(ESC));c.drawRoundRect(q,26,26,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,-78),P2(0,112)],[skia.Color(*cor),skia.Color(int(cor[0]*.82),int(cor[1]*.62),10)])));c.drawRoundRect(skia.Rect.MakeLTRB(-98,-62,98,-40),10,10,tin(BRA,.45));c.drawCircle(0,4,24,tin(ESC));p=skia.Path();p.addPoly([P2(-11,10),P2(11,10),P2(19,66),P2(-19,66)],True);c.drawPath(p,tin(ESC));c.restore()
def tranca(c,t,g,x=W/2,y=560,e=1.5):
    """as duas correntes cruzam a tela e o cadeado bate (em t=.42)"""
    k=sai(r(t,0,.22));k2=sai(r(t,.10,.32));tr=26*math.exp(-max(0,t-.42)*6)*math.sin(t*60)*(t>.42);corrente_(c,(-60,130),(W+60,H-110),k,1.6,tr);corrente_(c,(W+60,120),(-60,H-120),k2,1.6,-tr)
    u=t-.26
    if u>0:q=mix(2.6,1,entra(r(u,0,.16)));cadeado(c,x,y+10*math.sin(t*50)*math.exp(-max(0,u-.16)*7),e*q,fecha=sai(r(u,.16,.26)),rot=-6*math.exp(-max(0,u-.16)*4)*math.cos(u*22))
# ---------------------------------------------------------------- bandeira
def bandeira(c,x,y,e,g,rot=0.,mole=1.):
    """bandeirinha da França num pau; (x,y) = ponta de baixo do pau"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);c.drawLine(0,0,0,-330,tin(ESC,1,24));c.drawLine(0,-4,0,-326,tin((190,140,84),1,12));c.drawCircle(0,-336,15,tin(ESC));c.drawCircle(0,-336,9,tin((255,214,90)));N=24;f=lambda u:22*mole*math.sin(u*5.2-g*9)*u**.7
    def faixa(a,b,co):
        q=skia.Path();us=[mix(a,b,i/8) for i in range(9)];q.moveTo(8+a*250,-316+f(a));[q.lineTo(8+u*250,-316+f(u)) for u in us];[q.lineTo(8+u*250,-150+f(u)) for u in us[::-1]];q.close();return q,co
    F=[faixa(0,1/3,(26,70,180)),faixa(1/3,2/3,(255,255,255)),faixa(2/3,1,(226,40,54))];o=F[0][0]
    for q,_ in F[1:]:o=skia.Op(o,q,skia.PathOp.kUnion_PathOp)
    c.drawPath(o,tin(ESC,1,22))
    for q,co in F:c.drawPath(q,tin(co));c.drawPath(q,tin(co,1,2))
    for i in range(3):u=.2+i*.3;c.drawLine(8+u*250,-300+f(u),8+u*250+6,-168+f(u),tin(ESC,.14,12))
    c.restore()
# ---------------------------------------------------------------- cocô com semente
def _coco():
    q=skia.Path();q.moveTo(-214,0)
    q.cubicTo(-262,-14,-252,-96,-190,-104);q.cubicTo(-214,-164,-168,-206,-116,-204);q.cubicTo(-130,-262,-66,-300,-14,-300);q.cubicTo(8,-316,18,-344,6,-368);q.cubicTo(62,-352,98,-300,82,-262);q.cubicTo(142,-250,166,-196,142,-160);q.cubicTo(206,-150,232,-104,206,-78);q.cubicTo(256,-60,256,-10,214,0);q.close();return q
COCO=_coco()
def coco(c,x,y,e,g=0.,rx=0.,pisca_s=0.):
    """rx 0..1 liga o modo raio-X: contorno amarelo e as sementes de tomate brilhando dentro"""
    c.save();c.translate(x,y);c.scale(e,e);s=tin(ESC,.55);s.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,14));c.drawOval(skia.Rect.MakeLTRB(-250,-22,262,34),s);c.drawPath(COCO,tin(ESC,1,24));c.drawPath(COCO,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(-160,-340),P2(180,0)],[skia.Color(176,116,62),skia.Color(122,74,36),skia.Color(76,42,20)],[0,.5,1])))
    c.save();c.clipPath(COCO,True)
    for a,b,m in(((-196,-100),(212,-74),(20,-34)),((-120,-202),(146,-158),(20,-126)),((-18,-298),(86,-258),(36,-236))):q=skia.Path();q.moveTo(*a);q.quadTo(*m,*b);c.drawPath(q,tin((44,22,10),.75,15));q.offset(0,-13);c.drawPath(q,tin((222,164,104),.35,9))
    for a,w,h_ in(((-150,-66),70,20),((-74,-168),58,17),((-2,-262),34,13)):c.drawOval(skia.Rect.MakeXYWH(a[0]-w/2,a[1]-h_/2,w,h_),tin((255,226,180),.38))
    if rx>0:
        c.drawPath(COCO,tin((10,22,58),.86*rx));rg=np.random.default_rng(3)
        for i,(sx,sy) in enumerate(((-140,-54),(-60,-40),(30,-56),(120,-40),(-90,-140),(-10,-128),(70,-140),(-16,-214),(36,-226),(24,-300))):
            z=sai(r(rx*1.7-i*.07,0,.5));b=.75+.25*math.sin(g*6+i);c.save();c.translate(sx,sy);c.rotate(rg.uniform(-60,60));p=tin((255,120,60),.65*z*b);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,12));c.drawOval(skia.Rect.MakeLTRB(-26,-19,26,19),p);d=skia.Path();d.moveTo(-19*z,0);d.cubicTo(-8*z,-16*z,14*z,-14*z,17*z,0);d.cubicTo(14*z,14*z,-8*z,16*z,-19*z,0);d.close();c.drawPath(d,tin(ESC,1,6));c.drawPath(d,tin((255,226,150)));c.drawCircle(4*z,0,4*z,tin((226,110,50)));c.restore()
    c.restore();rx>0 and c.drawPath(COCO,tin(AMAR,rx,14));c.restore()
def mosca(c,x,y,e,g,s=0):
    c.save();c.translate(x+60*math.sin(g*3.1+s)+18*math.sin(g*11+s),y+34*math.cos(g*4.3+s*2));c.scale(e,e);b=abs(math.sin(g*60+s));c.drawOval(skia.Rect.MakeLTRB(-20,-20-10*b,-1,2),tin(BRA,.8));c.drawOval(skia.Rect.MakeLTRB(1,-20-10*b,20,2),tin(BRA,.8));c.drawOval(skia.Rect.MakeLTRB(-15,-12,15,17),tin(ESC));c.drawCircle(-6,-5,5,tin((226,60,50)));c.drawCircle(6,-5,5,tin((226,60,50)));c.restore()
# ---------------------------------------------------------------- ilha que encolhe (contorno de desenho, proporção de área certa)
_rg=np.random.default_rng(12);_AN=np.linspace(0,2*math.pi,72,endpoint=False);_RA=1+.17*np.cos(_AN-1.65)+.07*np.sin(3*_AN+.8)+.05*np.cos(5*_AN)+_rg.normal(0,.018,72);_RD=1+.10*np.cos(_AN-1.5)+.05*np.sin(4*_AN)+_rg.normal(0,.02,72)
def _area(R_):return .5*np.sum(R_*np.roll(R_,-1)*math.sin(2*math.pi/72))
def contorno(area,R0,x,y,ach=.92):
    """a ilha com a fração `area` da ilha de 1967 (1 = inteira)"""
    k=math.sqrt(area);w=lim((1-area)/.6);R_=_RA*(1-w)+_RD*w;R_=R_/math.sqrt(_area(R_)/_area(_RA))*k*R0;q=skia.Path();P_=[(x+math.cos(a)*q_,y+math.sin(a)*q_*ach) for a,q_ in zip(_AN,R_)];q.moveTo((P_[-1][0]+P_[0][0])/2,(P_[-1][1]+P_[0][1])/2)
    for i in range(72):a,b=P_[i],P_[(i+1)%72];q.quadTo(*a,(a[0]+b[0])/2,(a[1]+b[1])/2)
    q.close();return q

def treme5(T,dy,dx):
    """tremor de câmera sem dar a volta na imagem: amplia o bastante para a borda nunca aparecer"""
    import cv2
    e=1+2*max(abs(dy),abs(dx))/540;M=np.float32([[e,0,W/2*(1-e)+dx],[0,e,H/2*(1-e)+dy]]);T.a[...,:3]=cv2.warpAffine(T.a[...,:3].copy(),M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
_img4v=img4
def img4(T,n,t,cx=.5,cy=.5,z0=1.05,z1=1.14,d=2.5,cx1=None,cy1=None,rot=0,**kw):
    """igual ao img4, mas a janela da câmera nunca sai do desenho (nem com a rotação): sem borda espelhada"""
    k=suave(r(t,-.3*d,d*1.05));z=mix(z0,z1,k);x=mix(cx,cx1 if cx1 is not None else cx,k);y=mix(cy,cy1 if cy1 is not None else cy,k);a=abs(math.radians(rot))
    hx=.5/z*(1+a*9/16)+.006;hy=.5/z*(1+a*16/9)+.006;x=min(max(x,hx),1-hx) if hx<.5 else .5;y=min(max(y,hy),1-hy) if hy<.5 else .5
    return _img4v(T,n,t,x,y,z,z,d,rot=rot,**kw)
# ---------------------------------------------------------------- episódio completo: créditos, foto real, palavras, cartões
KM='The Secret Underworld, Union Pictures / Channel 4, 1997'
for n in 'tunel nbosque nobra nacima nluva ncorredor nrena nrochafria nentrada nmaquina nperfura'.split():CR[n]='Into Eternity, Michael Madsen, 2010'
for n,a in dict(finlago='danielp87',finmata='danielp87',piramides='Demisstuff',gatocara='Engin_Akyurt',gatoolho='Kmeel_com',redemar='HieuNghiaMini',redemar2='HieuNghiaMini',barcos='trilemedia',araras='Meditation_hypnosis',arara='robert_arangol',mamoeiro='u_cmdry2ea4b',pasto='JOHN_EGO',recife='TonyDias7',tartaruga='JancickaL',yakushima='Kanenori',tempestade='Kanenori',usina='adege').items():CR[n]=a+', Pixabay'
for f_ in os.listdir('/dev/shm/ep5/v'):
    n=f_[:-4]
    if n[0]=='m' and n not in('mar','mata','mataverde','mamoeiro'):CR[n]=KM
FC=dict(okib='MLIT, governo do Japão',oki='MLIT, governo do Japão',okimar='Indiana jo, Wikimedia, CC BY-SA 4.0',okipint='Pintura do período Edo, Wikimedia',okisat='Copernicus Sentinel-2',rocas='Copernicus Sentinel-2',rocasb='Copernicus Sentinel-2',olki='Copernicus Sentinel-2',movsat='Copernicus Sentinel-2',tans2='Copernicus Sentinel-2',
 atoba1='rvasconcellos, iNaturalist, CC BY',atoba2='jpdandretta, iNaturalist, CC BY',atoba3='emilianoesq, iNaturalist, CC BY',atoba4='emilianoesq, iNaturalist, CC BY',limao1='jpdandretta, iNaturalist, CC BY',limao2='johnwilliambailly, iNaturalist, CC BY',limao3='johnwilliambailly, iNaturalist, CC BY',limao4='michael_bommerer, iNaturalist, CC BY',limao5='davidroy, iNaturalist, CC0')
for a_ in(1986,1994,2004,2011,2022,2025):FC[f'tan{a_}']='Landsat, USGS/NASA'
for n in('brinco','brinco2','espelho','magatama','pulseira','tigela'):FC[n]='The Metropolitan Museum of Art'
for n in('isa119_0','isa26_0','isa26_1','isa67_0','isa32_0'):FC[n]='Altair Algayer / Funai, relatório ISA'
def fot(T,n,t,cx=.5,cy=.5,z0=1.04,z1=1.14,d=2.5,cx1=None,cy1=None,**k):
    """foto real com crédito e com a janela presa dentro da foto"""
    h,w=img(n).shape[:2];q=suave(r(t,-.35*d,d*1.05));z=mix(z0,z1,q);x=mix(cx,cx1 if cx1 is not None else cx,q);y=mix(cy,cy1 if cy1 is not None else cy,q);s=(min(w/W,h/H) if h/w<=H/W*1.02 else w/W)/z;hx,hy=W/2*s/w+.004,H/2*s/h+.004
    x=min(max(x,hx),1-hx) if hx<.5 else .5;y=min(max(y,hy),1-hy) if hy<.5 else .5;m=foto(T,n,t,x,y,z,z,d,cred=False,dz=0,**k);credito(T.c,FC[n],t);return m
def sat_px(n,lon,lat):
    """lon,lat -> ponto 0..1 da imagem de satélite de Tanaru"""
    if n=='tans2':h,w=img(n).shape[:2];return .5+(lon+61.381)*111.32*math.cos(math.radians(12.65))/27.,.5-(lat+12.633)*110.6/(27.*h/w)
    return .5+(lon+61.365)*111.32*math.cos(math.radians(12.65))/42.,.5-(lat+12.654)*110.6/(42.*788/1400)
def escuro(T,k):T.a[...,:3]=(T.a[...,:3]*(1-lim(k))).astype(np.uint8)
def fecha_preto(T,t,a,b):t>a and escuro(T,suave(r(t,a,b)))
def abre_preto(T,t,d=.35):t<d and escuro(T,1-suave(r(t,0,d)))
def tabua(c,x,y,w,h,num,txt,t,rot=0,tam=110,cor=(196,140,82)):
    """placa de madeira pendurada, com número e texto"""
    if t<=0:return
    k=volta(r(t,0,.30),1.5);b=rot+9*math.exp(-t*3)*math.cos(t*9);c.save();c.translate(x,mix(-h-120,y,k));c.rotate(b)
    for s in(-1,1):c.drawLine(s*w*.36,-h/2-900,s*w*.36,-h/2+22,tin(ESC,1,20));c.drawLine(s*w*.36,-h/2-900,s*w*.36,-h/2+22,tin((206,176,120),1,9))
    q=skia.Rect.MakeLTRB(-w/2,-h/2,w/2,h/2);s_=tin(ESC,.5);s_.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,16));c.drawRoundRect(q.makeOffset(12,20),22,22,s_);c.drawRoundRect(q.makeOutset(10,10),24,24,tin(ESC));c.drawRoundRect(q,16,16,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,-h/2),P2(0,h/2)],[skia.Color(*[min(255,int(v*1.14)) for v in cor]),skia.Color(*[int(v*.74) for v in cor])])));c.save();c.clipRRect(skia.RRect.MakeRectXY(q,16,16),True);rg=np.random.default_rng(int(w)+len(txt))
    for i in range(9):
        yy=-h/2+h*(i+.5)/9;p=skia.Path();p.moveTo(-w/2,yy);p.cubicTo(-w*.2,yy+rg.uniform(-14,14),w*.2,yy+rg.uniform(-14,14),w/2,yy+rg.uniform(-8,8));c.drawPath(p,tin((94,56,26),.38,rg.uniform(2,6)))
    for i in range(2):a,b_=rg.uniform(-w*.4,w*.4),rg.uniform(-h*.3,h*.3);c.drawOval(skia.Rect.MakeXYWH(a,b_,46,20),tin((94,56,26),.35,5));c.drawOval(skia.Rect.MakeXYWH(a+12,b_+5,22,10),tin((94,56,26),.45))
    c.restore()
    for s in(-1,1):c.drawCircle(s*w*.36,-h/2+24,13,tin(ESC));c.drawCircle(s*w*.36-2,-h/2+22,8,tin((170,170,184)))
    if num:letreiro(c,num,-w/2+95,tam*.95,tam*2.0,AMAR,rot=0,fundo=None);letreiro(c,txt,70,tam*.36,tam,BRA,rot=0,fundo=None)
    else:letreiro(c,txt,0,tam*.36,tam,BRA,rot=0,fundo=None)
    c.restore()
def cartao(c,n,x,y,w,h,rot=0,cx=.5,cy=.5,z=1.,cor=(252,248,236)):
    """foto em cartão com moldura clara"""
    c.save();c.translate(x,y);c.rotate(rot);q=skia.Rect.MakeLTRB(-w/2,-h/2,w/2,h/2);s=tin(ESC,.5);s.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,18));c.drawRoundRect(q.makeOutset(20,20).makeOffset(10,20),16,16,s);c.drawRoundRect(q.makeOutset(28,28),20,20,tin(ESC));c.drawRoundRect(q.makeOutset(20,20),14,14,tin(cor));c.save();c.clipRect(q,True);foto_em(n,cx,cy,z)(c,q);c.restore();c.drawRect(q,tin(ESC,1,7));c.restore()
