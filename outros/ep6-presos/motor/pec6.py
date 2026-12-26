"""Peças do episódio 6: usa os motores dos episódios 2 a 5 (só leitura) e acrescenta parede da delegacia, ficha criminal, quepe, grade e giroflex."""
import sys,os
_A=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[_A,_A+'/../../ep5-proibidos/motor']
os.makedirs('/dev/shm/ep5/v',exist_ok=True)
from pec5 import *
import base,mais
base.C='/dev/shm/ep6/c/';mais.VV='/dev/shm/ep6/v/';V.clear()
KP='PETA India via Storyful / Fox News, 2024';KV='CNN Newsroom, 2018';KG='Superintendência Penitenciária de Alagoas / CNN, 2013';KL='TV Meio Norte, 2019'
CR.update(**{k:v+', Pixabay' for k,v in dict(formcorda='MattHrusc',forminho='julian_solorzano',formgrade='Carlos2016',formterra='PaulRobles',ursorio='Lirofilm',ursomolha='Lirofilm',ursosai='Lirofilm',ursomaca='Mehul_photography_15',ursorosto='NickyPe',pomborevoada='Garyuk31',pomboanda='Dx21',pomboceu='ChristianBodhi').items()},**{k:KV for k in('penkadono','penkafala','penkapapel','penkapasto','penkariso','penkatuite','penkaue')},pombomao=KP,pombosolto=KP,penka1=KV,penka2=KV,penkabrinco=KV,loros='danydory, Pixabay')
FC.update(formfoto='Inacio Oliveira, iNaturalist, CC BY',formfolha='Jean Martins, iNaturalist, CC BY',ursaflor='Valeriya Kovaleva, iNaturalist, CC BY',gato=KG,serras=KG,mn2=KL,mn3=KL,lorocasal='Bruno Luka Bambirra Silveira, iNaturalist, CC BY',loroasas='desertnaturalist, iNaturalist, CC BY',lorovoa='avocat, iNaturalist, CC BY',lororosto='Nayara, iNaturalist, CC BY',lorodupla='Leonardo Passalacqua, iNaturalist, CC BY',logalho='Donald Davesne, iNaturalist, CC BY')
BIC=['r_papagaio','r_gato','r_pombo','r_formiga','r_vaca','r_ursa']
def macio(cor,a,s,larg=0):p=tin(cor,a,larg);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,s));return p
# ---------------------------------------------------------------- quepe de delegado, pousado na lâmpada
import pec5 as _P5
_fot5=_P5.fot
def quepe(c,P,X,Y,S,sobe=0.,gira=0.):
    """mesmo referencial da cabeça do personagem; o quepe acompanha a lâmpada que flutua"""
    t=math.radians(P.tomba);comp=196-P.agacha*18;qy=-20 if P.senta>.5 else -165+P.agacha*95;nx,ny=math.sin(t)*comp,qy-math.cos(t)*comp
    c.save();c.translate(X,Y);c.scale(S,S);c.translate(P.x,P.y);c.rotate(P.rot);c.scale(P.escx,P.escy);c.translate(nx+P.cx,ny+8+P.cy);c.rotate(P.crot+P.tomba*.5);c.scale(P.cesc,P.cesc);c.translate(8+P.lampx,-288+P.lampy);c.rotate(P.lamprot);c.translate(0,-196-sobe);c.rotate(-7+gira)
    copa=skia.Path();copa.moveTo(-112,-6);copa.cubicTo(-150,-38,-196,-66,-188,-94);copa.cubicTo(-180,-140,-70,-158,0,-160);copa.cubicTo(74,-158,184,-136,190,-92);copa.cubicTo(194,-62,150,-36,112,-6);copa.close()
    faixa=skia.Path();faixa.moveTo(-114,-22);faixa.quadTo(0,8,114,-22);faixa.lineTo(108,32);faixa.quadTo(0,60,-108,32);faixa.close()
    aba=skia.Path();aba.moveTo(-108,30);aba.quadTo(0,58,108,30);aba.cubicTo(132,58,84,96,0,96);aba.cubicTo(-84,96,-132,58,-108,30);aba.close()
    tudo=une(copa,faixa,aba);c.drawPath(tudo,tin(ESC,1,26))
    c.drawPath(copa,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(-120,-160),P2(140,0)],[skia.Color(74,72,168),skia.Color(40,36,108),skia.Color(24,20,70)],[0,.5,1])))
    c.save();c.clipPath(copa,True);d=skia.Path();d.moveTo(-150,-100);d.quadTo(-60,-150,70,-146);c.drawPath(d,tin((168,166,240),.55,10));c.restore()
    c.drawPath(faixa,tin((26,20,52)));c.save();c.clipPath(faixa,True)
    for i in range(-6,7):
        for j in(0,1):
            if (i+j)%2==0:c.save();c.translate(i*21,0);c.drawRect(skia.Rect.MakeXYWH(-10.5,(i*i*-.42)+2+j*17,21,17),tin(AMAR));c.restore()
    c.restore();c.drawPath(faixa,tin(ESC,1,6));c.drawPath(aba,tin((20,14,34)));b=skia.Path();b.moveTo(-84,56);b.quadTo(0,84,76,58);c.drawPath(b,tin((130,124,180),.7,7));c.drawPath(copa,tin(ESC,1,7))
    e=skia.Path()
    for i in range(10):a=math.radians(-90+36*i);q=40 if i%2==0 else 18;(e.moveTo if i==0 else e.lineTo)(math.cos(a)*q,-72+math.sin(a)*q)
    e.close();c.drawPath(e,tin(ESC,1,16));c.drawPath(e,tin((255,212,60)));c.drawCircle(0,-72,9,tin((255,248,214)));c.restore()
