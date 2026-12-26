"""aves.py: recorta os três papagaios livres da cena da gaiola -> /dev/shm/ep6/c/ave0..2.rgba.npy (cor já multiplicada) + aves.json (centro 0-1)"""
import numpy as np,cv2,json
I,C='/tmp/claude-0/outros/ep6-presos/imagens/','/dev/shm/ep6/c/';g=np.load(C+'p_gaiolav.npy');H,W=g.shape[:2];m=cv2.imread(I+'aves_mascara.png',0);lw=cv2.imread(C+'p_gaiolav.0.png').shape[1];m=cv2.resize(m[:,:lw],(W,H),interpolation=cv2.INTER_CUBIC);m=cv2.GaussianBlur(m,(0,0),2.2);m=np.clip((m.astype(np.float32)-105)*3.2,0,255)
e=W/lw;L=[]
for i,(x0,y0,x1,y1) in enumerate(((574,139,686,228),(686,94,870,201),(670,214,850,313))):
    k=(slice(int(y0*e),int(y1*e)),slice(int(x0*e),int(x1*e)));a=cv2.GaussianBlur(m[k],(0,0),.8);np.save(C+f'ave{i}.rgba.npy',np.dstack([(g[k]*(a/255)[...,None]).astype(np.uint8),a.astype(np.uint8)]));L.append([(x0+x1)/2/lw,(y0+y1)/2/(H/e),(x1-x0)/lw])
json.dump(L,open(C+'aves.json','w'));print(L)
