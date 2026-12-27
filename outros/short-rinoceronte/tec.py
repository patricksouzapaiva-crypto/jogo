"""Cenas técnicas do short (fundo transparente; a cor de fundo, os rótulos e o som entram no finaliza.py).
uso: python -I tec.py CENA quadros SAIDA [escala%] [amostras] [threads]
N unha e chifre | B crânio de boi | R crânio de rinoceronte | H chifre cortado | M tubinhos | L lápis | V corte do chifre + queda"""
import bpy,sys,math,json,os,time
import numpy as np
from mathutils import Vector as V,Matrix,noise
T,QS,SAI=sys.argv[1:4];ESC=int(sys.argv[4]) if len(sys.argv)>4 else 100;AM=int(sys.argv[5]) if len(sys.argv)>5 else 24;TH=int(sys.argv[6]) if len(sys.argv)>6 else 4
NF={'N':97,'B':88,'R':110,'H':93,'M':99,'L':261,'V':273}[T];FPS=30;D='/dev/shm/ob/tec/';g=np.random.default_rng(4)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;col=s.collection
def suave(x,a=0,b=1):x=min(1,max(0,(x-a)/(b-a)));return x*x*x*(x*(6*x-15)+10)
def vai(f,p=.55):u=f/(NF-1);return u+(suave(u)-u)*p
def no(nt,tp,**k):
    n=nt.nodes.new(tp)
    for a,b in k.items():setattr(n,a,b)
    return n
def poe(o):col.objects.link(o);return o
def obj(n,me):return poe(bpy.data.objects.new(n,me))
def rampa(nt,ent,*pts):
    r=no(nt,'ShaderNodeValToRGB');e=r.color_ramp.elements
    while len(e)<len(pts):e.new(.5)
    for q,(p,c) in zip(e,pts):q.position=p;q.color=(*c,1)
    nt.links.new(ent,r.inputs[0]);return r.outputs[0]
def mat(n,cor=(.5,.5,.5),rug=.5,**k):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*cor,1);b.inputs['Roughness'].default_value=rug
    for a,v in k.items():b.inputs[a.replace('_',' ')].default_value=v
    return m
def mix(nt,f,a,b):
    x=no(nt,'ShaderNodeMix',data_type='RGBA');q=[i for i in x.inputs if i.type=='RGBA']
    for e,v in((x.inputs[0],f),(q[0],a),(q[1],b)):
        if hasattr(v,'node'):nt.links.new(v,e)
        else:e.default_value=v if isinstance(v,(int,float)) else (*v,1)
    return [o for o in x.outputs if o.type=='RGBA'][0]
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.13,.19,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
def luz(p,al,tam,en,cor):
    l=bpy.data.lights.new('l','AREA');l.size=tam;l.energy=en;l.color=cor;o=poe(bpy.data.objects.new('l',l));o.location=p;o.rotation_euler=(V(al)-V(p)).to_track_quat('-Z','Y').to_euler();return o
def estudio(c,t,k=1):   # c = centro, t = tamanho do assunto
    c=V(c);e=30*t*t*k;luz(c+V((-1.5,-1.7,1.6))*t,c,1.1*t,e*1.5,(1,.86,.68));luz(c+V((1.7,1.3,1.2))*t,c,.9*t,e*2.4,(.55,.75,1));luz(c+V((-1.6,1.5,.4))*t,c,.7*t,e*1.2,(1,.62,.30));luz(c+V((1.4,-1.6,-.2))*t,c,1.6*t,e*.25,(.6,.75,1))
cam=poe(bpy.data.objects.new('cam',bpy.data.cameras.new('cam')));s.camera=cam;cam.data.clip_start=.005
def mira(p,al,ln,fs=None,foco=None):
    p,al=V(p),V(al);cam.location=p;cam.rotation_euler=(al-p).to_track_quat('-Z','Y').to_euler('XYZ',cam.rotation_euler);cam.data.lens=ln;cam.data.dof.use_dof=fs is not None
    if fs:cam.data.dof.aperture_fstop=fs;cam.data.dof.focus_distance=((V(foco) if foco else al)-p).length
