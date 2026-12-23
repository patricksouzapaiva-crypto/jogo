"""Suindara e camundongo atuando com fundo transparente. ator_coruja.py CENA FASE DE_QUANTOS [largura] [amostras] [--so q1,q2] -> /dev/shm/pil/a/CENA/00001.png"""
import sys,os,math,time,json;AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(AQ,'..','estudio'))
from nucleo import *;import nucleo,ave as V,rato as T
from esqueleto import curva,Mola
CENA,FASE,DE=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);LARG=int(sys.argv[4]) if len(sys.argv)>4 and sys.argv[4].isdigit() else 1920;AM=int(sys.argv[5]) if len(sys.argv)>5 and sys.argv[5].isdigit() else 5;SO=[int(v) for v in sys.argv[sys.argv.index('--so')+1].split(',')] if '--so' in sys.argv else None
FPS=24;dt=1/FPS;s=limpar();preparar(larg=LARG,amostras=AM,fps=FPS,borrao=False,plano=True);s.render.resolution_y=LARG*9//16;s.render.film_transparent=True;s.cycles.max_bounces=0;s.render.threads_mode='FIXED';s.render.threads=1;s.cycles.transparent_max_bounces=160;s.cycles.min_transparent_bounces=160;s.cycles.adaptive_threshold=.08;s.render.image_settings.color_mode='RGBA'
E3=lambda *c:np.array(c,float);PE=np.stack([[-1,0,0],[0,1,0],[0,0,1]],1).astype(float)
def bate(t,per,amp,meio,fase=0.):
    """Batida de asa: desce rápido e aberta, sobe com o punho dobrado; o punho e as penas chegam atrasados."""
    f=(t/per+fase)*tau;q=lambda g:math.sin(g+.35*math.sin(g));return (meio+amp*q(f),-.10+.22*amp*q(f-.55),-.12+.42*amp*q(f-1.0),-.10*math.cos(f),.9*q(f-1.3))
def voando(t,pos,per=.62,amp=.62,meio=.18,corpo=(0,.10,0),cab=(0,.02,0),plana=0.,**k):
    a=bate(t,per,amp*(1-plana),meio+.10*plana);f=(t/per)*tau;d=.045*(1-plana)*math.cos(f);R=V.rot(*corpo);o=E3(*pos)+[0,0,-d];w=dict(V.ABERTA);do=max(0,math.cos(f+.3))*(1-plana);w.update(a1=-22+6*do,a2=24+10*do,a3=-8-26*do);pes={l:(o+R@E3(.62,sg*.12,-.24),R@np.stack([[1,0,-.15],[0,1,0],[.15,0,1]],1),.35,1.) for l,sg in(('e',1),('d',-1))};return {**dict(pos=o,corpo=corpo,cab=cab,w=w,asas=a,cauda=.55+.25*plana,pes=pes,joelho=(.04,0,.02)),**k}
def poste(cor=True):
    u=np.linspace(0,1,60);r=.235+.02*np.sin(u*19)+.012*np.sin(u*47);r[0]=.02;r[1]=.20;r[2]=.225;z=np.concatenate([[.0,.0,-.012],-.012-np.linspace(.02,6,57)]);a=np.linspace(0,tau,60,endpoint=False);Vv=np.stack([r[:,None]*np.cos(a)*(1+.05*np.sin(3*a)),r[:,None]*np.sin(a)*(1+.05*np.sin(3*a)),np.repeat(z[:,None],60,1)],-1);n=ruido3(Vv*[9,9,1.2],1.3,4);C=degr(np.clip(n*1.2-.1,0,1),'#5d4a4a','#8a6f62','#b3957c');C=mist(C,'#3f3038',(np.abs(np.sin(a[None]*7+2*n))<.10)*.7);C[:3]=C[:3]*.4+hexa('#d2b594')*.6;o=objeto('poste',Vv,grade(60,60,True,True),C,anime('poste',sombra='#343f8a',forca=.72,rim=.45,quente=.03));contorno(o,tinta('tp','#2a1c2e'),.014);return o
