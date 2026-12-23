"""Inky e Blotchy atuando com fundo transparente. ator_polvo.py CENA FASE DE_QUANTOS [largura] [amostras] [--so q1,q2] -> /dev/shm/pil/a/CENA/00001.png"""
import sys,os,math,time,json;AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(AQ,'..','estudio'))
from nucleo import *;import nucleo,ave as V,polvo as O
from esqueleto import curva,Mola
CENA,FASE,DE=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);LARG=int(sys.argv[4]) if len(sys.argv)>4 and sys.argv[4].isdigit() else 1920;AM=int(sys.argv[5]) if len(sys.argv)>5 and sys.argv[5].isdigit() else 5;SO=[int(v) for v in sys.argv[sys.argv.index('--so')+1].split(',')] if '--so' in sys.argv else None
FPS=24;dt=1/FPS;s=limpar();preparar(larg=LARG,amostras=AM,fps=FPS,borrao=False,plano=True);s.render.resolution_y=LARG*9//16;s.render.film_transparent=True;s.cycles.max_bounces=0;s.render.threads_mode='FIXED';s.render.threads=1;s.cycles.adaptive_threshold=.08;s.render.image_settings.color_mode='RGBA'
E3=lambda *c:np.array(c,float);sv=lambda a,b,t:float(suave(a,b,np.array(float(t))));sen,cos=math.sin,math.cos;pis=lambda t,L:max([0]+[1-abs(t-q)/.10 for q in L])
def agua(i,o,d,t,alc=1.6,onda=.16,vel=2.4,cai=.0,enr=.4,f=None):
    """Braço solto na água: sai da coroa na direção d e ondula, a onda corre até a ponta."""
    d=V.norm(d);l1=V.norm(np.cross(d,[.13,.21,1.]));l2=np.cross(d,l1);f=i*1.7 if f is None else f;L=[]
    for k,u in enumerate((0,.14,.32,.52,.72,.88,1.)):
        w=onda*alc*u**.8;p=np.asarray(o,float)+d*alc*u+l1*w*sen(t*vel+f-k*.95)+l2*w*.7*cos(t*vel*.9+f*1.3-k*.95)+[0,0,-cai*alc*u*u]
        if k==6:p=p-d*enr*.35+l2*enr*.35*(1 if i%2 else -1)
        L.append(p)
    return np.array(L)
def em_pe(t,o,inc=(0,0),alt=1.25,**k):
    """Eixo do corpo em pé, com o manto pendendo um pouco para trás."""
    x,y=inc;o=np.asarray(o,float);return dict(eixo=[o,o+[x*.15,y*.15,.18*alt],o+[x*.45+.02,y*.45,.44*alt],o+[x*.8+.12,y*.8,.76*alt],o+[x+.32,y,alt]],t=t,**k)
def trilha(P,s,L,t,larg=None,raio=.10,alcb=1.5,abre=.12,**k):
    """Escorre por um caminho: a coroa está em s, o manto vem atrás e os braços vão na frente."""
    P=V.spline(P,600);c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];at=lambda q:np.array([np.interp(q,c,P[:,j]) for j in range(3)]);ex=[at(max(0,s-L*u)) for u in np.linspace(0,1,9)];B=[]
    for i in range(8):
        a=alcb*(.75+.25*sen(t*3.1+i*2.3));y=(i-3.5)/3.5;B.append([at(min(c[-1],s+a*u))+E3(0,abre*y*min(1,u*3)+.05*sen(t*5+i*1.7-u*5)*u,.06*sen(t*4.3+i*2.1-u*6)*u) for u in (0,.12,.3,.5,.7,.86,1.)])
    return dict(eixo=ex,bracos=B,t=t,**({'larg':larg} if larg is not None else {}),**k)
