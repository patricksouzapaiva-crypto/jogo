# Gravura de 1843 (The Naturalist's Library, vol. XL, domínio público), usada no caso do poraquê
mkdir -p /dev/shm/grav /dev/shm/pil/r;cd /dev/shm/grav
[ -s g.jpg ] || curl -sSL --fail -m 120 -o g.jpg "https://archive.org/download/fishesofbritishg02scho/page/n6_w1808.jpg"
python3 - <<'P'
import cv2,numpy as np
g=cv2.imread('/dev/shm/grav/g.jpg')
x,y,w=330,1300,1200;h=w*9/16;m=g[int(y):int(y+h),x:x+w];m=cv2.resize(m,(1920,1080),interpolation=cv2.INTER_LANCZOS4);b=cv2.GaussianBlur(m,(0,0),2.2);m=np.clip(m*1.45-b*.45,0,255);cv2.imwrite('/dev/shm/pil/r/placa_grav2.png',(255*(m/255)**1.12).astype('u1'))
k=1080/1750;p=cv2.resize(g[640:2390],None,fx=k,fy=k,interpolation=cv2.INTER_AREA);b=np.zeros((1080,1920,3),'u1')+np.array([26,38,58],'u1');x=(1920-p.shape[1])//2;b[:,x:x+p.shape[1]]=p;cv2.imwrite('/dev/shm/pil/r/placa_grav1.png',b)
P