def quepe():
    M=anime('quepe',sombra='#39459a',forca=.6,rim=.4,brilho_=.4);O=[]
    def t(nome,zs,rs,cor):a=np.linspace(0,tau,48,endpoint=False);v=np.stack([np.outer(rs,np.cos(a)),np.outer(rs,np.sin(a)),np.repeat(np.array(zs)[:,None],48,1)],-1);o=objeto(nome,v,grade(len(zs),48,True,True),V.cheio(cor,v),M);contorno(o,tinta('t'+nome,'#1b2236'),.010);O.append(o)
    t('faixa',[0,.02,.09,.11],[.27,.275,.275,.27],'#26365e');t('copa',[.10,.13,.20,.235,.24],[.275,.34,.37,.30,.01],'#3b5a9c');t('fita',[.045,.05,.065,.07],[.279,.283,.283,.279],'#f6b93b');u=np.linspace(0,1,14);a=np.linspace(-1.15,1.15,30);v=np.stack([-(.26+.17*u[:,None]*np.cos(a)**.6)*np.cos(a),(.26+.10*u[:,None])*np.sin(a),.03-.10*u[:,None]**1.4*np.cos(a)*np.ones_like(a)],-1);F=grade(14,30,False);vv=np.concatenate([v.reshape(-1,3),v.reshape(-1,3)-[0,0,.014]]);o=objeto('aba',vv,F+[tuple(i+420 for i in f[::-1]) for f in F],np.tile(hexa('#1c2440'),(840,1)),M);contorno(o,tinta('taba','#10142a'),.010);O.append(o);v=np.stack([-.285-.02*np.cos(np.linspace(0,pi,10))[:,None]*0-np.zeros((10,20)),.05*np.sin(np.linspace(0,pi,10))[:,None]*np.sin(np.linspace(0,tau,20,endpoint=False)),.115+.05*np.cos(np.linspace(0,pi,10))[:,None]*np.ones(20)],-1);return O
lente=100;CHAO=False;PASSO=2;AVE=RATO=True;NOITE=True;EXTRA=None
VCAM=dict(tres=((-6.2,-4.6,1.9),(0,0,1.02)),cl=((-6.2,-3.2,1.75),(-.30,0,1.60)))
# ---------- cenas: cada uma devolve (pose da ave, pose do rato, câmera) no instante t ----------
if CENA=='pousada':
    DUR=5.;RATO=False;EXTRA='poste';C=((-6.4,-4.2,1.85),(0,.0,1.02));lente=112
    yaw=[(0,-.62),(.70,-.62),(.84,.50,'f'),(2.0,.50),(2.14,.40,'f'),(3.0,.42),(3.4,-2.45,'s'),(3.9,-2.45),(4.35,.50,'s'),(5,.50)];rol=[(0,0),(1.9,0),(2.1,.46,'f'),(2.9,.46),(3.05,0,'s'),(5,0)];pit=[(0,.03),(.70,.03),(.84,-.02,'f'),(5,-.02)];pis=(1.35,2.55,4.6,4.78);mc=Mola(4.2,.55,.3,[-.62,.03,0.])
    def cena(t):
        h=mc.passo([curva(yaw,t),curva(pit,t),curva(rol,t)],dt);r=.012*math.sin(t*2.4);p=max([0]+[1-abs(t-x)/.09 for x in pis]);k=.06*max(0,1-abs(t-2.12)/.2)
        return dict(pos=(0,0,1.02+r*.5),incha=1+r,corpo=(.06*math.sin(t*.9),1.12+.02*math.sin(t*1.3),0),cab=tuple(h),w=V.FECHADA,asas=(-1.42+k+.02*math.sin(t*2.4),0,0),cauda=.05+.05*math.sin(t*1.1),cauda_inc=-.22,palp=p,pes={'e':(E3(-.12,.13,.03),PE,1,.8),'d':(E3(-.12,-.13,.03),PE,1,.8)}),None,C
