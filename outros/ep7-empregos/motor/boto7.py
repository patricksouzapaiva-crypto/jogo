"""boto7.py : o boto de verdade no caso 1 (fotos livres do iNaturalist, CC BY / CC BY-SA / CC0; lista em boto/lista.json)
fotos -> c/p_NOME.npy ; recortes -> c/r_salta, r_espia, r_barb (.rgba.npy, já com contorno preto). precisa de rembg (U2NET_HOME=/dev/shm/u2net)"""
import sys,cv2,numpy as np
import fotos7
B='../boto/';C=fotos7.C;D='/tmp/claude-0/outros/ep7-empregos/boto/'
FOTOS=dict(revela=('514895665',(0,.10,1,1)),corre=('633296117',(.12,.16,.88,.88)),cabeca=('624655205',(.18,.18,.98,.95)),come=('573208968',(.18,.20,.78,.78)),mae=('633296082',(.08,.18,.95,.90)),turista=('275651436',(.05,.05,1,.85)),caroba=('607264340',None),rio=('490138890',None),novo=('514895702',(.22,.22,1,1)),vazio=('573209096',(.06,.10,1,.98)),feliz=('624655196',(.18,.03,1,.82)),volta=('514895640',(0,.10,1,1)),laguna=('404373942',(0,0,1,.95)),turva=('624659493',(.05,.0,.95,.95)))
RET=dict(b1=('514895716',(.415,.50,.575,.725)),b2=('514895733',(.60,.57,.81,.79)),b3=('514895702',(.62,.70,.80,.89)))
REC=dict(salta=('514895665',(0,.45,.42,.9),(.20,.5)),espia=('624655205',(.32,.47,.49,.67),(.45,.75)),barb=('257583902',(.2,.25,.8,.65),(.5,.8)))
def recortes():
    from rembg import new_session,remove
    s=new_session('isnet-general-use')
    for n,(q,(a,b,c,d),(t0,t1)) in REC.items():
        m=cv2.imread(D+q+'.jpg');h,w=m.shape[:2];m=m[int(b*h):int(d*h),int(a*w):int(c*w)];k=1500/m.shape[1];m=cv2.resize(m,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4);o=remove(m,session=s);A=o[...,3].astype(np.float32)/255;h,w=A.shape
        if n=='salta':# tira o pescador que está atrás da nadadeira
            E=1500/640;cv2.fillPoly(A,[(np.array([(128,0),(300,0),(300,97),(262,96),(236,91),(205,80),(178,66),(150,55),(130,50)])*E).astype(np.int32)],0)
            A[int(392*E):]=0
        if n=='barb':E=1500/640;A[:,:int(70*E)]=0;A[:,int(480*E):]=0;A[int(232*E):]=0
        A=np.clip((A-t0)/(t1-t0),0,1);A=A*A*(3-2*A);nn,lb,st,_=cv2.connectedComponentsWithStats((A>.3).astype(np.uint8));k=1+np.argmax(st[1:,4]);A*=cv2.dilate((lb==k).astype(np.uint8),np.ones((5,5)))
        R=m[...,::-1].astype(np.float32)
        if n=='barb':g=cv2.GaussianBlur(R,(0,0),4).mean(2,keepdims=True);R=np.clip((g-20)*1.9+58,0,138)*np.array([.93,.98,1.10])
        P=22;A=cv2.copyMakeBorder(A,P,P,0 if n=='salta' else P,P,cv2.BORDER_CONSTANT);R=cv2.copyMakeBorder(R,P,P,0 if n=='salta' else P,P,cv2.BORDER_REPLICATE)
        L=cv2.GaussianBlur(cv2.dilate(A,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21))),(0,0),1.4);T=np.maximum(L,A);rgb=R*A[...,None]+np.array([22,12,40.])*(T-A)[...,None];ys,xs=np.where(T>.05);sl=(slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1));o=np.dstack([rgb.clip(0,255),T*255]).astype(np.uint8)[sl];np.save(C+f'r_{n}.rgba.npy',np.ascontiguousarray(o));print(n,o.shape)
if __name__=='__main__':
    for n,(q,c) in FOTOS.items():fotos7.f(B+q+'.jpg','p_'+n,c,larg=2600,nit=.35,ruido=3 if n in('come','turista','novo','vazio') else 0)
    for n,(q,c) in RET.items():fotos7.f(B+q+'.jpg','p_'+n,c,larg=900,nit=.4)
    recortes()
