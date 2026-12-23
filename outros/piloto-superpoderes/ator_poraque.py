"""Poraquê atuando com fundo transparente. ator_poraque.py CENA FASE DE_QUANTOS [largura] [amostras] [--so q1,q2] -> /dev/shm/pil/a/CENA/00001.png"""
import sys,os,math,time,json;AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(AQ,'..','estudio'))
from nucleo import *;import nucleo,ave as V,poraque as O
from esqueleto import curva
CENA,FASE,DE=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);LARG=int(sys.argv[4]) if len(sys.argv)>4 and sys.argv[4].isdigit() else 1920;AM=int(sys.argv[5]) if len(sys.argv)>5 and sys.argv[5].isdigit() else 5;SO=[int(v) for v in sys.argv[sys.argv.index('--so')+1].split(',')] if '--so' in sys.argv else None
FPS=24;s=limpar();preparar(larg=LARG,amostras=AM,fps=FPS,borrao=False,plano=True);s.render.resolution_y=LARG*9//16;s.render.film_transparent=True;s.cycles.max_bounces=0;s.render.threads_mode='FIXED';s.render.threads=1;s.cycles.adaptive_threshold=.08;s.render.image_settings.color_mode='RGBA'
E3=lambda *c:np.array(c,float);sv=lambda a,b,t:float(suave(a,b,np.array(float(t))));sen,cos=math.sin,math.cos;pis=lambda t,L:max([0]+[1-abs(t-q)/.10 for q in L])
def nado(x0,comp,f,amp=.30,n=2.0,z=0.,cab=.12):
    """Corpo reto que serpenteia de lado: a onda corre do focinho ao rabo."""
    u=np.linspace(0,1,13);return np.stack([x0+comp*u,amp*(cab+(1-cab)*u**1.2)*np.sin(u*n*pi-f),z+.05*np.sin(u*4-f*.5)],1)
def caminho(P,s,L,on=0.,f=0.,n=13):
    """Corpo que segue um caminho: o focinho está em s e o resto vem atrás."""
    P=V.spline(P,500);c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];o=[]
    for u in np.linspace(0,1,n):
        q=s-L*u;p=np.array([np.interp(q,c,P[:,j]) for j in range(3)]) if q>=0 else P[0]+(P[0]-P[1])/np.linalg.norm(P[0]-P[1])*(-q);o.append(p+E3(0,on*u*sen(u*7-f),0))
    return np.array(o)
PASSO=2;NOITE=False
if CENA=='elado': # nada parado de perfil, laço de 2 s
    DUR=2.;PASSO=1;lente=98
    def cena(t):f=t/DUR*tau;return dict(eixo=nado(-2.5,5.4,f,.42,1.7,.0),t=t*tau/9*4.5/DUR*0+t,vel=tau*2,gros=.86,bravo=.30,palp=.30,boca=-.6,olhar=(.05,0)),((-3.2,-10.,1.5),(.18,0,-.02))
elif CENA=='ecara': # rosto de perto: olha para um lado, para o outro e encara
    DUR=4.;lente=100;ol=[(0,0),(.5,0),(.62,.36,'f'),(1.3,.36),(1.42,-.36,'f'),(2.1,-.36),(2.24,0,'f'),(4,0)];br=[(0,.10),(2.2,.10),(2.6,.55,'s'),(4,.55)]
    def cena(t):f=t*1.9;return dict(eixo=nado(-1.9,5.,f,.30,1.6,.02*sen(t*2.2),.10),t=t,gros=1.,bravo=curva(br,t),palp=.12+.26*sv(2.2,2.6,t)+.8*pis(t,(.56,1.36,2.2,3.4)),boca=-.4-.6*sv(2.2,2.6,t),olhar=(curva(ol,t),0)),((-6.9,-2.3,.95),(-1.55,0,-.02))
elif CENA=='esobe': # sai do fundo e vem na direção da câmera
    DUR=2.6;PASSO=1;lente=84;P_=[E3(4.6,1.5,-2.9),E3(3.0,.9,-2.3),E3(1.6,.2,-1.3),E3(.2,-.2,-.45),E3(-1.4,-.1,.05),E3(-3.2,.05,.25),E3(-4.8,-.5,.40),E3(-6.2,-1.1,.5)]
    def cena(t):return dict(eixo=caminho(P_,.9+8.6*sv(-.4,2.7,t),4.6,.30,t*6.5),t=t,vel=16,gros=.95,bravo=.55,palp=.36,boca=-1.,olhar=(0,0)),((-7.6,-1.9,.9),(-.4,0,-.45))