elif CENA=='grito':
    DUR=1.8;RATO=False;EXTRA='poste';lente=128;PASSO=1;ab=[(0,0),(.16,0),(.24,1.,'f'),(1.25,.95),(1.4,.0,'s'),(1.8,0)];inc=[(0,1.12),(.14,1.22,'s'),(.26,.86,'f'),(1.3,.90),(1.6,1.10,'s'),(1.8,1.12)];asa_=[(0,0),(.14,0),(.34,1,'f'),(1.3,1),(1.62,.0,'s'),(1.8,0)]
    def cena(t):
        g=float(curva(ab,t));a=float(curva(asa_,t));tr=.018*g*math.sin(t*95);w={k:V.FECHADA[k]*(1-a)+dict(a1=8,a2=34,a3=4,leque=1.,vira=0.)[k]*a for k in V.ABERTA};i=float(curva(inc,t));return dict(pos=(-.10*a,0,1.02),corpo=(.05,i,0),cab=(.36+tr,-.10*g+.10*(1-a),.05*math.sin(t*60)*g*.4),cab_d=(-.10*a,0,-.04*a),bico=g*(.9+.1*math.sin(t*70)),bravo=-.42*g,palp=.16*g,w=w,asas=(-1.42*(1-a)+a*(.50+.05*math.sin(t*50)*g),-.10*a,-.10*a),cauda=.05+.6*a,cauda_inc=-.22,pes={'e':(E3(-.12,.13,.03),PE,1,.8),'d':(E3(-.12,-.13,.03),PE,1,.8)}),None,((-6.0,-3.9,1.55),(-.20,-.05,1.36))
elif CENA=='voo':
    DUR=5.;RATO=False;lente=104;pl=[(0,0),(1.9,0),(2.3,1,'s'),(4.0,1),(4.4,0,'s'),(5,0)]
    def cena(t):k=float(curva(pl,t));return voando(t,(.05*math.sin(t*1.1),0,1.25+.06*math.sin(t*1.7)),plana=k,corpo=(.03*math.sin(t*.8),.10-.04*k,.06*math.sin(t*1.2)),cab=(.30+.08*math.sin(t*.7),.0,.05*math.sin(t*.9))),None,((-6.8,-6.0,2.6),(.10,.05,1.32))
elif CENA=='passa':
    DUR=2.5;RATO=False;lente=84
    def cena(t):return voando(t,(0,0,1.25),per=.66,amp=.72,meio=.22),None,((-3.0,-9.2,-.4),(0,0,1.28))
elif CENA=='chega':
    DUR=2.4;RATO=False;lente=80;PASSO=1
    def cena(t):
        u=t/DUR;x=6.5-11.2*u**1.35;k=float(suave(1.5,2.1,np.array(t)));p=voando(t,(x,0,1.35-.25*math.sin(u*pi)),per=.8,amp=.30,meio=.22,plana=.4,corpo=(0,.08+.62*k,0),cab=(0,.02-.10*k,0));R=V.rot(*p['corpo'])
        if k>0:o=p['pos'];p['pes']={l:(q[0]*(1-k)+k*(o+E3(-.60,.17*sg,-.62)),np.stack([V.norm((1-k)*R@E3(1,0,-.15)+k*E3(-.8,0,.6)),[0,1,0],V.norm((1-k)*R@E3(.15,0,1)+k*E3(.6,0,.8))],1),.35+.9*k,1-.95*k) for (l,q),sg in zip(p['pes'].items(),(1,-1))};p['joelho']=(-.02,0,.05)
        return p,None,((-9.,-.55,1.25),(0,0,1.24))
