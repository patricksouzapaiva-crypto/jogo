"""capa.py ILUSTRACAO.png SAIDA.png [x y escala do personagem] — capa do episódio: ilustração única, letreiro de quadrinho e o personagem do canal apontando para quem olha."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','motor'))
from cenas import *;from cenas import _k
E=sys.argv[1];S=sys.argv[2];px,py,pe=(float(v) for v in sys.argv[3:6]) if len(sys.argv)>5 else (1640,1150,1.0)
from PIL import Image
im=Image.open(E).convert('RGB');k=max(W/im.width,H/im.height);im=im.resize((round(im.width*k),round(im.height*k)),3);x0=(im.width-W)//2;y0=0;a=np.asarray(im.crop((x0,y0,x0+W,y0+H)))
T=Tela();T.a[...,:3]=a;T.a[...,3]=255;c=T.c
# escurece o pé para o letreiro
g=skia.GradientShader.MakeLinear([P2(0,H*.55),P2(0,H)],[skia.Color(14,6,34,0),skia.Color(14,6,34,215)]);c.drawPaint(skia.Paint(Shader=g))
POSE=[(0,dict(NEUTRO,te='voce',mex=-78,mey=-30,mer=-10,cote=.4,vira=0,crot=4,luz=1,lampy=-95,boca=.7,abe=1.25,abd=1.25))]
desenha(c,Ator(4,POSE,semente=7)(2.),px,py,pe)
letreiro(c,'VOCÊ TEM UM?',720,985,300,rot=-4,t=9);vinheta(T.a,.35)
o=np.asarray(T.a)[...,2::-1];cv2.imwrite(S,cv2.resize(np.ascontiguousarray(o),(1280,720),interpolation=cv2.INTER_AREA))
