"""troca.py : desenha um ornitorrinco anatomicamente certo (traço de quadrinho) no lugar do desenhado em pega.png e pesca.png."""
import cv2,numpy as np,skia,random
I='/tmp/claude-0/outros/ep4-encostaria/imagens/';S=4
def bicho(c):# comprimento 300, chão em y=0, olhando para a esquerda
    def P(d):
        p=skia.Path();p.moveTo(*d[0])
        for q in d[1:]:
            (p.lineTo if len(q)==2 else p.cubicTo)(*q)
        p.close();return p
    F=lambda *cs,y0=-70,y1=0:skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([(0,y0),(0,y1)],[skia.Color(*x) for x in cs]))
    L=lambda w,a=255:skia.Paint(AntiAlias=True,Color=skia.Color(14,10,8,a),Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join)
    def peca(p,f,w=3.4):c.drawPath(p,f);c.drawPath(p,L(w))
    R=random.Random(4)
    def pelo(p,n,x0,x1,y0,y1,inc=.35):
        c.save();c.clipPath(p,True)
        for _ in range(n):
            x=R.uniform(x0,x1);y=R.uniform(y0,y1);l=R.uniform(6,13);c.drawLine(x,y,x+l,y+l*inc*R.uniform(.5,1.3),L(R.uniform(.7,1.5),150 if y>-26 else 90))
        c.restore()
    rabo=P([(208,-34),(232,-34,268,-22,298,-12),(304,-8,302,-1,294,0),(262,3,232,2,206,-2)]);peca(rabo,F((112,70,38),(58,34,18),y0=-34));pelo(rabo,34,205,292,-30,0,.12)
    pata=lambda x,y,s:P([(x+18*s,y-20*s),(x+4*s,y-18*s,x-8*s,y-12*s,x-20*s,y-3*s),(x-24*s,y+1*s,x-18*s,y+3*s,x-13*s,y+1*s),(x-14*s,y+6*s,x-6*s,y+6*s,x-3*s,y+2*s),(x-2*s,y+7*s,x+6*s,y+7*s,x+8*s,y+2*s),(x+16*s,y+2*s,x+24*s,y-6*s,x+26*s,y-14*s)])
    peca(pata(186,-1,.95),F((92,80,74),(48,42,40),y0=-20),2.8)
    corpo=P([(66,-44),(84,-54,108,-60,140,-63),(180,-66,212,-54,226,-34),(232,-18,222,-3,204,-1),(160,3,112,2,88,-3),(70,-6,60,-14,58,-24),(56,-34,58,-40,66,-44)]);peca(corpo,F((150,98,52),(116,70,36),(70,40,22),y0=-64));
    c.save();c.clipPath(corpo,True);c.drawPath(P([(56,-12),(100,-8,170,-8,230,-18),(230,10),(56,10)]),skia.Paint(AntiAlias=True,Color=skia.Color(214,170,112,120)));c.restore();pelo(corpo,150,72,226,-62,-2)
    bico=P([(66,-40),(52,-37,34,-29,14,-22),(2,-19,-3,-13,2,-9),(10,-5,34,-7,62,-14)]);peca(bico,F((150,156,168),(84,88,102),y0=-40,y1=-8))
    c.drawPath(P([(4,-11),(22,-10,42,-13,63,-20),(63,-19),(42,-11,22,-8.5,4,-11)]),L(1.4));c.drawOval(skia.Rect.MakeXYWH(13,-20,4.6,2.8),L(2));c.drawLine(28,-24,50,-32,skia.Paint(AntiAlias=True,Color=skia.Color(214,220,230,170),Style=skia.Paint.kStroke_Style,StrokeWidth=2.4,StrokeCap=skia.Paint.kRound_Cap))
    gola=P([(60,-43),(68,-40,70,-22,60,-11),(66,-10,76,-22,74,-36),(72,-42,66,-45,60,-43)]);c.drawPath(gola,F((104,108,122),(70,72,86)));c.drawPath(gola,L(2))
    c.drawCircle(80,-39,5.4,skia.Paint(AntiAlias=True,Color=skia.Color(226,190,140)));c.drawCircle(80,-39,4.1,skia.Paint(AntiAlias=True,Color=skia.Color(16,10,8)));c.drawCircle(78.6,-40.6,1.4,skia.Paint(AntiAlias=True,Color=skia.ColorWHITE))
    peca(pata(104,1,1.05),F((112,98,90),(58,50,46),y0=-20),3)
def poe(im,x,y,larg,ang,tapa=None,vira=False):
    H,W=im.shape[:2];s=skia.Surface(W*S,H*S);c=s.getCanvas();c.clear(0);c.scale(S,S);c.translate(x,y);c.rotate(-ang);c.scale((-1 if vira else 1)*larg/300,larg/300)
    c.drawOval(skia.Rect.MakeXYWH(30,-5,262,13),skia.Paint(AntiAlias=True,Color=skia.Color(0,0,0,150),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,4)));bicho(c)
    a=cv2.resize(s.toarray(colorType=skia.kBGRA_8888_ColorType).astype(np.float32),(W,H),interpolation=cv2.INTER_AREA) if 0 else s.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)
    al=a[...,3:].astype(np.float32)/255;pr=cv2.resize(a[...,:3].astype(np.float32)*al,(W,H),interpolation=cv2.INTER_AREA);al=cv2.resize(al,(W,H),interpolation=cv2.INTER_AREA)
    if tapa is not None:al=al*(1-tapa);pr=pr*(1-tapa)[...,None]
    return im*(1-al[...,None])+pr
