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
# ===== episódio completo
# guerra: o pombo tinha três asas -> tira a do meio
a=cv2.imread(I+'o_guerra.png')
if a is not None:
    P=lambda L:np.int32([(340+x/3,y/3) for x,y in L]);m=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(m,[P([(728,232),(712,205),(765,140),(845,78),(905,78),(905,185),(850,265),(782,282),(777,262),(762,244),(745,234)])],255)
    m=cv2.dilate(m,np.ones((3,3),np.uint8));cv2.fillPoly(m,[P([(600,232),(612,236),(640,240),(664,232),(690,228),(712,240),(728,236),(706,216),(690,214)])],0)
    y,x=np.mgrid[:a.shape[0],:a.shape[1]].astype(np.float32);X=(x-600)/100;Y=(y-55)/50;B=np.stack([np.ones_like(X),X,Y,X*Y,X*X,Y*Y],-1);h=cv2.erode((a.min(2)>198).astype(np.uint8),np.ones((5,5)));z=(h>0)&(m==0)&(x>520)&(x<700)&(y>9)&(y<92)&~((x>560)&(x<605)&(y>72))
    f=np.stack([B@np.linalg.lstsq(B[z],a[...,k][z].astype(np.float32),rcond=None)[0] for k in range(3)],-1)+np.random.default_rng(1).normal(0,1.6,a.shape[:2])[...,None];w=np.where(m>0,1,cv2.GaussianBlur((m>0).astype(np.float32),(0,0),1.2)*(a.min(2)>190))[...,None]
    cv2.imwrite(I+'o_guerra_ok.png',(a*(1-w)+f*w).clip(0,255).astype(np.uint8))
# jornal: título com letras tortas -> papel branco com traços; olho sem pupila -> pupila olhando para o pombo
a=cv2.imread(I+'o_jornal.png')
if a is not None:
    Z=lambda x,y:(570+(x-1140)/4.058,160+y/4.058);cv2.fillPoly(a,[np.int32([Z(1250,160),Z(1447,285),Z(1447,342),Z(1262,238)])],(252,252,252),cv2.LINE_AA)
    for p,q in((Z(1268,200),Z(1436,305)),(Z(1262,180),Z(1400,262))):cv2.line(a,tuple(int(v*16) for v in p),tuple(int(v*16) for v in q),(40,36,40),2,cv2.LINE_AA,4)
    x,y=Z(1812,108);cv2.circle(a,(int(x*16),int(y*16)),int(3.1*16),(14,10,14),-1,cv2.LINE_AA,4);cv2.imwrite(I+'o_jornal_ok.png',a)
# raio-X do pombo: o milho estava na garganta -> vai para o papo (na frente da base do pescoço) e o bico de baixo é completado
a=cv2.imread(I+'o_raiox.png')
if a is not None:
    Z=lambda L:np.int32([((620+x/4)*16,(20+y/4)*16) for x,y in L]);b=a.astype(np.float32);p=a[116:168,804:868].copy();h=cv2.cvtColor(p,cv2.COLOR_BGR2HSV);w=((h[...,0]<40)&(h[...,1]>60)&(h[...,2]>60)).astype(np.uint8)
    n,lb,st,_=cv2.connectedComponentsWithStats(w);w=(lb==1+st[1:,4].argmax()).astype(np.uint8);w=cv2.morphologyEx(cv2.copyMakeBorder(w,9,9,9,9,0),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(9,9)))[9:-9,9:-9]
    g=np.zeros(a.shape[:2],np.uint8);g[116:168,804:868]=cv2.dilate(w,np.ones((5,5)));b[g>0]=(14,6,2);yy,xx=np.mgrid[:576,:1024].astype(np.float32)
    m=np.zeros(a.shape[:2],np.uint8);J=[(690,395),(745,405),(800,412),(905,440),(1010,474),(1070,494),(1000,520),(900,545),(800,553),(735,540),(680,500)];cv2.fillPoly(m,[Z(J)],255,cv2.LINE_AA,4)
    t=np.maximum(np.clip((xx-(620+700/4))/16,0,1),g>0);mm=(m/255.*t)[...,None];v=np.clip((yy-(20+420/4))/32,0,1)[...,None]**1.6;cor=np.float32([176,136,86])*(1-v)+np.float32([250,218,162])*v;cor=cor+cv2.GaussianBlur(np.random.default_rng(2).normal(0,1,a.shape[:2]).astype(np.float32),(0,0),1.5)[...,None]*30;b=b*(1-mm)+cor*mm
    k=np.zeros_like(a);cv2.polylines(k,[Z([(790,553),(900,545),(1000,520),(1070,494)])],False,(255,248,228),1,cv2.LINE_AA,4);cv2.polylines(k,[Z([(745,405),(800,412),(905,440),(1010,474),(1070,494)])],False,(205,175,135),1,cv2.LINE_AA,4);cv2.polylines(k,[Z([(745,392),(800,398),(890,404),(950,436)])],False,(225,200,165),1,cv2.LINE_AA,4);b=np.maximum(b,k);b=np.maximum(b,cv2.GaussianBlur(k,(0,0),2.5).astype(np.float32)*.9)
    # papo: bolsa clara com o milho dentro
    cx,cy=722,232;E=lambda im,c,e:cv2.ellipse(im,(cx*16,cy*16),(int(37*16),int(31*16)),-40,0,360,c,e,cv2.LINE_AA,4);s=np.zeros_like(a);E(s,(120,92,62),-1);b=np.maximum(b,cv2.GaussianBlur(s,(0,0),3).astype(np.float32)*.8);s[:]=0;E(s,(230,205,170),1);b=np.maximum(b,cv2.GaussianBlur(s,(0,0),1.).astype(np.float32)*1.2);b=np.maximum(b,cv2.GaussianBlur(s,(0,0),4).astype(np.float32)*.9)
    K=1.12;W,H=int(64*K),int(52*K);q=cv2.resize(p,(W,H),interpolation=2);e=np.clip(cv2.GaussianBlur(cv2.resize(cv2.erode(w,np.ones((3,3)))*255,(W,H)),(0,0),.7)[...,None]/255.,0,1);y0,x0=cy-H//2,cx-W//2;b[y0:y0+H,x0:x0+W]=b[y0:y0+H,x0:x0+W]*(1-e)+q*e
    cv2.imwrite(I+'o_raiox_ok.png',b.clip(0,255).astype(np.uint8))
# hospital: caixa sem letras tortas
a=cv2.imread(I+'o_hospital.png')
if a is not None:
    Z=lambda L:np.int32([((x-1200)/8*16,y/8*16) for x,y in L]);cv2.fillPoly(a,[Z([(1850,200),(2160,235),(2160,325),(1850,280)])],tuple(int(v) for v in a[27,68]),cv2.LINE_AA,4)
    for x,y,c in((2000,262,0),):cv2.fillPoly(a,[Z([(x-14,y-40),(x+14,y-37),(x+14,y+43),(x-14,y+40)])],(70,140,50),cv2.LINE_AA,4);cv2.fillPoly(a,[Z([(x-42,y-18),(x+42,y-8),(x+42,y+20),(x-42,y+10)])],(70,140,50),cv2.LINE_AA,4)
    cv2.imwrite(I+'o_hospital_ok.png',a)
