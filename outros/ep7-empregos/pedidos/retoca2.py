"""retoca2.py [nome...] : consertos à mão nas ilustrações do episódio completo (bruto/NOME.png -> imagens/NOME.png)"""
import sys,os,shutil;sys.argv,A=[sys.argv[0]],sys.argv[1:]
from retoca import abre,fecha,P,_pol,B,skia
import math
P2=skia.Point;B0=os.path.dirname(os.path.abspath(__file__))
def rabo(c,x,y,cx,cy,comp,larg,ang,corpo):
    """rabo de castor (pá escamada) atrás do corpo; corpo = polígono que fica na frente"""
    c.save();c.clipPath(_pol(corpo),skia.ClipOp.kDifference,True);c.translate(cx,cy);c.rotate(ang);p=skia.Path();p.moveTo(-10,-larg*.28);p.cubicTo(comp*.3,-larg*.62,comp*.9,-larg*.62,comp,0);p.cubicTo(comp*.9,larg*.62,comp*.3,larg*.62,-10,larg*.28);p.close()
    c.drawPath(p,P((62,58,66)));c.save();c.clipPath(p,True);k=-8
    c.drawOval(skia.Rect.MakeLTRB(comp*.1,-larg*.42,comp*.85,larg*.02),P((92,88,98)))
    while k<comp:c.drawLine(k,-larg,k+larg*.9,larg,P((26,22,30),1.1));c.drawLine(k+larg*.9,-larg,k,larg,P((26,22,30),1.1));k+=8
    c.restore();c.drawPath(p,P((10,8,10),3.4));c.restore()
def g_equipe(c):
    c1=[(212,250),(240,250),(250,320),(207,318),(202,360),(203,400),(214,430),(230,470),(400,470),(400,250)];rabo(c,0,0,232,392,120,44,197,c1)
    c2=[(400,250),(560,250),(570,318),(594,318),(598,345),(602,380),(597,405),(582,424),(585,470),(400,470)];rabo(c,0,0,575,398,82,40,-14,c2)
    c3=[(640,250),(812,250),(813,320),(826,330),(832,350),(832,385),(824,415),(812,436),(840,480),(640,480)];rabo(c,0,0,806,394,122,44,-13,c3)
def g_papelada(c):# relógio: 10, 4 e 6 estavam escritos errado
    import cv2,numpy as np
    a=cv2.imread(B+'bruto/g_papelada.png');cv=[('10',915.5,67.5,8.6,7.4),('4',982.5,104,6.6,7.4),('6',951,123,7,7.4)];m=np.zeros(a.shape[:2],np.uint8)
    for n,x,y,rx,ry in cv:cv2.ellipse(m,(int(x),int(y)),(int(rx),int(ry)),0,0,360,255,-1)
    b=cv2.inpaint(a,m,3,cv2.INPAINT_TELEA);q=cv2.cvtColor(b,cv2.COLOR_BGR2RGBA);im=skia.Image.fromarray(q)
    for n,x,y,rx,ry in cv:c.save();c.clipRect(skia.Rect.MakeLTRB(x-rx-2,y-ry-2,x+rx+2,y+ry+2));c.drawImageRect(im,skia.Rect.MakeWH(im.width(),im.height()),skia.SamplingOptions(skia.CubicResampler.Mitchell()));c.restore()
    for n,x,y,rx,ry in cv:f=skia.Font(skia.Typeface('DejaVu Sans Condensed',skia.FontStyle.Bold()),11.5);c.drawString(n,x-f.measureText(n)/2,y+4.1,f,P((30,28,28)))
    g_papelada2(c)
