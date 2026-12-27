"""Firma a imagem no tempo: junta cada quadro com os vizinhos, levados pelo movimento medido, e só onde combinam (tira o pisca-pisca do capim sem borrar o bicho).
uso: python3 -I firma.py SAIDA alcance quadros... (de uma tomada só, em ordem); com FAIXA=a-b no ambiente faz só esses índices"""
import cv2,sys,os,numpy as np
cv2.setNumThreads(1);SA,R=sys.argv[1],int(sys.argv[2]);F=sys.argv[3:];os.makedirs(SA,exist_ok=True);N=len(F);a,_,z=os.environ.get('FAIXA',f'0-{N}').partition('-');I={}
D=cv2.DISOpticalFlow_create(1);D.setFinestScale(1);D.setVariationalRefinementIterations(8)
def le(k):
    if k not in I:
        i=cv2.imread(F[k]);g=cv2.GaussianBlur(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),(0,0),1.6);I[k]=(i.astype('f4'),g)
        for q in[q for q in I if q<k-2*R-2]:del I[q]
    return I[k]
for k in range(int(a),int(z)):
    A,g=le(k);h,w=g.shape
    if k==int(a):yy,xx=np.mgrid[0:h,0:w].astype('f4')
    bA=cv2.GaussianBlur(A,(0,0),2.2);S=A.copy();P=np.ones((h,w,1),'f4')
    for d in range(1,R+1):
        for j in(k-d,k+d):
            if not 0<=j<N:continue
            B,gb=le(j);f=D.calc(g,gb,None);f=cv2.GaussianBlur(f,(0,0),2.5);m=(xx+f[...,0],yy+f[...,1]);W=cv2.remap(B,*m,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
            v=D.calc(gb,g,None);v=cv2.GaussianBlur(v,(0,0),2.5);vb=cv2.remap(v,*m,cv2.INTER_LINEAR);er=np.hypot(f[...,0]+vb[...,0],f[...,1]+vb[...,1])   # ida e volta têm de bater
            df=np.abs(cv2.GaussianBlur(W,(0,0),2.2)-bA).max(2);p=np.exp(-(df/9)**2-(er/1.0)**2)*(m[0]>=0)*(m[0]<=w-1)*(m[1]>=0)*(m[1]<=h-1);p=p[...,None].astype('f4');S+=W*p;P+=p
    cv2.imwrite(f'{SA}/{os.path.basename(F[k])}',(S/P).clip(0,255).round().astype('u1'))
print('firmados',int(z)-int(a),'peso médio no último',round(float(P.mean()),2))
