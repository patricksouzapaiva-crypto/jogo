"""Cena de prova do estúdio: a tamarutaca chega, encara a concha, arma o golpe e quebra.
cena_soco.py QUADRO_INI QUADRO_FIM PASSO LARGURA AMOSTRAS  -> /dev/shm/bl/q/00001.png"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from nucleo import *;import nucleo,tamarutaca as T,esqueleto as E,recife as R,time;nucleo.AGUA=lin(hexa('#96dfd2'))/.75
INI,FIM,PASSO,LARG,AM=[int(v) for v in sys.argv[1:6]];FPS=24;PH='/dev/shm/bl/ph/';PT='/dev/shm/bl/pint/'
t0=time.time();s=limpar();preparar(larg=LARG,amostras=AM,fps=FPS,borrao=False,plano=True);s.cycles.max_bounces=0;s.render.threads_mode='FIXED';s.render.threads=2;s.cycles.transparent_max_bounces=24;s.cycles.adaptive_threshold=.08
# ---------- roteiro (segundos) ----------
CHEGA,PARA,CORTE1,CORTE2=0.,2.35,3.05,4.75          # planos: A chegada | B olhar | C soco
ARMA,SOCO,BATE=5.05,5.92,5.92+2/24                   # arma o braço, segura, dispara em 2 quadros
FIMT=9.6;N=int(FIMT*FPS)
P=T.criar()
# ---------- atuação: poses-chave ----------
K=lambda *c:list(c)
corpo_x=K((0,2.55),(.15,2.42,'d'),(PARA-.1,.02,'l'),(PARA+.1,0,'f'),(ARMA,0),(SOCO-.42,.30,'s'),(SOCO-.04,.34,'l'),(BATE,-.30,'d'),(BATE+.17,-.30,'h'),(BATE+.75,.10,'f'),(8.2,0,'s'))
corpo=lambda t:(float(E.curva(corpo_x,min(t,ARMA))),0,0)
alto=K((0,.86),(PARA,.86),(PARA+.2,.82),(3.6,.90),(ARMA,.88),(SOCO-.42,.66,'s'),(SOCO-.04,.66,'l'),(SOCO+.012,1.02,'f'),(BATE,.95,'s'),(BATE+.17,.95,'h'),(BATE+.6,.84),(7.3,.90),(FIMT,.90))
inc=K((0,.17),(PARA,.17),(PARA+.2,.10),(3.6,.27),(ARMA,.25),(SOCO-.42,.36,'s'),(SOCO-.04,.38,'l'),(BATE,.10,'d'),(BATE+.17,.10,'h'),(BATE+.6,.26),(7.3,.32),(FIMT,.32))
cab=K((0,(0,0,0)),(.7,(.12,-.05,.10)),(1.5,(-.10,.03,-.06)),(PARA,(0,.05,0)),(3.3,(.03,-.05,.16)),(4.3,(0,.06,0)),(ARMA,(0,.04,0)),(SOCO-.42,(.02,-.10,-.05)),(SOCO-.04,(.02,-.12,-.05),'l'),(BATE,(0,.17,0),'d'),(BATE+.17,(0,.17,0),'h'),(7.2,(0,0,0)),(7.9,(.30,-.04,.12)),(FIMT,(.30,-.04,.12)))
mero=K((0,(.50,.05)),(3.4,(.50,.05)),(4.2,(.56,.12)),(ARMA,(.50,.06)),(SOCO-.42,(.52,.02),'s'),(SOCO-.04,(.58,.02),'l'),(SOCO+.012,(.50,-.02),'f'),(BATE,(-.12,-.20),'s'),(BATE+.17,(-.12,-.20),'h'),(BATE+.80,(.46,.05)),(7.4,(.50,.14)),(FIMT,(.50,.14)))
prop=K((0,2.62),(SOCO-.42,2.62),(SOCO-.42,2.62),(SOCO-.04,2.86,'l'),(BATE,.36,'l'),(BATE+.17,.36,'h'),(BATE+.55,2.40),(FIMT,2.62))
mart=K((0,.25),(SOCO-.04,.42),(BATE,-.10,'l'),(BATE+.17,-.10,'h'),(BATE+.6,.25))
flex=K((0,-.055),(PARA,-.03),(3.6,-.06),(SOCO-.42,-.085),(SOCO-.04,-.09,'l'),(BATE,.0,'d'),(BATE+.17,.0,'h'),(BATE+.7,-.07),(FIMT,-.07))
leque=K((0,.35),(PARA,.5),(SOCO-.42,.15),(SOCO-.04,.12),(BATE,1.15,'d'),(BATE+.6,.9),(7.6,.7),(FIMT,.75))
palp=K((0,.12),(3.35,.05),(3.75,.0),(4.05,.40),(CORTE2,.44),(SOCO-.05,.55),(BATE,.62,'d'),(BATE+.3,.62,'h'),(BATE+.6,.02,'f'),(7.4,.05),(7.9,.18),(FIMT,.18))
bravo=K((0,0),(3.75,0),(4.05,.62),(BATE+.3,.70),(BATE+.6,-.1),(FIMT,-.05))
PISCA=(1.15,2.72,7.65,8.75);CONCHA=Vector((-3.62,-.34,.36));CAMC=Vector((-3.0,-9,1.8))
def alvo_olho(l,t): # cada olho passeia sozinho, até os dois travarem na concha
    if t<PARA-.15:k=int((t+(.35 if l=='e' else 0))/.62);r=np.random.default_rng(k*7+(1 if l=='e' else 2));return Vector((-4+r.uniform(-2,3),r.uniform(-7,-2) if l=='d' else r.uniform(-6,3),r.uniform(.3,3)))
    if t<7.35:return CONCHA if t<BATE+.55 else CONCHA+Vector((.2,-.5,.8))
    return CAMC
# ---------- simulação quadro a quadro ----------
import math
dt=1/FPS;seg=len(E.SEG);sp=dict(corpo=E.Mola(3.2,.55,.3,[corpo_x[0][1],.86,.17]),cab=E.Mola(3.6,.50,.4,(0,0,0)),flex=E.Mola(2.2,.42,-.3,[-.055]*seg),lado=E.Mola(1.9,.45,0,[0]*seg),leque=E.Mola(2.6,.40,.2,.35),mero=E.Mola(3.4,.60,0,(.50,.05)),oe=E.Mola(6.5,.85,.2,(-4,-3,1)),od=E.Mola(6.5,.85,.2,(-4,-3,1)),guin=E.Mola(2,.6,0,0.));est={};EX=[];POS=[];MART=[];tranco=0.
for q in range(1,N+1):
    t=(q-1)/FPS;anda=max(0,min(1,(float(E.curva(corpo_x,max(0,t-.06)))-float(E.curva(corpo_x,t)))/.06/1.05)) if t<PARA+.1 else 0
    duro=SOCO-.03<=t<BATE+.17 # golpe: sem mola, pose exata
    c_=[float(E.curva(corpo_x,t)),float(E.curva(alto,t))+.022*math.sin(tau*2*t/.46)*anda+.010*math.sin(t*2.6),float(E.curva(inc,t))+.012*math.sin(tau*2*t/.46+1)*anda]
    b=sp['corpo'].passo(c_,dt);
    if duro:sp['corpo'].y=np.array(c_);sp['corpo'].v*=0;b=np.array(c_)
    ch=sp['cab'].passo(E.curva(cab,t)+np.array([.03*math.sin(t*1.3),.02*math.sin(t*2.1),.03*math.sin(t*.9)]),dt);
    if duro:ch=E.curva(cab,t);sp['cab'].y=np.array(ch);sp['cab'].v*=0
    fx=sp['flex'].passo([float(E.curva(flex,t-.035*i))+.012*math.sin(t*2.6-i*.5) for i in range(seg)],dt);ld=sp['lado'].passo([.055*math.sin(tau*t/.92-i*.55)*anda+.016*math.sin(t*1.4-i*.5) for i in range(seg)],dt);lq=float(sp['leque'].passo(float(E.curva(leque,t))+.10*math.sin(t*1.9),dt))
    me=E.curva(mero,t)+np.array([.03*math.sin(tau*t/.46)*anda+.015*math.sin(t*2.6),0]);m_=sp['mero'].passo(me,dt)
    if duro:sp['mero'].y=np.array(me);sp['mero'].v*=0;m_=me
    pr=float(E.curva(prop,t));treme=(.012*math.sin(q*2.6) if SOCO-.36<t<SOCO-.03 else 0);oe=sp['oe'].passo(tuple(alvo_olho('e',t)),dt);od=sp['od'].passo(tuple(alvo_olho('d',t)),dt)
    ex=dict(pos=(b[0]+treme,treme*.6,b[1]),inc=b[2],guin=.03*math.sin(t*1.1),rola=.03*math.sin(tau*t/.46)*anda,cab=tuple(ch),flex=list(fx),lado=list(ld),leque=lq,mero=tuple(m_),prop=pr+.04*math.sin(t*2),mart=float(E.curva(mart,t)),pleo=t*8.5,olhar=(tuple(oe),tuple(od)),haste=(.05*math.sin(t*1.7),.05*math.sin(t*2.3)),pes=E.patas(corpo,t))
    # braço de cá (d) bate; o de lá (e) fica em guarda, com passagem suave
    w=float(suave(SOCO-.75,SOCO-.35,t)*(1-suave(BATE+.7,BATE+1.6,t)));g_=(.52+.04*math.sin(t*3),.10);ex['meroL']=tuple(m_);ex['propL']=ex['prop'];ex['mero']=tuple(float(a*(1-w)+c*w) for a,c in zip(m_,g_));ex['prop']=ex['prop']*(1-w)+2.62*w
    M=E.nao_afundar(P,ex);EX.append(ex)
    E.aplicar(P,M,q);E.antenas(P,M,q,est,dt,t=t);MART.append(M['martelod']@Vector((-.10,0,-.02)))
    pc=max([0]+[1-abs(t-x)/.085 for x in PISCA if abs(t-x)<.085]);pv=float(E.curva(palp,t));pv=pv+(1.55-pv)*pc
    for l,sg in(('e',-1),('d',1)):o=P['olho'+l];o['palp']=pv;o['bravo']=float(E.curva(bravo,t))*sg*-1;o.keyframe_insert('["palp"]',frame=q);o.keyframe_insert('["bravo"]',frame=q)
qb=int(round(BATE*FPS))+1;HIT=MART[qb-1].copy();CENTRO=HIT+Vector((-.42,.02,-.02));print('golpe no quadro',qb,'em',tuple(round(v,2) for v in HIT),'sim',round(time.time()-t0,1),flush=True)
# ---------- concha (escaneada) partida em cacos ----------
def imagem(arq):return bpy.data.images.load(arq,check_existing=True)
def tex(arq,uv='UV',esc=None,clar=1.2,sat=1.1):
    def f(nt):
        i=no(nt,'ShaderNodeTexImage');i.image=imagem(arq);tc=no(nt,'ShaderNodeTexCoord')
        if esc:mp=no(nt,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(esc,)*3;g=no(nt,'ShaderNodeNewGeometry');nt.links.new(g.outputs['Position'],mp.inputs[0]);nt.links.new(mp.outputs[0],i.inputs[0])
        else:nt.links.new(tc.outputs['UV'],i.inputs[0])
        h=no(nt,'ShaderNodeHueSaturation');h.inputs['Value'].default_value=clar;h.inputs['Saturation'].default_value=sat;nt.links.new(i.outputs[0],h.inputs['Color']);return h.outputs[0]
    return f
from mathutils import kdtree
import glob
bpy.ops.import_scene.gltf(filepath=PH+'lambis_shell/m.gltf');sh=[o for o in bpy.context.selected_objects if o.type=='MESH'][0];me=sh.data;W=np.array([sh.matrix_world@v.co for v in me.vertices]);c0=(W.min(0)+W.max(0))/2;tam=(W.max(0)-W.min(0)).max();R0=np.array(Matrix.Rotation(1.15,3,'Z')@Matrix.Rotation(.25,3,'Y'));W=((W-c0)/tam*2.1)@R0.T;W[:,2]-=W[:,2].min();CENTRO.z=0
imgc=[n.image for n in me.materials[0].node_tree.nodes if n.type=='TEX_IMAGE' and 'diff' in n.image.name.lower()][0];uvl=me.uv_layers[0].data;UV=np.array([u.uv[:] for u in uvl])
W=W+np.array([CENTRO.x-W[:,0].max()+.86,HIT.y,0]);mc=anime('concha',tex(bpy.path.abspath(imgc.filepath),clar=1.55,sat=1.35),sombra='#8a6fb0',forca=.6,brilho_=.5,duro=60);mi=anime('miolo','#ffd9c8',sombra='#b07fb0',forca=.6,rim=0);tc_=tinta('t_concha','#4a2430')
rg=np.random.default_rng(5);polys=[(list(p.vertices),list(p.loop_indices)) for p in me.polygons];cen=np.array([W[v].mean(0) for v,_ in polys]);sem=cen[rg.choice(len(cen),19,replace=False)];sem[0]=np.array(HIT);dono=np.argmin(((cen[:,None]-sem[None])**2).sum(-1)*(1+.0*rg.random((1,19))),1);bpy.data.objects.remove(sh)
def malha(nome,idx,mat):
    vs=sorted({v for i in idx for v in polys[i][0]});mp={v:i for i,v in enumerate(vs)};o0=W[vs].mean(0);m=bpy.data.meshes.new(nome);m.from_pydata([tuple(p) for p in W[vs]-o0],[],[[mp[v] for v in polys[i][0]] for i in idx]);u=m.uv_layers.new(name='UVMap');u.data.foreach_set('uv',np.concatenate([UV[polys[i][1]] for i in idx]).ravel());m.polygons.foreach_set('use_smooth',[True]*len(m.polygons));m.materials.append(mat);o=bpy.data.objects.new(nome,m);s.collection.objects.link(o);o.location=o0;o.rotation_mode='QUATERNION';return o,o0
inteira,_=malha('inteira',range(len(polys)),mc);enxugar(inteira,9000);contorno(inteira,tc_,.016);CAC=[]
def some(o,q0,q1=None):
    for q,v in((1,True) if q0>1 else (1,False),(q0,False),(q1 or N+9,True)):o.hide_render=v;o.keyframe_insert('hide_render',frame=q)
some(inteira,1,qb)
for k in range(19):
    idx=np.where(dono==k)[0]
    if len(idx)<4:continue
    o,o0=malha(f'caco{k}',idx,mc);o.data.materials.append(mi);m=o.modifiers.new('grosso','SOLIDIFY');m.thickness=.05;m.offset=-1;m.material_offset_rim=1;m.material_offset=1;contorno(o,tc_,.014);o.modifiers['traco'].material_offset=2;some(o,qb);CAC.append(o)
    d=Vector(o0)-HIT;d=Vector((-abs(d.x)*.9-.35+rg.normal(0,.35),d.y*1.3+rg.normal(0,.35),abs(d.z)*.9+.55+.7*rg.random())).normalized();v=d*(5.4+3.4*rg.random())/(1+1.1*(Vector(o0)-HIT).length);x=Vector(o0);ex=Vector(rg.normal(0,1,3)).normalized();w=rg.uniform(3,8);a=0.;raio=.12
    for q in range(qb,N+1):
        lento=.10 if q<qb+4 else 1. # congelamento do impacto
        o.location=x;o.rotation_quaternion=Quaternion(ex,a);o.keyframe_insert('location',frame=q);o.keyframe_insert('rotation_quaternion',frame=q)
        for _ in range(4):
            h=dt/4*lento;v=v+Vector((0,0,-2.6))*h-v*(1.9*h);x=x+v*h;a+=w*h;w*=1-1.3*h
            if x.z<raio:x.z=raio;v=Vector((v.x*.55,v.y*.55,abs(v.z)*.28 if abs(v.z)>.25 else 0));w*=.55
# ---------- cenário ----------
areia=anime('areia','#f7e9c0',sombra='#c9b79a',rim=0,pincel=.07,agua=.60,quente=0,nevoa=.13,afasta=14,some=True);sombra_=anime('sombra','#bfae9a',sombra='#8f9fc4',forca=.55,rim=0,pincel=.06,quente=0,nevoa=.13,afasta=14,some=True)
g=np.linspace(-1,1,140);GX,GY=np.meshgrid(g*26-2,g*26+10,indexing='ij');GZ=.16*(ruido3(np.stack([GX,GY,GX*0],-1),.33,4,2)-.5)*2*suave(9,14,np.hypot(GX+1.2,GY))-.004;objeto('chao',np.stack([GX,GY,GZ],-1),grade(140,140,False),None,areia)
corpo_=[x for k,o in P.items() if k!='antL' for x in(o if isinstance(o,list) else [o])];sombras(corpo_,sombra_);sc=sombras([inteira]+CAC,sombra_)
if __name__=='__main__':exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cena_soco_efeitos.py')).read())
