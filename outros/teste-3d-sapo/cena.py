"""Sapo que lança a língua (Blender/Cycles, só processador).
uso: python -I cena.py TOMADA quadros|a-b SAIDA [escala%] [amostras] [threads]   TOMADA = A (o inseto chega), B (olho), C (língua em câmera lenta)
1 unidade = cerca de 3 cm. O sapo olha para -X."""
import bpy,sys,math,random,time,os
import numpy as np
from mathutils import Vector as V,Matrix,noise
T,QS,SAI=sys.argv[1:4];ESC=int(sys.argv[4]) if len(sys.argv)>4 else 100;AM=int(sys.argv[5]) if len(sys.argv)>5 else 16;TH=int(sys.argv[6]) if len(sys.argv)>6 else 4
T0=time.time()
def marca(n):print('etapa',n,round(time.time()-T0,1),'s',flush=True)
R='/dev/shm/sapo/';PH=R+'ph/';random.seed(11);S=33
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.fps=24;col=s.collection
# ---------------------------------------------------------------- tempo: quadro do vídeo -> tempo da animação do modelo
def mapa(pontos,f):   # pontos (quadro, tempo): trechos retos
    for (a,ta),(b,tb) in zip(pontos,pontos[1:]):
        if f<=b:return ta+(tb-ta)*(f-a)/(b-a),(tb-ta)/(b-a)
    return pontos[-1][1],1
TEMPO={'A':[(0,12),(56,62)],'B':[(0,58),(36,69)],'C':[(0,68.6),(6,70.4),(42,77.2),(54,81),(66,93.55),(69,95.8),(72,97),(76,97.6)]}[T]
def no(nt,tp,**k):
    n=nt.nodes.new(tp)
    for a,b in k.items():setattr(n,a,b)
    return n
