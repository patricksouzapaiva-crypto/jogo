"""Recife desenhado: corais, esponjas, leques, algas e rochas no mesmo traço do personagem."""
from nucleo import *
PH='/dev/shm/bl/ph/'
def tubo(pts,rs,nv=10):
    pts=np.array(pts);n=len(pts);T=np.gradient(pts,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;a=np.linspace(0,tau,nv,endpoint=False);V=[];u=np.array([.31,.95,.05])
    for i in range(n):b=np.cross(T[i],u);b/=np.linalg.norm(b)+1e-9;c=np.cross(b,T[i]);u=c;V.append(pts[i]+rs[i]*(np.cos(a)[:,None]*b+np.sin(a)[:,None]*c))
    return np.array(V)
class Juntar:
    def __init__(o):o.V=[];o.F=[];o.C=[];o.n=0
    def pos(o,V,F,C):V=np.asarray(V).reshape(-1,3);o.V.append(V);o.F+=[tuple(i+o.n for i in f) for f in F];o.C.append(np.asarray(C).reshape(-1,3));o.n+=len(V)
    def fim(o,nome,mat,**k):return objeto(nome,np.concatenate(o.V),o.F,np.concatenate(o.C),mat,**k)
def ramoso(nome,mat,seed,alt=1.2,cs=('#c65a8a','#f088a8','#ffd0cc'),plano=False,ang=.55,niveis=4,r0=.10):
    r=np.random.default_rng(seed);J=Juntar()
    def ramo(p,d,l,ra,nv):
        n=6;P=[p];q=p.copy();e=d.copy()
        for i in range(n):e=e+r.normal(0,.09,3)*(1,.25 if plano else 1,1)+np.array([0,0,.05]);e/=np.linalg.norm(e);q=q+e*l/n;P.append(q.copy())
        t=np.linspace(0,1,n+1);R=ra*(1-.38*t);ponta=nv==0
        if ponta:R=R*np.sqrt(np.clip(1-np.clip((t-.72)/.28,0,1)**2,.02,1))*(1+.25*np.exp(-((t-.75)/.2)**2))
        V=tubo(P,R,8);k=np.clip(V[...,2]/alt,0,1);J.pos(V,grade(n+1,8,True,True),degr(np.clip(k*1.05,0,1),*cs))
        if nv>0:
            for j in range(3 if nv>1 and r.random()<.55 else 2):
                a=r.uniform(0,tau) if not plano else (0 if j%2 else pi)+r.normal(0,.12);w=ang*r.uniform(.7,1.3);x=np.cross(e,(0,1,.01));x/=np.linalg.norm(x);y=np.cross(e,x);dd=e*math.cos(w)+(x*math.cos(a)+y*math.sin(a))*math.sin(w);dd[2]=abs(dd[2])*.8+.2;ramo(P[-1-j%2],dd/np.linalg.norm(dd),l*r.uniform(.66,.86),ra*.66,nv-1)
    for b in range(3 if not plano else 1):a=b*2.1+r.random();ramo(np.array([.05*math.cos(a),.05*math.sin(a),-.08]),np.array([.35*math.cos(a),(.35*math.sin(a) if not plano else 0),1.]),alt*.36,r0,niveis)
    return J.fim(nome,mat)
def leque(nome,mat,seed,alt=1.3,cs=('#8a4fa8','#c078c8','#f0b0d8')):
    """Gorgônia: leque plano com malha de raminhos."""
    r=np.random.default_rng(seed);J=Juntar()
    def ramo(p,a,l,ra,nv):
        n=4;P=[p];b=a
        for i in range(n):b+=r.normal(0,.07);p=p+np.array([math.sin(b),.0+.05*r.normal(),math.cos(b)])*l/n;P.append(p)
        V=tubo(P,np.linspace(ra,ra*.72,n+1),6);J.pos(V,grade(n+1,6,True,True),degr(np.clip(V[...,2]/alt,0,1),*cs))
        if nv:
            for s in(-1,1):ramo(P[-1],b+s*r.uniform(.22,.42),l*r.uniform(.72,.90),ra*.70,nv-1)
            if nv>2:ramo(P[2],b+r.choice([-1,1])*.55,l*.6,ra*.55,nv-2)
    ramo(np.array([0,0,-.08]),0.,alt*.26,.050,6);return J.fim(nome,mat)
def tubos(nome,mat,seed,alt=.9,cs=('#c0702a','#f0a838','#ffd870'),n=7):
    r=np.random.default_rng(seed);J=Juntar()
    for i in range(n):
        a=i*2.4;d=.10+.055*i;h=alt*r.uniform(.5,1.05);R=.10*r.uniform(.8,1.25);b=np.array([d*math.cos(a),d*math.sin(a),-.05]);t=np.linspace(0,1,12);P=[b+np.array([.18*d*math.cos(a)*u*u*3,.18*d*math.sin(a)*u*u*3,h*u]) for u in t];P+=[P[-1]+np.array([0,0,.015]),P[-1]-np.array([0,0,.01]),P[-1]-np.array([0,0,.22])];rr=list(R*(.78+.30*t+.05*np.sin(t*20+i)))+[R*1.10,R*.82,R*.62];V=tubo(P,rr,22);V[-2:,:,:]=V[-2:,:,:];T_=np.tile(np.append(t,[1,.9,0])[:,None],(1,22));C=degr(T_,*cs);C[-1]=hexa('#6a3f2a');C[-2]=C[-2]*.8;J.pos(V,grade(15,22,True,True),C)
    return J.fim(nome,mat)
def cerebro(nome,mat,seed,R=.6,cs=('#5a8fae','#8fd0c0','#d8f5d8')):
    nu,nv=80,130;th=np.linspace(0,pi*.60,nu);ph=np.linspace(0,tau,nv,endpoint=False);A,B=np.meshgrid(th,ph,indexing='ij');D=np.stack([np.sin(A)*np.cos(B),np.sin(A)*np.sin(B),np.cos(A)],-1);q=D+.35*np.stack([ruido3(D,1.6,seed+i,2)-.5 for i in range(3)],-1);f=np.sin(q[...,0]*17+2.5*np.sin(q[...,1]*7))+np.sin(q[...,1]*15+2.5*np.sin(q[...,2]*8));f=np.tanh(f*1.3);V=D*(R*(1+.03*f+.12*(ruido3(D,1.2,seed,2)-.5)))[...,None]*np.array([1,1,.78])-np.array([0,0,.02]);return objeto(nome,V,grade(nu,nv,True),mist(degr((f+1)/2,cs[0],cs[1]),cs[2],suave(.3,1,D[...,2])*suave(-.2,.6,f)*.7),mat)
def alga(nome,mat,seed,alt=2.2,cs=('#2f7a5a','#5fae5c','#c6da72'),n=6):
    """Folhas longas e onduladas; devolve lista (cada folha balança sozinha)."""
    r=np.random.default_rng(seed);o=[]
    for i in range(n):
        h=alt*r.uniform(.6,1.1);nu,nv=46,7;t=np.linspace(0,1,nu);w=.085*np.sin(np.clip(t*.94+.06,0,1)**.7*pi)**.8*r.uniform(.8,1.3);v=np.linspace(-1,1,nv);a=r.uniform(0,tau);X=np.zeros((nu,nv,3));X[...,0]=w[:,None]*v;X[...,1]=.05*np.sin(t*22+i)[:,None]*np.abs(v)**2*.9+.03*(1-v**2);X[...,2]=h*t[:,None];k=np.repeat(t[:,None],nv,1);C=mist(degr(k,*cs),'#f0f2a8',np.exp(-(v/.16)**2)[None]*.45*np.ones_like(k));q=objeto(f'{nome}{i}',X,grade(nu,nv,False),C,mat);m=q.modifiers.new('g','SOLIDIFY');m.thickness=.012;q.location=(.13*math.cos(i*2.4)*i**.5,.13*math.sin(i*2.4)*i**.5,-.05);q.rotation_quaternion=Quaternion((0,0,1),r.uniform(-.5,.5));o.append(q)
    return o
def balancar(o,N,fps,forca,fase,vel=1.25):
    b=o.modifiers.new('bal','SIMPLE_DEFORM');b.deform_method='BEND';b.deform_axis='Y'
    for q in range(1,N+9,4):t=q/fps;b.angle=forca*(math.sin(t*vel+fase)+.35*math.sin(t*vel*2.3+fase*1.7)+.35);b.keyframe_insert('angle',frame=q)
def rocha(nome,mat,modelo,tam,loc,giro):
    antes=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=PH+modelo+'/m.gltf');ob=[x for x in bpy.data.objects if x not in antes and x.type=='MESH'];ob=max(ob,key=lambda x:len(x.data.vertices));W=np.array([ob.matrix_world@v.co for v in ob.data.vertices]);F=[tuple(p.vertices) for p in ob.data.polygons]
    for x in [x for x in bpy.data.objects if x not in antes]:bpy.data.objects.remove(x)
    c=(W.min(0)+W.max(0))/2;W=(W-c)/(W.max(0)-W.min(0)).max()*tam;W=W@np.array(Matrix.Rotation(giro,3,'Z')).T;W[:,2]-=W[:,2].min()+tam*.08;n=ruido3(W+3,2.4,7);h=W[:,2]/max(W[:,2].max(),.01);C=degr(np.clip(h*.7+.6*(n-.5)+.15,0,1),'#7a7396','#a59bb0','#cfc3bb');mg=suave(.50,.62,h*.55+.75*(n-.18));C=mist(C,'#7fb86a',mg*.9);o=objeto(nome,W,F,C,mat);o.location=loc;return enxugar(o,9000)
