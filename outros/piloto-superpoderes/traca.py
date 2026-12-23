"""Traça, a mascote do canal: mariposinha fofa com gola de pelo, antenas de pluma e lupa. Olha para -y; z para cima.
traca.py CENA FASE DE [larg am] [--so q,q]  -> /dev/shm/pil/t/CENA/00001.png (fundo transparente)"""
import sys,os,math,time;AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(AQ,'..','estudio'))
from nucleo import *;import esqueleto as E
CENA,FASE,DE=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);num=[int(v) for v in sys.argv[4:6] if v.isdigit()];LARG=num[0] if num else 1080;AM=num[1] if len(num)>1 else 6;SO=[int(v) for v in sys.argv[sys.argv.index('--so')+1].split(',')] if '--so' in sys.argv else None
FPS=24;s=limpar();preparar(larg=LARG,amostras=AM,fps=FPS,borrao=False,plano=True);s.render.resolution_y=LARG;s.render.film_transparent=True;s.cycles.max_bounces=0;s.cycles.transparent_max_bounces=64;s.cycles.min_transparent_bounces=64;s.render.threads_mode='FIXED';s.render.threads=2;s.render.image_settings.color_mode='RGBA'
Rx=E.Rx;Ry=E.Ry;Rz=E.Rz;Tr=E.Tr;SB='#7a5a9a'
pelo=anime('pelo',sombra=SB,forca=.55,rim=.3,pincel=.08,quente=.2);liso=anime('liso',sombra='#6a5a9a',forca=.55,brilho_=.8,duro=40,rim=.2,pincel=.03);asa=anime('asa',sombra=SB,forca=.45,rim=0,pincel=.12,quente=.05);TT=tinta('tt','#3a2030')
def ob(n,V,F,C,m,esp=.016,sub=0):
    o=objeto(n,V,F,C,m,sub=sub) if sub else objeto(n,V,F,C,m)
    if esp:contorno(o,TT,esp)
    return o
def esf(n,r,cor,m,esp=.016,def_=None,nu=40,nv=56):
    th=np.linspace(0,pi,nu);ph=np.linspace(0,tau,nv,endpoint=False);T_,P_=np.meshgrid(th,ph,indexing='ij');D=np.stack([np.sin(T_)*np.cos(P_),np.sin(T_)*np.sin(P_),np.cos(T_)],-1);V=D*np.array(r,float)
    if def_ is not None:V=def_(V,D)
    return ob(n,V,grade(nu,nv),cor(D,V) if callable(cor) else np.tile(hexa(cor),(nu,nv,1)),m,esp)
def tufo(p,d,cima,L,w,c0,c1,curva=.35,seg=7):
    """Mecha de pelo: folha pontuda e gordinha."""
    d=np.array(d,float);d/=np.linalg.norm(d);u=np.array(cima,float);y=np.cross(u,d);y/=np.linalg.norm(y)+1e-9;z=np.cross(d,y);V=[];C=[];nv=8
    for i in range(seg):
        t=i/(seg-1);r=w*(math.sin(pi*min(1,t*.86+.14))**.8 if t<1 else .02);c=np.array(p)+d*L*t-z*curva*L*t*t
        for j in range(nv):a=tau*j/nv;V.append(c+y*r*math.cos(a)+z*r*.45*math.sin(a))
        C+=[mist(np.array([hexa(c0)]),c1,np.array([t**1.4]))[0]]*nv
    F=[tuple(i*nv+k for k in(j,(j+1)%nv)) + tuple((i+1)*nv+k for k in((j+1)%nv,j)) for i in range(seg-1) for j in range(nv)]+[tuple(range(nv))[::-1],tuple((seg-1)*nv+j for j in range(nv))];return np.array(V),F,np.array(C)
def junta(n,lista,m,esp=.012):
    V=[];F=[];C=[];b=0
    for v,f,c in lista:V.append(v);C.append(c);F+=[tuple(i+b for i in q) for q in f];b+=len(v)
    return ob(n,np.concatenate(V),F,np.concatenate(C),m,esp)
