"""Esqueleto e movimento da tamarutaca. Uma pose = dicionário; 'montar' coloca cada peça.
Mundo: x para trás (cabeça olha para -x), z para cima, chão em z=0."""
from nucleo import *
Rx=lambda a:Matrix.Rotation(a,4,'X');Ry=lambda a:Matrix.Rotation(a,4,'Y');Rz=lambda a:Matrix.Rotation(a,4,'Z');Tr=lambda *v:Matrix.Translation(Vector(v))
SEG=['t0','t1','t2','t3','a0','a1','a2','a3','a4','telson'];ARCO=[.03,.22,.41,.60,.80,1.20,1.59,1.97,2.34,2.70]
def alinhar(o,d,cima=(0,0,1)):
    """Matriz com origem o, eixo x em d e z o mais perto possível de 'cima'."""
    x=Vector(d).normalized();c=Vector(cima);y=c.cross(x);y=y.normalized() if y.length>1e-5 else Vector((0,1,0));z=x.cross(y);m=Matrix((x,y,z)).transposed().to_4x4();m.translation=Vector(o);return m
def dois_ossos(a,b,l1,l2,polo):
    """Joelho entre a e b, dobrando para o lado do polo."""
    a,b=Vector(a),Vector(b);d=b-a;L=min(max(d.length,abs(l1-l2)+.01),l1+l2-.004);n=d.normalized();x=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(0,l1*l1-x*x));p=Vector(polo);p=(p-n*p.dot(n)).normalized();return a+n*x+p*h,a+n*L
BASE=dict(pos=(0,0,.82),guin=0.,inc=0.,rola=0.,cab=(0.,0.,0.),flex=0.,onda=0.,lado=0.,mero=(-.28,.0),prop=2.62,mart=.25,abre=.28,meroL=None,propL=None,oe=(0.,0.),od=(0.,0.),haste=(.0,.0),leque=.5,pleo=0.,pes=None,esc=0.,maxi=0.,olhar=None)
def montar(P,p,pose=None):
    """Devolve {peça: matriz de mundo} para a pose p."""
    p={**BASE,**p};M={};raiz=Tr(*p['pos'])@Rz(p['guin'])@Ry(p['inc'])@Rx(p['rola'])
    # coluna: ângulo acumulado a cada anel (flex = curva para baixo; onda = lateral, com atraso para o rabo)
    c=raiz.copy();ant=0.
    for i,(n,s) in enumerate(zip(SEG,ARCO)):
        k=max(0,i-3)/6;fx=p['flex'] if not hasattr(p['flex'],'__len__') else p['flex'][i];ld=p['lado'] if not hasattr(p['lado'],'__len__') else p['lado'][i]
        c=c@Tr(s-ant,0,0)@Ry(fx*(.35+.65*k))@Rz(ld*(.3+.7*k));ant=s;M[n]=c.copy()
    cab=raiz@Tr(.05,0,0)@Rz(p['cab'][0])@Ry(p['cab'][1])@Rx(p['cab'][2]);M['carapaca']=M['bocae']=M['bocad']=cab
    T=M['telson'];q=p['leque']
    for l,s in(('e',1),('d',-1)):
        M['uro1'+l]=T@Tr(.06,s*.34,.03)@Rz(s*(.25+.62*q))@Ry(.08)@Rx(-s*.12);M['uro2'+l]=T@Tr(.04,s*.36,-.06)@Rz(s*(.45+.95*q))@Ry(.14)@Rx(-s*.18)
        for i in range(5):
            f=math.sin(p['pleo']-i*.75);M[f'pleo{i}{l}']=M[f'a{i}']@Tr(.26,s*.24,-.27)@Ry(1.25+.55*f)@Rz(s*.12)@Rx(s*.35)
        # olhos: haste + globo, cada um com vontade própria (guinada, inclinação)
        g=p['oe'] if l=='e' else p['od'];hb=cab@Tr(-1.62,s*.165,.13)@Rx(-s*(.42+p['haste'][0]))@Ry(-.30+p['haste'][1]);M['haste'+l]=hb@Ry(-pi/2);B=hb@Tr(0,0,.235)@Rx(s*.34)@Ry(.26)
        if p['olhar']:
            d=(B.inverted()@Vector(p['olhar'][0 if l=='e' else 1])-Vector((0,0,.23))).normalized();g=(max(-1.25,min(1.25,math.atan2(-d.y,-d.x))),max(-.55,min(.55,math.asin(max(-1,min(1,d.z))))))
        M['olho'+l]=B@Rz(g[0])@Ry(g[1])@Rx(g[2] if len(g)>2 else 0)
        # braço-martelo: mero para a frente, propodo dobrado embaixo (armado) ou esticado (golpe)
        me=(p['meroL'] if l=='d' and p['meroL'] else p['mero']);pr=(p['propL'] if l=='d' and p['propL'] is not None else p['prop'])
        o=cab@Tr(-.78,s*.36,-.28)@Rz(pi-s*(p['abre']+me[1]))@Ry(-me[0]);M['mero'+l]=o@Rx(s*.12);e=o@Tr(1.02,0,0);M['carpo'+l]=e@Ry(pr*.45)
        f=e@Ry(pr)@Tr(.10,0,0);M['propodo'+l]=f;M['martelo'+l]=f@Tr(.99,0,.0)@Ry(p['mart']+pi)
        # patas: dois ossos até o pé plantado no mundo
        for i in range(3):
            a=M[f't{i+1}']@Vector((.10,s*.40,-.22));pe=Vector(p['pes'][(i,l)]) if p['pes'] else Vector((a.x+(i-1)*.24-.05,a.y+s*.42,0));j,pe=dois_ossos(a,pe,.50,.54,(0,s*.9,1.));M[f'coxa{i}{l}']=alinhar(a,j-a);M[f'tibia{i}{l}']=alinhar(j,pe-j)
    return M
