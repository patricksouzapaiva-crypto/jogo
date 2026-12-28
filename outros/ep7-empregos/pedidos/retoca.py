"""retoca.py [nome...] : consertos à mão nas ilustrações (bruto/NOME.png -> imagens/NOME.png), 4x maior para o traço sair liso"""
import sys,numpy as np,skia
B='/tmp/claude-0/outros/ep7-empregos/'
def abre(n):
    im=skia.Image.open(B+'bruto/'+n+'.png');s=skia.Surface(im.width()*4,im.height()*4);c=s.getCanvas();c.drawImageRect(im,skia.Rect.MakeWH(im.width()*4,im.height()*4),skia.SamplingOptions(skia.CubicResampler.Mitchell()));c.scale(4,4);return im,s,c
def fecha(n,im,s):
    s.makeImageSnapshot().resize(im.width(),im.height(),skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)).save(B+'imagens/'+n+'.png',skia.kPNG)
def P(cor,tr=0):p=skia.Paint(AntiAlias=True,Color=skia.Color(*cor));tr and (p.setStyle(skia.Paint.kStroke_Style),p.setStrokeWidth(tr),p.setStrokeCap(skia.Paint.kRound_Cap),p.setStrokeJoin(skia.Paint.kRound_Join));return p
def r_corre(c): # a pata de trás estava solta: ganha a perna que faltava
    p=skia.Path();p.moveTo(424,452);p.cubicTo(438,476,446,492,440,508);p.cubicTo(437,518,431,526,427,533);p.lineTo(441,540);p.cubicTo(456,533,472,520,482,506);p.cubicTo(490,497,503,494,512,490);p.lineTo(480,455);p.close();c.drawPath(p,P((52,32,27)))
    s=skia.Path();s.moveTo(470,470);s.cubicTo(474,494,462,516,444,532);s.lineTo(441,540);s.cubicTo(456,533,472,520,482,506);s.cubicTo(490,497,503,494,512,490);s.lineTo(490,466);s.close();c.drawPath(s,P((32,19,17)))
    a=skia.Path();a.moveTo(424,452);a.cubicTo(438,476,446,492,440,508);a.cubicTo(437,518,431,526,425,533);c.drawPath(a,P((0,0,0),3.2))
    a=skia.Path();a.moveTo(440,540);a.cubicTo(456,533,472,520,482,506);a.cubicTo(490,497,503,494,514,491);c.drawPath(a,P((0,0,0),3.2))
    for x,y in((452,478),(458,492),(452,508)):c.drawLine(x,y,x-4,y+9,P((14,8,7),1.4))
def r_fralda(c): # um olho era branco e o outro castanho: os dois ficam brancos
    c.save();q=skia.Path();q.addOval(skia.Rect.MakeLTRB(418.5,151.5,447.5,177.5));q2=skia.Path();q2.moveTo(414,161);q2.lineTo(446,147);q2.lineTo(452,182);q2.lineTo(414,182);q2.close();c.drawPath(skia.Op(q,q2,skia.PathOp.kIntersect_PathOp),P((8,6,6)));c.clipPath(skia.Op(q,q2,skia.PathOp.kIntersect_PathOp),True)
    c.drawOval(skia.Rect.MakeLTRB(420.5,153,445.5,175.8),P((255,255,255)));c.drawCircle(430.5,163.5,9.6,P((8,6,6)));c.drawCircle(434,161.5,2.8,P((255,255,255)));c.restore();c.drawLine(419,160,445,150,P((8,6,6),3.2))
def r_rato(c): # tinha dois rabos: sai o da esquerda
    q=skia.Path();q.addPoly([skia.Point(*p) for p in((60,460),(110,460),(130,575),(190,612),(211,618),(222,634),(234,650),(238,664),(150,672),(60,640))],True);c.drawPath(q,P((255,255,255)))
    a=skia.Path();a.moveTo(207,606);a.cubicTo(213,626,224,644,241,657);b=skia.Path(a);b.offset(5,-3);c.drawPath(b,P((104,62,54),7));c.drawPath(a,P((0,0,0),4))