def copia(im,pol,dx,dy,f=2.):
    m=np.zeros(im.shape[:2],np.uint8);cv2.fillPoly(m,[np.int32(pol)],255);m=cv2.GaussianBlur(m,(0,0),f).astype(np.float32)[...,None]/255;s=cv2.warpAffine(im,np.float32([[1,0,-dx],[0,1,-dy]]),im.shape[1::-1],borderMode=cv2.BORDER_REFLECT);return im*(1-m)+s*m
if __name__=='__main__':
    a=cv2.imread(I+'pega.png').astype(np.float32)
    a=copia(a,[(636,306),(840,306),(840,362),(690,394),(686,386),(668,368),(650,358),(634,352)],0,-88,1.2)
    a=copia(a,[(690,393),(840,359),(842,392),(720,424),(688,420)],-150,36)
    cv2.line(a,(684,394),(842,358),(14,14,14),2,cv2.LINE_AA)
    t=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(t,[np.int32([(600,360),(640,362),(672,374),(688,404),(682,426),(640,436),(600,400)])],255);t=cv2.GaussianBlur(t,(0,0),.8).astype(np.float32)/255
    a=poe(a,684,417,262,12.6,t);cv2.imwrite(I+'pega_ok.png',a.clip(0,255).astype(np.uint8))
    p=cv2.imread(I+'pesca.png').astype(np.float32);l=[(560+212*u,50+297*u+0) for u in np.linspace(0,1,40)]
    # apaga a linha antiga (ela é uma curva) copiando o fundo ao lado
    q=np.array([(558,48),(585,86),(625,150),(668,212),(706,266),(742,312),(776,350)]);p=copia(p,[(x-7,y+4) for x,y in q]+[(x+9,y-4) for x,y in q[::-1]],17,-3,1.3)
    cv2.line(p,(556,46),(550,52),(20,20,20),3,cv2.LINE_AA)
    p=copia(p,[(745,338),(800,338),(910,346),(912,392),(866,398),(812,404),(780,400),(745,385)],-150,-20)
    v=np.array([(558+(566-558)*u-16*np.sin(np.pi*u),47+(456-47)*u) for u in np.linspace(0,1,60)]);p=p.clip(0,255).astype(np.uint8).copy();cv2.polylines(p,[np.int32(v*16)],False,(40,36,30),1,cv2.LINE_AA,4)
    cv2.imwrite(I+'pesca_ok.png',poe(p.astype(np.float32),752,408,176,2).clip(0,255).astype(np.uint8))
    h=cv2.imread(I+'hospital.png').astype(np.float32);H0=h.copy()
    for y in range(136,337):x0,x1=501,527;u=np.linspace(0,1,x1-x0)[:,None];A=H0[max(y-2,0):y+3,x0-4:x0].mean((0,1));B=H0[max(y-2,0):y+3,x1:x1+4].mean((0,1));h[y,x0:x1]=A*(1-u)+B*u+np.random.default_rng(y).normal(0,3,(x1-x0,1))
    h=h.clip(0,255).astype(np.uint8).copy()# o soro descia para dentro de uma haste: agora é só a mangueira até o braço
    v=[np.array([(1-u)**3*513+3*(1-u)**2*u*516+3*(1-u)*u*u*492+u**3*560,(1-u)**3*138+3*(1-u)**2*u*230+3*(1-u)*u*u*330+u**3*372]) for u in np.linspace(0,1,50)];v=np.int32(np.array(v)*16);m=np.zeros(h.shape[:2],np.uint8);cv2.fillPoly(m,[np.int32([(480,100),(560,100),(560,337),(530,335),(500,328),(480,320)])],255)
    g=h.copy();cv2.polylines(g,[v],False,(18,14,10),5,cv2.LINE_AA,4);cv2.polylines(g,[v],False,(226,214,196),2,cv2.LINE_AA,4);h[m>0]=g[m>0];cv2.imwrite(I+'hospital_ok.png',h)
    s=cv2.imread(I+'shaw.png');m=np.zeros(s.shape[:2],np.uint8)# o couro era um monte sem forma: some e entra o ornitorrinco, com a mão por cima
    cv2.fillPoly(m,[np.int32([(520,392),(545,366),(585,340),(640,328),(690,318),(725,322),(748,344),(800,372),(846,408),(846,436),(780,440),(700,462),(640,440),(560,430),(524,412)])],255)
    mao=np.zeros_like(m);cv2.fillPoly(mao,[np.int32([(500,300),(520,290),(545,300),(566,314),(576,330),(570,350),(562,376),(540,384),(515,384),(500,370)])],255);cv2.fillPoly(mao,[np.int32([(638,378),(650,366),(668,361),(690,367),(706,374),(713,392),(710,418),(697,444),(690,470),(660,500),(560,500),(590,440),(634,412),(642,400)])],255)
    q=s.astype(np.float32);u=np.linspace(0,1,1024)[None,:,None];base=np.float32([[[44,74,118]]])*(1-u*0)+0;yy,xx=np.mgrid[0:576,0:1024];luz=np.exp(-(((xx-840)/230)**2+((yy-330)/120)**2))[...,None];mesa=np.float32([[[30,54,92]]])*(.75+.95*luz);R=np.random.default_rng(3);g=mesa.clip(0,255).astype(np.uint8).copy()
    for i in range(26):y=300+i*7+R.uniform(-2,2);cv2.line(g,(480+int(R.uniform(0,120)),int(y)),(700+int(R.uniform(0,170)),int(y+34)),(16,30,52),1,cv2.LINE_AA)
    k=cv2.GaussianBlur(cv2.subtract(m,mao),(0,0),1.2).astype(np.float32)[...,None]/255;q=q*(1-k)+g*k;t=cv2.GaussianBlur(mao,(0,0),.8).astype(np.float32)/255
    cv2.imwrite(I+'shaw_ok.png',poe(q,852,420,300,-3,t,vira=True).clip(0,255).astype(np.uint8))
