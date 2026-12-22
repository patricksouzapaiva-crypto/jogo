# continua cena_soco.py: câmera, fundo pintado, efeitos desenhados e render
cam=camera(60,8);cam.data.dof.use_dof=False;cam.data.clip_end=300
def fundo(arq,dist=90,folga=1.16):
    im=imagem(arq);h=2*dist*math.tan(cam.data.angle_y/2)*folga;w=h*im.size[0]/im.size[1];o=objeto('fundo',[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],None,None);u=o.data.uv_layers.new(name='UVMap');u.data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],float));m=bpy.data.materials.new('fundo');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();i=no(nt,'ShaderNodeTexImage');i.image=im;e=no(nt,'ShaderNodeEmission');nt.links.new(i.outputs[0],e.inputs[0]);nt.links.new(e.outputs[0],no(nt,'ShaderNodeOutputMaterial').inputs[0]);o.data.materials.append(m);o.parent=cam;o.location=(0,0,-dist);return o,h
FU,HF=fundo(PT+'mar_ok.png')
# ---- bolhas ----
nu,nv=14,20;th=np.linspace(0,pi,nu);ph=np.linspace(0,tau,nv,endpoint=False);A_,B_=np.meshgrid(th,ph,indexing='ij');ESF=np.stack([np.sin(A_)*np.cos(B_),np.sin(A_)*np.sin(B_),np.cos(A_)],-1)
mb=bpy.data.materials.new('bolha');mb.use_nodes=True;nt=mb.node_tree;nt.nodes.clear();g=no(nt,'ShaderNodeNewGeometry');dp=no(nt,'ShaderNodeVectorMath',operation='DOT_PRODUCT');nt.links.new(g.outputs['Normal'],dp.inputs[0]);nt.links.new(g.outputs['Incoming'],dp.inputs[1]);f=matematica(nt,'SUBTRACT',1.,dp.outputs['Value'])
def dg(x,c,w):n=no(nt,'ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');n.inputs[1].default_value=c-w;n.inputs[2].default_value=c+w;nt.links.new(x,n.inputs[0]);return n.outputs[0]
hl=no(nt,'ShaderNodeVectorMath',operation='DOT_PRODUCT');nt.links.new(g.outputs['Normal'],hl.inputs[0]);hl.inputs[1].default_value=Vector((-.55,-.62,.62)).normalized();al=matematica(nt,'MINIMUM',matematica(nt,'ADD',matematica(nt,'ADD',matematica(nt,'MULTIPLY',dg(f,.60,.05),.85),.10),dg(hl.outputs['Value'],.93,.012)),1.);al=matematica(nt,'MULTIPLY',al,matematica(nt,'SUBTRACT',1.,g.outputs['Backfacing']));e=no(nt,'ShaderNodeEmission');e.inputs[0].default_value=(*lin(hexa('#f4fffa')),1);t=no(nt,'ShaderNodeBsdfTransparent');x=no(nt,'ShaderNodeMixShader');nt.links.new(al,x.inputs[0]);nt.links.new(t.outputs[0],x.inputs[1]);nt.links.new(e.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],no(nt,'ShaderNodeOutputMaterial').inputs[0])
b0=objeto('bolha0',ESF,grade(nu,nv),None,mb);b0.hide_render=True;rg=np.random.default_rng(8)
def bolha(x,v,r,q0,vida):
    o=bpy.data.objects.new('bolha',b0.data);s.collection.objects.link(o);some(o,q0,q0+int(vida*FPS));x=Vector(x);v=Vector(v);f=rg.uniform(0,6)
    for q in range(q0,min(N,q0+int(vida*FPS))+1):
        u=(q-q0)/FPS;k=min(1,.35+u*7);w=1+.10*math.sin(u*9+f);o.location=x+Vector((.05*math.sin(u*4+f),.05*math.cos(u*3.3+f),0))*min(1,u*2);o.scale=(r*k*w,r*k*w,r*k*(2-w));o.keyframe_insert('location',frame=q);o.keyframe_insert('scale',frame=q);v=v+(Vector((0,0,.95+3*r))-v)*min(1,dt*3.6);x=x+v*dt*(.12 if q<qb+3 and q0>=qb else 1)