rg=np.random.default_rng(4);P={}
# corpo em pera com listras
def cb(D,V):
    z=D[...,2]+.03*np.sin(np.arctan2(D[...,1],D[...,0])*8);C=np.tile(hexa('#f3d7a4'),D.shape[:2]+(1,))
    for c in(-.72,-.30,.12):C=mist(C,'#a8683a',suave(.13,.10,np.abs(z-c)))
    return C
P['corpo']=esf('corpo',(.56,.50,.80),cb,pelo,def_=lambda V,D:V*np.stack([1+.10*np.clip(-D[...,2],-1,1),1+.10*np.clip(-D[...,2],-1,1),np.ones(D.shape[:2])],-1),nu=110,nv=180)
# gola de pelo em três voltas
for k,(z,r,L,n,c0,c1,ab) in enumerate(((.60,.30,.62,17,'#e8c48c','#fff0cc',-.75),(.70,.28,.52,15,'#f3d9a8','#fffaea',-.42),(.80,.22,.42,13,'#fff0d0','#ffffff',-.10))):
    P[f'gola{k}']=junta(f'gola{k}',[tufo((r*math.cos(a),r*.9*math.sin(a),0),(math.cos(a),math.sin(a),ab+rg.uniform(-.1,.1)),(0,0,1),L*rg.uniform(.88,1.12),.17,c0,c1,.28) for a in(tau*(i+.5*k)/n+rg.uniform(-.06,.06) for i in range(n))],pelo)
# cabeça
def cc(D,V):
    x,y,z=D[...,0],D[...,1],D[...,2];C=np.tile(hexa('#c98a4e'),D.shape[:2]+(1,));f=np.minimum(((np.abs(x)-.34)/.42)**2+((z+.02)/.60)**2,(x/.42)**2+((z+.38)/.40)**2);C=mist(C,'#fff0d0',suave(1.03,.97,f+.05*np.sin(np.arctan2(z,x)*16))*(y<0))
    for q in(-1,1):C=mist(C,'#ff9a8a',suave(1.1,.5,np.sqrt(((x-q*.62)/.15)**2+((z+.36)/.10)**2))*(y<0)*.85)
    return C
