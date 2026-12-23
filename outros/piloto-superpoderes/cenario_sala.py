"""Sala escura do experimento (anos 50): chão de tábuas, parede, janela com luar, lousa, estante e bancada.  -> /dev/shm/pil/r/placa_sala_{puxa,bote,sobrou}.png"""
import sys,os;AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(AQ,'..','estudio'))
from nucleo import *;import cv2
s=limpar();preparar(larg=int(sys.argv[2]) if len(sys.argv)>2 else 1920,amostras=int(sys.argv[3]) if len(sys.argv)>3 else 10,borrao=False,plano=True);s.render.resolution_y=s.render.resolution_x*9//16;s.cycles.max_bounces=0;s.cycles.transparent_max_bounces=32;s.world.node_tree.nodes['Background'].inputs[0].default_value=(*lin(hexa('#0d1538')),1);s.world.node_tree.nodes['Background'].inputs[1].default_value=1
K=dict(sombra='#2b3580',forca=.62,rim=.25,quente=.0,pincel=.06);M=anime('sala',**K);Mp=anime('plano',**{**K,'forca':0.,'rim':0});T=tinta('tinta_s','#0c1130')
def caixa(n,a,b,cor,esp=.014,mat=M):
    a,b=np.array(a,float),np.array(b,float);V=[[(a,b)[i][0],(a,b)[j][1],(a,b)[k][2]] for i in(0,1) for j in(0,1) for k in(0,1)];F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];o=objeto(n,V,F,np.tile(hexa(cor),(8,1)),mat,liso=False);contorno(o,T,esp);return o
# chão: tábuas com veios; retângulo de luar que entra pela janela
WX=(-2.3,-.1);YP=4.2;WZ=(1.9,4.0)
nx,ny=900,420;X,Y=np.meshgrid(np.linspace(-11,12,nx),np.linspace(-6,YP,ny),indexing='ij');Z=X*0;tb=np.floor(Y/.42);r=np.random.default_rng(4);tm=r.random(60)[(tb%60).astype(int)];n=ruido3(np.stack([X*.8,Y*7,Z],-1),1.,3);C=degr(np.clip(.25+.4*tm+.45*(n-.5),0,1),'#3a3f7a','#4d5391','#6468a5');f=np.abs(Y/.42-tb-.5);C=mist(C,'#171c4a',suave(.455,.49,f)*.95);jx=(X+tm*7)%3.1;C=mist(C,'#171c4a',(np.abs(jx-.02)<.02)*.8)
def luar(x,y): # projeção da janela no chão, com a cruz do caixilho
    k=.72;u=(x-WX[0]-.0+(YP-y)*-.30)/(WX[1]-WX[0]);v=((YP-y)*k-WZ[0]*.62)/((WZ[1]-WZ[0])*.95);d=lambda q,a,b,e:suave(a-e,a+e,q)*suave(b+e,b-e,q);m=d(u,0,1,.025)*d(v,0,1,.03);return m*(1-d(u,.47,.53,.012))*(1-d(v,.47,.53,.012))
