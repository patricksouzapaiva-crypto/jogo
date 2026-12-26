"""capa.py ARTE.npy SAIDA.png : fila de suspeitos; o papagaio segura a placa PRESO! e entrega o crime no balão."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','motor'))
from aux6 import *
A,S=sys.argv[1:3];E=1.25
a=cv2.resize(np.load(A),(1536,864),interpolation=cv2.INTER_AREA);a=a.astype(np.float32)
# a faixa preta do alto vira parede da delegacia (mesma textura das faixas de baixo)
t=a[146:200].copy();x0,x1=640,900
for i in range(t.shape[0]):
    e,d=t[i,x0-60:x0].mean(0),t[i,x1:x1+60].mean(0)
    for x in range(x0,x1):u=(x-x0)/(x1-x0);t[i,x]=e*(1-u)+d*u+(t[i,x0-1-(x-x0)%200]-t[i,x0-200:x0].mean(0))*(1-u)*.9
    t[i,x0-14:x1+14]=cv2.GaussianBlur(t[i:i+1],(9,1),0)[0,x0-14:x1+14]
b=a.copy();f=np.zeros((142,1536,3),np.float32);f[84:138]=t;f[18:72]=t[::-1];f[0:6]=t[:6];f[6:18]=t[20:32];f[72:84]=t[20:32]
for y in(10,78):f[y-2:y+3]=(6,4,8)
f[138:142]=(6,4,8)
esc=(a[:142].max(2)<26);m=esc.astype(np.uint8);n,lb=cv2.connectedComponents(m);m=(lb==lb[5,5]);m[:,:]=m;k=cv2.dilate(m.astype(np.uint8),np.ones((3,3)))>0
# guarda um contorno preto em volta da cabeça do papagaio
cab=(~m)&(np.arange(142)[:,None]>100)&(np.arange(142)[:,None]<136)&(np.arange(1536)[None]>670)&(np.arange(1536)[None]<880);c2=cv2.dilate(cab.astype(np.uint8),cv2.getStructuringElement(2,(9,9)))>0
w=(~c2);b[:142][w]=f[w];lin=c2&m;b[:142][lin]=(6,4,8)
a=cv2.resize(b,(W,H),interpolation=cv2.INTER_CUBIC);a=np.clip(a+.4*(a-cv2.GaussianBlur(a,(0,0),2.)),0,255)
T=Tela();T.a[...,:3]=a;T.a[...,3]=255;c=T.c
def P(x,y):return x*E,y*E
# focinho de urso (o da ilustração parecia de vaca)
c.save();c.scale(E,E);c.translate(1170,388);c.rotate(-3)
c.drawPath(oval(0,8,66,58),tin((112,46,32)));q=oval(-1,10,57,50);c.drawPath(q,tin((214,160,112)));c.save();c.clipPath(q,True);c.drawPath(oval(24,34,50,40),tin((178,112,84),.75));c.restore();c.drawPath(q,tin(ESC,1,4))
q=skia.Path();q.moveTo(-36,-26);q.cubicTo(-30,-44,26,-44,33,-26);q.cubicTo(34,-6,12,6,-1,8);q.cubicTo(-14,6,-37,-6,-36,-26);q.close();c.drawPath(q,tin((30,20,30)));c.drawPath(q,tin(ESC,1,3));c.drawPath(oval(-10,-30,16,5),tin((150,140,170),.85))
for l in(-1,1):c.drawPath(oval(l*17-1,-15,7,5),tin((4,2,6)))
q=skia.Path();q.moveTo(-1,8);q.lineTo(-1,24);q.moveTo(-34,42);q.cubicTo(-24,24,20,24,31,42);c.drawPath(q,tin(ESC,1,5))
for x,y in((-34,8),(-28,18),(-38,20),(30,8),(24,18),(35,20)):c.drawCircle(x,y,2.1,tin(ESC))
c.restore()
# brincos amarelos e estrela da vaca (como a Penka)
c.save();c.scale(E,E)
for x,y,g_ in((1246,452,8),(1478,438,-10)):
    c.save();c.translate(x,y);c.rotate(g_);q=skia.Path();q.addPoly([P2(-15,-12),P2(0,-22),P2(15,-12),P2(15,24),P2(-15,24)],True);c.drawPath(q,tin((255,208,24)));c.drawPath(q,tin(ESC,1,5));c.drawCircle(0,-11,3,tin(ESC));c.restore()
q=skia.Path();q.addPoly([P2(1356,378),P2(1366,398),P2(1376,404),P2(1364,416),P2(1356,446),P2(1346,418),P2(1332,406),P2(1345,398)],True);c.drawPath(q,tin((250,240,228)));c.drawPath(q,tin(ESC,1,3));c.restore()
# placa
letreiro(c,'PRESO!',949,868,212,rot=-3,t=9);letreiro(c,'CRIME: FALAR',949,1010,92,BRA,cor2=BRA,rot=0,t=9,fundo=None)
# balão
c.save();q=skia.Path();q.addRoundRect(skia.Rect.MakeLTRB(46,36,756,424),70,70);r_=skia.Path();r_.addPoly([P2(610,380),P2(905,425),P2(720,270)],True);q=skia.Op(q,r_,skia.PathOp.kUnion_PathOp);c.save();c.translate(12,14);c.drawPath(q,tin(ESC,.55));c.restore();c.drawPath(q,tin(BRA));c.drawPath(q,tin(ESC,1,13));c.restore()
for tx,y,z in(('POLÍCIA!',402,188),('MAMÃE,',222,164)):
    k=(214,28,48) if 'POL' in tx else ESC;letreiro(c,tx,394,y,z,k,cor2=k,borda=BRA,rot=0,t=9,fundo=None)
vinheta(T.a,.2)
cv2.imwrite(S,cv2.resize(np.ascontiguousarray(np.asarray(T.a)[...,2::-1]),(1280,720),interpolation=cv2.INTER_AREA) if '--final' not in sys.argv else np.ascontiguousarray(np.asarray(T.a)[...,2::-1]))
