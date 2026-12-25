"""mao.py: na ilustração da capa, a mão que sai da água perde a luva (recolorida pela luz do próprio desenho) e a marca do punho."""
import cv2,numpy as np
D='/tmp/claude-0/outros/ep3-sobreviveria/imagens/';a=cv2.imread(D+'capaa.png');c=cv2.resize(a[170:500,20:560],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC).astype(np.float32)
M=[(622,440),(640,462),(672,440),(700,392),(748,300),(800,216),(838,172),(880,152),(930,158),(985,172),(1040,186),(1062,186),(1046,204),(1080,240),(1130,285),(1168,318),(1182,350),(1230,372),(1285,395),(1292,430),(1278,470),(1240,498),(1180,504),(1110,510),(1068,545),(1010,585),(985,640),(960,700),(905,752),(850,765),(800,740),(742,716),(700,700),(665,640),(640,570),(618,500)]
F=lambda L,b:cv2.fillPoly(np.zeros(c.shape[:2],np.uint8),[np.array(L,np.int32)],b)
k=F(M,255);N=F([(1172,374),(1280,374),(1294,430),(1270,482),(1172,482)],255)
g=c.max(2);t=np.clip(g/175,0,1)[...,None];A,B,C=np.array([6,6,8.]),np.array([48,66,122.]),np.array([100,142,208.])
r=np.where(t<.45,A*(1-t/.45)+B*(t/.45),B*(1-(t-.45)/.55)+C*((t-.45)/.55))
un=cv2.erode(N,np.ones((3,3)));m=cv2.GaussianBlur(np.where(un>0,0,k).astype(np.uint8),(0,0),2)[...,None]/255.;o=(c*(1-m)+r*m).astype(np.uint8)
p=F([(606,474),(640,464),(672,460),(690,520),(708,590),(742,655),(722,690),(684,668),(650,625),(624,570),(610,515)],255);q=cv2.GaussianBlur(p,(0,0),4)[...,None]/255.
e=np.array([72,104,172.]);d=np.array([44,66,124.]);x=np.clip((np.arange(c.shape[1])-606)/110,0,1)[None,:,None];y=np.clip((np.arange(c.shape[0])-470)/210,0,1)[:,None,None];pele=(e*(1-x)+d*x)*(1.06-.42*y)
o=(o*(1-q)+pele*q).astype(np.uint8)
for L in([(640,512),(664,520),(688,536)],[(662,560),(690,572),(712,592)],[(630,540),(650,552)],[(690,618),(716,632),(738,652)],[(676,486),(700,498)],[(655,596),(676,612)]):cv2.polylines(o,[np.array(L,np.int32)],False,(12,14,26),4,cv2.LINE_AA)
a[170:500,20:560]=cv2.resize(o,(540,330),interpolation=cv2.INTER_AREA);cv2.imwrite(D+'capa_mao.png',a);cv2.imwrite('/dev/shm/z.png',o[380:780,480:1340])
