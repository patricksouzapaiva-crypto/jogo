import cv2,numpy as np
from PIL import Image
def luva(n,box,fora,poly=None):
    a=cv2.imread(n)[box[1]:box[3],box[0]:box[2]];k=1400/a.shape[1];a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    f=a.astype(int);r=(f[...,2]>70)&(f[...,2]>2.3*f[...,1]+20)&(f[...,2]>1.45*f[...,0])&(f[...,2]-f[...,1]>70)
    m=np.full(a.shape[:2],cv2.GC_PR_BGD,np.uint8);m[r]=cv2.GC_PR_FGD
    c,l,s,_=cv2.connectedComponentsWithStats(r.astype(np.uint8));b=(l==1+s[1:,4].argmax()).astype(np.uint8);b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((41,41)))
    m[:]=cv2.GC_BGD;m[cv2.dilate(b,np.ones((25,25)))>0]=cv2.GC_PR_BGD;m[b>0]=cv2.GC_PR_FGD;m[cv2.erode(b,np.ones((31,31)))>0]=cv2.GC_FGD
    cv2.grabCut(a,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);q=((m==1)|(m==3)).astype(np.uint8);q=cv2.morphologyEx(q,cv2.MORPH_OPEN,np.ones((9,9)));c,l,s,_=cv2.connectedComponentsWithStats(q);q=(l==1+s[1:,4].argmax()).astype(np.uint8);q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((31,31)))
    al=cv2.GaussianBlur(cv2.erode(q,np.ones((5,5))).astype(np.float32)*255,(0,0),2.2);cv2.imwrite(fora,np.dstack([a,al.astype(np.uint8)]))
luva('luva.jpg',(1500,1300,2900,2700),'L1.png')
def poli(n,P,box,fora):
    x0,y0,x1,y1=box;a=cv2.imread(n)[y0:y1,x0:x1];k=1500/a.shape[1];a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);P=((np.array(P,float)-[x0,y0])*k).astype(np.int32)
    b=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(b,[P],1);m=np.zeros_like(b);m[cv2.dilate(b,np.ones((45,45)))>0]=2;m[b>0]=3;m[cv2.erode(b,np.ones((45,45)))>0]=1
    cv2.grabCut(a,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);q=((m==1)|(m==3)).astype(np.uint8);q=cv2.morphologyEx(q,cv2.MORPH_OPEN,np.ones((13,13)));q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((25,25)));c,l,s,_=cv2.connectedComponentsWithStats(q);q=(l==1+s[1:,4].argmax()).astype(np.uint8)
    cv2.imwrite(fora,np.dstack([a,cv2.GaussianBlur(cv2.erode(q,np.ones((5,5))).astype(np.float32)*255,(0,0),2.2).astype(np.uint8)]))
P=[(695,690),(720,645),(760,625),(830,603),(865,610),(872,632),(900,640),(920,690),(918,740),(907,790),(918,815),(937,885),(925,915),(885,945),(810,952),(800,930),(765,860),(762,835),(735,780),(715,740)]
P=[((x-649)*5.714+1000,(y-569)*5.714+2300) for x,y in P];poli('luva2.jpg',P,(1100,2350,2800,4650),'L2.png')
import sys
if 'so' in sys.argv:sys.exit()
from rembg import remove,new_session
for ses in('isnet-general-use',):
    im=Image.open('o/091.jpg').convert('RGB');remove(im,session=new_session(ses)).save('T.png')
