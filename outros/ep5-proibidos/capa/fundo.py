"""fundo.py ILHA.png SAIDA.png : céu com sol gigante, raios e retícula + mar e ilha-vulcão da ilustração (1280x720, em 2x)."""
import sys,cv2,numpy as np
c=cv2.imread(sys.argv[1]);S=2;c=cv2.resize(c,None,fx=S,fy=S,interpolation=cv2.INTER_LANCZOS4);W,H=1280*S,720*S;OX,OY=236*S,240*S;HZ=268*S
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);k=(yy/H)[...,None];o=np.array([74,16,46],np.float32)*(1-k)+np.array([150,40,120],np.float32)*k
CX,CY,R=(720*S+OX),335*S,300*S;d=np.hypot(xx-CX,yy-CY);an=np.arctan2(yy-CY,xx-CX)
raio=(np.sin(an*12)>0).astype(np.float32)*np.clip(1.5-d/(900*S),0,1)*.16;o=o*(1-raio[...,None])+np.array([150,60,210],np.float32)*raio[...,None]
g=np.exp(-np.clip(d-R,0,None)/(95*S))*.75;o=o*(1-g[...,None])+np.array([40,190,255],np.float32)*g[...,None]
# retícula na borda do brilho
p=13*S;ret=(np.hypot((xx+yy)%p-p/2,(xx-yy)%p-p/2)<p*.42*np.clip(1-(d-R)/(230*S),0,1))&(d>R);o[ret]=o[ret]*.45+np.array([40,200,255],np.float32)*.55
m=np.clip((R-d)/2+.5,0,1)[...,None];so=np.array([60,232,255],np.float32)*(1-k*.55)+np.array([20,150,255],np.float32)*k*.55;o=o*(1-m)+so*m
bd=np.clip(5*S-np.abs(d-R),0,1)[...,None];o=o*(1-bd)+np.array([32,12,16],np.float32)*bd
# mar + ilha
e=cv2.warpAffine(c[:,4:330*S],np.float32([[1,0,40*S],[0,1,7*S]]),(OX+300*S,c.shape[0]),borderMode=cv2.BORDER_REFLECT_101);c2=c[:,4:-4];a=cv2.copyMakeBorder(c2,0,0,OX+4,max(0,W-OX-4-c2.shape[1]),cv2.BORDER_REPLICATE)[:, :W];u=np.clip((np.arange(e.shape[1])-OX)/(120*S),0,1)[None,:,None];a[:,:e.shape[1]]=(e*(1-u)+a[:,:e.shape[1]]*u).astype(np.uint8);a=a[:H-OY];M=np.zeros(a.shape[:2],np.uint8);M[HZ:]=1
t=a[:HZ];h=cv2.cvtColor(t,cv2.COLOR_BGR2HSV);x0,x1=606*S+OX,850*S+OX;sol=(h[...,0]>24)&(h[...,0]<34)&(h[...,1]>150)&(h[...,2]>215)
roi=np.zeros(t.shape[:2],np.uint8);roi[200*S:,x0:x1]=1;esc=((h[...,2]<120)&(roi>0)).astype(np.uint8);q,_=cv2.findContours(cv2.morphologyEx(np.vstack([esc,np.ones((4,esc.shape[1]),np.uint8)*(roi[-1:]>0)]),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
v=np.zeros((HZ+4,t.shape[1]),np.uint8);cv2.drawContours(v,[max(q,key=cv2.contourArea)],-1,1,-1);M[:HZ]=v[:HZ]
a=a.astype(np.float32);dx=np.abs(np.arange(W)-CX)/(520*S);lz=np.clip(1-dx,0,1)[None,:,None]*np.clip(1-(np.arange(a.shape[0])-HZ)/(330*S),0,1)[:,None,None]*(np.arange(a.shape[0])>=HZ)[:,None,None]
mar=(a.max(2)>25)[...,None]*(a[...,0]>a[...,2]*.9)[...,None];a=np.where(mar,a*1.35+np.array([20,90,150])*lz*.8,a)
M=cv2.GaussianBlur(M.astype(np.float32),(0,0),1)[...,None];o[OY:]=o[OY:]*(1-M)+a*M;cv2.imwrite(sys.argv[2],np.clip(o,0,255).astype(np.uint8))
