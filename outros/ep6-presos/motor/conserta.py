"""conserta.py: acertos à mão nas ilustrações (grava NOME_ok.png)"""
import cv2,numpy as np
I='/tmp/claude-0/outros/ep6-presos/imagens/'
# formiga: faltava uma pata do lado esquerdo -> espelha as patas do lado direito
a=cv2.imread(I+'r_formiga.png');b=a.copy();eixo=514.5;m=cv2.warpAffine(a,np.float32([[-1,0,2*eixo],[0,1,0]]),(a.shape[1],a.shape[0]),borderValue=(255,255,255));w=np.zeros(a.shape[:2],np.float32);w[250:436,:476]=1;w=cv2.GaussianBlur(w,(0,0),1.2)[...,None];cv2.imwrite(I+'r_formiga_ok.png',(b*(1-w)+m*w).astype(np.uint8))
# ursa: sem peito nem umbigo de gente -> pelo liso
a=cv2.imread(I+'r_ursa.png');h=a.copy();cor=np.median(a[345:400,480:545].reshape(-1,3),0);m=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(m,[np.int32([(432,262),(470,256),(512,262),(554,256),(592,262),(590,300),(577,330),(512,334),(450,330),(434,300)])],255);cv2.ellipse(m,(511,434),(14,14),0,0,360,255,-1);g=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),1.6)[...,None];h=(h*(1-g)+cor*g).astype(np.uint8)
cv2.imwrite(I+'r_ursa_ok.png',h)
# rua: carro sem emblema de marca -> grade lisa
a=cv2.imread(I+'p_rua.png')
if a is not None:
    m=np.zeros(a.shape[:2],np.uint8);cv2.ellipse(m,(337,426),(16,12),0,0,360,255,-1);w=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),1.)[...,None];f=np.roll(a,(-3,46),(0,1));b=(a*(1-w)+f*w).astype(np.uint8);q=np.zeros(a.shape[:2],np.float32);q[376:425,15:36]=1;q=cv2.GaussianBlur(q,(0,0),1.)[...,None];b=(b*(1-q)+np.roll(b,(-9,-21),(0,1))*q).astype(np.uint8);cv2.imwrite(I+'p_rua_ok.png',b)
# grito: papagaio não tem dente -> os brancos do bico de baixo viram bico
a=cv2.imread(I+'p_grita.png')
if a is not None:
    z=a[205:235,500:544];hsv=cv2.cvtColor(z,cv2.COLOR_BGR2HSV);w=((hsv[...,2]>135)&(hsv[...,1]<75)).astype(np.uint8)*255;w[:, :5]=0;w=cv2.dilate(w,np.ones((3,3),np.uint8));w=cv2.GaussianBlur(w.astype(np.float32)/255,(0,0),.6)[...,None];b=a.copy();b[205:235,500:544]=(z*(1-w)+np.float32([62,48,46])*w).astype(np.uint8);cv2.imwrite(I+'p_grita_ok.png',b)
# viatura: o aro do meio da gaiola sumia na frente da barriga -> completa o aro
a=cv2.imread(I+'p_viatura.png')
if a is not None:
    for co,e in(((14,10,12),6),((168,122,84),2)):cv2.polylines(a,[np.int32([(468,343),(495,344),(520,344),(545,344),(570,342)])],False,co,e,cv2.LINE_AA)
    cv2.line(a,(521,338),(521,350),(150,108,74),3,cv2.LINE_AA);cv2.imwrite(I+'p_viatura_ok.png',a)
# vigia: garganta azul -> amarela (é o mesmo papagaio) e viatura azul-escura como na rua, sem letras tortas nem emblema
a=cv2.imread(I+'p_vigia.png')
if a is not None:
    b=a.copy();h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);m=((h[...,0]>95)&(h[...,0]<130)&(h[...,1]>70)&(h[...,2]>60)).astype(np.uint8);z=np.zeros_like(m);cv2.fillPoly(z,[np.int32([(383,186),(410,176),(431,176),(433,262),(420,260),(396,240)])],1);m=cv2.GaussianBlur((m*z).astype(np.float32),(0,0),.8)[...,None]
    v=a.astype(np.float32).max(2,keepdims=True)/255;b=b*(1-m)+np.float32([[20,205,245]])*np.clip(v*1.15,0,1)*m
    z=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(z,[np.int32([(594,280),(600,262),(655,240),(690,214),(740,208),(778,212),(797,232),(809,246),(806,278),(797,290),(742,306),(735,322),(706,328),(598,312)])],1)
    for p in([(698,198),(768,198),(768,212),(698,212)],):cv2.fillPoly(z,[np.int32(p)],0)
    g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(np.float32)/255;por=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(por,[np.int32([(744,250),(792,238),(794,284),(745,296)])],1);liso=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((15,15)));g=np.where(por>0,cv2.GaussianBlur(liso,(0,0),2),g);cv2.ellipse(por,(643,280),(7,6),0,0,360,2,-1);g=np.where(por==2,.12,g)
    w=cv2.GaussianBlur(z.astype(np.float32),(0,0),.7);far=np.zeros_like(z);cv2.ellipse(far,(604,273),(12,9),0,0,360,1,-1);cv2.ellipse(far,(692,278),(24,9),-4,0,360,1,-1);w=(w*(1-cv2.GaussianBlur(far.astype(np.float32),(0,0),3)))[...,None];cor=np.float32([[120,66,40]])*(g[...,None]**1.1)*1.15;b=b*(1-w)+cor*w;cv2.imwrite(I+'p_vigia_ok.png',np.clip(b,0,255).astype(np.uint8))
# gaiola: tira os três papagaios livres do céu (eles voam por cima, recortados em aves.py)
if __import__('os').path.exists(I+'p_gaiola.png'):
    a=cv2.imread(I+'p_gaiola.png');m=np.zeros(a.shape[:2],np.uint8);f=a.astype(int);v=((f[...,0]-f[...,2]<95)|(a.max(2)<120)).astype(np.uint8)*255
    for x0,y0,x1,y1 in((578,143,682,224),(690,98,866,197),(674,218,846,309)):m[y0:y1,x0:x1]=v[y0:y1,x0:x1]
    n,l,s,_=cv2.connectedComponentsWithStats(m);m=np.uint8(np.isin(l,[i for i in range(1,n) if s[i,4]>200]))*255
    cv2.imwrite(I+'p_gaiola_ok.png',cv2.inpaint(a,cv2.dilate(m,np.ones((9,9),np.uint8)),9,cv2.INPAINT_TELEA));cv2.imwrite(I+'p_gaiolav.png',a);cv2.imwrite(I+'aves_mascara.png',m)