elif CENA=='ebarriga': # sobe por baixo e esfrega o dorso e o queixo no alto (barriga do cavalo em z=.95)
    DUR=3.2;PASSO=1;lente=86;P_=[E3(4.8,.4,-1.9),E3(3.4,.2,-1.6),E3(2.1,0,-.7),E3(1.0,0,.18),E3(-.2,0,.50),E3(-1.8,0,.50),E3(-3.4,0,.46),E3(-5.4,0,.42)]
    def cena(t):v=sv(1.15,1.3,t)*(1-sv(2.7,2.9,t));e=caminho(P_,2.6+4.1*sv(-.2,1.25,t)+.25*sv(1.3,3.2,t),4.3,.16,t*6.);return dict(eixo=e+E3(0,0,.018*v)*np.sin(np.arange(13)*2.1+t*150)[:,None],t=t,vel=14,gros=.92,bravo=.5,palp=.30+.35*v,boca=-1.,olhar=(0,.20)),((-2.4,-9.4,-.3),(-.35,0,-.12))
elif CENA=='ecansado': # sem energia, estirado no fundo, ofegante
    DUR=4.;lente=90
    def cena(t):r=sen(t*2.6);return dict(eixo=nado(-2.1,4.6,.6+.06*r,.34,1.9,-.30+.012*r,.15)*[1,1,1]+np.stack([0*np.arange(13.),0*np.arange(13.),-.05*np.linspace(0,1,13)],1),t=t,vel=2.2,onda=.45,gros=.92*(1+.012*r),bravo=-.38,palp={'e':.62+.05*r,'d':.70+.05*r},boca=-1.2,olhar=(.10*sen(t*.9),-.22),peito=-.25),((-5.2,-6.4,1.5),(-.45,0,-.30))
elif CENA=='esalto': # salta da água (z=0) e encosta o queixo no cabo, em x=-1.05,z=1.62
    DUR=3.;PASSO=1;lente=80;P_=[E3(3.6,0,-1.6),E3(2.6,0,-1.75),E3(1.5,0,-1.55),E3(.6,0,-.9),E3(.05,0,0),E3(-.28,0,.85),E3(-.62,0,1.55),E3(-1.10,0,1.86),E3(-1.75,0,1.72)]
    def cena(t):v=sv(1.5,1.6,t)*(1-sv(2.5,2.65,t));q=2.0+4.75*sv(.45,1.45,t)-.10*sv(1.45,1.7,t)-3.6*sv(2.6,3.2,t);e=caminho(P_,q,4.0,.10*(1-sv(.8,1.4,t)),t*8);return dict(eixo=e+E3(.012*v,.012*v,.012*v)*np.sin(np.arange(13)*2.3+t*150)[:,None],t=t,vel=12,gros=.80,bravo=.5,palp=.30+.30*v,boca=-1.,olhar=(0,-.1),dorso=(.9,0,.45)),((-2.2,-10.2,1.1),(-.30,0,.22))
elif CENA=='esaltof': # a mesma pose do salto, parado, com a altura variando (gráfico)
    DUR=2.5;PASSO=1;lente=80;P_=[E3(1.2,0,-5.6),E3(.9,0,-4.2),E3(.62,0,-2.8),E3(.40,0,-1.4),E3(.18,0,0),E3(-.05,0,1.0),E3(-.45,0,1.72),E3(-1.0,0,1.92),E3(-1.7,0,1.72)]
    def cena(t):q=5.1+2.95*sv(.1,2.2,t);return dict(eixo=caminho(P_,q,3.9,.05,t*4),t=t,vel=10,gros=.80,bravo=.4,palp=.25,boca=-.8,olhar=(0,-.1),dorso=(.9,0,.45)),((-2.2,-10.2,1.1),(-.30,0,.22))
else:sys.exit('cena?')
nucleo.SOL=V.SOL;A=O.criar(NOITE);cam=camera(lente,8);cam.data.dof.use_dof=False;N=int(round(DUR*FPS));d=f'/dev/shm/pil/a/{CENA}/';os.makedirs(d,exist_ok=True);L=set(SO or list(range(1,N+1,PASSO))[FASE::DE]);t0=time.time();json.dump(dict(quadros=N,passo=PASSO),open(d[:-1]+'.json','w'))
for q in range(1,N+1):
    t=(q-1)/FPS;ar=f'{d}{q:05d}.png'
    if q not in L or (os.path.exists(ar) and not SO):continue
    a,c=cena(t);O.posar(A,a);mirar(cam,*c);bpy.context.view_layer.update();foto(ar)
print(CENA,FASE,'fim',len(L),round(time.time()-t0,1),flush=True)