def g_soldados(c):# a pá do quarto soldado não tinha a lâmina
    for co,w in(((10,8,8),8.4),((196,150,96),5.2)):c.drawLine(812,327,772,366,P(co,w))
    c.drawLine(810,327,774,362,P((232,192,140),1.4));c.save();c.translate(772,366);c.rotate(45);p=skia.Path();p.moveTo(-6,-4);p.lineTo(6,-4);p.lineTo(17,3);p.cubicTo(18,24,10,38,0,46);p.cubicTo(-10,38,-18,24,-17,3);p.close();c.drawPath(p,P((112,98,90)));q=skia.Path();q.moveTo(2,0);q.lineTo(12,6);q.cubicTo(12,20,8,30,2,38);q.close();c.drawPath(q,P((150,136,126)));c.drawLine(0,0,0,24,P((20,16,16),1.8));c.drawPath(p,P((10,8,8),2.6));c.restore()
def _g(y0,y1,a,b):return skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,y0),P2(0,y1)],[skia.Color(*a),skia.Color(*b)]))
def n_colhe(c):# luva não tem unha
    for Q in([(180,100),(215,88),(300,132),(308,165),(290,184),(240,192),(195,165)],[(143,400),(180,392),(248,474),(246,500),(215,518),(165,470),(143,430)]):c.drawPath(_pol(Q,280,200,4.375),P((80,218,240)))
def n_ima(c):# idem
    c.drawPath(_pol([(238,130),(300,98),(430,98),(540,215),(545,235),(350,400),(320,395),(232,310),(232,250)],640,120,5),P((255,255,255)))
    a=skia.Path();a.moveTo(680.5,159);a.cubicTo(683,150,690,140,702,138.4);a.cubicTo(716,136.6,728,138,736,143.5);a.lineTo(752,154);c.drawPath(a,P((8,8,8),3))
    c.drawPath(_pol([(150,120),(185,95),(230,95),(288,205),(262,345),(248,350),(160,195)],640,240,5),P((250,252,254)));c.drawLine(640+150/5,240+150/5,640+262/5,240+358/5,P((8,8,8),2.6))
    c.drawPath(_pol([(238,45),(490,52),(572,200),(570,300),(520,410),(440,488),(195,522),(175,490),(240,330)],430,420,8.75),_g(454,472,(255,255,255),(188,200,210)))
def g_lado(c):# o castor tinha dois rabos: sai o de baixo
    q=_pol([(284,566),(332,540),(420,503),(470,484),(600,440),(740,395),(722,520),(640,612),(520,628),(440,630),(284,606)],780,250,3.5);p=_g(372,426,(186,220,78),(120,150,72));p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,3));c.save();c.clipPath(_pol([(284,566),(332,545),(420,509),(500,440),(760,380),(760,640),(284,606)],780,250,3.5),True);c.drawPath(q,p);c.drawPath(_pol([(284,566),(332,540),(420,503),(470,490),(600,462),(728,410),(700,510),(610,596),(520,628),(440,630),(284,606)],780,250,3.5),_g(372,426,(186,220,78),(120,150,72)));c.restore()
    b=skia.Path();b.moveTo(861,421);b.cubicTo(885,414,930,416,962,424);b.lineTo(962,429);b.cubicTo(930,427.5,890,426.5,861,423.5);b.close();c.drawPath(b,P((122,112,89)));a=skia.Path();a.moveTo(861,423.5);a.cubicTo(890,426.5,930,428,964,430);c.drawPath(a,P((10,10,10),1.6))
    for x,y,h in((868,419,9),(880,417,12),(897,416,8),(913,417,13),(929,418,9),(944,420,15),(953,422,10),(903,404,7),(931,398,8),(957,402,9)):
        for k,d in enumerate((-6,-3.6,-1.2,1.4,3.8,6.4)):e=h*(1-.075*abs(d))*(1 if k%2 else .8);g=skia.Path();g.moveTo(x+d*.45,y);g.quadTo(x+d*.55,y-e*.6,x+d*1.25,y-e);c.drawPath(g,P((20,30,14),1.15))
