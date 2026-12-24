"""Letreiro e acabamento da capa ilustrada. capa_letreiro.py ilustracao_ampliada.png saida.jpg descida letra escala altura_letra buracos
buracos: pontos x,y (na base de 1024x576) dos brancos presos entre os personagens, separados por ;"""
import sys,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=2560,1440;G=lambda a,s:cv2.GaussianBlur(a,(0,0),s);sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
z=float(sys.argv[5]) if len(sys.argv)>5 else 1.;i=Image.open(sys.argv[1]).convert('RGB').resize((W,H),Image.LANCZOS);j=Image.new('RGB',(W,H),(255,)*3);j.paste(i.resize((int(W*z),int(H*z)),Image.LANCZOS),(int(W*(1-z)/2),0));i=j;dy=int(sys.argv[3]);a=np.full((H,W,3),255,np.float32);a[dy:]=np.array(i,np.float32)[:H-dy]
# personagens: máscara = tudo que não é o branco ligado à borda
b=np.array(i);b0=np.array(Image.open(sys.argv[1]).convert('RGB').resize((1024,576),Image.LANCZOS));BU=[tuple(map(int,q.split(','))) for q in sys.argv[7].split(';')] if len(sys.argv)>7 else []
c=cv2.resize(b,(W//2,H//2),interpolation=cv2.INTER_AREA);m=np.zeros((H//2+2,W//2+2),np.uint8);c=c.copy()
for x in range(4,W//2,40):
    if c[3,x].min()>235:cv2.floodFill(c,m,(x,3),0,(10,)*3,(10,)*3,4|cv2.FLOODFILL_FIXED_RANGE|cv2.FLOODFILL_MASK_ONLY|(255<<8))
for y in range(4,H//2,40):
    for x in(3,W//2-4):
        if c[y,x].min()>235 and not m[y+1,x+1]:cv2.floodFill(c,m,(x,y),0,(10,)*3,(10,)*3,4|cv2.FLOODFILL_FIXED_RANGE|cv2.FLOODFILL_MASK_ONLY|(255<<8))
for x,y in BU:
    x,y=int((x/1024*z+(1-z)/2)*W/2),int(y/576*z*H/2);j=np.argwhere(c[y-12:y+12,x-12:x+12].min(2)>246)
    if len(j):y,x=j[len(j)//2]+(y-12,x-12);cv2.floodFill(c,m,(int(x),int(y)),0,(14,)*3,(14,)*3,4|cv2.FLOODFILL_FIXED_RANGE|cv2.FLOODFILL_MASK_ONLY|(255<<8))
f=(m[1:-1,1:-1]>0).astype(np.uint8);n,l,s,_=cv2.connectedComponentsWithStats(1-f);p=np.isin(l,[k for k in range(1,n) if s[k,4]>1500]).astype(np.float32);p=cv2.resize(p,(W,H));P=np.zeros((H,W),np.float32);P[dy:]=p[:H-dy];P=G(P,1.2)
Y,X=np.mgrid[0:H,0:W].astype(np.float32);cx,cy=1290,820
# fundo: raios claros e meio-tom amarelo atrás do trio, sumindo para o branco
an=np.arctan2(Y-cy,X-cx);r=np.hypot((X-cx)/1.45,Y-cy);ra=sm(-.12,.12,np.sin(an*17+.4));fo=sm(980,420,r)[...,None];bg=np.full((H,W,3),255,np.float32)
bg=bg*(1-fo*.95)+np.array((255,214,40),np.float32)*fo*.95;bg=bg*(1-(ra*sm(1000,300,r)*.62)[...,None])+np.array((255,246,190),np.float32)*(ra*sm(1000,300,r)*.62)[...,None]
q=26;d=np.hypot((X+(np.floor(Y/q)%2)*q/2)%q-q/2,Y%q-q/2);z=np.clip(d-(q*.62*sm(640,1080,r))+0,0,1.2)/1.2;bg=255-(255-bg)*z[...,None]
# contorno branco grosso em volta do trio (adesivo) e sombra curta
e=cv2.dilate((P>.5).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,23))).astype(np.float32);sh=G(cv2.warpAffine(e,np.float32([[1,0,12],[0,1,16]]),(W,H)),12)*.30;o=bg*(1-sh[...,None]);e=G(e,1.5)[...,None];E_=e
v=a.copy();h=cv2.cvtColor(np.clip(v,0,255).astype(np.uint8),cv2.COLOR_RGB2HSV).astype(np.float32);h[...,1]=np.clip(h[...,1]*1.10,0,255);v=cv2.cvtColor(h.astype(np.uint8),cv2.COLOR_HSV2RGB).astype(np.float32)
# letreiro: inclinado, subindo, contorno branco + preto, sombra dura e brilho em cima
F='/dev/shm/g/f/Bangers-Regular.ttf';S=2
def pal(t,s,cor,cor2):
    ft=ImageFont.truetype(F,s*S);w=int(ft.getlength(t))+200*S;hh=int(s*1.5*S);M=Image.new('L',(w,hh));ImageDraw.Draw(M).text((100*S,hh//2),t,font=ft,fill=255,anchor='lm');M=np.array(M);g=np.linspace(0,1,hh)[:,None,None];ys=np.where(M.max(1)>0)[0];g=np.clip((np.arange(hh)-ys[0])/(ys[-1]-ys[0]),0,1)[:,None,None]
    return M,np.array(cor,np.float32)*(1-g)+np.array(cor2,np.float32)*g+np.zeros((hh,w,3),np.float32)
def escreve(o,t,s,x,y,cor,cor2,ang=-2.5,claro=.0):
    M,c=pal(t,s,cor,cor2);hh,w=M.shape;k=lambda n:cv2.dilate(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*n*S+1,)*2));T=cv2.getRotationMatrix2D((100*S,hh/2),-ang,1/S);T[:,2]+=[x-100*S,y-hh/2];w_=lambda z:cv2.warpAffine(z,T,(W,H),flags=cv2.INTER_AREA).astype(np.float32)
    A=[w_(z)/255 for z in(k(24),k(12),M)];co=w_(c.astype(np.uint8));s3=np.maximum.reduce([np.roll(A[1],(j,j),(0,1)) for j in range(0,17,2)])
    br=w_((np.clip(M.astype(np.int16)-np.roll(M,(7*S,5*S),(0,1)).astype(np.int16),0,255)).astype(np.uint8))/255
    o=o*(1-np.maximum(A[0],G(np.roll(A[0],(10,10),(0,1)),1))[...,None])+255*np.maximum(A[0],G(np.roll(A[0],(10,10),(0,1)),1))[...,None]
    o=o*(1-s3[...,None])+np.array((22,12,18),np.float32)*s3[...,None];o=o*(1-A[2][...,None])+co*A[2][...,None];b=(br*A[2]*.42)[...,None];return o*(1-b)+255*b
L=lambda t,s:ImageFont.truetype(F,s).getlength(t)
s=int(sys.argv[4]) if len(sys.argv)>4 else 330;A_,B_='PODERES ','REAIS!';w=L(A_+B_,s);x=(W-w)/2-10;y0=int(sys.argv[6]) if len(sys.argv)>6 else 170;t=np.tan(np.deg2rad(2.5))
o=escreve(o,A_.strip(),s,x,y0+w/2*t*.9,(255,255,255),(214,224,236));o=escreve(o,B_,s,x+L(A_,s),y0+w/2*t*.9-L(A_,s)*t,(255,60,44),(206,10,24))
# personagens na frente do letreiro
v=np.clip((v-128)*1.05+130,0,255);o=o*(1-E_)+255*E_;o=o*(1-P[...,None])+v*P[...,None]
o=np.clip(o,0,255).astype(np.uint8);Image.fromarray(o).resize((1280,720),Image.LANCZOS).save(sys.argv[2],quality=94)
