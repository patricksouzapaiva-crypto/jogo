"""Troca o filme da ilustração `raiox` (saiu com clavículas no lugar da bacia) por um fêmur só, desenhado e estourado de branco."""
import sys,os,cv2,numpy as np,skia
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../motor')
from mascote import une,oval,grosso,seg
O='/dev/shm/ep2/raiox0.png';P='/tmp/claude-0/outros/ep2-humanos/imagens/raiox.png';a=cv2.imread(O);W,H=954,1251
def masc(p):s=skia.Surface(W,H);c=s.getCanvas();c.clear(0xFF000000);c.drawPath(p,skia.Paint(AntiAlias=True,Color=0xFFFFFFFF));return s.toarray()[...,0].astype(np.float32)/255
haste=skia.Path();haste.moveTo(470,300);haste.cubicTo(486,520,486,760,474,1010);haste.lineTo(640,1010);haste.cubicTo(606,760,612,520,650,300);haste.close()
femur=une(haste,oval(372,214,92,92),grosso(seg((380,220),(560,330)),112),oval(626,300,64,84,14),oval(566,330,104,90),oval(478,1066,100,86),oval(640,1066,100,86),oval(560,1010,128,74))
m=cv2.GaussianBlur(masc(femur),(0,0),3);dentro=cv2.GaussianBlur(masc(une(grosso(seg((548,420),(552,900)),40))),(0,0),22)
carne=cv2.GaussianBlur(masc(une(grosso(seg((560,-80),(566,1400)),620))),(0,0),40);bacia=cv2.GaussianBlur(masc(une(grosso(seg((150,-60),(220,190),(330,250)),150),oval(300,250,150,140))),(0,0),7)*(1-cv2.GaussianBlur(masc(oval(372,214,108,108)),(0,0),4))
halo=cv2.GaussianBlur(m,(0,0),60);v=np.clip(.05+.15*carne+.34*bacia+m*.98-.10*dentro*m+.55*halo*(1-m),0,1);rg=np.random.default_rng(1);v=np.clip(v+cv2.GaussianBlur(rg.normal(0,1,v.shape).astype(np.float32),(0,0),2)*.02,0,1)
f=np.dstack([np.interp(v,(0,.3,.7,1),(22,120,240,255)),np.interp(v,(0,.3,.7,1),(10,78,214,255)),np.interp(v,(0,.3,.7,1),(4,40,170,255))]).astype(np.uint8)
M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),np.float32([[565,82],[876,45],[890,462],[572,450]]));s=(a.shape[1],a.shape[0]);g=cv2.warpPerspective(f,M,s,flags=cv2.INTER_AREA);k=cv2.warpPerspective(np.full((H,W),255,np.uint8),M,s)[...,None]/255.
cv2.imwrite(P,(a*(1-k)+g*k).astype(np.uint8))