def _enche(c,n,Q,esc=0):
    """apaga o que está dentro do polígono e completa com o fundo em volta (média que se espalha das bordas)"""
    import cv2,numpy as np
    a=cv2.imread(B+f'bruto/{n}.png').astype(np.float32);m=np.zeros(a.shape[:2],np.uint8)
    for q in Q:cv2.fillPoly(m,[np.array(q,np.float32).round().astype(np.int32)],255)
    y,x=np.where(m);y0,y1,x0,x1=max(0,y.min()-12),min(a.shape[0],y.max()+13),max(0,x.min()-12),min(a.shape[1],x.max()+13);r=a[y0:y1,x0:x1];k=m[y0:y1,x0:x1]>0;k|=(cv2.dilate(k.astype(np.uint8),np.ones((13,13)))>0)&(cv2.erode(r.max(2),np.ones((3,3)))<esc);b=cv2.inpaint(r.astype(np.uint8),k.astype(np.uint8)*255,5,cv2.INPAINT_TELEA).astype(np.float32);K=k[...,None]
    for _ in range(1500):b=np.where(K,cv2.blur(b,(3,3)),r)
    b+=np.where(K,np.random.default_rng(1).normal(0,1.6,b.shape),0);a[y0:y1,x0:x1]=b;im=skia.Image.fromarray(cv2.cvtColor(np.clip(a,0,255).astype(np.uint8),cv2.COLOR_BGR2RGBA));p=skia.Path()
    for q in Q:p.addPoly([skia.Point(*z) for z in q],True)
    c.save();c.clipPath(p,True);c.drawImageRect(im,skia.Rect.MakeWH(im.width(),im.height()),skia.SamplingOptions(skia.CubicResampler.Mitchell()));c.restore()
def _q(P_,ox,oy,e):return[(x/e+ox,y/e+oy) for x,y in P_]
def m_bochecha(c):# dois rabos: fica só o de ponta branca
    _enche(c,'m_bochecha',[_q([(10,598),(56,540),(84,440),(64,260),(70,150),(128,62),(190,24),(280,24),(284,92),(240,116),(176,160),(136,222),(140,330),(160,430),(154,540),(116,628),(50,686),(34,652)],750,90,1.944)],190)
def m_recorde(c):# idem
    _enche(c,'m_recorde',[_q([(22,185),(40,172),(110,176),(138,96),(160,96),(244,205),(254,290),(272,370),(360,455),(489,508),(660,506),(712,482),(726,500),(748,545),(790,580),(709,618),(529,618),(349,556),(209,455),(100,428),(68,335),(78,240)],210,300,3.889)],70)
def m_parceiro(c):# rabo com duas pontas
    _enche(c,'m_parceiro',[_q([(426,318),(520,362),(650,362),(780,270),(876,168),(928,168),(926,240),(810,392),(660,456),(560,462),(424,400)],740,280,8.75)])
    for x0,x1,y in((790,842,320),(793,820,331),(800,838,310.5)):c.drawLine(x0,y,x1,y,P((40,44,14),.8))
def m_comida(c):# sobra de um segundo rabo no canto
    c.drawPath(_pol([(136,577),(150,569),(166,557),(178,541),(183,533),(189,552),(191,577)]),P((14,22,16)))
    for a,b,d,e in((140,577,158,548),(150,577,172,540),(160,577,182,546),(170,577,188,556)):g=skia.Path();g.moveTo(a,b);g.quadTo((a+d)/2-4,(b+e)/2-4,d,e);g.quadTo((a+d)/2+4,(b+e)/2+4,a+8,b);g.close();c.drawPath(g,P((78,142,72)));c.drawPath(g,P((8,14,8),1.4))
def j_cabine(c):# a cabine estava sobre rodas: ganha base de tábuas
    q=_pol([(127,398),(316,408.5),(316,446),(262,442),(127,427)]);c.drawPath(q,P((84,56,34)));c.save();c.clipPath(q,True);c.drawPath(_pol([(127,398),(316,408.5),(316,417),(127,406)]),P((38,24,14)))
    x=134
    while x<316:c.drawLine(x,396,x,450,P((22,13,8),1.4));c.drawLine(x+5,410,x+5.6,430,P((60,38,22),.8));x+=11.5
    c.restore();c.drawPath(q,P((14,8,5),2))
    for i in range(24):
        x=129+i*8;y=428+(x-127)*.098
        for d in(-3,-1,1,3):g=skia.Path();g.moveTo(x+d*.5,y);g.quadTo(x+d*.7,y-4,x+d*1.6,y-7-(i*7%4));c.drawPath(g,P((46,30,16),1.3))
