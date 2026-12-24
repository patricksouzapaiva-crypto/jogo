"""Personagem oficial do Parece Mentira com esqueleto próprio (skia).
Origem no chão, entre os pés; y negativo sobe; altura ~620 unidades sem a lâmpada.
Uso: P=Pose(...); desenha(canvas,P,x,y,escala). Movimento com mola: ver `Ator`."""
import math,skia
from dataclasses import dataclass,field,replace,fields
import numpy as np
CONT=9.0
def cor(r,g,b,a=1.):return skia.Color4f(r/255,g/255,b/255,a)
PRETO=cor(14,12,18);BRANCO=cor(255,255,255)
def tinta(c,larg=0,**k):
    p=skia.Paint(AntiAlias=True,Color4f=c,**k)
    if larg:p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(larg);p.setStrokeCap(skia.Paint.kRound_Cap);p.setStrokeJoin(skia.Paint.kRound_Join)
    return p
def une(*ps):
    r=ps[0]
    for p in ps[1:]:r=skia.Op(r,p,skia.PathOp.kUnion_PathOp)
    return r
def grosso(path,larg):
    d=skia.Path();tinta(PRETO,larg).getFillPath(path,d);return skia.Simplify(d)
def seg(*pts):
    p=skia.Path();p.moveTo(*pts[0])
    if len(pts)==2:p.lineTo(*pts[1])
    elif len(pts)==3:p.quadTo(*pts[1],*pts[2])
    else:p.cubicTo(*pts[1],*pts[2],*pts[3])
    return p
def oval(cx,cy,rx,ry,rot=0):
    p=skia.Path();p.addOval(skia.Rect.MakeLTRB(-rx,-ry,rx,ry));m=skia.Matrix();m.setRotate(rot);m.postTranslate(cx,cy);p.transform(m);return p
def capsula(a,b,la,lb=None):
    """dedo: de a até b, afinando de la para lb (raios)"""
    lb=lb or la;ang=math.atan2(b[1]-a[1],b[0]-a[0]);n=(-math.sin(ang),math.cos(ang));p=skia.Path()
    p.addPoly([skia.Point(a[0]+n[0]*la,a[1]+n[1]*la),skia.Point(b[0]+n[0]*lb,b[1]+n[1]*lb),skia.Point(b[0]-n[0]*lb,b[1]-n[1]*lb),skia.Point(a[0]-n[0]*la,a[1]-n[1]*la)],True)
    return une(oval(*a,la,la),p,oval(*b,lb,lb))
def volume(c,path,claro=(255,255,255),sombra=(150,146,170),dx=-16,dy=-18,blur=16,forca=.62,contorno=True):
    """preenche com sombra suave no canto de baixo à direita, como na arte oficial, e contorna"""
    c.save();c.clipPath(path,True);c.drawPaint(tinta(cor(*claro)))
    f=skia.Path(path);f.offset(dx,dy);f.toggleInverseFillType()
    p=tinta(cor(*sombra,forca));p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur));c.drawPath(f,p);c.restore()
    if contorno:c.drawPath(path,tinta(PRETO,CONT))