def rgba(x):return [i for i in x if i.type=='RGBA']
# ---------------------------------------------------------------- luz da mata
w=bpy.data.worlds.new('mata');s.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];env=no(nt,'ShaderNodeTexEnvironment');env.image=bpy.data.images.load(PH+'floresta.hdr')
tc=no(nt,'ShaderNodeTexCoord');mp=no(nt,'ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,math.radians(float(os.environ.get('GIRO','0'))));nt.links.new(tc.outputs['Generated'],mp.inputs[0]);nt.links.new(mp.outputs[0],env.inputs[0]);nt.links.new(env.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.75
w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=512
def luz(n,tp,loc,alvo,e,cor,**k):
    d=bpy.data.lights.new(n,tp);o=bpy.data.objects.new(n,d);col.objects.link(o);o.location=loc;o.rotation_euler=(V(alvo)-V(loc)).to_track_quat('-Z','Y').to_euler();d.energy=e;d.color=cor
    for a,b in k.items():setattr(d,a,b)
luz('sol','SUN',(-3,5,5.2),(0,0,0),7,(1,.86,.62),angle=math.radians(1.5));luz('frente','AREA',(-4,-5,4),(-.3,0,.3),130,(.86,.95,1),size=4)
# ---------------------------------------------------------------- sapo e inseto
bpy.ops.import_scene.gltf(filepath=R+'orig/glb.glb')
for o in list(s.objects):
    if o.name.startswith('Icosphere'):bpy.data.objects.remove(o)
sapo=bpy.data.objects['Object_7'];ins=bpy.data.objects['Object_69']
RELEVO=float(os.environ.get('RELEVO','.012'))
def pele(o,img,sub,rug,capa,sat,val,grao,verde=0):
    m=bpy.data.materials.new(o.name);m.use_nodes=True;o.data.materials[0]=m;nt=m.node_tree;bs=nt.nodes['Principled BSDF']   # o material original não reage à luz
    for k in('Base Color','Alpha','Roughness','Metallic','Emission Color','Normal'):
        for l in list(bs.inputs[k].links):nt.links.remove(l)
    t=no(nt,'ShaderNodeTexImage');t.image=bpy.data.images.load(img);h=no(nt,'ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=val;nt.links.new(t.outputs[0],h.inputs['Color']);nt.links.new(h.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Alpha'].default_value=1;bs.inputs['Metallic'].default_value=0;bs.inputs['Emission Strength'].default_value=0
    bs.inputs['Subsurface Weight'].default_value=sub;bs.inputs['Subsurface Radius'].default_value=(1,.45,.2);bs.inputs['Subsurface Scale'].default_value=.045
    tc=no(nt,'ShaderNodeTexCoord');mp=no(nt,'ShaderNodeMapping');mp.inputs['Scale'].default_value=tuple(o.dimensions);nt.links.new(tc.outputs['Generated'],mp.inputs[0])
    n=no(nt,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=9;n.inputs['Detail'].default_value=5;nt.links.new(mp.outputs[0],n.inputs['Vector']);r=no(nt,'ShaderNodeMapRange');r.inputs[1].default_value=.35;r.inputs[2].default_value=.65;r.inputs[3].default_value=rug-.1;r.inputs[4].default_value=rug+.12;nt.links.new(n.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],bs.inputs['Roughness'])
    bs.inputs['Coat Weight'].default_value=capa;bs.inputs['Coat Roughness'].default_value=.12
    # granulado da pele em dois tamanhos (preso ao corpo) e, nos olhos, superfície lisa e molhada
    v=no(nt,'ShaderNodeTexVoronoi',feature='F1');v.inputs['Scale'].default_value=grao;v2=no(nt,'ShaderNodeTexVoronoi',feature='F1');v2.inputs['Scale'].default_value=grao*2.7
    for q in(v,v2):nt.links.new(mp.outputs[0],q.inputs['Vector'])
    so=no(nt,'ShaderNodeMath',operation='MULTIPLY_ADD');so.inputs[1].default_value=.35;nt.links.new(v2.outputs[0],so.inputs[0]);nt.links.new(v.outputs[0],so.inputs[2])
    b=no(nt,'ShaderNodeBump',invert=True);b.inputs['Distance'].default_value=RELEVO;nt.links.new(so.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],bs.inputs['Normal'])
    at=no(nt,'ShaderNodeAttribute',attribute_name='olho')
    def olho(a,b_,de=None):
        x=no(nt,'ShaderNodeMix',data_type='FLOAT');e=[i for i in x.inputs if i.type=='VALUE'];nt.links.new(at.outputs['Fac'],e[0]);e[1].default_value=a;e[2].default_value=b_
        if de:nt.links.new(de,e[1])
        return next(o for o in x.outputs if o.type=='VALUE')
    nt.links.new(olho(.75,0),b.inputs['Strength']);nt.links.new(olho(0,.04,r.outputs[0]),bs.inputs['Roughness']);nt.links.new(olho(capa,1),bs.inputs['Coat Weight']);nt.links.new(olho(.2,.02),bs.inputs['Coat Roughness']);nt.links.new(olho(sub,0),bs.inputs['Subsurface Weight'])
    if verde:   # só as partes verdes ficam mais verdes; boca, barriga e coxas não mudam
        sp=no(nt,'ShaderNodeSeparateColor');nt.links.new(t.outputs[0],sp.inputs[0]);d=no(nt,'ShaderNodeMath',operation='MULTIPLY_ADD');d.inputs[1].default_value=-.80;nt.links.new(sp.outputs[0],d.inputs[0]);nt.links.new(sp.outputs[1],d.inputs[2]);d0=d;d=no(nt,'ShaderNodeMath',operation='MULTIPLY_ADD');d.inputs[1].default_value=-.5;nt.links.new(sp.outputs[2],d.inputs[0]);nt.links.new(d0.outputs[0],d.inputs[2])
        k=no(nt,'ShaderNodeMapRange');k.inputs[1].default_value=-.05;k.inputs[2].default_value=0;nt.links.new(d.outputs[0],k.inputs[0]);k2=no(nt,'ShaderNodeMath',operation='MULTIPLY');nt.links.new(k.outputs[0],k2.inputs[0]);nt.links.new(olho(1,0),k2.inputs[1])
        h2=no(nt,'ShaderNodeHueSaturation');h2.inputs['Hue'].default_value=.5+verde;h2.inputs['Saturation'].default_value=1.08;nt.links.new(h.outputs[0],h2.inputs['Color']);nt.links.new(k2.outputs[0],h2.inputs['Fac']);nt.links.new(h2.outputs[0],bs.inputs['Base Color'])
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));return m,bs
c=np.empty(len(sapo.data.vertices)*3,'f');sapo.data.vertices.foreach_get('co',c);c=c.reshape(-1,3)   # olhos: medidos na malha em repouso
ca=c[(c[:,0]<-.0205)&(c[:,2]>.010)];my=(ca[:,1].min()+ca[:,1].max())/2;ol=np.array((-.0194,-.0048,.0177));d=np.minimum(np.linalg.norm(c-ol,axis=1),np.linalg.norm(c-ol*(1,-1,1)-(0,2*my,0),axis=1))
at=sapo.data.attributes.new('olho','FLOAT','POINT');at.data.foreach_set('value',np.clip((.00215-d)/.0003,0,1).astype('f'));print('meio da cabeça',my,'olho',int((d<.002).sum()))
pele(sapo,R+'z/Material.002_baseColor.jpeg',.10,.46,.30,1.1,.92,44,.06);pele(ins,R+'z/Material_baseColor.jpeg',0,.5,.12,1.1,.55,60)
def pts(o):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh();c=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',c);e.to_mesh_clear();M=np.array(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world);return c.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def tempo(t):s.frame_set(int(math.floor(t)),subframe=t-math.floor(t))
PEGA=74.0;SOME=79.6
if T=='C':
    # o modelo original solta o inseto fora da boca: prendo uma cópia dele à ponta da língua
    tempo(PEGA);c=pts(sapo);ip=int(c[:,0].argmin());ponta=V(c[ip]);dg=bpy.context.evaluated_depsgraph_get();e=ins.evaluated_get(dg);me=bpy.data.meshes.new_from_object(e,depsgraph=dg);me.transform(Matrix.Translation(-ponta)@ins.evaluated_get(dg).matrix_world)
    preso=bpy.data.objects.new('preso',me);col.objects.link(preso);preso.hide_render=True;print('ponta',ip,ponta[:],flush=True)
    for i in range(int((SOME-PEGA)*4)+3):
        t=PEGA+i/4;tempo(t);p=V(pts(sapo)[ip]);k=min(1,max(0,(t-75.2)/1.6));preso.location=p+V((.05,0,.01))*k;preso.scale=(1-.45*k,)*3;preso.rotation_euler=(0,-.5*k,0)
        for a in('location','scale','rotation_euler'):preso.keyframe_insert(a,frame=t)
