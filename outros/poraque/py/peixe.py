# Poraque de lado, reto. O motor dobra esta pele pela espinha. pele / nadadeira / anatomia
import numpy as np,cv2
from scipy.interpolate import PchipInterpolator as C
from scipy import ndimage as nd
S=1; W,H=3600,560; X0,Lg,cy=60,3480,250
r=np.random.default_rng(5)
yy,xx=np.mgrid[:H,:W].astype(np.float32); s=(xx-X0)/Lg
k=[0,.004,.012,.025,.045,.07,.10,.15,.25,.4,.6,.8,.92,.98,1]
top=C(k,[8,30,52,76,101,119,130,137,138,130,112,82,52,25,3]);bot=C(k,[10,34,56,74,90,104,117,131,134,125,104,74,45,21,3])
sc=np.clip(s,0,1);T=top(sc[0])[None],B=0,0
T=top(sc[0])[None].astype(np.float32);B=bot(sc[0])[None].astype(np.float32)
dy=yy-cy; v=np.where(dy<0,dy/T,dy/B); dentro=(np.abs(v)<1)&(s>=0)&(s<=1)
def ruido(a,b,seed):
    g=np.random.default_rng(seed).random((max(2,H//b+3),max(2,W//a+3))).astype(np.float32);return cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC)
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,t):return a*(1-t[...,None])+b*t[...,None]
rgb=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)/255
n1=ruido(90,40,1);n2=ruido(34,20,2);n3=ruido(12,8,3);n=(n1*.5+n2*.32+n3*.18)-.5
# cor local: dorso oliva escuro, garganta laranja, ventre ocre
dorso=mix(np.broadcast_to(rgb('#3d4a3a'),(H,W,3)),rgb('#5f6a3f'),np.clip(.5+n*1.5,0,1))
frente=1-ss(.13,.42,s)
ventre=mix(np.broadcast_to(rgb('#b98a45'),(H,W,3)),rgb('#f0923a'),frente)
lim=.10+.16*n-.16*frente*ss(.0,.05,s)
cor=mix(dorso,ventre,ss(lim-.05,lim+.34,v))
# manchas e poros
m=ss(.60,.66,ruido(46,26,7))*(1-ss(.1,.5,v));cor=mix(cor,rgb('#2c382f'),m*.55)
m=ss(.70,.74,ruido(30,22,9))*ss(.0,.4,v);cor=mix(cor,rgb('#ffc36a'),m*.35)
# volume: luz de cima e da esquerda, sombra em faixa de desenho + passagem macia
nz=np.sqrt(np.clip(1-v*v,0,1));ny=v
gy=np.gradient(T[0]);dif=-ny*.78+nz*.60+.12*n
cor=cor*(1-.52*(1-ss(-.05,.42,dif)))[...,None]*np.where(True,1,1)
cor=cor*(1-(.30*(1-ss(-.42,-.36,dif)))[...,None]*np.array([1,.8,.55]))
cor=mix(cor,rgb('#d9e39a'),.42*np.exp(-((v+.60+.05*n)/.13)**2)*(.45+.55*ss(.35,.6,n1+.25*n2))*ss(.01,.05,s))
cor=mix(cor,rgb('#fbffe0'),.55*np.exp(-((v+.70)/.035)**2)*ss(.50,.62,ruido(150,60,12))*ss(.02,.06,s))
cor=mix(cor,rgb('#4fd6d8'),.40*np.exp(-((v-.90)/.07)**2)) # luz rebatida da agua
# dobras de musculo suaves
f=np.abs(((s*62+.42*np.abs(v+.1)**1.4)%1)-.5)*2;cor=cor*(1-.10*(ss(.86,1,f)*ss(.14,.22,s)*(1-np.abs(v)))[...,None])
img=(np.clip(cor,0,1)*255).astype(np.uint8).copy()
A2=4
big=cv2.resize(img[:,:900],None,fx=A2,fy=A2,interpolation=cv2.INTER_CUBIC)
q=lambda x,y:(int((X0+x*Lg)*A2),int((cy+y)*A2))
tinta=(16,20,15)
def linha(img,P,w,c=tinta,pon=.25):
    P=np.array(P,float);t=np.linspace(0,1,len(P));u=np.linspace(0,1,420);X=C(t,P[:,0])(u);Y=C(t,P[:,1])(u)
    for i,(x,y) in enumerate(zip(X,Y)):
        e=np.sin(np.pi*u[i])**.6*(1-pon)+pon;cv2.circle(img,q(x,y),max(1,int(w*A2*e/2)),c,-1,cv2.LINE_AA)
def forma(img,P,c):cv2.fillPoly(img,[np.array([q(*p) for p in P],np.int32)],c,cv2.LINE_AA)
# boca larga
linha(big,[(-.001,8),(.012,17),(.026,20),(.040,13),(.0475,0)],8)
linha(big,[(.004,24),(.018,33),(.034,31)],3.2,(120,62,26))
linha(big,[(.0475,-6),(.0505,2),(.049,12)],5)
# narina em tubo, olho pequeno
cv2.ellipse(big,q(.0085,-22),(6*A2,4*A2),20,0,360,tinta,-1,cv2.LINE_AA);cv2.ellipse(big,q(.0085,-24),(3*A2,2*A2),20,0,360,(150,160,100),-1,cv2.LINE_AA)
ex,ey=.0345,-42
for rad,c in((21,(38,46,34)),(17,tinta),(14,(60,190,196)),(8,(6,12,16))):cv2.circle(big,q(ex,ey),int(rad*A2),c,-1,cv2.LINE_AA)
cv2.circle(big,(q(ex,ey)[0]-5*A2,q(ex,ey)[1]-6*A2),int(4.2*A2),(250,255,245),-1,cv2.LINE_AA)
linha(big,[(ex-.0085,-52),(ex,-68),(ex+.0095,-52)],5)
# poros sensoriais
for i in range(34):
    x=.012+.085*r.random();y=-10-84*r.random()*min(1,x/.05)
    if abs(x-ex)<.012 and abs(y-ey)<34:continue
    cv2.circle(big,q(x,y),int(2.6*A2),(30,36,26),-1,cv2.LINE_AA);cv2.circle(big,(q(x,y)[0]-3,q(x,y)[1]+4),int(1.2*A2),(170,176,110),-1,cv2.LINE_AA)
# abertura das branquias e peitoral
linha(big,[(.093,-38),(.1005,0),(.098,42),(.090,66)],10);linha(big,[(.0975,-30),(.1045,2),(.102,40)],3,(214,140,70))
pe=[(.103,-4),(.120,-30),(.141,-34),(.152,-14),(.150,14),(.138,36),(.120,34),(.107,20)]
from scipy.interpolate import CubicSpline as K0
pp=np.array(pe+pe[:1],float);pf=[tuple(z) for z in K0(np.arange(len(pp)),pp,bc_type='periodic')(np.linspace(0,len(pp)-1,200))]
forma(big,[(x*1.0+ (0.0012 if x>.12 else 0),y+3) for x,y in pf],tinta);forma(big,[(.103+(x-.103)*.955,y*.92+2) for x,y in pf],(176,132,62))
for a in np.linspace(-.9,.9,9):linha(big,[(.108,4+6*a),(.126,2+20*a),(.146-.006*a*a,30*a)],2.6,(92,66,34))
linha(big,[(.106,-6),(.122,-26),(.140,-29)],4,(236,190,104))
img[:,:900]=cv2.resize(big,(900,H),interpolation=cv2.INTER_AREA)
# linha lateral
for i in range(150):
    x=.125+i*.0056;y=-.16*float(top(x));cv2.circle(img,(int((X0+x*Lg)*8),int((cy+y)*8)),int(2.5*8),(34,40,28),-1,cv2.LINE_AA,3)
# contorno a nanquim e recorte
al=np.clip((1-np.abs(v))*np.where(dy<0,T,B)/1.5,0,1)*(s>=0)*(s<=1)
dist=nd.distance_transform_edt(al>.5);esp=7.5*(.55+.45*ss(.0,.1,1-s));esp=np.where(dy<0,esp*.85,esp*1.12)
co=np.clip(dist-esp+.5,0,1)[...,None]
fim=img.astype(np.float32)*co+np.array(tinta,np.float32)*(1-co)
al=cv2.GaussianBlur((al>.5).astype(np.float32),(0,0),.8)
def salva(n,rgbimg,a):cv2.imwrite(f'/dev/shm/por/{n}.png',np.dstack([rgbimg[...,::-1],a*255]).clip(0,255).astype(np.uint8))
salva('pele',fim,al)
# nadadeira anal corrida, separada para ondular
lf=C([0,.16,.20,.30,.6,.85,.96,.995,1],[0,0,34,66,70,60,44,20,0])(sc[0])[None];w0=B*.86;fv=(dy-w0)/np.maximum(B-w0+lf,1)
rec=8*np.sin(s*Lg*.043)+3*np.sin(s*Lg*.11);dent=(dy>w0*.8)&(dy<B+lf+rec*ss(.18,.25,s))&(s>.165)&(s<.998)
raio=np.abs(((s*150+fv*.5)%1)-.5)*2
cf=mix(np.broadcast_to(rgb('#c08a45'),(H,W,3)),rgb('#5d6a3e'),ss(.2,1,fv));cf=cf*(1-.45*ss(.62,.95,raio))[...,None];cf=mix(cf,rgb('#ffdf96'),.5*(1-ss(.0,.22,raio))*ss(.3,.9,fv))
df=nd.distance_transform_edt(dent);cc=np.clip(df-4.5,0,1)[...,None]
salva('nada',cf*255*cc+np.array(tinta)*(1-cc),cv2.GaussianBlur(dent.astype(np.float32),(0,0),.8)*(.93))
# ---------- por dentro
fundo=mix(np.broadcast_to(rgb('#0b2c46'),(H,W,3)),rgb('#041426'),ss(.2,1,np.abs(v)))
A=fundo.copy();glow=np.zeros((H,W),np.float32)
def orgao(x0,x1,va,vb,c1,c2,passo):
    global A
    pt=np.clip(np.minimum((s-x0)/.022,(x1-s)/.03),0,1)**.5;mv=(va+vb)/2;hv=(vb-va)/2*pt;u=(v-mv)/np.maximum(hv,1e-3)
    m=(np.abs(u)<1)&(s>x0)&(s<x1);sol=np.sqrt(np.clip(1-u*u,0,1))
    g=mix(np.broadcast_to(rgb(c2),(H,W,3)),rgb(c1),np.clip(sol*.75-u*.32,0,1))
    fa=np.abs(((s*passo+.05*np.sin(v*5))%1)-.5)*2;g=g*(1-.50*ss(.55,.9,fa))[...,None];g=mix(g,np.ones(3,np.float32),.55*(1-ss(0,.3,fa))*np.exp(-((u+.45)/.28)**2))
    d=nd.distance_transform_edt(m);e=np.clip(d-3.5,0,1)[...,None];g=g*e+rgb('#eafcff')*.95*(1-e)
    A=np.where(m[...,None],g,A);return m
# coluna
for i in range(108):
    x=.085+i*.0083
    if x>.975:break
    ha=float(top(x));px,py=int((X0+x*Lg)*8),int((cy-.50*ha)*8);e=max(.35,ha/138)
    aa=(A*255).astype(np.uint8) if i==0 else aa
    cv2.line(aa,(px,py),(px+int(14*8*e),int((cy-.80*ha)*8)),(150,205,216),max(1,int(4*e)),cv2.LINE_AA,3)
    if x<.2:cv2.line(aa,(px,py),(px+int(16*8*e),int((cy+.05*ha)*8)),(110,165,180),max(1,int(3*e)),cv2.LINE_AA,3)
    cv2.ellipse(aa,(px,py),(int(11.5*8*e),int(10*8*e)),0,0,360,(226,240,236),-1,cv2.LINE_AA,3);cv2.ellipse(aa,(px,py),(int(11.5*8*e),int(10*8*e)),0,0,360,(70,120,140),2,cv2.LINE_AA,3)
A=aa.astype(np.float32)/255
M1=orgao(.205,.70,-.30,.36,'#7df3ff','#0f8fc4',170);M2=orgao(.69,.975,-.28,.40,'#ffe89a','#d98a1e',170);M3=orgao(.205,.965,.45,.80,'#d9c2ff','#7a4fd0',150)
aa=(np.clip(A,0,1)*255).astype(np.uint8);b=cv2.resize(aa[:,:900],None,fx=A2,fy=A2,interpolation=cv2.INTER_CUBIC)
def org(P,c,cl):
    P=np.array(P+P[:1],float);u=np.linspace(0,len(P)-1,240);from scipy.interpolate import CubicSpline as K
    K=K(np.arange(len(P)),P,bc_type='periodic')(u);cx,cyy=K.mean(0);forma(b,K,(28,16,28));I=[(cx+(x-cx)*.93,cyy+(y-cyy)*.92) for x,y in K];forma(b,I,c);forma(b,[(cx+(x-cx)*.55-.002,cyy+(y-cyy)*.42-10) for x,y in K],cl)
# cranio, cerebro, branquias, coracao, figado, estomago, intestino
linha(b,[(.006,-26),(.03,-62),(.07,-84),(.088,-66)],7,(214,232,228));linha(b,[(.004,14),(.03,30),(.055,24),(.075,40)],7,(214,232,228))
org([(.046,-62),(.058,-76),(.072,-74),(.080,-60),(.070,-46),(.054,-46)],(240,140,160),(255,190,200))
for i in range(5):linha(b,[(.074+i*.0062,-28),(.0795+i*.0062,6),(.076+i*.0062,40)],9,(236,84,84));
for i in range(5):linha(b,[(.0745+i*.0062,-22),(.0800+i*.0062,6)],2.5,(255,186,170))
org([(.108,44),(.114,28),(.124,30),(.128,48),(.120,72),(.111,66)],(226,56,66),(255,140,130))
org([(.130,-10),(.150,-30),(.176,-24),(.186,2),(.172,26),(.146,28),(.132,14)],(176,72,60),(222,122,96))
org([(.134,46),(.150,36),(.172,40),(.186,60),(.170,84),(.146,86),(.135,70)],(236,176,104),(255,216,156))
aa[:,:900]=cv2.resize(b,(900,H),interpolation=cv2.INTER_AREA)
A=aa.astype(np.float32);co2=np.clip(dist-6,0,1)[...,None];A=A*co2+np.array([190,240,248],np.float32)*(1-co2)
salva('dentro',A,al)
np.savez('/dev/shm/por/m.npz',M1=M1,M2=M2,M3=M3)
bg=np.array([30,74,80],np.float32)
def sobre(n):
    i=cv2.imread(f'/dev/shm/por/{n}.png',-1).astype(np.float32);return i[...,:3],i[...,3:]/255
o=np.broadcast_to(bg[::-1],(H,W,3)).copy()
for n_ in('nada','pele'):c,a=sobre(n_);o=o*(1-a)+c*a
o2=np.broadcast_to(bg[::-1],(H,W,3)).copy();c,a=sobre('dentro');o2=o2*(1-a)+c*a
cab=np.vstack([o[60:480,:1300],o2[60:480,:1300]]);tot=np.vstack([cv2.resize(x,(1300,202),interpolation=cv2.INTER_AREA) for x in(o,o2)])
cv2.imwrite('/dev/shm/por/v.png',np.vstack([tot,cab]))
# corte: a pele fica como moldura e a janela mostra os orgaos
on=.012*np.sin(s*95)+.02*(ruido(60,40,21)-.5)
jan=np.minimum.reduce([(.865+on-np.abs(v))*np.where(dy<0,T,B),(s-.052-.006*np.sin(v*9))*Lg,(.955+.004*np.sin(v*11)-s)*Lg])
def le(n):
    i=cv2.imread(f'/dev/shm/por/{n}.png',-1).astype(np.float32);return i[...,2::-1]
pe_,de_=le('pele'),le('dentro');j=np.clip(jan/1.5+.5,0,1)[...,None]
de_=de_*(1-.62*np.exp(-np.maximum(jan,0)/16))[...,None]
o=pe_*(1-j)+de_*j;e=np.exp(-((jan+3)/3.2)**2)[...,None];o=o*(1-e)+np.array([255,226,168],np.float32)*e
salva('corte',o,al)
