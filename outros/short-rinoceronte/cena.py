"""Rinoceronte na savana, vertical, 30 quadros por segundo (Blender/Cycles, só processador).
uso: python -I cena.py TOMADA quadros|a-b SAIDA [escala%] [amostras] [threads]   TOMADA = 1 (vem para a câmera), 2 (de lado, patas), 3 (close do chifre e do olho), 4 (vai embora)
Precisa antes de ../teste-3d-rinoceronte/baixa.py e prepara.py (arvore, rino, ceu)."""
import bpy,sys,math,random,time,os
import numpy as np
from mathutils import Vector as V,Matrix,noise
T,QS,SAI=sys.argv[1:4];ESC=int(sys.argv[4]) if len(sys.argv)>4 else 100;AM=int(sys.argv[5]) if len(sys.argv)>5 else 32;TH=int(sys.argv[6]) if len(sys.argv)>6 else 4
T0=time.time()
def marca(n):print('etapa',n,round(time.time()-T0,1),'s',flush=True)
PH='/dev/shm/ob/ph/';random.seed(7);rng=np.random.default_rng(7);FPS=30;K=24/FPS;ESCALA=1.42;PASSO=.0310*ESCALA*K;NF={'1':120,'2':130,'3':150,'4':225}[T]
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;col=s.collection
FOG=(.50,.35,.24)   # cor da bruma dourada
SOL=V((math.cos(math.radians(-37)),math.sin(math.radians(-37)),0))
def no(nt,tp,**k):
    n=nt.nodes.new(tp)
    for a,b in k.items():setattr(n,a,b)
    return n
def bruma(m,dist=190,forca=.8):
    """mistura a cor da bruma pela distância da câmera (perspectiva aérea sem custo de volume)"""
    nt=m.node_tree;out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output);l=out.inputs[0].links
    if not l:return
    sh=l[0].from_socket;cd=no(nt,'ShaderNodeCameraData');a=no(nt,'ShaderNodeMath',operation='DIVIDE');a.inputs[1].default_value=-dist;nt.links.new(cd.outputs['View Distance'],a.inputs[0])
    e=no(nt,'ShaderNodeMath',operation='EXPONENT');nt.links.new(a.outputs[0],e.inputs[0]);u=no(nt,'ShaderNodeMath',operation='SUBTRACT');u.inputs[0].default_value=1;nt.links.new(e.outputs[0],u.inputs[1])
    lp=no(nt,'ShaderNodeLightPath');q=no(nt,'ShaderNodeMath',operation='MULTIPLY');nt.links.new(u.outputs[0],q.inputs[0]);nt.links.new(lp.outputs['Is Camera Ray'],q.inputs[1])
    em=no(nt,'ShaderNodeEmission');em.inputs[0].default_value=(*FOG,1);em.inputs[1].default_value=forca;mx=no(nt,'ShaderNodeMixShader');nt.links.new(q.outputs[0],mx.inputs[0]);nt.links.new(sh,mx.inputs[1]);nt.links.new(em.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],out.inputs[0])
# ---------------------------------------------------------------- céu e sol
w=bpy.data.worlds.new('ceu');s.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];env=no(nt,'ShaderNodeTexEnvironment');env.image=bpy.data.images.load(PH+'ceu8k.hdr')
hs=no(nt,'ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=1.25;mt=no(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');mt.inputs['Factor'].default_value=1;mt.inputs['B'].default_value=(1.06,.93,.78,1) if 'B' in mt.inputs else (1,1,1,1)
nt.links.new(env.outputs[0],hs.inputs['Color']);sa=[i for i in mt.inputs if i.type=='RGBA'];sa[1].default_value=(1.08,.92,.76,1);nt.links.new(hs.outputs[0],sa[0]);nt.links.new([o for o in mt.outputs if o.type=='RGBA'][0],bg.inputs[0]);bg.inputs[1].default_value=.55;w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=512
sol=bpy.data.objects.new('sol',bpy.data.lights.new('sol','SUN'));col.objects.link(sol);sol.data.energy=11;sol.data.angle=math.radians(1.3);sol.data.color=(1,.66,.38)
sol.rotation_euler=(-(SOL*math.cos(math.radians(21))+V((0,0,math.sin(math.radians(21)))))).to_track_quat('-Z','Y').to_euler()
# ---------------------------------------------------------------- rinoceronte
bpy.ops.import_scene.gltf(filepath='/dev/shm/ob/glb/32abc12d.glb')
for o in list(s.objects):
    if o.name.startswith('Icosphere'):bpy.data.objects.remove(o)
arm=next(o for o in s.objects if o.type=='ARMATURE');rin=next(o for o in s.objects if o.name=='Object_87');raiz=bpy.data.objects['Sketchfab_model']
ac=arm.animation_data.action
def curvas(ac):
    for la in ac.layers:
        for st in la.strips:
            for cb in st.channelbags:yield from cb.fcurves
