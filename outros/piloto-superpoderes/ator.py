"""Tamarutaca atuando com fundo transparente (a montagem põe o cenário atrás). 12 quadros por segundo, como em estúdio.
ator.py CENA FASE DE_QUANTOS [largura amostras] [--so q1,q2]   -> /dev/shm/pil/a/CENA/00001.png"""
import sys,os,math,time;AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(AQ,'..','estudio'))
from nucleo import *;import tamarutaca as T,esqueleto as E
from bpy_extras.object_utils import world_to_camera_view as proj
CENA,FASE,DE=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);LARG=int(sys.argv[4]) if len(sys.argv)>4 and sys.argv[4].isdigit() else 1920;AM=int(sys.argv[5]) if len(sys.argv)>5 and sys.argv[5].isdigit() else 5
SO=[int(v) for v in sys.argv[sys.argv.index('--so')+1].split(',')] if '--so' in sys.argv else None
FPS=24;t0=time.time();s=limpar();preparar(larg=LARG,amostras=AM,fps=FPS,borrao=False,plano=True);s.render.resolution_y=LARG*9//16;s.render.film_transparent=True;s.cycles.max_bounces=0;s.render.threads_mode='FIXED';s.render.threads=2;s.cycles.transparent_max_bounces=160;s.cycles.min_transparent_bounces=160;s.cycles.adaptive_threshold=.08;s.render.image_settings.color_mode='RGBA'
K=lambda *c:list(c);P=T.criar()
# base: parada, em guarda
C=dict(corpo_x=K((0,0)),alto=K((0,.86)),inc=K((0,.25)),cab=K((0,(0,0,0))),mero=K((0,(.50,.06))),prop=K((0,2.62)),mart=K((0,.25)),meroE=None,propE=None,flex=K((0,-.06)),leque=K((0,.6)),palp=K((0,.10)),bravo=K((0,0)),pisca=(1.1,2.9),guin=K((0,0)),dur=4.,duro=None,passo=2)
CAM=dict(tres=((-7.4,-7.6,2.3),(-.02,0,1.05),102),close=((-6.15,-3.35,1.62),(-1.50,-.06,1.58),88),lado=((-2.05,-12.,1.35),(-2.05,0,1.36),92),alto=((-7.4,-7.6,2.1),(-.10,0,1.50),82),frente=((-10.6,-2.6,1.75),(-.75,-.05,1.12),138))
lente=None;olha=lambda l,t:Vector(CAMP) # por padrão olha para a câmera
def solto(l,t,x=-4):k=int((t+(.35 if l=='e' else 0))/.62);r=np.random.default_rng(k*7+(1 if l=='e' else 2));return Vector((x+r.uniform(-2,3),r.uniform(-7,-2) if l=='d' else r.uniform(-6,3),r.uniform(.3,3)))
if CENA=='guarda': # descoberta: olha em volta, estranha a câmera e arma os punhos
    V='tres';C.update(dur=4.5,alto=K((0,.80),(.35,.92,'f'),(1.8,.86),(2.0,.80,'s'),(2.25,.95,'f'),(4.5,.88)),inc=K((0,.18),(.4,.30,'f'),(2.,.22),(2.3,.34,'f')),cab=K((0,(.05,0,.1)),(.9,(.25,-.04,.14)),(1.7,(-.05,.0,-.06)),(2.3,(.16,-.05,.10),'f'),(3.4,(.16,-.05,.10)),(4.2,(.22,0,-.12))),palp=K((0,.05),(1.9,.05),(2.2,.36,'d'),(3.6,.34),(4.1,.02,'f')),bravo=K((0,0),(1.9,0),(2.2,.5),(3.6,.5),(4.1,-.1)),mero=K((0,(.42,.05)),(2.0,(.36,.02)),(2.25,(.70,.10),'f'),(2.6,(.52,.05)),(2.85,(.72,.10),'f'),(3.2,(.55,.06)),(4.5,(.5,.06))),meroE=K((0,(.42,.05)),(2.0,(.36,.02)),(2.45,(.52,.05)),(2.7,(.74,.10),'f'),(3.1,(.55,.05)),(4.5,(.5,.06))),pisca=(.75,1.55,4.3));olha=lambda l,t:solto(l,t) if t<1.7 else Vector(CAMP)
