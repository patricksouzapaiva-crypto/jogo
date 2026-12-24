"""Encaixa a capa oficial do canal na faixa que o YouTube mostra (centro 1546x423 de 2560x1440). encaixa_capa.py entrada saida.png [escala]
A arte não é redesenhada: letreiro + personagem reduzidos no centro; os cantos originais ficam para a TV."""
import sys,cv2,numpy as np
from PIL import Image
i=np.array(Image.open(sys.argv[1]).convert('RGB').resize((2560,1440))).astype(np.float32);H,W=i.shape[:2];e=float(sys.argv[3]) if len(sys.argv)>3 else .47
Y,X=np.mgrid[0:H,0:W].astype(np.float32);G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
# apaga letreiro e personagem do fundo; sobram pinceladas, globo, olho, foguete e interrogações dos lados
m=np.zeros((H,W),np.float32);cv2.fillPoly(m,[np.int32([(330,40),(1960,40),(2290,330),(2320,560),(2320,900),(2280,1130),(2180,1330),(1700,1330),(1180,1290),(280,1290),(315,1160),(300,980),(330,860),(250,700),(290,300)])],1);f=i*(1-G(m,12)[...,None])
# letreiro + personagem: recorte com borda esfumada sobre o preto da própria arte
x0,y0,x1,y1=215,95,2370,1345;r=i[y0:y1,x0:x1];h,w=r.shape[:2];yy,xx=np.mgrid[0:h,0:w].astype(np.float32);d=np.minimum(np.minimum(xx,w-1-xx),np.minimum(yy,h-1-yy));a=np.clip(d/105,0,1);a=a*a*(3-2*a)
# tira o olho e o foguete, que ficam nos cantos da direita
q=np.ones((H,W),np.float32);cv2.fillPoly(q,[np.int32([(2325,0),(2560,0),(2560,1440),(2290,1440),(2290,900),(2325,700)])],0);a*=G(q,10)[y0:y1,x0:x1]
nw,nh=int(w*e),int(h*e);r=cv2.resize(r,(nw,nh),interpolation=cv2.INTER_AREA);a=cv2.resize(a,(nw,nh),interpolation=cv2.INTER_AREA)[...,None]
# pinceladas secas na diagonal e pontinhos, nas cores da arte, no espaço que ficou preto
R=np.random.RandomState(4);livre=G(m,40)[...,None];t=np.float32(np.zeros((H,W,3)));an=np.deg2rad(-24);U=X*np.cos(an)+Y*np.sin(an);V=-X*np.sin(an)+Y*np.cos(an);ro=(104,14,190);am=(255,190,0)
def ruido(fu,fv,k):
    z=R.rand(256,256).astype(np.float32);return cv2.remap(z,((U/fu+k*17)%255).astype(np.float32),((V/fv+k*31)%255).astype(np.float32),cv2.INTER_LINEAR)
def risco(cx,cy,l,g,cor,k):
    u0=cx*np.cos(an)+cy*np.sin(an);v0=-cx*np.sin(an)+cy*np.cos(an);u=(U-u0)/l;v=V-v0+18*np.sin(u*2.2+k);p=np.clip(1-np.abs(u)**2.6,0,1)**.5
    n=ruido(150,5,k)*.65+ruido(420,16,k+3)*.35;b=np.clip((g*p*(.72+.5*n)-np.abs(v))/3,0,1)*np.clip((n+.62*(1-np.clip((u+.1),0,1)*1.25)-.45)*9,0,1);t[:]=t*(1-b[...,None])+np.array(cor,np.float32)*b[...,None]
L=[(560,560,420,46,ro),(430,700,300,17,am),(640,860,330,34,ro),(520,935,240,13,am),(1990,560,360,40,ro),(2080,640,260,15,am),(1930,850,400,48,ro),(2060,800,240,14,am),(900,330,520,54,ro),(760,255,360,20,am),(1650,300,480,46,ro),(1800,205,300,18,am),(900,1130,500,50,ro),(1050,1190,380,22,am),(1700,1120,480,54,ro),(1560,1050,300,14,am)]
for k,(cx,cy,l,g,c) in enumerate(L):risco(cx,cy,l,g,c,k)
for cx,cy,rr,c in((640,700,150,ro),(1900,720,170,ro),(1300,260,170,ro),(1280,1170,170,am)):
    d=np.hypot((X%22)-11,(Y%22)-11);z=np.clip(1-np.hypot(X-cx,(Y-cy)*1.2)/rr,0,1);b=np.clip(7*z**.5-d,0,1)[...,None];t=t*(1-b)+np.array(c,np.float32)*b
f=f*(1-0*livre)+t*np.clip(livre*1.15-.1,0,1)
px,py=(W-nw)//2,(H-nh)//2+int(4);o=np.clip(f,0,255);v=np.zeros((H,W),np.float32);v[py:py+nh,px:px+nw]=cv2.resize(1-np.clip(np.hypot((xx/w-.5)*1.72,(yy/h-.5)*1.72),0,1)**6,(nw,nh));o*=1-G(v,14)[...,None]*.96
j=o[py:py+nh,px:px+nw];o[py:py+nh,px:px+nw]=np.maximum(j*(1-a**2),r*a);o=np.clip(o,0,255).astype(np.uint8);Image.fromarray(o).save(sys.argv[2])