def n_aposenta(c):# a concha desenhada saiu feia: entra o nosso mexilhão, deitado na cadeira
    sys.path.insert(0,B0+'/../motor');import pec7
    c.save();c.translate(442,456);c.rotate(-3);pec7.mexilhao(c,0,0,.88,.7,0.,.5);c.restore()
def _placa(c,q,t,cor,tam,tx,ty,ang):# tábua limpa e letreiro legível no lugar das letras embaralhadas
    c.drawPath(_pol(q),P(cor));c.save();c.translate(tx,ty);c.rotate(ang);f=skia.Font(skia.Typeface('DejaVu Serif Condensed',skia.FontStyle.Bold()),tam);c.drawString(t,-f.measureText(t)/2,0,f,skia.Paint(AntiAlias=True,Color=skia.Color(40,24,14)));c.restore()
def j_contrato(c):
    _placa(c,[(25,75),(50,79),(166,98.5),(166,134),(25,113.5)],'BILHETES',(214,176,124),21,95,111,9)
    _placa(c,[(797,50),(999,26.5),(999,63.5),(797,83)],'ESTAÇÃO',(221,184,130),27,898,68,-5)
def j_reclama(c):# o objeto na mesa parecia um celular: vira um tinteiro
    _enche(c,'j_reclama',[[(528,344),(560,345),(598,354),(596,362),(576,368),(548,364),(528,358)]],70)
    c.drawOval(skia.Rect.MakeLTRB(548,358,590,365),P((70,44,24),.45));q=_pol([(552,360),(552,349),(558,344),(574,344),(580,349),(580,360),(574,363),(558,363)]);c.drawPath(q,P((46,34,30)));c.drawPath(_pol([(555,350),(558,348),(558,360),(555,359)]),P((150,120,90)));c.drawPath(q,P((14,8,5),1.6));r=skia.Rect.MakeLTRB(559,338,573,345);c.drawRect(r,P((120,84,50)));c.drawRect(r,P((14,8,5),1.4))
    c.drawLine(566,340,583,316,P((14,8,5),3.4));c.drawLine(566,340,583,316,P((236,214,170),1.6))
def b_1847(c):# mão sem dono no ombro
    c.drawPath(_pol([(415,221),(421,216),(430,221),(432,231),(434,240),(424,240),(416,232)]),P((208,162,98)));g=skia.Path();g.moveTo(414,219);g.quadTo(426,221,433,229);g.quadTo(436,236,438,246);c.drawPath(g,P((14,8,5),1.7))
def b_sabe(c):# olhos sem íris
    for q,x in(([(218,240),(236,212),(290,200),(330,212),(338,236),(320,258),(228,258)],292),([(728,244),(760,212),(820,200),(870,212),(890,236),(884,254),(740,256)],812)):
        c.save();c.clipPath(_pol(_q(q,430,130,7)),True);c.drawCircle(430+x/7,130+226/7,4.6,P((58,32,18)));c.drawCircle(430+x/7,130+226/7,2.6,P((8,4,4)));c.drawCircle(428.8+x/7,128.8+222/7,.9,P((255,255,255)));c.restore()
