"""cardume.py : o gerador sempre vira as tainhas para o boto; aqui o cardume é remontado fugindo dele (b_cardume_61.png -> b_cardume.png)"""
import cv2,numpy as np,sys
D='/tmp/claude-0/outros/ep7-empregos/imagens/';a=cv2.imread(D+'b_cardume_61.png');H,W=a.shape[:2];X0,Y0,X1,Y1=604,14,1002,561
h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);e=1.3725
def peixe(Q):
    p=np.array([(x/e+600,y/e+10) for x,y in Q],np.float32);z=np.zeros((H,W),np.uint8);cv2.fillPoly(z,[p.round().astype(np.int32)],255)
    m=((z>0)&((h[...,1]<100)|(h[...,2]<70))).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(7,7)));ct,_=cv2.findContours(m,0,2);k=max(ct,key=cv2.contourArea);m[:]=0;cv2.drawContours(m,[k],-1,255,-1)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(5,5)));x,y,w,q=cv2.boundingRect(m);s=(slice(y-2,y+q+2),slice(x-2,x+w+2));f=cv2.resize(a[s],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC);g=cv2.resize(cv2.GaussianBlur(m[s],(0,0),.7),None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC);return f[:,::-1],g[:,::-1]
P=[peixe(Q) for Q in(
 [(268,640),(300,616),(360,606),(440,610),(490,625),(530,602),(536,700),(500,680),(440,684),(380,698),(300,680)],
 [(262,520),(300,494),(380,480),(450,484),(502,502),(536,476),(548,480),(546,570),(500,552),(440,562),(330,562),(280,545)],
 [(290,136),(320,108),(380,92),(420,94),(462,96),(488,64),(500,66),(500,132),(470,130),(440,140),(380,154),(320,154)],
 [(360,74),(390,42),(430,30),(480,30),(505,8),(526,14),(526,62),(492,50),(460,66),(420,84),(380,88)])]
# recorte justo, no contorno preto (coordenadas do recorte ampliado 4x e virado, vezes 1/1.048)
J=[[(28,14),(60,30),(120,62),(165,110),(190,118),(240,95),(300,62),(380,42),(480,33),(560,42),(630,62),(690,80),(742,112),(738,128),(700,165),(640,190),(560,208),(520,216),(475,253),(462,240),(470,217),(380,216),(330,236),(275,226),(280,205),(200,165),(160,155),(110,190),(50,240),(40,232),(78,160),(85,140),(50,70)],
 [(13,12),(60,50),(130,90),(155,112),(200,105),(260,75),(330,48),(420,34),(520,35),(610,50),(700,75),(760,105),(790,130),(775,160),(720,190),(640,215),(560,232),(440,235),(340,222),(300,240),(262,222),(262,205),(180,165),(140,155),(90,200),(45,245),(35,235),(72,165),(75,145),(45,85)],
 [(40,10),(70,40),(110,80),(125,98),(170,97),(240,78),(320,75),(400,90),(480,122),(540,160),(574,205),(560,225),(520,245),(440,247),(350,245),(290,225),(245,212),(215,215),(195,200),(150,142),(110,125),(60,155),(20,178),(15,165),(40,130),(45,110),(38,60)],
 [(18,12),(45,30),(75,60),(95,72),(160,62),(240,60),(310,78),(380,110),(430,160),(445,190),(430,205),(340,206),(280,205),(190,182),(130,142),(90,97),(60,110),(15,128),(8,118),(32,95),(33,70)]]
def justo(p,Q):f,g=p;m=np.zeros(g.shape,np.uint8);cv2.fillPoly(m,[(np.array(Q)*1.048).round().astype(np.int32)],255);return f,cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3),np.uint8)),(0,0),1.5)
P=[justo(p,q) for p,q in zip(P,J)]
if 'ver' in sys.argv:
    o=[]
    for f,g in P:c=np.full((420,900,3),(200,60,220),np.uint8);k=(g[...,None]/255.);y,x=min(420,f.shape[0]),min(900,f.shape[1]);c[:y,:x]=(f*k+c[0,0]*(1-k))[:y,:x];o.append(c)
    cv2.imwrite('/dev/shm/ep7/t/px.jpg',np.vstack([np.hstack(o[:2]),np.hstack(o[2:])]));sys.exit()
