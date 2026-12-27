# As cenas em si (executado por tec.py). Cada uma define quadro(f) e PT.
if T=='N':     # a unha e o chifre
    with bpy.data.libraries.load(D+'mao3.blend') as (a,b):b.meshes=['mao3']
    me=b.meshes[0];me.materials.clear();m=mat('pele',(.6,.32,.2),.5,Subsurface_Weight=.22);nt=m.node_tree;bs=nt.nodes['Principled BSDF'];bs.inputs['Subsurface Radius'].default_value=(1,.35,.18);bs.inputs['Subsurface Scale'].default_value=.012;bs.inputs['Specular IOR Level'].default_value=.45
    tc=no(nt,'ShaderNodeTexCoord');sx=no(nt,'ShaderNodeSeparateXYZ');cx=no(nt,'ShaderNodeCombineXYZ');nt.links.new(tc.outputs['Object'],sx.inputs[0]);nt.links.new(sx.outputs[0],cx.inputs[0]);nt.links.new(sx.outputs[2],cx.inputs[1]);mp=no(nt,'ShaderNodeMapping');mp.inputs['Location'].default_value=(.24/.48,-.54/.48,0);mp.inputs['Scale'].default_value=(1/.48,1/.48,1);nt.links.new(cx.outputs[0],mp.inputs[0])
    for f,e,cs in(('mao_cor.png','Base Color','sRGB'),('mao_uni.png','Roughness','Non-Color')):
        im=no(nt,'ShaderNodeTexImage',extension='EXTEND',interpolation='Cubic');im.image=bpy.data.images.load(D+f);im.image.colorspace_settings.name=cs;nt.links.new(mp.outputs[0],im.inputs[0]);nt.links.new(im.outputs[0],bs.inputs[e])
        if e=='Roughness':ru=im.outputs[0]
    vz=no(nt,'ShaderNodeTexVoronoi');vz.inputs['Scale'].default_value=330;nt.links.new(tc.outputs['Object'],vz.inputs['Vector']);pr=no(nt,'ShaderNodeMapRange');nt.links.new(ru,pr.inputs[0]);pr.inputs[1].default_value=.3;pr.inputs[2].default_value=.5;pr.inputs[4].default_value=.16;bp=no(nt,'ShaderNodeBump');bp.inputs['Distance'].default_value=.0009;nt.links.new(pr.outputs[0],bp.inputs['Strength']);nt.links.new(vz.outputs['Distance'],bp.inputs['Height']);nt.links.new(bp.outputs[0],bs.inputs['Normal'])
    me.materials.append(m);mao=obj('mao',me);E=1.42;mao.scale=(E,)*3;mao.rotation_euler=(.10,.10,.12);PX=V((.040,-.03,.972))
    ch=Chifre(L=.55,R=.105,curva=-.42);ch.o.location=(.14,0,.14);estudio((0,0,.25),.8)
    def quadro(f):
        u=vai(f);mao.location=(-.215,.02,-1.36+.05*suave(f/40));ch.o.rotation_euler=(0,0,.5*u-.25);mira((-.25+.35*u,-2.5+.25*u,.30),(.01,0,.27),58)
    PT={'unha':lambda f:mao.matrix_world@PX,'chifre':lambda f:ch.o.matrix_world@V((-.05,-.05,.30))}