def f_robo(c): # mancha sem sentido no cilindro: puxa o brilho do lado, seguindo a inclinação
    import cv2;a=cv2.imread(B+'bruto/f_robo.png');b=a.copy();X,Y=np.meshgrid(np.arange(396,470),np.arange(283,322));k=(X-396)/74;xs=462+k*14;ys=Y-.08*(xs-X);n=cv2.remap(a,xs.astype(np.float32),ys.astype(np.float32),cv2.INTER_LINEAR);m=np.clip(np.minimum((X-396)/5,(Y-285+.08*(X-420))/2),0,1)*np.clip((321-Y)/3,0,1);b[283:322,396:470]=(b[283:322,396:470]*(1-m[...,None])+n*m[...,None]).astype(np.uint8);im=skia.Image.fromarray(cv2.cvtColor(b,cv2.COLOR_BGR2RGBA));c.drawImageRect(im,skia.Rect.MakeWH(im.width(),im.height()),skia.SamplingOptions(skia.CubicResampler.Mitchell()))
def _cv(c,b):
    import cv2;im=skia.Image.fromarray(cv2.cvtColor(b,cv2.COLOR_BGR2RGBA));c.drawImageRect(im,skia.Rect.MakeWH(im.width(),im.height()),skia.SamplingOptions(skia.CubicResampler.Mitchell()))
def _pol(P_,ox=0,oy=0,e=1):p=skia.Path();p.addPoly([skia.Point(x/e+ox,y/e+oy) for x,y in P_],True);return p
def f_cientistas(c): # mão a mais no careca; bigodudo sem pupilas
    import cv2;a=cv2.imread(B+'bruto/f_cientistas.png');Q=[(466,176),(560,215),(705,400),(778,650),(775,765),(715,812),(650,775),(600,745),(530,700),(462,652),(478,600),(487,535),(508,500),(542,425),(542,380),(486,370),(484,300)]
    m=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(m,[np.int32([(x/5+210,y/5+60) for x,y in Q])],255);r=a[180:200,372:392].reshape(-1,3).astype(float);rg=np.random.default_rng(3);n=np.clip(r.mean(0)+rg.normal(0,1,a.shape[:2])[...,None]*r.std(0).mean()*1.1,0,255);m=cv2.GaussianBlur(m,(0,0),.7)[...,None]/255.;_cv(c,(a*(1-m)+n*m).astype(np.uint8))
    g=(214,232,216);l=skia.Path();l.moveTo(325.5,113);l.quadTo(322,127,314,137);c.drawPath(l,P(g,1.1));c.drawPath(_pol([(476,664),(560,705),(660,738),(762,768),(790,830),(715,830),(640,800),(545,725)],210,60,5),P((247,240,222)))
    l=skia.Path();l.moveTo(210+462/5,60+650/5);l.cubicTo(210+540/5,60+690/5,210+650/5,60+715/5,210+768/5,60+772/5);c.drawPath(l,P((12,10,12),2.6))
    c.drawLine(304.2,106,306.5,132,P((12,10,12),2.4));l=skia.Path();l.moveTo(306.5,160);l.quadTo(306,180,302.5,190);c.drawPath(l,P((12,10,12),2.2))
    for x,y,rx in((701.6,150.6,6),(736.2,149.6,7.6)):c.save();o=skia.Path();o.addOval(skia.Rect.MakeLTRB(x-rx,y-4.6,x+rx,y+4.8));c.clipPath(o,True);c.drawCircle(x-1.8,y+.6,3.9,P((38,22,16)));c.drawCircle(x-3,y-.9,1.2,P((255,255,255)));c.restore()
def _pompom(c,x,y,r):
    B_=[(-.55,.25,.55),(-.35,-.4,.58),(.3,-.5,.55),(.62,.1,.52),(.2,.5,.55),(0,0,.7)]
    for k,co in((2.2,(18,12,10)),(0,(250,240,220))):
        for u,v,q in B_:c.drawCircle(x+u*r,y+v*r,q*r+k,P(co))
    for a0,u,v in((30,.1,.1),(200,-.3,-.25)):l=skia.Path();l.addArc(skia.Rect.MakeLTRB(x+u*r-.45*r,y+v*r-.45*r,x+u*r+.45*r,y+v*r+.45*r),a0,85);c.drawPath(l,P((196,166,128),1.3))
