"""Final: as seis fichas, o culpado (silhueta de pessoa), as celas abertas e a tela do próximo vídeo."""
from aux6 import *
from k6 import estouro,_homem
FC6=[(0,0,'6','r_papagaio','ALGUÉM ENSINOU',729.05,390),(1,0,'5','r_gato','ALGUÉM ENROLOU A FITA',731.05,430),(2,0,'4','r_pombo','ALGUÉM BOTOU O ANEL',733.50,430),(0,1,'3','r_formiga','CONSTRUÍRAM EM CIMA',736.55,400),(1,1,'2','r_vaca','ALGUÉM RISCOU A LINHA',739.95,330),(2,1,'1','r_ursa','ALGUÉM NÃO VOLTOU',743.35,440)]
def _xy(i,j):return -640+i*640,-262+j*524
def _fichinha(c,num,n,alt,frase,t,g,rot,pessoa_=0.):
    """ficha pequena: 560 x 420, retrato à esquerda e a linha CULPADO embaixo"""
    c.save();c.rotate(rot);q=skia.Rect.MakeLTRB(-284,-222,284,222);c.drawRoundRect(q.makeOffset(9,18),12,12,macio(ESC,.6,14));c.drawRoundRect(q.makeOutset(8,8),14,14,tin(ESC));c.drawRoundRect(q,8,8,tin((250,243,222)));c.save();c.clipRect(q,True);c.drawRect(skia.Rect.MakeLTRB(-284,-222,284,-152),tin((58,30,120)));c.restore();texto(c,'FICHA CRIMINAL',-262,-166,54,BRA,'Bangers','e');texto(c,f'CASO {num}',262,-166,54,AMAR,'Bangers','d');r_=skia.Rect.MakeLTRB(-256,-134,-52,84);c.drawRect(r_.makeOutset(11,11),tin(ESC));c.drawRect(r_.makeOutset(8,8),tin(BRA));c.save();c.clipRect(r_,True);c.drawRect(r_,tin((206,198,228)))
    for i in range(6):y=r_.bottom()-20-i*36;c.drawLine(r_.left(),y,r_.right(),y,tin((70,52,120),.65 if i%2==0 else .3,3))
    bicho(c,n,r_.centerX(),r_.bottom()+4,alt*.48,0);c.restore();c.drawRect(r_,tin(ESC,1,5));c.save();c.translate(112,-34);c.rotate(-10);w=base.larg('INOCENTE',70,'Bangers',0)/2+18;c.drawRoundRect(skia.Rect.MakeLTRB(-w,-48,w,34),10,10,tin((30,150,84),1,8));texto(c,'INOCENTE',0,20,70,(30,150,84),'Bangers');c.restore()
    texto(c,'CULPADO',-256,136,40,(210,30,60),'Bangers','e');pis=t>0 and t<1.6 and math.sin(t*16)>0
    c.drawRect(skia.Rect.MakeLTRB(-262,144,266,212),tin((255,226,90),.85)) if pis else None;c.drawLine(-256,206,262,206,tin(ESC,1,5))
    if t>0 and pessoa_<=0:
        tm=58
        while base.larg(frase,tm,'Bangers',0)>505:tm-=2
        texto(c,frase[:max(1,int(len(frase)*r(t,.05,.45)+.5))],-250,196,tm,ESC,'Bangers','e')
    if pessoa_>0:
        k=mix(2.2,1,sai(r(pessoa_,0,.16)));c.save();c.translate(0,172);c.scale(k,k);c.drawRoundRect(skia.Rect.MakeLTRB(-262,-32,266,36),8,8,tin((210,30,60)));p=skia.Path();p.addRect(skia.Rect.MakeLTRB(-262,-80,266,36));c.clipPath(p,True);pessoa(c,-206,4,.80,(20,8,34));c.restore();texto(c,'UMA PESSOA',30,193,60,BRA,'Bangers') if pessoa_>.05 else None
    c.restore()
