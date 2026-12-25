"""Abertura do episódio 4 (tempos da narração em voz.wav)."""
from pec4 import *
import mascote as M
MUSGO='lonomia17';_mm=[]
def musgo(T,t,g,cy0,cy1,z0,z1,d,ar=0.,brilho=1.,cx0=.5,cx1=.5,cred=True):
    g_=img(MUSGO)
    if not _mm:m=np.load('/dev/shm/ep4/c/lonomia17.m.npy');_mm.append(cv2.resize(m,(g_.shape[1],g_.shape[0])));_mm.append(np.mgrid[0:g_.shape[0],0:g_.shape[1]].astype(np.float32))
    if ar>0:
        m,(yy,xx)=_mm;h,w=m.shape;f=t*2*math.pi*.62;o=ar*(math.sin(f)*.5+.5);fase=np.sin(yy*.021+xx*.009-t*4.6)*.5+np.sin(xx*.033-yy*.012+t*3.1)*.5
        k=m*(1-.030*o);mx=xx-m*((w*.53-xx)*-.022*o)*1-m*fase*3.2*ar;my=yy-m*((h*.48-yy)*-.022*o)-m*fase*2.2*ar;b=cv2.remap(g_,mx,my,cv2.INTER_LINEAR);b=(b.astype(np.float32)*(1+m[...,None]*(.10*o-.03)*ar)).clip(0,255).astype(np.uint8);TEMP['resp']=(b,prof(MUSGO));arq='resp'
    else:arq=None
    return foto(T,MUSGO,t,cx0,cy0,z0,z1,d,cx1,cy1,dz=.05,vin=.6,cred=cred,brilho=brilho,arq=arq)
def bracom(c,x,y,rot,tipo='aberta',e=2.6,ombro=None):
    """braço branco do nosso personagem entrando na cena: (x,y) é o pulso; rot 0 = mão para cima"""
    h,li=M.MAOS[tipo];a=math.radians(rot);ox,oy=ombro or(x-math.sin(a)*1500,y+math.cos(a)*1500)
    S=skia.Matrix();S.setScale(e,e);S.postRotate(rot);S.postTranslate(x,y);h=skia.Path(h);h.transform(S);mx,my=(x+ox)/2+90*math.cos(a),(y+oy)/2+90*math.sin(a);q=skia.Path();q.moveTo(ox,oy);q.quadTo(mx,my,x,y);p=tin(BRA,1,58*e);b=skia.Path();p.getFillPath(q,b)
    t_=skia.Op(b,h,skia.PathOp.kUnion_PathOp);c.drawPath(t_,tin(BRA,1,(10+17)*e*.62));c.drawPath(t_,tin(ESC,1,10*e));M.volume(c,b,(255,255,255),(150,146,172),dx=-8*e,dy=-8*e,blur=9*e);M.volume(c,h,(255,255,255),(150,146,172),dx=-7*e,dy=-7*e,blur=7*e)
    for k in li:k=skia.Path(k);k.transform(S);c.drawPath(k,tin(ESC,1,5.5*e))
