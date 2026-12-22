"""Núcleo do estúdio: cena, malhas por fórmula, materiais de animação (casca molhada, água, cáusticas), luz, câmera e render no Blender."""
import sys, os, math; sys.path.insert(0,'/dev/shm/bl/py')
import bpy, numpy as np
from mathutils import Matrix, Vector, Quaternion
pi,tau=math.pi,math.tau
hexa=lambda s:np.array([(int(s[i:i+2],16)/255) for i in(1,3,5)])
lin=lambda c:np.where(np.asarray(c)<=.04045,np.asarray(c)/12.92,((np.asarray(c)+.055)/1.055)**2.4)
def degr(k,*cs):
    k=np.clip(k,0,1)*(len(cs)-1);o=np.zeros(np.shape(k)+(3,))
    for i,s in enumerate(cs):o+=np.clip(1-np.abs(k-i),0,1)[...,None]*hexa(s)
    return o
def mist(a,b,k):k=np.clip(k,0,1)[...,None];return a*(1-k)+(hexa(b) if isinstance(b,str) else b)*k
def suave(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def ruido3(P,esc,seed=0,oit=3):
    """Ruído suave em 3D (valor em grade, interpolado)."""
    r=np.random.default_rng(seed);o=np.zeros(P.shape[:-1]);amp=1;tot=0
    for i in range(oit):
        G=r.random((17,17,17));q=P*esc*2**i+100+7*i;f=np.floor(q).astype(int);w=q-f;w=w*w*(3-2*w);s=0
        for a in(0,1):
            for b in(0,1):
                for c in(0,1):s=s+G[(f[...,0]+a)%17,(f[...,1]+b)%17,(f[...,2]+c)%17]*(w[...,0] if a else 1-w[...,0])*(w[...,1] if b else 1-w[...,1])*(w[...,2] if c else 1-w[...,2])
        o+=amp*s;tot+=amp;amp*=.5
    return o/tot
def limpar():
    bpy.ops.wm.read_factory_settings(use_empty=True);return bpy.context.scene
def objeto(nome,V,F,cor=None,mat=None,liso=True,sub=0,pai=None):
    me=bpy.data.meshes.new(nome);me.from_pydata([tuple(v) for v in np.asarray(V).reshape(-1,3)],[],[tuple(int(i) for i in f) for f in F]);me.update()
    if cor is not None:
        C=lin(np.clip(np.asarray(cor).reshape(-1,3),0,1));a=me.color_attributes.new('Cor','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[C,np.ones(len(C))].astype(np.float32).ravel())
    if liso:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(nome,me);bpy.context.scene.collection.objects.link(o)
    if mat:me.materials.append(mat)
    if sub:m=o.modifiers.new('sub','SUBSURF');m.levels=m.render_levels=sub
    if pai:o.parent=pai
    o.rotation_mode='QUATERNION';return o
def grade(nu,nv,fecha=True,tampas=False,base=0):
    F=[];m=nv if fecha else nv-1
    for i in range(nu-1):
        for j in range(m):a,b=i*nv+j,i*nv+(j+1)%nv;F.append((base+a,base+b,base+b+nv,base+a+nv))
    if tampas:F.append(tuple(base+j for j in range(nv))[::-1]);F.append(tuple(base+(nu-1)*nv+j for j in range(nv)))
    return F
def torno(nome,xs,rs,cor,mat,nv=36,achata=1.,curva=None,topo=None,redondo=0,seg=7,**k):
    """Membro roliço ao longo de +x: raios rs em cada x; 'curva' desloca o eixo em z; 'topo' muda a altura."""
    n=len(xs)*seg;t=np.linspace(0,1,n);X=np.interp(t,np.linspace(0,1,len(xs)),xs);from_=np.linspace(0,1,len(rs))
    R=np.interp(t,from_,rs)
    for _ in range(int(n*.9)):R[1:-1]=(R[:-2]+2*R[1:-1]+R[2:])/4
    if redondo:t=(1-np.cos(t*pi))/2;R=np.interp(t,np.linspace(0,1,n),R)*np.sqrt(np.clip(1-np.abs(2*t-1)**redondo,0,1));X=np.interp(t,np.linspace(0,1,len(xs)),xs)
    a=np.linspace(0,tau,nv,endpoint=False);V=np.zeros((n,nv,3));V[...,0]=X[:,None];V[...,1]=R[:,None]*np.sin(a)*achata;V[...,2]=R[:,None]*np.cos(a)*(topo or 1)+(curva(t)[:,None] if curva else 0)
    C=cor(np.repeat(t[:,None],nv,1),np.repeat(np.cos(a)[None],n,0),V);return objeto(nome,V,grade(n,nv,True,True),C,mat,**k)
# ---------- materiais ----------
AGUA=lin(hexa('#0e5f78'));TEMPO=[]
def no(nt,t,**k):
    n=nt.nodes.new(t)
    for a,b in k.items():setattr(n,a,b)
    return n
def matematica(nt,op,a,b=None,c=None):
    n=no(nt,'ShaderNodeMath',operation=op)
    for i,v in enumerate((a,b,c)):
        if v is None:continue
        if isinstance(v,(int,float)):n.inputs[i].default_value=v
        else:nt.links.new(v,n.inputs[i])
    return n.outputs[0]
def material(nome,cor=None,rug=.3,verniz=.6,sss=.06,relevo=.0,esc=60,caust=.9,nevoa=.035,emis=0.,metal=0.,trans=0.,pele=(1.,.35,.2),afasta=6.,micro=0.):
    m=bpy.data.materials.new(nome);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();L=nt.links.new;out=no(nt,'ShaderNodeOutputMaterial');b=no(nt,'ShaderNodeBsdfPrincipled');I=b.inputs
    if cor is None:a=no(nt,'ShaderNodeAttribute',attribute_name='Cor');base=a.outputs['Color'];L(base,I['Base Color'])
    else:r=no(nt,'ShaderNodeRGB');r.outputs[0].default_value=(*lin(hexa(cor)),1);base=r.outputs[0];L(base,I['Base Color'])
    I['Roughness'].default_value=rug;I['Coat Weight'].default_value=verniz;I['Coat Roughness'].default_value=.08;I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=pele;I['Subsurface Scale'].default_value=.08;I['Metallic'].default_value=metal
    if trans:I['Transmission Weight'].default_value=trans
    if emis:L(base,I['Emission Color']);I['Emission Strength'].default_value=emis
    if relevo:
        n=no(nt,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=esc;n.inputs['Detail'].default_value=3;tc=no(nt,'ShaderNodeTexCoord');L(tc.outputs['Object'],n.inputs['Vector']);bp=no(nt,'ShaderNodeBump');bp.inputs['Strength'].default_value=relevo;bp.inputs['Distance'].default_value=.02;L(n.outputs[0],bp.inputs['Height']);L(bp.outputs[0],I['Normal'])
    if micro: # acabamento: pontinhos de pigmento, poros, sulcos escuros, brilho irregular e película iridescente
        tc=no(nt,'ShaderNodeTexCoord').outputs['Object'];g0=no(nt,'ShaderNodeNewGeometry')
        def nz(e_,det=4,dist=0.):n=no(nt,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=e_;n.inputs['Detail'].default_value=det;n.inputs['Distortion'].default_value=dist;L(tc,n.inputs['Vector']);return n.outputs[0]
        def vo(e_):n=no(nt,'ShaderNodeTexVoronoi');n.inputs['Scale'].default_value=e_;L(tc,n.inputs['Vector']);return n.outputs['Distance'],n.outputs['Color']
        def faixa(v,a0,a1,b0,b1):n=no(nt,'ShaderNodeMapRange');[n.inputs[i].__setattr__('default_value',x) for i,x in zip((1,2,3,4),(a0,a1,b0,b1))];L(v,n.inputs[0]);return n.outputs[0]
        def mul(c1,c2,f=1.,modo='MULTIPLY'):
            n=no(nt,'ShaderNodeMix',data_type='RGBA',blend_type=modo);L(c1,n.inputs[6])
            if isinstance(c2,str):n.inputs[7].default_value=(*lin(hexa(c2)),1)
            else:L(c2,n.inputs[7])
            if isinstance(f,(int,float)):n.inputs[0].default_value=f
            else:L(f,n.inputs[0])
            return n.outputs[2]
        d1,_=vo(esc*2.2);d2,_=vo(esc*.95);manchas=nz(3.2,6,.6);fino_=nz(esc*3,5)
        c=mul(base,'#0b2a26',matematica(nt,'MULTIPLY',faixa(d1,.16,.30,1,0),matematica(nt,'MULTIPLY',faixa(manchas,.42,.62,.05,.85),micro)))
        c=mul(c,'#fff3b0',matematica(nt,'MULTIPLY',faixa(d2,.08,.16,1,0),matematica(nt,'MULTIPLY',faixa(manchas,.35,.55,.6,.0),micro)),'MIX')
        hs=no(nt,'ShaderNodeHueSaturation');L(c,hs.inputs['Color']);L(faixa(nz(1.7,3),.3,.7,.482,.518),hs.inputs['Hue']);L(faixa(manchas,.3,.7,.72,1.22),hs.inputs['Value']);hs.inputs['Saturation'].default_value=1.12;c=hs.outputs[0]
        pt=g0.outputs['Pointiness'];c=mul(c,'#04161a',faixa(pt,.40,.495,.85,0));c=mul(c,'#ffe9b0',faixa(pt,.515,.60,0,.45),'SCREEN');base=c;L(c,I['Base Color'])
        L(faixa(nz(esc*.35,5,.4),.32,.68,max(.08,rug-.13),rug+.22),I['Roughness']);L(faixa(nz(1.3,2),.3,.7,260,470),I['Thin Film Thickness']);I['Thin Film IOR'].default_value=1.42
        h=matematica(nt,'ADD',matematica(nt,'MULTIPLY',faixa(d1,0,.22,0,1),.55),matematica(nt,'ADD',matematica(nt,'MULTIPLY',fino_,.5),matematica(nt,'MULTIPLY',nz(esc*.45,5),1.6)))
        bp=no(nt,'ShaderNodeBump');bp.inputs['Strength'].default_value=.55*micro;bp.inputs['Distance'].default_value=.012;L(h,bp.inputs['Height']);L(bp.outputs[0],I['Normal']);bc=no(nt,'ShaderNodeBump');bc.inputs['Strength'].default_value=.22*micro;bc.inputs['Distance'].default_value=.012;L(h,bc.inputs['Height']);L(bc.outputs[0],I['Coat Normal'])
    sh=b.outputs[0]
    if caust: # cáusticas: rede de luz que anda sobre o que olha para cima
        g=no(nt,'ShaderNodeNewGeometry');mp=no(nt,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(.9,.9,.25);L(g.outputs['Position'],mp.inputs[0]);w=no(nt,'ShaderNodeValue');w.name='TEMPO';TEMPO.append(w);ds=[]
        for e_,f in((1.0,1.),(1.63,-1.3)):
            v=no(nt,'ShaderNodeTexVoronoi',voronoi_dimensions='4D',feature='SMOOTH_F1');v.inputs['Scale'].default_value=e_;v.inputs['Smoothness'].default_value=.35;L(mp.outputs[0],v.inputs['Vector']);L(matematica(nt,'MULTIPLY',w.outputs[0],f),v.inputs['W']);ds.append(matematica(nt,'POWER',v.outputs['Distance'],3.2))
        k=matematica(nt,'MULTIPLY',ds[0],ds[1]);k=matematica(nt,'MULTIPLY',k,26*caust);sx=no(nt,'ShaderNodeSeparateXYZ');L(g.outputs['Normal'],sx.inputs[0]);k=matematica(nt,'MULTIPLY',k,matematica(nt,'MAXIMUM',sx.outputs[2],0.));k=matematica(nt,'MINIMUM',k,2.2)
        e=no(nt,'ShaderNodeEmission');mx=no(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');mx.inputs[0].default_value=1;L(base,mx.inputs[6]);mx.inputs[7].default_value=(.75,1,.92,1);L(mx.outputs[2],e.inputs[0]);L(k,e.inputs[1]);ad=no(nt,'ShaderNodeAddShader');L(sh,ad.inputs[0]);L(e.outputs[0],ad.inputs[1]);sh=ad.outputs[0]
    if nevoa:sh=por_nevoa(nt,sh,nevoa,afasta)
    L(sh,out.inputs[0]);return m
def por_nevoa(nt,sh,k,afasta=6.,some=False):
    cd=no(nt,'ShaderNodeCameraData');d=matematica(nt,'MAXIMUM',matematica(nt,'SUBTRACT',cd.outputs['View Distance'],afasta),0.);f=matematica(nt,'SUBTRACT',1.,matematica(nt,'EXPONENT',matematica(nt,'MULTIPLY',d,-k)))
    lp=no(nt,'ShaderNodeLightPath');f=matematica(nt,'MULTIPLY',f,lp.outputs['Is Camera Ray']);e=no(nt,'ShaderNodeEmission');e.inputs[0].default_value=(*AGUA,1);e.inputs[1].default_value=.75;mx=no(nt,'ShaderNodeMixShader');nt.links.new(f,mx.inputs[0]);nt.links.new(sh,mx.inputs[1]);nt.links.new((no(nt,'ShaderNodeBsdfTransparent') if some else e).outputs[0],mx.inputs[2]);return mx.outputs[0]
SOL=Vector((-.45,-.62,.78)).normalized()
def anime(nome,cor=None,sombra='#3a5f9a',forca=.62,corte=.08,luz_=None,brilho_=.0,duro=60,rim=.35,pincel=.10,quente=.16,palpebra=False,agua=0.,some=False,emis=1.,nevoa=.0,afasta=8.):
    """Cel: tom claro e tom de sombra (puxado para o azul), brilho recortado, luz de borda e leve variação de pincel. Só emissão: rápido e sem ruído."""
    m=bpy.data.materials.new(nome);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();L=nt.links.new;out=no(nt,'ShaderNodeOutputMaterial')
    if cor is None:base=no(nt,'ShaderNodeAttribute',attribute_name='Cor').outputs['Color']
    elif isinstance(cor,str):r=no(nt,'ShaderNodeRGB');r.outputs[0].default_value=(*lin(hexa(cor)),1);base=r.outputs[0]
    else:base=cor(nt)
    g=no(nt,'ShaderNodeNewGeometry');tc=no(nt,'ShaderNodeTexCoord').outputs['Object']
    def ponto(a,v):
        n=no(nt,'ShaderNodeVectorMath',operation='DOT_PRODUCT');L(a,n.inputs[0])
        if hasattr(v,'is_output') or not hasattr(v,'__len__'):L(v,n.inputs[1])
        else:n.inputs[1].default_value=v
        return n.outputs['Value']
    def degrau(x,c,w):n=no(nt,'ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');n.inputs[1].default_value=c-w;n.inputs[2].default_value=c+w;L(x,n.inputs[0]);return n.outputs[0]
    def mix(a,b,f,modo='MIX'):
        n=no(nt,'ShaderNodeMix',data_type='RGBA',blend_type=modo)
        for i,v in((6,a),(7,b)):
            if isinstance(v,str):n.inputs[i].default_value=(*lin(hexa(v)),1)
            else:L(v,n.inputs[i])
        if isinstance(f,(int,float)):n.inputs[0].default_value=f
        else:L(f,n.inputs[0])
        return n.outputs[2]
    if palpebra: # olho desenhado por fórmula (borda perfeita em qualquer tamanho): esclera em degradê, faixa, íris, pupila e brilhos
        sx=no(nt,'ShaderNodeSeparateXYZ');L(tc,sx.inputs[0]);Y=matematica(nt,'DIVIDE',sx.outputs[1],.225);Z=matematica(nt,'DIVIDE',matematica(nt,'SUBTRACT',sx.outputs[2],.23),.285);fr=degrau(matematica(nt,'MULTIPLY',sx.outputs[0],-1.),.02,.01)
        rp=no(nt,'ShaderNodeValToRGB');el=rp.color_ramp.elements;[el.new(k) for k in(.33,.62)];[setattr(q_,'color',(*lin(hexa(h_)),1)) for q_,h_ in zip(el,('#6a9ee0','#7fd0e2','#b4f0e6','#e6fff4'))];L(matematica(nt,'MULTIPLY_ADD',Z,.5,.5),rp.inputs[0]);base=rp.outputs[0];az=matematica(nt,'ABSOLUTE',Z);base=mix(base,'#8f78d8',matematica(nt,'MULTIPLY',matematica(nt,'SUBTRACT',1.,degrau(az,.165,.008)),.75));base=mix(base,'#f0dcff',matematica(nt,'MULTIPLY',matematica(nt,'SUBTRACT',1.,degrau(az,.032,.006)),.8))
        for cy_,cz_,a_,b_,h_,k_ in((0,0,.46,.60,'#2c2f6e',1),(0,.05,.40,.52,'#10122e',1),(0,-.30,.27,.20,'#4f7fd0',.8),(.15,.25,.145,.19,'#ffffff',1),(-.17,-.20,.065,.08,'#ffffff',1)):
            d_=matematica(nt,'SQRT',matematica(nt,'ADD',matematica(nt,'POWER',matematica(nt,'DIVIDE',matematica(nt,'SUBTRACT',Y,cy_),a_),2.),matematica(nt,'POWER',matematica(nt,'DIVIDE',matematica(nt,'SUBTRACT',Z,cz_),b_),2.)));base=mix(base,h_,matematica(nt,'MULTIPLY',matematica(nt,'MULTIPLY',matematica(nt,'SUBTRACT',1.,degrau(d_,1.,.03)),fr),k_))
        # pálpebra desenhada: desce pela propriedade 'palp' do olho (0 aberto, 1 fechado) e inclina com 'bravo'
        at=lambda n_:no(nt,'ShaderNodeAttribute',attribute_name=n_,attribute_type='OBJECT').outputs['Fac'];h=matematica(nt,'SUBTRACT',sx.outputs[2],matematica(nt,'MULTIPLY',sx.outputs[1],at('bravo')));lim=matematica(nt,'SUBTRACT',.60,matematica(nt,'MULTIPLY',at('palp'),.62));q=matematica(nt,'SUBTRACT',h,lim);base=mix(base,'#1c2350',degrau(q,-.004,.004));base=mix(base,'#74c9b4',degrau(q,.022,.004))
    if agua: # rede de luz da superfície, desenhada com borda limpa
        gp=no(nt,'ShaderNodeNewGeometry');w0=no(nt,'ShaderNodeValue');TEMPO.append(w0);tn=no(nt,'ShaderNodeTexNoise');tn.inputs['Scale'].default_value=.8;L(gp.outputs['Position'],tn.inputs['Vector']);va=no(nt,'ShaderNodeVectorMath',operation='MULTIPLY_ADD');L(tn.outputs[1],va.inputs[0]);va.inputs[1].default_value=(.9,.9,.4);L(gp.outputs['Position'],va.inputs[2]);sq=no(nt,'ShaderNodeSeparateXYZ');L(va.outputs[0],sq.inputs[0]);cq=no(nt,'ShaderNodeCombineXYZ');L(sq.outputs[0],cq.inputs[0]);L(sq.outputs[1],cq.inputs[1]);L(w0.outputs[0],cq.inputs[2]);v=no(nt,'ShaderNodeTexVoronoi',feature='F1');v.inputs['Scale'].default_value=1.45;L(cq.outputs[0],v.inputs['Vector']);sn=no(nt,'ShaderNodeSeparateXYZ');L(gp.outputs['Normal'],sn.inputs[0]);base=mix(base,'#fffbe0',matematica(nt,'MULTIPLY',matematica(nt,'MULTIPLY',degrau(v.outputs['Distance'],.62,.05),agua),degrau(sn.outputs[2],.55,.12)),'SCREEN')
    nz=no(nt,'ShaderNodeTexNoise');nz.inputs['Scale'].default_value=2.6;nz.inputs['Detail'].default_value=1;L(tc,nz.inputs['Vector']);w=matematica(nt,'MULTIPLY',matematica(nt,'SUBTRACT',nz.outputs[0],.5),.22)
    ao=no(nt,'ShaderNodeAttribute',attribute_name='SOMBRA');nl=matematica(nt,'ADD',ponto(g.outputs['Normal'],tuple(SOL)),w);luzk=degrau(nl,corte,.018);fundo=degrau(nl,corte-.42,.02)
    escuro=mix(base,sombra,forca,'MULTIPLY');mais=mix(escuro,sombra,.45,'MULTIPLY');c=mix(mix(mais,escuro,fundo),base,luzk)
    c=mix(c,'#fff6c8',matematica(nt,'MULTIPLY',degrau(nl,.80,.10),quente),'SCREEN') # quentinho onde o sol bate em cheio
    if pincel: # tinta: manchas largas quase invisíveis
        n2=no(nt,'ShaderNodeTexNoise');n2.inputs['Scale'].default_value=5.;n2.inputs['Detail'].default_value=2;n2.inputs['Distortion'].default_value=.8;L(tc,n2.inputs['Vector']);hs=no(nt,'ShaderNodeHueSaturation');L(c,hs.inputs['Color']);q=no(nt,'ShaderNodeMapRange');q.inputs[1].default_value=.3;q.inputs[2].default_value=.7;q.inputs[3].default_value=1-pincel;q.inputs[4].default_value=1+pincel;L(n2.outputs[0],q.inputs[0]);L(q.outputs[0],hs.inputs['Value']);c=hs.outputs[0]
    if brilho_:
        hv=no(nt,'ShaderNodeVectorMath',operation='ADD');L(g.outputs['Incoming'],hv.inputs[0]);hv.inputs[1].default_value=SOL;hn=no(nt,'ShaderNodeVectorMath',operation='NORMALIZE');L(hv.outputs[0],hn.inputs[0]);n=no(nt,'ShaderNodeVectorMath',operation='DOT_PRODUCT');L(g.outputs['Normal'],n.inputs[0]);L(hn.outputs[0],n.inputs[1]);c=mix(c,'#fffdf0',matematica(nt,'MULTIPLY',degrau(matematica(nt,'ADD',n.outputs['Value'],matematica(nt,'MULTIPLY',w,.10)),1-1/duro,.0035),brilho_))
    if rim:
        n=no(nt,'ShaderNodeVectorMath',operation='DOT_PRODUCT');L(g.outputs['Normal'],n.inputs[0]);L(g.outputs['Incoming'],n.inputs[1]);f=matematica(nt,'SUBTRACT',1.,n.outputs['Value']);f=matematica(nt,'MULTIPLY',degrau(f,.70,.03),matematica(nt,'MULTIPLY',degrau(ponto(g.outputs['Normal'],(.55,.35,.55)),.35,.1),rim));c=mix(c,'#c8fff0',f,'SCREEN')
    c=mix(c,no(nt,'ShaderNodeObjectInfo').outputs['Color'],1.,'MULTIPLY')
    e=no(nt,'ShaderNodeEmission');L(c,e.inputs[0]);e.inputs[1].default_value=emis;sh=e.outputs[0]
    if nevoa:sh=por_nevoa(nt,sh,nevoa,afasta,some)
    L(sh,out.inputs[0]);return m
def tinta(nome,cor):
    """Contorno: casca virada do avesso; só aparece por trás da peça."""
    m=bpy.data.materials.new(nome);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();out=no(nt,'ShaderNodeOutputMaterial');e=no(nt,'ShaderNodeEmission');e.inputs[0].default_value=(*lin(hexa(cor)),1);t=no(nt,'ShaderNodeBsdfTransparent');g=no(nt,'ShaderNodeNewGeometry');x=no(nt,'ShaderNodeMixShader');L=nt.links.new;L(g.outputs['Backfacing'],x.inputs[0]);L(e.outputs[0],x.inputs[1]);L(t.outputs[0],x.inputs[2]);L(x.outputs[0],out.inputs[0]);m.use_backface_culling=True;return m
def contorno(o,mat,esp=.012):
    o.data.materials.append(mat);m=o.modifiers.new('traco','SOLIDIFY');m.thickness=esp;m.offset=1;m.use_flip_normals=True;m.use_rim=False;m.material_offset=len(o.data.materials)-1;return m
def enxugar(o,alvo):
    """Troca a malha por uma versão com ~alvo pontos (aplica o Decimate de uma vez)."""
    n=len(o.data.vertices)
    if n<=alvo:return o
    guard=[(m,m.show_viewport) for m in o.modifiers]
    for m,_ in guard:m.show_viewport=False
    d=o.modifiers.new('d','DECIMATE');d.ratio=alvo/n;dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);o.modifiers.remove(d)
    for m,v in guard:m.show_viewport=v
    o.data=me;return o
def sombras(P,mat,z=.004):
    """Sombra desenhada no chão: cópia de cada peça achatada na direção do sol (chão em z=0). Segue a animação sozinha."""
    S=Matrix(((1,0,-SOL.x/SOL.z,0),(0,1,-SOL.y/SOL.z,0),(0,0,.0015,z),(0,0,0,1)));e=bpy.data.objects.new('sol',None);bpy.context.scene.collection.objects.link(e);r=[]
    for o in P:
        q=o.copy();q.name='s_'+o.name;bpy.context.scene.collection.objects.link(q);[q.modifiers.remove(m) for m in list(q.modifiers) if m.type!='SIMPLE_DEFORM'];enxugar(q,900);q.parent=e;q.matrix_parent_inverse=S
        for k in q.material_slots:k.link='OBJECT';k.material=mat
        r.append(q)
    return r
def brilho(nome,cor,forca,alfa=None):
    """Luz pura com transparência (raios de sol, clarão, poeira). alfa: função dos nós -> soquete 0..1."""
    m=bpy.data.materials.new(nome);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();out=no(nt,'ShaderNodeOutputMaterial');e=no(nt,'ShaderNodeEmission');e.inputs[0].default_value=(*lin(hexa(cor)),1);e.inputs[1].default_value=forca;e.name='EMI';t=no(nt,'ShaderNodeBsdfTransparent');mx=no(nt,'ShaderNodeMixShader');mx.name='MIX';mx.inputs[0].default_value=1
    if alfa:nt.links.new(alfa(nt),mx.inputs[0])
    nt.links.new(t.outputs[0],mx.inputs[1]);nt.links.new(e.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],out.inputs[0]);return m
# ---------- luz, câmera, render ----------
def luz(tipo,loc,alvo,forca,cor,tam=1.):
    d=bpy.data.lights.new(tipo,tipo);d.energy=forca;d.color=lin(hexa(cor));o=bpy.data.objects.new(tipo,d);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(alvo)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if tipo=='AREA':d.size=tam
    elif tipo=='SUN':d.angle=tam
    else:d.shadow_soft_size=tam
    return o
def camera(lente=50,f=2.8):
    d=bpy.data.cameras.new('cam');d.lens=lente;d.sensor_fit='VERTICAL';d.sensor_height=36;d.dof.use_dof=True;d.dof.aperture_fstop=f;o=bpy.data.objects.new('cam',d);bpy.context.scene.collection.objects.link(o);bpy.context.scene.camera=o;o.rotation_mode='QUATERNION';return o
def mirar(cam,loc,alvo,rola=0.):
    q=(Vector(alvo)-Vector(loc)).to_track_quat('-Z','Y');cam.location=loc;cam.rotation_quaternion=q@Quaternion((0,0,1),rola);cam.data.dof.focus_distance=(Vector(alvo)-Vector(loc)).length
def preparar(motor='CYCLES',larg=720,amostras=16,fps=30,borrao=True,plano=False):
    s=bpy.context.scene;r=s.render;r.engine=motor;r.resolution_x=larg;r.resolution_y=larg*16//9;r.fps=fps;r.use_persistent_data=True;r.image_settings.file_format='PNG';r.use_motion_blur=borrao;r.motion_blur_shutter=.5
    if motor=='CYCLES':
        c=s.cycles;c.device='CPU';c.samples=amostras;c.use_adaptive_sampling=not plano;c.adaptive_threshold=.05;c.use_denoising=not plano;c.max_bounces=4;c.diffuse_bounces=2;c.glossy_bounces=2;c.transmission_bounces=3;c.transparent_max_bounces=12;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=3
    else:s.eevee.taa_render_samples=amostras
    s.view_settings.view_transform='Standard' if plano else 'AgX';s.view_settings.look='None' if plano else 'AgX - Punchy';w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(*lin(hexa('#1a7f98')),1);bg.inputs[1].default_value=.55;return s
def foto(arq):bpy.context.scene.render.filepath=arq;bpy.ops.render.render(write_still=True)