def _mesa6(c,G,g,z,cx,cy,rot=0,pes=0.,ent=9.):
    mesa(c);c.save();c.translate(W/2,540);c.scale(z,z);c.rotate(rot);c.translate(-cx,-cy)
    for k,(i,j,num,n,fr,t0,alt) in enumerate(FC6):
        u=ent-k*.13
        if u<=0:continue
        x,y=_xy(i,j);s=mix(2.4,1,entra(r(u,0,.20)));c.save();c.translate(x,y);c.scale(s,s);_fichinha(c,num,n,alt,fr,G-t0,g,(-2.2,1.4,-1.2,1.8,-1.4,2.0)[k],0 if pes<=0 else pes-k*.12);c.restore()
    c.restore()
def c_fecha(T,t,g,d):
    """725.30 -> 727.80 : então vamos fechar as fichas (as seis caem na mesa)"""
    _mesa6(T.c,0,g,.985+.03*r(t,0,d),0,0,ent=t-.15);[bate(T,t,.35+k*.13,7) for k in range(6)];vinheta(T.a,.4);corte(T,t,0,60,.1)
CAM=[(727.80,0),(730.20,1),(732.72,2),(735.40,3),(738.75,4),(742.05,5)]
def c_giro(T,t,g,d):
    """727.80 -> 745.80 : a câmera anda de ficha em ficha; em cada 'alguém' a linha pisca e é preenchida"""
    G=727.80+t;P=(0.,0.,.985+.03);x,y,z=0,0,1.015
    for t0,k in CAM:
        q=suave(r(G,t0-.02,t0+.55));X,Y=_xy(*FC6[k][:2]);x,y,z=mix(x,X,q),mix(y,Y,q),mix(z,2.05,q)
    pul=sum(math.sin(math.pi*r(G,t0,t0+.55))*.35 for t0,k in CAM[1:]);z=z-pul+.05*math.sin(g*.9);rot=.7*math.sin(g*.7);_mesa6(T.c,G,g,z,x,y,rot);vinheta(T.a,.45)
def c_seis(T,t,g,d):
    """745.80 -> 749.0 : seis presos, seis inocentes"""
    c=T.c;_mesa6(c,760,g,mix(2.05,1.0,suave(r(t,0,.45))),mix(640,0,suave(r(t,0,.45))),mix(262,0,suave(r(t,0,.45))));escuro(T,.35*r(t,.1,.4));letreiro(c,'6 PRESOS',W/2,430,260,VERM,(150,10,30),t=t-.22,rot=-3);letreiro(c,'6 INOCENTES',W/2,790,260,(120,230,140),(30,150,84),t=t-1.60,rot=-3);bate(T,t,1.68,14)
def c_culpado(T,t,g,d):
    """749.0 -> 752.45 : e o culpado, nas seis fichas, é o mesmo bicho (a silhueta de uma pessoa para na parede, em 1,75 m)"""
    c=T.c;z=1+.10*r(t,0,d);c.save();c.translate(W/2,560);c.scale(z,z);c.translate(-W/2,-560);parede(c,escala=False)
    # régua própria: a pessoa tem 1,75 m entre o chão e o topo da cabeça
    px=(CHAO+40-150)/175.
    for i in range(2,20):
        y=CHAO+40-i*10*px;f=i%2==0;c.drawRect(skia.Rect.MakeLTRB(-300,y-(3 if f else 1.5),W+300,y+(3 if f else 1.5)),tin((70,52,120),.75 if f else .35))
        if f:[texto(c,f'{i*10} cm',x,y-8,34,(70,52,120),'Outfit','e',a=.8) for x in(60,1640)]
    c.drawRect(skia.Rect.MakeLTRB(-300,-200,W+300,H+300),tin((14,6,40),.50));k=suave(r(t,.15,1.35));x=mix(-300,W/2,k);holofote(c,W/2,r(t,1.45,1.65),330);b=10*abs(math.sin(k*math.pi*4))*(k<1);gente(c,x,CHAO+40-b,CHAO+40-150,t,k<1)
    if t>1.6:y=150;u=sai(r(t,1.6,1.9));c.drawLine(W/2+110,y,mix(W/2+110,W/2+520,u),y,tin(ESC,1,16));c.drawLine(W/2+110,y,mix(W/2+110,W/2+520,u),y,tin(AMAR,1,8));letreiro(c,'1,75 m',W/2+520,250,120,t=t-1.8,rot=-2)
    c.restore();vinheta(T.a,.4);corte(T,t,0,60,.1)
