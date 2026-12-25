"""capa.py SAIDA.png [arte] : o lóris fofo de braços erguidos, a mão chegando, o letreiro e o personagem desesperado."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','motor'))
from pecas5 import *
from PIL import Image
S=sys.argv[1];a=np.asarray(Image.open(sys.argv[2] if len(sys.argv)>2 else '/dev/shm/ep4/s/capa_ext.png').convert('RGB').resize((W,H),3)).astype(np.float32)
u=a.astype(np.uint8);k=np.zeros((H,W),np.uint8);cv2.circle(k,(1270,1002),24,255,-1);a=cv2.inpaint(u,k,7,cv2.INPAINT_TELEA).astype(np.float32);a=np.clip(a+.55*(a-cv2.GaussianBlur(a,(0,0),2.2)),0,255)
T=Tela();T.a[...,:3]=a[...,::-1] if os.environ.get('BGR') else a;T.a[...,3]=255;c=T.c
g=skia.GradientShader.MakeLinear([P2(0,0),P2(900,0)],[skia.Color(10,4,26,150),skia.Color(10,4,26,0)]);c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=g))
halo(c,430,860,430,(255,214,90),.26)
P=[(0,dict(NEUTRO,te='aberta',td='aberta',mex=-104,mey=-176,mer=-22,mdx=175,mdy=-60,mdr=64,cote=.5,cotd=-.3,vira=.75,ox=.9,oy=-.15,crot=-7,luz=1,lampy=-6,boca=1,abe=1.4,abd=1.4,se=-22,sd=-22,tomba=5))]
desenha(c,ator('capa',4,P,semente=7)(2.),400,1340,.92)
letreiro(c,'NÃO',330,206,205,BRA,rot=-4,t=9);letreiro(c,'ENCOSTA!',462,412,236,rot=-4,t=9);vinheta(T.a,.26)
o=np.asarray(T.a)[...,2::-1];cv2.imwrite(S,cv2.resize(np.ascontiguousarray(o),(1280,720),interpolation=cv2.INTER_AREA))