elif CENA in('puxa','bote','sobrou'):
    CHAO=True;LX=lambda t:-.55*t # o rato anda para a esquerda (−x)
    if CENA=='puxa':
        DUR=4.;AVE=False;lente=86
        def cena(t):
            x=.75-.36*t;f=t*13;pp=E3(x+.66+.02*math.sin(f*.5),.02,.115+.012*abs(math.sin(f*.5)));c=E3(x,0,0);return None,dict(pos=c,passo=f,cab=(.10*math.sin(t*2.2)-.12,-.05+.05*math.sin(f),0),orelha=.4*math.sin(f*.5),t=t*1.4,papel=pp,papel_r=(0,-t*3.4,.3*math.sin(t*3)),fio=[c+[.16,0,.115],c+[.30,0,.075],c+[.44,0,.085],pp+[-.10,0,0]],palp=max([0]+[1-abs(t-q)/.08 for q in(1.1,2.9)])),((-2.6,-4.2,1.05),(.12,0,.24))
    elif CENA=='bote':
        DUR=4.;HIT=1.70;PASSO=1;lente=66
        # caminho da coruja: entra alta pela direita, mergulha, agarra o papel e sobe para a esquerda
        cx=[(0,5.2),(.9,2.9,'l'),(HIT,.62,'s'),(HIT+.10,.44,'l'),(2.5,-2.4,'s'),(4.,-8.5,'l')];cz=[(0,3.5),(.7,2.9,'l'),(HIT,.80,'s'),(HIT+.10,.82,'l'),(2.5,2.5,'s'),(4.,5.2,'l')];gr=[(0,0),(.95,0),(1.45,1,'s'),(HIT+.08,1),(2.1,0,'s'),(4,0)]
        def cam_(t):h=max(0,t-HIT);tr=.05*math.exp(-h*7)*math.sin(h*80) if h>0 else 0;return ((-1.4,-8.6,1.75+tr),(-.1,0,1.0+tr))
        def papel0(t):return E3(.62-.18*0-.16*min(t,HIT)+.27,0,.115)
        def cena(t):
            x,z,k=float(curva(cx,t)),float(curva(cz,t)),float(curva(gr,t));dx,dz=float(curva(cx,t+.04))-x,float(curva(cz,t+.04))-z;inc=math.atan2(-dz,-dx) if abs(dx)>1e-4 else 0;inc=max(-.5,min(.7,inc))*(1-k)*.8;h=t-HIT;p=voando(t,(x,0,z),per=.50 if h>.05 else .7,amp=.75 if h>.05 else .30,meio=.25,plana=0 if h>.05 else .45,corpo=(0,.10+inc+.80*k,0),cab=(0,.28*k+inc*.5,0));o=p['pos'];R=V.rot(*p['corpo'])
            if k>.01:
                a=dict(a1=4,a2=34,a3=8,leque=1.,vira=0.);p['w']={q:p['w'][q]*(1-k)+a[q]*k for q in a};f_=p['asas'];p['asas']=(f_[0]*(1-k)+.85*k,f_[1]*(1-k)-.18*k,f_[2]*(1-k)-.15*k,-.28*k,f_[4]*(1-k));p['cauda']=.55+.5*k;p['joelho']=(-.02*k,0,.04)
            alvo=papel0(t)+[0,0,.10];pg=h>=0;sf=float(suave(HIT-.10,HIT,np.array(t))) if h<.0 else 1.;ps={}
            for l,sg in(('e',1),('d',-1)):
                q=o+R@E3(.42,sg*.12,-.36) if pg else p['pes'][l][0];fr=o+E3(-.42,.14*sg,-.62);b=q*(1-k)+fr*k
                if not pg:b=b*(1-sf)+(alvo+[0,.07*sg,0])*sf
                Fv=np.stack([V.norm((1-k)*R@E3(1 if not pg else -.3,0,-.15 if not pg else -.1)+k*E3(-.9,0,.25)),[0,1,0],V.norm((1-k)*R@E3(.15 if not pg else 0,0,1)+k*E3(.25,0,.9))],1);ps[l]=(b,Fv,.4+.9*k*(0 if pg else 1),1-.95*k if not pg else .75)
            p['pes']=ps;pp=papel0(t) if not pg else (ps['e'][0]+ps['d'][0])/2+E3(0,0,-.085);rx=-.05-.16*min(t,HIT)-.0;c=E3(rx,0,0);par=h>0;f=None if par else t*12
            puxao=.10*math.exp(-max(0,h)*6)*math.sin(max(0,h)*22) if par else 0;fio=[c+[.16,0,.115],c+[.32,0,.07],c+[.52,0,.075],pp+[-.10,0,0]] if not pg else [c+[.16,0,.115],c+[.26,.02,.10-.09*min(1,h*4)],c+[.36,.05,.010+.03*math.exp(-h*5)],c+[.47,.02,.010+.10*math.exp(-h*4)]]
            sust=float(suave(.03,.12,np.array(h)));cy=[(0,0),(HIT+.12,0),(HIT+.28,-1.5,'f'),(2.6,-1.5),(2.75,-.35,'f'),(4,-.35)];r=dict(pos=c+[0,0,.10*max(0,math.sin(min(1,max(0,h)/.24)*pi)) if par else 0],passo=f,ergue=float(suave(.25,.5,np.array(h)))*.9,cab=(float(curva(cy,t)),-.45*sust,0),orelha=1.*sust,olho=1+.35*sust,t=t,papel=pp,papel_r=(0,-min(t,HIT)*2.2+(max(0,h)*1.5),.3),fio=fio,maos={l:(-.05,.02*sg,-.02) for l,sg in(('e',1),('d',-1))},riso=.3-1.2*sust)
            return p,r,cam_(t)
    else:
        DUR=3.;AVE=False;lente=132;cy=[(0,-1.2),(.45,-1.2),(.58,-.25,'f'),(1.9,-.25),(2.05,-.55,'f'),(3,-.55)];cp=[(0,-.5),(.45,-.5),(.58,.05,'f'),(3,.0)];mm=[(0,0),(.75,0),(.95,1,'f'),(1.75,1),(1.95,0,'s'),(3,0)]
        def cena(t):
            m=float(curva(mm,t));c=E3(0,0,0);r=math.sin(t*5)*.004;return None,dict(pos=c,ergue=.95,cab=(float(curva(cy,t)),float(curva(cp,t))-.05*m,.22*m),orelha=.3-.6*m,olho=1.12-.1*m,palp=max([.0]+[1-abs(t-q)/.08 for q in(.52,1.5,2.4,2.55)]),t=t*.6,riso=.2+1.2*float(suave(1.9,2.2,np.array(t))),maos={l:(-.05-.02*m,sg*(.015+.10*m),-.02+.05*m+r) for l,sg in(('e',1),('d',-1))},papel=E3(9,9,9),fio=[c+[.16,0,.10],c+[.26,.0,.02],c+[.36,-.04,.010],c+[.47,-.02,.010]]),((-3.,-3.2,.75),(-.02,0,.30))