def b_turista(c):# a cauda tinha três pontas
    q=lambda L:_pol(_q(L,700,180,4.375));c.drawPath(q([(560,440),(668,330),(664,372),(652,430),(638,490),(616,546),(588,584),(540,588)]),P((84,88,100)))
    g=skia.Path();g.moveTo(700+688/4.375,180+250/4.375);g.cubicTo(700+690/4.375,180+350/4.375,700+660/4.375,180+520/4.375,700+592/4.375,180+590/4.375);c.save();b=skia.Path(g);b.lineTo(700+700/4.375,180+600/4.375);b.lineTo(700+720/4.375,180+250/4.375);b.close();c.clipPath(b,True);r=q([(610,440),(660,440),(660,574),(604,574)]);c.drawPath(r,P((84,214,234)));c.restore();c.drawPath(g,P((8,10,16),3.2))
    for k in range(5):c.drawLine(700+(560+k*16)/4.375,180+(520-k*22)/4.375,700+(600+k*11)/4.375,180+(478-k*24)/4.375,P((30,32,42),.9))
def _clona(c,n,q,dx,dy,p=5):
    """cobre o polígono com o pedaço da própria imagem que está (dx,dy) ao lado, com borda macia"""
    import cv2,numpy as np
    a=cv2.imread(B+f'bruto/{n}.png').astype(np.float32);h,w=a.shape[:2];m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[np.array(q,np.float32).round().astype(np.int32)],255);o=cv2.warpAffine(a,np.float32([[1,0,-dx],[0,1,-dy]]),(w,h),borderMode=cv2.BORDER_REFLECT)
    f=cv2.GaussianBlur(cv2.dilate(m,np.ones((p,p))),(0,0),p/2.5).astype(np.float32)[...,None]/255
    return a,o,f,m
def b_caroba(c):# a cauda atrás parecia uma segunda nadadeira nas costas: some na água
    import cv2,numpy as np
    q=[((x-875)/5.385+140,y/5.385+330) for x,y in((1000,250),(1010,170),(1080,112),(1200,108),(1330,124),(1445,170),(1424,250),(1378,370),(1340,480),(1322,560),(1190,592),(1150,560),(1140,430),(1090,340),(1020,280))]
    a,o,f,m=_clona(c,'b_caroba',q,-92,2);co=np.zeros(m.shape,np.uint8);cv2.fillPoly(co,[np.array([((x-875)/5.385+140,y/5.385+330) for x,y in((1452,150),(1700,150),(1700,700),(1322,700),(1326,560),(1344,484),(1382,372),(1428,252))],np.float32).round().astype(np.int32)],255)
    f=f*(1-cv2.GaussianBlur(co,(0,0),.6).astype(np.float32)[...,None]/255);r=np.clip(a*(1-f)+o*f,0,255).astype(np.uint8);c.drawImageRect(skia.Image.fromarray(cv2.cvtColor(r,cv2.COLOR_BGR2RGBA)),skia.Rect.MakeWH(a.shape[1],a.shape[0]),skia.SamplingOptions(skia.CubicResampler.Mitchell()))
def m_grupo(c):# rabos a mais, saindo das patas da frente: ficam só os que estão deitados na mesa
    import cv2,numpy as np
    a=cv2.imread(B+'bruto/m_grupo.png').astype(np.float32);h,w=a.shape[:2];e=858/220.
    def pol(o,X,Q):return np.array([((x-o)/e+X,y/e+425) for x,y in Q],np.float32).round().astype(np.int32)
    def copia(q,dx,dy,b=.9):
        nonlocal a
        m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[q],255);r=cv2.warpAffine(a,np.float32([[1,0,-dx],[0,1,-dy]]),(w,h),borderMode=cv2.BORDER_REFLECT);f=cv2.GaussianBlur(m,(0,0),b).astype(np.float32)[...,None]/255;a=a*(1-f)+r*f
    def preto(q):
        nonlocal a
        m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[q],255);f=cv2.GaussianBlur(m,(0,0),.6).astype(np.float32)[...,None]/255;a=a*(1-f)+1*f
    copia(pol(0,110,[(150,98),(188,92),(212,132),(178,186),(120,186),(128,140)]),-24,0);preto(pol(0,110,[(116,192),(160,192),(160,318),(116,338)]))
    copia(pol(859,540,[(1366,100),(1440,90),(1456,200),(1452,280),(1420,380),(1350,470),(1282,540),(1262,520),(1330,430),(1380,330),(1392,210),(1362,150)]),27,0);copia(pol(859,540,[(1310,52),(1424,52),(1450,96),(1440,128),(1310,128),(1300,90)]),-93,0)
    copia(pol(1717,800,[(2028,112),(2062,96),(2092,130),(2098,188),(2028,188)]),22,0);preto(pol(1717,800,[(2030,193),(2090,193),(2090,300),(2075,360),(2045,392),(1992,356),(2046,320)]));copia(pol(1717,800,[(2000,362),(2076,372),(2082,400),(2040,452),(1990,420),(1986,380)]),19,10);preto(pol(1717,800,[(1940,500),(1988,428),(2032,456),(1990,500),(1956,528)]))
    c.drawImageRect(skia.Image.fromarray(cv2.cvtColor(np.clip(a,0,255).astype(np.uint8),cv2.COLOR_BGR2RGBA)),skia.Rect.MakeWH(w,h),skia.SamplingOptions(skia.CubicResampler.Mitchell()))
