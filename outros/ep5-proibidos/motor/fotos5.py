"""fotos5.py : fotos reais livres para a câmera (imagem + profundidade neutra)"""
import cv2,numpy as np
F='/tmp/claude-0/outros/ep5-proibidos/fotos/';C='/dev/shm/ep5/c/'
def g(n,o,rot=0,cor=1.,larg=2600,corta=None):
    a=cv2.imread(F+n+'.jpg');h,w=a.shape[:2]
    if corta:x0,y0,x1,y1=corta;a=a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
    a=cv2.resize(a,(larg,round(larg*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_LANCZOS4).astype(np.float32);m=a.mean(2,keepdims=True);a=((m+(a-m)*cor-118)*1.12+124).clip(0,255).astype(np.uint8)
    np.save(C+o+'.npy',np.ascontiguousarray(a[...,::-1]));np.save(C+o+'.d.npy',np.full((a.shape[0]//3,a.shape[1]//3),.5,np.float32));print(o,a.shape)
g('oki_aerea','oki',cor=1.25);g('oki_koya','okimar',cor=1.1,corta=(0,.06,1,.9))
