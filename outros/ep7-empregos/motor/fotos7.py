"""fotos7.py : fotos reais do ep. 7 para a câmera (imagem R,G,B + profundidade neutra)"""
import cv2,numpy as np
F='/tmp/claude-0/outros/ep7-empregos/fotos/';C='/dev/shm/ep7/c/'
def f(n,o,corta=None,larg=2600,cont=1.,cor=1.,nit=.25,ruido=0):
    a=cv2.imread(F+n)[...,::-1].astype(np.float32);h,w=a.shape[:2]
    if corta:x0,y0,x1,y1=corta;a=a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
    if ruido:a=cv2.fastNlMeansDenoisingColored(np.ascontiguousarray(a.astype(np.uint8)),None,ruido,ruido,5,15).astype(np.float32)
    h,w=a.shape[:2];a=cv2.resize(a,(larg,round(larg*h/w)),interpolation=cv2.INTER_LANCZOS4);m=a.mean(2,keepdims=True);a=(m+(a-m)*cor-118)*cont+118;s=max(1.5,larg/w*.9);a=cv2.addWeighted(a,1+nit,cv2.GaussianBlur(a,(0,0),s),-nit,0).clip(0,255).astype(np.uint8)
    np.save(C+o+'.npy',np.ascontiguousarray(a));np.save(C+o+'.d.npy',np.full((a.shape[0]//3,a.shape[1]//3),.5,np.float32));print(o,a.shape)
if __name__=='__main__':
    f('jackt.jpg','jack',larg=2600,ruido=6,nit=.45);f('felicia0.jpg','felicia',corta=(.02,.01,.93,.965),larg=1300,ruido=4,nit=.6)