# ---------------------------------------------------------------- mãos (4 dedos). origem no pulso, dedos para cima (-y)
def mao(tipo):
    """devolve (contorno, linhas internas)"""
    if tipo=='aponta':
        ind=capsula((6,-46),(10,-104),17,14);palma=oval(0,-34,34,32);d=[oval(-17,-48,15,17),oval(-30,-32,13,15)];pol=capsula((22,-30),(2,-40),14,12)
        return une(palma,ind,*d,pol),[seg((-6,-58),(-2,-48),(-10,-34)),seg((-24,-44),(-20,-36),(-24,-24)),seg((-10,-46),(10,-56),(30,-38))]
    if tipo=='aberta':
        ds=[capsula((-20,-40),(-42,-86),15,13),capsula((-4,-46),(-8,-104),15.5,13.5),capsula((14,-42),(28,-92),15,13)];pol=capsula((18,-22),(56,-44),14,12)
        return une(oval(0,-30,34,32),*ds,pol),[seg((-13,-58),(-15,-66),(-17,-72)),seg((8,-58),(10,-66),(12,-72))]
    if tipo=='punho':
        return une(oval(0,-32,37,33),oval(-20,-52,15,14),oval(0,-58,15,14),oval(20,-52,15,14)),[seg((-11,-60),(-9,-50),(-11,-40)),seg((10,-61),(9,-50),(10,-40)),seg((-26,-24),(-4,-14),(16,-26))]
    if tipo=='segura':
        ds=[capsula((-26,-22),(16,-26),12),capsula((-28,-42),(18,-46),12.5),capsula((-24,-61),(15,-64),12)]
        return une(oval(-6,-38,32,34),*ds,capsula((-18,-66),(-6,-82),12,11)),[seg((-14,-32),(4,-34),(18,-36)),seg((-14,-52),(4,-54),(18,-55))]
    if tipo=='joia':
        return une(oval(0,-32,36,32),capsula((-6,-50),(-10,-96),15,13.5),oval(26,-46,14,11),oval(29,-29,14,11),oval(25,-13,13,10)),[seg((18,-38),(26,-37),(36,-38)),seg((18,-21),(26,-20),(36,-21)),seg((8,-52),(6,-44),(-2,-40))]
    if tipo=='voce':   # dedo apontado para quem assiste
        return une(oval(0,-32,38,33),oval(-27,-50,14,13),oval(27,-48,14,13),oval(24,-20,14,13),oval(-3,-44,25,26)),[oval(-3,-42,24,25),seg((-12,-52),(-3,-60),(8,-54)),seg((-30,-30),(-26,-14),(-6,-6))]
    raise KeyError(tipo)
MAOS={k:mao(k) for k in('aponta','aberta','punho','segura','joia','voce')}
@dataclass
class Pose:
    x:float=0;y:float=0;rot:float=0;escx:float=1;escy:float=1      # corpo inteiro
    agacha:float=0       # 0 em pé, 1 bem agachado
    senta:float=0        # 1 = sentado: (X,Y) passa a ser o ponto do assento; quadril apoiado, joelhos na beirada, pernas penduradas
    bal:float=0          # balanço das pernas sentado (graus)
    tomba:float=0        # tronco para o lado (graus)
    peito:float=0        # peito cheio de ar 0..1
    cx:float=0;cy:float=0;crot:float=6   # cabeça
    cesc:float=1;casq:float=0    # cabeça: tamanho e achatada(+)/esticada(-)
    vira:float=-.25      # rosto virado -1..1
    ox:float=0;oy:float=0        # pupila -1..1
    abe:float=1;abd:float=1      # olho aberto 0..1.4
    pisca:float=0        # 1: olho da direita da tela em piscadela (arco); 2: os dois fechados
    se:float=0;sd:float=0;sae:float=0;sad:float=0   # sobrancelha: altura e ângulo
    bigrot:float=0;bigx:float=0;bigy:float=0;bigesc:float=1;enrola:float=0
    boch:float=0         # bochecha cheia 0..1
    boca:float=0         # boca aberta 0..1
    tom:float=0          # 0 branco, 1 roxo de segurar o ar
    verm:float=0
    luz:float=0;lampy:float=0;lampx:float=0;lamprot:float=6
    # mãos (posição relativa ao ombro), giro, tipo; "vira cotovelo"
    mex:float=-95;mey:float=95;mer:float=195;cote:float=.35;te:str='punho'
    mdx:float=95;mdy:float=95;mdr:float=165;cotd:float=-.35;td:str='punho'
    pex:float=-66;pey:float=0;pdx:float=70;pdy:float=0;per:float=0;pdr:float=0
    adesivo:float=1      # contorno branco por fora
    mfrente:int=2        # quantas mãos na frente da cabeça (0,1,2)
    cegoe:float=0;mez:float=1;mdz:float=1   # tamanho das mãos (perto da câmera)