elif CENA=='encara': # plano fechado: os olhos param e apertam
    V='close';C.update(dur=3.,cab=K((0,(.06,.02,.08)),(1.2,(.0,.0,0)),(3.,(-.03,.07,0))),palp=K((0,.06),(1.0,.04),(1.35,.40,'d'),(2.4,.50),(3.,.55)),bravo=K((0,0),(1.0,0),(1.35,.62,'d'),(3.,.72)),pisca=(.55,));olha=lambda l,t:solto(l,t) if t<.8 else Vector((-6.,-1.3,1.5))
elif CENA in('vidro','concha'): # de lado: arma, segura e bate
    V='lado';S,B=1.60,1.60+2/24;C.update(dur=3.9,passo=1,corpo_x=K((0,0),(.35,0),(1.15,.30,'s'),(S-.04,.34,'l'),(B,-.30,'d'),(B+.2,-.30,'h'),(B+.8,.12,'f')),alto=K((0,.88),(.35,.90),(1.15,.66,'s'),(S-.04,.66,'l'),(S+.012,1.02,'f'),(B,.95,'s'),(B+.2,.95,'h'),(B+.7,.84),(3.9,.90)),inc=K((0,.25),(1.15,.36,'s'),(S-.04,.38,'l'),(B,.10,'d'),(B+.2,.10,'h'),(B+.7,.26),(3.9,.32)),cab=K((0,(0,.04,0)),(1.15,(.02,-.10,-.05)),(S-.04,(.02,-.12,-.05),'l'),(B,(0,.17,0),'d'),(B+.2,(0,.17,0),'h'),(2.7,(0,0,0)),(3.3,(.30,-.04,.12))),mero=K((0,(.50,.06)),(1.15,(.52,.02),'s'),(S-.04,(.58,.02),'l'),(S+.012,(.50,-.02),'f'),(B,(-.12,-.20),'s'),(B+.2,(-.12,-.20),'h'),(B+.85,(.46,.05)),(3.9,(.50,.12))),meroE=K((0,(.50,.06)),(1.15,(.60,.10),'s'),(3.9,(.5,.08))),prop=K((0,2.62),(1.15,2.62),(S-.04,2.86,'l'),(B,.36,'l'),(B+.2,.36,'h'),(B+.6,2.40),(3.9,2.62)),mart=K((0,.25),(S-.04,.42),(B,-.10,'l'),(B+.2,-.10,'h'),(B+.6,.25)),flex=K((0,-.06),(1.15,-.085),(S-.04,-.09,'l'),(B,0,'d'),(B+.2,0,'h'),(B+.7,-.07)),leque=K((0,.5),(1.15,.15),(S-.04,.12),(B,1.15,'d'),(B+.6,.9),(3.9,.75)),palp=K((0,.38),(S-.05,.55),(B,.62,'d'),(B+.3,.62,'h'),(B+.65,.02,'f'),(3.4,.18)),bravo=K((0,.6),(B+.3,.7),(B+.65,-.1),(3.9,-.05)),pisca=(2.95,3.6),duro=(S-.03,B+.2));olha=lambda l,t:Vector((-3.6,-.34,1.0)) if t<B+.6 else Vector((-3.5,-.9,1.5)) if t<2.9 else Vector(CAMP)
elif CENA=='inocente': # de frente, atrás do buraco: 'não fui eu'
    V='frente';C.update(dur=4.2,alto=K((0,.90),(1.3,.90),(1.6,.78),(2.8,.84),(4.2,.86)),cab=K((0,(.0,.0,0)),(.9,(.30,0,.10)),(1.5,(-.28,.0,-.10)),(2.3,(.04,.03,.22)),(4.2,(.04,.03,.24))),palp=K((0,.45),(.35,.05,'f'),(1.5,.02),(2.4,.0),(4.2,.02)),bravo=K((0,.5),(.35,0,'f'),(1.5,-.35),(4.2,-.40)),mero=K((0,(.62,.05)),(.8,(.40,.03)),(4.2,(.34,.02))),pisca=(1.2,2.55,2.85,3.7));olha=lambda l,t:Vector((-6,6,2)) if .6<t<1.25 else Vector((-6,-8,2)) if 1.25<=t<2.1 else Vector(CAMP)