def h_musgo(T,t,g):# 0 -> 7.5  uma árvore. qualquer árvore. o tronco tem um musgo verde, macio...
    k=r(t,0,7.5);m=musgo(T,t,g,.10,.62,1.0,1.10,7.0,cred=False);
    sg=11*(1-suave(r(t,3.2,7.2)))**1.2
    if sg>.4:q=T.a[...,:3];q[:]=cv2.resize(cv2.GaussianBlur(cv2.resize(q,(W//2,H//2),interpolation=cv2.INTER_AREA),(0,0),sg/2),(W,H),interpolation=cv2.INTER_LINEAR);fcred(T.c,MUSGO,t)
    if t<.5:T.a[...,:3]=(T.a[...,:3]*suave(r(t,0,.5))).astype(np.uint8)
def h_respira(T,t,g):# 7.5 -> 11.03
    z=1.22+.42*suave(r(t,0,2.6));musgo(T,t,g,.46,.50,z,z,3.5,ar=suave(r(t,.15,.9)),brilho=1-.18*r(t,1.8,3),cx0=.56,cx1=.56,cred=False);c=T.c
    if t>.0:vinheta(T.a,.5+.35*r(t,.5,2.5))
def h_dezenas(T,t,g):# 11.03 -> 13.94
    if t<1.35:
        m=foto(T,'lonomia22',t,.5,.30,1.0,1.10,1.5,.5,.38,vin=.55);c=T.c
        for i,(x,y) in enumerate(((.30,.36),(.50,.22),(.62,.34),(.36,.55))):laco(c,*m(x,y),150,120,t-.12-i*.16,rot=i*31)
        letreiro(c,'LAGARTAS',W/2+330,930,210,t=t-.25,rot=-3)
    else:
        u=t-1.35;m=foto(T,'lonomia01',u,.40,.62,1.25,1.42,1.7,.40,.52,vin=.6,cred=False);c=T.c
        x,y=m(.395,.60);laco(c,x,y,230,430,u-.05,rot=4);tremor_=0
def h_veneno(T,t,g):# 13.94 -> 19.15 : quem encosta a mão... o corpo sangrando por dentro
    c=T.c
    if t<1.9:
        k=sai(r(t,0,.6))*.74+.26*suave(r(t,.7,1.75));m=musgo(T,t,g,.42,.44,1.5,1.62,1.9,ar=.8,cx0=.62,cx1=.66,cred=False);c=T.c;tx,ty=m(.60,.44);bracom(c,mix(-420,tx-250,k),mix(1050,ty+130,k)+4*math.sin(g*9),62,e=2.7);t>1.72 and flash(T.a,r(t,1.72,1.86)*.9,BRA);return
    u=t-1.9;fundorx(T,g,(20,30,86));k=suave(r(u,0,1.9));c.save();c.translate(W/2,1050);c.scale(1.02+.05*u/3.3,1.02+.05*u/3.3);P=dict(NEUTRO,te='aberta',td='aberta',mex=-150,mey=40,mer=-60,mdx=150,mdy=40,mdr=60,abe=1.25,abd=1.25,ox=.0,se=-14,sd=-14,boca=.75*r(u,.9,1.4),luz=.1,sae=16*r(u,.6,1),sad=-16*r(u,.6,1))
    corpo_rx(c,u,g,k,P);c.restore();v=r(u,1.5,2.6)*(.6+.4*math.sin(g*8.2));T.a[...,0]=np.clip(T.a[...,0].astype(np.float32)+46*v,0,255).astype(np.uint8)
    letreiro(c,'POR DENTRO',1500,900,150,(255,90,90),t=u-2.45,rot=-4) if u>2.45 else None;vinheta(T.a,.6);corte(T,u,0,60,.1)
_veias=[[(-285,-26),(-210,-50),(-140,-60),(-80,-38),(-34,0),(0,6)],[(285,-26),(210,-50),(140,-60),(80,-38),(34,0),(0,6)],[(0,6),(-10,60),(-26,120),(-44,180),(-60,232)],[(0,6),(10,60),(26,120),(44,180),(62,232)],[(0,6),(3,-20),(0,-52)],[(-26,120),(-6,150),(10,180)],[(-70,30),(-60,80),(-30,96)],[(70,30),(58,84),(30,100)]]
def corpo_rx(c,u,g,k,P):
    """nosso personagem na mesa de raio-X: contorno amarelo e o veneno correndo pelos vasos a partir da mão"""
    E=1.12;lay=skia.Paint();cm=skia.ColorFilters.Matrix([.10,.10,.08,0,.05,.16,.18,.12,0,.10,.34,.34,.30,0,.22,0,0,0,.92,0]);lay.setColorFilter(cm);c.saveLayer(None,lay);desenha(c,M.replace(M.Pose(),**P),0,0,E,sombra=False);c.restore()
    c.save();c.scale(E,E);c.translate(0,-289)
    for x,y,q0 in((-34,66,.45),(30,84,.52),(-10,120,.6),(40,30,.66),(-46,18,.7),(16,150,.74),(-52,196,.8),(56,200,.84)):
        z=sai(r(k,q0,q0+.16))
        if z>0:pp=tin((255,40,54),.5*z);pp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,9));c.drawCircle(x,y,24*z,pp)
    for i,p in enumerate(_veias):
        q=vaso_(p);c.drawPath(q,tin((120,170,255),.42,9));kk=r(k*1.9-(0 if i==0 else .30+.06*i),0,.62)
        if kk>0:
            qq=parcial(q,kk) if i!=1 else q
            if i==1:q2=skia.Path();q2.reverseAddPath(q);qq=parcial(q2,kk)
            brilhante(c,qq,(255,48,60),10+2.5*math.sin(g*8+i),1,(255,190,170))
    b=1+.07*max(0,math.sin(g*9));c.save();c.translate(0,2);c.scale(b,b);h=skia.Path();h.moveTo(0,30);h.cubicTo(-44,0,-34,-34,-12,-30);h.cubicTo(-4,-28,0,-20,0,-16);h.cubicTo(0,-20,4,-28,12,-30);h.cubicTo(34,-34,44,0,0,30);c.drawPath(h,tin(ESC,1,10));c.drawPath(h,tin((255,70,84)));c.restore();c.restore()
def h_mapa(T,t,g):# 19.15 -> 22.0 : não é na África, não é na Austrália
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H/2),1200,[skia.Color(52,24,110),skia.Color(10,5,30)])));A=['Dem. Rep. Congo','Nigeria','Kenya','Ethiopia','Tanzania','Angola','South Africa','Zambia','Sudan','Chad','Niger','Mali','Algeria','Libya','Egypt','Namibia','Botswana','Mozambique','Cameroon']
    k=suave(r(t,.98,1.42));lo=mix(20,134,k);la=mix(3,-25,k);on=globo(c,960,560,430+60*r(t,0,2.8),lo,la,{**{a:1-k for a in A},'Australia':k},t=t)
    def xis(x,y,u,e):
        if u<=0:return
        for j,(a,b,cc,d) in enumerate(((-1,-1,1,1),(1,-1,-1,1))):
            v=sai(r(u,j*.09,j*.09+.12))
            if v>0:
                for w,co in((74,ESC),(44,(255,54,60))):p=tin(co,1,w);p.setStrokeCap(skia.Paint.kRound_Cap);c.drawLine(x+a*e,y+b*e,x+a*e+(cc-a)*e*v,y+b*e+(d-b)*e*v,p)
    if t<1.1:x,y,_=on(20,3);xis(x,y,t-.55,170);letreiro(c,'ÁFRICA',1500,300,170,BRA,t=t-.12,rot=-3)
    else:x,y,_=on(134,-25);xis(x,y,t-1.95,170);letreiro(c,'AUSTRÁLIA',420,300,160,BRA,t=t-1.35,rot=3)
    vinheta(T.a,.5);corte(T,t,0,60,.09)