def _mix(a,b,t):return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def desenha(c,P,X,Y,S=1.,espelha=False,sombra=True,entre=None):
    """entre: função(canvas) chamada depois do corpo e antes da cabeça (objetos no colo etc.)"""
    base=_mix(_mix((255,255,255),(176,120,214),P.tom),(255,120,110),P.verm);som=_mix((150,146,172),(92,40,140),P.tom)
    sen=P.senta>.5;c.save();c.translate(X,Y);c.scale(-S if espelha else S,S)
    if sen:# sombra de contato no assento e das pernas na frente dele
        for o_,a_,b_ in((oval(0,-4,150,20),.55,10),(une(grosso(seg((-52,20),(-50,120)),74),grosso(seg((76,20),(78,120)),74)),.34,12)):p=tinta(cor(0,0,0,a_));p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,b_));c.drawPath(o_,p)
    elif sombra:
        p=tinta(cor(0,0,0,.38*max(.25,1-max(0,-P.y)/500)));p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,9));c.drawPath(oval(P.x,6,150-min(70,max(0,-P.y)*.2),20),p)
    c.translate(P.x,P.y);c.rotate(P.rot);c.scale(P.escx,P.escy)
    qy=-20 if sen else -165+P.agacha*95;t=math.radians(P.tomba);comp=196-P.agacha*18
    nx,ny=math.sin(t)*comp,qy-math.cos(t)*comp      # pescoço
    pe=[(P.pex,P.pey,P.per,-1),(P.pdx,P.pdy,P.pdr,1)];pernas=[]
    for fx,fy,fr,l in pe if sen else():
        jx,jy=l*62,2;a_=math.radians(P.bal*(1 if l<0 else -.8));ex,ey=jx+l*4+math.sin(a_)*112,jy+math.cos(a_)*112
        pernas.append(une(oval(jx,jy-6,39,35),grosso(seg((jx,jy),((jx+ex)/2+l*3,(jy+ey)/2),(ex,ey)),58),oval(ex+l*10,ey+20,44,25,math.degrees(-a_)*.7+l*5)))
    for fx,fy,fr,l in() if sen else pe:
        q=(l*40,qy-8);jo=(q[0]*.4+fx*.6+l*(14+70*P.agacha),(q[1]+fy)/2-10*P.agacha)
        pernas.append(une(grosso(seg(q,jo,(fx-l*4,fy-30)),58),oval(fx+l*8,fy-24,46,25,fr)))
    # tronco: gota larga embaixo
    lg=1+.22*P.peito;ux,uy=math.cos(t),math.sin(t)
    def T(a,b):# a: lado, b: 0 quadril..1 pescoço
        return (a*ux+nx*b,a*uy*(-1 if False else 1)*0+qy+(ny-qy)*b+a*uy*b*.2)
    tr=skia.Path();tr.moveTo(*T(-70,-.10));tr.cubicTo(*T(-88*lg,.25),*T(-98*lg,.72),*T(-76*lg,.98));tr.cubicTo(*T(-60,1.12),*T(-52,1.30),*T(-40,1.34));tr.lineTo(*T(40,1.34));tr.cubicTo(*T(52,1.30),*T(60,1.12),*T(76*lg,.98));tr.cubicTo(*T(98*lg,.72),*T(88*lg,.25),*T(70,-.10));tr.cubicTo(*T(50,-.2),*T(-50,-.2),*T(-70,-.10));tr.close()
    corpo=une(tr) if sen else une(tr,*pernas);frente=pernas if sen else[]
    ombros=[(nx-66*lg,ny+30),(nx+66*lg,ny+30)];br=[]
    for (sx,sy),hx,hy,hr,ct,tp,hz in((ombros[0],P.mex,P.mey,P.mer,P.cote,P.te,P.mez),(ombros[1],P.mdx,P.mdy,P.mdr,P.cotd,P.td,P.mdz)):
        hx,hy=sx+hx,sy+hy;d=math.hypot(hx-sx,hy-sy)+1e-6;L=188.;alt=math.sqrt(max(0,(L/2)**2-(d/2)**2))
        m=((sx+hx)/2-(hy-sy)/d*alt*(1 if ct>0 else -1)*1.25,(sy+hy)/2+(hx-sx)/d*alt*(1 if ct>0 else -1)*1.25)
        bra=grosso(seg((sx,sy),m,(hx,hy)),46);ct_,li=MAOS[tp];M=skia.Matrix();M.setScale(hz,hz);M.postRotate(hr);M.postTranslate(hx,hy)
        h=skia.Path(ct_);h.transform(M);ll=[]
        for q in li:
            q=skia.Path(q);q.transform(M);ll.append(q)
        br.append((bra,h,ll))
    # cabeça
    kx,ky=P.cesc*(1+.10*P.casq),P.cesc*(1-.13*P.casq);H=skia.Matrix();H.setScale(kx,ky);H.postRotate(P.crot+P.tomba*.5);H.postTranslate(nx+P.cx,ny+8+P.cy)
    b=P.boch;v=P.vira
    cu=skia.Path();cu.moveTo(-194,-262);cu.cubicTo(-214-8*b,-190-10*b,-196-110*b,-6+16*b,0,4*b);cu.cubicTo(196+110*b,-6+16*b,214+8*b,-190-10*b,194,-262);cu.close()
    bordaE=oval(0,-262,194,50);cabeca=une(cu,bordaE)
    fora=skia.Path(cabeca);fora.transform(H);bulbo=skia.Matrix();bulbo.setRotate(P.lamprot);bulbo.postTranslate(8+P.lampx,-288+P.lampy);bulbo.postConcat(H)
    vidro=skia.Path();vidro.moveTo(-34,-34);vidro.cubicTo(-38,-74,-78,-90,-78,-146);vidro.cubicTo(-78,-250,78,-250,78,-146);vidro.cubicTo(78,-90,38,-74,34,-34);vidro.close()
    rosca=skia.Path();rosca.addRoundRect(skia.Rect.MakeLTRB(-36,-36,36,14),10,10);ponta=oval(0,18,17,10);lamp=une(vidro,rosca,ponta);LF=skia.Path(lamp);LF.transform(bulbo)
    if P.adesivo>0:
        tudo=une(corpo,*frente,fora,LF,*[une(a,h) for a,h,_ in br]);c.drawPath(tudo,tinta(cor(255,255,255,P.adesivo),CONT+20))
        c.drawPath(tudo,tinta(PRETO,CONT+6))
    def braco(i):
        a,h,li=br[i];volume(c,a,base,som,dx=-8,dy=-8,blur=9);
    def solta(i):# junta braço ao corpo sem linha no ombro
        a,h,li=br[i]
    # braços atrás (contorno), corpo, depois braço sem costura no ombro
    for a,h,li in br:c.drawPath(a,tinta(PRETO,CONT))
    volume(c,corpo,base,som)
    for (a,h,li),(ox_,oy_) in zip(br,ombros):
        c.drawPath(a,tinta(cor(*base)));c.save();omb=skia.Op(corpo,oval(ox_,oy_,42,42),skia.PathOp.kIntersect_PathOp);c.clipPath(omb,skia.ClipOp.kDifference,True);volume(c,a,base,som,dx=-8,dy=-8,blur=9,contorno=False);c.restore()
        # contorno do braço só fora do ombro
        c.save();c.clipPath(omb,skia.ClipOp.kDifference,True);c.drawPath(a,tinta(PRETO,CONT));c.restore()
    for q in frente:volume(c,q,base,som,dx=-9,dy=-12,blur=12)
    if sen:
        for l in(-1,1):c.drawPath(seg((l*62-20,-14),(l*62,-22),(l*62+20,-13)),tinta(cor(*som,.55),5))
    else:c.drawPath(seg((-26,qy+22),(2,qy+36),(26,qy+20)),tinta(PRETO,6))
    p=tinta(cor(*som,.5));p.setBlendMode(skia.BlendMode.kMultiply);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,10));c.save();c.clipPath(une(corpo,*[b_[0] for b_ in br]),True);c.drawPath(oval(nx,ny+14,96,24),p);c.restore()
    if entre:entre(c)
    def maoz(i):
        a,h,li=br[i];volume(c,h,base,som,dx=-7,dy=-7,blur=7)
        for q in li:c.drawPath(q,tinta(PRETO,5.5))
    for i in range(2):
        if i>=P.mfrente:maoz(i)
    # --- cabeça
    c.save();c.concat(H)
    volume(c,cabeca,base,som,dx=-26,dy=-26,blur=26,forca=.7)
    dentro=oval(0,-266,172,33);c.save();c.clipPath(dentro,True)
    g=skia.GradientShader.MakeRadial(skia.Point(10,-270),190,[skia.Color(*[int(k) for k in _mix((44,34,20),(255,206,40),min(1,.12+P.luz*.75))]),skia.Color(24,16,12)]);c.drawPaint(skia.Paint(Shader=g));c.restore()
    c.drawPath(dentro,tinta(PRETO,7));c.save();c.concat(bulbo.makeInverse() if False else skia.Matrix());c.restore()
    # lâmpada (flutua solta dentro da cavidade)
    B=skia.Matrix();B.setRotate(P.lamprot);B.postTranslate(8+P.lampx,-288+P.lampy);c.save()
    corte=skia.Path();corte.addRect(skia.Rect.MakeLTRB(-600,-1400,600,-262));corte=une(corte,dentro);c.clipPath(corte,True);c.concat(B)
    if P.luz>.3:
        gl=skia.GradientShader.MakeRadial(skia.Point(0,-130),250,[skia.Color(255,214,40,int(190*min(1,P.luz))),skia.Color(255,200,20,0)]);c.drawCircle(0,-130,250,skia.Paint(Shader=gl))
        for k in range(9):
            a=math.radians(-90+(k-4)*27);r0=112+10*P.luz;r1=r0+38*min(1,P.luz)*(1 if k%2 else .7);c.drawPath(seg((math.cos(a)*r0,-140+math.sin(a)*r0),(math.cos(a)*r1,-140+math.sin(a)*r1)),tinta(cor(255,206,20,min(1,P.luz)),11))
    l=min(1,P.luz);volume(c,vidro,_mix((206,198,176),(255,222,40),l),_mix((130,120,110),(240,150,0),l),dx=-14,dy=-10,blur=14,forca=.8)
    fil=skia.Path();fil.moveTo(-14,-40);fil.lineTo(-20,-108);fil.cubicTo(-46,-138,-4,-146,-6,-112);fil.cubicTo(-2,-104,4,-104,6,-112);fil.cubicTo(4,-146,46,-138,20,-108);fil.lineTo(14,-40);c.drawPath(fil,tinta(cor(255,255,255) if l>.3 else cor(110,96,80),6))
    c.drawPath(oval(-40,-178,15,26,28),tinta(cor(255,255,255,.85)))
    c.drawPath(ponta,tinta(PRETO));volume(c,rosca,(96,94,104),(30,28,36),dx=-10,dy=-4,blur=6)
    for yy in(-20,-4):c.drawPath(seg((-34,yy+3),(0,yy+8),(34,yy)),tinta(PRETO,6))
    c.restore()
    # beirada da frente por cima da lâmpada
    fr=skia.Op(skia.Op(cabeca,dentro,skia.PathOp.kDifference_PathOp),(lambda q:(q.addRect(skia.Rect.MakeLTRB(-400,-262,400,60)),q)[1])(skia.Path()),skia.PathOp.kIntersect_PathOp)
    c.save();c.clipPath(fr,True);volume(c,cabeca,base,som,dx=-26,dy=-26,blur=26,forca=.7);
    c.drawPath(seg((-186,-250),(0,-188),(186,-250)),tinta(cor(255,255,255,.75),5));c.restore()
    c.save();c.clipPath((lambda q:(q.addRect(skia.Rect.MakeLTRB(-400,-262,400,60)),q)[1])(skia.Path()));c.drawPath(dentro,tinta(PRETO,7));c.restore()
    # --- rosto
    TM=c.getTotalMatrix();pt=lambda a,b:(lambda q:(q.x(),q.y()))(TM.mapXY(a,b));olhos={}
    fx=v*74;esp=62*(1-.10*abs(v))
    for l_,ab,wk,sh,sa in((-1,P.abe,float(P.pisca>1),P.se,P.sae),(1,P.abd,min(1,P.pisca),P.sd,P.sad)):
        per=1-.16*max(0,l_*v);ex=fx+l_*esp;ey=-154+4*l_
        if wk>.5 or ab<.12:
            c.drawPath(seg((ex-27*per,ey+4),(ex,ey-20 if wk>.5 else ey+12),(ex+27*per,ey+4)),tinta(PRETO,9))
        else:
            rx,ry=26*per*(1+.10*max(0,ab-1)),38*min(1.35,ab);o=oval(ex,ey,rx,ry);c.drawPath(o,tinta(BRANCO));c.save();c.clipPath(o,True)
            px,py=ex+P.ox*11,ey+P.oy*15;olhos[l_]=pt(px,py);olhos['b%d'%l_]=pt(px+5,py-10);c.drawPath(oval(px,py,15*per,23*min(1.1,max(.6,ab))),tinta(PRETO));c.drawPath(oval(px+5,py-10,5.5,7.5),tinta(BRANCO));c.drawPath(oval(px-5,py+9,3,4),tinta(cor(255,255,255,.55)));c.restore();c.drawPath(o,tinta(PRETO,6.5))
        # sobrancelha afinada nas pontas
        c.save();c.translate(ex+l_*2,ey-52+sh);c.rotate(sa*(1 if l_>0 else -1)+l_*6);s=skia.Path();s.moveTo(-30,8);s.cubicTo(-14,-15,14,-15,30,8);s.cubicTo(14,-3,-12,-4,-30,8);s.close();c.drawPath(s,tinta(PRETO));c.drawPath(s,tinta(PRETO,4));c.restore()
    if P.boch>.05:
        for l_ in(-1,1):
            p=tinta(cor(255,110,120,.35*P.boch));p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,12));c.drawPath(oval(fx*.7+l_*140,-78,40,32),p);c.drawPath(seg((l_*196,-150),(l_*176,-128),(l_*170,-104)),tinta(cor(*som,.8*P.boch),6))
    my=-80+P.bigy
    if P.boca>.04:
        o=oval(fx,my+34,24+12*P.boca,6+26*P.boca);c.drawPath(o,tinta(cor(70,10,30)));c.save();c.clipPath(o,True);c.drawPath(oval(fx,my+46+18*P.boca,24,16),tinta(cor(236,90,100)));c.restore();c.drawPath(o,tinta(PRETO,6))
    c.save();c.translate(fx+P.bigx,my);c.rotate(P.bigrot);c.scale(P.bigesc,P.bigesc)
    for l_ in(-1,1):
        c.save();c.scale(l_*(1-.14*max(0,l_*v)),1);e=P.enrola;m=skia.Path();m.moveTo(-3,-8);m.cubicTo(20,-34,56,-30,72,-4);m.cubicTo(82,8,94,6,96,-16-12*e);m.cubicTo(98,-24-14*e,90,-28-12*e,86,-22-10*e);m.cubicTo(94,-34-16*e,112,-24-12*e,108,-2-6*e);m.cubicTo(104,30,66,40,40,30);m.cubicTo(20,24,6,14,-3,14);m.close()
        c.drawPath(m,tinta(PRETO));c.drawPath(m,tinta(PRETO,5));
        for a,b_,d in(((14,-12),(44,-18),(68,6)),((12,2),(40,2),(66,20))):c.drawPath(seg(a,b_,d),tinta(cor(86,82,100,.9),3))
        c.restore()
    c.restore();olhos['boca']=pt(fx,my+34);olhos['lamp']=pt(8+P.lampx,-430+P.lampy);c.restore()
    TM=c.getTotalMatrix()
    for i in range(2):
        if i<P.mfrente:maoz(i)
        q=br[i][1].getBounds();olhos['mao%d'%i]=pt(q.centerX(),q.centerY())
    c.restore();return olhos