P['cabeca']=esf('cabeca',(.72,.62,.62),cc,pelo,nu=110,nv=200)
P['topete']=junta('topete',[tufo((x,-.12,.52),(x*1.3,-.45,1.),(0,1,0),L,.12,'#c98a4e','#f3d09a',.6) for x,L in((-.16,.34),(.0,.46),(.15,.36))],pelo)
for l,sg in(('e',1),('d',-1)):
    P['olho'+l]=esf('olho'+l,(.255,.20,.30),lambda D,V:degr(np.clip(.5-.5*D[...,2],0,1),'#ffffff','#fffdf6','#dfe8ff'),liso,.030,nu=48,nv=72)
    def ir(D,V):
        R=np.hypot(D[...,0],D[...,2]);C=np.tile(hexa('#5a2a1c'),D.shape[:2]+(1,));C=mist(C,'#c9702c',suave(.35,-.5,D[...,2])*suave(.95,.75,R));C=mist(C,'#1c0c14',suave(.68,.62,R));return C
    P['iris'+l]=esf('iris'+l,(.185,.05,.215),ir,asa,0);P['luz'+l]=esf('luz'+l,(.062,.03,.078),'#ffffff',asa,0,nu=16,nv=20);P['luzb'+l]=esf('luzb'+l,(.030,.03,.036),'#fff2dc',asa,0,nu=12,nv=16)
    # pálpebra: meia casca que gira
    th=np.linspace(0,pi/2,18);ph=np.linspace(0,tau,40,endpoint=False);T_,P_=np.meshgrid(th,ph,indexing='ij');V=np.stack([np.sin(T_)*np.cos(P_)*.275,np.sin(T_)*np.sin(P_)*.225,np.cos(T_)*.32],-1);P['palp'+l]=ob('palp'+l,V,grade(18,40,False,True) if False else [tuple(i*40+k for k in(j,(j+1)%40))+tuple((i+1)*40+k for k in((j+1)%40,j)) for i in range(17) for j in range(40)],np.tile(hexa('#d99a5e'),(18,40,1)),pelo,.012)
    # antena de pluma
    L=[];esp=[];n=22
    for i in range(n+1):t=i/n;esp.append(np.array([sg*(.10+.62*t**1.2),-.05-.10*t,.95*math.sin(t*1.75)*.92]))
    for i in range(2,n):
        t=i/n;d=esp[i+1]-esp[i-1];d/=np.linalg.norm(d);nn=np.array([-d[2],0,d[0]]);c=.30*math.sin(pi*min(1,t*.95+.08))**.7
        for q in(-1,1):L.append(tufo(esp[i],nn*q+d*.75,(0,-1,0),c,.030,'#a85a2a','#f0a858',.0,5))
    for i in range(n):L.append(tufo(esp[i],esp[i+1]-esp[i],(0,-1,0),np.linalg.norm(esp[i+1]-esp[i])*1.6,.034,'#7a3a1c','#7a3a1c',0,4))
    P['ant'+l]=junta('ant'+l,L,pelo,.008)
    # asas: lente fina desenhada
    def asa_(n,per,cs,oc,ro):
        nu,nv=84,300;u=np.linspace(0,1,nu)**.8;a=np.linspace(0,tau,nv,endpoint=False);U,A_=np.meshgrid(u,a,indexing='ij');cx,cz,f=per;R=f(a);X=(cx+U*R[None]*np.cos(A_))*sg;Z=cz+U*R[None]*np.sin(A_);es=.028*np.sqrt(np.clip(1-U**4,0,1));d=np.hypot(X,Z);D=np.clip(d/d.max(),0,1);C=degr(np.clip(D+.05*np.sin(A_*9),0,1),*cs);C=mist(C,'#fff0cc',suave(.045,.03,np.abs(U-.80+.02*np.sin(A_*14))));C=mist(C,'#6a3524',suave(.88,.90,U));C=mist(C,'#f0b060',suave(.955,.965,U))
        e=np.hypot(X-sg*oc[0],Z-oc[1])/ro
        for r_,h in((1.,'#4a2030'),(.84,'#ffd070'),(.62,'#e8683a'),(.40,'#2a1424')):C=mist(C,h,suave(r_+.03,r_-.03,e))
        C=mist(C,'#ffffff',suave(1.1,.9,np.hypot(X-sg*(oc[0]-.12*ro/.3*1.),Z-oc[1]-.13*ro/.3)/(.24*ro)))
        nerv=np.min([np.abs(np.arctan2(Z,X*sg)-k)*d for k in(-.9,-.5,-.15,.2,.5,.8,1.1)],0);C=mist(C,'#8a4a2c',suave(.020,.008,nerv)*suave(.15,.4,d)*suave(.80,.72,U)*(e>1.05)*.55)
        A1=np.stack([X,-es,Z],-1);B1=np.stack([X,es,Z],-1);V=np.concatenate([A1.reshape(-1,3),B1.reshape(-1,3)]);N=nu*nv;F=[]
        for i in range(nu-1):
            for j in range(nv):
                q=(i*nv+j,i*nv+(j+1)%nv,(i+1)*nv+(j+1)%nv,(i+1)*nv+j);q=q if sg>0 else q[::-1];F.append(q[::-1]);F.append(tuple(k+N for k in q))
        for j in range(nv):q=((nu-1)*nv+j,(nu-1)*nv+(j+1)%nv);q=(q[0],q[1],q[1]+N,q[0]+N);F.append(q[::-1] if sg>0 else q)
        return ob(n,V,F,np.concatenate([C.reshape(-1,3)]*2),asa,.020)
    P['asa1'+l]=asa_('asa1'+l,(1.05,.42,lambda a:.92+.30*np.cos(a-.75)+.12*np.cos(2*a-1.4)+.035*np.cos(9*a)),('#8a4a2c','#c9844a','#e8b070','#d98a4a'),(1.42,.72),.30)
    P['asa2'+l]=asa_('asa2'+l,(.72,-.50,lambda a:.66+.16*np.cos(a+.8)+.05*np.cos(3*a)+.03*np.cos(8*a)),('#a8603a','#e0a062','#f3cc90','#c9743c'),(.95,-.62),.20)
    # braços, mãos, pés
    for q in('bra','ant_'):P[q+l]=torno(q+l,[0,.06,.42,.46],[.05,.085,.075,.05],lambda t,k,V:np.tile(hexa('#8a4a2c'),t.shape+(1,)),pelo,nv=20,redondo=6);contorno(P[q+l],TT,.014)
    P['mao'+l]=esf('mao'+l,(.125,.12,.125),'#fff0d0',pelo,.014,nu=20,nv=28);P['pe'+l]=esf('pe'+l,(.15,.22,.11),'#8a4a2c',pelo,.014,nu=20,nv=28)