lente=90;PASSO=2;COR='inky';NOITE=False;EXTRA=None;FURO=None
if CENA=='ptanque': # no aquário: respira, olha, e dá tchau com um braço
    DUR=4.;lente=88;ol=[(0,.10),(.8,.10),(.92,-.30,'f'),(1.7,-.30),(1.84,.05,'f'),(4,.05)];ac=[(0,0),(1.7,0),(2.1,1,'s'),(3.6,1),(4,.6,'s')]
    def cena(t):
        o=E3(0,0,.44+.02*sen(t*2.6));k=curva(ac,t);B=[O.braco(i,o,1.7,0,t,onda=.13) for i in range(8)];tch=np.array([o,o+[-.10,.30,-.02],o+[-.16,.70,.10],o+[-.15,.96,.48],o+[-.12,1.04+.16*sen(t*13),.86],o+[-.10,1.06+.36*sen(t*13-.5),1.12],o+[-.10,1.10+.52*sen(t*13-.9),1.26]]);B[2]=B[2]*(1-k)+tch*k
        return dict(em_pe(t,o,(0,.10*k)),bracos=B,olhar=(curva(ol,t),.0),palp=.10+.9*pis(t,(.86,2.3,3.5))+.10*k),((-6.6,-2.6,1.75),(0,.02,.86))
elif CENA=='pmach': # recém-chegado: caído, olhos pesados, com curativo
    DUR=3.;lente=100;EXTRA='curativo'
    def cena(t):
        o=E3(0,0,.30+.012*sen(t*2));B=[O.braco(i,o,1.25,0,t,onda=.05,vel=1.2,enrola=.5) for i in range(8)];q=em_pe(t,o,(-.10,.26+.03*sen(t*1.3)),1.05);return dict(q,bracos=B,olhar=(-.10+.25*sen(t*1.1),-.20),palp=.42+.05*sen(t*2)+.5*pis(t,(1.2,2.5)),bravo=-.20),((-6.6,-2.4,1.4),(0,.05,.64))
elif CENA=='pvidro': # curioso: cola no vidro e olha de perto
    DUR=3.;lente=92;ol=[(0,0),(.7,0),(.82,.34,'f'),(1.5,.34),(1.62,-.34,'f'),(2.3,-.34),(2.45,0,'f'),(3,0)]
    def cena(t):
        k=sv(0,.45,t);o=E3(.55-.55*k,0,.50);B=[]
        for i,(y,z) in enumerate(((.95,-.42),(-.95,-.42),(1.35,.30),(-1.35,.30),(1.15,1.0),(-1.15,1.0),(.42,-.75),(-.42,-.75))):
            w=E3(-.45,y,z);e=.05*sen(t*1.9+i*1.3);B.append(np.array([o,o+w*[.35,.22,.18],o+w*[.9,.45,.40],o+w*[1,.68,.66]+[0,0,e],o+w*[1,.86,.88]+[0,e,0],o+w+[0,e*1.5,.02],o+w*[1,1.03,.98]+[0,.10*np.sign(y),.14]]))
        q=em_pe(t,o,(0,.03*sen(t*2)),1.15);return dict(q,bracos=B,dorso=np.tile(E3(1,0,0),(8,1)),olhar=(curva(ol,t),.02),olho=1.0+.22*k,palp=.95*pis(t,(.78,2.38)),mira=(-1,0,0)),((-7.2,-.25,1.0),(0,0,.86))
elif CENA=='pespia': # sobe devagar e espia pela fresta
    DUR=3.5;lente=100;NOITE=True;z=[(0,-1.15),(.25,-1.15),(1.1,-.02,'s'),(3.5,.0)];ol=[(0,0),(1.2,0),(1.32,.42,'f'),(1.95,.42),(2.08,-.42,'f'),(2.75,-.42),(2.9,0,'f'),(3.5,0)]
    def cena(t):
        o=E3(0,0,.45+curva(z,t));B=[agua(i,o,(*O.CRAVA[i],-.5),t,1.2) for i in range(8)];k=sv(.5,1.2,t)
        for i,y in((2,.62),(3,-.62)):h=E3(-.20,y,.78+curva(z,t)*.0);B[i]=np.array([o,o+[-.05,y*.5,.05],(o+h)/2+[-.05,y*.35,.0],h+[.02,0,-.16],h+[-.06,0,.02],h+[-.16,0,-.02],h+[-.20,.02,-.16]])*k+B[i]*(1-k)
        return dict(em_pe(t,o,(0,0),1.2),bracos=B,olhar=(curva(ol,t),.04),palp=.26+.7*pis(t,(1.25,2.02,3.0)),bravo=.22,mira=(-.6,0,0)),((-7.4,-.3,1.25),(0,0,.80))
