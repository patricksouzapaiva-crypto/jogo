"""Mede o pisca-pisca: alinha cada quadro com os dois vizinhos pelo movimento geral e vê quanto o detalhe muda sozinho. uso: python3 -I pisca.py [-r x0,y0,x1,y1] quadros..."""
import cv2,sys,numpy as np
F=sys.argv[1:];R=None
if F[0]=='-r':R=[float(x) for x in F[1].split(',')];F=F[2:]
I=[cv2.imread(f) for f in F]
if R:h,w=I[0].shape[:2];I=[i[int(R[1]*h):int(R[3]*h),int(R[0]*w):int(R[2]*w)] for i in I]
g=[cv2.cvtColor(i,cv2.COLOR_BGR2GRAY) for i in I];b=[cv2.GaussianBlur(x,(0,0),2.5) for x in g];D=cv2.DISOpticalFlow_create(1);h,w=g[0].shape;yy,xx=np.mgrid[0:h,0:w].astype('f4')
def leva(k,j):f=cv2.GaussianBlur(D.calc(b[k],b[j],None),(0,0),5);return cv2.remap(g[j],xx+f[...,0],yy+f[...,1],cv2.INTER_CUBIC,borderMode=1).astype('f4')
E=[];S=[]
for k in range(1,len(g)-1):
    m=(leva(k,k-1)+leva(k,k+1))/2;d=g[k]-m;E.append(np.sqrt((d[8:-8,8:-8]**2).mean()));x=g[k].astype('f4');S.append(np.sqrt(((x-cv2.GaussianBlur(x,(0,0),2))[8:-8,8:-8]**2).mean()))
print(f'pisca {np.mean(E):.2f}  detalhe {np.mean(S):.2f}  relação {np.mean(E)/np.mean(S):.2f}')