# bocas
def fita(n,pts,r,cor):
    pts=np.array(pts,float);k=len(pts);a=np.linspace(0,tau,8,endpoint=False);V=np.stack([np.stack([p[0]+0*a,p[1]+q*np.cos(a),p[2]+q*np.sin(a)],-1) for p,q in zip(pts,r*np.sin(np.linspace(.3,pi-.3,k))**.6)]);return ob(n,V,grade(k,8,True,True),np.tile(hexa(cor),(k,8,1)),asa,0)
P['sorriso']=fita('sorriso',[(x,0,.9*x*x-.02) for x in np.linspace(-.17,.17,24)],.020,'#4a1c24')
def bo(D,V):x,z=D[...,0],D[...,2];C=np.tile(hexa('#6a1a2c'),D.shape[:2]+(1,));return mist(C,'#ff7a7a',suave(1.04,.96,np.sqrt((x/.72)**2+((z+.72)/.52)**2)))
P['aberta']=esf('aberta',(.17,.05,.20),bo,asa,.016)
# lupa
a=np.linspace(0,tau,60,endpoint=False);b=np.linspace(0,tau,14,endpoint=False);A_,B_=np.meshgrid(a,b,indexing='ij');V=np.stack([(.36+.045*np.cos(B_))*np.cos(A_),.045*np.sin(B_),(.36+.045*np.cos(B_))*np.sin(A_)],-1);F=[(i*14+j,i*14+(j+1)%14,((i+1)%60)*14+(j+1)%14,((i+1)%60)*14+j) for i in range(60) for j in range(14)];P['aro']=ob('aro',V,F,np.tile(hexa('#f2b63c'),(60,14,1)),liso,.014)
P['cabo']=torno('cabo',[0,.05,.45,.52],[.05,.062,.055,.03],lambda t,k,V:degr(t,'#a83a3a','#d9503c'),liso,nv=20,redondo=6);contorno(P['cabo'],TT,.014)
vd=brilho('vidro','#dff6ff',1.);vd.node_tree.nodes['MIX'].inputs[0].default_value=.07;P['lente']=esf('lente',(.35,.01,.35),'#ffffff',vd,0,nu=24,nv=40);vb=brilho('vidrob','#ffffff',1.);vb.node_tree.nodes['MIX'].inputs[0].default_value=.75;P['refl']=fita('refl',[(.25*math.cos(t),-.02,.25*math.sin(t)) for t in np.linspace(1.9,2.7,16)],.030,'#ffffff');P['refl'].data.materials[0]=vb
# ---------- atuação ----------
K=lambda *c:list(c);C=dict(pos=K((0,(0,0))),gira=K((0,(0,0,0))),cab=K((0,(0,0,0))),olho=K((0,(0,0))),palp=K((0,.12)),iris=K((0,1.)),boca=K((0,0.)),me=K((0,(.62,-.45,-.10))),md=K((0,(-.62,-.45,-.10))),asa=K((0,.10)),bate=3.2,pisca=(1.2,),lupa=False,dur=2.5,zoom=1.)
if CENA=='espia': # sobe pela beirada de baixo, espia e aponta
    C.update(dur=3.,pos=K((0,(0,-3.2)),(.45,(0,-1.02),'f'),(2.5,(0,-1.0)),(3.,(0,-1.0))),cab=K((0,(0,.2,0)),(.6,(.35,-.05,.12)),(1.2,(-.35,-.02,-.12)),(1.7,(0,-.05,.16)),(3.,(.05,-.05,.2))),olho=K((0,(0,.4)),(.55,(.8,0),'f'),(1.05,(.8,0)),(1.15,(-.8,0),'f'),(1.6,(-.8,0)),(1.7,(0,.05),'f')),md=K((0,(-.6,-.5,-.1)),(1.65,(-.6,-.5,-.1)),(1.95,(-1.05,-.55,1.05),'f'),(2.2,(-.95,-.55,.90)),(2.4,(-1.05,-.55,1.05)),(3.,(-1.0,-.55,1.0))),pisca=(1.1,2.45),boca=K((0,0),(1.7,0),(1.9,.55,'f'),(3.,.45)))