FASE={'1':6,'2':20,'3':20,'4':0}[T];exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'passo.py')).read())
anda=bpy.data.objects.new('anda',None);col.objects.link(anda);raiz.parent=anda;anda.scale=(ESCALA,)*3
m=rin.data.materials[0]
with bpy.data.libraries.load(PH+'rino.blend') as (de,pa):pa.meshes=['rino_liso']
ng=[g.name for g in rin.vertex_groups];rin.data=pa.meshes[0];rin.data.materials.append(m);assert [g.name for g in rin.vertex_groups]==ng;nt=m.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');m.surface_render_method='DITHERED';respira(rin)
for l in list(bs.inputs['Alpha'].links):nt.links.remove(l)
bs.inputs['Alpha'].default_value=1
tc=no(nt,'ShaderNodeTexCoord');mp=no(nt,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(.75,2.65,1.12);nt.links.new(tc.outputs['Generated'],mp.inputs[0])
# rachaduras finas da pele: presas ao corpo, não escorregam com o movimento
nz=no(nt,'ShaderNodeTexNoise');nz.inputs['Scale'].default_value=9;nt.links.new(mp.outputs[0],nz.inputs['Vector'])
ds=no(nt,'ShaderNodeVectorMath',operation='SCALE');ds.inputs['Scale'].default_value=.05;nt.links.new(nz.outputs['Color'],ds.inputs[0]);ad=no(nt,'ShaderNodeVectorMath',operation='ADD');nt.links.new(mp.outputs[0],ad.inputs[0]);nt.links.new(ds.outputs[0],ad.inputs[1])
v1=no(nt,'ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE');v1.inputs['Scale'].default_value=62;v2=no(nt,'ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE');v2.inputs['Scale'].default_value=150
for v in(v1,v2):nt.links.new(ad.outputs[0],v.inputs['Vector'])
r1=no(nt,'ShaderNodeMapRange');r1.inputs[2].default_value=.12;nt.links.new(v1.outputs[0],r1.inputs[0]);r2=no(nt,'ShaderNodeMapRange');r2.inputs[2].default_value=.16;nt.links.new(v2.outputs[0],r2.inputs[0])
so=no(nt,'ShaderNodeMath',operation='MULTIPLY_ADD');so.inputs[1].default_value=.5;nt.links.new(r2.outputs[0],so.inputs[0]);nt.links.new(r1.outputs[0],so.inputs[2])
hc=no(nt,'ShaderNodeAttribute',attribute_name='chifre');m5=no(nt,'ShaderNodeMapping');m5.inputs['Scale'].default_value=(70,7,7);nt.links.new(tc.outputs['Generated'],m5.inputs[0]);fb=no(nt,'ShaderNodeTexNoise');fb.inputs['Scale'].default_value=1;fb.inputs['Detail'].default_value=4;nt.links.new(m5.outputs[0],fb.inputs['Vector'])
fx=no(nt,'ShaderNodeMix',data_type='FLOAT');qf=[i for i in fx.inputs if i.type=='VALUE'];nt.links.new(hc.outputs['Fac'],qf[0]);nt.links.new(so.outputs[0],qf[1]);nt.links.new(fb.outputs[0],qf[2]);so=fx
bp=no(nt,'ShaderNodeBump');bp.inputs['Strength'].default_value=.32;bp.inputs['Distance'].default_value=.006;nt.links.new(next(o for o in so.outputs if o.type=='VALUE'),bp.inputs['Height'])
nm=next(n for n in nt.nodes if n.type=='NORMAL_MAP');nm.inputs['Strength'].default_value=1.35;nt.links.new(nm.outputs[0],bp.inputs['Normal']);nt.links.new(bp.outputs[0],bs.inputs['Normal'])
# poeira vermelha nas pernas e barriga + cor um pouco mais cinza no corpo
l=bs.inputs['Base Color'].links[0].from_socket;sx=no(nt,'ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Generated'],sx.inputs[0]);mr=no(nt,'ShaderNodeMapRange');mr.inputs[1].default_value=.42;mr.inputs[2].default_value=.0;mr.inputs[4].default_value=.62;nt.links.new(sx.outputs['Z'],mr.inputs[0])
h2=no(nt,'ShaderNodeHueSaturation');h2.inputs['Saturation'].default_value=.72;h2.inputs['Value'].default_value=.74;nt.links.new(l,h2.inputs['Color'])
mu=no(nt,'ShaderNodeMath',operation='MULTIPLY');n3=no(nt,'ShaderNodeTexNoise');n3.inputs['Scale'].default_value=5;n3.inputs['Detail'].default_value=6;nt.links.new(mp.outputs[0],n3.inputs['Vector']);r3=no(nt,'ShaderNodeMapRange');r3.inputs[1].default_value=.35;r3.inputs[2].default_value=.65;nt.links.new(n3.outputs[0],r3.inputs[0]);nt.links.new(mr.outputs[0],mu.inputs[0]);nt.links.new(r3.outputs[0],mu.inputs[1])
mc=no(nt,'ShaderNodeMix',data_type='RGBA');q=[i for i in mc.inputs if i.type=='RGBA'];mc.inputs[0].default_value=0;nt.links.new(mu.outputs[0],mc.inputs[0]);nt.links.new(h2.outputs[0],q[0]);q[1].default_value=(.34,.17,.085,1);nt.links.new([o for o in mc.outputs if o.type=='RGBA'][0],bs.inputs['Base Color'])
for k in list(bs.inputs['Roughness'].links):nt.links.remove(k)
ao=no(nt,'ShaderNodeAttribute',attribute_name='olho');ro=no(nt,'ShaderNodeMapRange');ro.inputs[1].default_value=.4;ro.inputs[2].default_value=.7;ro.inputs[3].default_value=.68;ro.inputs[4].default_value=.06;nt.links.new(ao.outputs['Fac'],ro.inputs[0]);nt.links.new(ro.outputs[0],bs.inputs['Roughness'])
ks=no(nt,'ShaderNodeMapRange');ks.inputs[3].default_value=.32;ks.inputs[4].default_value=0;nt.links.new(ao.outputs['Fac'],ks.inputs[0]);nt.links.new(ks.outputs[0],bp.inputs['Strength']);ks=no(nt,'ShaderNodeMapRange');ks.inputs[3].default_value=1.35;ks.inputs[4].default_value=0;nt.links.new(ao.outputs['Fac'],ks.inputs[0]);nt.links.new(ks.outputs[0],nm.inputs['Strength'])
l=bs.inputs['Base Color'].links[0].from_socket;mc=no(nt,'ShaderNodeMix',data_type='RGBA');q=[i for i in mc.inputs if i.type=='RGBA'];nt.links.new(ao.outputs['Fac'],mc.inputs[0]);nt.links.new(l,q[0]);q[1].default_value=(.030,.014,.007,1);nt.links.new([o for o in mc.outputs if o.type=='RGBA'][0],bs.inputs['Base Color'])
for k in list(bs.inputs['Metallic'].links):nt.links.remove(k)
bs.inputs['Metallic'].default_value=0
OLHO=(ao,bs);MR=m
marca('rinoceronte')
# ---------------------------------------------------------------- caminho, câmera
RUMO={'1':V((.30,.95,0)).normalized(),'2':V((.80,.60,0)).normalized(),'3':V((.80,.60,0)).normalized(),'4':V((.70,-.71,0)).normalized()}[T]   # para onde ele anda
INI={'1':V((-.9,-2.6,0)),'2':V((0,0,0)),'3':V((0,0,0)),'4':V((0,0,0))}[T]
ang=math.atan2(RUMO.y,RUMO.x)+math.pi/2    # o modelo olha para -Y
def alt(x,y):return .10*noise.noise(V((x*.09,y*.09,3)))+.02*noise.noise(V((x*.6,y*.6,9)))
def pos(f):return INI+RUMO*PASSO*f
def trilha(x,y):   # distância até a linha por onde ele anda
    d=V((x,y,0))-INI;return abs(d.x*RUMO.y-d.y*RUMO.x)