def delegado(c,p,x,y,s,**k):o=desenha(c,p,x,y,s,**k);quepe(c,p,x,y,s);return o
# ---------------------------------------------------------------- parede da delegacia
CHAO=842
def parede(c,x0=-300,x1=W+300,luz=1.,escala=True):
    c.drawRect(skia.Rect.MakeLTRB(x0,-200,x1,CHAO),skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,CHAO)],[skia.Color(214,206,232),skia.Color(186,176,214)])));c.drawRect(skia.Rect.MakeLTRB(x0,CHAO,x1,H+300),skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,CHAO),P2(0,H)],[skia.Color(92,78,134),skia.Color(44,34,78)])))
    if escala:
        for i in range(-1,14):
            y=CHAO-60-i*62;f=i%2==0;c.drawRect(skia.Rect.MakeLTRB(x0,y-(3 if f else 1.5),x1,y+(3 if f else 1.5)),tin((70,52,120),.75 if f else .35))
            if f and i>=0:
                for x in range(int(x0)-40,int(x1)+400,470):texto(c,f'{i*10+10} cm',x,y-9,36,(70,52,120),'Outfit','e',a=.8)
    c.drawRect(skia.Rect.MakeLTRB(x0,CHAO-26,x1,CHAO),tin((60,44,104)));c.drawLine(x0,CHAO-26,x1,CHAO-26,tin(ESC,.8,5));c.drawLine(x0,CHAO,x1,CHAO,tin(ESC,1,7))
_SL={}
def bicho(c,n,x,y,alt,sombra=0.,rot=0.,op=1.,flip=False):
    """recorte em pé com a base em (x,y); sombra 0..1 = quanto ainda está na silhueta"""
    if n not in _SL:_SL[n]=skia.Image.fromarray(np.ascontiguousarray(rec(n)),skia.ColorType.kRGBA_8888_ColorType,skia.AlphaType.kPremul_AlphaType)
    s=_SL[n];e=alt/s.height();c.save();c.translate(x,y);c.rotate(rot);c.scale(-e if flip else e,e);sm=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
    if sombra<1:c.drawImage(s,-s.width()/2,-s.height(),sm,skia.Paint(Alphaf=op))
    if sombra>0:c.drawImage(s,-s.width()/2,-s.height(),sm,skia.Paint(Alphaf=op*sombra,ColorFilter=skia.ColorFilters.Blend(skia.Color(18,10,40),skia.BlendMode.kSrcIn)))
    c.restore()
ALT=dict(r_papagaio=390,r_gato=430,r_pombo=390,r_formiga=370,r_vaca=540,r_ursa=600)
XS=[190,480,770,1050,1370,1710]
def holofote(c,x,k,R=190):
    if k<=0:return
    q=skia.Path();q.addPoly([P2(x-46,-20),P2(x+46,-20),P2(x+R,CHAO+30),P2(x-R,CHAO+30)],True);c.drawPath(q,macio((255,236,150),.34*k,22));c.drawOval(skia.Rect.MakeLTRB(x-R,CHAO+6,x+R,CHAO+74),macio((255,236,150),.60*k,16))
