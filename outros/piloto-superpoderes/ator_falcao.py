"""Frightful, a falcoa-peregrina, atuando com fundo transparente. ator_falcao.py CENA FASE DE_QUANTOS [largura] [amostras] [--so q1,q2] -> /dev/shm/pil/a/CENA/00001.png"""
import sys,os,math,time,json;AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(AQ,'..','estudio'))
from nucleo import *;import nucleo,ave as V
from esqueleto import curva,Mola
CENA,FASE,DE=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);LARG=int(sys.argv[4]) if len(sys.argv)>4 and sys.argv[4].isdigit() else 1920;AM=int(sys.argv[5]) if len(sys.argv)>5 and sys.argv[5].isdigit() else 5;SO=[int(v) for v in sys.argv[sys.argv.index('--so')+1].split(',')] if '--so' in sys.argv else None
FPS=24;dt=1/FPS;s=limpar();preparar(larg=LARG,amostras=AM,fps=FPS,borrao=False,plano=True);s.render.resolution_y=LARG*9//16;s.render.film_transparent=True;s.cycles.max_bounces=0;s.render.threads_mode='FIXED';s.render.threads=1;s.cycles.transparent_max_bounces=160;s.cycles.min_transparent_bounces=160;s.cycles.adaptive_threshold=.08;s.render.image_settings.color_mode='RGBA'
E3=lambda *c:np.array(c,float);PE=np.stack([[-1,0,0],[0,1,0],[0,0,1]],1).astype(float);sv=lambda a,b,t:float(suave(a,b,np.array(float(t))))
mw=lambda A,B,k:{q:A[q]*(1-k)+B[q]*k for q in A}
# asas no mergulho: losango (cotovelo aberto, mão para trás) e flecha (tudo colado no corpo)
LOS=dict(a1=-34,a2=52,a3=-74,leque=.42,vira=0.);FLE=dict(a1=-82,a2=70,a3=-84,leque=0.,vira=0.)
def recolhe(o,R):return {l:(o+R@E3(.66,sg*.10,-.20),R@np.stack([[1,0,-.15],[0,1,0],[.15,0,1]],1),.35,1.) for l,sg in(('e',1),('d',-1))}
def bate(t,per,amp,meio):
    f=t/per*tau;q=lambda g:math.sin(g+.35*math.sin(g));return (meio+amp*q(f),-.08+.16*amp*q(f-.5),-.10+.34*amp*q(f-.9),-.10*math.cos(f),.8*q(f-1.2))
def voando(t,pos,per=.5,amp=.55,meio=.12,corpo=(0,.04,0),cab=(0,.0,0),**k):
    f=t/per*tau;o=E3(*pos)+[0,0,-.04*math.cos(f)];R=V.rot(*corpo);do=max(0,math.cos(f+.3));w=dict(V.ABERTA);w.update(a1=-18+5*do,a2=20+10*do,a3=-22-22*do);return {**dict(pos=o,corpo=corpo,cab=cab,w=w,asas=bate(t,per,amp,meio),cauda=.25,pes=recolhe(o,R),joelho=(.04,0,.02)),**k}
def fechando(t,pos,k,corpo,cab,vib=1.,**e):
    """k: 0 asas abertas, 1 losango, 2 flecha."""
    o=E3(*pos);R=V.rot(*corpo);v=vib*.012;w=mw(V.ABERTA,LOS,min(1,k)) if k<1 else mw(LOS,FLE,k-1);fl=np.interp(k,[0,1,2],[.10,-.06,-1.0]);return {**dict(pos=o,corpo=corpo,cab=cab,w=w,asas=(fl+v*math.sin(t*tau*9),-.05+v*math.sin(t*tau*11+1),-.05+v*2*math.sin(t*tau*12+2),0.,vib*.35*math.sin(t*tau*10)),cauda=np.interp(k,[0,1,2],[.55,.12,.0]),pes=recolhe(o,R),joelho=(.04,0,.02)),**e}
def parada(t,cab,incha=0.,**e):
    r=.010*math.sin(t*2.4);return {**dict(pos=(0,0,1.02+r*.5),incha=1+r+incha,corpo=(.05*math.sin(t*.9),1.12+.02*math.sin(t*1.3),0),cab=tuple(cab),w=V.FECHADA,asas=(-1.42+.02*math.sin(t*2.4),0,0),cauda=.03,cauda_inc=-.22,pes={'e':(E3(-.12,.12,.03),PE,1,.8),'d':(E3(-.12,-.12,.03),PE,1,.8)}),**e}
