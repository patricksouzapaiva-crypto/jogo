"""capa.py SAIDA.png: a mão que sai da água, o susto do mergulhador, o letreiro e o personagem meio dentro da água."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','motor'))
from cenas import *;from mais import *
from PIL import Image
S=sys.argv[1];a=np.asarray(Image.open('/dev/shm/capa4.png').convert('RGB').resize((W,H),3)).copy()
T=Tela();T.a[...,:3]=a;T.a[...,3]=255;c=T.c
halo(c,560,560,520,(255,226,120),.30)
# personagem: assustado, água na altura do peito
X,Y,E_=1040,1212,.60;AG=1010
POSE=[(0,dict(NEUTRO,te='aberta',td='aberta',mex=-120,mey=-120,mer=-14,mdx=120,mdy=-120,mdr=14,cote=.5,cotd=-.5,vira=-.45,ox=-.75,oy=-.35,crot=-6,luz=1,lampy=-64,boca=1,abe=1.4,abd=1.4,se=-20,sd=-20))]
c.save();c.clipRect(skia.Rect.MakeLTRB(0,0,W,AG));desenha(c,Ator(4,POSE,semente=7)(2.),X,Y,E_);c.restore()
for i,(rx,al,w) in enumerate(((150,1,9),(215,.8,6),(290,.55,5))):
    r_=skia.Rect.MakeLTRB(X-rx,AG-rx*.16,X+rx,AG+rx*.16);c.drawArc(r_,8,164,False,tin((150,215,245),al,w))
c.drawLine(X-120,AG+2,X+120,AG+2,tin((225,245,255),.95,8))
letreiro(c,'VIVO!',420,446,280,rot=-4,t=9);letreiro(c,'ELE ESTÁ',430,192,176,BRA,rot=-4,t=9);vinheta(T.a,.28)
o=np.asarray(T.a)[...,2::-1];cv2.imwrite(S,cv2.resize(np.ascontiguousarray(o),(1280,720),interpolation=cv2.INTER_AREA))
