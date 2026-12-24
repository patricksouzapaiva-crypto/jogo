"""Capa "trio de heróis": fundo branco, bichos em traço de HQ, tamarutaca no centro. capa_herois.py saida.png [pol1|fal2]"""
import sys,cv2,numpy as np
from hq import *
from PIL import Image,ImageDraw,ImageFont
W,H=2560,1440
def poe(b,c,x,y,e=1.,ang=0,esp=False):
    """Cola c (BGRA) com o centro em x,y."""
    if esp:c=c[:,::-1]
    h,w=c.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),ang,e);M[:,2]+=[x-w/2,y-h/2]
    c=c.astype(np.float32);a=c[...,3:]/255;pm=np.dstack([c[...,:3]*a,a]);o=cv2.warpAffine(pm,M,(W,H),flags=cv2.INTER_AREA if e<1 else cv2.INTER_CUBIC);al=np.clip(o[...,3:],0,1);b[:]=b*(1-al)+np.clip(o[...,:3],0,255)*al
def cat(P,n=16,f=True):
    m=len(P);P=np.array(P,float);o=[]
    for i in range(m if f else m-1):
        a,b,c,d=[P[(i+k)%m] if f else P[min(max(i+k,0),m-1)] for k in(-1,0,1,2)];t=np.linspace(0,1,n,False)[:,None];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return np.vstack(o+([] if f else [P[-1:]]))
def capa_pano(b,P,dobras,cor,w=9):
    """Capa de herói: silhueta P (px), dobras = linhas de cima para baixo; sombra ao lado de cada uma."""
    m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.int32(cat(P)*8)],255,cv2.LINE_AA,3);cor=np.array(cor,np.float32);so=np.zeros((H,W),np.float32);lu=so.copy();li=np.zeros((H,W),np.uint8)
    for i,(q,l) in enumerate(dobras):
        Q=cat(q,20,False);n=len(Q);D_=np.array([l,0.])
        s=np.zeros((H,W),np.uint8);k=np.linspace(0,1,n)[:,None]**.8;cv2.fillPoly(s,[np.int32(np.vstack([Q,(Q+D_*k)[::-1]])*8)],255,cv2.LINE_AA,3);so=np.maximum(so,s/255.)
        s=np.zeros((H,W),np.uint8);cv2.fillPoly(s,[np.int32(np.vstack([Q-D_*k*.15,(Q-D_*k*.55)[::-1]])*8)],255,cv2.LINE_AA,3);lu=np.maximum(lu,s/255.)
        for j in range(n-1):cv2.line(li,tuple(int(v) for v in Q[j]),tuple(int(v) for v in Q[j+1]),255,max(3,int(w*(.35+.9*np.sin(np.pi*j/n)))),cv2.LINE_AA)
    o=cor*(1-.52*so[...,None]);o=o+(255-o)*.30*(lu*(1-so))[...,None];l=G(li.astype(np.float32),1)[...,None]/255;o=o*(1-l)+TI*l
    e=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*w+3,)*2)).astype(np.float32)[...,None]/255;a=m.astype(np.float32)[...,None]/255;b[:]=b*(1-e)+TI*e;b[:]=b*(1-a)+o*a
def corpo(e=2.):
    """Corpo de lutador (desenho livre) sem a cabeça, pintado; punhos crescidos."""
    c=cv2.imread(D+'corpo.png',-1);c=c[:700];c=cv2.resize(c,None,fx=e,fy=e,interpolation=cv2.INTER_CUBIC);h,w=c.shape[:2];a=c[...,3].astype(np.float32)/255;g=c[...,:3].mean(-1)/255*a
    Y,X=np.mgrid[0:h,0:w].astype(np.float32);x,y=X/e,Y/e
    cab=(x>308)&(x<540)&(y<178-.10*np.abs(x-425));a=np.where(cab,0,a)
    br=sm(.35,.65,g);d=cv2.distanceTransform((br>.5).astype(np.uint8),cv2.DIST_L2,5)/e;lz=sm(0,15,d)
    esc,med,cla=[np.array(k,np.float32) for k in((96,84,10),(168,150,28),(226,222,122))];cor=esc+(med-esc)*sm(0,.45,lz)[...,None]+(cla-med)*sm(.45,1,lz)[...,None]
    E1,M1,C1=[np.array(k,np.float32) for k in((14,18,176),(26,46,245),(140,170,255))];ve=E1+(M1-E1)*sm(0,.45,lz)[...,None]+(C1-M1)*sm(.45,1,lz)[...,None]
    t=np.maximum(sm(120,60,y+.18*np.abs(x-100))*(x<300),sm(195,120,y)*(x>640))[...,None];cor=cor*(1-t)+ve*t
    # sunga de herói
    cal=(sm(545,556,y-.10*np.abs(x-460)))[...,None];cor=cor*(1-cal)+(np.array((20,30,205),np.float32)*(.55+.6*lz[...,None]))*cal
    pr=cv2.distanceTransform((br<.5).astype(np.uint8),cv2.DIST_L2,5)/e;fu=sm(3.2,8,pr)[...,None];esc2=np.array((78,62,8),np.float32)*(1-t)+np.array((16,14,120),np.float32)*t;esc2=esc2*(1-cal)+np.array((12,14,120),np.float32)*cal
    o=cor*br[...,None]+(TI*(1-fu)+esc2*fu)*(1-br[...,None]);return np.dstack([np.clip(o,0,255),a*255]).astype(np.uint8)
