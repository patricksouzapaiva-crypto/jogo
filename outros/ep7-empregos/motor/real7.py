"""real7.py : os animais e lugares de verdade nos casos 6 a 2 (fotos livres do Flickr e do iNaturalist; autores e licenças em real/fotos.json)
fotos -> c/q_NOME.npy ; recortes -> c/r_{furao,corre,castor,rato,babuino}.rgba.npy, com contorno preto. precisa de rembg (U2NET_HOME=/dev/shm/u2net)
uso: real7.py [fotos|recortes] [nomes...]"""
import sys,cv2,numpy as np,os
from concurrent.futures import ProcessPoolExecutor
import fotos7
fotos7.F='';L=os.environ.get('LIVRE','/dev/shm/ep7/livre/');C=fotos7.C;_=None
# nome da cena: (arquivo, recorte x0,y0,x1,y1, opções)
FOTOS=dict(obra=('anel',(.0,.06,1,.98),{}),anel2=('anel2',(.03,.18,1,1),dict(cont=1.15,cor=1.1)),tunel=('tunel',(0,.13,1,.92),{}),cano=('cano',(0,.14,1,.92),dict(cor=1.05)),acel=('acel2',(.02,.05,.98,.98),{}),crio=('crio',_,{}),vacuo=('vacuo',(0,.34,1,.72),{}),
cient=('cient',(0,.12,1,.95),{}),vass=('vass',(.02,.05,.98,.95),{}),coelho=('coelho',(.02,.03,.98,.93),{}),tocab=('tocab',(0,.06,1,.94),{}),furtubo=('furtubo',(0,.10,1,.98),{}),furcava=('furcava',(0,.12,1,.98),dict(cont=1.05)),furcil=('furcil',(0,.12,1,.98),{}),furcol=('furcol',_,{}),fur672=('fur672',_,{}),furfora=('furfora',(0,.05,.95,1),{}),furgrama=('furgrama',(0,.0,1,.90),{}),
furcara=('furcara',(0,.08,1,.98),{}),furrede=('furrede',(0,.12,1,.98),{}),fursono=('fursono',(.02,.33,1,.80),{}),pano=('pano',(0,.30,1,.90),{}),carne=('carne',(0,.25,1,.80),{}),robo=('robo',(0,.10,1,.98),{}),fermi=('fermi',_,{}),
vala=('vala',_,{}),papel=('papel',(0,.12,1,1),{}),papel2=('papel2',_,{}),arq=('arq',(0,.10,1,.62),{}),fisc=('fisc',(0,.20,1,1),{}),fisc3=('fisc3',(0,.15,1,1),{}),cast125=('cast125',_,{}),cast123=('cast123',(0,.02,1,.92),dict(quente=1)),cast274=('cast274',(0,.0,1,.95),{}),cast606=('cast606',(.10,.05,1,.95),{}),cast118=('cast118',(0,.22,1,.90),dict(noite=1,ruido=6)),cast120=('cast120',(0,.05,1,.95),{}),cast131=('cast131',(0,.20,1,.95),{}),aerc=('aerc',(0,.08,1,1),dict(cont=1.1,cor=1.1)),
kas17=('kas17',_,{}),kas1=('kas1',_,{}),kas10=('kas10',_,{}),kas2=('kas2',_,{}),kas3=('kas3',(.0,.0,1,1),{}),kas5=('kas5',_,{}),kas13=('kas13',_,{}),kas14=('kas14',_,{}),reun=('reun',_,{}),monit=('monit',(0,.0,1,.90),{}),monit2=('monit2',(0,.12,1,1),{}),torn=('torn',(0,.10,1,1),{}),torn2=('torn2',(0,.08,1,1),{}),amostra=('amostra',_,{}),praia=('praia',(0,.08,1,.98),{}),lago=('lago',_,{}),mexmao=('mexmao',(0,.05,1,.92),{}),unio138=('unio138',(0,.05,1,.98),{}),unio377=('unio377',(0,.14,1,.80),{}),
lar15=('lar15',(0,.48,1,1),{}),lar16=('lar16',(.05,.08,1,1),{}),lar4=('lar4',_,{}),lar21=('lar21',_,{}),camund=('camund',(0,.0,1,.94),dict(ruido=3)),
arroz=('arroz',_,{}),roca=('roca',(0,.15,1,1),{}),roca2=('roca2',_,{}),trilha=('trilha',(0,.18,1,1),{}),escola=('escola',(0,.12,1,1),{}),perigo=('perigo',(0,.0,1,1),{}),jones=('jones',(0,.08,1,1),{}),apcorda=('apcorda',(.10,.22,.95,.88),{}),apcampo=('apcampo',(0,.12,1,.95),{}),abac=('abac',_,{}),amend=('amend',_,{}),banana=('banana',(0,.0,1,.90),{}),rat34=('rat34',(.0,.05,1,.98),dict(ruido=6)),
vagao=('vagao',_,{}),vagao2=('vagao2',(0,.12,1,.98),{}),vagao3=('vagao3',_,{}),comp=('comp',(0,.05,1,.95),{}),comp2=('comp2',(0,.0,1,.95),{}),trem18=('trem18',(0,.05,1,1),{}),estac=('estac',(0,.0,1,1),{}),estac2=('estac2',(.02,.07,.98,.97),{}),sinal2=('sinal2',(0,.0,1,.94),{}),sinal3=('sinal3',(0,.02,1,.96),{}),sinal5=('sinal5',_,{}),sinal14=('sinal14',_,{}),sinal16=('sinal16',_,{}),sinal0=('sinal0',_,{}),boi=('boi',(.10,.25,.85,.80),dict(cont=1.2)),chave=('chave',_,{}),carta=('carta',_,{}),caneta=('caneta',_,{}),contr=('contr',(0,.05,1,.98),{}),trilho=('trilho',(0,.12,1,1),{}),
limalha=('limalha',(0,.10,1,.85),{}),perna=('perna3',(.03,.13,.95,.97),{}),vazio=('vazio0',(0,.0,1,.93),{}),bab62=('bab62',(0,.0,1,.93),{}),bab431=('bab431',_,{}),bab464=('bab464',(.05,.10,.95,.98),{}),bab484=('bab484',(.25,.05,1,.95),{}),bab270=('bab270',(.25,.15,.95,.95),{}),bb5=('bb5',_,{}),bb10=('bb10',(.10,.30,.90,.95),{}))
# recorte: (arquivo, janela, (t0,t1), espelha, enchimento em cima até largura/altura)
REC=dict(furao=('furgrama',(.12,.0,.82,.95),(.4,.7),0,_),corre=('fur215',(0,.10,.72,.80),(.45,.75),0,_),castor=('cast125',(.27,.10,.74,.90),(.4,.7),0,_),rato=('rat43',(.15,.12,.92,.82),(.45,.75),1,1.12),larry=('lar16',(.18,.18,.95,.90),(.4,.7),0,_),babuino=('bab431b',(.0,.10,.92,.92),(.4,.7),1,_))
def foto(n):
    q,c,k=FOTOS[n];k=dict(dict(nit=.45,ruido=2),**k);cv2.setNumThreads(1);no,qu=k.pop('noite',0),k.pop('quente',0);fotos7.f(L+q+'.jpg','q_'+n,c,larg=2400,**k)
    if no or qu:# noite: clareia a foto escura sem perder o azul ; quente: tira o véu azulado
        a=np.load(C+f'q_{n}.npy').astype(np.float32)
        if no:a=cv2.GaussianBlur(a,(0,0),2.2);y=np.clip((a-6)/118,0,1)**.72*205;a=y*np.float32([.78,.95,1.25])
        else:w_=a.mean(2,keepdims=True);b=np.clip((a[...,2:3]-a[...,1:2]+14)/22,0,1);a=a*(1-b)+(w_+(a-w_)*.25)*np.float32([1.13,.99,.80])*b
        np.save(C+f'q_{n}.npy',a.clip(0,255).astype(np.uint8))