pis=lambda t,L:max([0]+[1-abs(t-q)/.09 for q in L])
lente=100;PASSO=2;EXTRA=None;ISCA=None
if CENA=='fvoa': # laço de meia batida por .5 s, de lado, para correr com o trem
    DUR=.5;PASSO=1;lente=92
    def cena(t):return voando(t,(0,0,1.25)),((-5.6,-6.6,3.9),(.05,0,1.25))
elif CENA=='fplana': # planando no céu de fim de tarde
    DUR=4.;lente=96
    def cena(t):a=.10+.05*math.sin(t*1.6);return voando(0,(0,0,1.25+.05*math.sin(t*1.4)),corpo=(.03*math.sin(t*.8),.05,.10*math.sin(t*.9)),cab=(.20+.06*math.sin(t*.7),0,0),asas=(a,-.05,-.06+.02*math.sin(t*2.3),0,.15*math.sin(t*3)),w=V.ABERTA,cauda=.7),((-6.8,-5.6,.3),(.10,.05,1.30))
elif CENA=='fluva': # na luva do treinador
    DUR=5.;EXTRA='luva';lente=96;ya=[(0,.10),(.7,.10),(.82,.78,'f'),(1.7,.78),(1.82,.30,'f'),(3.2,.34),(3.34,-.35,'f'),(4.2,-.30),(4.34,.10,'f'),(5,.10)];ro=[(0,0),(1.9,0),(2.05,.38,'f'),(2.9,.38),(3.05,0,'s'),(5,0)];mc=Mola(4.2,.55,.3,[.10,0.,0.])
    def cena(t):h=mc.passo([curva(ya,t),.02+.02*math.sin(t*2),curva(ro,t)],dt);return parada(t,h,palp=pis(t,(.76,2.5,3.3,4.5))),((-6.0,-4.4,1.75),(.10,.0,.86))
elif CENA=='fpousa': # sem apoio: vai no sofá, no avião, na foto
    DUR=6.;lente=104;ya=[(0,.15),(.9,.15),(1.02,.92,'f'),(2.4,.92),(2.52,.10,'f'),(3.4,.10),(3.54,-.62,'f'),(4.6,-.60),(4.74,.15,'f'),(6,.15)];ro=[(0,0),(1.3,0),(1.45,.34,'f'),(2.2,.34),(2.4,0,'s'),(3.7,0),(3.85,-.30,'f'),(4.5,-.30),(4.7,0,'s'),(6,0)];mc=Mola(4.2,.55,.3,[.15,0.,0.])
    def cena(t):h=mc.passo([curva(ya,t),.03*math.sin(t*1.7),curva(ro,t)],dt);return parada(t,h,palp=pis(t,(.95,2.46,3.5,5.2))),((-6.8,-3.6,1.7),(0,0,1.02))
elif CENA=='fchega': # volta e pousa na luva
    DUR=2.;PASSO=1;EXTRA='luva';lente=84
    def cena(t):
        u=min(1,t/1.30);x=3.6*(1-u)**1.25;z=1.05+1.0*(1-u)**1.6+.10*math.sin(u*pi);k=sv(.60,1.15,t);f=sv(1.30,1.75,t);p=voando(t,(x,-.9*(1-u),z),per=.40,amp=.62*(1-.5*f),meio=.25+.35*k,corpo=(-.18*(1-u),.10+.95*k+.07*f,0),cab=(.25*k,.10*k,0));o=p['pos'];o[2]=o[2]*(1-f)+1.02*f;R=V.rot(*p['corpo'])
        A=dict(a1=4,a2=34,a3=8,leque=1.,vira=0.);p['w']=mw(mw(p['w'],A,k*.8),V.FECHADA,f);p['asas']=tuple(a*(1-f)+b*f for a,b in zip(p['asas'],(-1.42,0,0,0,0)));p['cauda']=.25+.7*k*(1-f);p['cauda_inc']=-.22*k
        s_=sv(.95,1.28,t);p['pes']={l:(q[0]*(1-k)+k*((o+E3(-.45,.13*sg,-.75))*(1-s_)+E3(-.12,.12*sg,.03)*s_),np.stack([V.norm((1-k)*R@E3(1,0,-.15)+k*E3(-1,0,.35*(1-s_))),[0,1,0],V.norm((1-k)*R@E3(.15,0,1)+k*E3(.35*(1-s_),0,1))],1),.35+.8*k,1-.95*k+.75*s_*k) for (l,q),sg in zip(p['pes'].items(),(1,-1))};p['joelho']=(.04*(1-k),0,.03);p['palp']=pis(t,(1.5,));return p,((-6.0,-4.4,1.75),(.15,0,1.25))
