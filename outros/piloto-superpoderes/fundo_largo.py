"""Pinta o fundo do mar em camadas de aquarela (sem IA): luz da superfície, morros distantes, névoa e pincelada."""
import numpy as np;from scipy import ndimage as nd;from PIL import Image
H,W=1500,2600;r=np.random.default_rng(3);hx=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],float)
def ru(e,s,o=5):
    g=np.random.default_rng(s);a=np.zeros((H,W));k=1.
    for i in range(o):n=max(2,int(e*2**i));b=nd.zoom(g.random((n*H//W+3,n+3)),(H/(n*H//W),W/n),order=3)[:H,:W];a+=k*(b-.5);k*=.5
    return a
y=np.linspace(0,1,H)[:,None];x=np.linspace(0,1,W)[None];cs=[(0,'#fbfff0'),(.10,'#d6f7e6'),(.28,'#98e3da'),(.46,'#62cbd0'),(.60,'#7fd6cf'),(.70,'#b9e8d2'),(1,'#d9efd6')];yy=y+.035*ru(3,1);A=np.stack([np.interp(yy.ravel(),[c[0] for c in cs],[hx(c[1])[k] for c in cs]).reshape(yy.shape) for k in range(3)],-1)
lz=np.exp(-(((x-.36)/.42)**2+(y/.24)**2));A+= (hx('#fffde6')-A)*(lz*.85)[...,None]
for i in range(9): # raios largos de luz, pintados
    c=.36+(i-4)*.055+r.normal(0,.01);an=(i-4)*.19+r.normal(0,.02);d=(x-c)-an*y;w=.012+.040*y*r.uniform(.6,1.3);k=np.exp(-(d/w)**2)*np.exp(-y/.42)*r.uniform(.25,.6)*(1+.8*ru(5,40+i,3));A+=(hx('#fbffe8')-A)*np.clip(k,0,1)[...,None]
def morro(base,alt,cor,esc,s,serr=.0,op=.9):
    global A
    n=nd.zoom(np.random.default_rng(s).random(int(esc)+3),W/int(esc),order=3)[:W]*alt+(nd.gaussian_filter1d(np.random.default_rng(s+1).random(W),26,mode='wrap')-.5)*serr*.8;l=base-n[None]+.006*ru(26,s+5,3);m=np.clip((y-l)*H/3,0,1);f=np.clip((y-l)/.20,0,1);c=hx(cor)*(1-f[...,None]*.55)+hx('#c9efda')*f[...,None]*.55;c=c*(1+.10*ru(9,s+9,4)[...,None]);luz=np.clip(1-np.abs(y-l-.008)/.010,0,1)*(.5+ru(14,s+3,3));c=c+(hx('#f3ffe4')-c)*np.clip(luz,0,.55)[...,None];A=A+(c-A)*(m*op)[...,None]
morro(.60,.10,'#7ed2cf',5,11,.10);morro(.645,.13,'#62bfc4',7,21,.22);morro(.70,.12,'#4fae b8'.replace(' ',''),9,31,.35)
r2=np.random.default_rng(77) # corais distantes: tufos de pincel
for i in range(130):
    cx,cy=r2.random(),r2.uniform(.60,.71);R=r2.uniform(.006,.022)*(cy-.50)*7;c=hx(r2.choice(['#e79bb0','#f0b48f','#8f9fd6','#6fbfa6','#c99ad0','#f3d08a']));q=(cy-.58)/.14;c=c*q*.75+hx('#86d3cd')*(1-q*.75);X0,X1=int(max(0,(cx-2*R)*W)),int(min(W,(cx+2*R)*W));Y0,Y1=int(cy*H-2*R*W),int(cy*H+R*W)
    if X1-X0<4:continue
    yy2,xx2=np.mgrid[Y0:Y1,X0:X1];u=(xx2/W-cx)/R;v=(yy2-cy*H)/(R*W);an=np.arctan2(v,u);d=np.hypot(u,v)*(1+.09*np.sin(an*5+i)+.05*np.sin(an*13+i*2));m=np.clip((1-d)*R*W/2.5,0,1)*(v<.35);s_=np.clip(.5-.5*(u*.5+v),0,1);cc=c*(.80+.34*(s_>.55))[...,None];A[Y0:Y1,X0:X1]+=(cc-A[Y0:Y1,X0:X1])*(m*.5)[...,None]
A*=1+.045*(ru(5,91,4)+.6*nd.gaussian_filter(np.random.default_rng(4).normal(0,1,(H,W)),(2.5,22))*6)[...,None]
def pincel(a,r=6):
    f=lambda z,ox,oy:nd.uniform_filter1d(nd.uniform_filter1d(z,r+1,0,origin=oy),r+1,1,origin=ox);L=a.mean(-1);S=[];V=[]
    for oy in(-(r//2),r//2):
        for ox in(-(r//2),r//2):S.append(np.stack([f(a[...,c],ox,oy) for c in range(3)],-1));V.append(f(L*L,ox,oy)-f(L,ox,oy)**2)
    w=1/(1+np.clip(np.array(V),0,None))**4;w/=w.sum(0);return (np.array(S)*w[...,None]).sum(0)
A=pincel(np.clip(A,0,255),5);import os;os.makedirs('/dev/shm/bl/pint',exist_ok=True);Image.fromarray(np.clip(A,0,255).astype(np.uint8)).save('/dev/shm/bl/pint/mar_largo.png')