def recorte(n,s):
    from rembg import remove
    q,(a,b,c,d),(t0,t1),esp,asp=REC[n];m=cv2.imread(L+q+'.jpg');h,w=m.shape[:2];m=m[int(b*h):int(d*h),int(a*w):int(c*w)];k=1400/max(m.shape[:2]);m=cv2.resize(m,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4);n=='castor' and (m:=cv2.fastNlMeansDenoisingColored(m,None,7,7,5,15)) is None;A=remove(m,session=s)[...,3].astype(np.float32)/255
    if n=='rato':# a máscara automática pega a tela e a folha: contorno feito à mão (medidas da foto em 900x675)
        p=np.float32([(185,440),(200,455),(232,456),(262,434),(298,408),(297,424),(312,428),(345,424),(372,414),(430,411),(470,434),(496,460),(462,466),(430,482),(417,497),(424,508),(452,514),(486,503),(522,478),(560,456),(640,444),(700,440),(760,446),(802,440),(800,420),(760,396),(735,378),(706,330),(690,268),(652,198),(596,153),(520,127),(446,140),(380,186),(300,222),(262,245),(232,262),(214,248),(185,236),(162,230),(160,243),(176,268),(196,284),(207,292),(196,320),(186,365),(179,410)]);X=[]
        for i in range(len(p)):# Catmull-Rom
            q0,q1,q2,q3=(p[(i+j)%len(p)] for j in(-1,0,1,2));X+=[.5*(2*q1+(q2-q0)*u+(2*q0-5*q1+4*q2-q3)*u*u+(3*q1-q0-3*q2+q3)*u**3) for u in np.arange(0,1,.125)]
        X=np.float32(X)*[w/900,h/675]-[int(a*w),int(b*h)];A=np.zeros(m.shape[:2],np.float32);cv2.fillPoly(A,[(X*k).round().astype(np.int32)],1.);A=cv2.GaussianBlur(A,(0,0),3)
    A=np.minimum(A,cv2.dilate(cv2.morphologyEx(A,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(ABRE.get(n,9),)*2)),np.ones((5,5))))
    if n=='babuino':# tira o capim que ficou no contorno do pelo
        G=cv2.GaussianBlur(m.astype(np.float32),(0,0),2.5);v=np.clip((G[...,2]-G[...,1]-9)/7,0,1);v[:,int(.42*v.shape[1]):]=1;v[int(.80*v.shape[0]):]=1;bo=cv2.dilate((A<.5).astype(np.uint8),np.ones((190,190)))>0;A=np.where(bo,A*v,A);A=(A>.5).astype(np.uint8);A=cv2.drawContours(A*0,cv2.findContours(A,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],-1,1,-1);A=cv2.morphologyEx(A,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(97,97)));A=np.clip((cv2.GaussianBlur(A.astype(np.float32),(0,0),9)-.42)/.16,0,1)
    if n in CORTA:
        for P in CORTA[n]:cv2.fillPoly(A,[(np.array(P)*[A.shape[1],A.shape[0]]).astype(np.int32)],0)
    A=np.clip((A-t0)/(t1-t0),0,1);A=A*A*(3-2*A);_n,lb,st,_c=cv2.connectedComponentsWithStats((A>.3).astype(np.uint8));k=1+np.argmax(st[1:,4]);A*=cv2.dilate((lb==k).astype(np.uint8),np.ones((5,5)))
    R=m[...,::-1].astype(np.float32);R=cv2.addWeighted(R,1.4,cv2.GaussianBlur(R,(0,0),2.2),-.4,0);g,k,s_=COR.get(n,(1.,1.,1.));y=R.mean(2,keepdims=True);R=(255*(np.clip((y+(R-y)*s_)/255,0,1)**g)*k).clip(0,255)
    P=22;A=cv2.copyMakeBorder(A,P,P,P,P,cv2.BORDER_CONSTANT);R=cv2.copyMakeBorder(R,P,P,P,P,cv2.BORDER_REPLICATE);Q=cv2.GaussianBlur(cv2.dilate(A,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))),(0,0),1.3);T=np.maximum(Q,A);rgb=R*A[...,None]+np.array([22,12,40.])*(T-A)[...,None]
    ys,xs=np.where(T>.05);o=np.dstack([rgb.clip(0,255),T*255]).astype(np.uint8)[ys.min():ys.max()+1,xs.min():xs.max()+1]
    if esp:o=o[:,::-1]
    if asp and o.shape[1]/o.shape[0]>asp:o=cv2.copyMakeBorder(o,int(o.shape[1]/asp)-o.shape[0],0,0,0,cv2.BORDER_CONSTANT)
    np.save(C+f'r_{n}.rgba.npy',np.ascontiguousarray(o));print(n,o.shape)