elif CENA=='susto': # leva o susto: encolhe, estica, asas abertas e queixo caído
    C.update(dur=2.75,pos=K((0,(0,0)),(.30,(0,-.02)),(.42,(0,-.28),'f'),(.60,(0,.42),'f'),(1.0,(0,.0)),(2.75,(0,.0))),gira=K((0,(0,0,0)),(.42,(0,.05,0)),(.6,(0,-.16,0),'f'),(1.1,(0,-.04,0))),cab=K((0,(.1,.05,.08)),(.3,(.1,.05,.08)),(.42,(0,.18,0),'f'),(.6,(0,-.12,0),'f'),(1.1,(0,0,0)),(1.9,(.06,0,.10)),(2.75,(-.05,0,-.08))),palp=K((0,.15),(.32,.15),(.42,.95,'f'),(.55,-.25,'f'),(2.75,-.2)),iris=K((0,1),(.42,1),(.56,.50,'f'),(2.75,.56)),boca=K((0,0),(.42,0),(.58,1.35,'f'),(1.6,1.15),(2.75,1.2)),asa=K((0,.1),(.42,.75),(.58,-.12,'f'),(2.75,.0)),me=K((0,(.55,-.45,-.1)),(.42,(.35,-.55,.1)),(.62,(.62,-.55,.58),'f'),(1.2,(.52,-.62,.50)),(2.75,(.52,-.62,.50))),md=K((0,(-.55,-.45,-.1)),(.42,(-.35,-.55,.1)),(.62,(-.62,-.55,.58),'f'),(1.2,(-.52,-.62,.50)),(2.75,(-.52,-.62,.50))),pisca=(1.75,1.95),bate=5)
elif CENA=='lupa': # examina com a lupa: olho gigante
    C.update(dur=3.,lupa=True,pos=K((0,(1.5,-.1)),(.5,(0,0),'f'),(3.,(0,0))),gira=K((0,(0,0,.25)),(.5,(0,0,0),'f'),(3.,(0,0,0))),cab=K((0,(.2,0,0)),(.9,(-.12,.08,.10)),(1.7,(-.05,.10,.14)),(2.2,(.12,-.02,-.10)),(3.,(.10,-.02,-.12))),md=K((0,(-.75,-.6,-.05)),(.6,(-.75,-.7,.0)),(.95,(-.33,-1.02,.52),'f'),(2.0,(-.33,-1.02,.52)),(2.35,(-.95,-.65,.35),'f'),(3.,(-.95,-.65,.32))),olho=K((0,(0,0)),(.9,(.0,-.1)),(1.3,(.45,-.2)),(1.75,(-.4,-.2)),(2.2,(0,.05))),palp=K((0,.15),(.95,.10),(1.4,.25),(2.2,.05)),boca=K((0,0),(2.15,0),(2.4,.7,'f'),(3.,.5)),pisca=(2.25,))