def gente(c,x,y,alt,t,anda):
    """pessoa genérica em pé, só silhueta; base em (x,y)"""
    e=alt/700.;c.save();c.translate(x,y);c.scale(e,e);co=tin((16,8,34));cb=skia.Path();cb.addOval(skia.Rect.MakeLTRB(-46,-700,46,-584));c.drawPath(cb,co);p=skia.Path();p.moveTo(-20,-600);p.lineTo(20,-600);p.lineTo(24,-566);p.cubicTo(70,-556,98,-540,102,-500);p.lineTo(84,-320);p.lineTo(-84,-320);p.lineTo(-102,-500);p.cubicTo(-98,-540,-70,-556,-24,-566);p.close();c.drawPath(p,co);s=math.sin(t*9)*26*anda
    for sx in(-1,1):
        q=skia.Path();q.moveTo(sx*40,-340);q.lineTo(sx*(40)+sx*s,-20);l=tin((16,8,34),1,72);l.setStrokeCap(skia.Paint.kButt_Cap);c.drawPath(q,l);c.drawRoundRect(skia.Rect.MakeLTRB(sx*44+sx*s-40,-34,sx*44+sx*s+46,0),14,14,co);a=skia.Path();a.moveTo(sx*84,-512);a.quadTo(sx*116-s*.6,-400,sx*106-s,-270);c.drawPath(a,tin((16,8,34),1,44))
    c.restore()
def c_seisp(T,t,g,d):
    """752.45 -> 754.35 : as seis linhas são preenchidas com a pessoa"""
    _mesa6(T.c,760,g,1.0+.05*r(t,0,d),0,0,pes=t-.05);[bate(T,t,.08+k*.12,9) for k in range(6)];vinheta(T.a,.4);corte(T,t,0,60,.1)
# ---------------------------------------------------------------- as celas
def chave(c,x,y,e,rot=0):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);p=skia.Path();p.addCircle(0,-70,46);k=skia.Path();k.addRect(skia.Rect.MakeLTRB(-12,-30,12,120));k.addRect(skia.Rect.MakeLTRB(8,60,48,80));k.addRect(skia.Rect.MakeLTRB(8,94,40,114));p=une(p,k);h=skia.Path();h.addCircle(0,-74,20);p=skia.Op(p,h,skia.PathOp.kDifference_PathOp);c.drawPath(p,tin(ESC,1,18));c.drawPath(p,tin(AMAR));c.drawPath(p,tin((255,246,190),.7,4));c.restore()
def cela(c,x,y0,w,h,n,alt,num,ab,g,dentro=1.,dx=0.,flip=False,saiu=0.):
    """cela com grade que sobe (ab 0..1)"""
    q=skia.Rect.MakeLTRB(x-w/2,y0-h,x+w/2,y0);c.drawRoundRect(q.makeOutset(16,16),16,16,tin(ESC));c.drawRoundRect(q.makeOutset(9,9),12,12,tin((120,112,160)));c.save();c.clipRect(q,True);c.drawRect(q,skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(x,y0-h*.4),h*.9,[skia.Color(120,100,190) if ab<.5 else skia.Color(255,226,130),skia.Color(38,26,78) if ab<.5 else skia.Color(190,130,60)])));c.drawRect(skia.Rect.MakeLTRB(x-w/2,y0-h*.10,x+w/2,y0),tin((40,28,70),.8))
    if dentro>0:bicho(c,n,x+dx,y0-h*.03,alt,0,op=dentro,flip=flip)
    yy=y0-h-(h+30)*ab
    for i in range(6):xx=x-w/2+w*(i+.5)/6;c.drawRect(skia.Rect.MakeLTRB(xx-11,yy+h*0,xx+11,yy+h+h),tin(ESC)) if 0 else (c.drawRect(skia.Rect.MakeLTRB(xx-11,yy,xx+11,yy+h),tin(ESC)),c.drawRect(skia.Rect.MakeLTRB(xx-7,yy,xx+7,yy+h),tin((150,154,184))),c.drawRect(skia.Rect.MakeLTRB(xx-4,yy,xx-1,yy+h),tin((226,230,246))))
    for v in(.12,.84):c.drawRect(skia.Rect.MakeLTRB(x-w/2,yy+h*v-9,x+w/2,yy+h*v+9),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(x-w/2,yy+h*v-5,x+w/2,yy+h*v+5),tin((150,154,184)))
    c.restore();c.drawRect(q,tin(ESC,1,7));c.drawRoundRect(skia.Rect.MakeLTRB(x-40,y0-h-44,x+40,y0-h+16),10,10,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(x-33,y0-h-37,x+33,y0-h+9),7,7,tin(AMAR if ab<.5 else (110,220,120)));texto(c,num,x,y0-h+3,52,ESC,'Bangers')