elif CENA=='pescala': # sai do tanque por cima da borda, de lado
    DUR=3.;PASSO=1;lente=92;NOITE=True;CAM_=[E3(1.0,0,-1.2),E3(1.0,0,.6),E3(.9,0,1.6),E3(.55,0,2.18),E3(0,0,2.35),E3(-.42,0,2.12),E3(-.50,0,1.4),E3(-.52,0,.5),E3(-.95,0,.12),E3(-2.2,0,.10),E3(-5,0,.10)]
    def cena(t):
        s=1.6+3.3*sv(0,3.0,t)+.10*sen(t*6);lg=lambda u:.92+.10*sen(u*7+t*6);return trilha(CAM_,s,1.55,t,lg,abre=.55,alcb=1.35,frente=(-.35,-1,.25),olhar=(-.2,.05),palp=.18+.8*pis(t,(1.4,)),bravo=.18,dorso=(-.6,-.5,.8)),((-2.0,-9.4,2.0),(.05,0,1.30))
elif CENA=='panda': # rasteja pelo chão, laço de 1,2 s
    DUR=1.2;PASSO=1;lente=84;NOITE=True
    def cena(t):
        f=t/DUR*tau;o=E3(.06*sen(f),0,.34+.04*sen(f+1));B=[]
        for i in range(8):
            g=f+i*2.39996;d=O.CRAVA[i].copy();d[0]=d[0]*.9-.25;q=O.braco(i,o,1.45+.38*cos(g),0,0,onda=.0,enrola=.35,abre=.9);d=V.norm(E3(*d,0));l=E3(-d[1],d[0],0);u=np.array([0,.16,.34,.56,.76,.92,1.]);q+=l*(.10*np.sin(g-u*5)*u)[:,None]*1.4;q[:,2]+=.24*max(0,sen(g))*np.sin(u*pi)+.05*np.sin(g-u*4)*u*(u>.4);q[:,0]-=.10*cos(g)*u;q[:,2]=np.maximum(q[:,2],.05);B.append(q)
        q=dict(eixo=[o,o+[-.02,0,.20],o+[.10,0,.46],o+[.42+.02*sen(f),0,.66+.03*sen(f-.6)],o+[.86+.05*sen(f-.4),0,.62+.05*sen(f-1)]],t=0,respira=0);return dict(q,bracos=B,frente=(-1,-.42,.35),olhar=(.08,.02),palp=.20,bravo=.20,larg=1+.03*sen(f)),((-4.6,-7.4,2.2),(.05,0,.52))
elif CENA=='pralo': # escorre para dentro do ralo
    DUR=3.6;PASSO=1;lente=96;NOITE=True;FURO=.30;zc=[(0,.34),(.5,.34),(1.5,-.35,'s'),(1.9,-.42),(3.0,-1.95,'s'),(3.6,-2.2)];ol=[(0,0),(1.45,0),(1.55,.35,'f'),(1.8,.35),(1.9,-.3,'f'),(3,-.3)]
    def cena(t):
        z0=curva(zc,t);o=E3(0,0,z0);A=1.32+.25*sv(.6,2.6,t);B=[];e=[o+[0,0,A*u] for u in(0,.2,.45,.75,1)];e[-1]=e[-1]+[.18*(1-sv(1.5,2.6,t)),.06*sen(t*5),0]
        def lg(u):h=z0+A*u;k=sv(.20,-.10,h);return (1.04+.10*sen(t*7+u*6)*(1-k))*(1-k)+k*min(1.,.255/float(np.interp(u,O.U,O.PERFIL)+1e-3))
        for i in range(8):
            a=.10*E3(*O.CRAVA[i],0);w=.03*sen(t*4+i);B.append(np.array([o,o+a*.8+[0,0,-.15],o+a+[w,0,-.4],o+a*.8+[0,w,-.7],o+a*.6+[w,0,-1.],o+[0,0,-1.2],o+[w,0,-1.4]]))
        for i,sg,t1 in((2,1,1.7),(3,-1,2.2),(0,.6,1.2),(1,-.7,1.0)): # estes ainda seguram o chão e vão sendo recolhidos
            k=1-sv(t1-.6,t1+.7,t);L=(1.25*k+.02);d=V.norm(E3(-.35 if i>1 else -1.,sg,0));top=o if z0>.05 else E3(0,0,.05);m=d*.30*k;q=np.array([o,top*.5+o*.5+m*.4+[0,0,.02],m+[0,0,.10],d*L*.5+[0,0,.075],d*L*.75+[0,.08*sen(t*5),.06],d*L*.92+[0,0,.06],d*L+[0,.10*sg,.08]]);B[i]=q*min(1,k*3)+B[i]*(1-min(1,k*3))
        return dict(eixo=e,bracos=B,t=t,larg=lg,olhar=(curva(ol,t),.02),palp=.12+.88*pis(t,(1.5,2.05)),olho=1-.12*sv(1.2,2.4,t),mira=(-.5,0,.25)),((-6.6,-1.6,3.6),(0,0,.42))