ABRE=dict(larry=5,castor=45,babuino=45,corre=15,furao=15)
CORTA=dict(corre=[[(x/648,(y-67.5)/472.5) for x,y in((626,405),(600,411),(568,404),(540,392),(505,386),(470,384),(440,394),(427,407),(424,440),(444,466),(452,500),(647,500),(647,405))]],babuino=[[(0,.72),(.06,.90),(.16,.945),(.45,.965),(.80,.955),(.95,.90),(1,.90),(1,1),(0,1)],[(.80,.0),(1,0),(1,.10),(.86,.13)]]);COR=dict(rato=(.80,1.05,1.15),furao=(.85,1.05,1.05),castor=(.66,1.10,1.45),babuino=(.85,1.08,1.05),corre=(.95,1.,1.))
def concha():
    a=cv2.imread(L+'mexn1.jpg')[...,::-1];m=a.max(-1)>40;ys,xs=np.where(cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9)))>0);a=a[ys.min():ys.max(),xs.min():xs.max()];a=cv2.addWeighted(cv2.resize(a,(1200,round(1200*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_LANCZOS4),1.35,cv2.GaussianBlur(cv2.resize(a,(1200,round(1200*a.shape[0]/a.shape[1]))),(0,0),3),-.35,0)
    M=a.max(-1)<34;a=cv2.inpaint(a,cv2.dilate(M.astype(np.uint8),np.ones((13,13))),5,cv2.INPAINT_TELEA) if M.any() else a;np.save(C+'r_concha.rgba.npy',np.ascontiguousarray(np.dstack([a,np.full(a.shape[:2],255,np.uint8)])));print('concha',a.shape)
if __name__=='__main__':
    a=sys.argv[1:];N=a[1:]
    if not a or a[0]=='fotos':list(ProcessPoolExecutor(4).map(foto,N or list(FOTOS)))
    if not a or a[0]=='recortes':
        from rembg import new_session
        s=new_session('isnet-general-use');[recorte(n,s) for n in (N or REC)];N or concha()
    if a and a[0]=='concha':concha()
