"""Imagens derivadas das fotos reais: a árvore em quadro largo (a foto é em pé), o quadro parado do bico e o ornitorrinco que brilha."""
import numpy as np,cv2,os,sys
C='/dev/shm/ep4/c/'
def larga():
    """máscara da colônia de lagartas na foto do tronco (para ela 'respirar')"""
    P=[(880,10),(915,5),(930,90),(950,165),(945,250),(920,300),(885,345),(850,350),(840,400),(810,440),(808,480),(765,500),(715,490),(680,430),(672,340),(700,310),(670,265),(672,235),(710,205),(700,150),(740,100),(800,60)]
    m=np.zeros((1000,800),np.float32);cv2.fillPoly(m,[np.int32([((x-595)/416*800,y/520*1000) for x,y in P])],1);np.save(C+'lonomia17.m.npy',cv2.GaussianBlur(m,(0,0),14))
def bico():
    c=cv2.VideoCapture('/dev/shm/ep4/v/or_bico3.mp4');c.set(1,int(c.get(7))-4);q=c.read()[1][...,::-1];np.save(C+'bico.npy',np.ascontiguousarray(q));np.save(C+'bico.d.npy',np.full((360,640),.5,np.float32));print(q.shape)
def uv():
    g=np.load(C+'orni19.npy');h,w=g.shape[:2];s=cv2.resize(g,(960,int(960*h/w)));m=np.full(s.shape[:2],cv2.GC_BGD,np.uint8);H,W=m.shape
    P=(np.array([(.075,.60),(.10,.56),(.20,.52),(.40,.32),(.62,.20),(.78,.13),(.90,.09),(.945,.13),(.93,.20),(.80,.29),(.70,.40),(.55,.50),(.40,.60),(.24,.70),(.12,.72)])*[W,H]).astype(np.int32);b=np.zeros((H,W),np.uint8);cv2.fillPoly(b,[P],1);m[cv2.dilate(b,np.ones((45,45)))>0]=cv2.GC_PR_BGD;m[b>0]=cv2.GC_PR_FGD;m[cv2.erode(b,np.ones((25,25)))>0]=cv2.GC_FGD
    cv2.grabCut(s[...,::-1].copy(),m,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK);k=((m==1)|(m==3)).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(k);k=(l==1+np.argmax(st[1:,4])).astype(np.uint8);k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((5,5)));K=cv2.GaussianBlur(cv2.resize(k*255,(w,h),interpolation=cv2.INTER_CUBIC),(0,0),4)
    np.save(C+'orni19.k.npy',K);f=g.astype(np.float32)/255;y=f.mean(2);y2=cv2.GaussianBlur(y,(0,0),2);det=(y-cv2.GaussianBlur(y,(0,0),14))*3.2+.5;a=(K/255.)
    esc=np.stack([y*.10,y*.12,y*.42],2)**1.15*.9;agua=1-np.clip((y2-.50)/.12,0,1)*np.clip(1-cv2.GaussianBlur(np.abs(det-.5),(0,0),6)*2.2,0,1);lum=(.10+.72*np.clip(det,0,1.15))*(.35+.65*cv2.GaussianBlur(agua.astype(np.float32),(0,0),5));bio=np.stack([lum*.10+.35*np.clip(det-.75,0,1),lum*.95,lum*.80],2);hal=cv2.GaussianBlur(a.astype(np.float32),(0,0),60)[...,None]*np.array([.02,.30,.26]);o=esc*(1-a[...,None])+bio*a[...,None]+hal*(1-.7*a[...,None])
    np.save(C+'orni19uv.npy',(o.clip(0,1)*255).astype(np.uint8));np.save(C+'orni19uv.d.npy',np.load(C+'orni19.d.npy'));cv2.imwrite('/dev/shm/ep4/s/uv.jpg',np.hstack([cv2.resize(g,(1100,626)),cv2.resize((o.clip(0,1)*255).astype(np.uint8),(1100,626))])[...,::-1])
    e=cv2.imread('/tmp/claude-0/outros/ep4-encostaria/fotos/orig/esporao.jpg');e=cv2.resize(e,None,fx=6,fy=6,interpolation=cv2.INTER_LANCZOS4);e=cv2.addWeighted(e,1.5,cv2.GaussianBlur(e,(0,0),7),-.5,0);np.save(C+'esporao.npy',np.ascontiguousarray(e[...,::-1]));np.save(C+'esporao.d.npy',np.full((e.shape[0]//3,e.shape[1]//3),.5,np.float32))
for f in sys.argv[1:]:globals()[f]()