marca('sapo')
# ---------------------------------------------------------------- pedra
def livre(x,y):   # 0 = área do sapo e do caminho do inseto (plana), 1 = resto
    a=max(0,math.hypot(x/1.05,y/1.12)-1);b=max(0,(math.hypot(max(0,-x-2.1,x+.9),y)-.24)/.6);return min(1,min(a*1.6,b))
def alt(x,y):
    k=livre(x,y);d=math.hypot(x*.8,y);n=noise.noise(V((x*.55,y*.55,2)))*.42+noise.noise(V((x*1.7,y*1.7,5)))*.12
    return k*n*.8+(.004+.02*k)*noise.noise(V((x*6,y*6,1)))+.017+.012*math.exp(-((x+.42)**2+(y-.43)**2)/.02)-.009*min(1,max(0,(x+.1)/.4))-max(0,d-3.2)**1.6*.35
N=300;L=9;u=np.linspace(-1,1,N);u=np.sign(u)*np.abs(u)**1.5*L;vs=[(x-.4,y,alt(x-.4,y)) for y in u for x in u];fc=[(j*N+i,j*N+i+1,(j+1)*N+i+1,(j+1)*N+i) for j in range(N-1) for i in range(N-1)]
def solo(nome,vs,fc,tex,e,val,rel,rug,sat=1):
    me=bpy.data.meshes.new(nome);me.from_pydata(vs,[],fc);me.polygons.foreach_set('use_smooth',[True]*len(fc));o=bpy.data.objects.new(nome,me);col.objects.link(o)
    m=bpy.data.materials.new(nome);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes['Principled BSDF'];me.materials.append(m);tc=no(nt,'ShaderNodeTexCoord');mp=no(nt,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(e,)*3;mp.inputs['Location'].default_value=(.31,.12,0);nt.links.new(tc.outputs['Object'],mp.inputs[0]);t={}
    for k in('Diffuse','Rough','Displacement'):
        f=PH+tex+'/'+k+'.jpg'
        if os.path.exists(f):
            t[k]=no(nt,'ShaderNodeTexImage');t[k].image=bpy.data.images.load(f);nt.links.new(mp.outputs[0],t[k].inputs[0])
            if k!='Diffuse':t[k].image.colorspace_settings.name='Non-Color'
    h=no(nt,'ShaderNodeHueSaturation');h.inputs['Value'].default_value=val;h.inputs['Saturation'].default_value=sat;nt.links.new(t['Diffuse'].outputs[0],h.inputs['Color']);nt.links.new(h.outputs[0],bs.inputs['Base Color'])
    if 'Rough' in t:q=no(nt,'ShaderNodeMath',operation='MULTIPLY');q.inputs[1].default_value=rug;nt.links.new(t['Rough'].outputs[0],q.inputs[0]);nt.links.new(q.outputs[0],bs.inputs['Roughness'])
    n=no(nt,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=26;n.inputs['Detail'].default_value=8;nt.links.new(tc.outputs['Object'],n.inputs['Vector']);b2=no(nt,'ShaderNodeBump');b2.inputs['Strength'].default_value=.45;b2.inputs['Distance'].default_value=.02;nt.links.new(n.outputs[0],b2.inputs['Height'])
    b=no(nt,'ShaderNodeBump');b.inputs['Strength'].default_value=.8;b.inputs['Distance'].default_value=rel;nt.links.new(t['Displacement'].outputs[0],b.inputs['Height']);nt.links.new(b2.outputs[0],b.inputs['Normal']);nt.links.new(b.outputs[0],bs.inputs['Normal']);return o
solo('pedra',vs,fc,'mossy_rock',.17,.62,.10,.72,1.1)
N=70;u=np.linspace(-90,90,N);vs=[(x,y,-3.2+1.6*noise.noise(V((x*.05,y*.05,8)))) for y in u for x in u];solo('mata',vs,[(j*N+i,j*N+i+1,(j+1)*N+i+1,(j+1)*N+i) for j in range(N-1) for i in range(N-1)],'forrest_ground_01',1/40,.6,.6,1)
# ---------------------------------------------------------------- plantas
def planta(a,transl,val=1,sat=1):
    A=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=PH+f'{a}/{a}.gltf');n=[o for o in set(bpy.data.objects)-A];r=[]
    for o in sorted(n,key=lambda o:o.name):
        if o.type=='MESH':
            c=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',c);c=c.reshape(-1,3);o.data.transform(Matrix.Translation((-(c[:,0].min()+c[:,0].max())/2,-(c[:,1].min()+c[:,1].max())/2,-c[:,2].min())));r.append(o.data)
    for m in {x.materials[0] for x in r}:
        nt=m.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');l=bs.inputs['Base Color'].links[0].from_socket;h=no(nt,'ShaderNodeHueSaturation');h.inputs['Value'].default_value=val;h.inputs['Saturation'].default_value=sat;nt.links.new(l,h.inputs['Color']);nt.links.new(h.outputs[0],bs.inputs['Base Color'])
        if os.path.exists(PH+a+'/alpha.png'):
            for k in list(bs.inputs['Alpha'].links):nt.links.remove(k)
            ia=no(nt,'ShaderNodeTexImage');ia.image=bpy.data.images.load(PH+a+'/alpha.png');ia.image.colorspace_settings.name='Non-Color';nt.links.new(ia.outputs[0],bs.inputs['Alpha'])
        if transl:   # folha deixa passar luz
            bl=bs.outputs[0].links[0];de=bl.to_socket;nt.links.remove(bl);tr=no(nt,'ShaderNodeBsdfTranslucent');h2=no(nt,'ShaderNodeHueSaturation');h2.inputs['Value'].default_value=1.6;nt.links.new(h.outputs[0],h2.inputs['Color']);nt.links.new(h2.outputs[0],tr.inputs[0]);tp=no(nt,'ShaderNodeBsdfTransparent')
            x=no(nt,'ShaderNodeMixShader');x.inputs[0].default_value=transl;y=no(nt,'ShaderNodeMixShader');al=bs.inputs['Alpha'].links
            if al:nt.links.new(al[0].from_socket,y.inputs[0])
            else:y.inputs[0].default_value=1
            nt.links.new(tp.outputs[0],y.inputs[1]);nt.links.new(tr.outputs[0],y.inputs[2]);nt.links.new(bs.outputs[0],x.inputs[1]);nt.links.new(y.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],de)
    for o in n:bpy.data.objects.remove(o)
    return r