def h_quintal(T,t,g):# 22.0 -> 23.93 : no Brasil... no seu quintal
    img4(T,'quintal',t,.5,.5,1.04,1.22,1.95,cx1=.62,cy1=.52);c=T.c;letreiro(c,'NO SEU QUINTAL',W/2,950,190,t=t-.42,rot=-2)
def img4(T,n,t,cx=.5,cy=.5,z0=1.05,z1=1.14,d=2.5,cx1=None,cy1=None,brilho=1.,vin=.45,dz=.07,dx=0,dy=0,rot=0,ext=None,corta=True):
    k=suave(r(t,-.3*d,d*1.05));m=camera(T,n,mix(cx,cx1 if cx1 is not None else cx,k),mix(cy,cy1 if cy1 is not None else cy,k),mix(z0,z1,k),dx=dx,dy=dy,dz=dz*t/d,brilho=brilho,rot=rot,ext=ext);vinheta(T.a,vin);corta and corte(T,t,0,60,.09);return m
def h_guarda(T,t,g):# 23.93 -> 26.94 : o personagem encostado no tronco percebe e sai de fininho
    k=0;m=musgo(T,t,g,.70,.70,1.12,1.16,3,ar=.35,cx0=.5,cx1=.5,cred=False,brilho=.86);c=T.c;v=suave(r(t,1.35,2.5));x=1330+v*760
    keys=[(0,dict(NEUTRO,tomba=-9,crot=-4,vira=.3,mex=-120,mey=-6,mer=-70,te='aberta',cote=.35,enrola=.3,se=-4,sd=-4)),(.72,dict(NEUTRO,tomba=-7,crot=-12,vira=-.7,ox=-.9,abe=1.1,abd=1.1,mex=-120,mey=-6,mer=-70,te='aberta',cote=.35)),(1.0,dict(NEUTRO,tomba=8,crot=6,vira=-.5,ox=-1,abe=1.4,abd=1.4,se=-20,sd=-20,boca=.8,te='aberta',td='aberta',mex=-60,mey=-40,mer=-30,mdx=110,mdy=-30,mdr=30,y=-46)),(1.4,dict(NEUTRO,tomba=6,crot=4,vira=.7,ox=-.9,abe=1.2,abd=1.2,mex=-30,mey=60,mer=170,mdx=70,mdy=60,mdr=150,agacha=.35))]
    P=ator('guarda',3.1,keys,[(1.0,'y',-600)],semente=5,pisca=False);p=P(t);pas=math.sin(t*15)*r(t,1.35,1.5);p.pey=-26*max(0,pas);p.pdy=-26*max(0,-pas);p.y+=-8*abs(pas);desenha(c,p,x,1045,1.13)
    if t>1.75:selo_(c,'SÓ NO FINAL',760,430,t-1.75)
    vinheta(T.a,.4)
