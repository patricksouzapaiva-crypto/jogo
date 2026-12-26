"""conserta.py: acertos à mão nas ilustrações (grava NOME_ok.png)"""
import os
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
# depósito: a luz saía do cotovelo -> sem facho e sem a mão sobrando
a=cv2.imread(I+'i_deposito.png')
if a is not None:
    Z=lambda L:np.int32([((380+x/5)*16,(160+y/5)*16) for x,y in L]);cor=np.median(a[312:332,520:600].reshape(-1,3),0);f=np.minimum(a.astype(np.float32),cor+np.random.default_rng(3).normal(0,1.5,a.shape[:2])[...,None])
    m=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(m,[Z([(330,330),(1232,322),(1232,790),(400,560),(385,520),(414,505),(414,385)])],255,cv2.LINE_AA,4);w=(m/255.)[...,None];b=a*(1-w)+f*w
    m[:]=0;cv2.fillPoly(m,[Z([(306,392),(318,372),(350,374),(400,385),(424,400),(424,470),(392,522),(383,505),(368,470),(345,432)])],255,cv2.LINE_AA,4);w=(m/255.)[...,None];b=b*(1-w)+cor*w;cv2.imwrite(I+'i_deposito_ok.png',b.clip(0,255).astype(np.uint8))
# rato do queijo: tinha cinco patas -> tira a de trás; rato do tribunal: faltava um pé
a=cv2.imread(I+'i_nojo.png')
if a is not None:
    S=5*1.01;Z=lambda L:np.int32([((180+x*1.01/5)*16,(400+y*1.01/5)*16) for x,y in L]);cv2.fillPoly(a,[Z([(1195,300),(1240,262),(1330,228),(1420,205),(1510,190),(1600,195),(1705,262),(1705,300),(1640,332),(1500,335),(1380,325),(1210,318)])],(255,255,255),cv2.LINE_AA,4)
    cv2.fillPoly(a,[Z([(1180,318),(1190,290),(1290,240),(1385,212),(1340,262),(1400,300),(1330,322),(1420,345),(1180,345)])],(10,8,8),cv2.LINE_AA,4)
    for i,y in enumerate(range(286,346,9)):cv2.line(a,tuple(int(v) for v in Z([(1340-(i%3)*20,y)])[0]),tuple(int(v) for v in Z([(1690+(i*37)%60,y-6)])[0]),(20,16,16),1,cv2.LINE_AA,4)
    cv2.imwrite(I+'i_nojo_ok.png',a)
a=cv2.imread(I+'i_tribunal.png')
if a is not None:
    Z=lambda x,y:(400+(x-1883)*1.01/5.833,400+y*1.01/5.833);P=np.float32([Z(x,y) for x,y in((2240,112),(2290,140),(2330,190),(2350,250),(2340,340),(2310,430),(2260,530),(2210,566),(2160,562),(2125,520),(2114,430),(2114,300),(2140,200),(2180,140))])
    M=np.float32([[-1,0,458+806],[0,1,2]]);m=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(m,[np.int32(P*16)],255,cv2.LINE_AA,4);b=cv2.warpAffine(a,M,(1024,576));w=cv2.warpAffine(m,M,(1024,576));k=cv2.dilate(w,np.ones((5,5)));a=(a*(1-k[...,None]/255.)).astype(np.float32);w=w[...,None]/255.
    cv2.imwrite(I+'i_tribunal_ok.png',(a*(1-w)+b*w).astype(np.uint8))
# parede: linha branca de quadrinho nas bordas -> escurece; frade: pupila do olho claro
a=cv2.imread(I+'a_parede.png')
if a is not None:
    w=a.astype(np.float32).min(2);m=np.zeros(a.shape[:2],np.uint8);m[284:304]=(w[284:304]>150).astype(np.uint8)*255;m[:,0:12]=(w[:,0:12]>200)*255;m[:,1012:]=(w[:,1012:]>200)*255;m[:284,16:1010]=0;m=cv2.dilate(m,np.ones((3,3)));a[284:304][m[284:304]>0]=(10,8,8);a=cv2.resize(a[3:573,11:1012],(1024,576),interpolation=cv2.INTER_CUBIC);cv2.imwrite(I+'a_parede_ok.png',a)
def olhos(n,L):
    a=cv2.imread(I+n+('_ok' if n in JA else '')+'.png')
    if a is None:return
    for x,y,r in L:cv2.circle(a,(int(x*16),int(y*16)),int(r*16),(12,10,12),-1,cv2.LINE_AA,4)
    JA.add(n);cv2.imwrite(I+n+'_ok.png',a)
