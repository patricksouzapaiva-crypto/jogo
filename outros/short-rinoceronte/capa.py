# capa.py FOTO SAIDA.jpg [3x4] — capa do short: rinoceronte + letreiro no céu
import sys,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
P='/home/user/jogo/video/painel/fontes/Anton-400-latin.ttf';A=(255,184,41);W,H=1080,1920
a=cv2.imread(sys.argv[1]).astype('f4')/255
h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);s=h[...,1];k=np.clip((h[...,0]-24)/6,0,1);n=np.minimum(s,.56)+.16*(1-np.exp(-np.maximum(s-.56,0)/.16));h[...,1]=s+(n-s)*k;a=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
a=np.clip(cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4),0,1)
a=np.clip(a+.55*(a-cv2.GaussianBlur(a,(0,0),1.6))+.25*(a-cv2.GaussianBlur(a,(0,0),18)),0,1)     # nitidez + volume
a=a+(a-.5)*.22*(1-np.abs(2*a-1));yy,xx=np.mgrid[0:H,0:W].astype('f4')
t=np.clip(1-yy/1150,0,1)[...,None]**1.35;ceu=np.array([64,40,22],'f4')/255                          # céu escurece para o letreiro
u=(cv2.GaussianBlur(a,(0,0),1.2)*255).clip(0,255).astype('u1');g=np.abs(cv2.Laplacian(cv2.GaussianBlur(u,(0,0),1).astype('f4'),cv2.CV_32F,ksize=3)).max(2)
m=np.zeros((H+2,W+2),'u1');cv2.floodFill(u,m,(W-5,5),0,(2,)*3,(2,)*3,4|(255<<8)|cv2.FLOODFILL_MASK_ONLY);b=m[1:-1,1:-1];b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((9,9),'u1'));b=cv2.dilate(b,np.ones((3,3),'u1'))
bg=cv2.GaussianBlur(b.astype('f4')/255,(0,0),1.3)[...,None]
if len(sys.argv)>4:cv2.imwrite(sys.argv[4],b)
a=a*(1-t*bg*0.9)+ceu*t*bg*.86;a*=(1-.42*np.clip((yy-1350)/570,0,1)**1.3)[...,None]
im=Image.fromarray((np.clip(a,0,1)[...,::-1]*255).astype('u1')).convert('RGBA')
def linha(y,t,tam,cor,larg):
    f=ImageFont.truetype(P,tam);l=f.getlength(t);f=ImageFont.truetype(P,int(tam*larg/l)) if larg else f
    so=Image.new('RGBA',(W,H));ImageDraw.Draw(so).text((W/2,y+10),t,font=f,fill=(10,8,8,190),anchor='mm',stroke_width=16,stroke_fill=(10,8,8,190))
    im.alpha_composite(Image.fromarray(cv2.GaussianBlur(np.array(so),(0,0),12)));ImageDraw.Draw(im).text((W/2,y),t,font=f,fill=(*cor,255),anchor='mm',stroke_width=11,stroke_fill=(14,12,14,255))
linha(300,'ESSE CHIFRE',150,(255,255,255),640);linha(500,'NÃO TEM OSSO',190,A,900)
o=im.convert('RGB')
if len(sys.argv)>3:o=o.crop((0,170,1080,1610))
o.save(sys.argv[2],quality=95,subsampling=0)