def incha(c,cx,cy,f,r0,r1):
    """Cresce o que está em volta de (cx,cy) f vezes, sem emenda com o resto."""
    h,w=c.shape[:2];Y,X=np.mgrid[0:h,0:w].astype(np.float32);R=np.hypot(X-cx,Y-cy);k=1/f+(1-1/f)*sm(r0,r1,R);c=c.astype(np.float32);a=c[...,3:]/255;pm=np.dstack([c[...,:3]*a,c[...,3]]);o=cv2.remap(pm,cx+(X-cx)*k,cy+(Y-cy)*k,cv2.INTER_CUBIC);al=np.clip(o[...,3:],0,255);return np.dstack([np.clip(o[...,:3]/np.maximum(al/255,1e-3),0,255),al]).astype(np.uint8)
def casca(c,se=3):
    """Textura de casca: pintas claras, salpico de tinta e hachura nas sombras."""
    h,w=c.shape[:2];R=np.random.RandomState(se);b=c[...,:3].astype(np.float32);Y,X=np.mgrid[0:h,0:w].astype(np.float32);V=b.max(-1)
    n=G(R.rand(h,w).astype(np.float32),5);n=(n-n.mean())/n.std();b*=(1+.05*np.clip(n,-2,2))[...,None]
    ha=np.abs(((X*.75+Y+10*n)/13)%1-.5)*2;m=sm(150,95,V)*sm(45,70,V);l=(ha>.70)*m*.62;b=b*(1-l[...,None])+TI*l[...,None]
    p=np.zeros((h,w),np.uint8);q=p.copy()
    for _ in range(900):x,y=R.randint(0,w),R.randint(0,h);cv2.circle(p if _%3 else q,(x,y),R.randint(2,5) if _%3 else R.randint(4,10),255,-1,cv2.LINE_AA)
    p=(p/255.*sm(110,150,V)*.8)[...,None];q=(q/255.*sm(60,100,V)*.55)[...,None];b=b*(1-p)+TI*p;b=b*(1-q)+np.array((190,235,250),np.float32)*q;return np.dstack([np.clip(b,0,255).astype(np.uint8),c[...,3]])
def punho(c,e,cx):
    x0,y0,x1,y1=[int(v*e) for v in cx];p=c[y0:y1,x0:x1].copy();return limpa(p,.2)
def texto(b,L):
    i=Image.fromarray(np.clip(b,0,255).astype(np.uint8)[...,::-1]);d=ImageDraw.Draw(i)
    for t,x,y,s,cor in L:d.text((x,y),t,font=ImageFont.truetype('/home/user/jogo/video/painel/fontes/Anton-400-latin.ttf',s),fill=cor,anchor='lm',stroke_width=0)
    b[:]=np.array(i)[...,::-1]