for i in range(46):
    d=Vector(rg.normal(0,1,3)).normalized();d.z=abs(d.z)*.7;bolha(HIT+d*.12,d*rg.uniform(2,8),rg.choice([.022,.035,.05,.075,.11],p=[.3,.3,.2,.13,.07]),qb,rg.uniform(1.0,3.4))
for i in range(26):bolha((rg.uniform(-5,3),rg.uniform(-1.5,4),rg.uniform(0,.5)),(0,0,.5),rg.uniform(.018,.05),max(1,int(rg.uniform(-10,N-20))),rg.uniform(2.5,4))
# ---- poeira de areia: nuvenzinhas desenhadas ----
mp=anime('poeira','#f7ebca',sombra='#c7b193',forca=.6,corte=.16,rim=0,pincel=.05,quente=.1);pv=ESF*(1+.16*(ruido3(ESF,1.6,3,2)-.5)[...,None]*2);p0=objeto('p0',pv,grade(nu,nv),None,mp,sub=1);p0.hide_render=True
def puff(x,v,r,q0,vida):
    o=p0.copy();s.collection.objects.link(o);o.animation_data_clear();n=int(vida*FPS);some(o,q0,q0+n);x=Vector(x);v=Vector(v);a=rg.uniform(0,6)
    for q in range(q0,min(N,q0+n)+1):
        u=(q-q0)/n;k=r*(1-(1-min(1,u*2.4))**3)*(1-u**2.2);o.location=x;o.scale=(k,k,k*.86);o.rotation_quaternion=Quaternion((0,0,1),a+u);[o.keyframe_insert(c,frame=q) for c in('location','scale','rotation_quaternion')];x=x+v*dt;v=v*(1-dt*4)+Vector((0,0,.10))*dt
for i in range(20):a=i/20*tau+rg.uniform(-.1,.1);puff((HIT.x-.35+.55*math.cos(a),HIT.y+.55*math.sin(a),.04),(3.0*math.cos(a)*rg.uniform(.6,1),3.0*math.sin(a)*rg.uniform(.6,1),.35),rg.uniform(.13,.30),qb+rg.integers(0,3),rg.uniform(.7,1.3))
for q in range(2,int((PARA+.2)*FPS)): # um sopro a cada pisada
    a,b=EX[q-1]['pes'],EX[q]['pes']
    for k in a:
        if a[k].z>.015 and b[k].z<=.015:puff((b[k].x,b[k].y,.02),(.25,0,.12),.085,q+1,.5);puff((b[k].x+.08,b[k].y-.05,.02),(.4,-.1,.1),.06,q+1,.42)
# ---- planos de câmera ----
def olhar_cam(t):
    if t<CORTE1:u=t/CORTE1;u=u*u*(3-2*u);return Vector((-10.2+1.9*u,-11.4+2.2*u,2.0-.35*u)),Vector((-.55-1.2*u,0,1.55-.08*u)),0
    if t<CORTE2:u=(t-CORTE1)/(CORTE2-CORTE1);return Vector((-6.15+.42*u,-3.35+.28*u,1.55)),Vector((-1.70,-.06,1.62+.03*u)),0
    u=min(1,(t-CORTE2)/(SOCO-CORTE2));k=max(0,t-BATE);b=Vector((-4.9,-12.0+.8*u,1.25)),Vector((-2.22,-.1,1.38));z=E.curva(K((0,0),(1.25,0),(2.5,1)),k);b=(b[0].lerp(Vector((-5.2,-7.2,1.45)),float(z)),b[1].lerp(Vector((-1.35,-.05,1.50)),float(z)))
    tr=math.exp(-k*6.5)*.13 if t>=BATE-1e-6 else 0;return b[0],b[1]+Vector((tr*math.sin(k*95+1),0,tr*math.cos(k*78))),tr*.12*math.sin(k*60)
# ---- risco do golpe e estrela do impacto (virados para a câmera) ----
def luzchapa(nome,cor,alfa):
    m=brilho(nome,cor,1.);m.node_tree.nodes['MIX'].inputs[0].default_value=alfa;return m