JA=set()
olhos('a_frades',[(443,163.6,2.5),(465.3,168.8,2.)])
olhos('a_acusa',[(632.4,97.6,1.9),(604.2,102.2,1.4)])
a=cv2.imread(I+'a_acusa_ok.png')
if a is not None:# formiga da esquerda com seis patas e duas antenas
    F=lambda L:np.int32([((330+(x*1.01-1000)/7.27)*16,(440+y*1.01/7.27)*16) for x,y in L])
    for L in([(1405,372),(1300,500),(1262,632),(1235,640)],[(1425,365),(1395,480),(1412,640),(1435,648)]):cv2.polylines(a,[F(L)],False,(14,10,24),2,cv2.LINE_AA,4);cv2.polylines(a,[F(L)],False,(30,36,110),1,cv2.LINE_AA,4)
    cv2.polylines(a,[F([(1545,165),(1530,100),(1560,45),(1600,25)])],False,(12,10,16),1,cv2.LINE_AA,4);cv2.imwrite(I+'a_acusa_ok.png',a)
a=cv2.imread(I+'a_defensor.png')
if a is not None:# gravata moderna -> peitilho branco de advogado antigo
    G=lambda L:np.int32([((430+x/7.5)*16,(40+y/7.5)*16) for x,y in L])
    for L in([(470,1235),(530,1250),(530,1500),(420,1480)],[(530,1250),(600,1240),(655,1490),(535,1502)]):cv2.fillPoly(a,[G(L)],(236,244,250),cv2.LINE_AA,4);cv2.polylines(a,[G(L)],True,(14,12,14),1,cv2.LINE_AA,4)
    cv2.imwrite(I+'a_defensor_ok.png',a)
# frades dormindo: sem o quarto frade fantasma nem a corda que amarrava todos -> moita na frente
a=cv2.imread(I+'a_dormem.png')
if a is not None:
    o=a.copy();m=np.zeros(a.shape[:2],np.uint8);cv2.rectangle(m,(606,254),(634,270),255,-1);cv2.rectangle(m,(494,250),(502,264),0,-1);w=cv2.GaussianBlur(m/255.,(0,0),1.)[...,None];a=(a*(1-w)+np.float32([18,26,38])*w).astype(np.uint8)
    cv2.rectangle(a,(751,262),(758,274),(16,24,36),-1);a=cv2.resize(a[122:526,38:756],(1024,576),interpolation=cv2.INTER_LANCZOS4);cv2.imwrite(I+'a_dormem_ok.png',a)# recorte: o quarto frade fica fora
# vaca da volta: tinha cinco pernas e um papel preso nas costas
a=cv2.imread(I+'v_volta.png')
if a is not None:
    X=lambda x:190+x/4.6;Y=lambda y:370+y/4.6;Z=lambda L:np.int32([(X(x)*16,Y(y)*16) for x,y in L]);o=a.copy()
    x0,x1=int(X(592)),int(X(668));d0,d1=int(X(655)),int(X(906));f=o.copy();f[:,d0:d1]=cv2.resize(o[:,x0:x1][:,::-1],(d1-d0,o.shape[0]),interpolation=cv2.INTER_CUBIC)
    m=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(m,[Z([(706,215),(790,190),(850,185),(903,200),(903,300),(895,470),(898,600),(870,690),(830,752),(760,775),(700,745),(662,640),(680,540),(712,480),(712,370),(706,290)])],255,cv2.LINE_AA,4);w=(m/255.)[...,None];a=a*(1-w)+f*w
    m[:]=0;cv2.fillPoly(m,[Z([(722,190),(800,182),(905,178),(905,232),(820,246),(735,232)])],255,cv2.LINE_AA,4);w=(m/255.)[...,None];a=a*(1-w)+np.float32([12,8,10])*w
    P=lambda L:np.int32([((490+(x-1426)/6.317)*16,(110+y/6.32)*16) for x,y in L]);m[:]=0;cv2.fillPoly(m,[P([(1560,262),(1890,118),(1955,112),(2032,240),(2000,312),(1865,335),(1808,650),(1628,650),(1590,440),(1572,330)])],255,cv2.LINE_AA,4);w=(m/255.)[...,None]
    s=np.repeat(cv2.GaussianBlur(o[:,592:600].astype(np.float32).mean(1,keepdims=True),(1,9),0),a.shape[1],1);a=a*(1-w)+s*w;a=a.clip(0,255).astype(np.uint8)
    B=[(1645,700),(1628,610),(1655,585),(1680,590),(1700,560),(1735,566),(1760,545),(1790,560),(1812,556),(1830,590),(1850,640),(1840,700)];cv2.fillPoly(a,[P(B)],tuple(int(v) for v in np.median(o[215:222,526:545].reshape(-1,3),0)),cv2.LINE_AA,4);cv2.polylines(a,[P(B[1:-1])],False,(16,20,14),1,cv2.LINE_AA,4);cv2.imwrite(I+'v_volta_ok.png',a)