class Clone:
    """pinta por cima copiando de outro lugar da própria imagem (coordenadas 1024x576)"""
    def __init__(q,n,o=0,y0=0,x0=0,e=1.):
        import cv2,numpy as np
        q.v,q.np=cv2,np;q.a=cv2.imread(B+f'bruto/{n}.png').astype(np.float32);q.k=(o,x0,y0,e)
    def p(q,Q):o,x0,y0,e=q.k;return q.np.array([((x-o)/e+x0,y/e+y0) for x,y in Q],q.np.float32).round().astype(q.np.int32)
    def masc(q,Q,b):
        m=q.np.zeros(q.a.shape[:2],q.np.uint8);q.v.fillPoly(m,[q.p(Q)],255);return q.v.GaussianBlur(m,(0,0),b).astype(q.np.float32)[...,None]/255
    def copia(q,Q,dx,dy,b=.9):h,w=q.a.shape[:2];f=q.masc(Q,b);q.a=q.a*(1-f)+q.v.warpAffine(q.a,q.np.float32([[1,0,-dx],[0,1,-dy]]),(w,h),borderMode=q.v.BORDER_REFLECT)*f
    def cor(q,Q,rgb,b=.7):f=q.masc(Q,b);q.a=q.a*(1-f)+q.np.float32(rgb[::-1])*f
    def emenda(q,Q,dx,dy):# copia acertando a cor pela borda
        np,v=q.np,q.v;h,w=q.a.shape[:2];m=np.zeros((h,w),np.uint8);v.fillPoly(m,[q.p(Q)],255);x,y,L,A=v.boundingRect(m);u=np.clip(q.a,0,255).astype(np.uint8);r=v.warpAffine(u,np.float32([[1,0,-dx],[0,1,-dy]]),(w,h),borderMode=v.BORDER_REFLECT);q.a=v.seamlessClone(r,u,m,(x+L//2,y+A//2),v.NORMAL_CLONE).astype(np.float32)
    def poe(q,c):h,w=q.a.shape[:2];c.drawImageRect(skia.Image.fromarray(q.v.cvtColor(q.np.clip(q.a,0,255).astype(q.np.uint8),q.v.COLOR_BGR2RGBA)),skia.Rect.MakeWH(w,h),skia.SamplingOptions(skia.CubicResampler.Mitchell()))
def j_caminho(c):# a segunda bengala atravessava as costas
    q=Clone('j_caminho',413,220,420,2.8);q.copia([(684,66),(704,66),(752,146),(742,160),(716,128),(690,100)],14,-3);q.copia([(746,366),(766,362),(794,440),(788,454),(766,450),(744,400)],18,2);q.poe(c)
def m_trilha(c):# mancha verde na vaca
    q=Clone('m_trilha',615,200,540,3.086)
    for Q in([(876,384),(904,376),(928,392),(926,440),(902,462),(886,458)],[(960,392),(976,384),(986,420),(976,462),(960,456)]):q.cor(Q,(5,3,3),1.8)
    q.poe(c)
def m_parceiro(c):# borrão no capim
    q=Clone('m_parceiro',1294,220,500,3.77);q.copia([(2396,362),(2570,340),(2574,428),(2440,434),(2380,420)],0,17,1.6);q.poe(c)
def b_velho(c):# a rede do meio estava pendurada em nada
    p=skia.Path();p.moveTo(258,54);p.quadTo(500,130,741,54);m=skia.PathMeasure(p,False);L=m.getLength();s=0
    while m.getPosTan(s)[0].x()<581:s+=.5
    y=m.getPosTan(s)[0].y();v=skia.Path();v.moveTo(581,y);v.lineTo(581.5,186)
    for w,co in((5,(10,10,16)),(2.2,(92,96,120))):
        for z in(p,v):c.drawPath(z,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w,Color=skia.Color(*co)))
    c.drawCircle(581,y+1,4.6,P((10,10,16)));c.drawCircle(581,y+1,2.4,P((92,96,120)))
def b_rio(c):# rabo solto embaixo d'água
    q=Clone('b_rio',735,280,380,2.5);q.emenda([(862,560),(880,520),(930,492),(1010,478),(1130,474),(1280,478),(1360,508),(1404,560),(1390,592),(1240,600),(1000,600),(850,612),(836,585)],0,44);q.poe(c)
def f_encara(c):# sombra que parecia um segundo rabo
    q=Clone('f_encara',0,240,330,2.122);q.copia([(322,452),(340,444),(334,560),(262,560),(280,500),(298,470)],34,1);q.poe(c)
def g_papelada2(c):# a luminária não tinha haste
    a,b=(168.2,370),(183.5,103);t=lambda w,co,dx=0:c.drawLine(a[0]+dx,a[1],b[0]+dx,b[1],P(co,w))
    t(10.4,(10,8,6));t(6.6,(138,104,48));t(2,(236,206,128),-1.4);c.drawCircle(*b,9.6,P((10,8,6)));c.drawCircle(*b,7,P((138,104,48)));c.drawCircle(b[0]-1.6,b[1]-1.8,2.2,P((236,206,128)))
def j_vagao(c):# braço a mais e fumaça saindo do teto do vagão
    q=Clone('j_vagao',0,60,300,4.295);q.cor([(503,366),(530,350),(600,360),(720,375),(780,360),(860,415),(830,520),(700,500),(560,470),(500,440)],(253,248,219))
    q.k=(861,570,170,3.9);q.cor([(925,428),(1010,440),(1132,428),(1090,470),(1040,520),(1015,523),(925,513),(925,470)],(253,248,219));q.poe(c)
    bola=lambda L,co,w=0:[c.drawCircle(x,y,r+w,P(co)) for x,y,r in L]
    base=[(601,276,5),(608,279,5.5),(617,280,5.5),(626,281,5),(634,281,5)];bola(base,(20,14,8),1);bola(base,(178,140,102));bola([(x,y-3,r+1) for x,y,r in base],(190,150,110))
    f=[(868,341,6.5),(871,330,9),(866,316,12),(874,300,15),(866,281,18),(876,260,21),(884,238,23),(880,222,22)];tr=skia.Path()# a coluna passa por trás da nuvem
    for z in[(820,346),(820,232),(851,227.5),(866,222),(880,215),(893,207),(912,199),(940,200),(940,346)]:tr.lineTo(*z) if tr.countPoints() else tr.moveTo(*z)
    c.save();c.clipPath(tr,True);bola(f,(24,16,10),1.5);bola(f,(200,162,118));u=skia.Path()
    for x,y,r in f:u=skia.Op(u,skia.Path.Circle(x,y,r),skia.PathOp.kUnion_PathOp)
    c.clipPath(u,True);bola([(x-r*.3,y-r*.16,r*.93) for x,y,r in f],(243,209,157));c.restore()
    c.drawRect(skia.Rect.MakeLTRB(859,346,877,356),P((16,11,8)))
def j_olha(c):# fumaça saindo do teto do vagão: vira só uma nuvem
    q=Clone('j_olha',0,60,820,5.);q.cor([(138,597),(150,480),(163,396),(205,374),(230,383),(282,378),(303,398),(309,440),(306,478),(326,488),(300,508),(196,604),(176,609)],(253,243,212));q.poe(c)
def j_pernas(c):# o formão da esquerda tinha duas lâminas
    e=4.667;Q=[(488,222),(560,226),(700,262),(900,300),(1250,372),(1480,480),(1600,545),(1600,618),(1420,612),(1340,588),(1180,556),(1118,536),(1090,516),(980,452),(860,402),(700,328),(600,284),(560,280),(522,250)]
    q=Clone('j_pernas',0,390,210,e);np=q.np;f=q.masc(Q,.6);h,w=q.a.shape[:2];x=np.arange(w,dtype=np.float32)[None,:,None];u=np.clip((x-318)/220,0,1)
    r=np.random.default_rng(2).normal(0,1,(h,w));r=(r+q.v.GaussianBlur(r,(0,0),1.2)*3)[...,None]*2.2;q.a=q.a*(1-f)+(np.float32((92,154,202))*(1-u)+np.float32((72,124,170))*u+r)*f;q.poe(c)
    for x0,y0,x1,y1 in((640,262,900,284),(980,330,1190,342),(1130,420,1390,432),(1180,470,1290,476),(860,352,960,362),(1300,520,1560,528)):c.drawLine(x0/e+210,y0/e+390,x1/e+210,y1/e+390,P((22,14,8),1.1))
def j_sozinho(c):# o encosto do banco estava solto no ar
    q=skia.Path();q.addPoly([P2(135,337),P2(149,335),P2(158,402),P2(143,405)],True);c.drawPath(q,P((132,84,58)));k=skia.Path();k.addPoly([P2(143,337),P2(149,335),P2(158,402),P2(150,404)],True);c.drawPath(k,P((86,50,46)));c.drawPath(q,P((14,8,10),2.6))
    for a,b in((347,372),(380,396)):c.drawLine(139+(a-337)*.11,a,139+(b-337)*.11,b,P((20,12,12),.9))
def b_ganha(c):# o peixe tinha um segundo rabo
    e=4.115;q=Clone('b_ganha',0,230,90,e);np=q.np;f=q.masc([(418,432),(470,424),(500,404),(560,428),(628,484),(700,500),(748,512),(728,560),(768,624),(735,634),(650,586),(590,524),(510,482),(436,452)],.6);h,w=q.a.shape[:2]
    x=np.arange(w,dtype=np.float32)[None,:,None];u=np.clip((x-195)/80,0,1);r=np.random.default_rng(4).normal(0,2.,(h,w,1));q.a=q.a*(1-f)+(np.float32((166,198,40))*(1-u)+np.float32((166,183,32))*u+r)*f;q.poe(c)
    z=lambda x,y:(90+x/e,230+y/e);p=skia.Path();p.moveTo(*z(492,412));p.lineTo(*z(512,406));p.quadTo(*z(570,430),*z(636,484));p.lineTo(*z(612,484));p.quadTo(*z(560,446),*z(492,412));p.close();c.drawPath(p,P((74,150,104)))
    p=skia.Path();p.moveTo(*z(486,412));p.quadTo(*z(560,440),*z(622,486));p.quadTo(*z(680,502),*z(760,520));c.drawPath(p,P((6,8,10),2.6))
if __name__=='__main__':
    for n in A:
        os.path.exists(B+f'bruto/{n}.png') or shutil.copy(B+f'imagens/{n}.png',B+f'bruto/{n}.png');im,s,c=abre(n);globals()[n](c);fecha(n,im,s);print('ok',n)
