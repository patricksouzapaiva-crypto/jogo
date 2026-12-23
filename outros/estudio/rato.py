"""Camundongo de desenho (corpo, cabeça, orelhas, patas, rabo) e a bolinha de papel puxada por um barbante. Cabeça em -x."""
from ave import *
def criar(noite=False):
    K=dict(sombra='#39459a' if noite else '#6a5a9a',forca=.70 if noite else .55,rim=.5 if noite else .3,quente=.08,pincel=.06);M=dict(pelo=anime('pelo_r',**K),liso=anime('liso_r',brilho_=.9,duro=60,**K));T=tinta('tinta_r','#3a2430');P={}
    def bola(nome,rx,ry,rz,cor,mat,nu=70,nv=80,f=None):
        th,ph=np.meshgrid(np.linspace(0,pi,nu),np.linspace(0,tau,nv,endpoint=False),indexing='ij');D=np.stack([-np.cos(th),np.sin(th)*np.sin(ph),np.sin(th)*np.cos(ph)],-1);V=D*[rx,ry,rz]
        if f:V=f(D,V)
        o=objeto(nome,V,grade(nu,nv,True,True),cor(D,V) if callable(cor) else cheio(cor,V),mat);contorno(o,T,.0075);return o
    def pelo(D,V):n=ruido3(V*3,3.,3);C=degr(np.clip(.45-.45*D[...,2]+.3*(n-.5),0,1),'#b7a294','#a18a7c','#8a7469');return mist(C,'#fbeedd',suave(-.25,-.5,D[...,2]))
    P['corpo']=bola('r_corpo',.21,.145,.15,pelo,M['pelo'],f=lambda D,V:V*(1+.0*D)*np.where(D[...,:1]<0,[1.,.86,.86],1.))
    def cara(D,V):V=V.copy();b=suave(.1,-1,D[...,0]);V[...,1]*=1-.50*b;V[...,2]*=1-.48*b;V[...,2]-=.03*b;return V
    def pc(D,V):C=pelo(D,V);C=mist(C,'#fbeedd',suave(-.55,-.85,D[...,0])*.6);return mist(C,'#f3a7a0',np.exp(-(((np.abs(D[...,1])-.62)/.17)**2+((D[...,2]+.15)/.17)**2))*suave(.1,-.2,D[...,0])*.55)
    P['cab']=bola('r_cab',.150,.120,.115,pc,M['pelo'],f=cara);P['nariz']=bola('r_nariz',.022,.026,.020,'#f08a92',M['liso'],20,24);om=olho_mat('olho_r','#a18a7c',('#4a3040','#251a26','#120e18'),'#0d0a14')
    for l in'ed':
        def orel(D,V):V=V.copy();fr=D[...,0]<0;V[...,0]=np.where(fr,V[...,0]*-.35,V[...,0]);return V
        P['orelha'+l]=bola('r_or'+l,.026,.078,.085,lambda D,V:np.where((np.hypot(D[...,1],D[...,2])<.74)[...,None]&(D[...,0]<0)[...,None],hexa('#f3b0aa'),hexa('#a08a7d')),M['pelo'],40,50,orel);T2,H2=np.meshgrid(np.linspace(0,pi,24),np.linspace(0,tau,36,endpoint=False),indexing='ij');O=np.stack([-np.cos(T2)*.7,np.sin(T2)*np.sin(H2),np.sin(T2)*np.cos(H2)],-1);o=objeto('r_olho'+l,O,grade(24,36),None,om);[o.__setitem__(k,0.) for k in('palp','bravo','ox','oy')];contorno(o,T,.10);P['olho'+l]=o
        for k in('mao','pe'):P[k+l]=mole('r_'+k+l,tubo_malha(np.stack([np.linspace(0,.1,14)*0,0*np.linspace(0,1,14),-np.linspace(0,.1,14)],1),np.full(14,.02),10,ref=(1,0,0)),cheio('#f0aaa2',np.zeros((14,10,3))),M['liso']);contorno(P[k+l],T,.006)
        for i in range(3):P[f'big{l}{i}']=mole(f'r_b{l}{i}',tubo_malha([(0,0,0),(.05,0,0),(.1,0,0),(.12,0,0)],np.full(4,.002),6,ref=(0,0,1)),None,tinta('t_big'+l+str(i),'#4a3a44'))
    P['rabo']=mole('r_rabo',tubo_malha(np.stack([np.linspace(0,.5,30),0*np.linspace(0,1,30),0*np.linspace(0,1,30)],1),np.linspace(.018,.004,30),10,ref=(0,0,1)),cheio('#e8a39c',np.zeros((30,10,3))),M['liso']);contorno(P['rabo'],T,.006)
    P['boca']=mole('r_boca',tubo_malha([(0,0,0),(.01,0,0),(.02,0,0),(.03,0,0),(.04,0,0),(.05,0,0),(.06,0,0)],np.full(7,.004),6,ref=(0,0,1)),None,tinta('t_boca','#4a2430'));P['fio']=mole('r_fio',tubo_malha(np.stack([np.linspace(0,.5,24),0*np.linspace(0,1,24),0*np.linspace(0,1,24)],1),np.full(24,.0045),8,ref=(0,0,1)),cheio('#e8d6b0',np.zeros((24,8,3))),M['pelo']);contorno(P['fio'],T,.0035)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1.);b=bpy.context.active_object;V=np.array([v.co for v in b.data.vertices]);F=[tuple(p.vertices) for p in b.data.polygons];bpy.data.objects.remove(b);r=np.random.default_rng(8);dv=r.normal(size=(46,3));dv/=np.linalg.norm(dv,axis=1,keepdims=True);h=np.min(np.stack([(.80+.16*r.random())/np.clip(V@d,.35,1) for d in dv]),0);n=ruido3(V,2.3,5);V=V*(np.minimum(h,1.08)*(.90+.22*n))[:,None]*.125;P['papel']=objeto('papel',V,F,np.clip(degr(n,'#d8dcea','#fffdf6','#f2ead8'),0,1),anime('papel',sombra='#5a63a8' if noite else '#8a86b8',forca=.62,rim=.2,quente=.05,pincel=.03),liso=False);contorno(P['papel'],T,.007)
    return P