elif CENA=='fmerg': # mergulho de lado, laço de 1 s
    DUR=1.;PASSO=1;lente=104
    def cena(t):b=math.sin(t*tau);return fechando(t,(.02*b,0,1.25+.02*math.cos(t*tau)),1.75+.10*b,(0,-.98+.02*b,.05*b),(0,-.92+.02*b,0),bravo=-.30,palp=.12),((-3.6,-9.0,2.4),(.06,0,1.16))
elif CENA=='fpega': # isca caindo, ela chega por cima e agarra
    DUR=3.;PASSO=1;HIT=1.05;lente=70;ISCA=1
    def cena(t):
        h=t-HIT;u=min(1,t/HIT);k=sv(HIT-.32,HIT-.02,t);f=sv(.10,.8,h);x=.15+3.6*(1-u)**1.15-.5*sv(0,1.6,h);z=1.75+3.3*(1-u)**1.15+.35*sv(.05,.9,h)-.22*max(0,math.sin(min(1,max(0,h)/.35)*pi));g=1.8*(1-k)+.0*k;cp=(-.95*(1-k)+.80*k)*(1-f)+.16*f;p=fechando(t,(x,0,z),g,(0,cp,0),(0,(-.9*(1-k)-.15*k)*(1-f)+.03*f,0),vib=1-f*.6,bravo=-.30*(1-f));o=p['pos'];R=V.rot(*p['corpo'])
        A=dict(a1=4,a2=32,a3=6,leque=1.,vira=0.);p['w']=mw(mw(p['w'],A,k*(1-f)),V.ABERTA,f);a0=p['asas'];b=bate(max(0,h),.55,.45,.20);p['asas']=tuple((a0[i]*(1-k)+(.85,-.18,-.12,-.25,0)[i]*k)*(1-f)+b[i]*f for i in range(5));p['cauda']=.05+.9*k*(1-f)+.45*f
        is0=E3(.10-.0*t,0,.95)+[0,0,.0];ps={}
        for l,sg in(('e',1),('d',-1)):
            q=p['pes'][l];fr=o+E3(-.30,.12*sg,-.72);al=is0+E3(.02,.10*sg,.20);e=sv(HIT-.12,HIT,t);b_=q[0]*(1-k)+k*(fr*(1-e)+al*e)
            if h>=0:b_=o+R@E3(.18,.10*sg,-.62)*(1)+0
            if 0<=h<.12:w_=h/.12;b_=al*(1-w_)+b_*w_
            ps[l]=(b_,np.stack([V.norm((1-k)*R@E3(1,0,-.15)+k*E3(-.85,0,.2)),[0,1,0],V.norm((1-k)*R@E3(.15,0,1)+k*E3(.2,0,.95))],1),.4+.8*k*(1 if h<0 else .3),1-.95*k if h<0 else .85)
        p['pes']=ps;p['joelho']=(-.02*k,0,.03);m=(ps['e'][0]+ps['d'][0])/2+E3(-.02,0,-.20);gi=.25*math.sin(t*9)*(1 if h<0 else math.exp(-h*2));cena.isca=((is0 if h<0 else is0*(1-sv(0,.12,h))+m*sv(0,.12,h)),V.rot(0,0 if h<0 else 0,0)@V.R3('Y',.12*math.sin(t*7)+(.5*math.sin(h*9)*math.exp(-h*2.2) if h>0 else 0))@V.R3('Z',gi));return p,((-2.4,-9.4,1.9),(.0,0,1.55))
elif CENA=='fmuda': # vista de cima: asas abertas, losango, flecha
    DUR=5.;PASSO=1;lente=80;kk=[(0,0),(1.0,0),(1.40,1.,'s'),(3.0,1.02),(3.7,2.,'s'),(5,2.)]
    def cena(t):k=float(curva(kk,t));return fechando(t,(.35-.18*k,0,1.25),k,(.02*math.sin(t*3),.0,.05*math.sin(t*2)*(1-k/2)),(0,-.02,0),vib=.6+.5*k),((.25,-.02,11.5),(.25,0,1.2))