elif CENA=='pcorte': # corte do chão: do piso para o ralo e pelo cano afora
    DUR=5.;PASSO=1;lente=84;NOITE=True;CAM_=[E3(3.6,0,.30),E3(2.4,0,.30),E3(1.55,0,.32),E3(1.18,0,.10),E3(1.10,0,-.40),E3(1.05,0,-.85),E3(.75,0,-1.16),E3(.2,0,-1.20),E3(-1,0,-1.20),E3(-3,0,-1.20),E3(-8,0,-1.20)]
    P_=V.spline(CAM_,600);C_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))]
    def cena(t):
        s=1.5+6.4*sv(-.6,5.4,t)-.0+.08*sen(t*7);A=1.45+.75*sv(1.2,2.6,t)
        def lg(u):x=float(np.interp(s-A*u,C_,P_[:,0]));z=float(np.interp(s-A*u,C_,P_[:,2]));k=sv(.12,-.25,z);r=.235+.022*sen(t*9-u*11);return (1-k)*.95+k*min(1.,r/float(np.interp(u,O.U,O.PERFIL)+1e-3))
        return trilha(CAM_,s,A,t,lg,abre=.10,alcb=1.2,frente=(-.12,-1,.30),olhar=(-.1,.05),olho=.95,palp=.10+.9*pis(t,(2.2,3.6)),dorso=(0,-.6,.8),fino=.85),((.0,-10.5,.0),(.0,0,-.42))
elif CENA=='pcano': # dentro do cano, laço de 1,5 s: estica e encolhe
    DUR=1.5;PASSO=1;lente=84;NOITE=True
    def cena(t):
        f=t/DUR*tau;A=2.15+.22*sen(f);x0=-.72-.12*sen(f);e=[E3(x0+A*u,0,.03*sen(f-u*5)) for u in np.linspace(0,1,9)];lg=lambda u:min(1.,(.30+.045*sen(f*1-u*8))/float(np.interp(u,O.U,O.PERFIL)+1e-3));B=[]
        for i in range(8):a=i*2.4;g=f+i*1.1;L=1.35+.22*sen(g);B.append([E3(x0-L*u,.17*cos(a)*min(1,u*4)+.05*sen(g-u*6)*u,.19*sen(a)*min(1,u*4)+.06*cos(g-u*6)*u) for u in(0,.12,.3,.5,.7,.86,1.)])
        return dict(eixo=e,bracos=B,t=0,respira=0,larg=lg,frente=(0,-1,.15),olhar=(0,.10),olho=1.06,palp=.14,dorso=(0,-.7,.7),fino=.9),((-.15,-8.2,.25),(-.05,0,0))
elif CENA=='pnada': # livre no mar, manto na frente, laço de 1,5 s
    DUR=1.5;PASSO=1;lente=80
    def cena(t):
        f=t/DUR*tau;p=.5+.5*sen(f);o=E3(.35+.10*sen(f+.5),0,0);e=[o,o+[-.18,0,.03],o+[-.46,0,.08],o+[-.86,0,.16+.03*sen(f)],o+[-1.34-.06*p,0,.20+.04*sen(f)]];B=[]
        for i in range(8):
            a=i/8*tau+.4;sp=.20+.30*(1-p);d=V.norm(E3(1,sp*cos(a),sp*sen(a)));l=E3(0,cos(a),sen(a));u=np.array([0,.14,.32,.52,.72,.88,1.]);L=1.75;B.append(o+d*(u*L)[:,None]+l*(.10*np.sin(f-u*5+i*.5)*u)[:,None])
        return dict(eixo=e,bracos=B,t=0,respira=0,larg=lambda u:1-.13*p*sv(.4,.7,u)+.04*(1-p),frente=(.10,-.95,.35),olhar=(-.05,.05),palp=.12,dorso=(0,-.5,.8)),((-.3,-8.2,.9),(.22,0,.02))
