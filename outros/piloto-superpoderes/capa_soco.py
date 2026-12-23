"""Capa da tamarutaca boxeadora, só com fotos reais: ela de luva, quebrando o vidro do aquário. capa_soco.py saida.png
Fotos em /dev/shm/capa3 (ver LEIA.md), recortadas por recorta_soco.py."""
import sys,cv2,numpy as np
import capa_foto as c
from capa_foto import G,sm,ruido,cola,texto,final,tinge,seta,W,H
D='/dev/shm/capa3/'
def png(n,sg=0):
    a=cv2.imread(D+n+'.png',-1)
    if sg:al=G((a[...,3]>127).astype(np.float32),sg);a[...,3]=np.clip((al-.5)*sg*1.1+.35,0,1)*255
    if n=='L1':q=a[960:1080,340:470,:3].astype(np.float32);k=(q[...,2]<2.0*q[...,1]+25)[...,None];a[960:1080,340:470,:3]=np.where(cv2.dilate(k.astype(np.uint8),np.ones((13,13)))[...,None]>0,q*np.array([.10,.10,.30],np.float32),q).astype(np.uint8)
    return a
def coloca(im,px,py,cx,cy,e,ang=0):
    """Põe a imagem na tela com o ponto (px,py) dela em (cx,cy)."""
    M=cv2.getRotationMatrix2D((px,py),ang,e);M[:,2]+=[cx-px,cy-py];return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC if e>1 else cv2.INTER_AREA)
def tela(b,m,cor=(255,250,240)):m=np.clip(m,0,1)[...,None];return 255-(255-b)*(1-m*np.array(cor,np.float32)/255)
def fundo(cx,cy):
    Y,X=np.mgrid[0:H,0:W].astype(np.float32);v=(Y/H)[...,None];f=np.array([236,176,34],np.float32)*(1-v)+np.array([96,40,2],np.float32)*v
    r=cv2.resize(cv2.imread(D+'o/091.jpg')[500:1536],(W,int(W*1036/2048))).astype(np.float32)[-H:];r=G(r,16);g=r.mean(-1,keepdims=True);q=np.zeros((H,W,1),np.float32);n=r.shape[0];rr=np.zeros_like(f);rr[H-n:]=g*np.array([1.5,1.0,.42],np.float32)
    q[...,0]=sm(H*.62,H*1.0,Y)*.75;f=f*(1-q)+rr*q
    a=np.degrees(np.arctan2(Y+500,X-1750));s=np.interp(a,np.linspace(20,160,280),np.random.default_rng(4).random(280)**2).astype(np.float32);f+=(G(s,9)*sm(H*.95,0,Y)*95)[...,None]*np.array([1,.95,.7])
    f+=(np.exp(-(((X-cx)/900)**2+((Y-cy)/620)**2))*105)[...,None]*np.array([1,.95,.62]);return f
def capa():
    S=(1690,690);L=(700,915);b=fundo(1640,560)
    # luva de trás, erguida, com o punho por trás do corpo
    b,_=cola(b,png('L2',7),2225,645,780,-34,luz=.96,sat=1.12,somb=.35)
    t=coloca(png('T').astype(np.float32),1095,690,*S,1.56);al=t[...,3:]/255;al=np.clip((al-.10)*1.7,0,1);k=t[...,:3];g=k.mean(-1,keepdims=True);k=np.clip(255*(np.clip((g+(k-g)*1.12),0,255)/255)**.86,0,255)
    b*=1-.45*G(np.roll(al[...,0],18,1),26)[...,None];b=b*(1-al)+k*al
    # vidro trincado, centro no soco
    tr=cv2.imread(D+'trinca.jpg')[:,::-1].astype(np.float32).max(-1)/255;h=tr.shape[0];tr=coloca(tr,(1-.6785)*4000,.444*h,*L,1.05,7);tr2=coloca(cv2.imread(D+'trinca.jpg').astype(np.float32).max(-1)/255,.6785*4000,.444*h,*L,1.2,-24)
    Y,X=np.mgrid[0:H,0:W].astype(np.float32);R=np.hypot(X-L[0],Y-L[1])
    T=np.maximum(cv2.dilate(tr,np.ones((5,5))),cv2.dilate(tr2,np.ones((4,4)))*.8);cor=1-.88*np.exp(-(((X-S[0]-10)/520)**4+((Y-560)/620)**4));cor*=1-.9*np.exp(-(((X-1700)/330)**4+((Y-280)/190)**4));T=T*cor;b=b*(1-.35*np.clip(cv2.warpAffine(T,np.float32([[1,0,4],[0,1,5]]),(W,H)),0,1))[...,None];b=tela(b,T*1.5)
    fu=cv2.imread(D+'furo.jpg',0).astype(np.float32)/255;fu=coloca(fu,.496*4000,.498*6000,*L,.62,10);b=tela(b,np.clip((fu-.30)*1.9,0,1)*sm(980,430,R)*.85*cor)
    b=tela(b,np.exp(-(R/520)**2)*.55)
    # luva da frente
    b,_=cola(b,png('L1',9),L[0],L[1],900,-4,luz=1.16,sat=1.06,somb=.85)
    # cacos voando para fora
    ca=cv2.imread(D+'cacos.jpg').astype(np.float32)/255
    for e,ang,px,py in((2.35,100,0,0),(1.7,20,0,0)):
        m=coloca(ca,652,400,L[0]+px,L[1]+py,e,ang);w=sm(380,560,R)*np.maximum(cor,.12)*sm(0,40,Y)*sm(0,40,H-Y);b=255-(255-b)*(1-np.clip(m*1.7,0,1)*w[...,None])
    b*=(1-.42*np.clip(np.hypot((X-W/2)/(W*.62),(Y-H/2)/(H*.72))-.55,0,1))[...,None]
    b=texto(b,[('1 SOCO',560,205,262,'#ffe500','#0c0c0c',34)])
    return final(b,1.10,1.05)
if __name__=='__main__':
    o=capa().astype(np.uint8);cv2.imwrite(sys.argv[1],o);cv2.imwrite(sys.argv[1].replace('.png','_p.jpg'),cv2.resize(o,(1280,720),interpolation=cv2.INTER_AREA),[1,93])
