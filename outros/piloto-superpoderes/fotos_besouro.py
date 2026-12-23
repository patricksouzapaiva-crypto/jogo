'''Fotos reais do besouro (iNaturalist): planos inteiros e recortes. Entrada: /dev/shm/capa2 (baixar_besouro.sh).'''
import cv2,numpy as np,sys
D='/dev/shm/capa2/';O='/dev/shm/pil/'
def corte(n,x,y,w,s,ga=1.):
    im=cv2.imread(D+n+'.jpg');h=int(w*9/16);im=im[y:y+h,x:x+w];im=cv2.resize(im,(1920,1080),interpolation=cv2.INTER_LANCZOS4);b=cv2.GaussianBlur(im,(0,0),2);im=cv2.addWeighted(im,1.5,b,-.5,0);cv2.imwrite(O+f'r/placa_{s}.png',im)
corte('b4',0,250,2048,'fb4');corte('b3',480,250,1500,'fb3');corte('b42',0,420,2039,'fb42')
def rec(n,s,larg,ang=0,ga=1.2):
    a=cv2.imread(D+n+'.png',-1)
    if n=="b42":a[360:560,480:738]=0;q=a[370:550,500:775];mi=q[...,:3].min(-1);q[...,3]=np.where(cv2.dilate((mi>75).astype(np.uint8),np.ones((9,9)))>0,0,q[...,3])
    al=a[...,3];al=np.where(al>70,255,al*3.6).astype(np.uint8);k_,l,st,_=cv2.connectedComponentsWithStats((al>40).astype(np.uint8));g=1+st[1:,4].argmax();al[l!=g]=0;a[...,3]=cv2.GaussianBlur(al,(0,0),.9)
    a=a.astype(np.float32);a[...,:3]=np.clip((a[...,:3]/255)**(1/ga)*255*1.05,0,255);ys,xs=np.where(a[...,3]>120);a=a[ys.min():ys.max()+1,xs.min():xs.max()+1];k=larg/a.shape[1];a[...,:3]*=a[...,3:]/255;M=cv2.getRotationMatrix2D((a.shape[1]/2,a.shape[0]/2),ang,k);M[:,2]+=[960-a.shape[1]/2,540-a.shape[0]/2];q=cv2.warpAffine(a,M,(1920,1080),flags=cv2.INTER_AREA);al=np.maximum(q[...,3:],1e-3);q[...,:3]*=255/al;cv2.imwrite(O+f'a/{s}/00001.png',np.clip(q,0,255).astype(np.uint8));print(s,a.shape,k)
rec('b5','fb5',1500,0,1.35);rec('b42','fb42',1000,0,1.25)