# ---------------------------------------------------------------- movimento
F={'cx':(2.6,.5),'cy':(2.8,.45),'crot':(2.2,.42),'bigrot':(2.0,.28),'bigx':(2.4,.3),'bigy':(2.4,.3),'lampy':(1.5,.25),'lampx':(1.6,.25),'lamprot':(1.3,.22),'mex':(3.2,.52),'mey':(3.2,.52),'mer':(2.6,.42),'mdx':(3.2,.52),'mdy':(3.2,.52),'mdr':(2.6,.42),'ox':(7,.9),'oy':(7,.9),'abe':(6,.8),'abd':(6,.8),'tom':(1.2,1),'luz':(4,.7),'boch':(2.4,.45),'se':(4,.45),'sd':(3.6,.45),'casq':(3.4,.35),'enrola':(2.,.3)}
class Ator:
    """keys: [(t, dict de campos)], a mola faz antecipação de menos e passa do ponto de mais, cada parte no seu tempo.
    empurroes: [(t, campo, velocidade)]. Tudo é calculado antes, para os quadros saírem em paralelo."""
    def __init__(s,dur,keys,empurroes=(),fps=24,respira=1.,pisca=True,semente=1):
        n=int(dur*fps)+3;sub=10;dt=1/fps/sub;P0=replace(Pose(),**keys[0][1]);nomes=[f.name for f in fields(Pose) if f.name not in('te','td','mfrente')]
        val={k:float(getattr(P0,k)) for k in nomes};alvo=dict(val);vel={k:0. for k in nomes};disc={'te':P0.te,'td':P0.td,'mfrente':P0.mfrente,'pisca':P0.pisca};ki=1;ev=sorted(empurroes);ei=0;s.q=[]
        rg=np.random.default_rng(semente);pk=[];t=1.2
        while t<dur and pisca:pk.append(t);t+=rg.uniform(2.2,4.6)
        ant=(0,0,0)
        for i in range(n):
            t=i/fps
            while ki<len(keys) and keys[ki][0]<=t+1e-6:
                for k,v in keys[ki][1].items():
                    if k in disc:disc[k]=v
                    else:alvo[k]=v
                ki+=1
            while ei<len(ev) and ev[ei][0]<=t+1e-6:vel[ev[ei][1]]+=ev[ei][2];ei+=1
            for _ in range(sub):
                for k in nomes:
                    if k=='pisca':continue
                    f,z=F.get(k,(3.4,.62));w=2*math.pi*f;vel[k]+=(w*w*(alvo[k]-val[k])-2*z*w*vel[k])*dt
                # arrasto: cabeça puxa bigode e lâmpada; o corpo puxa a cabeça
                hx=val['x']+val['cx'];hy=val['y']+val['cy']+(145 if val['senta']>.5 else val['agacha']*95);hr=val['crot']+val['rot']
                if i or _:
                    ax,ay,ar=[(b-a)/dt for a,b in zip(ant,(hx,hy,hr))];vel['bigrot']-=ar*.9*dt*6;vel['bigx']-=ax*dt*3;vel['bigy']-=ay*dt*3;vel['lampy']-=ay*dt*5;vel['lampx']-=ax*dt*5;vel['lamprot']-=ar*dt*4
                ant=(hx,hy,hr)
                for k in nomes:val[k]+=vel[k]*dt
            v=dict(val);r=math.sin(2*math.pi*t*.42)*respira
            v['cy']+=r*2.4;v['peito']+=max(0,r)*.10+.03;v['lampy']+=math.sin(2*math.pi*t*.55+1)*5*respira;v['lamprot']+=math.sin(2*math.pi*t*.37)*2;v['mey']+=math.sin(2*math.pi*t*.42-.5)*3*respira;v['mdy']+=math.sin(2*math.pi*t*.42-.7)*3*respira
            for k in('bigx','bigy'):v[k]=max(-16,min(16,v[k]))
            v['bigrot']=max(-26,min(26,v['bigrot']));v['lampx']=max(-60,min(60,v['lampx']))
            for q in pk:
                if 0<=t-q<.17:
                    m=1-math.sin(math.pi*(t-q)/.17)
                    v['abe']=min(v['abe'],m);v['abd']=min(v['abd'],m)
            v.update(disc);v['pisca']=disc['pisca'];s.q.append(Pose(**v))
        s.fps=fps
    def __call__(s,t):return s.q[max(0,min(len(s.q)-1,int(round(t*s.fps))))]