elif CENA=='fuga': # sai voando assustada
    C.update(dur=2.,pos=K((0,(0,0)),(.35,(-.1,-.2)),(1.5,(3.6,1.7),'d'),(2.,(5.,2.4))),gira=K((0,(0,0,0)),(.35,(.4,0,.1)),(1.2,(-.9,0,-.35)),(2.,(-.9,0,-.4))),olho=K((0,(-.5,0)),(.4,(.8,.1))),iris=K((0,.6),(2.,.6)),palp=K((0,-.1)),boca=K((0,1.),(2.,1.2)),bate=9,me=K((0,(.6,-.5,.5))),md=K((0,(-.6,-.5,.5))),pisca=())
N=int(C['dur']*FPS);dt=1/FPS;at=lambda n,t:E.curva(C[n],t);sp={}
def mv(n,x,f,z,r=0.):
    if n not in sp:sp[n]=E.Mola(f,z,r,x);return np.array(x,float)
    return sp[n].passo(x,dt)
ant={}
def poe(n,M,q,esc=None):
    o=P[n];qq=M.to_quaternion();
    if n in ant and ant[n].dot(qq)<0:qq.negate()
    ant[n]=qq.copy();o.location=M.translation;o.rotation_quaternion=qq;o.keyframe_insert('location',frame=q);o.keyframe_insert('rotation_quaternion',frame=q)
    if esc is not None:o.scale=esc if hasattr(esc,'__len__') else (esc,)*3;o.keyframe_insert('scale',frame=q)