# pontinho de luz no olho: reflexo do céu numa direção fixa de cada lado da cabeça
nt=MR.node_tree;ge=no(nt,'ShaderNodeNewGeometry');gl=[]
for l in(1,-1):
    g=(V((-RUMO.y*l,RUMO.x*l,0))+RUMO*(.16 if T!='3' else .10)+V((0,0,.30 if T!='3' else .06))).normalized();dt=no(nt,'ShaderNodeVectorMath',operation='DOT_PRODUCT');dt.inputs[1].default_value=g;nt.links.new(ge.outputs['Normal'],dt.inputs[0]);k=no(nt,'ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');k.inputs[1].default_value=.978;k.inputs[2].default_value=.992;nt.links.new(dt.outputs['Value'],k.inputs[0]);gl.append(k)
k=no(nt,'ShaderNodeMath',operation='ADD');nt.links.new(gl[0].outputs[0],k.inputs[0]);nt.links.new(gl[1].outputs[0],k.inputs[1]);k2=no(nt,'ShaderNodeMath',operation='MULTIPLY');nt.links.new(k.outputs[0],k2.inputs[0]);nt.links.new(OLHO[0].outputs['Fac'],k2.inputs[1])
OLHO[1].inputs['Emission Color'].default_value=(1,.86,.68,1);nt.links.new(k2.outputs[0],OLHO[1].inputs['Emission Strength']);bruma(MR)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));col.objects.link(cam);s.camera=cam;cam.data.dof.use_dof=True;cam.data.clip_end=600;cam.data.clip_start=.05
def liso(f):u=min(1,max(0,f/(NF-1)));return u+(u*u*u*(u*(u*6-15)+10)-u)*.7   # começa e termina devagar, sem degrau
def treme(f,k):f*=K;return V((noise.noise(V((f*.035,k,0))),noise.noise(V((f*.035,k,5))),noise.noise(V((f*.035,k,9)))))
def camera(f):
    p=pos(f)
    u=liso(f);h=p+RUMO*1.75
    if T=='1':c=V((1.7,6.6,.45)).lerp(V((2.75,4.35,.42)),u);al=(p+RUMO*.9+V((0,0,.92))).lerp(p+RUMO*2.0+V((0,0,.98)),u);ln=46;fs=4.5;foco=p+RUMO*1.6+V((0,0,1.0))
    elif T=='2':c=p+RUMO*(.9+.9*u)+V((.25,3.1+.5*u,.30+.40*u));al=p+RUMO*(.95+1.0*u)+V((0,0,.42+.46*u));ln=40;fs=4.5;foco=p+RUMO*(.8+.9*u)+V((0,.35,.6))
    elif T=='3':c=h+V((.95-.35*u,4.2-.5*u,1.08));al=h+V((0,0,1.0))+RUMO*.20;ln=80;fs=3.5;foco=h+V((0,.25,1.0))
    else:c=INI-RUMO*(4.6-.8*u)+V((RUMO.y,-RUMO.x,0))*(-1.5+.3*u)+V((0,0,.62+.5*u));al=p+RUMO*.2+V((0,0,.95+.15*u));ln=46;fs=6;foco=p+V((0,0,1.0))
    c=c+treme(f,1)*.03;al=al+treme(f,2)*.03;cam.location=c;cam.rotation_euler=(al-c).to_track_quat('-Z','Y').to_euler('XYZ',cam.rotation_euler);cam.data.lens=ln;cam.data.dof.aperture_fstop=fs;cam.data.dof.focus_distance=(foco-c).length