elif CENA=='tunel':
    DUR=1.5;RATO=False;NOITE=False;EXTRA='haste';lente=96
    def cena(t):v=.010*math.sin(t*47);w=dict(V.ABERTA);R=V.rot(0,.02,0);o=E3(0,0,1.25+v);return dict(pos=o,corpo=(0,.02+v*.5,0),cab=(.22,0,.10),w=w,asas=(.16+v,-.05,-.06+2.*v,0,.4*math.sin(t*47)),cauda=.7,palp=0.,olhar=(.05,.02),pes={l:(o+R@E3(.55,sg*.12,-.26),R@np.stack([[1,0,-.15],[0,1,0],[.15,0,1]],1),.35,1.) for l,sg in(('e',1),('d',-1))}),None,((-6.8,-6.6,1.9),(-.02,0,1.18))
elif CENA=='asa': # a asa vista de cima, para as lentes
    DUR=.05;RATO=False;NOITE=False;lente=172
    def cena(t):return voando(0,(0,0,1.25),plana=1.,corpo=(0,.02,0),cab=(0,0,0),asas=(.06,-.03,-.04,0,0),cauda=.6),None,((4.2,1.0,9.2),(.14,.98,1.25))
elif CENA=='condutora':
    DUR=3.;RATO=False;NOITE=False;EXTRA='quepe';lente=112;mc=Mola(4.,.5,.3,[.05,0.,0.]);ya=[(0,.05),(.9,.05),(1.05,.62,'f'),(3,.55)]
    def cena(t):h=mc.passo([curva(ya,t),-.05,.10*math.sin(t*2)],dt);v=.007*math.sin(t*40);return dict(pos=(0,0,1.02+v),corpo=(0,1.02+.03*math.sin(t*9),0),cab=tuple(h),w=V.FECHADA,asas=(-1.36+.03*math.sin(t*30),0,0),cauda=.15,cauda_inc=-.10+.05*math.sin(t*26),palp=max([.22]+[1-abs(t-q)/.09 for q in(.98,2.3)]),bravo=.10,pes={'e':(E3(-.12,.13,.03),PE,1,.5),'d':(E3(-.12,-.13,.03),PE,1,.5)}),None,((-6.4,-4.2,1.75),(0,0,1.14))