elif CENA=='campeao': # peito estufado, luvas ao alto
    V='alto';C.update(dur=4.,alto=K((0,.78),(.45,1.0,'f'),(1.2,.94),(1.7,1.0),(2.3,.94),(2.9,1.0),(4.,.95)),inc=K((0,.2),(.5,.50,'f'),(4.,.46)),cab=K((0,(.1,0,0)),(.6,(.22,-.10,.10)),(1.6,(.10,-.10,-.10)),(2.6,(.25,-.10,.10)),(4.,(.15,-.08,0))),mero=K((0,(.4,.05)),(.45,(1.05,.30),'f'),(.9,(.80,.26)),(1.3,(1.05,.30)),(1.7,(.80,.26)),(2.1,(1.05,.30)),(2.6,(.80,.26)),(3.1,(1.05,.30)),(4.,(.9,.28))),meroE=K((0,(.4,.05)),(.45,(.80,.26),'f'),(.9,(1.05,.30)),(1.3,(.80,.26)),(1.7,(1.05,.30)),(2.1,(.80,.26)),(2.6,(1.05,.30)),(3.1,(.80,.26)),(4.,(1.0,.28))),prop=K((0,2.62),(.5,-.35,'f'),(4.,-.30)),propE=K((0,2.62),(.55,-.35,'f'),(4.,-.30)),leque=K((0,.4),(.5,1.25,'f'),(4.,1.1)),palp=K((0,.1),(.5,.02),(1.4,.10),(2.4,.16),(4.,.12)),bravo=K((0,0),(.5,-.15),(4.,-.2)),pisca=(1.15,2.7))