cl,ca,_=olhar_cam(BATE);nv_=(ca-cl).normalized();arco=[]
def mistura(a,b,u):
    r=dict(b)
    for k,v in b.items():
        if k in('pes','olhar'):continue
        if isinstance(v,(int,float)) and not isinstance(v,bool):r[k]=a[k]*(1-u)+v*u
        elif isinstance(v,(tuple,list)) and a.get(k) is not None:r[k]=[p*(1-u)+w*u for p,w in zip(a[k],v)]
    return r
for i in range(37):
    f=(qb-4)+3*i/36;j=int(min(f,qb-2));arco.append(E.montar(P,mistura(EX[j],EX[j+1],f-j))['martelod']@Vector((-.10,0,0)))
for nome,cor,al,la,ini,fim_,dz,q0,q1 in(('r0','#c8f6ff',.55,.22,4,25,.03,qb-1,qb),('r1','#bff4ff',.55,.26,6,37,.03,qb,qb+2),('r2','#ffffff',.80,.17,15,37,0,qb,qb+2),('r3','#fff3a8',.95,.06,20,37,-.02,qb,qb+2)):
    p=arco[ini:fim_];V=[]
    for i,x in enumerate(p):
        tg=(p[min(i+1,len(p)-1)]-p[max(i-1,0)]);nn=tg.cross(nv_);nn=nn.normalized() if nn.length>1e-6 else Vector((0,0,1));w=la*(i/(len(p)-1))**.8;V+=[x+nn*w+nv_*(.34-dz),x-nn*w+nv_*(.34-dz)]
    o=objeto(nome,V,grade(len(p),2,False),None,luzchapa(nome,cor,al));some(o,q0,q1)
def estrela(nome,pt,R,r,cor,al,seed,dz,q0,q1,esc):
    rr=np.random.default_rng(seed);qx=nv_.to_track_quat('-Z','Y');V=[HIT-nv_*(.55+dz)];n=pt*2
    for i in range(n):a=tau*i/n+rr.uniform(-.05,.05);k=(R*rr.uniform(.6,1.15) if i%2==0 else r);V.append(V[0]+qx@Vector((k*math.cos(a),k*math.sin(a),0)))
    ob=objeto(nome,[v-V[0] for v in V],[(0,1+i,1+(i+1)%n) for i in range(n)],None,luzchapa(nome,cor,al));ob.location=V[0];some(ob,q0,q1)
    for q,k in esc:ob.scale=(k,k,k);ob.keyframe_insert('scale',frame=q)
estrela('e1',15,1.25,.40,'#8fe8ff',.75,2,0,qb,qb+4,((qb,.75),(qb+2,1.15),(qb+4,.6)));estrela('e2',13,.95,.30,'#fff2a0',1.,3,.03,qb,qb+4,((qb,.8),(qb+2,1.1),(qb+4,.35)));estrela('e3',11,.62,.22,'#ffffff',1.,4,.06,qb,qb+3,((qb,1.),(qb+3,.4)))
# ---- recife ----
MR=anime('recife',sombra='#5a6fb0',forca=.62,rim=.25,pincel=.08,agua=.25,nevoa=.035,afasta=14);LT=tinta('t_recife','#4a3560');LV=tinta('t_verde','#1f4a44');REC=[]
def por(o,loc,g=0,esc=1.,bal=0,linha=LT,esp=.016):
    for i,x in enumerate(o if isinstance(o,list) else [o]):
        v=Vector(loc)+Vector(x.location)*esc;x.location=v;x.rotation_quaternion=Quaternion((0,0,1),g)@x.rotation_quaternion;x.scale=(esc,)*3
        if bal:R.balancar(x,N,FPS,bal,i*.55+loc[0])
        contorno(x,linha,esp/esc);REC.append(x)