# ---------------------------------------------------------------- chifre feito por conta: curva, corte ao meio, miolo escuro
C_FORA,C_DENTRO,C_MIOLO=(.115,.082,.058),(.60,.36,.15),(.045,.022,.012)
class Chifre:
    def __init__(k,L=1.,R=.19,curva=.42,meia=False,s0=0,s1=1,tampa=None,N=170,M=112):
        k.L,k.R,k.cv,k.meia,k.N,k.M=L,R,curva,meia,N,M;k.s=s0+(s1-s0)*(1-(1-np.linspace(0,1,N))**1.6);k.ph=np.linspace(0,np.pi if meia else 2*np.pi,M,endpoint=meia);k.uc=np.linspace(-1,1,60);k.tampa=tampa
        q=[];Q=M if not meia else M-1
        for i in range(N-1):
            for j in range(Q):q.append((i*M+j,(i+1)*M+j,(i+1)*M+(j+1)%M,i*M+(j+1)%M))
        nb=len(q);o=N*M
        if meia:
            m=len(k.uc);q+=[(o+i*m+j,o+i*m+j+1,o+(i+1)*m+j+1,o+(i+1)*m+j) for i in range(N-1) for j in range(m-1)]
        if tampa is not None:
            k.rr=np.linspace(0,1,40);m=40;q+=[(o+i*M+j,o+i*M+(j+1)%M,o+(i+1)*M+(j+1)%M,o+(i+1)*M+j) for i in range(m-1) for j in range(M)]
        P,uv,nu,co=k.geo(0);k.me=bpy.data.meshes.new('chifre');k.me.from_pydata(P.tolist(),[],q);k.me.polygons.foreach_set('use_smooth',[a<nb for a in range(len(q))])
        k.me.attributes.new('uvq','FLOAT_VECTOR','POINT');k.me.attributes.new('nuc','FLOAT','POINT');k.me.attributes.new('corte','FLOAT','POINT');k.o=obj('chifre',k.me);k.muda(0);k.me.materials.append(mat_chifre())
    def raio(k,s,w):
        f=.72*(1-s)**.72+.28*(1-s)**4;b=(1-.20*s)*np.sqrt(np.clip(1-s**12,0,1));return k.R*np.maximum(f*(1-w)+b*w,1e-4)
    def nuc(k,s):return k.raio(s,0)*(.40+.50*s**4)
    def centro(k,s):return np.stack([k.cv*k.L*s**2*.8,0*s,k.L*s*(1-.14*s)],-1)
    def eixo(k,s):t=np.stack([2*k.cv*k.L*s*.8,0*s,k.L*(1-.28*s)],-1);t/=np.linalg.norm(t,axis=-1,keepdims=True);return t,np.stack([t[...,2],0*s,-t[...,0]],-1)
    def geo(k,w):
        s=k.s;c=k.centro(s);t,n=k.eixo(s);r=k.raio(s,w);b=np.array([0,1.,0]);ph=k.ph
        g1=np.sin(ph*5+1.3)*.4+np.sin(ph*13+.4)*.35+np.sin(ph*31+2.1)*.25;fr=np.exp(-s*26)[:,None]*g1[None];S_=s[:,None];p_=ph[None];rug=1+(.010*np.sin(p_*17+1+2.2*np.sin(S_*4))+.007*np.sin(p_*41+3*np.sin(S_*7)))*(1-S_)+.0055*(np.sin(S_*61+1.4*np.sin(S_*23)+.7*np.sin(p_*3))+.6*np.sin(S_*137+1.1*np.sin(p_*2)))*(1-S_)**2+.018*fr
        P=c[:,None]+(r[:,None]*rug)[...,None]*(np.cos(ph)[None,:,None]*n[:,None]+np.sin(ph)[None,:,None]*b)-(k.R*.075*fr)[...,None]*t[:,None];A=[P.reshape(-1,3)];U=[np.stack([np.broadcast_to(ph/6.2832,P.shape[:2]),np.broadcast_to(s[:,None],P.shape[:2]),0*P[...,0]],-1).reshape(-1,3)];Nn=[np.zeros(P.shape[0]*P.shape[1])];Co=[np.zeros(P.shape[0]*P.shape[1])]
        if k.meia:
            u=k.uc;P=c[:,None]+(r[:,None]*u[None])[...,None]*n[:,None];A.append(P.reshape(-1,3));x=r[:,None]*u[None]/k.R;U.append(np.stack([x,np.broadcast_to(s[:,None],x.shape),0*x],-1).reshape(-1,3));Nn.append(np.clip((k.nuc(s)[:,None]/k.R-np.abs(x))/.05+.5,0,1).ravel());Co.append(np.ones(x.size))
        if k.tampa is not None:
            i=k.tampa;sc=s[i];x=k.rr[:,None]*np.cos(ph)[None];y=k.rr[:,None]*np.sin(ph)[None];P=c[i]+r[i]*rug[i][None,:,None]*(x[...,None]*n[i]+y[...,None]*b);A.append(P.reshape(-1,3));U.append(np.stack([x,y,0*x+5],-1).reshape(-1,3));Nn.append(np.clip((k.nuc(sc)/r[i]-np.hypot(x,y))/.10+.5,0,1).ravel());Co.append(np.ones(x.size))
        return np.concatenate(A).astype('f'),np.concatenate(U).astype('f'),np.concatenate(Nn).astype('f'),np.concatenate(Co).astype('f')
    def muda(k,w):
        P,U,N,C=k.geo(w);k.me.vertices.foreach_set('co',P.ravel());a=k.me.attributes;a['uvq'].data.foreach_set('vector',U.ravel());a['nuc'].data.foreach_set('value',N);a['corte'].data.foreach_set('value',C);k.me.update()