def poe(me,x,y,z,e,inc=.25):
    o=bpy.data.objects.new(me.name,me);col.objects.link(o);o.location=(x,y,z);o.scale=(e,)*3;o.rotation_euler=(random.uniform(-inc,inc),random.uniform(-inc,inc),random.uniform(0,6.28));return o
musgo=planta('moss_01',.35,1.15,1.05);trevo=planta('shrub_sorrel_01',.4,1,1);sam=planta('fern_02',.4,1,1);casca=planta('bark_debris_01',0,.8,1);trevo=[m for m in trevo if len(m.polygons)>250 or 'g' in m.name[-2:]];q=0
CAM={'A':V((-2.75,-2.55,.62)),'B':V((-1.25,-1.15,.72)),'C':V((-1.85,-2.35,.55))}[T];MIRA={'A':V((-.55,0,.36)),'B':V((-.42,-.12,.58)),'C':V((-.81,0,.33))}[T]
def frente(x,y):   # tira o que ficaria entre a câmera e o bicho
    a=V((x,y,0))-V((CAM.x,CAM.y,0));d=(V((MIRA.x,MIRA.y,0))-V((CAM.x,CAM.y,0)));D=d.length;d/=D;k=a.dot(d);return -1<k<D and abs(a.x*d.y-a.y*d.x)<.25+.42*max(k,0)