L=luar(X,Y);C=C*(1-.62*L[...,None])+(C*.55+hexa('#cfdcff')*.62)*.62*L[...,None];C*=(1-.35*suave(4,10,np.hypot(X-0,Y)))[...,None];objeto('chao',np.stack([X,Y,Z],-1),grade(nx,ny,False),np.clip(C,0,1),Mp)
# parede: reboco e lambri
nx,nz=700,260;X,Z=np.meshgrid(np.linspace(-11,12,nx),np.linspace(0,6,nz),indexing='ij');n=ruido3(np.stack([X,Z,X*0],-1),1.1,8);C=degr(np.clip(.5+.5*(n-.5)+.08*Z,0,1),'#27306f','#333d80','#465296');lb=np.abs((X/.55)%1-.5);D=degr(np.clip(.4+.4*(n-.5),0,1),'#3d3b72','#4b4884','#5d5a98');D=mist(D,'#171a44',suave(.45,.485,lb)*.9);b=suave(1.36,1.33,Z);C=C*(1-b[...,None])+D*b[...,None];C*=(1-.4*suave(3,9,np.abs(X-1)))[...,None];hl=np.exp(-(((X+1.2)/2.4)**2+((Z-3)/1.9)**2));C=C+(hexa('#aebdf5')*.22)*hl[...,None];objeto('parede',np.stack([X,X*0+YP,Z],-1),[q[::-1] for q in grade(nx,nz,False)],np.clip(C,0,1),Mp)
caixa('rodape',(-11,YP-.07,0),(12,YP,.22),'#474583');caixa('friso',(-11,YP-.09,1.33),(12,YP,1.45),'#6b68a8')
# janela
Vj=np.array([[WX[0],YP-.02,WZ[0]],[WX[1],YP-.02,WZ[0]],[WX[1],YP-.02,WZ[1]],[WX[0],YP-.02,WZ[1]]]);nu=60;U,W=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nu),indexing='ij');P=np.stack([WX[0]+U*(WX[1]-WX[0]),U*0+YP-.02,WZ[0]+W*(WZ[1]-WZ[0])],-1);Cj=degr(W,'#a9c4ee','#6d8fd6','#4668b8');ld=np.hypot((U-.70)*2.2,(W-.66)*2.1);Cj=mist(Cj,'#fff6d4',suave(.44,.41,ld));Cj=mist(Cj,'#dfe8ff',np.exp(-(ld/.75)**2)*.55*(ld>.42));objeto('ceu',P,[q[::-1] for q in grade(nu,nu,False)],Cj,Mp)
for a,b in(((WX[0]-.14,WZ[0]-.14),(WX[1]+.14,WZ[0])),((WX[0]-.14,WZ[1]),(WX[1]+.14,WZ[1]+.14)),((WX[0]-.14,WZ[0]),(WX[0],WZ[1])),((WX[1],WZ[0]),(WX[1]+.14,WZ[1])),(((WX[0]+WX[1])/2-.045,WZ[0]),((WX[0]+WX[1])/2+.045,WZ[1])),((WX[0],(WZ[0]+WZ[1])/2-.045),(WX[1],(WZ[0]+WZ[1])/2+.045))):caixa(f'c{a}{b}',(a[0],YP-.13,a[1]),(b[0],YP-.02,b[1]),'#7f83c4')
caixa('peitoril',(WX[0]-.28,YP-.34,WZ[0]-.24),(WX[1]+.28,YP,WZ[0]-.13),'#8f93d2')
# lousa com rabiscos do experimento
caixa('lousa_m',(1.15,YP-.10,1.75),(4.55,YP-.01,3.95),'#7d6a9c');nu,nv=500,320;U,W=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij');n=ruido3(np.stack([U*5,W*3,U*0],-1),1.,5);C=degr(np.clip(n,0,1),'#1f3d55','#28495f','#315469');a,b=U*3.16,W*1.96
def risco(P,e=.020):
    d=np.full(a.shape,9.)
    for (x0,y0),(x1,y1) in zip(P[:-1],P[1:]):L_=(x1-x0)**2+(y1-y0)**2+1e-9;k=np.clip(((a-x0)*(x1-x0)+(b-y0)*(y1-y0))/L_,0,1);d=np.minimum(d,np.hypot(a-x0-k*(x1-x0),b-y0-k*(y1-y0)))
    return suave(e,e*.45,d)
