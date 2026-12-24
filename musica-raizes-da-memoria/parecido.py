"""Quanto uma variação mantém a melodia da base: python parecido.py base.wav x.flac ... (correlação do cromagrama alinhado no tempo; 'deslocado' = controle)"""
import sys,numpy as np,soundfile as sf
from scipy.signal import stft,resample_poly
def crm(f):
    x,sr=sf.read(f,dtype='float32',always_2d=True);m=resample_poly(x.mean(1),1,4);sr//=4
    F,t,Z=stft(m,sr,nperseg=4096,noverlap=2048);S=np.abs(Z);k=(F>200)&(F<2000);p=np.round(12*np.log2(F[k]/440)+69).astype(int)%12
    C=np.array([S[k][p==i].sum(0) for i in range(12)]);C=np.log1p(20*C/(C.max()+1e-9));h=int(sr/2048);n=C.shape[1]//h;C=C[:,:n*h].reshape(12,n,h).mean(2)
    return C-C.mean(1,keepdims=True)
B=crm(sys.argv[1])
for f in sys.argv[2:]:
    X=crm(f);n=min(B.shape[1],X.shape[1]);c=lambda d:float(np.corrcoef(B[:,:n].ravel(),np.roll(X[:,:n],d,1).ravel())[0,1])
    print(f.split('/')[-1],'alinhado',round(max(c(d) for d in(-1,0,1)),2),'| controle',round(float(np.mean([c(d) for d in range(15,n-15,7)])),2))