def nao_afundar(P,ex,folga=.03,voltas=30):
    """Levanta o cotovelo até a luva não entrar no chão (cada braço por si) e devolve as matrizes finais."""
    M=montar(P,ex)
    for l,k in(('d','meroL' if ex.get('meroL') else 'mero'),('e','mero')):
        for _ in range(voltas):
            z=min((M['martelo'+l]@Vector(c)).z for c in((-.05,0,.25),(-.05,0,-.25),(.5,0,0),(-.25,0,0),(.08,0,.24),(.08,0,-.24)))
            if z>=folga:break
            ex[k]=(ex[k][0]+max(.006,(folga-z)*.55),ex[k][1]);M=montar(P,ex)
    return M
def aplicar(P,M,quadro=None,ant={}):
    for n,m in M.items():
        o=P[n];q=m.to_quaternion()
        if n in ant and ant[n].dot(q)<0:q.negate()
        ant[n]=q.copy();o.location=m.translation;o.rotation_quaternion=q
        if quadro is not None:o.keyframe_insert('location',frame=quadro);o.keyframe_insert('rotation_quaternion',frame=quadro)
def antenas(P,M,quadro=None,est=None,dt=1/24,vento=0.,t=0.):
    """Cada antena é um arco liso: a base segue a cabeça, a ponta atrasa numa mola e uma onda leve corre pelo fio."""
    cab=M['carapaca'];est=est if est is not None else {};an=est.setdefault('q',{});R=cab.to_3x3()
    for l,s in(('e',1),('d',-1)):
        for j in range(2):
            k=f'ant{j}{l}';el=P[k];l_=P['antL'][j];o=cab@Vector((-1.76,s*(.055+.05*j),.07-.05*j));ab=1. if s>0 else .28;d=(R@Vector((-1.25,s*ab*(.40+.45*j),.22-.30*j))).normalized();fim=(R@Vector((-.95,s*ab*(.80+.5*j),.62-.72*j))).normalized()
            if k not in est:est[k]=[o.copy(),Mola(1.5+.25*j,.32,0.,(0,0,0))]
            v=(o-est[k][0])/dt;est[k][0]=o.copy();lag=Vector(est[k][1].passo(tuple(max(-1.1,min(1.1,-c*.30)) for c in v),dt));x=o.copy();n=len(el)
            for i,ob in enumerate(el):
                u=i/(n-1);w=u*u*(3-2*u);e=d.lerp(fim,w*.85)+lag*u**1.3+Vector((.0,.16*math.sin(t*2.3-u*3.2+j+s),.17*math.sin(t*2.9-u*3.6+2*j+s*.7)))*u;e.normalize();q=alinhar(x,e).to_quaternion()
                if ob.name in an and an[ob.name].dot(q)<0:q.negate()
                an[ob.name]=q.copy();ob.location=x;ob.rotation_quaternion=q;x=x+e*l_
                if quadro is not None:ob.keyframe_insert('location',frame=quadro);ob.keyframe_insert('rotation_quaternion',frame=quadro)
    return est
# ---------- movimento ----------
class Mola:
    """Mola de segunda ordem (Euler semi-implícito): f = rapidez, z = amortecimento (<1 passa do ponto e volta), r = antecipação."""
    def __init__(o,f,z,r,x):o.k1=z/(pi*f);o.k2=1/(tau*f)**2;o.k3=r*z/(tau*f);o.y=np.array(x,float);o.v=o.y*0;o.x=o.y.copy()
    def passo(o,x,dt):
        n=max(1,int(math.ceil(dt/(1/240))));h=dt/n;x=np.array(x,float);xd=(x-o.x)/dt;o.x=x
        for _ in range(n):k2=max(o.k2,1.1*(h*h/4+h*o.k1/2),h*o.k1);o.y=o.y+h*o.v;o.v=o.v+h*(x+o.k3*xd-o.y-o.k1*o.v)/k2
        return o.y
def curva(ch,t):
    """Poses-chave [(t,valor,modo)]: 's' suave, 'l' reto, 'f' sai rápido, 'd' chega de repente, 'h' segura."""
    if t<=ch[0][0]:return np.array(ch[0][1],float)
    for (t0,a,*_),(t1,b,*m) in zip(ch,ch[1:]):
        if t<t1:u=(t-t0)/(t1-t0);m=m[0] if m else 's';u={'s':u*u*(3-2*u),'l':u,'f':1-(1-u)**3,'d':u**3,'h':0}[m];return np.array(a,float)*(1-u)+np.array(b,float)*u
    return np.array(ch[-1][1],float)
def patas(corpo,t,T=.46,sw=.38):
    """Passo com pé plantado. corpo(t)->(x,y,guinada). Cada pata troca em contratempo; parado, o pé não escorrega."""
    r={}
    for i in range(3):
        for l,s in(('e',1),('d',-1)):
            ph=(i/3+(0 if s>0 else .5))%1;q=t/T+ph;n=math.floor(q);u=q-n
            def casa(k):x,y,g=corpo(max(0,(k+(1+sw)/2-ph)*T));lx=.28+(i-1)*.40+.02*i;ly=s*.86;return Vector((x+lx*math.cos(g)-ly*math.sin(g),y+lx*math.sin(g)+ly*math.cos(g),0))
            a,b=casa(n-1),casa(n);w=min(1,u/sw);w=w*w*(3-2*w);r[(i,l)]=a.lerp(b,w)+Vector((0,0,min(.17,.75*(b-a).length)*math.sin(pi*min(1,u/sw))))
    return r
