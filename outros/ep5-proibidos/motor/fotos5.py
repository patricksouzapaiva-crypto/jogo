"""fotos5.py : fotos reais livres para a câmera (imagem + profundidade neutra)"""
import cv2,numpy as np
F='/tmp/claude-0/outros/ep5-proibidos/fotos/';C='/dev/shm/ep5/c/'
def g(n,o,rot=0,cor=1.,larg=2600,corta=None):
    a=cv2.imread(F+n+'.jpg');h,w=a.shape[:2]
    if corta:x0,y0,x1,y1=corta;a=a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
    a=cv2.resize(a,(larg,round(larg*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_LANCZOS4).astype(np.float32);m=a.mean(2,keepdims=True);a=((m+(a-m)*cor-118)*1.12+124).clip(0,255).astype(np.uint8)
    np.save(C+o+'.npy',np.ascontiguousarray(a[...,::-1]));np.save(C+o+'.d.npy',np.full((a.shape[0]//3,a.shape[1]//3),.5,np.float32));print(o,a.shape)
g('oki_aerea','oki',cor=1.25);g('oki_koya','okimar',cor=1.1,corta=(0,.06,1,.9))
# ---- episódio completo
def grava(a,o,larg=2600,cont=1.,cor=1.,nit=.5):
    """a = imagem R,G,B 0..255 em ponto flutuante"""
    h,w=a.shape[:2];a=cv2.resize(a.astype(np.float32),(larg,round(larg*h/w)),interpolation=cv2.INTER_CUBIC);m=a.mean(2,keepdims=True);a=(m+(a-m)*cor-118)*cont+118;s=max(1.5,larg/w*.9);a=cv2.addWeighted(a,1+nit,cv2.GaussianBlur(a,(0,0),s),-nit,0).clip(0,255).astype(np.uint8);np.save(C+o+'.npy',np.ascontiguousarray(a));np.save(C+o+'.d.npy',np.full((a.shape[0]//3,a.shape[1]//3),.5,np.float32));print(o,a.shape)
def sat(n,o,k=2600,b=1100,ga=.7,**q):x=np.load(F+n+'.npy').astype(np.float32);grava(np.clip((x-b)/k,0,1)**ga*255,o,**q)
for a in(1986,1994,2004,2011,2022,2025):x=np.load(F+f'tan{a}.npy').astype(np.float32)*2.75e-5-.2;grava(np.clip((x-.02)/.14,0,1)**.75*255,f'tan{a}',cor=1.15)
for n,o in(('rocas2','rocas'),('rocas1','rocasb')):x=np.load(F+n+'.npy').astype(np.float32);grava(np.clip((x-20)/235,0,1)**.8*255,o)
sat('olki1','olki',cor=1.2);sat('okisat1','okisat',cor=1.2);sat('movsat1','movsat',cor=1.2);sat('surtsat1','surtsat',cor=1.2)
def f(n,o,ext='jpg',corta=None,larg=2600,rot90=0,**q):
    a=cv2.imread(F+n+'.'+ext)[...,::-1];h,w=a.shape[:2]
    if corta:x0,y0,x1,y1=corta;a=a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
    grava(np.ascontiguousarray(a),o,larg,nit=.25,**q)
for n in('atoba1','atoba2','atoba3','atoba4','limao1','limao2','limao4','limao5'):f(n,n,cont=1.06,cor=1.1)
f('limao3','limao3',corta=(0,.12,1,.85),cont=1.1)
f('met_brinco2','brinco2',cont=1.08,larg=1800);f('met_brinco','brinco',larg=1800);f('met_espelho','espelho',cont=1.1);f('met_magatama','magatama',larg=1800);f('met_pulseira','pulseira',larg=1800);f('met_tigela','tigela',cont=1.12,larg=1900)
f('oki_pintura','okipint');f('surt99','surt99')
import glob,os
for p in sorted(glob.glob(F+'isa*.png')):n=os.path.basename(p)[:-4];a=cv2.imread(p);print(n,a.shape);f(n,n,'png')
x=np.load(F+'tans2.npy').astype(np.float32);grava(np.clip((x-2)/200,0,1)**.62*255*1.05,'tans2',2700,cor=1.12,nit=.3)
a=cv2.imread(F+'oki_aerea.jpg')[...,::-1].astype(np.float32);q=np.percentile(a.reshape(-1,3),60,axis=0);a=a*np.float32([.96,1.0,1.])*(q.mean()/q)**.7;grava(np.clip(a*1.1,0,255),'okib',cor=.72,cont=1.05,nit=.2)