AL=dict(r_papagaio=215,r_gato=235,r_pombo=225,r_formiga=200,r_vaca=215,r_ursa=285)
CX=[205+i*302 for i in range(6)]
def c_chave(T,t,g,d):
    """754.35 -> 758.90 : se você tivesse a chave, qual deles soltava primeiro?"""
    palco(T,g,'roxo');c=T.c;z=1+.04*r(t,0,d);c.save();c.translate(W/2,600);c.scale(z,z);c.translate(-W/2,-600)
    for i,n in enumerate(BIC):cela(c,CX[i],880,262,380,n,AL[n],str(6-i),0,g,dx=3*math.sin(g*1.7+i))
    c.restore();k=r(t,1.35,4.2)*5;i=min(5,int(k));f=suave(k-i) if i<5 else 0;x=mix(CX[i],CX[min(5,i+1)],f);t>1.1 and chave(c,x,340-26*abs(math.sin(k*math.pi)),1.15*volta(r(t,1.1,1.4),1.5),12*math.sin(g*4));letreiro(c,'QUAL VOCÊ SOLTAVA?',W/2,200,165,t=t-2.2,rot=-2);vinheta(T.a,.35);corte(T,t,0,60,.1)
KU=[(0,dict(NEUTRO,te='segura',td='punho',mex=-130,mey=-40,mer=-10,cote=.4,ox=.7,vira=.5,se=-8,sd=-8,luz=.5)),(.55,dict(NEUTRO,te='punho',td='aponta',mdx=176,mdy=-10,mdr=84,vira=.6,ox=.9,luz=1,lampy=-30,se=-10,sd=-10,boca=.3)),(1.2,dict(NEUTRO,te='punho',td='aberta',mdx=150,mdy=-60,mdr=40,vira=.5,ox=.8,luz=1,lampy=-60,se=-14,sd=-14,boca=.5))]
def c_katya(T,t,g,d):
    """758.90 -> 760.70 : eu soltava a katya (a grade dela sobe e a luz esquenta)"""
    palco(T,g,'azul');c=T.c;z=1+.05*r(t,0,d);c.save();c.translate(W/2,600);c.scale(z,z);c.translate(-W/2,-600);ab=entra(r(t,.75,1.15));cela(c,1330,960,640,760,'r_ursa',620,'1',ab,g);p=ator('kfkat',d,KU,[(.8,'y',-300)],semente=95)(t);desenha(c,p,560,1050,1.0)
    if t<.95:chave(c,mix(790,985,suave(r(t,.15,.6))),620,1.0,-90+90*r(t,.6,.8))
    c.restore();ab>.5 and letreiro(c,'KATYA, LIVRE!' if 0 else 'A KATYA!',1430,185,150,t=t-.95,rot=-2);vinheta(T.a,.3);corte(T,t,0,60,.1)