i=0
while q<5200 and i<60000:
    i+=1;x=random.gauss(-.4,2.1);y=random.gauss(.3,2.1);k=livre(x,y);d=noise.noise(V((x*.9,y*.9,20)))
    if k<.10 or d<-.12+.25*(1-k):continue
    e=S*random.uniform(.28,.5)*(.45+.55*min(1,k*1.3))*(1+max(0,d))
    if frente(x,y):e*=.42
    poe(random.choice(musgo),x,y,alt(x,y)-.02,e);q+=1
for _ in range(95):
    a=random.uniform(0,6.28);r=random.uniform(2.1,5.5);x=-.4+r*math.cos(a);y=r*math.sin(a)
    if frente(x,y) or y<-1.2:continue
    poe(random.choice(trevo),x,y,alt(x,y)-.05,S*random.uniform(.32,.62))
for _ in range(46):
    a=random.uniform(-.3,3.6);r=random.uniform(9,34);x=r*math.cos(a);y=r*math.sin(a);poe(random.choice(sam),x,y,-3.4,S*random.uniform(.38,.62),.12)
for x,y,e,g in((1.9,1.35,.075,.6),(-2.4,1.5,.055,2.2)):o=poe(casca[int(x)%4],x,y,alt(x,y)-.05,S*e*1.6,.1);o.rotation_euler.z=g
marca(f'plantas {q}')
# ---------------------------------------------------------------- câmera e render
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));col.objects.link(cam);s.camera=cam;cam.data.dof.use_dof=True;cam.data.clip_start=.02;cam.data.clip_end=400
def treme(f,k):return V((noise.noise(V((f*.03,k,0))),noise.noise(V((f*.03,k,5))),noise.noise(V((f*.03,k,9)))))
def camera(f):
    if T=='A':c=CAM+V((.0045,.002,-.001))*f;al=MIRA+V((.001,0,0))*f;ln=46;fs=.95;fo=V((-.45,-.2,.5))
    elif T=='B':c=CAM+V((.003,.003,0))*f;al=MIRA;ln=62;fs=1.5;fo=V((-.42,-.24,.6))
    else:c=CAM+V((-.001,.0022,0))*f;al=MIRA+V((.0022,0,.0006))*f;ln=62;fs=1.15;fo=V((-.62,-.15,.45))
    c=c+treme(f,1)*.012;al=al+treme(f,2)*.012;cam.location=c;cam.rotation_euler=(al-c).to_track_quat('-Z','Y').to_euler('XYZ',cam.rotation_euler);cam.data.lens=ln;cam.data.dof.aperture_fstop=fs;cam.data.dof.focus_distance=(fo-c).dot((al-c).normalized())
r=s.render;r.engine='CYCLES';cy=s.cycles;cy.device='CPU';cy.samples=AM;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.max_bounces=5;cy.diffuse_bounces=2;cy.glossy_bounces=2;cy.transmission_bounces=2;cy.transparent_max_bounces=24;cy.sample_clamp_indirect=4;cy.caustics_reflective=False;cy.caustics_refractive=False
r.threads_mode='FIXED';r.threads=TH;r.use_persistent_data=True;r.use_motion_blur=True;r.resolution_x=1286;r.resolution_y=723;r.resolution_percentage=ESC;r.image_settings.file_format='PNG';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=float(os.environ.get('EXPO','.5'))
FS=[int(x) for x in QS.split(',')] if '-' not in QS else range(int(QS.split('-')[0]),int(QS.split('-')[1])+1)
for f in FS:
    p=f'{SAI}/{T}{f:04d}.png'
    if os.path.exists(p):continue
    t1=time.time();t,ve=mapa(TEMPO,f);r.motion_blur_shutter=.5*ve
    if T=='C':ins.hide_render=t>=PEGA;preso.hide_render=not(PEGA<=t<SOME)
    camera(f);tempo(t);r.filepath=p;bpy.ops.render.render(write_still=True);print('quadro',T,f,round(t,2),round(time.time()-t1,1),'s',flush=True)