# dono: o homem saía da moldura e sobrava uma tira branca à esquerda
a=cv2.imread(I+'v_dono.png')
if a is not None:cv2.imwrite(I+'v_dono_ok.png',a[21:553,27:1001])
# exames: fundo branco vazio -> verde com raios e retícula, só na área ligada à borda
a=cv2.imread(I+'v_exames.png')
if a is not None:
    h,w0=a.shape[:2];w=(cv2.erode(a,np.ones((2,2))).min(2)>236).astype(np.uint8);f=np.zeros((h+2,w0+2),np.uint8)
    for x,y in[(5,5),(w0//2,6),(w0-5,5),(8,300),(w0-5,300),(5,h-5),(w0-5,h-5),(697,265),(703,272)]:
        if w[y,x]:cv2.floodFill(w,f,(x,y),0,flags=4|cv2.FLOODFILL_MASK_ONLY|(255<<8))
    m=cv2.dilate(f[1:-1,1:-1],np.ones((3,3)));Yg,Xg=np.mgrid[:h,:w0].astype(np.float32);d=np.hypot(Xg-430,Yg-300);an=np.arctan2(Yg-300,Xg-430)
    g=np.float32([120,205,150])*(1.08-.42*np.clip(d/620,0,1))[...,None]*np.where(np.sin(an*18)>0,1.,.90)[...,None];p=np.hypot((Xg+Yg)%14-7,(Xg-Yg)%14-7)<np.clip((d-260)/62,0,5.6);g=np.where(p[...,None],g*.80,g)
    J=np.zeros_like(m);Q=lambda L:cv2.fillPoly(J,[np.int32([((660+x/4)*16,(130+y/4)*16) for x,y in L])],255,cv2.LINE_AA,4)
    Q([(205,435),(222,440),(262,480),(288,508),(225,570),(165,625),(115,625),(115,540),(150,480)]);Q([(712,262),(730,262),(790,340),(822,430),(850,530),(838,610),(800,622),(796,520),(800,450),(770,350)]);m=np.where(J>127,np.where(a.min(2)>120,255,m),m).astype(np.uint8)
    m=(m/255.)[...,None];a=(a*(1-m)+a/255.*g.clip(0,255)*m).clip(0,255).astype(np.uint8);cv2.imwrite(I+'v_exames_ok.png',a)
# caminhão do circo: tinha uma cabine em cada ponta
a=cv2.imread(I+'u_circo.png')
if a is not None:
    o=a.copy();y0,y1=228,324
    s=o[y0:y1,572:606].astype(np.float32)
    f=cv2.resize(np.hstack([s[:,::-1],s])[:,4:],(39,y1-y0),interpolation=cv2.INTER_CUBIC);a[y0:y1,606:645]=f.clip(0,255)
    a[y0:y1,663:670]=np.repeat(cv2.GaussianBlur(s,(1,5),0).mean(1,keepdims=True),7,1).clip(0,255);cv2.line(a,(669,236),(669,290),(20,18,30),1,cv2.LINE_AA);cv2.imwrite(I+'u_circo_ok.png',a)
# portão da prisão: a jaula entrava pela cabine do caminhão -> cabine fechada na frente dela
a=cv2.imread(I+'u_portao.png')
if a is not None:
    S=4;y0,y1,x0,x1=280,540,180,610;c=cv2.resize(a[y0:y1,x0:x1],None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC);kx,ky=430/1000*S,260/500*S
    P=lambda *L:np.int32([(x*kx,(y-500)*ky) for x,y in L]);K=(22,26,24);ol,oe,oc=(96,122,112),(70,92,84),(124,150,138);vi=(214,190,150)
    def pol(L,cor,e=6):cv2.fillPoly(c,[P(*L)],cor,cv2.LINE_AA);e and cv2.polylines(c,[P(*L)],True,K,e,cv2.LINE_AA)
    pol([(330,668),(345,652),(440,650),(520,656),(532,668),(534,752),(330,742)],ol);pol([(334,656),(345,652),(440,650),(520,656),(530,667),(440,664),(334,668)],oc,4)
    pol([(326,676),(430,675),(448,738),(326,740)],vi,0);cv2.line(c,tuple(P((430,675))[0]),tuple(P((448,738))[0]),K,5,cv2.LINE_AA);cv2.line(c,tuple(P((330,675))[0]),tuple(P((430,675))[0]),K,5,cv2.LINE_AA);cv2.line(c,tuple(P((326,741))[0]),tuple(P((448,740))[0]),K,5,cv2.LINE_AA)
    pol([(462,678),(516,680),(518,734),(474,734)],(186,160,122));pol([(470,684),(488,684),(480,726),(476,726)],(232,214,184),0);pol([(350,682),(372,682),(356,732),(334,732)],(240,224,196),0);pol([(520,672),(532,672),(533,748),(521,748)],oe,0)
    pol([(322,670),(334,670),(331,742),(318,742)],ol,4)
    cv2.line(c,tuple(P((488,756))[0]),tuple(P((508,756))[0]),K,6,cv2.LINE_AA);a[y0:y1,x0:x1]=cv2.resize(c,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA);cv2.imwrite(I+'u_portao_ok.png',a)
olhos('u_mao',[(790,230,5),(561,231,5)])
# ursa na piscina: peito com cara de gente -> pelo por cima
a=cv2.imread(I+'u_piscina.png')
if a is not None:
    S=4;R=(slice(190,430),slice(440,740));c=cv2.resize(a[R],None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
    L=np.int32([(300,265),(420,320),(470,325),(560,300),(665,285),(690,385),(702,470),(712,560),(690,600),(600,725),(510,800),(478,870),(470,950),(320,950),(290,860),(265,740),(268,640),(285,575),(262,520),(262,440),(285,350)])
    m=np.zeros(c.shape[:2],np.uint8);cv2.fillPoly(m,[L],255);w=cv2.GaussianBlur(m/255.,(0,0),5)[...,None]
    yy,xx=np.mgrid[:960,:1200].astype(np.float32);k=np.clip(1-np.hypot((xx-450)/210,(yy-560)/360),0,1)[...,None]
    b=np.float32([44,84,142])*(1-k)+np.float32([82,146,206])*k;c=c*(1-w)+b*w;c=c.clip(0,255).astype(np.uint8);rg=np.random.default_rng(9);I2=cv2.erode(m,np.ones((13,13)))
    for i in range(520):
        x,y=rg.uniform(265,710),rg.uniform(270,945);l=rg.uniform(16,38);dx=(x-460)*.05+rg.uniform(-4,4);x2,y2=x+dx,y+l
        if not(0<=int(y2)<960 and I2[int(y),int(x)] and I2[int(y2),int(x2)]):continue
        q=i%3;cor=[(24,44,82),(60,112,172),(14,24,46)][q];cv2.line(c,(int(x),int(y)),(int(x2),int(y2)),cor,[3,4,2][q],cv2.LINE_AA)
    a[R]=cv2.resize(c,(300,240),interpolation=cv2.INTER_AREA);cv2.imwrite(I+'u_piscina_ok.png',a)
# refúgio: eram dois sóis -> a serra fica lisa na frente do sol grande
a=cv2.imread(I+'u_novo.png')
if a is not None:
    P=lambda L:np.int32([((560+x/6)*16,(210+y/6)*16) for x,y in L]);o=a.astype(np.float32)
    A=[(145,212),(300,180),(420,146),(500,137),(620,142),(780,160),(780,304),(640,322),(525,345),(330,316),(110,280)];B=[(105,290),(330,325),(495,352),(300,398),(100,455)]
    c0,c1=np.float32([212,176,196]),np.float32([200,160,176]);Yg=np.mgrid[:576,:1024][0].astype(np.float32)
    for L,ca,cb in((A,(206,186,226),(200,152,176)),(B,(196,156,180),(206,170,206))):
        m=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(m,[P(L)],255,cv2.LINE_AA,4);w=(m/255.)[...,None];t=np.clip((Yg-232)/34,0,1)[...,None];o=o*(1-w)+(np.float32(ca)*(1-t)+np.float32(cb)*t)*w
    a=o.clip(0,255).astype(np.uint8)
    for L in([(145,207),(300,176),(420,141),(500,131),(620,136),(780,156)],[(95,278),(330,320),(525,352)],[(100,462),(300,408),(525,355),(640,328),(780,304)]):cv2.polylines(a,[P(L)],False,(52,40,92),1,cv2.LINE_AA,4)
    cv2.imwrite(I+'u_novo_ok.png',a)
# saída da prisão: a jaula do caminhão estava sem grade atrás
a=cv2.imread(I+'u_sai.png')
if a is not None:
    P=lambda x,y:(int((560+x/3.529)*16),int((100+(y-540)/3.529)*16))
    for i in range(1,11):
        t=i/11;p,q=P(185+t*(1000-185),696+t*46),P(228+t*(1068-228),1335+t*18);cv2.line(a,p,q,(24,16,18),5,cv2.LINE_AA,4);cv2.line(a,p,q,(126,104,112),2,cv2.LINE_AA,4)
    p,q=P(190,1010),P(1040,1040);cv2.line(a,p,q,(24,16,18),5,cv2.LINE_AA,4);cv2.line(a,p,q,(140,116,122),2,cv2.LINE_AA,4);cv2.imwrite(I+'u_sai_ok.png',a)
# ratos: a versão com os quatro policiais da narração
a=cv2.imread(I+'i_juiz_2511.png')
if a is not None:cv2.imwrite(I+'i_juiz_ok.png',a[5:568,7:1008])
JA.add('i_juiz');olhos('i_juiz',[(739.5,91,1.9),(717,92,1.7),(336.8,110.6,1.3)])
# trocas: gato de quatro patas, portão aberto e fila do hospital sem bicho misturado
import shutil
for n,k in(('e_volta','n_volta_1'),('e_portao','n_portao_1'),('o_filahosp','n_fila_1')):
    if os.path.exists(I+k+'.png'):shutil.copy(I+k+'.png',I+n+'_ok.png')
# jornal: a página estava em branco
from PIL import Image,ImageDraw,ImageFont
import glob
a=cv2.imread(I+'o_jornal_ok.png')
if a is not None:
    W,H=900,900;p=Image.new('RGB',(W,H),(255,255,255));d=ImageDraw.Draw(p);F=[f for f in glob.glob('/home/user/jogo/outros/**/Bangers*.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/Bangers*.ttf',recursive=True)+glob.glob('/tmp/claude-0/outros/**/Bangers*.ttf',recursive=True)+glob.glob('/dev/shm/**/Bangers*.ttf',recursive=True)][0]
    f=ImageFont.truetype(F,210);w=d.textlength('JORNAL',font=f);d.text(((W-w)/2,110),'JORNAL',font=f,fill=(24,20,26));d.rectangle((60,340,840,350),fill=(24,20,26));d.rectangle((60,400,430,660),fill=(196,192,196),outline=(24,20,26),width=6)
    for i in range(9):d.rectangle((470,405+i*30,840-(90 if i%4==3 else 0),413+i*30),fill=(120,116,122))
    for i in range(5):d.rectangle((60,700+i*30,430,708+i*30),fill=(120,116,122));d.rectangle((470,700+i*30,840-(120 if i==4 else 0),708+i*30),fill=(120,116,122))
    M=cv2.getPerspectiveTransform(np.float32([(0,0),(W,0),(W,H),(0,H)]),np.float32([(652,212),(886,186),(897,384),(686,452)]))
    q=cv2.warpPerspective(np.array(p)[:,:,::-1],M,(a.shape[1],a.shape[0]),flags=cv2.INTER_AREA,borderValue=(255,255,255));m=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(m,[np.int32([(656,222),(740,216),(800,222),(842,214),(876,194),(896,366),(792,444),(690,440)])],255);m[a.min(2)<215]=0
    w=cv2.GaussianBlur(m/255.,(3,3),0)[...,None];a=(a*(1-w)+q*w).astype(np.uint8);cv2.imwrite(I+'o_jornal_ok.png',a)
# presos na vitrine: sem coldre nem bolsa de cinto (pareciam guardas)
a=cv2.imread(I+'e_vidro.png')
if a is not None:
    for x0,x1,y0,y1,dx in((345,357,268,318,-13),(408,416,268,292,8),(819,826,250,284,9)):a[y0:y1,x0:x1]=a[y0:y1,x0+dx:x1+dx]
    cv2.imwrite(I+'e_vidro_ok.png',a)
# ursa e a maçã: some o canudinho entre a boca e a fruta
import os as _o
p_=I+('u_presos_ok.png' if _o.path.exists(I+'u_presos_ok.png') else 'u_presos.png');a=cv2.imread(p_)
if a is not None:
    b=a.copy();y=np.arange(292,307);pf=np.median(a[292:307,531:537],1);
    b[292:307,538:570]=pf[:,None]
    b[306:316,529:546]=a[317:327,529:546]
    b[306:316,528:533]=b[306:316,534:539]
    cv2.imwrite(I+'u_presos_ok.png',b)
