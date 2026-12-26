"""fotos6.py : fotos reais do ep. 6 para a câmera (imagem R,G,B + profundidade neutra)"""
import cv2,numpy as np
F='/tmp/claude-0/outros/ep6-presos/real/';C='/dev/shm/ep6/c/'
def f(n,o,corta=None,larg=2600,cont=1.,cor=1.,nit=.25,ruido=0):
    a=cv2.imread(F+n)[...,::-1].astype(np.float32);h,w=a.shape[:2]
    if corta:x0,y0,x1,y1=corta;a=a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
    if ruido:a=cv2.fastNlMeansDenoisingColored(a.astype(np.uint8).copy(),None,ruido,ruido,5,15).astype(np.float32)
    h,w=a.shape[:2];a=cv2.resize(a,(larg,round(larg*h/w)),interpolation=cv2.INTER_LANCZOS4);m=a.mean(2,keepdims=True);a=(m+(a-m)*cor-118)*cont+118;s=max(1.5,larg/w*.9);a=cv2.addWeighted(a,1+nit,cv2.GaussianBlur(a,(0,0),s),-nit,0).clip(0,255).astype(np.uint8)
    np.save(C+o+'.npy',np.ascontiguousarray(a));np.save(C+o+'.d.npy',np.full((a.shape[0]//3,a.shape[1]//3),.5,np.float32));print(o,a.shape)
if __name__=='__main__':
    f('gato.png','gato',larg=2400,nit=.5);f('serras.png','serras',larg=2400,nit=.5)
    f('mn2.jpg','mn2',larg=2400,nit=.4);f('mn3.jpg','mn3',larg=1400,nit=.5)
    for n in('lorocasal','loroasas','lorovoa','lororosto','lorodupla','logalho'):f(n+'.jpg',n,cont=1.04,cor=1.06)
    f('i575464078.jpg','formfoto',nit=.35);f('i615899455.jpg','formfolha',nit=.3);f('i474060144.jpg','ursaflor')