def larg(t,s):return ImageFont.truetype('/home/user/jogo/video/painel/fontes/Anton-400-latin.ttf',s).getlength(t)
def bicho(n):return cv2.imread(f'{D}{n}_h.png',-1)
def capa(dir_='pol1'):
    b=np.full((H,W,3),255,np.float32);AZ,VM=(214,96,22),(34,30,214)
    # coruja com capa azul
    capa_pano(b,[(200,560),(480,560),(640,900),(700,1500),(-60,1500),(-60,1130),(60,900)],[([(330,640),(200,1000),(120,1480)],110),([(300,640),(120,930),(-20,1230)],80),([(560,640),(640,1000),(660,1480)],-90)],AZ)
    k=bicho('cor1');h=cv2.cvtColor(k[...,:3],cv2.COLOR_BGR2HSV).astype(np.float32);yy=np.mgrid[0:k.shape[0],0:k.shape[1]][0]/k.shape[0]
    ol=(sm(18,22,h[...,0])*sm(38,32,h[...,0])*sm(120,170,h[...,1])*sm(60,100,h[...,2])*sm(.40,.34,yy)*sm(.10,.14,yy));h[...,0]=h[...,0]*(1-ol)+23*ol;h[...,1]=np.clip(h[...,1]*(1+.35*ol),0,255);h[...,2]=np.clip(h[...,2]*(1.06+.75*ol),0,255);k=np.dstack([cv2.cvtColor(h.astype(np.uint8),cv2.COLOR_HSV2BGR),k[...,3]]);poe(b,k,292,1035,.63)
    # polvo (ou falcão)
    if dir_=='pol1':
        p=bicho('pol1');hh,ww=p.shape[:2];yy,xx=np.mgrid[0:hh,0:ww];p[...,3]=np.where((xx>ww*.72)&(yy<hh*.262-(ww*.72-xx)*0.0),0,p[...,3]);poe(b,limpa(p,.05),2375,960,.68)
    else:
        capa_pano(b,[(2020,560),(2260,560),(2470,880),(2640,1200),(2640,1500),(1830,1500),(1880,900)],[([(2250,650),(2380,1000),(2440,1480)],-110),([(2280,640),(2470,930),(2600,1230)],-80)],(30,170,250));poe(b,bicho('fal2'),2250,1000,.86,0,True)
    # tamarutaca
    capa_pano(b,[(1010,640),(1560,640),(1720,1000),(1800,1500),(760,1500),(840,1000)],[([(1040,720),(960,1080),(900,1480)],100),([(1530,720),(1610,1080),(1660,1480)],-100)],VM)
    c=cv2.copyMakeBorder(corpo(2.),260,40,240,260,cv2.BORDER_CONSTANT);c=incha(c,240+2*212,260+2*42,2.25,190,440);c=incha(c,240+2*706,260+2*88,2.25,190,440);e=.92;poe(b,contorno(casca(c),10),1298,1075,e)
    # cabeça: olhos crescidos, pálpebra brava, pupila
    t=recorte('tam1',None,1.2).copy();h,w=t.shape[:2];Y,X=np.mgrid[0:h,0:w].astype(np.float32);t[...,3]=np.where((t[...,3]>185)&(Y/h<.69)&(X/w>.274)&(X/w<.752),t[...,3],0)
    t=limpa(t,.05);t=cv2.copyMakeBorder(t,160,40,0,0,cv2.BORDER_CONSTANT);O=[(.4915*w,.146*h+160,.034*w),(.579*w,.146*h+160,.034*w)];f=1.62
    t=hq(t,1.55)
    for x,y,q in O:t=incha(t,x,y,f,q*1.15,q*2.6)
    for (x,y,q),dx in zip(O,(-16,18)):
        Rr=q*f*.99
        m=np.zeros(t.shape[:2],np.uint8);cv2.circle(m,(int(x),int(y)),int(Rr),255,-1,cv2.LINE_AA);m=m.astype(np.float32)/255;yy,xx=np.mgrid[0:t.shape[0],0:w].astype(np.float32);sg=1 if dx<0 else -1
        bc=t[...,:3].astype(np.float32);rd=np.hypot(xx-x,yy-y)/Rr;bc=bc*(1-m[...,None]*.35)+np.array((235,225,255),np.float32)*m[...,None]*.35
        px,py=x+sg*Rr*.16,y+Rr*.22;pu=sm(Rr*.40,Rr*.36,np.hypot(xx-px,yy-py))[...,None];bc=bc*(1-pu)+TI*pu;hl=sm(Rr*.14,Rr*.10,np.hypot(xx-px+Rr*.13,yy-py+Rr*.14))[...,None];bc=bc*(1-hl)+255*hl
        li=(yy-(y-Rr*.22))-sg*.50*(xx-x);pa=(sm(3,-3,li)*m)[...,None];bc=bc*(1-pa)+(np.array((176,120,12),np.float32)*(1.25-.75*rd[...,None]))*pa;l=(sm(11,7,np.abs(li))*m)[...,None];bc=bc*(1-l)+TI*l
        an=(sm(Rr+9,Rr+5,rd*Rr)*sm(Rr-9,Rr-5,rd*Rr))[...,None];bc=bc*(1-an)+TI*an;al=np.maximum(t[...,3],np.where(rd<1.0,255,0));t=np.dstack([np.clip(bc,0,255),al]).astype(np.uint8)
    t=contorno(t,8);ys,xs=np.where(t[...,3]>100);t=t[ys.min():ys.max()+1,xs.min():xs.max()+1];poe(b,t,1285,672,.74)
    s=268;A,B='PODERES ','REAIS';x=(W-larg(A+B,s))/2;texto(b,[(A,x,146,s,(18,14,20)),(B,x+larg(A,s),146,s,(226,24,30))]);return b
if __name__=='__main__':
    o=np.clip(capa(*(sys.argv[2:3])),0,255).astype(np.uint8);cv2.imwrite(sys.argv[1],o);cv2.imwrite(sys.argv[1].replace('.png','_p.jpg'),cv2.resize(o,(1280,720),interpolation=cv2.INTER_AREA),[1,93])