KZ=[(0,dict(NEUTRO,te='punho',td='aponta',mdx=170,mdy=-90,mdr=60,vira=.5,ox=.9,oy=-.3,luz=1,lampy=-40,se=-10,sd=-10,boca=.3)),(2.6,dict(NEUTRO,te='aberta',td='punho',mex=-140,mey=-60,mer=-40,vira=.2,ox=.3,luz=.8,lampy=-30,boca=.3)),(5.0,dict(NEUTRO,te='punho',td='punho',vira=.6,ox=.8,oy=.4,luz=.5)),(7.1,dict(NEUTRO,te='aberta',td='aberta',mex=-150,mey=-90,mer=-40,mdx=150,mdy=-90,mdr=40,vira=.5,ox=.8,se=-16,sd=-16,abe=1.3,abd=1.3,luz=1,lampy=-110,boca=.6)),(8.9,dict(NEUTRO,te='aberta',td='punho',mex=-140,mey=-60,mer=-40,vira=.3,ox=.4,luz=1,lampy=-30,boca=.4,crot=6))]
ORD=[5,4,3,2,1,0] # a ursa sai primeiro; o papagaio, por último
T0G=767.35-760.70 # hora do grito
def c_tela(T,t,g,d):
    """760.70 -> 773.16 : espaço do próximo vídeo; os seis saem, o papagaio por último, gritando"""
    palco(T,g,'roxo');c=T.c;q=skia.Rect.MakeXYWH(1010,96,810,456);c.drawRoundRect(q.makeOffset(12,20),26,26,tin(ESC,.5));c.drawRoundRect(q.makeOutset(16,16),30,30,tin(ESC));c.drawRoundRect(q.makeOutset(9,9),24,24,tin(AMAR));c.drawRoundRect(q,16,16,tin((30,18,62)));pul=.5+.5*math.sin(g*3);c.save();c.translate(q.centerX(),q.centerY());c.scale(1+.05*pul,1+.05*pul);p=skia.Path();p.moveTo(-46,-62);p.lineTo(70,0);p.lineTo(-46,62);p.close();c.drawPath(p,tin(ESC,1,18));c.drawPath(p,tin(AMAR));c.restore();letreiro(c,'PRÓXIMO VÍDEO',q.centerX(),650,92,BRA,t=t-.4,rot=-2)
    # as celas em cima, à esquerda (3 x 2)
    for i,n in enumerate(BIC):
        o=ORD.index(i);x=150+(i%3)*250;y0=330+(i//3)*300;ab=1 if o==0 else entra(r(t,.5+o*.62,.8+o*.62));sai_=r(t,.8+o*.62,1.0+o*.62) if i else r(t,T0G-1.6,T0G-1.4);cela(c,x,y0,218,226,n,AL[n]*.70,str(6-i),ab,g,dentro=1-sai_)
    # os que saem andam pelo chão para a direita
    c.drawRect(skia.Rect.MakeLTRB(0,948,W,H),tin((30,16,58),.55));c.drawLine(0,948,W,948,tin(ESC,1,7));p=ator('kftela',d,KZ,[(T0G+.05,'y',-520)],semente=96)(t);desenha(c,p,400,1000,.42) if 0 else None
    for i,n in enumerate(BIC):
        if i==0:continue
        o=ORD.index(i);u=t-(1.0+o*.62)
        if u<=0:continue
        x=-150+u*560;b=20*abs(math.sin(u*8));alt={'r_ursa':300,'r_vaca':270,'r_formiga':190,'r_pombo':190,'r_gato':215}[n];x<W+300 and (c.drawOval(skia.Rect.MakeLTRB(x-90,1002,x+90,1030),macio((8,2,20),.6,8)),bicho(c,n,x,1018-b,alt,0,rot=3*math.sin(u*8)))
    u=t-(T0G-1.4)
    if u>0:
        x=mix(-120,560,suave(r(u,0,1.25)));foge=entra(r(t,T0G+2.55,T0G+3.6));x+=foge*1700;b=26*abs(math.sin(u*9))*(r(u,0,1.25)<1 or foge>0);v=t-T0G;s=(1+.07*math.sin(v*22)*math.exp(-v*1.2)) if v>0 else 1;c.drawOval(skia.Rect.MakeLTRB(x-80,1002,x+80,1030),macio((8,2,20),.6,8));bicho(c,'r_papagaio',x,1018-b,250*s,0,rot=4*math.sin(u*9)*(b>0))
        if 0<v<2.75:
            estouro(c,1010,835,790,290,(x+70,880),v,g);letreiro(c,'MAMÃE,',838,862,92,VERM,(150,10,30),rot=-3,t=v-.05,fundo=None,borda=ESC);v>.58 and letreiro(c,'POLÍCIA!',1138,868,112,VERM,(150,10,30),rot=-3,t=v-.60,fundo=None,borda=ESC)
    fecha_preto(T,t,d-.7,d-.05);vinheta(T.a,.3);corte(T,t,0,60,.1)
_L=[(725.30,_f('fecha',c_fecha)),(727.80,_f('giro',c_giro)),(745.80,_f('seis',c_seis)),(749.0,_f('culpado',c_culpado)),(752.45,_f('seisp',c_seisp)),(754.35,_f('chave_',c_chave)),(758.90,_f('katyaf',c_katya)),(760.70,_f('tela',c_tela)),(773.1667,None)]
CENAS=fecha(_L)