def fila(c,g,ent=lambda i:9.,luz=lambda i:0.,num=True,esc_=.62,vis=range(6)):
    """os seis em fila; ent(i) tempo desde que o bicho i entrou; luz(i) 0..1 acesa"""
    parede(c);c.drawRect(skia.Rect.MakeLTRB(-300,-200,W+300,H+300),tin((14,6,40),esc_))
    for i in vis:holofote(c,XS[i],luz(i),150+20*(i>3))
    for i in vis:
        u=ent(i)
        if u<=0:continue
        n=BIC[i];k=lim(u/.42);x=mix(-240,XS[i],suave(k)) if k<1 else XS[i];pul=abs(math.sin(k*math.pi*3))*34*(1-k*.3) if k<1 else 0;b=1+(.05*math.exp(-(u-.42)*9)*math.sin((u-.42)*30) if u>.42 else 0);l=luz(i)
        c.drawOval(skia.Rect.MakeLTRB(x-120,CHAO+34,x+120,CHAO+66),macio((8,2,20),.7,10));bicho(c,n,x,CHAO+52-pul,ALT[n]*b,1-l,rot=6*math.sin(k*math.pi*3)*(k<1))
        if num and u>.42:
            c.save();c.translate(x,CHAO+118);w=62;c.drawRoundRect(skia.Rect.MakeLTRB(-w-7,-41,w+7,41),14,14,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-w,-34,w,34),9,9,tin((34,24,60) if l<.5 else AMAR));texto(c,f'{6-i}',0,25,72,BRA if l<.5 else ESC,'Bangers');c.restore()