def pecas(P,papel=True):return [o for k,o in P.items() if papel or k not in('papel','fio')]
def posar(P,p):
    """pos (chão, meio do corpo), yaw, ergue (0 de quatro, 1 sentado em pé), passo (fase), cab=(yaw,pitch,roll), olhar, palp, maos={l:(dx,dy,dz)} em pé, papel=pos, fio=pontos"""
    yaw=p.get('yaw',0.);er=p.get('ergue',0.);R=rot(yaw);o=np.asarray(p['pos'],float);f=p.get('passo');bal=0 if f is None else .012*abs(math.sin(f));B=R@R3('Y',1.10*er)*1.;c=o+R@np.array([.02*er,0,.150+.055*er+bal]);por(P['corpo'],B,c);pesc=c+R@np.array([-.185*(1-er)-.055*er,0,.035+.200*er]);H=rot(yaw+p.get('cab',(0,0,0))[0],*p.get('cab',(0,0,0))[1:]);por(P['cab'],H,pesc);por(P['nariz'],H,pesc+H@np.array([-.158,0,-.028]))
    ox,oy=p.get('olhar',(0,0));sd=p.get('orelha',0.)
    for l,sg in(('e',1),('d',-1)):
        por(P['orelha'+l],H@R3('X',-.55*sg-.25*sd*sg)@R3('Z',-.35*sg),pesc+H@np.array([.035,sg*.090,.115]));ey=H@R3('Z',-.95*sg*.55);por(P['olho'+l],ey,pesc+H@np.array([-.084,sg*.058,.026]),.034*p.get('olho',1.));q=P['olho'+l];q['palp']=float(p.get('palp',0.));q['ox'],q['oy']=float(ox),float(oy);q['bravo']=float(p.get('bravo',0.))*sg;q.update_tag()
        for k,xx,ph in(('mao',-.10,0),('pe',.10,pi)):
            fa=(f or 0)+ph+(pi if l=='e' else 0);g=np.array([.055*math.cos(fa),0,.03*max(0,math.sin(fa))]) if f is not None else 0;a=c+B@np.array([xx,sg*.085,-.06]);z=R@(np.array([xx*(1-.2*er)-.02*er*(k=='pe')*3,sg*(.085+.02*er),.012])+g)+o
            if k=='mao' and er>.05:m=np.asarray(p['maos'][l],float);a=c+R@np.array([-.075,sg*.09,.075]);z=z*(1-er)+er*(a+R@m)
            mid=(a+z)/2+R@np.array([-.012,sg*.012,.0]);L=spline([a,mid,z,z+R@np.array([-.035,0,.0 if not(k=='mao' and er>.05) else .012])],14);refaz(P[k+l],tubo_malha(L,np.array([.026]*3+[.022]*6+[.020,.022,.024,.022,.010]),10,ref=(0,1,0)));P[k+l].matrix_world=Matrix.Identity(4)
        for i in range(3):b=pesc+H@np.array([-.13,sg*.026,-.030]);d=H@norm([-.05,sg,.35*(i-1)+.05]);refaz(P[f'big{l}{i}'],tubo_malha([b,b+d*.06,b+d*.12+[0,0,-.004],b+d*.165+[0,0,-.014]],[.0032,.0028,.002,.0006],6,ref=(1,0,0)));P[f'big{l}{i}'].matrix_world=Matrix.Identity(4)
    s=p.get('riso',.3);w=p.get('boca_l',.030);bp=[pesc+H@np.array([-.140+.018*abs(q)**2,q*w,-.060-.012*s*(1-q*q)+.0*q]) for q in np.linspace(-1,1,7)];refaz(P['boca'],tubo_malha(bp,[.001,.003,.0036,.0036,.0036,.003,.001],6,ref=(1,0,0)));P['boca'].matrix_world=Matrix.Identity(4)
    t=p.get('t',0.);u=np.linspace(0,1,30);rb=c+B@np.array([.185,0,.02]);X=np.stack([.52*u,.05*np.sin(u*6-t*7)*u,-(rb[2]-.03)*suave(0,.35,u)+.10*suave(.55,1,u)],1);refaz(P['rabo'],tubo_malha(rb+X@R.T,.019*(1-.80*u)+.001,10,ref=(0,1,0)));P['rabo'].matrix_world=Matrix.Identity(4)
    if 'papel' in p:por(P['papel'],rot(*p.get('papel_r',(0,0,0))),p['papel'])
    if 'fio' in p:refaz(P['fio'],tubo_malha(spline(p['fio'],24),np.full(24,.0048),8,ref=(0,1,0)));P['fio'].matrix_world=Matrix.Identity(4)
    return c,B,pesc,H
