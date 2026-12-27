# Usado pela cena.py: regrava o passo do modelo em cada quadro do vídeo.
# - fecha o ciclo (o modelo original dá um pulinho na emenda de cada passada)
# - cabeça balançando devagar, orelhas virando e piscada fora de compasso, para nunca parecer um laço
from mathutils import Quaternion as Quat
CICLO=float(ac.frame_range[1])
QD=np.arange(-3,NF+4);AT=FASE+QD*K                     # quadros do vídeo -> tempo da animação
def seno(f,per,fa=0):return np.sin(2*np.pi*(f/FPS/per)+fa)
def virada(f,t0,sobe=.16,fica=.35,desce=.45):          # vira a orelha e volta, sem tranco
    x=f/FPS-t0;s=lambda v:np.clip(v,0,1)**2*(3-2*np.clip(v,0,1));return s(x/sobe)*(1-s((x-sobe-fica)/desce))
EIXO=os.environ.get('EIXO')
VIR={'1':(( 'L',.9),('R',2.3)),'2':(('L',1.4),('R',2.9)),'3':(('L',.8),('R',2.0),('L',3.4)),'4':(('R',1.2),('L',2.6),('R',4.4))}[T]
def extra(b):
    """giros a somar (x,y,z em graus) em cada quadro"""
    z=np.zeros(len(QD));f=QD.astype(float)
    if b.startswith('Head'):return 1.6*seno(f,3.7,.4),1.2*seno(f,5.1,1.1),2.0*seno(f,4.3,2.0)
    if b.startswith('Neck'):return 1.0*seno(f,4.7,2.2),z,1.3*seno(f,5.9,.6)
    if '_Ear1' in b:
        l=b[0];v=sum((virada(f,t) for q,t in VIR if q==l),z);s=1 if l=='L' else -1
        return 5*seno(f,2.9,s)+ (22*v if EIXO in(None,'x') else 0),s*(26*v if EIXO in(None,'y') else 0),z
    return None
piscada={'1':1,'2':1,'3':1,'4':0}[T]
gr={}
for c in curvas(ac):gr.setdefault(c.data_path,{})[c.array_index]=c
for dp,cs in gr.items():
    b=dp.split('"')[1] if '"' in dp else '';vs={}
    for i,c in cs.items():
        a0,a1=c.evaluate(0),c.evaluate(CICLO);u=np.mod(AT,CICLO);n=np.floor(AT/CICLO)
        if 'Lid' in b:vs[i]=np.array([c.evaluate(float(x)) if k==piscada else a0 for x,k in zip(u,n)])
        else:vs[i]=np.array([c.evaluate(float(x)) for x in u])-(a1-a0)*u/CICLO
    if dp.endswith('rotation_quaternion') and extra(b) is not None:
        e=np.radians(np.stack(extra(b),1));q=[Quat([vs[i][k] for i in range(4)]).normalized()@Quat((1,0,0),e[k,0])@Quat((0,1,0),e[k,1])@Quat((0,0,1),e[k,2]) for k in range(len(QD))]
        for k in range(1,len(q)):
            if q[k].dot(q[k-1])<0:q[k].negate()
        for i in range(4):vs[i]=np.array([x[i] for x in q])
    for i,c in cs.items():
        for m_ in list(c.modifiers):c.modifiers.remove(m_)
        kp=c.keyframe_points;kp.clear();kp.add(len(QD));kp.foreach_set('co',np.stack([QD,vs[i]],1).astype('f').ravel())
        for k in kp:k.interpolation='LINEAR'
        c.update()
def respira(o):
    """barriga e costelas enchem e esvaziam cerca de 1 cm"""
    me=o.data;P=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',P);P=P.reshape(-1,3);lo,hi=P.min(0),P.max(0);g=(P-lo)/(hi-lo)
    m_=np.exp(-((g[:,1]-.56)/.13)**2)*np.clip((g[:,2]-.25)/.2,0,1);vg=o.vertex_groups.new(name='respira')
    for w_ in np.unique(np.round(m_,2)):
        if w_>0:vg.add(np.nonzero(np.round(m_,2)==w_)[0].tolist(),float(w_),'REPLACE')
    d=o.modifiers.new('respira','DISPLACE');d.vertex_group='respira';d.mid_level=0;o.modifiers.move(o.modifiers.find('respira'),0)
    un=(hi[1]-lo[1])/2.45                                 # unidades da malha por metro do modelo
    for f in QD:d.strength=float(un*.0075*seno(f,2.6));d.keyframe_insert('strength',frame=int(f))
    print('respira',P.shape,'caixa',lo,hi,'un/m',round(un,1),[x.name for x in o.modifiers])