def mth(nt,op,a,b):
    n=no(nt,'ShaderNodeMath',operation=op)
    for i,v in enumerate((a,b)):
        if hasattr(v,'node'):nt.links.new(v,n.inputs[i])
        else:n.inputs[i].default_value=v
    return n.outputs[0]
def mult(nt,a,b,f=1):
    x=no(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');q=[i for i in x.inputs if i.type=='RGBA'];x.inputs[0].default_value=f;nt.links.new(a,q[0]);nt.links.new(b,q[1]);return [o for o in x.outputs if o.type=='RGBA'][0]
def mat_chifre():
    m=mat('chifre',rug=.42);nt=m.node_tree;b=nt.nodes['Principled BSDF'];A=lambda n:no(nt,'ShaderNodeAttribute',attribute_name=n)
    uv=A('uvq');nu=A('nuc');co=A('corte');sx=no(nt,'ShaderNodeSeparateXYZ');nt.links.new(uv.outputs['Vector'],sx.inputs[0])
    mp=no(nt,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(70,3.2,1);nt.links.new(uv.outputs['Vector'],mp.inputs[0]);fb=no(nt,'ShaderNodeTexNoise');fb.inputs['Scale'].default_value=1;fb.inputs['Detail'].default_value=5;nt.links.new(mp.outputs[0],fb.inputs['Vector'])
    gr=no(nt,'ShaderNodeTexNoise');gr.inputs['Scale'].default_value=5;gr.inputs['Detail'].default_value=6;tc=no(nt,'ShaderNodeTexCoord');nt.links.new(tc.outputs['Object'],gr.inputs['Vector'])
    # por fora: fibras de queratina (coladas ao redor do chifre, sem emenda), rachaduras finas, poeira na base, fosco
    an=no(nt,'ShaderNodeMath',operation='MULTIPLY');an.inputs[1].default_value=2*math.pi;nt.links.new(sx.outputs[0],an.inputs[0]);cs=no(nt,'ShaderNodeMath',operation='COSINE');sn=no(nt,'ShaderNodeMath',operation='SINE');nt.links.new(an.outputs[0],cs.inputs[0]);nt.links.new(an.outputs[0],sn.inputs[0]);cc=no(nt,'ShaderNodeCombineXYZ');nt.links.new(cs.outputs[0],cc.inputs[0]);nt.links.new(sn.outputs[0],cc.inputs[1]);nt.links.new(sx.outputs[1],cc.inputs[2])
    def fibra(r,z,d,ru=.6):
        q=no(nt,'ShaderNodeMapping');q.inputs['Scale'].default_value=(r,r,z);nt.links.new(cc.outputs[0],q.inputs[0]);n=no(nt,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=ru;nt.links.new(q.outputs[0],n.inputs['Vector']);return n.outputs[0]
    f1,f2,f3=fibra(15,2.6,6),fibra(48,5,5),fibra(6.5,1.5,5);ra=rampa(nt,f3,(.455,(1,1,1)),(.487,(.10,.10,.10)),(.497,(.10,.10,.10)),(.53,(1,1,1)));mu=lambda a,b,f=1:mult(nt,a,b,f)
    cor=rampa(nt,f1,(.30,(.085,.063,.047)),(.47,(.205,.157,.115)),(.60,(.33,.26,.185)),(.76,(.47,.38,.27)));cor=mu(cor,rampa(nt,f2,(.32,(.50,.48,.46)),(.66,(1.28,1.26,1.22))),.9);cor=mu(cor,ra,.75)
    cor=mu(cor,rampa(nt,sx.outputs[1],(.45,(1,1,1)),(1,(.50,.44,.40))));po=no(nt,'ShaderNodeMath',operation='MULTIPLY');nt.links.new(rampa(nt,gr.outputs[0],(.40,(0,0,0)),(.66,(.55,.55,.55))),po.inputs[0]);nt.links.new(rampa(nt,sx.outputs[1],(0,(1,1,1)),(.45,(.12,.12,.12))),po.inputs[1]);fora=mix(nt,po.outputs[0],cor,(.33,.235,.155))
    al=mu(mix(nt,.42,f1,f2),ra,.6)
    fi=rampa(nt,fb.outputs[0],(.30,(.34,.18,.07)),(.55,C_DENTRO),(.75,(.86,.60,.30)));mi=mix(nt,fb.outputs[0],C_MIOLO,(.17,.085,.045))
    # corte de través (z do uvq = 5): bolinhas = tubinhos
    vo=no(nt,'ShaderNodeTexVoronoi',voronoi_dimensions='2D');vo.inputs['Scale'].default_value=20;vo.inputs['Randomness'].default_value=.55;nt.links.new(uv.outputs['Vector'],vo.inputs['Vector']);bo=rampa(nt,vo.outputs['Distance'],(.09,(.10,.04,.012)),(.17,(.62,.36,.13)),(.42,(.52,.28,.10)),(.58,(.15,.065,.02)));eh=no(nt,'ShaderNodeMath',operation='GREATER_THAN');eh.inputs[1].default_value=2;nt.links.new(sx.outputs[2],eh.inputs[0])
    dm=no(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');q=[i for i in dm.inputs if i.type=='RGBA'];dm.inputs[0].default_value=1;nt.links.new(bo,q[0]);nt.links.new(rampa(nt,nu.outputs['Fac'],(0,(1,1,1)),(1,(.34,.26,.22))),q[1])
    dentro=mix(nt,eh.outputs[0],mix(nt,nu.outputs['Fac'],fi,mi),[o for o in dm.outputs if o.type=='RGBA'][0])
    nt.links.new(mix(nt,co.outputs['Fac'],fora,dentro),b.inputs['Base Color']);bp=no(nt,'ShaderNodeBump');sf=no(nt,'ShaderNodeMath',operation='MULTIPLY_ADD');sf.inputs[1].default_value=-.45;sf.inputs[2].default_value=.45;nt.links.new(eh.outputs[0],sf.inputs[0]);st=no(nt,'ShaderNodeMix');nt.links.new(co.outputs['Fac'],st.inputs[0]);st.inputs[2].default_value=.95;nt.links.new(sf.outputs[0],st.inputs[3]);nt.links.new(st.outputs[0],bp.inputs['Strength']);bp.inputs['Distance'].default_value=.012;nt.links.new(mix(nt,co.outputs['Fac'],al,fb.outputs[0]),bp.inputs['Height'])
    rg=no(nt,'ShaderNodeMix');nt.links.new(co.outputs['Fac'],rg.inputs[0]);rg.inputs[2].default_value=.72;rg.inputs[3].default_value=.42;nt.links.new(rg.outputs[0],b.inputs['Roughness']);cw=no(nt,'ShaderNodeMath',operation='MULTIPLY');cw.inputs[1].default_value=.18;nt.links.new(co.outputs['Fac'],cw.inputs[0]);nt.links.new(cw.outputs[0],b.inputs['Coat Weight']);nt.links.new(bp.outputs[0],b.inputs['Normal'])
    b.inputs['Coat Roughness'].default_value=.25;m['brilho']=1;return m
def pecas(*n):
    with bpy.data.libraries.load(D+'pecas.blend') as (a,b):b.meshes=list(n)
    return b.meshes
def osso(me):
    m=mat('osso',(.62,.52,.38),.62,Subsurface_Weight=.12);m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(.02,.012,.006);nt=m.node_tree;b=nt.nodes['Principled BSDF'];tc=no(nt,'ShaderNodeTexCoord');a=no(nt,'ShaderNodeTexNoise');a.inputs['Scale'].default_value=7;a.inputs['Detail'].default_value=9;nt.links.new(tc.outputs['Object'],a.inputs['Vector']);ge=no(nt,'ShaderNodeNewGeometry')
    c=mix(nt,rampa(nt,ge.outputs['Pointiness'],(.44,(1,1,1)),(.50,(0,0,0))),rampa(nt,a.outputs[0],(.3,(.50,.38,.24)),(.6,(.74,.65,.50)),(.8,(.84,.77,.64))),(.20,.12,.065));nt.links.new(c,b.inputs['Base Color']);f=no(nt,'ShaderNodeTexNoise');f.inputs['Scale'].default_value=90;f.inputs['Detail'].default_value=6;nt.links.new(tc.outputs['Object'],f.inputs['Vector']);bp=no(nt,'ShaderNodeBump');bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.004;nt.links.new(f.outputs[0],bp.inputs['Height']);nt.links.new(bp.outputs[0],b.inputs['Normal']);me.materials.clear();me.materials.append(m)
PT={}   # pontos dos rótulos: nome -> função(quadro) que devolve a posição 3D
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tec_cenas.py')).read())
r=s.render;r.engine='CYCLES';c=s.cycles;c.samples=AM;c.use_adaptive_sampling=True;c.adaptive_threshold=.02;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=5;c.transparent_max_bounces=16;c.sample_clamp_indirect=4;c.caustics_reflective=c.caustics_refractive=False
r.film_transparent=True;r.threads_mode='FIXED';r.threads=TH;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=ESC;r.fps=FPS;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.use_persistent_data=True
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.35
from bpy_extras.object_utils import world_to_camera_view as wcv
os.makedirs(SAI,exist_ok=True)
def ponto(f):
    quadro(f);bpy.context.view_layer.update();o={}
    for n,p in PT.items():q=wcv(s,cam,V(p(f)));o[n]=(round(q.x*1080,1),round((1-q.y)*1920,1))
    return o
json.dump([ponto(f) for f in range(NF)],open(f'{SAI}/{T}.json','w'))
if QS!='-':
    a,_,b=QS.partition('-');L=[int(x) for x in QS.split(',')] if ',' in QS else range(int(a),int(b or a)+1)
    for f in L:
        p=f'{SAI}/{T}{f:04d}.png'
        if os.path.exists(p):continue
        t=time.time();quadro(f);r.filepath=p;bpy.ops.render.render(write_still=True);print('quadro',T,f,round(time.time()-t,1),'s',flush=True)
