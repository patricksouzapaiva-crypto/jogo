"""Mede a fluidez. uso: python3 -I fluxo.py QUADRO1.png QUADRO2.png ... (ou um vídeo e depois -1,quadros,de,corte)
tranco = quanto a velocidade de um quadro foge da média dos vizinhos (0 = lisa); parado = quadros em que o bicho quase não se mexe"""
import cv2,sys,numpy as np
F=sys.argv[1:];cz=set()
def lista():
    if F[0].endswith('.mp4'):
        c=cv2.VideoCapture(F[0])
        while True:
            k,i=c.read()
            if not k:break
            yield i
    else:
        for f in F:yield cv2.imread(f)
if F[0].endswith('.mp4') and len(F)>1:cz={int(x) for x in F[1].split(',')}
D=cv2.DISOpticalFlow_create(2);an=None;C=[];B=[];k=0
for i in lista():
    e=480/max(i.shape[:2]);i=cv2.GaussianBlur(cv2.resize(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),None,fx=e,fy=e,interpolation=3),(0,0),1.2)
    if an is not None and k not in cz:
        f=D.calc(an,i,None);m=np.median(f.reshape(-1,2),0);r=np.linalg.norm(f-m,axis=2);C.append(np.hypot(*m));B.append(np.percentile(r,90))
    else:C.append(np.nan);B.append(np.nan)
    an=i;k+=1
B=np.array(B);C=np.array(C);t=np.abs(B[1:-1]-(B[:-2]+B[2:])/2)/np.nanmean(B);tc=np.abs(C[1:-1]-(C[:-2]+C[2:])/2)/max(.3,np.nanmean(C))
print(f'{k} quadros | bicho: média {np.nanmean(B):.2f} px, tranco médio {np.nanmean(t):.3f}, pior {np.nanmax(t):.2f} (quadro {int(np.nanargmax(t))+1}), parado {100*np.nanmean(B[1:]<.25*np.nanmean(B)):.0f}% | câmera: tranco médio {np.nanmean(tc):.3f}, pior {np.nanmax(tc):.2f}')