elif CENA=='pluz': # os neurônios acendem nos braços, vista de cima e de frente
    DUR=5.;PASSO=2;lente=84;NOITE=True
    def cena(t):
        o=E3(.25,0,.42);B=[O.braco(i,o,1.95,0,t,onda=.16,vel=1.8,abre=1.15) for i in range(8)];lig=sv(.2,.8,t)
        def luz(i,v):g=(v*2.2-t*1.5+i*.31)%1.;return lig*(.42+1.0*math.exp(-((g-.5)/.13)**2))*(1-.30*v)*sv(v-.15,v+.05,(t-.2)*1.6)
        return dict(em_pe(t,o,(.35,0),1.10),bracos=B,luz=luz,olhar=(.35*sen(t*1.3),.0),palp=.12+.85*pis(t,(1.6,3.7))),((-5.4,-1.7,5.6),(.0,0,.30))
elif CENA=='pbraco': # um braço explorando por conta própria enquanto o dono olha
    DUR=4.;PASSO=2;lente=94;yy=[(0,-.2),(.7,.35,'s'),(1.3,-.35,'s'),(2.0,.25,'s'),(2.8,-.1,'s'),(4,.1,'s')];zz=[(0,.2),(.6,.75,'s'),(1.2,.20,'s'),(1.9,.95,'s'),(2.7,.45,'s'),(3.4,.75,'s'),(4,.5,'s')]
    def cena(t):
        o=E3(.6,.55,.44);B=[O.braco(i,o,1.5,0,t,onda=.10) for i in range(8)];y,z=curva(yy,t),curva(zz,t);p=o+E3(-1.05,-1.15+y,z);c=.24;h=t*5.;B[3]=np.array([o,o+[-.22,-.30,-.06],o+[-.50,-.66+.2*y,.05+.3*z],p+[.22,.24,-.20],p,p+[-.15,-.18+.10*cos(h),.12+.08*sen(h)],p+[-.10+.10*cos(h),-.30,.02+.16*sen(h)]])
        return dict(em_pe(t,o,(.05,.12),1.2),bracos=B,olhar=(np.clip(.32+y*.3,-.4,.5),np.clip(-.12+.25*z,-.3,.3)),palp=.10+.9*pis(t,(1.0,2.4))),((-6.6,-2.8,1.7),(-.1,-.10,.86))
elif CENA=='blota': # Blotchy: olha para os lados e fecha o zíper
    DUR=6.;PASSO=2;lente=92;COR='blotchy';ol=[(0,0),(.35,0),(.47,.42,'f'),(1.15,.42),(1.28,-.42,'f'),(2.1,-.42),(2.24,0,'f'),(6,0)];zi=[(0,0),(2.3,0),(2.7,1,'s'),(4.2,1),(4.7,0,'s'),(6,0)];rl=[(0,0),(.4,0),(.55,.10,'f'),(1.15,.10),(1.3,-.10,'f'),(2.1,-.10),(2.3,0,'f'),(4.6,0),(4.8,-.12,'f'),(6,-.12)]
    def cena(t):
        o=E3(0,0,.44+.015*sen(t*2.6));k=curva(zi,t);B=[O.braco(i,o,1.65,0,t,onda=.11) for i in range(8)];u=sv(2.75,3.6,t);m=o+E3(-.44,.26-.52*u,.20);z=np.array([o,o+[-.12,.34,-.10],o+[-.35,.62,-.12],o+[-.60,.60-.2*u,.02],m+[-.08,.10,-.03],m,m+[.02,-.05,.05]]);B[2]=B[2]*(1-k)+z*k
        sh=sv(4.7,5.0,t)
        for i,sg in((2,1),(3,-1)):w=np.array([o,o+[-.08,sg*.30,-.02],o+[-.12,sg*.62,.06],o+[-.14,sg*.86,.34],o+[-.18,sg*1.0,.62],o+[-.22,sg*1.18,.72],o+[-.24,sg*1.36,.66]]);B[i]=B[i]*(1-sh)+w*sh
        return dict(em_pe(t,o,(0,curva(rl,t)*2),1.25-.05*sh),bracos=B,olhar=(curva(ol,t),.0),olho=1.05,palp=.08+.20*sv(2.2,2.5,t)+.75*pis(t,(.42,1.22,2.2,3.9,5.3))),((-6.8,-1.8,1.6),(0,.0,.86))