R=np.zeros(a.shape);ci=lambda x,y,r,p=0,q=tau:[(x+r*math.cos(k),y+r*.92*math.sin(k)) for k in np.linspace(p,q,30)]
for P_ in(ci(.75,1.15,.42),ci(.60,1.22,.10),ci(.90,1.22,.10),[(.70,1.05),(.75,.93),(.80,1.05)],[(1.30,1.15),(1.95,.62)],[(1.95,.62),(1.80,.64)],[(1.95,.62),(1.90,.76)],ci(2.30,.55,.20),ci(2.12,.74,.08),[(2.50,.50),(2.72,.46),(2.85,.56)],ci(2.62,1.35,.10,-1,1),ci(2.62,1.35,.20,-1,1),ci(2.62,1.35,.30,-1,1),[(.25,.35),(1.35,.35)],[(.25,.22),(1.05,.22)],[(1.55,1.70),(2.9,1.70)]):R=np.maximum(R,risco(P_))
C=mist(C,'#dfe8f4',R*.85*(.6+.6*n));objeto('lousa',np.stack([1.27+a,U*0+YP-.115,1.87+b],-1),[q[::-1] for q in grade(nu,nv,False)],C,Mp);caixa('giz',(1.5,YP-.24,1.66),(4.2,YP-.02,1.75),'#8d7aac')
# bancada com vidraria e luminária, estante com livros
caixa('tampo',(5.0,2.7,1.30),(8.6,YP-.05,1.44),'#7a6796');[caixa(f'pe{i}',(x,y,0),(x+.16,y+.16,1.3),'#5f5080') for i,(x,y) in enumerate(((5.1,2.8),(8.3,2.8),(5.1,3.9),(8.3,3.9)))]
t=np.linspace(0,1,40);vid=anime('vidraria',brilho_=.9,duro=40,**K)
def torn(n,x,y,z,h,rf,cor):a_=np.linspace(0,tau,40,endpoint=False);rr=np.array([rf(k) for k in t]);V=np.stack([x+np.outer(rr,np.cos(a_)),y+np.outer(rr,np.sin(a_)),z+np.repeat(t[:,None],40,1)*h],-1);o=objeto(n,V,grade(40,40,True,True),np.tile(hexa(cor),(1600,1)).reshape(40,40,3),vid);contorno(o,T,.012)
torn('erlen',5.6,3.2,1.44,.62,lambda k:max(.02,.26*(1-k*.95)+.07 if k<.75 else .085),'#7fb6d8');torn('balao',6.4,3.3,1.44,.60,lambda k:max(.02,.24*math.sin(min(1,k/.72)*pi)**.6) if k<.62 else .075,'#8fc7b4');torn('lum',7.6,3.3,1.44,.9,lambda k:.24 if k<.06 else .035 if k<.6 else .10+.75*(1-k)*.8,'#c8a24e')
caixa('est',(-6.6,3.5,0),(-3.7,YP-.02,4.6),'#4d467e');r=np.random.default_rng(9)
for j in range(4):
    z=.35+j*1.05;caixa(f'pr{j}',(-6.45,3.42,z-.09),(-3.85,3.6,z),'#7a6fae',.010);x=-6.4
    while x<-4.05:
        w=r.uniform(.10,.24);h=r.uniform(.55,.82)
        if r.random()<.86:caixa(f'lv{j}{x:.2f}',(x,3.40,z),(x+w,3.55,z+h),['#a65a6c','#4f86a6','#c79a55','#5f9a7c','#8a6fb0','#b8b4d8'][r.integers(6)],.008)
        x+=w+.015
caixa('banco',(-3.1,3.2,.0),(-2.75,3.55,.9),'#5f5080')
for n,l,loc,al,bl in(('puxa',86,(-2.6,-4.2,1.05),(.12,0,.24),7),('bote',66,(-1.4,-8.6,1.75),(-.1,0,1.0),3),('sobrou',132,(-3.,-3.2,.75),(-.02,0,.30),15)):
    if len(sys.argv)>1 and sys.argv[1] not in(n,'todas'):continue
    c=camera(l,8);c.data.dof.use_dof=False;mirar(c,loc,al);bpy.context.view_layer.update();a=f'/dev/shm/pil/r/placa_sala_{n}.png';foto(a);im=cv2.imread(a)[...,:3];bl=int(bl*im.shape[1]/1920)|1
    # fundo levemente fora de foco; o chão perto do assunto continua nítido
    bz=cv2.GaussianBlur(im,(0,0),bl*.55);h=im.shape[0];yy=np.linspace(0,1,h)[:,None,None];k=np.clip((yy-(.62 if n!='bote' else .55))/.12,0,1);im=(im*k+bz*(1-k)).astype('uint8');cv2.imwrite(a,im);print(n,flush=True)