elif CENA=='fatras': # queda vista por trás e de cima: vai atrás do Ken
    DUR=1.;PASSO=1;lente=100
    def cena(t):b=math.sin(t*tau);return fechando(t,(.03*b,.02*math.cos(t*tau),1.25),1.25+.06*b,(.05*b,-.55,.07*b),(.04,-.42,0),bravo=-.18),((-4.6,-6.0,5.6),(.10,0,1.16))
elif CENA=='fmede': # de frente, asas abertas, para a régua de 1 metro
    DUR=2.;lente=100
    def cena(t):a=.10+.04*math.sin(t*pi);return voando(0,(0,0,1.25+.02*math.sin(t*pi)),corpo=(0,.16,0),cab=(.08*math.sin(t*pi),0,.10*math.sin(t*pi)),asas=(a,-.03,-.05,0,0),w=V.ABERTA,cauda=.45,palp=pis(t,(.9,))),((-9.6,-.5,1.8),(0,0,1.25))
elif CENA=='fanda': # entrando em casa a pé
    DUR=2.;lente=92;CIC=.5
    def cena(t):
        f=t/CIC*tau;p=parada(t,(.12+.10*math.sin(f),.02+.10*math.sin(2*f),-.10*math.sin(f)));p['pos']=(.05*math.sin(2*f),.05*math.sin(f),1.02+.05*abs(math.cos(f)));p['corpo']=(.16*math.sin(f),1.02,.16*math.sin(f));p['pes']={l:(E3(-.10-.26*math.cos(f+d),.13*sg,.03+.20*max(0,math.sin(f+d))),V.R3('Y',-.45*max(0,math.sin(f+d)))@PE,1,.5+.5*max(0,math.sin(f+d))) for l,sg,d in(('e',1,0),('d',-1,pi))};return p,((-7.6,-4.6,1.5),(0,0,.98))
elif CENA=='fsobe': # pulinho para o sofá
    DUR=1.5;PASSO=1;lente=66
    def cena(t):
        a=sv(0,.22,t)*(1-sv(.22,.32,t));u=sv(.24,.80,t);z=1.15*u+.55*math.sin(u*pi);x=1.5*(1-u);v=math.sin(min(1,max(0,(t-.22)/.62))*pi);b=math.exp(-max(0,t-.80)*9)*math.sin(max(0,t-.80)*24)*.08 if t>.8 else 0;p=parada(t,(.1,.10*a-.05*v,0));o=E3(x,0,1.02+z-1.15-.16*a-b);p['pos']=o;p['corpo']=(0,1.08+.10*a-.20*v,0);p['w']=mw(V.FECHADA,dict(a1=5,a2=34,a3=0,leque=1.,vira=0.),v);p['asas']=(-1.42*(1-v)+v*(.45+.5*math.sin(t*26)),-.1*v,-.12*v);p['cauda']=.03+.6*v;c=z-1.15;p['pes']={l:(E3(x-.12,.12*sg,.03+c+.10*v),PE,1,.8+.0*v) for l,sg in(('e',1),('d',-1))};p['palp']=pis(t,(1.15,));return p,((-7.4,-4.4,1.5),(.35,0,.70))
elif CENA=='frabo': # detalhe do rabo com o chip
    DUR=2.;lente=300
    def cena(t):p=voando(0,(0,0,1.25),corpo=(0,.04+.01*math.sin(t*9),.02*math.sin(t*7)),asas=(.10,-.05,-.05,0,.2*math.sin(t*22)),w=mw(V.ABERTA,LOS,.8),cauda=.40+.03*math.sin(t*20));return p,((4.2,-3.2,6.6),(1.02,.0,1.25))
