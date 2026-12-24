"""capa.py ILUSTRACAO.png SAIDA.png — capa do episódio: ilustração única, contorno de luz nas silhuetas, '?' no emblema, personagem do canal apontando e letreiro."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','motor'))
from cenas import *;from cenas import _k
from PIL import Image
E,S=sys.argv[1:3];im=Image.open(E).convert('RGB').resize((W,H),3);a=np.asarray(im).copy()
# contorno de luz: só nas grandes áreas pretas (as silhuetas), do lado do céu
pre=(a.max(2)<26).astype(np.uint8);g=cv2.morphologyEx(pre,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(61,61)));g=cv2.dilate(g,np.ones((15,15)))&pre
ceu=((a[...,2].astype(int)>a[...,1]+45)&(a[...,2]>110)).astype(np.uint8);ceu=cv2.morphologyEx(ceu,cv2.MORPH_OPEN,np.ones((45,45)));ceu[:, :int(W*.41)]=0;ceu[int(H*.62):]=0
perto=cv2.dilate(ceu,cv2.getStructuringElement(2,(19,19)));lin=cv2.GaussianBlur((g&perto).astype(np.float32),(0,0),1.4)[...,None];a=(a*(1-lin)+np.float32([255,206,30])*lin).astype(np.uint8)
br=cv2.GaussianBlur((g&perto).astype(np.float32),(0,0),22)[...,None]*1.3;a=np.clip(a+np.float32([255,170,40])*br*.5*(1-g[...,None]*.75),0,255).astype(np.uint8)
T=Tela();T.a[...,:3]=a;T.a[...,3]=255;c=T.c
sh=skia.GradientShader.MakeLinear([P2(0,H*.62),P2(0,H)],[skia.Color(14,6,34,0),skia.Color(14,6,34,225)]);c.drawPaint(skia.Paint(Shader=sh))
letreiro(c,'?',1286,800,205,cor=ESC,cor2=ESC,borda=(255,226,70),fundo=None,rot=0,t=9)
POSE=[(0,dict(NEUTRO,td='aponta',mdx=178,mdy=-62,mdr=66,cotd=.4,vira=.5,ox=.5,oy=.1,crot=5,luz=1,lampy=-95,boca=.7,abe=1.25,abd=1.25,se=-14,sd=-14))]
desenha(c,Ator(4,POSE,semente=7)(2.),400,1090,1.02)
letreiro(c,'VOCÊ TEM UM?',W/2,H-38,262,rot=-2,t=9);vinheta(T.a,.3)
o=np.asarray(T.a)[...,2::-1];cv2.imwrite(S,cv2.resize(np.ascontiguousarray(o),(1280,720),interpolation=cv2.INTER_AREA))