else:sys.exit('cena?')
nucleo.SOL=V.SOL;A=O.criar(COR,NOITE)
if EXTRA=='curativo':
    M=anime('curativo',sombra='#6a4a9a',forca=.45,rim=.2,brilho_=.15);TC=tinta('tcur','#5a3a30');FX=[]
    for k in(0,1):
        g=np.linspace(-1,1,16);X,Y=np.meshgrid(g,np.linspace(-1,1,8),indexing='ij');r=np.sqrt(np.clip(1-np.clip(np.abs(X)-.72,0,1)**2/.28**2,.02,1));v=np.stack([-.036*X**2-.004*Y**2,Y*.056*r,X*.17],-1);o=objeto(f'cur{k}',np.concatenate([v.reshape(-1,3),v.reshape(-1,3)+[.02,0,0]]),grade(16,8,False)+[tuple(i+128 for i in f[::-1]) for f in grade(16,8,False)]+[],None,M);C=np.where((np.abs(X)<.30)[...,None],hexa('#fff3dc'),hexa('#f0c49a'));C=np.where((((X*14)%2<.7)&((Y*3+.5)%1<.45)&(np.abs(X)<.26))[...,None],hexa('#d9a878'),C);O.mist;FX.append((o,v))
        a=o.data.color_attributes.new('Cor','FLOAT_COLOR','POINT') if 'Cor' not in o.data.color_attributes else o.data.color_attributes['Cor'];c=np.concatenate([lin(C.reshape(-1,3)),lin(C.reshape(-1,3))]);a.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype(np.float32).ravel());contorno(o,TC,.010)
if FURO: # o piso esconde o que já desceu; o furo do ralo deixa ver
    a=np.linspace(0,tau,64,endpoint=False);v=np.concatenate([np.stack([r_*np.cos(a),r_*np.sin(a),0*a],1) for r_ in(FURO,30.)]);m=bpy.data.materials.new('furo');m.use_nodes=True;n=m.node_tree;n.nodes.clear();n.links.new(n.nodes.new('ShaderNodeHoldout').outputs[0],n.nodes.new('ShaderNodeOutputMaterial').inputs[0]);objeto('piso',v,grade(2,64),None,m);v2=np.concatenate([np.stack([FURO*np.cos(a),FURO*np.sin(a),0*a+z_],1) for z_ in(0.,-6.)])
cam=camera(lente,8);cam.data.dof.use_dof=False;N=int(round(DUR*FPS));d=f'/dev/shm/pil/a/{CENA}/';os.makedirs(d,exist_ok=True);L=set(SO or list(range(1,N+1,PASSO))[FASE::DE]);t0=time.time();json.dump(dict(quadros=N,passo=PASSO),open(d[:-1]+'.json','w'))
for q in range(1,N+1):
    t=(q-1)/FPS;a,c=cena(t);ar=f'{d}{q:05d}.png'
    if q not in L or (os.path.exists(ar) and not SO):continue
    Q,T,S,B=O.posar(A,a)
    if EXTRA=='curativo':
        j=int(np.searchsorted(O.U,.66));an=.62;sd=S[j]*(-1 if S[j][1]>0 else 1);n_=V.norm(-B[j]*cos(an)+sd*sen(an));ce=Q[j]+n_*(O.PERFIL[j]*1.035+.004)
        for k,(o,v) in enumerate(FX):Rk=np.stack([n_,np.cross(T[j],n_),T[j]],1)@V.R3('X',(.80 if k else -.80));V.por(o,Rk,ce+n_*(.004+.016*k),.95)
    mirar(cam,*c);bpy.context.view_layer.update();foto(ar)
print(CENA,FASE,'fim',len(L),round(time.time()-t0,1),flush=True)
