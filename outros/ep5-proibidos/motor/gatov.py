"""gatov.py : o gato laranja vira o gato verde (mesma imagem, mesma profundidade) e ganha brilho em volta."""
import numpy as np,cv2,shutil
C='/dev/shm/ep5/c/';a=np.load(C+'n_gato.npy');h=cv2.cvtColor(a,cv2.COLOR_RGB2HSV);m=((h[...,0]>4)&(h[...,0]<34)&(h[...,1]>70)&(h[...,2]>50)).astype(np.uint8)
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)));n,l,s,_=cv2.connectedComponentsWithStats(m);m=(l==1+s[1:,4].argmax()).astype(np.uint8)
co,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);f=np.zeros_like(m);cv2.drawContours(f,co,-1,1,-1);f=cv2.dilate(f,np.ones((5,5)))
q=h.astype(np.float32);q[...,0]=np.where(q[...,0]>120,4,q[...,0]);v=q.copy();v[...,0]=58+(q[...,0]-18)*.6;v[...,1]=np.clip(np.maximum(q[...,1]*.95,95),0,235);v[...,2]=np.clip(q[...,2]*1.02,0,255)
H,W=m.shape;ol=np.zeros_like(m);e=W/1024
for x,y in((462,123),(524.5,123)):cv2.ellipse(ol,(int(x*e),int(y*e)),(int(13.5*e),int(13.5*e)),0,0,360,1,-1)
v[ol>0]=q[ol>0];g=cv2.cvtColor(np.clip(v,0,255).astype(np.uint8),cv2.COLOR_HSV2RGB).astype(np.float32)
M=cv2.GaussianBlur(f.astype(np.float32),(0,0),1.5)[...,None];p=cv2.resize(f.astype(np.float32),(W//8,H//8),interpolation=cv2.INTER_AREA);b=cv2.resize(cv2.GaussianBlur(p,(0,0),16),(W,H))[...,None];b2=cv2.resize(cv2.GaussianBlur(p,(0,0),42),(W,H))[...,None]
base=a.astype(np.float32);base=255-(255-base)*(1-np.clip(b*.75+b2*.55,0,1)*np.array([70,255,60])/255*.62);o=base*(1-M)+g*M
np.save(C+'n_gatov.npy',o.clip(0,255).astype(np.uint8));shutil.copy(C+'n_gato.d.npy',C+'n_gatov.d.npy')