def selo_(c,s,x,y,t,cor=(255,60,64),rot=-9,tam=150):
    if t<=0:return
    e=mix(2.4,1,sai(r(t,0,.13)));a=r(t,0,.07);w=0
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);w=base.larg(s,tam,'Bangers',0)/2+60;q=skia.Rect.MakeLTRB(-w,-tam*.72,w,tam*.60)
    c.drawRoundRect(q.makeOffset(8,12),26,26,tin(ESC,.45*a));c.drawRoundRect(q,26,26,tin((255,250,240),a));c.drawRoundRect(q,26,26,tin(cor,a,15));c.drawRoundRect(q.makeInset(20,20),16,16,tin(cor,a,5));texto(c,s,0,tam*.30,tam,cor,'Bangers',a=a);c.restore()
_P6=[('orni19',(.21,.55),2.5),('casuar10',(.44,.30),1.9),('cone14',(.50,.48),1.25),('am_Heterophrynus05',(.54,.50),1.7),('loris_r',(.58,.40),1.2),('lonomia22',(.42,.30),1.35)]
def _pcent(i):return ((i%3)*W/3+W/6,(i//3)*H/2+H/4)
def _tira(c,i,k,g,foco=0.,z=1.):
    """um dos seis quadros (3 em cima, 3 embaixo), com a foto real dentro"""
    n,(fx,fy),zz=_P6[i];w,hh=W/3,H/2;x0,y0=(i%3)*w,(i//3)*hh;a=volta(r(k,0,1),1.1);s=22;L,R_=(-30 if i%3==0 else s),(30 if i%3==2 else s);T_,B=(-30 if i<3 else 7),(-7 if i<3 else 30);q=skia.Path();q.addPoly([P2(x0+(L if i%3==0 else s),y0+T_),P2(x0+w+(30 if i%3==2 else s),y0+T_),P2(x0+w+(30 if i%3==2 else -s),y0+hh+B),P2(x0-(30 if i%3==0 else s),y0+hh+B)],True)
    if n not in _S6:im=np.asarray(img(n));_S6[n]=skia.Image.fromarray(np.dstack([im,np.full(im.shape[:2],255,np.uint8)]))
    si=_S6[n];w_,h_=si.width(),si.height();e=max((hh+60)/h_,(w+90)/w_)*zz*z;c.save();c.translate((1-a)*(-1 if i<3 else 1)*2100,0);c.save();c.clipPath(q,True);cx=min(max(fx*w_*e,(w+90)/2),w_*e-(w+90)/2);cy=min(max(fy*h_*e,(hh+60)/2),h_*e-(hh+60)/2);c.translate(x0+w/2-cx,y0+hh/2-cy);c.scale(e,e);c.drawImage(si,0,0,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear));c.restore();c.drawPath(q,tin(ESC,1,16));foco and c.drawPath(q,tin(AMAR,foco,12));c.restore()
_S6={}
def h_seis(T,t,g):# 26.94 -> 28.86 : outras cinco criaturas
    c=T.c;c.drawPaint(tin((14,8,34)))
    for i in range(6):_tira(c,i,r(t,-.12+i*.11,.14+i*.11),g,z=1+.05*t)
    if t>1.0:# a última é a da árvore: fica para depois
        k=r(t,.95,1.15);x0=2*W/3;q=skia.Path();q.addPoly([P2(x0+22,H/2+7),P2(W+30,H/2+7),P2(W+30,H+30),P2(x0-22,H+30)],True);c.drawPath(q,tin((14,8,34),.88*k));letreiro(c,'?',x0+330,960,400,t=t-1.0,rot=6)
        letreiro(c,'5 CRIATURAS',W/2,585,165,t=t-.95,rot=-2)
    vinheta(T.a,.4)
def h_pelucia(T,t,g):# 28.86 -> 30.8
    lento(T,'lo_rosto2',t,4.2,.8,z0=1.03,z1=1.12,d=2,cx=.5,cy=.42,wb=(1.85,1.9,2.4));letreiro(T.c,'BICHO DE PELÚCIA',W/2,930,170,BRA,t=t-.55,rot=-2)
def h_pesadelo(T,t,g):# 30.8 -> 32.47
    j=2.2*(1-r(t,0,.5));foto(T,'am_Phrynus10',t,.42,.52,1.10,1.34,1.7,.38,.5,vin=.75,dx=int(j*math.sin(g*50)*3));letreiro(T.c,'PESADELO',W/2,930,210,(255,84,84),t=t-.28,rot=2)
def h_mentindo(T,t,g):# 32.47 -> 36.88 : a cara de todas elas está mentindo
    c=T.c
    if t<2.75:
        c.drawPaint(tin((14,8,34)))
        for i in range(6):
            _tira(c,i,1,g,z=1.05+.03*t);b=t-1.62-i*.09
            if b>0:x,y=_pcent(i);e=mix(2.2,1,sai(r(b,0,.1)))*1.5;c.save();c.translate(x,y+178);c.rotate(-9 if i%2 else 7);c.scale(e,e);q=skia.Rect.MakeLTRB(-146,-54,146,48);c.drawRoundRect(q,14,14,tin((255,250,240)));c.drawRoundRect(q,14,14,tin((255,54,60),1,11));texto(c,'MENTIRA',0,28,86,(255,54,60),'Bangers');c.restore()
        vinheta(T.a,.45);corte(T,t,0,60,.08);return
    u=t-2.75;palco(T,g,'roxo');c=T.c
    P=ator('titulo4',1.8,[(0,dict(NEUTRO,y=700)),(.12,dict(APONTA,te='voce',mex=-96,mey=-30,mer=0,mez=1.5,luz=1,lampy=-16,pisca=0,abe=1.2,abd=1.2,y=0))],[],semente=8,pisca=False);desenha(c,P(u),1660,1062,1.08)
    letreiro(c,'VOCÊ',600,420,300,BRA,t=u-.05,rot=-4,passo=.02);letreiro(c,'ENCOSTARIA?',690,690,255,t=u-.28,rot=-4,passo=.02);vinheta(T.a,.4);corte(T,u,0,60,.1)
CENAS_H=[(0,7.5,h_musgo),(7.5,11.03,h_respira),(11.03,13.94,h_dezenas),(13.94,19.15,h_veneno),(19.15,22.0,h_mapa),(22.0,23.93,h_quintal),(23.93,26.94,h_guarda),(26.94,28.86,h_seis),(28.86,30.8,h_pelucia),(30.8,32.47,h_pesadelo),(32.47,36.88,h_mentindo)]
