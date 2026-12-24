"""cabelo.py nuca.png — o cabelo saiu metade castanho, metade cinza: pinta o cinza de castanho, mantendo o traço."""
import sys,numpy as np,cv2
f=sys.argv[1];a=cv2.imread(f).astype(np.float32);h,w=a.shape[:2];g=a.max(2);s=(g-a.min(2))/(g+1)
m=np.zeros((h,w),np.float32);cv2.fillPoly(m,[np.array([(405,15),(605,15),(605,135),(585,140),(566,190),(566,214),(452,214),(452,190),(432,140),(405,135)])],1.);b,gr,r=a[...,0],a[...,1],a[...,2]
fundo=(np.abs(a-a[60,200]).max(2)<34)|((g<110)&(gr<r-22)&(b>gr+14));k=m*np.clip((r-b<38)*1.,0,1)*(1-fundo);k=cv2.GaussianBlur(k,(0,0),.8)[...,None];L=(.114*b+.587*gr+.299*r)/255;L=np.clip(L,0,.78)[...,None]
c=np.array([58,104,178],np.float32)*L*1.25;cv2.imwrite(f,(a*(1-k)+c*k).clip(0,255).astype(np.uint8))