b=a.astype(np.float32);t,u=125,462;R=X1-X0;esp=b[:,X0-R:X0][:,::-1].copy();N=np.random.default_rng(3).normal(0,1.6,(H,R,1))
b[Y0:t,X0:X1]=esp[Y0:t];b[u:Y1,X0:X1]=esp[u:Y1]
lado=cv2.GaussianBlur(b[:,X0-34:X0-4].mean(1,keepdims=True),(1,31),0);lado[230:292]=np.linspace(0,1,62,dtype=np.float32)[:,None,None]*(lado[292]-lado[230])+lado[230];top=cv2.GaussianBlur(b[t-6:t,X0:X1].mean(0,keepdims=True),(61,1),0);bai=cv2.GaussianBlur(b[u-9:u-5,X0-R:X0-20].mean(0,keepdims=True),(61,1),0);bai=cv2.resize(bai[:,::-1],(R,1))
v=np.linspace(0,1,u-t,dtype=np.float32)[:,None,None];x=np.linspace(0,1,R,dtype=np.float32)[None,:,None];S=(1-v)*top+v*bai;dif=lado[t:u]-S[:,:1];b[t:u,X0:X1]=S+dif*(1-x)**2+N[t:u]
yy=np.arange(t,u,dtype=np.float32)[:,None,None];dd=np.arange(R,dtype=np.float32)[None,:,None];w=np.clip((176-yy)/50,0,1)*np.clip((330-dd)/60,0,1);w=np.maximum(w,np.clip((226-yy)/90,0,1)*np.clip((78-dd)/30,0,1));b[t:u,X0:X1]=b[t:u,X0:X1]*(1-w)+esp[t:u]*w
for y in(t,u):
    s=b[y-7:y+7,X0:X1].copy();b[y-7:y+7,X0:X1]=cv2.GaussianBlur(s,(1,9),0) if y==t else s
# o fundo do mar da região copiada começa na linha do chão
L=[]
def poe(i,x,y,s,rot,som,cor=(120,120,18)):
    f,g=P[i];q,w=f.shape[:2];M=cv2.getRotationMatrix2D((w/2,q/2),rot,s/4);M[0,2]+=x-w/2;M[1,2]+=y-q/2;k=4
    M4=M*k;F=cv2.resize(cv2.warpAffine(f,M4,(W*k,H*k),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)[:,560*k:],(W-560,H),interpolation=cv2.INTER_AREA).astype(np.float32);G=cv2.resize(cv2.warpAffine(g,M4,(W*k,H*k))[:,560*k:],(W-560,H),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255
    G[:,X1-560:]=0;G[:Y0]=0;F=F*(1-som)+np.float32(cor)*som;b[:,560:]=b[:,560:]*(1-G)+F*G
for i,x,y,s,r,o in((3,700,120,.8,8,.55),(2,790,88,.8,4,.55),(2,905,70,.8,6,.55),(1,985,120,.85,0,.55),(0,735,205,.8,3,.5),(1,860,165,.8,2,.5),(3,960,215,.85,5,.5),(2,705,330,.8,-3,.5),(2,800,290,.8,0,.5),(1,915,300,.8,-2,.5),(1,1000,330,.8,0,.5),(0,745,425,.8,-6,.5),(3,870,440,.8,-4,.5),(2,975,455,.8,-4,.5),
 (2,742,150,1,5,.18),(1,850,120,1,4,.16),(1,975,160,1,3,.14),(2,712,262,1,1,.2),(3,815,225,1.05,3,.14),(0,935,255,1,1,.12),(1,740,372,1,-3,.18),(1,850,345,1.08,-1,.08),(2,985,385,1.1,-2,.08),(0,800,455,1.08,-5,.08),(2,925,430,1.1,-4,.05),(3,880,495,1.1,-3,0),(1,985,498,1.12,-3,0)):poe(i,x,y,s,r,o)
b[:,:X0-44]=a[:,:X0-44];b[:,X1:]=a[:,X1:];b[:Y0]=a[:Y0];b[Y1:]=a[Y1:];cv2.imwrite(D+'b_cardume.png',np.clip(b,0,255).astype(np.uint8))