def f_toca(c): # coelho com rabo de raposa: vira pompom
    import cv2;a=cv2.imread(B+'bruto/f_toca.png');m=np.zeros(a.shape[:2],np.uint8)
    cv2.fillPoly(m,[np.int32([(x/3.3+820,y/3.3+270) for x,y in((462,250),(520,170),(560,45),(590,40),(612,70),(600,160),(560,230),(520,290),(490,262))])],255);b=cv2.inpaint(a,m,4,cv2.INPAINT_TELEA);G_=a[300:335,1003:1018];k=np.s_[283:326,975:1008];mm=cv2.GaussianBlur(m,(0,0),1)[k][...,None]/255.;b[k]=(b[k]*(1-mm)+cv2.GaussianBlur(cv2.resize(G_,(33,43)),(0,0),1.2)*mm).astype(np.uint8);_cv(c,b)
    c.drawPath(_pol([(78,196),(100,150),(146,130),(150,150),(126,205),(104,226)],820,270,3.3),P((10,8,8)));_pompom(c,848,334,8);_pompom(c,971,345,10)
def f_sujo(c): # pedra grudada na parede
    import cv2;a=cv2.imread(B+'bruto/f_sujo.png');m=np.zeros(a.shape[:2],np.uint8);cv2.ellipse(m,(775,405),(18,24),20,0,360,255,-1);cv2.ellipse(m,(740,436),(18,14),0,0,360,255,-1);_cv(c,cv2.inpaint(a,m,5,cv2.INPAINT_TELEA))
def f_ideia(c): # cartaz com letras sem sentido: vira desenho de círculos
    import cv2;a=cv2.imread(B+'bruto/f_ideia.png');b=a.copy();k=a[232:252,262:300];rg=np.random.default_rng(1);z=np.s_[145:256,262:348];yy,xx=np.mgrid[145:256,262:348];M=(yy<262-(xx-262)*.23)[...,None];b[z]=np.where(M,np.clip(k.reshape(-1,3).mean(0)+rg.normal(0,5,(111,86,1)),0,255),b[z]).astype(np.uint8);_cv(c,b)
    p=P((26,60,60),1.6);c.save();c.translate(305,196);c.rotate(3)
    for q in(0,60,120):c.save();c.rotate(q);c.drawOval(skia.Rect.MakeLTRB(-36,-13,36,13),p);c.restore()
    c.drawCircle(0,0,5,P((26,60,60)));c.restore()
def r_castor(c): # duas caudas e dentes de vampiro: uma cauda chata, quadriculada, e dois dentões laranja
    K=P((0,0,0),4)
    c.drawPath(_pol([(70,420),(180,425),(226,452),(238,462),(233,500),(224,545),(219,590),(226,618),(236,634),(226,650),(70,640)]),P((255,255,255)))
    c.drawPath(_pol([(545,462),(600,440),(680,440),(680,620),(550,622),(556,600),(560,560),(556,515),(549,480)]),P((255,255,255)))
    q=skia.Path();q.moveTo(548,590);q.cubicTo(560,520,610,436,668,424);q.cubicTo(712,418,728,470,706,520);q.cubicTo(684,566,614,606,548,612);q.close();q=skia.Op(q,_pol([(300,460),(546,462),(549,480),(556,515),(560,560),(556,600),(550,622),(300,640)]),skia.PathOp.kDifference_PathOp)
    c.drawPath(q,P((92,80,76)));c.save();c.clipPath(q,True)
    for k in range(-20,40):c.drawLine(480+k*15,640,640+k*15,400,P((44,36,36),2));c.drawLine(480+k*15,440,680+k*15,640,P((44,36,36),2))
    h=skia.Path();h.moveTo(556,585);h.cubicTo(580,520,620,456,668,440);c.drawPath(h,skia.Paint(AntiAlias=True,Color=skia.Color(255,236,214,60),Style=skia.Paint.kStroke_Style,StrokeWidth=22,StrokeCap=skia.Paint.kRound_Cap));c.restore();c.drawPath(q,K)
    m=skia.Path();m.moveTo(361,235);m.quadTo(386,243,411,235);m.cubicTo(410,256,400,268,386,268);m.cubicTo(372,268,362,256,361,235);m.close();c.drawPath(m,P((58,18,20)));c.save();c.clipPath(m,True);c.drawOval(skia.Rect.MakeLTRB(368,256,404,280),P((206,84,84)));c.restore();c.drawPath(m,P((0,0,0),3))
    for x in(373,386.5):b=skia.Path();b.addRoundRect(skia.Rect.MakeLTRB(x,238,x+13,260),3,3);c.drawPath(b,P((250,158,40)));c.drawPath(b,P((0,0,0),2.2));c.drawLine(x+3.5,242,x+3.5,252,P((255,212,140),2))
if __name__=='__main__':
    for n in sys.argv[1:]:
        im,s,c=abre(n);globals()[n](c);fecha(n,im,s);print(n)
