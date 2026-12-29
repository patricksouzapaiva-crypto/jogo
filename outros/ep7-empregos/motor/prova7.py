"""prova.py SAIDA i n [cenas...] : tres quadros por cena (reduzidos) + arquivos usados ; parte i de n"""
import sys,os,json,numpy as np,cv2,traceback
sys.path.insert(0,'/home/user/jogo/outros/ep7-empregos/motor');O,i,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);X=sys.argv[4:];sys.argv=['render7.py','x'];cv2.setNumThreads(1)
_l=np.load;U=set()
def ld(p,*a,**k):
    if isinstance(p,str):U.add(os.path.basename(p))
    return _l(p,*a,**k)
np.load=ld
import render7 as r,pec6,pec7
DEP={};os.makedirs(O,exist_ok=True)
S=[(q,z) for q,z in enumerate(r.R.cortes()) if not X or z[3].__name__ in X]
import skia
SL=pec6._SL
T=r.R.Tela()
for q,(k,a,b,f) in S[i::n]:
    U.clear();SL.clear();getattr(pec7._P,'_SL',{}).clear();a0=round(a*24)/24;b0=round(b*24)/24;I=[];er=''
    try:
        import base;base.rec.cache_clear();base.img.cache_clear() if hasattr(base.img,'cache_clear') else 0
        import pec5;pec5._SI.clear()
    except Exception:pass
    for t in(a0+3/24,(a0+b0)/2,b0-3/24):
        try:m=r.quadro(T,t)[...,::-1];I.append(cv2.resize(m,(480,270),interpolation=3))
        except Exception as e:er=repr(e)[:200];I.append(np.zeros((270,480,3),np.uint8))
    im=np.hstack(I);cv2.putText(im,f.__name__+' '+er[-60:],(5,264),0,.5,(0,255,255),1);cv2.imwrite(f'{O}/{k:03d}.jpg',im,[1,88]);DEP[f.__name__]=[sorted(U),er]
json.dump(DEP,open(f'{O}/dep{i}.json','w'))
