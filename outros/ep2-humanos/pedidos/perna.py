"""perna.py ENTRADA SAIDA — a terceira pessoa do grupo saiu sem a perna esquerda: copia a direita dela, deslocada, com o contorno."""
import sys,numpy as np,cv2
a=cv2.imread(sys.argv[1]);x0,y0,w,h=560,150,360,410;z=cv2.resize(a[y0:y0+h,x0:x0+w],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)
P=np.array([(148,835),(175,800),(230,770),(330,800),(395,880),(300,925),(283,960),(278,1165),(296,1225),(300,1290),(262,1318),(130,1352),(84,1332),(92,1290),(188,1195),(200,1168),(132,1156)])
m=np.zeros(z.shape[:2],np.uint8);cv2.fillPoly(m,[P],255);dx,dy=262,42;M=np.float32([[1,0,dx],[0,1,dy]]);L=cv2.warpAffine(z,M,(z.shape[1],z.shape[0]));lm=cv2.GaussianBlur(cv2.warpAffine(m,M,(z.shape[1],z.shape[0])),(0,0),1.6)
k=lm[...,None]/255.;o=z*(1-k)+L*k*.94
a[y0:y0+h,x0:x0+w]=cv2.resize(o,(w,h),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8);cv2.imwrite(sys.argv[2],a);cv2.imwrite('/dev/shm/ep2/fl/v1.png',cv2.resize(a[y0:y0+h,x0:x0+w],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC))
