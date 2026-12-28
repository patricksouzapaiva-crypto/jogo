"""cor.py : acerta cor de bicho sem redesenhar (bruto/NOME.png -> imagens/NOME.png)"""
import sys,cv2,numpy as np
D='/tmp/claude-0/outros/ep7-empregos/'
def caixa():# a Felicia nasceu branca : corpo, nuca e patas marrons como nas outras cenas
    i=cv2.imread(D+'bruto/f_caixa.png').astype(np.float32);z=lambda P:np.array([[round((350+x/4)*16),round((230+y/4)*16)] for x,y in P],np.int32)
    def masc(P,b):
        m=np.zeros(i.shape[:2],np.float32);cv2.fillPoly(m,[z(P)],1,cv2.LINE_AA,4);return cv2.GaussianBlur(m,(0,0),b)
    corpo=masc([(250,420),(330,340),(425,320),(430,420),(470,445),(420,500),(440,560),(470,590),(440,620),(380,575),(340,530),(300,500)],.7)
    nuca=masc([(500,262),(620,262),(740,280),(770,330),(735,372),(700,392),(680,350),(640,395),(590,372),(540,385),(505,440),(440,450),(430,400),(470,300)],2.0)
    ore=np.maximum(masc([(440,320),(500,315),(535,370),(520,430),(470,435),(432,400)],1),masc([(765,300),(800,285),(825,320),(822,400),(790,385),(770,350)],1))
    pat=np.maximum(masc([(455,585),(540,565),(580,610),(560,665),(500,650)],.6),masc([(790,555),(850,535),(890,570),(870,625),(815,610)],.6))
    hsv=cv2.cvtColor(i.astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32);palha=np.clip((hsv[...,1]-95)/40,0,1)*(hsv[...,2]>120)
    m=np.maximum(corpo*(1-palha),nuca*(1-.0*ore));m*=1-.75*ore*(hsv[...,1]>60)
    for k,cor in((m,(70,92,128)),(pat,(84,100,132))):i*=1-k[...,None]*(1-np.array(cor,np.float32)/255*1.05)
    j=cv2.resize(i.clip(0,255).astype(np.uint8),None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC);B=[(446,446),(505,436),(542,386),(590,374),(640,392),(680,352),(700,388),(735,370),(768,336)];rn=np.random.default_rng(4)
    for (x0,y0),(x1,y1) in zip(B,B[1:]):# pelinhos de nanquim na divisa do marrom com o creme
        n=max(2,int(np.hypot(x1-x0,y1-y0)/9))
        for k in range(n):
            u=k/n;x=1400+x0+(x1-x0)*u;y=920+y0+(y1-y0)*u;dx=rn.uniform(-4,4)+(x-1400-640)*.02;l=rn.uniform(13,24)
            cv2.fillPoly(j,[np.array([[x-2.2,y-l*.6],[x+2.2,y-l*.6],[x+dx,y+l*.5]],np.int32)],(38,48,70),cv2.LINE_AA)
    i=cv2.resize(j,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
    cv2.imwrite(D+'imagens/f_caixa.png',i)
def babuino():# verde demais : pelo castanho acinzentado
    i=cv2.imread(D+'bruto/r_babuino.png');h=cv2.cvtColor(i,cv2.COLOR_BGR2HSV).astype(np.float32);H=h[...,0]
    m=((H>17)&(H<45)&(h[...,1]>40)).astype(np.float32);m[:160,:]*=(np.arange(768)[None]>0);m=cv2.GaussianBlur(m,(0,0),.6)
    olho=np.zeros_like(m);cv2.rectangle(olho,(272,126),(350,150),1,-1);m*=1-olho
    n=h.copy();n[...,0]=H-(H-15)*.72;n[...,1]*=.72;n[...,2]=np.clip(n[...,2]*1.12,0,255);n=cv2.cvtColor(n.clip(0,255).astype(np.uint8),cv2.COLOR_HSV2BGR).astype(np.float32)
    cv2.imwrite(D+'imagens/r_babuino.png',(i*(1-m[...,None])+n*m[...,None]).clip(0,255).astype(np.uint8))
def implora():# a Felicia aqui saiu ruiva e sem coleira
    i=cv2.imread(D+'bruto/f_implora.png');h=cv2.cvtColor(i,cv2.COLOR_BGR2HSV).astype(np.float32);z=np.zeros(i.shape[:2],np.float32)
    cv2.fillPoly(z,[np.array([(215,160),(290,150),(330,175),(262,215),(275,262),(300,300),(300,480),(385,520),(370,545),(200,562),(60,540),(62,400),(110,320),(180,250)],np.int32)],1)
    m=z*((h[...,0]<13)&(h[...,1]>95)&(h[...,2]<185)).astype(np.float32);m=cv2.GaussianBlur(m,(0,0),.7);n=h.copy();n[...,0]=n[...,0]*.6+6;n[...,1]*=.72;n[...,2]*=.74
    n=cv2.cvtColor(n.clip(0,255).astype(np.uint8),cv2.COLOR_HSV2BGR).astype(np.float32);i=(i*(1-m[...,None])+n*m[...,None]).clip(0,255).astype(np.uint8)
    j=cv2.resize(i,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC);u=np.linspace(0,1,40)[:,None];A,B,C=(np.array(p,float) for p in((194,245),(236,285),(296,265)));c=((1-u)**2*A+2*u*(1-u)*B+u*u*C)*4
    for q,cor,w in((0,(12,8,10),46),(0,(38,34,196),34),(-7,(84,82,236),7)):cv2.polylines(j,[np.round((c+[0,q])*8).astype(np.int32)],False,cor,w,cv2.LINE_AA,3)
    cv2.imwrite(D+'imagens/f_implora.png',cv2.resize(j,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA))
for f in sys.argv[1:]:globals()[f]()
