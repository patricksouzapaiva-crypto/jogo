"""Foto -> traço de quadrinho: tinta (XDoG), cor chapada em degraus suaves, contorno. hq.py recorta tudo de /dev/shm/h"""
import cv2,numpy as np,os,sys
D='/dev/shm/h/';TI=np.array([28,18,23],np.float32)
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def recorte(n,cx=None,esc=1.):
    """rembg isnet; cx=(x0,y0,x1,y1) em fração. Guarda n_r.png (BGRA)."""
    f=f'{D}{n}_r.png'
    if not os.path.exists(f):
        from rembg import remove,new_session
        im=cv2.imread(f'{D}{n}.jpg');h,w=im.shape[:2]
        if cx:im=im[int(cx[1]*h):int(cx[3]*h),int(cx[0]*w):int(cx[2]*w)]
        im=cv2.resize(im,None,fx=esc,fy=esc,interpolation=cv2.INTER_AREA if esc<1 else cv2.INTER_CUBIC);m=remove(im[...,::-1].copy(),session=new_session('isnet-general-use',providers=['CPUExecutionProvider']),only_mask=True);cv2.imwrite(f,np.dstack([im,m]))
    return cv2.imread(f,-1)
def hq(c,sat=1.5,luz=1.,ga=.85,k=1.,niv=6,tinta=1.,clahe=2.5):
    """c: BGRA. k: grossura do traço."""
    b=c[...,:3];a=c[...,3].astype(np.float32)/255
    L=cv2.cvtColor(b,cv2.COLOR_BGR2LAB);L[...,0]=cv2.createCLAHE(clahe,(6,6)).apply(L[...,0]);b=cv2.cvtColor(L,cv2.COLOR_LAB2BGR)
    s=b
    for _ in range(4):s=cv2.bilateralFilter(s,9,28,5*k)
    g=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    d1=G(g,1.3*k)-.985*G(g,1.3*k*1.6);d2=G(g,3.*k)-.985*G(g,3.*k*1.6);li=np.minimum(sm(-.012,.004,d1),sm(-.016,.002,d2)*.9+.1)
    h=cv2.cvtColor(s.astype(np.float32)/255,cv2.COLOR_BGR2HSV);v=np.clip(h[...,2]**ga*luz,0,1);q=v*niv;f=np.floor(q);v=(f+sm(.35,.65,q-f))/niv*.75+v*.25;h[...,2]=np.clip(v*1.04,0,1);h[...,1]=np.clip(h[...,1]*sat,0,1)
    o=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)*255;li=1-(1-li)*tinta;o=o*li[...,None]+TI*(1-li[...,None]);return np.dstack([np.clip(o,0,255),a*255]).astype(np.uint8)
def contorno(c,w):
    """Aumenta a borda e passa contorno preto por fora."""
    p=w+6;c=cv2.copyMakeBorder(c,p,p,p,p,cv2.BORDER_CONSTANT);a=(c[...,3]>110).astype(np.uint8)*255;e=cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*w+1,)*2));e=G(e.astype(np.float32),1.6);al=G(a.astype(np.float32),1.)[...,None]/255
    return np.dstack([c[...,:3]*al+TI*(1-al),e]).astype(np.uint8)
def limpa(c,area=.01):
    a=(c[...,3]>110).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(a);ok=np.isin(l,[i for i in range(1,n) if st[i,4]>area*a.sum()]);c=c.copy();c[...,3]=np.where(ok,c[...,3],0);return c
if __name__=='__main__':
    n=sys.argv[1];P=dict(cor1=((.30,.18,.78,1),1.2),cor2=(None,.7),fal2=(None,1.4),pol2=(None,.75),pol1=((.15,.1,.85,1),.8),tam1=((.02,.15,1,.95),1.2),tam2=((.05,.12,.98,1),1.2),tam4=((.1,0,1,.72),.6))[n];cv2.imwrite(f'{D}{n}_h.png',contorno(hq(limpa(recorte(n,*P))),7))