else:sys.exit('cena?')
nucleo.SOL=V.SOL;A=V.criar('falcao',False)
if EXTRA=='luva':
    M=anime('luva',sombra='#4a3a6a',forca=.55,rim=.3,brilho_=.15);u=np.linspace(0,1,40)
    def tb(n,P,r,cor):v=V.tubo_malha(V.spline(P,40),r,30,ref=(0,0,1));nn=ruido3(v,5.,3);C=degr(np.clip(.2+.8*nn,0,1),*cor);o=V.mole(n,v,C,M);contorno(o,tinta('t'+n,'#2a1a1c'),.012);return o
    tb('antebraco',[E3(.05,.03,-.16),E3(.55,.15,-.24),E3(1.3,.35,-.52),E3(2.6,.7,-1.2)],.20+.09*u,('#8a5330','#a9693c','#c78a52'));tb('punho',[E3(-.36,-.02,-.16),E3(-.20,0,-.13),E3(0,.02,-.14),E3(.2,.05,-.18)],.17*np.sqrt(np.clip(1-(2*u-1)**6,.02,1)),('#9a5f36','#b97844','#d69a5e'))
    for i in range(4):tb(f'dedo{i}',[E3(-.36+.13*i,-.14,-.03),E3(-.37+.13*i,-.22,-.14),E3(-.34+.13*i,-.16,-.27)],.062*np.sqrt(np.clip(1-(2*u-1)**8,.02,1)),('#9a5f36','#b97844','#d69a5e'))
    tb('faixa',[E3(.42,.11,-.21),E3(.50,.135,-.23)],np.full(40,.262),('#5a3222','#6f4029','#6f4029'))
if ISCA:
    M=anime('isca',sombra='#4a3a6a',forca=.55,rim=.35,brilho_=.4);u=np.linspace(0,1,60);z=.26-.52*u;r=.115*np.sin(np.clip(u*1.02,0,1)**.62*pi)**.75+.004;a=np.linspace(0,tau,40,endpoint=False);v=np.stack([np.outer(r,np.cos(a)),np.outer(r,np.sin(a)),np.repeat(z[:,None],40,1)],-1);C=np.broadcast_to(hexa('#c4402f'),v.shape).copy();C=mist(C,'#fff0d8',(np.abs(z+.02)<.05)[:,None]*np.ones((1,40)));C=mist(C,'#5d4130',(z>.12)[:,None]*np.ones((1,40)));LU=[objeto('isca',v,grade(60,40,True,True)[:],C,M)];contorno(LU[0],tinta('ti','#22181c'),.012)
    for k in range(3):
        w=k*tau/3;q=np.array([[.05,0,.10],[.20,0,.26],[.20,0,.36],[.04,0,.30]]);R=V.R3('Z',w);P=np.concatenate([(R@(q+[0,s_,0]).T).T for s_ in(-.009,.009)]);o=objeto(f'aleta{k}',P,[(0,1,2,3),(7,6,5,4)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],np.tile(hexa('#f3b53a'),(8,1)),M);contorno(o,tinta(f'ta{k}','#22181c'),.010);LU.append(o)
if CENA in('frabo','fmuda','fatras'): # chip preso nas penas do rabo
    M=anime('chip',sombra='#39459a',forca=.5,rim=.2,brilho_=.6);v=np.array([[x,y,z] for z in(0,.03) for x,y in((-.075,-.045),(.075,-.045),(.075,.045),(-.075,.045))],float);CH=objeto('chip',v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],np.tile(hexa('#2b2f3d'),(8,1)),M);contorno(CH,tinta('tc','#0d0f18'),.007);LZ=objeto('led',v*[.28,.42,.6]+[.03,0,.026],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],np.tile(hexa('#ff4a3a'),(8,1)),M)
else:CH=None
cam=camera(lente,8);cam.data.dof.use_dof=False;N=int(round(DUR*FPS));d=f'/dev/shm/pil/a/{CENA}/';os.makedirs(d,exist_ok=True);L=set(SO or list(range(1,N+1,PASSO))[FASE::DE]);t0=time.time();json.dump(dict(quadros=N,passo=PASSO),open(d[:-1]+'.json','w'))
for q in range(1,N+1): # percorre todos (as molas dependem do passado) e só desenha os seus
    t=(q-1)/FPS;a,c=cena(t);ar=f'{d}{q:05d}.png'
    if q not in L or (os.path.exists(ar) and not SO):continue
    V.posar(A,a)
    if ISCA:p_,R_=cena.isca;[V.por(o,R_,p_) for o in LU]
    if CH:R=V.rot(*a['corpo'])@V.R3('Y',a.get('cauda_inc',0));p_=E3(*a['pos'])+V.rot(*a['corpo'])@E3(.50,0,.05)+R@E3(.24,0,.045);[V.por(o,R,p_) for o in(CH,LZ)]
    mirar(cam,*c);bpy.context.view_layer.update();foto(ar)
print(CENA,FASE,'fim',len(L),round(time.time()-t0,1),flush=True)
