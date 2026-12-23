"""Capa macro realista: a tamarutaca no aquário, um dedo humano encosta no vidro e o vidro trinca. capa_dedo.py saida.png
Fotos em /dev/shm/k (baixar_capa3.sh)."""
import sys,os,cv2,numpy as np
from capa_foto import G,sm,ruido,final,W,H
D='/dev/shm/k/'
def coloca(im,px,py,cx,cy,e,ang=0,bordo=cv2.BORDER_CONSTANT):
    M=cv2.getRotationMatrix2D((px,py),ang,e);M[:,2]+=[cx-px,cy-py];return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC if e>1 else cv2.INTER_AREA,borderMode=bordo)
def tela(b,m,cor=(255,250,240)):m=np.clip(m,0,1)[...,None];return 255-(255-b)*(1-m*np.array(cor,np.float32)/255)
def masc():
    f=D+'w2_m.png'
    if not os.path.exists(f):
        from rembg import remove,new_session
        from PIL import Image
        remove(Image.open(D+'w2.jpg').convert('RGB').resize((2000,2668)),session=new_session('isnet-general-use'),only_mask=True).save(f)
    return cv2.resize(cv2.imread(f,0),(4000,5336)).astype(np.float32)/255
def base(e,ex,ey):
    im=cv2.imread(D+'w2.jpg');b=coloca(im,1790,1330,ex,ey,e,0,cv2.BORDER_REFLECT).astype(np.float32);m=np.clip((coloca(masc(),1790,1330,ex,ey,e)-.1)*1.5,0,1);return b,m
def capa():
    Y,X=np.mgrid[0:H,0:W].astype(np.float32);b,m=base(.60,790,350);T=(1560,800)
    # bicho mais claro, fundo escuro e azulado
    # a carapaça e as patas da esquerda entram inteiras (o recorte automático falha nelas)
    m=np.maximum(m,sm(1120,860,X+.25*np.abs(Y-800))*sm(250,400,Y+.32*X)*.95)
    m*=1-sm(1640,1790,X)*sm(700,780,Y)  # a antena some atrás do dedo
    ap=(sm(1690,1800,X)*sm(820,900,Y)*sm(1120,1060,Y))[...,None];b=b*(1-ap)+np.array([62,34,30],np.float32)*(.7+.6*ruido(W,H,16,5,3))[...,None]*ap
    v=255*(np.clip(b,0,255)/255)**.70;g=b.mean(-1,keepdims=True);f=G(b,5);f=(g*.35+f*.65)*np.array([.62,.42,.36],np.float32)*(1-.62*sm(1150,2100,X))[...,None];b=f*(1-m[...,None])+v*m[...,None]
    b+=(np.exp(-(((X-1500)/900)**2+((Y-420)/520)**2))*46*(1-m))[...,None]*np.array([1,.62,.22])
    # trinca no vidro, saindo da ponta do dedo
    R=np.hypot(X-T[0],Y-T[1]);t0=cv2.imread(D+'trinca.jpg').astype(np.float32).max(-1)/255
    t=np.maximum(cv2.dilate(coloca(t0,.6785*4000,999,*T,1.0,14),np.ones((5,5))),cv2.dilate(coloca(t0[:,::-1],(1-.6785)*4000,999,*T,.8,62),np.ones((4,4)))*.9);t*=np.interp(R,[0,250,1000,1700],[1,1,.75,.35])*(1-.93*np.exp(-(((X-880)/330)**4+((Y-330)/270)**4)))*(1-.72*sm(1230,960,X))
    b=b*(1-.5*np.clip(cv2.warpAffine(t,np.float32([[1,0,6],[0,1,7]]),(W,H)),0,1))[...,None];b=tela(b,t*1.35)
    fu=coloca(cv2.imread(D+'furo.jpg',0).astype(np.float32)/255,.496*4000,.498*6000,*T,.42,10);b=tela(b,np.clip((fu-.36)*2.1,0,1)*sm(430,120,R)*.95);b=tela(b,np.exp(-(R/150)**2)*.6)
    # dedo por fora do vidro: sombra no vidro e luz fria na borda
    d=cv2.imread(D+'d1.png',-1).astype(np.float32);d[...,:3]*=d[...,3:]/255;d=coloca(d,196,376,T[0]+6,T[1],2.45,-7);al=np.clip(d[...,3:]/255,0,1);k=d[...,:3]/np.maximum(al,1e-3)
    so=G(cv2.warpAffine(al[...,0],np.float32([[1,0,-26],[0,1,34]]),(W,H)),22)*.6;b=b*(1-so[...,None])
    k=np.clip(k*1.06,0,255);k=k+.9*(k-G(k,3));q=al[...,0]-np.clip(G(al[...,0],16),0,1);rim=np.clip(q*2,0,1)*al[...,0]*sm(2300,1500,X);k=np.clip(k,0,255);k=tela(k,rim*.55,(255,225,170));k*=(1-.35*sm(T[1]+40,H+250,Y))[...,None];b=b*(1-al)+k*al
    # cacos pequenos perto do ponto de contato
    ca=coloca(cv2.imread(D+'cacos.jpg').astype(np.float32)/255,652,400,*T,1.25,60);b=255-(255-b)*(1-np.clip(ca*1.5,0,1)*(sm(90,170,R)*sm(620,380,R)*.95*(1-al[...,0]))[...,None])
    b*=(1-.5*np.clip(np.hypot((X-1300)/(W*.62),(Y-700)/(H*.74))-.6,0,1))[...,None];return final(b,1.10,1.05)
if __name__=='__main__':
    o=capa().astype(np.uint8);cv2.imwrite(sys.argv[1],o);cv2.imwrite(sys.argv[1].replace('.png','_p.jpg'),cv2.resize(o,(1280,720),interpolation=cv2.INTER_AREA),[1,93])
