"""capa.py ARTE.png SAIDA.png [--final] : o babuíno com a carteira assinada, os colegas atrás e CONTRATADO!"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','motor'))
from aux7 import *
A,S=sys.argv[1:3];E=W/1024
a=cv2.imread(A)[:,:,::-1].copy()
for x0,y0,x1,y1 in((262,370,372,512),(610,410,770,520)):# pelo do pulso esverdeado -> marrom da mão
    r=a[y0:y1,x0:x1];h=cv2.cvtColor(r,cv2.COLOR_RGB2HSV);m=cv2.GaussianBlur(((h[...,0]>20)&(h[...,0]<48)&(h[...,1]>40)&(h[...,2]<215)).astype(np.float32),(0,0),.8)[...,None];g=r.mean(2,keepdims=True);r[:]=np.clip(r*(1-m)+g*np.float32((1.12,.96,.82))*m,0,255)
a=a.astype(np.float32);Z=1.10;a=cv2.resize(a,(round(W*Z),round(W*Z*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_CUBIC);OX,OY=round(W*(Z-1)*.50),round(H*(Z-1))-10;a=a[OY:OY+H,OX:OX+W];a=np.clip(a+.45*(a-cv2.GaussianBlur(a,(0,0),2.2)),0,255)
T=Tela();T.a[...,:3]=a;T.a[...,3]=255;c=T.c
# coordenadas da arte (1024x576)
c.save();c.translate(-OX,-OY);c.scale(E*Z,E*Z)
q=skia.Path();q.addPoly([P2(*p) for p in((768.5,243.5),(773,245),(786,243.5),(795,241),(794,246),(789,253),(781,257),(772,256),(767,253))],True);c.drawPath(q,tin((116,18,30)));q=skia.Path();q.moveTo(766,253);q.quadTo(775,249,786,252);q.quadTo(781,258,768,256.5);q.close();c.drawPath(q,tin((226,84,84)))# presas do castor
c.save();c.translate(371,300);c.rotate(-7);f=_f('Oswald',9.5) if 0 else None
for tx,y,z in(('CARTEIRA',-22,17),('DE',-8,9),('TRABALHO',8,16)):lento(c,tx,0,y,z) if 0 else letreiro(c,tx,0,y,z,(255,226,120),cor2=(255,226,120),borda=(16,50,96),rot=0,t=9,fundo=None)
c.restore();c.restore()
letreiro(c,'CONTRATADO!',W/2,1030,270,rot=-3,t=9)
vinheta(T.a,.18)
o=np.ascontiguousarray(np.asarray(T.a)[...,2::-1]);cv2.imwrite(S,o if '--final' in sys.argv else cv2.resize(o,(1280,720),interpolation=cv2.INTER_AREA))
