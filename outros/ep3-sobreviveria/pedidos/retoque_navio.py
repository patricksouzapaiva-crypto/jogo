import cv2,numpy as np
a=cv2.imread('../antes/navio.png');x0,y0=780,60;c=cv2.resize(a[60:420,780:1024],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC);h,w=c.shape[:2]
def P(*L):
    m=np.zeros((h,w),np.uint8);[cv2.fillPoly(m,[np.array(l,np.int32)],255) for l in L];return m
casco=[(0,380),(370,318),(425,330),(455,385),(458,450),(456,520),(440,610),(428,700),(408,800),(0,1430)]
hel=P([(440,430),(430,60),(560,60),(560,330),(640,220),(700,230),(690,380),(560,600),(620,640),(610,700),(560,730),(710,950),(700,985),(660,980),(560,870),(635,1200),(630,1280),(560,1285),(480,1180),(440,980),(450,790),(400,800),(425,700),(440,560)])
hel[P(casco)>0]=0
# agua: degrade liso dos pixels de fora + o mesmo grao
fora=(hel==0)&(P([(420,0),(w-1,0),(w-1,h-1),(150,h-1),(330,980),(430,790),(470,470)])>0)&(c.max(2)>45)&(c[...,1].astype(int)>c[...,2].astype(int)+25)
k=(121,121);n=cv2.GaussianBlur(c.astype(np.float32)*fora[...,None],k,38);d=cv2.GaussianBlur(fora.astype(np.float32),k,38)[...,None]
for _ in range(1):
    n2=cv2.GaussianBlur(c.astype(np.float32)*fora[...,None],(0,0),90);d2=cv2.GaussianBlur(fora.astype(np.float32),(0,0),90)[...,None]
ag=np.where(d>.02,n/np.maximum(d,1e-3),n2/np.maximum(d2,1e-3));r=np.random.default_rng(3);g=cv2.resize(r.normal(0,2.2,(h//4,w//4)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)[...,None];ag=ag+g
f=cv2.GaussianBlur(cv2.dilate(hel,np.ones((21,21))),(0,0),8)[...,None]/255.;f[P(casco)>0]=0
o=c*(1-f)+ag*f
# casco onde estava o eixo: vermelho escuro com o mesmo contorno e hachuras
m=P([(312,630),(345,590),(436,600),(430,700),(412,790),(380,800),(312,775)]);fm=cv2.GaussianBlur(m,(0,0),5)[...,None]/255.
base=np.zeros_like(o);base[:]=(27,29,92);u=(np.mgrid[0:h,0:w][1]-318)/110.;base=base*(1.05-.62*np.clip(u,0,1))[...,None]+g;esq=P([(300,600),(352,585),(338,650),(312,775),(300,775)])[...,None]/255.;base=base*(1-esq)+(np.array([30,32,104.])+g)*esq;o=o*(1-fm)+base*fm;o=np.clip(o,0,255).astype(np.uint8)
L=lambda pts,t:cv2.polylines(o,[np.array(pts,np.int32)],False,(8,8,10),t,cv2.LINE_AA)
L([(450,470),(446,560),(436,640),(424,720),(406,800),(390,840)],15);L([(350,585),(338,650),(326,715),(312,770)],6)
for i in range(20):y=600+i*10;L([(366+(i*7%5)*7-i,y+14),(430-i*1.6,y-8)],3)
s=cv2.resize(o,(w//4,h//4),interpolation=cv2.INTER_AREA);b=a.copy();mm=np.zeros((h,w),np.uint8);mm[(cv2.dilate(hel,np.ones((61,61)))>0)|(cv2.dilate(P(casco),np.ones((25,25)))>0)]=255;mm=cv2.resize(mm,(w//4,h//4),interpolation=cv2.INTER_AREA)[...,None]/255.
q=b[60:420,780:1024];b[60:420,780:1024]=(q*(1-mm)+s*mm).astype(np.uint8);cv2.imwrite('navio.png',b);cv2.imwrite('/dev/shm/n2.png',np.hstack([cv2.resize(b[60:420,680:1024],None,fx=2.6,fy=2.6,interpolation=cv2.INTER_CUBIC)]))