APONTA=dict(te='aponta',mex=-120,mey=-150,mer=-6,cote=.4,td='punho',mdx=26,mdy=108,mdr=215,cotd=-.4,crot=8,vira=-.4,pisca=1,luz=1,lampy=-46,enrola=.5)
PENSA=dict(te='segura',mex=72,mey=10,mer=12,cote=-.4,td='punho',mdx=-34,mdy=92,mdr=262,cotd=-.4,crot=7,vira=-.2,ox=.5,oy=-.5,luz=1,lampy=-60)
NEUTRO=dict(te='punho',td='punho',mex=-60,mey=130,mer=188,mdx=60,mdy=130,mdr=172,crot=3,vira=0,pisca=0,luz=.15,lampy=0,enrola=0)
if __name__=='__main__':
    import sys
    S=skia.Surface(2000,1150);c=S.getCanvas();c.clear(skia.Color(30,14,60))
    ps=[replace(Pose(),**APONTA),replace(Pose(),**NEUTRO),replace(Pose(),**PENSA),replace(Pose(),**{**NEUTRO,'boch':1,'tom':.8,'peito':1,'abe':1.3,'abd':1.3,'se':-16,'sd':-16,'casq':-.5}),replace(Pose(),te='aberta',td='joia',mex=-120,mey=-110,mer=-20,mdx=110,mdy=-60,mdr=10,boca=1,agacha=.6,cote=.4,cotd=-.4,vira=.4,crot=-6)]
    for i,p in enumerate(ps):desenha(c,p,210+i*395,1080,1.0)
    S.makeImageSnapshot().save(sys.argv[1],skia.kPNG)
