"""recorta5.py nomes... : recorta criaturas reais das fotos (casrec, amrec, conrec, marrec) -> /dev/shm/ep4/c/NOME.rgba.npy"""
import numpy as np,cv2,sys
C='/dev/shm/ep4/c/'
def gc(n,box,larg=900,it=6,fg=None,bg=None):
    g=np.asarray(np.load(C+n+'.npy'));h,w=g.shape[:2];x0,y0,x1,y1=[int(v*s) for v,s in zip(box,(w,h,w,h))];mx,my=int(.12*(x1-x0)),int(.12*(y1-y0));X0,Y0,X1,Y1=max(0,x0-mx),max(0,y0-my),min(w,x1+mx),min(h,y1+my);q=g[Y0:Y1,X0:X1];e=larg/q.shape[1];s=cv2.resize(q,None,fx=e,fy=e,interpolation=cv2.INTER_AREA)
    m=np.full(s.shape[:2],cv2.GC_BGD,np.uint8);m[int((y0-Y0)*e):int((y1-Y0)*e),int((x0-X0)*e):int((x1-X0)*e)]=cv2.GC_PR_FGD
    if fg:m=fg(s,m)
    cv2.grabCut(s[...,::-1].copy(),m,None,np.zeros((1,65)),np.zeros((1,65)),it,cv2.GC_INIT_WITH_MASK);k=((m==1)|(m==3)).astype(np.uint8);return s,k
def maior(k,abre=3):
    if abre:k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((abre,abre)))
    n,l,st,_=cv2.connectedComponentsWithStats(k);return (l==1+np.argmax(st[1:,4])).astype(np.uint8)
def grava(o,s,k,b=.9):a=cv2.GaussianBlur((k*255).astype(np.uint8),(0,0),b);ys,xs=np.where(a>20);z=(slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1));np.save(C+o+'.rgba.npy',np.dstack([s,a])[z]);q=np.dstack([s,a])[z];f=np.full(q.shape[:2]+(3,),(90,60,200),np.uint8);A=q[...,3:]/255.;cv2.imwrite(f'/dev/shm/ep4/s/R_{o}.jpg',(q[...,:3]*A+f*(1-A)).astype(np.uint8)[...,::-1]);print(o,q.shape)
def casrec():
    def fg(s,m):y=s.mean(2);m[(y<48)&(m==3)]=1;return m
    s,k=gc('casuar07',(.19,.17,.86,.86),1100,fg=fg);grava('casrec',s,maior(k,3))
def amrec():
    g=np.asarray(np.load(C+'am_Heterophrynus03.npy'));s=cv2.resize(g,(1400,round(1400*g.shape[0]/g.shape[1])),interpolation=cv2.INTER_AREA);y=s.astype(np.float32).mean(2);a=np.clip((228-y)/60,0,1);k=(a>.25).astype(np.uint8);k=maior(k,0);k=cv2.dilate(k,np.ones((3,3)));al=(a*k*255).astype(np.uint8);ys,xs=np.where(al>30);z=(slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1));q=np.dstack([s,al])[z];np.save(C+'amrec.rgba.npy',q);f=np.full(q.shape[:2]+(3,),(90,60,200),np.uint8);A=q[...,3:]/255.;cv2.imwrite('/dev/shm/ep4/s/R_amrec.jpg',(q[...,:3]*A+f*(1-A)).astype(np.uint8)[...,::-1]);print(q.shape)
def conrec():
    P=np.float32([(290,18),(312,40),(400,50),(425,90),(445,145),(456,220),(455,310),(440,430),(415,540),(392,630),(365,720),(350,800),(345,845),(325,868),(295,872),(250,862),(205,828),(180,780),(150,700),(125,620),(105,540),(92,440),(86,360),(88,270),(100,170),(118,95),(135,66),(170,58),(215,52),(270,40)])
    g=np.asarray(np.load(C+'cone04.npy'));e=900/g.shape[0]*2;s=cv2.resize(g,None,fx=e,fy=e,interpolation=cv2.INTER_AREA);n=len(P);Q=[]
    for i in range(n):# curva suave pelos pontos
        a,b,c,d=P[i-1],P[i],P[(i+1)%n],P[(i+2)%n]
        for t in np.linspace(0,1,8,endpoint=False):Q.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    Q=np.array(Q)*2+[.2*s.shape[1],0];k=np.zeros(s.shape[:2],np.uint8);cv2.fillPoly(k,[np.int32(Q)],1);k=cv2.erode(k,np.ones((5,5)));f=s.astype(np.float32);y=f.mean(2,keepdims=True);f=(y+(f-y)*1.5)*1.08;grava('conrec',f.clip(0,255).astype(np.uint8),k,1.2)
def marrec():s,k=gc('lonomia05',(.10,.24,.92,.86),1200);grava('marrec',s,maior(k,5))
for f in sys.argv[1:]:globals()[f]()
