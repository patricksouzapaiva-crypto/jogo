"""pombo_so.py : recorta o pombo da frente de o_corrida e o vira; ele voa na contramão do bando -> /dev/shm/ep6/c/v_pombo.png e v_bando.npy"""
import numpy as np,cv2
a=np.load('/dev/shm/ep6/c/o_corrida.npy')[...,:3].copy();h,w=a.shape[:2]
P=np.array([(748,6),(776,45),(790,62),(794,18),(803,24),(850,106),(907,196),(952,256),(988,326),(1010,384),(1050,336),(1108,281),(1150,266),(1198,216),(1268,160),(1302,113),(1310,190),(1284,257),(1250,294),(1212,350),(1168,376),(1108,424),(1142,428),(1174,442),(1182,475),(1179,522),(1145,500),(1102,504),(1062,540),(970,558),(964,616),(940,616),(888,640),(850,643),(798,630),(766,614),(746,578),(741,540),(752,506),(800,504),(870,496),(905,478),(922,462),(900,472),(876,469),(846,438),(834,402),(814,368),(800,322),(785,277),(770,227),(757,187),(740,142),(729,108),(719,70),(727,38),(752,66),(756,60),(744,8)],np.float32)*2
f=np.zeros((h,w),np.uint8);cv2.fillPoly(f,[P.astype(np.int32)],1);f=cv2.dilate(f,cv2.getStructuringElement(2,(9,9)))
fo=cv2.erode(f,cv2.getStructuringElement(2,(57,57)));L=a.max(2)
# o fundo entra de fora para dentro e para no contorno preto
livre=((L>78)&(fo==0)).astype(np.uint8);livre=cv2.erode(livre,np.ones((3,3)));sem=(f==0)&(livre>0);n,l=cv2.connectedComponents(livre,connectivity=4);fora=np.isin(l,np.unique(l[sem]))&(l>0)
q=((f>0)&~cv2.dilate(fora.astype(np.uint8),np.ones((3,3))).astype(bool)).astype(np.uint8);q=cv2.morphologyEx(q,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(5,5)));n,l,st,_=cv2.connectedComponentsWithStats(q);q=(l==1+st[1:,4].argmax()).astype(np.uint8)
v=1-q;n,l,st,_=cv2.connectedComponentsWithStats(v);[q.__setitem__(l==i,1) for i in range(1,n) if st[i,4]<4000]
y,x=np.where(q);b=26;y0,y1,x0,x1=max(y.min()-b,0),y.max()+b,x.min()-b,x.max()+b;q=q[y0:y1,x0:x1];p=a[y0:y1,x0:x1]
p=np.vstack([np.zeros((b,p.shape[1],3),np.uint8),p]);q=np.vstack([np.zeros((b,q.shape[1]),np.uint8),q])
br=cv2.dilate(q,cv2.getStructuringElement(2,(25,25)));A=cv2.GaussianBlur(br.astype(np.float32),(0,0),1.1);I=cv2.GaussianBlur(q.astype(np.float32),(0,0),.9)[...,None]
hv=cv2.cvtColor(p,cv2.COLOR_RGB2HSV);ci=((hv[...,0]>80)&(hv[...,0]<106)&(hv[...,1]>95)&(hv[...,2]>150)).astype(np.uint8);nn,ll,ss,_=cv2.connectedComponentsWithStats(ci);ci=np.isin(ll,[i for i in range(1,nn) if ss[i,4]>250]).astype(np.uint8);ci=cv2.dilate(ci,np.ones((5,5)));p=p.copy();p[ci>0]=np.maximum(p[ci>0],np.where(L.max()>0,255,0)) # céu e mar que sobraram entre as penas
rgb=p*I+255*(1-I);o=np.dstack([rgb[...,::-1],A*255]).clip(0,255).astype(np.uint8)[:,::-1];cv2.imwrite('/dev/shm/ep6/c/v_pombo.png',o)
B=a[250:250+812,0:1444];cv2.imwrite('/dev/shm/ep6/c/v_bando.png',cv2.resize(B,(2304,1296),interpolation=cv2.INTER_LANCZOS4)[...,::-1])