elif T=='B':   # boi: capa do chifre por cima do osso
    me,=pecas('cranio_boi');o=obj('boi',me);b=next(n for n in me.materials[0].node_tree.nodes if n.type=='BSDF_PRINCIPLED') if any(n.type=='BSDF_PRINCIPLED' for n in me.materials[0].node_tree.nodes) else None
    c=me.copy();import bmesh
    bm=bmesh.new();bm.from_mesh(c);bmesh.ops.delete(bm,geom=[v for v in bm.verts if abs(v.co.x)<.205 or v.co.z<.0],context='VERTS');bm.to_mesh(c);bm.free();capa=obj('capa',c);c.materials.clear()
    d=capa.modifiers.new('s','SMOOTH');d.iterations=25;d.factor=.8;d=capa.modifiers.new('d','DISPLACE');d.strength=.020;d.mid_level=0
    vg=capa.vertex_groups.new(name='base');d.vertex_group='base'   # na raiz a capa encosta no osso, sem degrau
    for v in c.vertices:vg.add([v.index],.12+.88*suave(abs(v.co.x),.205,.33),'REPLACE')
    m=mat('capa',(.55,.27,.08),.28,Coat_Weight=.5);nt=m.node_tree;bs=nt.nodes['Principled BSDF'];out=nt.nodes['Material Output'];tr=no(nt,'ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(1,.90,.74,1);mx=no(nt,'ShaderNodeMixShader');lw=no(nt,'ShaderNodeLayerWeight');lw.inputs[0].default_value=.35;fa=no(nt,'ShaderNodeMath',operation='MULTIPLY_ADD');nt.links.new(lw.outputs['Facing'],fa.inputs[0]);fa.inputs[1].default_value=.30;fa.inputs[2].default_value=1;fa.use_clamp=True;nt.links.new(fa.outputs[0],mx.inputs[0]);nt.links.new(tr.outputs[0],mx.inputs[1]);nt.links.new(bs.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],out.inputs[0]);c.materials.append(m)
    # chifre de verdade: creme na raiz, escuro na ponta, com fibras no comprimento e anéis leves perto da raiz
    tc=no(nt,'ShaderNodeTexCoord');sx=no(nt,'ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Object'],sx.inputs[0]);ab=no(nt,'ShaderNodeMath',operation='ABSOLUTE');nt.links.new(sx.outputs[0],ab.inputs[0])
    mp=no(nt,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(9,95,95);nt.links.new(tc.outputs['Object'],mp.inputs[0]);n1=no(nt,'ShaderNodeTexNoise');n1.inputs['Scale'].default_value=1;n1.inputs['Detail'].default_value=6;nt.links.new(mp.outputs[0],n1.inputs['Vector'])
    n2=no(nt,'ShaderNodeTexNoise');n2.inputs['Scale'].default_value=11;n2.inputs['Detail'].default_value=4;nt.links.new(tc.outputs['Object'],n2.inputs['Vector'])
    q=no(nt,'ShaderNodeMath',operation='MULTIPLY_ADD');nt.links.new(n2.outputs[0],q.inputs[0]);q.inputs[1].default_value=.16;nt.links.new(ab.outputs[0],q.inputs[2]);q2=no(nt,'ShaderNodeMapRange');nt.links.new(q.outputs[0],q2.inputs[0]);q2.inputs[1].default_value=.28;q2.inputs[2].default_value=.60
    cr=rampa(nt,q2.outputs[0],(0,(.40,.29,.17)),(.35,(.30,.20,.11)),(.68,(.12,.075,.045)),(1,(.030,.022,.018)));fb=rampa(nt,n1.outputs[0],(.30,(.45,.45,.45)),(.72,(1.25,1.25,1.25)))
    ml=no(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');e=[i for i in ml.inputs if i.type=='RGBA'];ml.inputs[0].default_value=.85;nt.links.new(cr,e[0]);nt.links.new(fb,e[1]);nt.links.new([o for o in ml.outputs if o.type=='RGBA'][0],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=.48;bs.inputs['Coat Weight'].default_value=.12;bp=no(nt,'ShaderNodeBump');bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.004;nt.links.new(n1.outputs[0],bp.inputs['Height']);nt.links.new(bp.outputs[0],bs.inputs['Normal'])
    estudio((0,0,0),1.0)
    def quadro(f):
        u=vai(f);fa.inputs[2].default_value=1-.95*suave(f,24,58);a=-.55+.38*u;z=suave(f,22,NF+4);p=V((math.sin(a)*3.1,-math.cos(a)*3.1,1.0)).lerp(V((-.75,-1.30,.50)),z);al=V((0,0,.02)).lerp(V((-.30,.02,.13)),z);mira(p,al,50)
    Q=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',Q);Q=Q.reshape(-1,3);Q=Q[(Q[:,0]<-.33)&(Q[:,0]>-.40)&(Q[:,2]>0)].mean(0).tolist();PT={'osso':lambda f:V(Q)}
elif T=='R':   # rinoceronte: o chifre só pousa em cima do nariz
    me,=pecas('cranio_rino');osso(me);o=obj('rino',me)
    ch=Chifre(L=.54,R=.125,curva=.42);c2=Chifre(L=.23,R=.085,curva=.30);estudio((-.1,0,.15),1.05)
    BASE=V((-.385,.0,.215));B2=V((-.155,.0,.125))
    def quadro(f):
        u=vai(f);d=1-suave(f,22,74);ch.o.location=BASE+V((-.05,0,.24))*d;ch.o.rotation_euler=(0,-.42-.10*d,0);d2=1-suave(f,34,84);c2.o.location=B2+V((0,0,.20))*d2;c2.o.rotation_euler=(0,-.12,0)
        a=-.42+.30*u;mira((math.sin(a)*2.7-.08,-math.cos(a)*2.7,.42),(-.03-.10*u,0,.20),46+8*u)
    PT={'chifre':lambda f:ch.o.matrix_world@V((.06,-.06,.30)),'nariz':lambda f:V((-.40,-.06,.19))}
elif T=='H':   # corta a ponta e mergulha no corte
    N=170;baixo=Chifre(L=1,R=.19,s1=.40,tampa=N-1);cima=Chifre(L=1,R=.19,s0=.40,tampa=0);sc=baixo.centro(np.array([.40]))[0];ei=baixo.eixo(np.array([.40]))[0][0];estudio((.15,0,.5),1.2)
    def quadro(f):
        k=suave(f,30,62);cima.o.location=V(ei)*.42*k+V((.05,.10,0))*k;cima.o.rotation_euler=(0,.35*k,0);e=suave(f,38,NF+6);a=-.35+.25*f/NF
        p0=V((math.sin(a)*3.0+.15,-math.cos(a)*3.0,1.05));p1=V(sc)+V(ei)*.62+V((-.08,-.30,.06));mira(p0.lerp(p1,e),V((.15,0,.47)).lerp(V(sc),suave(f,20,70)),60)
    PT={'corte':lambda f:V(sc)}
elif T=='M':   # milhares de tubinhos
    # como no microscópio: cada tubinho é um rolo de lâminas finas em volta de um canal, e a queratina preenche os vãos
    CO=((.40,.205,.072),(.31,.145,.048),(.49,.275,.105))
    def altura(x,y):return .95*noise.noise(V((x*.21,y*.21,0)))
    def tubo(k):
        n=72;a=np.linspace(0,2*np.pi,n,endpoint=False);p1,p2,p3=g.uniform(0,6.28,3);ir=1+.045*np.sin(2*a+p1)+.035*np.sin(3*a+p2)+.018*np.sin(5*a+p3);fu=g.uniform(.17,.225)
        an=[(.52,-3.5),(.52,-1.6),(.518,-.045),(.512,-.018),(.498,-.003)]+[(q,.004+.0035*math.sin(q*140+k)+.02*(.5-q)) for q in np.linspace(.475,fu+.03,16)]+[(fu+.012,.004),(fu,-.014),(fu*.96,-.06),(fu*.94,-1.6),(.001,-1.62)]
        P=[(R*i*math.cos(t),R*i*math.sin(t),z) for R,z in an for t,i in zip(a,ir)];F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(an)-1) for j in range(n)];m=bpy.data.meshes.new('t');m.from_pydata(P,[],F);m.polygons.foreach_set('use_smooth',[True]*len(F));m.materials.append(MT[k%3]);return m
    MT=[]
    for c in CO+((.115,.058,.026),):
        massa=len(MT)==3;m=mat('tubo',c,.58);nt=m.node_tree;b=nt.nodes['Principled BSDF'];tc=no(nt,'ShaderNodeTexCoord');sx=no(nt,'ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Object'],sx.inputs[0]);oi=no(nt,'ShaderNodeObjectInfo');M=lambda op,x,y:mth(nt,op,x,y)
        cx=no(nt,'ShaderNodeCombineXYZ');nt.links.new(sx.outputs[0],cx.inputs[0]);nt.links.new(sx.outputs[1],cx.inputs[1]);le=no(nt,'ShaderNodeVectorMath',operation='LENGTH');nt.links.new(cx.outputs[0],le.inputs[0]);av=no(nt,'ShaderNodeVectorMath',operation='ADD');nt.links.new(tc.outputs['Object'],av.inputs[0])
        if not massa:nt.links.new(oi.outputs['Location'],av.inputs[1])
        def ru(e,d,r=.6,z=1):
            q=no(nt,'ShaderNodeMapping');q.inputs['Scale'].default_value=(1,1,z);nt.links.new(av.outputs[0],q.inputs[0]);n=no(nt,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=e;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=r;nt.links.new(q.outputs[0],n.inputs['Vector']);return n.outputs[0]
        n1,n2,fb=ru(3.2,4),ru(26,6,.7),ru(16,6,.65,.08)
        if massa:h=n2;cor=mix(nt,n1,tuple(x*.55 for x in c),tuple(x*1.7 for x in c));cor=mult(nt,cor,rampa(nt,n2,(.35,(.6,.6,.6)),(.65,(1.35,1.3,1.2))))
        else:
            fa=M('ADD',M('MULTIPLY',le.outputs['Value'],105),M('MULTIPLY',n1,17));an=M('ADD',M('MULTIPLY',M('SINE',fa,0),.5),.5);finas=M('ADD',M('MULTIPLY',M('SINE',M('MULTIPLY',fa,2.7),0),.5),.5)
            topo=mix(nt,an,tuple(x*.80 for x in c),tuple(x*1.28 for x in c));topo=mult(nt,topo,rampa(nt,finas,(0,(.80,.78,.76)),(1,(1.12,1.12,1.1))));topo=mult(nt,topo,rampa(nt,n2,(.30,(.62,.60,.58)),(.68,(1.25,1.22,1.18))));topo=mult(nt,topo,rampa(nt,le.outputs['Value'],(.16,(.45,.34,.26)),(.27,(1.08,1.05,1)),(.44,(1,1,1)),(.53,(.60,.52,.45))))
            va=no(nt,'ShaderNodeMapRange');va.inputs[3].default_value=.78;va.inputs[4].default_value=1.25;nt.links.new(oi.outputs['Random'],va.inputs[0]);vc=no(nt,'ShaderNodeCombineXYZ')
            for i in range(3):nt.links.new(va.outputs[0],vc.inputs[i])
            lado=mix(nt,rampa(nt,fb,(.36,(0,0,0)),(.62,(1,1,1))),tuple(x*.38 for x in c),tuple(x*1.15 for x in c));ma=no(nt,'ShaderNodeMapRange');ma.inputs[1].default_value=-1.2;ma.inputs[2].default_value=-.05;nt.links.new(sx.outputs[2],ma.inputs[0]);lado=mix(nt,ma.outputs[0],(.012,.005,.002),lado);et=M('GREATER_THAN',sx.outputs[2],-.035);cor=mult(nt,mix(nt,et,lado,topo),vc.outputs[0]);cor=mix(nt,M('MULTIPLY',M('LESS_THAN',le.outputs['Value'],.30),M('LESS_THAN',sx.outputs[2],-.5)),cor,(.012,.005,.002));h=M('ADD',M('MULTIPLY',an,.16),M('ADD',M('MULTIPLY',finas,.06),M('MULTIPLY',n2,.75)))
        nt.links.new(cor,b.inputs['Base Color']);bp=no(nt,'ShaderNodeBump');bp.inputs['Strength'].default_value=.55;bp.inputs['Distance'].default_value=.030;nt.links.new(h,bp.inputs['Height']);nt.links.new(bp.outputs[0],b.inputs['Normal']);b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=.05;b.inputs['Subsurface Weight'].default_value=.35;b.inputs['Subsurface Radius'].default_value=(.28,.11,.04);b.inputs['Coat Weight'].default_value=.16;b.inputs['Coat Roughness'].default_value=.32;MT.append(m)
    V3=[tubo(k) for k in range(12)]
    for i in range(-34,35):
        for j in range(-16,58):
            x=i+.5*(j%2);y=j*.866;z=altura(x,y)+g.normal(0,.10)+(g.uniform(.3,.8) if g.random()<.05 else 0);o=bpy.data.objects.new('t',V3[int(g.integers(12))]);o.location=(x+g.normal(0,.03),y+g.normal(0,.03),z);o.rotation_euler=(g.normal(0,.02),g.normal(0,.02),g.uniform(0,6.28));e=g.uniform(.93,1.03);o.scale=(e,e,1);col.objects.link(o)
    A=[(x*.5,y*.5) for y in range(-34,102) for x in range(-70,71)];ch=bpy.data.meshes.new('massa');ch.from_pydata([(x,y,altura(x,y)-.52+.10*noise.noise(V((x*1.3,y*1.3,7)))) for x,y in A],[],[(r*141+q,r*141+q+1,(r+1)*141+q+1,(r+1)*141+q) for r in range(135) for q in range(140)]);ch.polygons.foreach_set('use_smooth',[True]*len(ch.polygons));ch.materials.append(MT[3])
    # a massa não pode tapar os canais: fica só fora dos tubinhos (recortada pelo próprio material)
    nt=MT[3].node_tree;out=nt.nodes['Material Output'];obj('massa',ch)
    luz((-9,16,7),(0,6,0),5,3600,(1,.72,.42));luz((10,12,6),(0,6,0),4,2100,(.55,.75,1));luz((-3,-6,9),(0,3,0),6,520,(1,.88,.72));w.node_tree.nodes['Background'].inputs[1].default_value=.25
    def quadro(f):
        u=vai(f,.8);mira(V((.4,-1.6,8.2)).lerp(V((-1.8,-.6,3.6)),u),V((.2,1.4,0)).lerp(V((-.7,4.0,.1)),u),30,.45+.25*u,V((.2,1.6,.2)).lerp(V((-1.2,3.0,.2)),u))
    PT={'tubo':lambda f:V((-.5+0*f,3.464,.05))}
elif T=='L':   # chifre e lápis, cortados ao meio: o miolo fica, o resto gasta
    ch=Chifre(L=1.0,R=.19,curva=.38,meia=True);ch.o.location=(-.30,0,0);ch.o.rotation_euler=(0,0,.30)
    class Lapis:
        L=1.02;R=.105
        def __init__(k):
            k.z=np.linspace(0,1,150)**.8*k.L;n=61;k.n=n;k.a=np.linspace(0,np.pi,n);m=len(k.z);q=[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(m-1) for j in range(n-1)];nb=len(q);k.u=np.linspace(-1,1,60);o=m*n;q+=[(o+i*60+j,o+i*60+j+1,o+(i+1)*60+j+1,o+(i+1)*60+j) for i in range(m-1) for j in range(59)];k.me=bpy.data.meshes.new('lapis');k.me.from_pydata(np.zeros((o+m*60,3)).tolist(),[],q);k.me.polygons.foreach_set('use_smooth',[False]*len(q));k.me.color_attributes.new('cor','FLOAT_COLOR','POINT');k.o=obj('lapis',k.me);M=mat('lapis',rug=.38,Coat_Weight=.3);nt=M.node_tree;a=no(nt,'ShaderNodeAttribute',attribute_name='cor');b=nt.nodes['Principled BSDF'];mp=no(nt,'ShaderNodeTexCoord');mm=no(nt,'ShaderNodeMapping');mm.inputs['Scale'].default_value=(60,60,4);nt.links.new(mp.outputs['Object'],mm.inputs[0]);nz=no(nt,'ShaderNodeTexNoise');nz.inputs['Scale'].default_value=1;nt.links.new(mm.outputs[0],nz.inputs['Vector']);x=no(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');qq=[i for i in x.inputs if i.type=='RGBA'];x.inputs[0].default_value=.55;nt.links.new(a.outputs['Color'],qq[0]);nt.links.new(rampa(nt,nz.outputs[0],(.35,(.6,.55,.5)),(.65,(1.1,1.1,1.1))),qq[1]);nt.links.new([o_ for o_ in x.outputs if o_.type=='RGBA'][0],b.inputs['Base Color']);k.me.materials.append(M)
        def muda(k,w):
            z=k.z;cone=(k.L-z)*(.34+3.4*w**1.5)+.004+k.R*1.3*w;hexa=k.R*math.cos(math.pi/6)/np.cos((k.a+math.pi/6)%(math.pi/3)-math.pi/6);G=k.R*.30
            r=np.minimum(hexa[None],cone[:,None]);P=np.stack([r*np.cos(k.a),r*np.sin(k.a),np.broadcast_to(z[:,None],r.shape)],-1).reshape(-1,3);cor=np.where((r<hexa[None]-1e-5)[...,None],np.where((r<G)[...,None],(.11,.11,.125),(.66,.42,.21)),(.85,.42,.03)).reshape(-1,3)
            e=np.minimum(k.R,cone)[:,None]*k.u[None];P2=np.stack([e,0*e,np.broadcast_to(z[:,None],e.shape)],-1).reshape(-1,3);c2=np.where((np.abs(e)<G)[...,None],(.075,.075,.09),np.where((np.abs(e)>k.R*.955)[...,None],(.85,.42,.03),(.68,.44,.23))).reshape(-1,3)
            zz=P[:,2:3];cor=np.where(zz<.085,(.80,.22,.20),np.where(zz<.165,(.50,.50,.52),cor));zz=P2[:,2:3];c2=np.where(zz<.085,(.86,.30,.27),np.where(zz<.165,(.42,.42,.44),c2))
            k.me.vertices.foreach_set('co',np.concatenate([P,P2]).astype('f').ravel());c=np.concatenate([cor,c2]);k.me.color_attributes['cor'].data.foreach_set('color',np.concatenate([c,np.ones((len(c),1))],1).astype('f').ravel());k.me.update()
    la=Lapis();la.o.rotation_euler=(0,0,.62);estudio((.05,0,.5),1.25)
    # lascas que caem enquanto gasta
    lm=bpy.data.meshes.new('lasca');lm.from_pydata([(-1,0,0),(1,-.2,.1),(.8,.5,-.1),(-.7,.45,.2)],[],[(0,1,2,3)]);lm.materials.append(mat('lasca',(.46,.27,.12),.6));LA=[]
    for i in range(170):
        so=g.uniform(.35,.97);ph=g.uniform(-2.6,-.5);o=obj('la',lm);LA.append((o,g.uniform(150,214),so,ph,g.uniform(.004,.011),g.normal(0,1,3)))
    def quadro(f):
        w=1-suave(f,146,226);ch.muda(w);la.muda(w);ch.o.rotation_euler=(0,0,.30+.30*math.sin(6.28319*f/170-1.1));la.o.rotation_euler=(0,0,.62+.26*math.sin(6.28319*f/170-1.9));k=suave(f,72,112);la.o.location=(.34+1.0*(1-k),0,.0);u=vai(f,.3)
        z=suave(f,60,120);mira(V((-.12-.05*u,-3.1,.62)).lerp(V((.06,-3.55,.62)),z),V((-.10,0,.50)).lerp(V((.05,0,.50)),z),60)
        for o,t0,so,ph,e,gi in LA:
            t=(f-t0)/FPS;o.hide_render=not 0<t<1.1
            if o.hide_render:continue
            c0=ch.centro(np.array([so]))[0];rr=ch.raio(np.array([so]),max(0,1-suave(t0,146,226)))[0];n=ch.eixo(np.array([so]))[1][0];q=V((c0+rr*(math.cos(ph)*n+math.sin(ph)*np.array([0,1.,0]))).tolist())+ch.o.location
            o.location=q+V((math.cos(ph)*.22*t,-.25*t,.10*t-1.3*t*t));o.scale=(e*min(1,(1.1-t)*4),)*3;o.rotation_euler=tuple(gi*(1+4*t))
    PT={'miolo':lambda f:ch.o.matrix_world@V(ch.centro(np.array([.33]))[0].tolist()),'fora':lambda f:ch.o.matrix_world@V((ch.centro(np.array([.22]))[0]-.8*ch.raio(np.array([.22]),0)[0]*ch.eixo(np.array([.22]))[1][0]).tolist()),'lapis':lambda f:la.o.location+V((0,0,.30)),'ponta':lambda f:ch.o.matrix_world@V(ch.centro(np.array([1.]))[0].tolist())}
elif T=='V':   # o corte, acima da raiz
    with bpy.data.libraries.load(D+'rino_pose.blend') as (a,b_):b_.meshes=['corpo','ponta'];
    corpo,ponta=[obj(m.name,m) for m in b_.meshes];K=json.load(open(D+'rino_pose.json'));CO,EI,CA,LF=V(K['corte']),V(K['eixo']),V(K['cabeca']),V(K['lado']);FR=V(K['frente']);estudio(CA,1.5,1.0)
    an=bpy.data.meshes.new('anel');tm=corpo.data.materials[1];tm.use_nodes=True;nt=tm.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.6;ge=no(nt,'ShaderNodeNewGeometry');sb=no(nt,'ShaderNodeVectorMath',operation='DISTANCE');nt.links.new(ge.outputs['Position'],sb.inputs[0]);sb.inputs[1].default_value=CO;nt.links.new(rampa(nt,sb.outputs['Value'],(.022,(.10,.05,.03)),(.042,(.50,.30,.13)),(.072,(.42,.24,.10)),(.085,(.16,.09,.05))),b.inputs['Base Color'])
    for o_ in(corpo,ponta):
        if len(o_.data.materials)>1:o_.data.materials[1]=tm
    n=96;q=EI.to_track_quat('Z','Y');R=K['raio'];P=[];F=[]
    for z_ in(-.004,.004):
        for i in range(n):P.append(CO+q@V((math.cos(i/n*6.28319)*R[0]*1.07,math.sin(i/n*6.28319)*R[1]*1.07,z_)))
    F=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)];an.from_pydata([tuple(p) for p in P],[],F);mm=mat('luz',(0,0,0),1);bs=mm.node_tree.nodes['Principled BSDF'];bs.inputs['Emission Color'].default_value=(1,.55,.12,1);an.materials.append(mm);anel=obj('anel',an);U0=V((0,0,1));FORMA={}
    for o_ in(corpo,ponta):
        m_=o_.data;k=len(m_.vertices);a=np.empty(k*3,'f');m_.vertices.foreach_get('co',a);D_={}
        for nm in('pisca','orelhaL','orelhaR','gx','gy','gz'):x=np.empty(k*3,'f');m_.attributes[nm].data.foreach_get('vector',x);D_[nm]=x
        FORMA[o_.name]=(a,D_)
    cc=FORMA['corpo'][0].reshape(-1,3);IC=int(np.linalg.norm(cc-np.array(CO),axis=1).argmin())
    def vira(x,t0,s1=.16,fi=.3,de=.45):h=lambda v:min(1,max(0,v))**2*(3-2*min(1,max(0,v)));return h((x-t0)/s1)*(1-h((x-t0-s1-fi)/de))
    def pesos(f):
        x=f/FPS;sn=lambda p,a:math.sin(6.28319*x/p+a);return {'gx':.8*sn(3.7,.4),'gy':.6*sn(5.1,1.1),'gz':1.0*sn(4.3,2.0),'orelhaL':.12*sn(2.9,1)+vira(x,.8)+vira(x,5.6),'orelhaR':.12*sn(3.1,-1)+vira(x,2.6)+vira(x,7.4),'pisca':vira(x,1.7,.10,.03,.16)+vira(x,6.4,.10,.03,.16)}
    def quadro(f):
        W=pesos(f)
        for o_ in(corpo,ponta):
            a,D_=FORMA[o_.name];o_.data.vertices.foreach_set('co',a+sum(w_*D_[k_] for k_,w_ in W.items()));o_.data.update()
        global DC;DC=V(sum(w_*FORMA['corpo'][1][k_].reshape(-1,3)[IC] for k_,w_ in W.items()).tolist());anel.location=DC
        bs.inputs['Emission Strength'].default_value=9*suave(f,62,78)*(1-suave(f,120,136));anel.hide_render=not 60<f<137;k=suave(f,112,160);ponta.location=EI*.55*k+U0*.15*k;ponta.rotation_euler=(0,0,.0);ponta.hide_render=k>.995
        u=vai(f,.3);a=-.10+.34*u;d=(LF*math.cos(a)+FR*math.sin(a+.55)).normalized();z=suave(f,128,190);mira(CA+d*(4.4-.5*u+.75*z)+U0*.12,CA-FR*.10+U0*(.10-.17*z),80)
    PT={'corte':lambda f:CO+DC,'raiz':lambda f:CO+DC-EI*.10}