for q in range(1,N+1):
    t=(q-1)/FPS;p=mv('pos',at('pos',t),3.4,.55,.3);g=mv('gira',at('gira',t),3.,.55,.2);ch=mv('cab',at('cab',t)+np.array([.02*math.sin(t*1.7),.02*math.sin(t*2.6),.02*math.sin(t*1.3)]),3.2,.5,.4);fl=.05*math.sin(t*4.2);R=Tr(p[0],0,p[1]+fl)@Rz(g[0])@Rx(g[1])@Ry(g[2]);v=mv('vel',[p[0],p[1]],2.4,.35,0);lag=np.array([p[0]-v[0],p[1]-v[1]]);es=1+.10*np.clip(lag[1],-1.2,1.2);poe('corpo',R@Tr(0,0,-.35),q,(1/es**.5,1/es**.5,es))
    for k in range(3):gl=mv(f'g{k}',[ch[0]*.4,-lag[1]*.25+ch[1]*.3,lag[0]*.3+ch[2]*.4],3.-.4*k,.35,.2);poe(f'gola{k}',R@Tr(0,0,.18+.10*k)@Rz(gl[0])@Rx(gl[1])@Ry(gl[2]),q)
    H=R@Tr(0,-.06,.92)@Rz(ch[0])@Rx(ch[1])@Ry(ch[2]);poe('cabeca',H,q);poe('topete',H@Rx(-lag[1]*.5+.04*math.sin(t*3)),q)
    ol=mv('olho',at('olho',t),7.,.85,.1);pl=float(mv('palp',float(at('palp',t)),7,.8));pc=max([0]+[1-abs(t-x)/.09 for x in C['pisca'] if abs(t-x)<.09]);pl=pl+(1.05-pl)*pc;ir_=float(mv('iris',float(at('iris',t)),6,.6))
    for l,sg in(('e',1),('d',-1)):
        O=H@Tr(sg*.30,-.47,.05)@Rz(sg*.20)@Rx(-.05);gr=1.0+(.0 if not C['lupa'] else 0);poe('olho'+l,O,q);G=O@Tr(ol[0]*.075,0,ol[1]*.07)@Rz(ol[0]*.30)@Rx(-ol[1]*.25);poe('iris'+l,G@Tr(0,-.172,0),q,(ir_,1,ir_));poe('luz'+l,G@Tr(.055,-.222,.085),q);poe('luzb'+l,G@Tr(-.06,-.215,-.085),q)
        poe('palp'+l,O@Rx(-1.15+pl*1.75)@Ry(sg*.06),q);al=mv('an'+l,[lag[0]*.9-ch[2]*.8,-lag[1]*1.1-ch[1]*.8],2.1,.28,.1);poe('ant'+l,H@Tr(sg*.20,-.05,.48)@Ry(al[0]+.05*math.sin(t*2.6+sg))@Rx(al[1]+.05*math.sin(t*2.1)),q)
        w=float(mv('asa'+l,float(at('asa',t)),5,.45))+.30*max(0,math.sin(t*tau*C['bate']/2+.3))**2*(.6 if C['bate']<4 else 1.4);poe('asa1'+l,R@Tr(sg*.16,.34,.10)@Rz(sg*(w+.12))@Ry(-sg*.08),q);w2=float(mv('asb'+l,w,3.2,.4));poe('asa2'+l,R@Tr(sg*.16,.40,-.10)@Rz(sg*(w2*.8+.10)),q)
        m=mv('m'+l,at('me' if l=='e' else 'md',t),4.2,.55,.2);om=R@Vector((sg*.36,-.22,.10));mm=R@Vector(m);j,mm=E.dois_ossos(om,mm,.46,.46,(sg*.8,.3,-1.));poe('bra'+l,E.alinhar(om,j-om),q);poe('ant_'+l,E.alinhar(j,mm-j),q);poe('mao'+l,E.alinhar(mm,mm-j),q)
        if l=='d':MD=mm
        f_=mv('p'+l,[lag[0]*.6,-lag[1]*.8],2.4,.3);poe('pe'+l,R@Tr(sg*.22,-.12,-1.12)@Ry(f_[0])@Rx(.35+f_[1]+.08*math.sin(t*3+sg)),q)
    b=max(0,float(mv('boca',float(at('boca',t)),6,.6)));B=H@Tr(0,-.605,-.27)@Rx(-.25);poe('sorriso',B,q,.001 if b>.12 else 1.);poe('aberta',B@Tr(0,.02,-.06*b),q,(.6+.4*b,1,b) if b>.12 else .001)
    if C['lupa']:
        LU=Tr(*MD)@Ry(.25+.05*math.sin(t*2))@Rx(-.05);poe('cabo',LU@Tr(0,0,-.30)@Ry(-pi/2),q)
        for n in('aro','lente','refl'):poe(n,LU@Tr(0,0,.60),q)
        # olho gigante quando a lente passa na frente do olho direito dele
        od=(LU@Vector((0,0,.60)));e=(H@Vector((-.30,-.47,.05)));k=float(suave(.55,.12,math.hypot(od.x-e.x,od.z-e.z)))
        for n in('olhod','irisd','luzd','luzbd','palpd'):
            o=P[n];f=1+.38*k;o.scale=tuple(np.array(o.scale)*0+np.array([f*(ir_ if n=='irisd' else 1),1+.1*k,f*(ir_ if n=='irisd' else 1)]));o.keyframe_insert('scale',frame=q)
            if n in('irisd','luzd','luzbd'):o.location=o.location+(H.to_3x3()@Vector((0,-.055*k,0)));o.keyframe_insert('location',frame=q)
if not C['lupa']:
    for n in('aro','cabo','lente','refl'):P[n].hide_render=True
cam=camera(50,8);cam.data.dof.use_dof=False;mirar(cam,(0,-11.,.55),(0,0,.12));cam.data.lens=78
d=f'/dev/shm/pil/t/{CENA}/';os.makedirs(d,exist_ok=True)
for q in (SO or list(range(1,N+1,2))[FASE::DE]):
    a_=f'{d}{q:05d}.png'
    if os.path.exists(a_) and not SO:continue
    s.frame_set(q);foto(a_)
print(CENA,FASE,'fim',N,flush=True)