# vista: a câmera olha de (-x,-y) para o centro; fundo fica em +y/+x
por(R.rocha('ro1',MR,'coast_rocks_05',5.2,(0,0,0),.6),(3.2,7.2,0));por(R.rocha('ro2',MR,'boulder_01',3.0,(0,0,0),2.),(-2.4,8.6,0));por(R.rocha('ro3',MR,'rock_07',2.2,(0,0,0),1.),(6.6,3.2,0));por(R.rocha('ro4',MR,'rock_09',1.3,(0,0,0),.3),(.2,4.9,0))
por(R.ramoso('cr1',MR,4,1.5),(1.4,6.0,0),.4,1.25);por(R.ramoso('cr2',MR,9,1.1,('#d8703a','#ffa060','#ffe0a8'),ang=.7),(-1.3,7.2,0),0,1.2);por(R.leque('lq1',MR,3,1.6),(4.7,5.2,.2),-.75,1.35,.05);por(R.leque('lq2',MR,6,1.4,('#c8503a','#ff8a5a','#ffd0a0')),(-3.9,9.4,0),-.5,1.5,.05);por(R.tubos('tb1',MR,2),(2.9,4.6,0),0,1.25);por(R.tubos('tb2',MR,7,.8,('#7a5ab0','#b48ad8','#f0d0f0'),6),(-.6,9.2,0),0,1.4);por(R.cerebro('cb1',MR,5),(.1,5.6,0),0,1.15);por(R.cerebro('cb2',MR,8,.5,('#c07a8a','#f5b0a0','#fff0d0')),(5.6,6.4,0),0,1.6);por(R.ramoso('cr3',MR,15,.9,('#6a7ad0','#90b8f0','#e0f8ff'),ang=.6),(-5.2,8.2,0),1,1.2)
for i,(x,y,h) in enumerate(((3.9,6.6,2.7),(-2.2,9.6,2.4),(6.0,4.4,2.2),(-4.9,10.2,2.8),(1.0,8.6,2.6))):por(R.alga(f'al{i}',MR,20+i,h),(x,y,0),i*.7,1.,.55,LV,.013)
# primeiro plano: folhas e pedras escuras na beirada do quadro
def frente(q0,q1,cam_,alvo_,itens):
    """Peças perto da lente, só naquele plano (como no estúdio): (objeto(s), distância, lado, escala, balanço)."""
    d=(alvo_-cam_);d.z=0;d.normalize();lt=Vector((-d.y,d.x,0))*-1
    for o,dist,la,esc,bal,ln in itens:
        n=len(REC);por(o,(cam_+d*dist+lt*la)*1.*Vector((1,1,0)) if False else (cam_.x+d.x*dist+lt.x*la,cam_.y+d.y*dist+lt.y*la,-.03),0,esc,bal,ln)
        for x in REC[n:]:some(x,q0,q1)
c_,a_,_=olhar_cam(CORTE1-.01);frente(1,int(CORTE1*FPS)+2,c_,a_,((R.ramoso('f1',MR,31,.8,('#c0486a','#f07a90','#ffc8c0'),ang=.7),6.1,1.05,.80,0,LT),(R.cerebro('f2',MR,12,.5,('#3f8a9a','#7fd0b8','#e0f8d0')),6.3,.55,.62,0,LT),(R.alga('f3',MR,44,1.5),6.6,-1.35,.9,.5,LV),(R.rocha('f4',MR,'rock_09',1.1,(0,0,0),1.),6.9,-1.25,1.,0,LT)))
c_,a_,_=olhar_cam(BATE);frente(int(CORTE2*FPS)+1,N+9,c_,a_,((R.ramoso('f6',MR,33,.7,('#d8703a','#ffa060','#ffe0a8'),ang=.8),6.0,-1.05,.7,0,LT),(R.cerebro('f7',MR,15,.45,('#8a5ab0','#c890e0','#ffe0ff')),6.6,.62,.6,0,LT)))
SR=sombras(REC,sombra_)
print('cena pronta',round(time.time()-t0,1),'s, objetos',len(bpy.data.objects),flush=True);os.makedirs('/dev/shm/bl/q',exist_ok=True)
for q in range(INI,min(FIM,N)+1,PASSO):
    arq=f'/dev/shm/bl/q/{q:05d}.png'
    if os.path.exists(arq) and '--refaz' not in sys.argv:continue
    s.frame_set(q);t=(q-1)/FPS;a,b,r=olhar_cam(t);mirar(cam,a,b,r);FU.location=(0,-HF*.02,-90)
    for w in TEMPO:w.outputs[0].default_value=t*.55
    k=time.time();foto(arq);print(q,round(time.time()-k,1),flush=True)
