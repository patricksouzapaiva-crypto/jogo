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
if __name__=='__main__':
    for n in sys.argv[1:]:
        im,s,c=abre(n);globals()[n](c);fecha(n,im,s);print(n)
