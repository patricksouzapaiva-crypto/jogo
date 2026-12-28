"""topo.py : j_carrinho veio com o topo da boina cortado; abre 80 px de céu em cima e fecha a boina (rodar uma vez depois do prepara)"""
import numpy as np,cv2
C='/dev/shm/ep7/c/j_carrinho';P=80;H0=1294
a=np.load(C+'.npy');d=np.load(C+'.d.npy');print(a.shape,d.shape)
assert a.shape[0]==H0,'já feito';w=a.shape[1]
b=np.concatenate([a[1:P+1][::-1],a]).copy();x0,x1=int(w*.6)-60,int(w*.78)
# céu limpo atrás da boina
sky=np.median(a[2:40,int(w*.6)+300:int(w*.6)+350].reshape(-1,3),0);b[:P,x0:x1]=sky
b[:P,x0-60:x0]=cv2.GaussianBlur(b[:P,x0-90:x0+30],(0,0),14)[:,30:90]
X=int(w*.6)
# contorno e miolo da aba de cima
S=8;esc=lambda q:np.round(np.array(q,float)*S).astype(np.int32)
lay=b[:P+14].copy();L=np.zeros(lay.shape[:2]+(4,),np.uint8)
tx=np.linspace(0,1,40);xa,xb=X+46,X+184
top=P+6-34*np.sin(np.pi*tx)**.75;pol=np.stack([xa+(xb-xa)*tx,top],1)
big=np.zeros((lay.shape[0]*2,lay.shape[1]*2),np.uint8);fil=cv2.fillPoly(big.copy(),[np.round(np.concatenate([pol,[[xb,P+3],[xa,P+3]]])*2).astype(np.int32)],255,cv2.LINE_AA);lin=cv2.polylines(big.copy(),[np.round(pol*2).astype(np.int32)],False,255,15,cv2.LINE_AA)
f=cv2.resize(fil,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)[...,None]/255.;l=cv2.resize(lin,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)[...,None]/255.
f[P+3:]=0;l[P+8:]=0;br=np.median(a[0:4,X+95:X+130].reshape(-1,3),0);print('marrom',br,'ceu',sky)
o=lay*(1-f)+br*f;o=o*(1-l)+np.array([16,10,8])*l;b[:P+14]=o.astype(np.uint8)
k=d.shape[0]/H0;p=round(P*k);d2=np.concatenate([np.repeat(d[:1],p,0),d]);np.save(C+'.npy',b);np.save(C+'.d.npy',d2)