else:sys.exit('cena?')
CL,CA,LE=CAM[V];CAMP=CL
def at(n,t):return E.curva(C[n],t)
N=int(C['dur']*FPS);dt=1/FPS;seg=len(E.SEG);z0=lambda n:at(n,0);sp=dict(corpo=E.Mola(3.4,.5,.4,[float(z0('corpo_x')),float(z0('alto')),float(z0('inc'))]),cab=E.Mola(3.6,.50,.4,z0('cab')),flex=E.Mola(2.2,.42,-.3,[-.055]*seg),leque=E.Mola(2.6,.40,.2,float(z0('leque'))),mero=E.Mola(3.8,.50,.2,z0('mero')),meroE=E.Mola(3.6,.50,.2,z0('meroE') if C['meroE'] else z0('mero')),oe=E.Mola(6.5,.85,.2,tuple(olha('e',0))),od=E.Mola(6.5,.85,.2,tuple(olha('d',0))));est={};corpo=lambda t:(float(at('corpo_x',min(t,.35))),0,0);HIT=None;D=C['duro']
for q in range(1,N+1):
    t=(q-1)/FPS;duro=D and D[0]<=t<D[1];c_=[float(at('corpo_x',t)),float(at('alto',t))+.012*math.sin(t*2.6),float(at('inc',t))+.01*math.sin(t*2.1)]
    def mv(n,alvo):
        r=sp[n].passo(alvo,dt)
        if duro:sp[n].y=np.array(alvo,float);sp[n].v*=0;r=np.array(alvo,float)
        return r
    b=mv('corpo',c_);ch=mv('cab',at('cab',t)+np.array([.03*math.sin(t*1.3),.02*math.sin(t*2.1),.03*math.sin(t*.9)]));fx=sp['flex'].passo([float(E.curva(C['flex'],t-.035*i))+.012*math.sin(t*2.6-i*.5) for i in range(seg)],dt);lq=float(sp['leque'].passo(float(at('leque',t))+.10*math.sin(t*1.9),dt));m_=mv('mero',at('mero',t)+np.array([.015*math.sin(t*2.6),0]));me=sp['meroE'].passo((at('meroE',t) if C['meroE'] else at('mero',t))+np.array([.02*math.sin(t*2.4+1),0]),dt);oe=sp['oe'].passo(tuple(olha('e',t)),dt);od=sp['od'].passo(tuple(olha('d',t)),dt);tr=.012*math.sin(q*2.6) if D and D[0]-.35<t<D[0] else 0
    # braço de cá = 'mero' (é o lado 'd'); o de lá fica em guarda
    ex=dict(pos=(b[0]+tr,tr*.6,b[1]),inc=b[2],guin=.03*math.sin(t*1.1),rola=0,cab=tuple(ch),flex=list(fx),lado=[.016*math.sin(t*1.4-i*.5) for i in range(seg)],leque=lq,mero=tuple(float(v) for v in me),meroL=tuple(float(v) for v in m_),prop=float(at('propE',t)) if C['propE'] else 2.62+.04*math.sin(t*2),propL=float(at('prop',t)),mart=float(at('mart',t)),pleo=t*8.5,olhar=(tuple(oe),tuple(od)),haste=(.05*math.sin(t*1.7),.05*math.sin(t*2.3)),pes=E.patas(corpo,0))
    M=E.nao_afundar(P,ex);E.aplicar(P,M,q);E.antenas(P,M,q,est,dt,t=t)
    if D and HIT is None and t>=1.6+2/24-1e-6:HIT=(M['martelod']@Vector((-.10,0,-.02))).copy();QB=q
    pc=max([0]+[1-abs(t-x)/.085 for x in C['pisca'] if abs(t-x)<.085]);pv=float(at('palp',t));pv=pv+(1.55-pv)*pc
    for l,sg in(('e',-1),('d',1)):o=P['olho'+l];o['palp']=pv;o['bravo']=float(at('bravo',t))*sg*-1;o.keyframe_insert('["palp"]',frame=q);o.keyframe_insert('["bravo"]',frame=q)
corpo_=[x for k,o in P.items() if k!='antL' for x in(o if isinstance(o,list) else [o])];som=bpy.data.materials.new('som');som.use_nodes=True;nt=som.node_tree;nt.nodes.clear();e=no(nt,'ShaderNodeEmission');e.inputs[0].default_value=(*lin(hexa('#12304e')),1);x=no(nt,'ShaderNodeMixShader');nt.links.new(matematica(nt,'MULTIPLY',matematica(nt,'LESS_THAN',no(nt,'ShaderNodeLightPath').outputs['Transparent Depth'],.5),.40),x.inputs[0]);nt.links.new(no(nt,'ShaderNodeBsdfTransparent').outputs[0],x.inputs[1]);nt.links.new(e.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],no(nt,'ShaderNodeOutputMaterial').inputs[0]);sombras(corpo_,som) # sombra única, sem somar onde as peças se cruzam
cam=camera(LE,8);cam.data.dof.use_dof=False;mirar(cam,CL,CA);bpy.context.view_layer.update()
if FASE==0:
    import json;inf=dict(quadros=N,passo=C['passo'],larg=1920)
    if HIT:p=proj(s,cam,HIT);inf.update(batida=[p.x*1920,(1-p.y)*1080],qb=QB)
    p=proj(s,cam,Vector((-3,0,0)));inf['chao']=(1-p.y)*1080;os.makedirs('/dev/shm/pil/a',exist_ok=True);json.dump(inf,open(f'/dev/shm/pil/a/{CENA}.json','w'));print(CENA,inf,'sim',round(time.time()-t0,1),flush=True)
d=f'/dev/shm/pil/a/{CENA}/';os.makedirs(d,exist_ok=True);L=SO or list(range(1,N+1,C['passo']))[FASE::DE]
for q in L:
    a=f'{d}{q:05d}.png'
    if os.path.exists(a) and not SO:continue
    s.frame_set(q);foto(a)
print(CENA,FASE,'fim',len(L),round(time.time()-t0,1),flush=True)
