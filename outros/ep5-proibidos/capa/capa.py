"""capa.py ARTE.png SAIDA.png : o personagem caindo de pé em cima da ilha-vulcão, tentando frear no ar."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','motor'))
from pec5 import *
from PIL import Image
A,S=sys.argv[1:3];X,Y,Z=[float(v) for v in (sys.argv[3].split(',') if len(sys.argv)>3 else (1330,800,.84))]
if os.path.exists(A):a=np.asarray(Image.open(A).convert('RGB').resize((W,H),3)).astype(np.float32);a=np.clip(a+.5*(a-cv2.GaussianBlur(a,(0,0),2.2)),0,255)
else:a=np.full((H,W,3),(60,30,100),np.float32)
T=Tela();T.a[...,:3]=a;T.a[...,3]=255;c=T.c
c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(1000,0)],[skia.Color(10,4,26,170),skia.Color(10,4,26,0)])))
K=dict(NEUTRO,te='aberta',td='aberta',mex=-196,mey=-150,mer=-30,mdx=196,mdy=-160,mdr=30,cote=.5,cotd=-.5,vira=-.15,ox=-.1,oy=1,crot=-5,luz=1,lampy=-22,boca=1.5,abe=1.5,abd=1.5,se=-10,sd=-10,sae=24,sad=24,bigrot=5,tomba=-4,pex=-128,pey=-96,per=-18,pdx=120,pdy=8,pdr=20)
if os.environ.get('POSE'):K.update(eval(os.environ['POSE']))
desenha(c,ator('capa5',4,[(0,K)],semente=7)(2.),X,Y,Z,sombra=False)
# riscos de queda
for x,y0,y1 in((X-420,Y-760,Y-560),(X-345,Y-840,Y-690),(X+420,Y-760,Y-560),(X+345,Y-840,Y-690)):
    c.drawPath(seg((x,y0),(x,y1)),tin(ESC,1,26));c.drawPath(seg((x,y0),(x,y1)),tin(BRA,1,13))
def gota(x,y,r_,e):# suor saltando da testa
    q=skia.Path();q.moveTo(0,-34);q.cubicTo(8,-14,20,-2,20,14);q.cubicTo(20,40,-20,40,-20,14);q.cubicTo(-20,-2,-8,-14,0,-34);q.close();c.save();c.translate(x,y);c.rotate(r_);c.scale(e,e);c.drawPath(q,tin(ESC,1,16));c.drawPath(q,tin((120,214,255)));c.drawCircle(-6,14,5,tin(BRA));c.restore()
gota(X-250,Y-590,-58,1.25);gota(X-205,Y-660,-42,.9);gota(X+262,Y-570,58,1.25);gota(X+215,Y-650,40,.9)
letreiro(c,'NÃO',370,275,260,BRA,rot=-4,t=9);letreiro(c,'PISA!',470,560,350,rot=-4,t=9);vinheta(T.a,.24)
cv2.imwrite(S,cv2.resize(np.ascontiguousarray(np.asarray(T.a)[...,2::-1]),(1280,720),interpolation=cv2.INTER_AREA))