# ---------------------------------------------------------------- chão
N=260;L=150;u=np.linspace(-1,1,N);u=np.sign(u)*np.abs(u)**2.1*L;vs=[(x,y,alt(x,y)-.25*max(0,.55-0)*0) for y in u for x in u]
# a trilha fica nivelada: as patas tocam z=0
def nivel(x,y,z):
    k=min(1,max(0,(trilha(x,y)-.9)/2.2));return z*k
vs=[(x,y,nivel(x,y,z)) for x,y,z in vs];fc=[(j*N+i,j*N+i+1,(j+1)*N+i+1,(j+1)*N+i) for j in range(N-1) for i in range(N-1)]
me=bpy.data.meshes.new('chao');me.from_pydata(vs,[],fc);me.polygons.foreach_set('use_smooth',[True]*len(fc));ch=bpy.data.objects.new('chao',me);col.objects.link(ch)
m=bpy.data.materials.new('chao');m.use_nodes=True;nt=m.node_tree;bs=nt.nodes['Principled BSDF'];me.materials.append(m)
gc=no(nt,'ShaderNodeTexCoord');cores=[];alts=[]
for a,e,r in(('dry_ground_rocks',.30,.0),('gravelly_sand',.43,.7)):
    mp=no(nt,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(e,)*3;mp.inputs['Rotation'].default_value=(0,0,r);nt.links.new(gc.outputs['Object'],mp.inputs[0]);t={}
    for k in('Diffuse','nor_gl','Rough','Displacement'):
        f=PH+a+'/'+k+'.jpg'
        if os.path.exists(f):
            t[k]=no(nt,'ShaderNodeTexImage');t[k].image=bpy.data.images.load(f);nt.links.new(mp.outputs[0],t[k].inputs[0])
            if k!='Diffuse':t[k].image.colorspace_settings.name='Non-Color'
    cores.append(t)
nn=no(nt,'ShaderNodeTexNoise');nn.inputs['Scale'].default_value=.55;nn.inputs['Detail'].default_value=7;nt.links.new(gc.outputs['Object'],nn.inputs['Vector']);mr=no(nt,'ShaderNodeMapRange');mr.inputs[1].default_value=.42;mr.inputs[2].default_value=.58;nt.links.new(nn.outputs[0],mr.inputs[0])
def mistura(a,b,tp):
    x=no(nt,'ShaderNodeMix',data_type=tp);q=[i for i in x.inputs if i.type==('RGBA' if tp=='RGBA' else 'VALUE')];q=q if tp=='RGBA' else q[1:];nt.links.new(mr.outputs[0],x.inputs[0]);nt.links.new(a,q[0]);nt.links.new(b,q[1]);return next(o for o in x.outputs if o.type==('RGBA' if tp=='RGBA' else 'VALUE'))
c=mistura(cores[0]['Diffuse'].outputs[0],cores[1]['Diffuse'].outputs[0],'RGBA');hs=no(nt,'ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=1.0;hs.inputs['Value'].default_value=.78;nt.links.new(c,hs.inputs['Color']);nt.links.new(hs.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.95
d=mistura(cores[0]['Displacement'].outputs[0],cores[1]['Displacement'].outputs[0],'RGBA');b=no(nt,'ShaderNodeBump');b.inputs['Strength'].default_value=.9;b.inputs['Distance'].default_value=.05;nt.links.new(d,b.inputs['Height']);nt.links.new(b.outputs[0],bs.inputs['Normal']);bruma(m)
marca('chao')
# ---------------------------------------------------------------- capim dourado (tufos feitos por conta, com vento)
def mat_capim(nome,base,ponta):
    m=bpy.data.materials.new(nome);m.use_nodes=True;nt=m.node_tree;nt.nodes.remove(nt.nodes['Principled BSDF']);out=nt.nodes['Material Output']
    uv=no(nt,'ShaderNodeUVMap');sx=no(nt,'ShaderNodeSeparateXYZ');nt.links.new(uv.outputs[0],sx.inputs[0]);rp=no(nt,'ShaderNodeValToRGB');rp.color_ramp.elements[0].color=(*base,1);rp.color_ramp.elements[1].color=(*ponta,1);rp.color_ramp.elements[1].position=.75;nt.links.new(sx.outputs['Y'],rp.inputs[0])
    oi=no(nt,'ShaderNodeObjectInfo');h=no(nt,'ShaderNodeHueSaturation');a=no(nt,'ShaderNodeMapRange');a.inputs[3].default_value=.68;a.inputs[4].default_value=1.25;nt.links.new(oi.outputs['Random'],a.inputs[0]);nt.links.new(a.outputs[0],h.inputs['Value']);nt.links.new(rp.outputs[0],h.inputs['Color'])
    df=no(nt,'ShaderNodeBsdfDiffuse');tr=no(nt,'ShaderNodeBsdfTranslucent');mx=no(nt,'ShaderNodeMixShader');mx.inputs[0].default_value=.45;nt.links.new(h.outputs[0],df.inputs[0]);nt.links.new(h.outputs[0],tr.inputs[0]);nt.links.new(df.outputs[0],mx.inputs[1]);nt.links.new(tr.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],out.inputs[0]);bruma(m);return m
MC=[mat_capim('capim1',(.13,.085,.045),(.52,.38,.19)),mat_capim('capim2',(.14,.08,.05),(.50,.32,.17))]
class Tufo:
    """n folhas curvas; vento = curvatura extra que varia no tempo"""
    def __init__(k,n,hmin,hmax,raio,larg,espalha,semente,mat,espiga=0):
        g=np.random.default_rng(semente);S=6;k.S=S;k.n=n;k.a=g.uniform(0,2*np.pi,n);k.r=raio*np.sqrt(g.random(n));k.h=g.uniform(hmin,hmax,n);k.cv=np.abs(g.normal(espalha,espalha*.5,n));k.w=larg*g.uniform(.6,1.3,n);k.fa=g.uniform(0,.8,n);k.t=np.linspace(0,1,S);k.gir=g.uniform(0,np.pi,n);k.sem=semente;k.esp=g.random(n)<espiga
        fc=[(2*S*i+2*j,2*S*i+2*j+1,2*S*i+2*j+3,2*S*i+2*j+2) for i in range(n) for j in range(S-1)];k.me=bpy.data.meshes.new('tufo');k.me.from_pydata(k.geo(0).tolist(),[],fc);ul=k.me.uv_layers.new(name='UVMap');vi=np.empty(len(fc)*4,'i');k.me.loops.foreach_get('vertex_index',vi);ul.data.foreach_set('uv',np.stack([vi%2,(vi//2%S)/(S-1)],1).astype('f').ravel());k.me.materials.append(mat)
    def geo(k,f):
        t=k.t[None];v=.10*np.sin(f*.085+k.sem*1.7+k.fa)[:,None]+.045*np.sin(f*.21+k.sem*.9+k.fa*2)[:,None]+.06
        ang=k.cv[:,None]*t**1.4*1.5;ho=np.sin(ang)*t;z=np.cos(ang*.75)*t;dx=np.cos(k.a)[:,None];dy=np.sin(k.a)[:,None]
        x=k.r[:,None]*dx+k.h[:,None]*(ho*dx+v*t**2);y=k.r[:,None]*dy+k.h[:,None]*(ho*dy+v*.35*t**2);z=k.h[:,None]*z
        l=k.w[:,None]*(1-t)**.6+.0004;l=np.where(k.esp[:,None]&(t>.72),k.w[:,None]*2.4*np.sin((t-.72)/.28*np.pi).clip(.1),l)
        gx=np.cos(k.gir)[:,None]*l;gy=np.sin(k.gir)[:,None]*l
        return np.stack([np.stack([x-gx,y-gy,z],2),np.stack([x+gx,y+gy,z],2)],2).reshape(-1,3).astype('f')
    def vento(k,f):k.me.vertices.foreach_set('co',k.geo(f).ravel());k.me.update()
ALTO=[Tufo(230,.35,1.12,.19,.0031,.40,i,MC[i%2],.35) for i in range(8)];MED=[Tufo(150,.10,.44,.15,.0028,.70,20+i,MC[i%2],.15) for i in range(8)];BAI=[Tufo(60,.05,.17,.07,.0026,.9,40+i,MC[i%2]) for i in range(5)]
# de longe: menos folhas e mais largas (mesma cobertura), para nenhuma ficar mais fina que um ponto da tela e piscar
LG='fino' not in os.environ.get('CORTA','')
ALTO2=[Tufo(110,.35,1.12,.19,.0065,.40,i,MC[i%2],.25) for i in range(8)];ALTO3=[Tufo(50,.35,1.12,.19,.0145,.40,i,MC[i%2]) for i in range(8)];ALTO4=[Tufo(28,.35,1.12,.19,.0255,.40,i,MC[i%2]) for i in range(8)];MED2=[Tufo(75,.10,.44,.15,.0056,.70,20+i,MC[i%2],.1) for i in range(8)];BAI2=[Tufo(30,.05,.17,.07,.0052,.9,40+i,MC[i%2]) for i in range(5)]
def nivelde(lista,d):
    if not LG:return lista
    if lista is ALTO:return ALTO if d<13 else ALTO2 if d<38 else ALTO3 if d<80 else ALTO4
    if lista is MED:return MED if d<12 else MED2
    return BAI if d<9 else BAI2
camera(0);C0=cam.location.copy();camera(NF-1);C1=cam.location.copy()
def poe(me,x,y,e,rz=None,inc=0,z=None):
    o=bpy.data.objects.new('i',me);o.location=(x,y,nivel(x,y,alt(x,y))-.012 if z is None else z);o.scale=(e,)*3;o.rotation_euler=(rng.normal(0,.06)+inc,rng.normal(0,.06),rng.uniform(0,6.28) if rz is None else rz);col.objects.link(o);return o
def eixo(x,y):   # posição relativa à visão: frente e lado
    f=(cam.matrix_world.to_quaternion()@V((0,0,-1)));return f
FR=(pos(40)-C0);FR.z=0;FR.normalize();LD=V((FR.y,-FR.x,0))
PERTO=30
CZ=RUMO.x*SOL.y-RUMO.y*SOL.x
def ladosol(x,y):
    d=V((x,y,0))-INI;return (RUMO.x*d.y-RUMO.y*d.x)*CZ>0
def livre(x,y,alto):
    """não deixa capim em cima da trilha, colado na lente, nem tapando o bicho"""
    if (V((x,y,0))-INI).dot(RUMO)>-9 and trilha(x,y)<((max(1.8,3.9*abs(CZ)) if ladosol(x,y) else 1.9) if alto else .75):return False
    for C in(C0,C1):
        d=V((x,y,0))-V((C.x,C.y,0));f=d.dot(FR)
        if d.length<(1.0 if alto else .5):return False
        if not alto and -.5<f<PERTO and trilha(x,y)<(2.6 if T!='3' else 4) and (T=='2' or rng.random()<.8):return False
        if alto and 0<f<(V((pos(30).x,pos(30).y,0))-V((C.x,C.y,0))).length and abs(d.dot(LD))<.42*f+.15:return False
    return True
def semeia(lista,n,dmin,dmax,ab,emin,emax,alto,pot=1.0,agr=.0):
    k=0
    while k<n:
        d=dmin+(dmax-dmin)*rng.random()**pot;a=rng.uniform(-ab,ab);p=V((C0.x,C0.y,0))+FR*d*math.cos(a)+LD*d*math.sin(a);k+=1
        if agr and noise.noise(V((p.x*.16,p.y*.16,1.3)))<agr-.25*min(1,d/50):continue
        if not livre(p.x,p.y,alto):continue
        poe(nivelde(lista,d)[int(rng.integers(len(lista)))].me,p.x,p.y,rng.uniform(emin,emax))
        if alto and d<32:
            for _ in range(2):
                q=p+V((rng.normal(0,.22),rng.normal(0,.22),0));poe(nivelde(MED,d)[int(rng.integers(8))].me,q.x,q.y,rng.uniform(.6,1.1))
semeia(ALTO,2600,5,34,.75,.75,1.25,True,.75,-.02);semeia(ALTO,5200,30,135,.55,.9,1.5,True,.8,-.25);semeia(MED,2600,1.5,30,.8,.7,1.3,False,.8,-.12);semeia(BAI,9000,.7,20,.9,.7,1.5,False,.8,-.35)
# tufos desfocados bem na frente, só nos cantos
for k in range({'1':9,'2':0,'3':0,'4':10}[T]):
    d=rng.uniform(1.3,2.6);l=rng.choice([-1,1])*d*rng.uniform(.13,.27);p=V((C0.x,C0.y,0))+FR*d+LD*l;poe(MED[k%8].me,p.x,p.y,rng.uniform(.8,1.25))
marca('capim')
# ---------------------------------------------------------------- pedras, galhos, arbustos e árvore prontos
def carrega(a,sat=1,val=1,tinta=None):
    an=set(bpy.data.objects);mn=set(bpy.data.materials);bpy.ops.import_scene.gltf(filepath=PH+f'{a}/{a}.gltf');nv=[o for o in bpy.data.objects if o not in an];ms=[o.data for o in nv if o.type=='MESH']
    for m in bpy.data.materials:
        if m not in mn:
            bs=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if bs and bs.inputs['Base Color'].links and (sat!=1 or val!=1 or tinta):
                l=bs.inputs['Base Color'].links[0].from_socket;h=no(m.node_tree,'ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=val;m.node_tree.links.new(l,h.inputs['Color']);sk=h.outputs[0]
                if tinta:
                    x=no(m.node_tree,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');q=[i for i in x.inputs if i.type=='RGBA'];x.inputs[0].default_value=1;m.node_tree.links.new(sk,q[0]);q[1].default_value=(*tinta,1);sk=[o for o in x.outputs if o.type=='RGBA'][0]
                m.node_tree.links.new(sk,bs.inputs['Base Color'])
            bruma(m)
    for o in nv:bpy.data.objects.remove(o)
    return ms
ped=carrega('namaqualand_stones_01',.8,.75,(1.3,1.0,.72));gal=carrega('dry_branches_medium_01',.8,.9);arb=carrega('searsia_lucida',.75,.7,(1.25,1.0,.6));roi=carrega('wild_rooibos_bush',.8,1.0);roc=carrega('namaqualand_boulder_04',1,.75);
# as pedras vêm de um conjunto espalhado: cada uma vai para o próprio centro, com a base enterrada, sem brilho de metal
for me in {m.name:m for m in ped+gal+roc}.values():
    q=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',q);q=q.reshape(-1,3);mn,mx=q.min(0),q.max(0);print('peça',me.name,(mx-mn).round(2),'centro',((mn+mx)/2).round(2));q-=[(mn[0]+mx[0])/2,(mn[1]+mx[1])/2,mn[2]+(.22*(mx[2]-mn[2]) if me in ped else .05*(mx[2]-mn[2]))];me.vertices.foreach_set('co',q.ravel());me.update()
    for m in me.materials:
        b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if b:
            for e,v in(('Metallic',0),('Roughness',.92),('Specular IOR Level',.2)):
                for l in list(b.inputs[e].links):m.node_tree.links.remove(l)
                b.inputs[e].default_value=v
with bpy.data.libraries.load(PH+'arvore.blend') as (de,pa):pa.meshes=['arvore_leve']
arv=[pa.meshes[0]]
for m in arv[0].materials:
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');l=b.inputs['Base Color'].links[0].from_socket;h=no(m.node_tree,'ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=.6;h.inputs['Value'].default_value=.7;m.node_tree.links.new(l,h.inputs['Color']);m.node_tree.links.new(h.outputs[0],b.inputs['Base Color']);bruma(m)
for k in range(420):
    d=.7+11*rng.random()**.8;a=rng.uniform(-.85,.85);p=V((C0.x,C0.y,0))+FR*d*math.cos(a)+LD*d*math.sin(a)
    if trilha(p.x,p.y)>.42:poe(ped[k%len(ped)],p.x,p.y,rng.uniform(.18,.85))
for k in range(9):
    d=rng.uniform(4,14);a=rng.uniform(-.6,.6);p=V((C0.x,C0.y,0))+FR*d+LD*d*math.tan(a)
    if livre(p.x,p.y,True):poe(gal[k%3],p.x,p.y,rng.uniform(.6,1.1),inc=1.5)
for k in range(26):
    d=rng.uniform(16,85);p=V((C0.x,C0.y,0))+FR*d+LD*d*rng.uniform(-.6,.6)
    if trilha(p.x,p.y)>3:poe((arb[:5]+roi[:2])[k%7],p.x,p.y,rng.uniform(.8,1.5))
for d,l,e in {'1':((24,-.17,1.35),(58,.15,1.5),(75,-.05,1.4)),'2':((30,.13,1.4),(60,-.1,1.5)),'3':((30,.10,1.4),(60,-.06,1.5)),'4':((30,-.30,1.4),(48,.17,1.5),(80,-.05,1.5))}[T]:
    p=V((C0.x,C0.y,0))+FR*d+LD*d*l;poe(arv[0],p.x,p.y,e)
for d,l,e in {'1':((16,.2,.55),),'2':(),'3':(),'4':()}[T]:
    p=V((C0.x,C0.y,0))+FR*d+LD*d*l;poe(roc[0],p.x,p.y,e)
marca('arvores')
# ---------------------------------------------------------------- poeira das patas
md=bpy.data.materials.new('poeira');md.use_nodes=True;nt=md.node_tree;nt.nodes.remove(nt.nodes['Principled BSDF']);out=nt.nodes['Material Output'];tc=no(nt,'ShaderNodeTexCoord');oi=no(nt,'ShaderNodeObjectInfo')
mp=no(nt,'ShaderNodeMapping');mp.inputs['Location'].default_value=(-1,-1,0);mp.inputs['Scale'].default_value=(2,2,1);nt.links.new(tc.outputs['UV'],mp.inputs[0]);le=no(nt,'ShaderNodeVectorMath',operation='LENGTH');nt.links.new(mp.outputs[0],le.inputs[0]);gr=no(nt,'ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');gr.inputs[1].default_value=1;gr.inputs[2].default_value=0;nt.links.new(le.outputs['Value'],gr.inputs[0])
nz=no(nt,'ShaderNodeTexNoise');nz.noise_dimensions='4D';nz.inputs['Scale'].default_value=2.6;nz.inputs['Detail'].default_value=5;nt.links.new(tc.outputs['UV'],nz.inputs['Vector']);w4=no(nt,'ShaderNodeMath',operation='MULTIPLY');w4.inputs[1].default_value=40;nt.links.new(oi.outputs['Random'],w4.inputs[0]);nt.links.new(w4.outputs[0],nz.inputs['W']);rn=no(nt,'ShaderNodeMapRange');rn.inputs[1].default_value=.38;rn.inputs[2].default_value=.72;nt.links.new(nz.outputs[0],rn.inputs[0])
a1=no(nt,'ShaderNodeMath',operation='MULTIPLY');nt.links.new(gr.outputs[0],a1.inputs[0]);nt.links.new(rn.outputs[0],a1.inputs[1]);a2=no(nt,'ShaderNodeMath',operation='MULTIPLY');nt.links.new(a1.outputs[0],a2.inputs[0]);nt.links.new(oi.outputs['Alpha'],a2.inputs[1])
tp=no(nt,'ShaderNodeBsdfTransparent');df=no(nt,'ShaderNodeBsdfDiffuse');df.inputs[0].default_value=(.62,.40,.24,1);tl=no(nt,'ShaderNodeBsdfTranslucent');tl.inputs[0].default_value=(.75,.48,.28,1);m1=no(nt,'ShaderNodeMixShader');m1.inputs[0].default_value=.65;nt.links.new(df.outputs[0],m1.inputs[1]);nt.links.new(tl.outputs[0],m1.inputs[2]);m2=no(nt,'ShaderNodeMixShader');nt.links.new(a2.outputs[0],m2.inputs[0]);nt.links.new(tp.outputs[0],m2.inputs[1]);nt.links.new(m1.outputs[0],m2.inputs[2]);nt.links.new(m2.outputs[0],out.inputs[0])
qm=bpy.data.meshes.new('q');qm.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]);qm.uv_layers.new(name='UVMap').data.foreach_set('uv',[0,0,1,0,1,1,0,1]);qm.materials.append(md)
# toques: (quadro do ciclo em que a pata pousa, lado, frente)
TOQ=[(28,.20,.95),(4,-.20,.95),(18,.17,-.85),(43,-.17,-.85)];LAT=V((-RUMO.y,RUMO.x,0));PO=[]
for q0,la,fr in TOQ:
    for c in range(-2,6):
        fq=(q0+CICLO*c-FASE)/K
        if fq>NF+5:continue
        p=pos(fq)+LAT*la*ESCALA+RUMO*fr*ESCALA
        for j in range(2):
            o=bpy.data.objects.new('po',qm);col.objects.link(o);o.visible_shadow=False;PO.append((o,fq+rng.uniform(-1,2),p+V((rng.normal(0,.09),rng.normal(0,.09),.05)),V((rng.normal(.0035,.002),rng.normal(0,.002),rng.uniform(.0012,.0045))),rng.uniform(.13,.24),rng.uniform(.40,.62),rng.uniform(0,6.28)))
def poeira(f):
    for o,f0,p,v,r,al,g in PO:
        t=(f-f0)*K;o.hide_render=not(0<t<52)
        if o.hide_render:continue
        k=t/52;o.location=p+v*t*(1-.35*k)+V((0,0,r*.35));o.scale=(r*(1+3.4*k**.6),)*3;o.rotation_euler=(cam.location-o.location).to_track_quat('Z','Y').to_euler();o.rotation_euler.rotate_axis('Z',g+k*.5);o.color=(1,1,1,al*min(1,t/4)*(1-k)**1.5)
marca('poeira')
# ---------------------------------------------------------------- render
r=s.render;r.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=AM;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=3;c.diffuse_bounces=2;c.glossy_bounces=1;c.transmission_bounces=1;c.transparent_max_bounces=28;c.use_light_tree=False;c.sample_clamp_indirect=4;c.caustics_reflective=False;c.caustics_refractive=False
r.threads_mode='FIXED';r.threads=TH;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=ESC;r.fps=FPS;r.use_motion_blur=T!='3';r.motion_blur_shutter=.45;r.use_persistent_data=True;r.image_settings.file_format='PNG';r.film_transparent=False
s.view_settings.view_transform='AgX'
try:s.view_settings.look='AgX - Medium High Contrast'
except Exception as e:print('look',e)
s.view_settings.exposure=.25
anda.rotation_euler=(0,0,ang)
# movimento com chaves (linear), para o borrão de movimento enxergar o deslocamento
def chave(f):
    anda.location=pos(f);anda.keyframe_insert('location',frame=f)
for f in(-20,NF+20):chave(f)
for cv in curvas(anda.animation_data.action):
    for k in cv.keyframe_points:k.interpolation='LINEAR'
for f in range(-2,NF+3):
    camera(f)
    for p in('location','rotation_euler'):cam.keyframe_insert(p,frame=f)
    cam.data.dof.keyframe_insert('focus_distance',frame=f)
X=os.environ.get('CORTA','').split(',')   # só para medir o custo de cada coisa
if 'borrao' in X:r.use_motion_blur=False
if 'arvore' in X:
    for o in s.objects:
        if o.type=='MESH' and o.data==arv[0]:o.hide_render=True
if 'arbusto' in X:
    for o in s.objects:
        if o.type=='MESH' and o.data in arb+roi:o.hide_render=True
if 'luz' in X:c.max_bounces=2;c.diffuse_bounces=1;c.glossy_bounces=1;c.transmission_bounces=1;c.transparent_max_bounces=6
marca('pronto')
if 'salva' in X:exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'salva_pose.py')).read());sys.exit()
if 'fala' in X:
    UL=['']
    def diz(*k):
        q=str(k[0]) if isinstance(k[0],str) else ''
        q=q.split('|')[-1].strip()[:90]
        if q!=UL[0]:UL[0]=q;print('  fase',round(time.time()-T0,1),q,flush=True)
    bpy.app.handlers.render_stats.append(diz)
if 'capim' in X:
    for o in s.objects:
        if o.type=='MESH' and o.data.name.startswith('tufo'):o.hide_render=True
if 'recorte' in X:   # RECORTE=x0,y0,x1,y1 (0 a 1, y de baixo para cima)
    r.use_border=r.use_crop_to_border=True;r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y=[float(q) for q in os.environ['RECORTE'].split(',')]
if 'mede' in X:
    s.frame_set(40);poeira(40);r.filepath='/dev/shm/ob/mede.png';r.resolution_percentage=34;c.samples=8
    def v(n):
        t=time.time();bpy.ops.render.render(write_still=True);print('MEDE',n,round(time.time()-t,1),flush=True)
    v('aquece');v('base');r.use_motion_blur=False;v('sem borrao');c.max_bounces=2;c.diffuse_bounces=1;v('+1 quique');cam.data.dof.use_dof=False;v('+sem foco');c.use_denoising=False;v('+sem limpeza')
    for o in s.objects:
        if o.type=='MESH' and o.data in arb+roi+arv:o.hide_render=True
    v('+sem arbustos/arvores')
    for o in s.objects:
        if o.type=='MESH' and o.data.name.startswith('tufo'):o.hide_render=True
    v('+sem capim');sys.exit()
ang=[]
for f in range(0,NF):
    s.frame_set(f);ang.append(tuple(cam.rotation_euler))
pulo=max(abs(a-b) for u,v in zip(ang,ang[1:]) for a,b in zip(u,v));print('maior giro da câmera entre quadros (graus)',round(math.degrees(pulo),3),flush=True);assert pulo<.02
L=[]
for q in QS.split(','):
    q,_,z=q.partition('/');a,_,b=q.partition('-');L+=range(int(a),int(b or a)+1,int(z or 1))
os.makedirs(SAI,exist_ok=True)
for f in L:
    p=f'{SAI}/{T}{f:04d}.png'
    if os.path.exists(p):continue
    t=time.time();s.frame_set(f);c.seed=f+int(os.environ.get('SEMENTE','0'))   # chuvisco diferente a cada quadro: a limpeza no tempo (firma.py) consegue tirar
    for tf in ALTO+MED+BAI+(ALTO2+ALTO3+ALTO4+MED2+BAI2 if LG else []):
        if "vento" not in X:tf.vento(f*K)
    poeira(f);r.filepath=p;bpy.ops.render.render(write_still=True);print('quadro',T,f,round(time.time()-t,1),'s',flush=True)
