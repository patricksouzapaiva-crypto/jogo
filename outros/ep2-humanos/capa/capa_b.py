"""capa_b.py ILUSTRACAO.png SAIDA.png — opção B: os heróis com rosto, letreiro embaixo e o personagem no canto apontando para o rapaz."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','motor'))
from cenas import *
from PIL import Image
E,S=sys.argv[1:3];a=np.asarray(Image.open(E).convert('RGB').resize((W,H),3)).copy()
T=Tela();T.a[...,:3]=a;T.a[...,3]=255;c=T.c
c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,H*.62),P2(0,H)],[skia.Color(14,6,34,0),skia.Color(14,6,34,215)])))
POSE=[(0,dict(NEUTRO,te='aponta',mex=-178,mey=-62,mer=-66,cote=.4,vira=-.5,ox=-.5,oy=.1,crot=-5,luz=1,lampy=-40,boca=.7,abe=1.25,abd=1.25,se=-14,sd=-14))]
desenha(c,Ator(4,POSE,semente=7)(2.),1712,1128,.58)
letreiro(c,'VOCÊ TEM UM?',750,H-38,252,rot=-2,t=9);vinheta(T.a,.3)
o=np.asarray(T.a)[...,2::-1];cv2.imwrite(S,cv2.resize(np.ascontiguousarray(o),(1280,720),interpolation=cv2.INTER_AREA))
