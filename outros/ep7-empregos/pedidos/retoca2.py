"""retoca2.py [nome...] : consertos à mão nas ilustrações do episódio completo (bruto/NOME.png -> imagens/NOME.png)"""
import sys,os,shutil;sys.argv,A=[sys.argv[0]],sys.argv[1:]
from retoca import abre,fecha,P,_pol,B,skia
import math
P2=skia.Point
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
if __name__=='__main__':
    for n in A:
        os.path.exists(B+f'bruto/{n}.png') or shutil.copy(B+f'imagens/{n}.png',B+f'bruto/{n}.png');im,s,c=abre(n);globals()[n](c);fecha(n,im,s);print('ok',n)