# ---------------------------------------------------------------- ficha criminal
def carimbao(c,s,x,y,t,cor=(30,150,84),rot=-12,tam=150):selo_(c,s,x,y,t,cor=cor,rot=rot,tam=tam)
def ficha6(c,x,y,num,linhas,retrato=None,rot=-2.,e=1.,culpado=0.,g=0.,traco=1.):
    """ficha criminal em papel. linhas: [(rótulo,texto,tempo)]; retrato(c,rect); culpado = tempo desde que a linha em branco apareceu"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);q=skia.Rect.MakeLTRB(-700,-400,700,400);c.drawRoundRect(q.makeOffset(16,30),18,18,macio(ESC,.6,24));f=skia.Rect.MakeLTRB(-716,-388,684,412);c.save();c.rotate(1.4);c.drawRoundRect(f.makeOutset(8,8),14,14,tin(ESC));c.drawRoundRect(f,8,8,tin((222,206,170)));c.restore();c.drawRoundRect(q.makeOutset(9,9),16,16,tin(ESC));c.drawRoundRect(q,8,8,tin((250,243,222)));c.save();c.clipRect(q,True);reticula(c,-700,250,560,170,(226,200,140),.5,20);c.drawRect(skia.Rect.MakeLTRB(-700,-400,700,-272),tin((58,30,120)));c.restore();c.drawLine(-700,-272,700,-272,tin(ESC,1,7))
    texto(c,'FICHA CRIMINAL',-650,-300,104,BRA,'Bangers','e');texto(c,f'CASO {num}',650,-300,104,AMAR,'Bangers','d')
    r_=skia.Rect.MakeLTRB(-640,-218,-250,262);c.save();c.rotate(-1.2);c.drawRect(r_.makeOutset(18,18).makeOffset(6,10),macio(ESC,.4,8));c.drawRect(r_.makeOutset(22,22),tin(ESC));c.drawRect(r_.makeOutset(16,16),tin(BRA));c.save();c.clipRect(r_,True)
    if retrato:retrato(c,r_)
    c.restore();c.drawRect(r_,tin(ESC,1,6))
    p=skia.Path();p.addRoundRect(skia.Rect.MakeLTRB(-462,-276,-430,-176),16,16);c.drawPath(p,tin(ESC,1,17));c.drawPath(p,tin((200,206,222),1,8));c.restore()
    for i,(a,b,u) in enumerate(linhas):
        yy=-190+i*138
        if u>0:
            texto(c,a,-188,yy-4,50,(128,70,190),'Bangers','e',a=min(1,u*9));k=min(1,u/.38);n=max(1,int(len(b)*k+.5));tm=92
            while base.larg(b,tm,'Bangers',0)>850:tm-=4
            texto(c,b[:n],-188,yy+74,tm,ESC,'Bangers','e')
    if culpado>0:
        yy=-190+len(linhas)*138;a=min(1,culpado*9);texto(c,'CULPADO',-188,yy-4,50,(210,30,60),'Bangers','e',a=a);k=sai(r(culpado,.05,.5));c.drawLine(-188,yy+74,mix(-188,640,k),yy+74,tin(ESC,a,8))
        if culpado>.6 and traco and math.sin(g*7)>0:c.drawRect(skia.Rect.MakeLTRB(-180,yy+8,-172,yy+62),tin((200,30,60)))
    c.restore()
def retrato_de(n,alt=430,dy=0.,flip=False):
    def f(c,q):
        c.save();c.drawRect(q,tin((206,198,228)))
        for i in range(9):y=q.bottom()-30-i*56;c.drawLine(q.left(),y,q.right(),y,tin((70,52,120),.65 if i%2==0 else .3,4))
        bicho(c,n,q.centerX(),q.bottom()+dy,alt,0,flip=flip);c.restore()
    return f
def _vane():
    """contorno da pena: larga em cima, com fendas nas barbas e cálamo comprido"""
    E=lambda v:(-20*math.sin(v*math.pi*.9),150-300*v);L=[];R=[]
    for i in range(41):
        v=i/40;x,y=E(v);lg=54*(math.sin(math.pi*min(1,v*.92+.05))**.55);L.append((x-lg*1.05,y-34*(1-v)*.6-10));R.append((x+lg*.78,y-34*(1-v)*.6-10))
    for K,ks in((L,(9,17,26)),(R,(12,22,31))):
        for k in ks:x,y=E(k/40);K[k]=(mix(K[k][0],x,.62),K[k][1]+20)
    p=skia.Path();p.addPoly([P2(*q) for q in [E(0)]+L+[(E(1)[0]+4,-176)]+R[::-1]],True);return p,E
def pena(c,x,y,e,rot,cor=(70,200,90)):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);p,E=_vane();c.drawPath(p,tin(ESC,1,16));sh=skia.GradientShader.MakeLinear([P2(0,-170),P2(0,150)],[skia.Color(40,120,190),skia.Color(66,190,84),skia.Color(40,140,60),skia.Color(236,240,214)],[0.,.28,.74,1.]);c.drawPath(p,skia.Paint(AntiAlias=True,Shader=sh));c.save();c.clipPath(p,True)
    for i in range(34):
        x0,y0=E(i/34)
        for s in(-1,1):c.drawLine(x0,y0,x0+s*70,y0-46,tin((10,60,36),.42 if i%3 else .8,2.5))
    c.restore();q=skia.Path();q.moveTo(26,236);q.quadTo(6,190,*E(0))
    for i in range(1,20):q.lineTo(*E(i/20))
    c.drawPath(q,tin(ESC,1,13));c.drawPath(q,tin((252,246,226),1,6));c.restore()
def fot(T,n,t,cx=.5,cy=.5,z0=1.04,z1=1.14,d=2.5,cx1=None,cy1=None,**k):
    """igual ao fot do ep. 5; na foto do gato o crédito vai para baixo, à esquerda, para não tampar o rosto"""
    if n!='gato':return _fot5(T,n,t,cx,cy,z0,z1,d,cx1,cy1,**k)
    g_=_P5.credito;_P5.credito=lambda c,s,t=1.:g_(c,s,t,x=40+base.larg('Imagens: '+s,30,'Outfit',0)+36,y=1040)
    try:return _fot5(T,n,t,cx,cy,z0,z1,d,cx1,cy1,**k)
    finally:_P5.credito=g_
def mesa(c,y=0):
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,430),1300,[skia.Color(150,94,58),skia.Color(66,34,34)])))
    for i in range(9):
        yy=i*136-30;c.drawLine(-20,yy,W+20,yy+10,tin((52,26,26),.8,6));p=skia.Path();p.moveTo(-20,yy+70);p.cubicTo(500,yy+30,1100,yy+108,W+20,yy+60);c.drawPath(p,tin((60,30,28),.35,7))
def grades(c,k,n=9,larg_=44,cor=(96,100,124)):
    """barras que descem do teto: k 0..1"""
    y=mix(-H-80,0,k)
    for i in range(n):
        x=W*(i+.5)/n;c.drawRect(skia.Rect.MakeLTRB(x-larg_/2-8,y-60,x+larg_/2+8,y+H+60),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(x-larg_/2,y-60,x+larg_/2,y+H+60),skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(x-larg_/2,0),P2(x+larg_/2,0)],[skia.Color(*[int(v*.6) for v in cor]),skia.Color(*[min(255,int(v*1.7)) for v in cor]),skia.Color(*[int(v*.45) for v in cor])],[0,.35,1])))
    for yy in(y+120,y+H-130):c.drawRect(skia.Rect.MakeLTRB(-20,yy-30,W+20,yy+30),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-20,yy-22,W+20,yy+22),tin(cor));c.drawRect(skia.Rect.MakeLTRB(-20,yy-18,W+20,yy-8),tin((200,204,222),.6))
def giroflex(T,g,k=.30,vel=2.1):
    """luz de viatura: vermelho de um lado, azul do outro, alternando"""
    c=T.c;s=.5+.5*math.sin(g*vel*2*math.pi)
    for x,co,a in((-100,(255,30,50),s),(W+100,(40,90,255),1-s)):c.drawCircle(x,H*.42,1250,skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kScreen,Shader=skia.GradientShader.MakeRadial(P2(x,H*.42),1250,[skia.Color(*co,int(255*k*a)),skia.Color(*co,0)])))
def alvo(c,x,y,R,t,cor=AMAR,seta=None):
    laco(c,x,y,R,R*.9,t,cor=cor,larg_=14)