else:sys.exit('cena?')
if not NOITE:nucleo.SOL=V.SOL
A=V.criar('suindara',NOITE) if AVE else None;B=T.criar(NOITE) if RATO else None;X=[]
if EXTRA=='poste':poste()
if EXTRA=='quepe':X=quepe()
if EXTRA=='haste':
    M=anime('metal',sombra='#4a5a8a',forca=.55,rim=.3,brilho_=.5)
    for i,(p,q,r) in enumerate((((.05,0,.94),(.05,0,-3),.035),((.05,0,.96),(.05,0,.90),.10))):o=V.mole(f'h{i}',V.tubo_malha([E3(*p)*(1-u)+E3(*q)*u for u in np.linspace(0,1,12)],np.full(12,r),24,ref=(1,0,0)),V.cheio('#c9d4de',np.zeros((12,24,3))),M);contorno(o,tinta(f'th{i}','#22303f'),.010)
if CHAO:
    som=bpy.data.materials.new('som');som.use_nodes=True;nt=som.node_tree;nt.nodes.clear();e=no(nt,'ShaderNodeEmission');e.inputs[0].default_value=(*lin(hexa('#050a22')),1);x=no(nt,'ShaderNodeMixShader');nt.links.new(matematica(nt,'MULTIPLY',matematica(nt,'LESS_THAN',no(nt,'ShaderNodeLightPath').outputs['Transparent Depth'],.5),.55),x.inputs[0]);nt.links.new(no(nt,'ShaderNodeBsdfTransparent').outputs[0],x.inputs[1]);nt.links.new(e.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],no(nt,'ShaderNodeOutputMaterial').inputs[0])
    pe=(T.pecas(B) if B else [])+(V.pecas(A) if A else []);Smat=np.array([[1,0,-SOL.x/SOL.z,0],[0,1,-SOL.y/SOL.z,0],[0,0,.0015,.004],[0,0,0,1.]]);SO_=[];sol=bpy.data.objects.new('sol',None);bpy.context.scene.collection.objects.link(sol)
    for o in pe:
        q=o.copy();q.name='s_'+o.name;bpy.context.scene.collection.objects.link(q);[q.modifiers.remove(m) for m in list(q.modifiers)];q.parent=sol;q.matrix_parent_inverse=Matrix(Smat.tolist())
        for k in q.material_slots:k.link='OBJECT';k.material=som
        SO_.append((o,q))
cam=camera(lente,8);cam.data.dof.use_dof=False;N=int(DUR*FPS);d=f'/dev/shm/pil/a/{CENA}/';os.makedirs(d,exist_ok=True);L=set(SO or list(range(1,N+1,PASSO))[FASE::DE]);t0=time.time();json.dump(dict(quadros=N,passo=PASSO),open(d[:-1]+'.json','w'));CR_=[]
for q in range(1,N+1): # percorre todos (as molas dependem do passado) e só desenha os seus
    t=(q-1)/FPS;a,b,c=cena(t)
    if a:CR_.append((q,a['pos'],a['cab']))
    ar=f'{d}{q:05d}.png'
    if q not in L or (os.path.exists(ar) and not SO):continue
    if a:V.posar(A,a)
    if b:T.posar(B,b)
    if X:H=V.rot(*a['cab']);pc=E3(*a['pos'])+V.rot(*a['corpo'])@E3(-.60,0,.05)+H@E3(-.10,0,.06);[V.por(o,H@V.R3('Y',-.10),pc+H@E3(-.02,0,.36)) for o in X]
    if CHAO:
        for o,k in SO_:k.matrix_basis=o.matrix_world.copy()
    mirar(cam,*c);bpy.context.view_layer.update();foto(ar)
print(CENA,FASE,'fim',len(L),round(time.time()-t0,1),flush=True)
