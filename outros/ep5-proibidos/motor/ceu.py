"""ceu.py NOME h : pinta o céu branco de uma ilustração com um degradê de fim de tarde (enche a partir do topo, para no traço preto)"""
import sys,numpy as np,cv2
n,hz=sys.argv[1],float(sys.argv[2]);C='/dev/shm/ep5/c/';a=np.load(C+n+'.npy').copy();h,w=a.shape[:2];mk=np.zeros((h+2,w+2),np.uint8);q=a.copy()
for x in range(0,w,24):
    for y in range(0,int(h*hz),24):
        if mk[y+1,x+1]==0 and a[y,x].min()>238:cv2.floodFill(q,mk,(x,y),0,(9,)*3,(9,)*3,cv2.FLOODFILL_MASK_ONLY|(255<<8)|cv2.FLOODFILL_FIXED_RANGE)
m=mk[1:-1,1:-1];nn,lb,st,_=cv2.connectedComponentsWithStats((m>0).astype(np.uint8));m[~np.isin(lb,[i for i in range(1,nn) if st[i,4]>.0008*h*w])]=0;m[int(h*hz)+6:]=0
m=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5))),(0,0),1.4)[...,None]/255.;v=np.linspace(0,1,int(h*hz)+1)[:,None,None];g=np.float32([74,86,124])*(1-v)+np.float32([244,166,112])*v;G=np.vstack([g,np.repeat(g[-1:],h-len(g),0)]);np.save(C+n+'.npy',(a*(1-m)+a/255.*G*m).clip(0,255).astype(np.uint8));print(n,'céu',round(float(m.mean()),3))
