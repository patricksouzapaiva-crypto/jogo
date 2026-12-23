"""Ave em 3D com traço de desenho: corpo, cabeça, asas com pena por pena, cauda, pernas e garras. Bico em -x, rabo em +x, alto z.
criar(especie) -> peças; posar(peças, pose) move tudo (as malhas moles, como o braço da asa e as pernas, são refeitas a cada quadro)."""
from nucleo import *
R3=lambda e,a:np.array(Matrix.Rotation(a,3,e))
def rot(yaw=0,pit=0,rol=0):return R3('Z',yaw)@R3('Y',pit)@R3('X',rol)
def norm(v):v=np.asarray(v,float);return v/(np.linalg.norm(v)+1e-9)
def base(x,z):x=norm(x);y=norm(np.cross(z,x));return np.stack([x,y,np.cross(x,y)],1)
def por(o,R,p,s=1.):M=np.eye(4);M[:3,:3]=np.asarray(R)*np.asarray(s);M[:3,3]=p;o.matrix_world=Matrix(M.tolist())
ESP=dict(
 suindara=dict(dorso=('#f2c277','#dfa04c','#c17f35'),cinza='#77748a',ventre=('#fffaf0','#fdeed6','#f1d0a0'),pinta='#5b4636',barra='#8a6238',pena=('#f7d594','#e2a658','#cd8d44'),sob=('#fffaf0','#fbe7c8'),bico='#f0cfa8',pe='#d9a08e',garra='#3b2f3a',perna='#fff6e6',prim=1.02,larg=.150,ponta=.55,cauda=.62),
 falcao=dict(dorso=('#8391a8','#5d6b84','#434f68'),cinza='#36405a',ventre=('#fff6e8','#f6e3c6','#e6c9a2'),pinta='#38405a',barra='#2f3a54',pena=('#76849d','#56647e','#3d4963'),sob=('#f7ecda','#d9cbb8'),bico='#4b5a78',pe='#f4c13c',garra='#25232e',perna='#f8ead4',prim=1.12,larg=.120,ponta=1.2,cauda=.66))
# ---------- malhas que se refazem ----------
def tubo_malha(pts,rs,nv=14,ref=(0,0,1),achata=1.):
    P=np.asarray(pts,float);n=len(P);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;a=np.linspace(0,tau,nv,endpoint=False);u=np.cross(T,np.asarray(ref,float));u/=np.linalg.norm(u,axis=1,keepdims=True)+1e-9;w=np.cross(u,T);r=np.asarray(rs)[:,None,None];return P[:,None]+r*(u[:,None]*np.sin(a)[None,:,None]*achata+w[:,None]*np.cos(a)[None,:,None])
def spline(P,n):
    P=np.asarray(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for t in np.linspace(0,len(P)-1-1e-6,n):
        i=int(t);f=t-i;a,b,c,d=Q[i:i+4];o.append(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(o)
def mole(nome,V,cor,mat):
    nu,nv=V.shape[:2];return objeto(nome,V,grade(nu,nv,True,True),cor,mat)
def refaz(o,V):o.data.vertices.foreach_set('co',np.asarray(V,np.float32).ravel());o.data.update()
def cheio(c,V):return np.broadcast_to(hexa(c),V.shape[:2]+(3,)).copy()
# ---------- pena ----------
def pena(nome,E,mat,barras=4,larg=.15,ponta=.55,seed=0,cinza=0.,curta=False,nu=64,nv=13):
    """Comprimento 1 em +x, face de cima em +z. Barras escuras, raque, ponta clara e fendas na borda."""
    r=np.random.default_rng(seed);u=np.linspace(0,1,nu);v=np.linspace(-1,1,nv);U,Q=np.meshgrid(u,v,indexing='ij');w=larg*(suave(-.12,.22,U)*(1-np.clip((U-.62)/.38,0,1)**(2.6 if not curta else 2.))**ponta*(.92+.16*U));w=np.maximum(w,.006);f=np.ones(nu)
    for _ in range(0 if curta else 2):c=r.uniform(.35,.85);f-=.10*np.exp(-((u-c)/.012)**2)
    Y=w*Q*np.where(np.abs(Q)>.7,f[:,None],1);X=U-.05*np.abs(Q)**1.6*suave(.05,.3,U)*(1-U*.4);Z=.035*(1-Q**2)*(1-U*.6)-.10*U**2*(1 if not curta else .6)
    n=ruido3(np.stack([X*6,Y*20,Z],-1),1.,seed);C=degr(np.clip(U*.75+.25*n,0,1),*E['pena']);S=degr(np.clip(U+.2*(n-.5),0,1),*E['sob'])
    for k in range(barras):
        c=.40+.52*k/max(1,barras-1) if barras>1 else .6;fx=np.exp(-((U-.05*np.abs(Q)-c)/.030)**4);C=mist(C,E['barra'],fx*.85);S=mist(S,E['barra'],fx*.30)
    if cinza:C=mist(C,E['cinza'],suave(.45,.62,n)*suave(.45,.9,U)*cinza)
    if curta: # pontinha escura e olhinho branco, como na suindara
        C=mist(C,E['pinta'],np.exp(-(((U-.86)/.055)**2+(Q/.30)**2)**2));C=mist(C,'#fffaf0',np.exp(-(((U-.93)/.03)**2+(Q/.22)**2)**2))
    C=mist(C,'#fff4dc',np.exp(-(Q/.075)**4)*.55*(1-suave(.85,1,U)));C=mist(C,'#fff0d0',suave(.955,.985,U)*.6)
    A=np.stack([X,Y,Z],-1).reshape(-1,3);B=A-[0,0,.008];F=grade(nu,nv,False);N=nu*nv;F=[q[::-1] for q in F]+[tuple(i+N for i in q) for q in F];bo=[i*nv for i in range(nu)]+[(nu-1)*nv+j for j in range(1,nv)]+[i*nv+nv-1 for i in range(nu-2,-1,-1)]+[j for j in range(nv-2,0,-1)];F+=[(bo[i],bo[(i+1)%len(bo)],bo[(i+1)%len(bo)]+N,bo[i]+N) for i in range(len(bo))]
    return objeto(nome,np.concatenate([A,B]),F,np.concatenate([C.reshape(-1,3),S.reshape(-1,3)]),mat)
def copia(o,nome):q=o.copy();q.name=nome;bpy.context.scene.collection.objects.link(q);return q
def olho_mat(nome,palpebra,iris,anel):
    """Olho por fórmula: borda perfeita. Propriedades do objeto: palp (0 aberto, 1 fechado), bravo (inclina), ox/oy (olhar)."""
    m=bpy.data.materials.new(nome);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();L=nt.links.new;tc=no(nt,'ShaderNodeTexCoord').outputs['Object'];sx=no(nt,'ShaderNodeSeparateXYZ');L(tc,sx.inputs[0]);at=lambda n_:no(nt,'ShaderNodeAttribute',attribute_name=n_,attribute_type='OBJECT').outputs['Fac'];M=lambda *a:matematica(nt,*a);Y=sx.outputs[1];Z=sx.outputs[2]
    def deg(x,c,w):n=no(nt,'ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');n.inputs[1].default_value=c-w;n.inputs[2].default_value=c+w;L(x,n.inputs[0]);return n.outputs[0]
    def mix(a,b,f):
        n=no(nt,'ShaderNodeMix',data_type='RGBA')
        for i,v in((6,a),(7,b)):
            if isinstance(v,str):n.inputs[i].default_value=(*lin(hexa(v)),1)
            else:L(v,n.inputs[i])
        L(f,n.inputs[0]);return n.outputs[2]
    Yo,Zo=M('SUBTRACT',Y,at('ox')),M('SUBTRACT',Z,at('oy'));el=lambda y,z,cy,cz,a,b:M('SQRT',M('ADD',M('POWER',M('DIVIDE',M('SUBTRACT',y,cy),a),2.),M('POWER',M('DIVIDE',M('SUBTRACT',z,cz),b),2.)))
    rp=no(nt,'ShaderNodeValToRGB');e=rp.color_ramp.elements;e.new(.45);[setattr(q,'color',(*lin(hexa(h)),1)) for q,h in zip(e,iris)];L(M('MULTIPLY_ADD',Zo,.5,.5),rp.inputs[0]);b=mix(rp.outputs[0],anel,deg(el(Yo,Zo,0,0,1,1),.86,.03));dn=lambda *k:M('SUBTRACT',1.,deg(el(Yo,Zo,*k),1.,.05));b=mix(b,'#0b0a14',dn(0,.04,.56,.60));b=mix(b,'#ffffff',M('SUBTRACT',1.,deg(el(Y,Z,.30,.36,.25,.29),1.,.05)));b=mix(b,'#cfe0ff',M('SUBTRACT',1.,deg(el(Y,Z,-.34,-.34,.12,.13),1.,.08)))
    h=M('SUBTRACT',Z,M('MULTIPLY',Y,at('bravo')));q=M('SUBTRACT',h,M('SUBTRACT',1.02,M('MULTIPLY',at('palp'),2.05)));b=mix(b,'#3b2a33',deg(q,-.02,.015));b=mix(b,palpebra,deg(q,.10,.015))
    e=no(nt,'ShaderNodeEmission');L(b,e.inputs[0]);L(e.outputs[0],no(nt,'ShaderNodeOutputMaterial').inputs[0]);return m
def escamas(U,A,V,E,seed,passo=(17,30)):
    """Penas pequenas pintadas em fileiras desencontradas: borda clara e sombra entre uma e outra."""
    a=U*passo[0];i=np.floor(a);b=A/tau*passo[1]+.5*(i%2);fa=a-i;fb=np.abs((b-np.floor(b))-.5)*2;d=fa-(1-.75*fb**2);return np.exp(-(d/.13)**2),suave(.02,.30,d)*suave(.9,.3,d),i,np.floor(b)
def criar(nome='suindara',noite=False):
    E=ESP[nome];cor=nome=='suindara';so='#39459a' if noite else '#5a5a9e';K=dict(sombra=so,forca=.72 if noite else .55,rim=.55 if noite else .30,quente=.05 if noite else .18,pincel=.07);M=dict(corpo=anime('corpo',**K),pena=anime('pena',**{**K,'rim':.15}),liso=anime('liso',brilho_=.8,duro=60,**K))
    P={'esp':E,'nome':nome};col=E['ventre'];r=np.random.default_rng(3)
    # ---- tronco: do pescoço (-x) à base da cauda (+x)
    nu,nv=230,260;U,A=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,tau,nv,endpoint=False),indexing='ij');s,k=np.sin(A),np.cos(A);W=np.interp(U,[0,.10,.30,.52,.75,.92,1],[.24,.33,.415,.40,.27,.13,.05]);H=np.interp(U,[0,.10,.30,.52,.75,.92,1],[.24,.33,.40,.38,.25,.11,.04])
    if not cor:W*=np.interp(U,[0,.3,.6,1],[.92,.90,.86,.80]);H*=np.interp(U,[0,.3,.6,1],[.92,.90,.86,.80])
    for q in(W,H):
        for _ in range(260):q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
    fecha=np.sqrt(np.clip(1-np.clip(1-U/.07,0,1)**2,0,1))*np.sqrt(np.clip(1-np.clip((U-.95)/.05,0,1)**2,0,1));W=W*fecha;H=H*fecha;X=-.62+1.24*U;V=np.stack([X,W*s,H*k*np.where(k<0,1.06,.94)],-1);n=ruido3(V,3.,2);bo,om,i_,j_=escamas(U,A,V,E,1);C=degr(np.clip(.45-.35*k+.4*(n-.5),0,1),*E['dorso']);C=mist(C,E['cinza'],suave(.52,.66,ruido3(V,4.2,8))*.75);C=mist(C,'#fff0cf',bo*.35);C=mist(C,'#5a3a20' if cor else '#1c2438',om*.35)
    Cv=degr(np.clip(.15+.5*U+.35*(n-.5),0,1),*col);Cv=mist(Cv,'#d8b98e',bo*.22);rr=np.random.default_rng(5).random((60,60))[i_.astype(int)%60,j_.astype(int)%60];fa=U*17-i_;fb=(A/tau*30+.5*(i_%2))%1-.5
    if cor:pt=np.exp(-(((fa-.55)/.13)**2+(fb/.10)**2)**2)*(rr>.52)
    else:pt=np.exp(-(((fa-.5)/.20)**2+(fb/.42)**2)**2)*suave(.22,.40,U) # falcão: barrado
    Cv=mist(Cv,E['pinta'],pt*.85);lado=suave(-.12,.10,k+.10*np.sin(U*40)*.4+.12*(n-.5));C=mist(Cv,C,lado) if False else Cv*(1-lado[...,None])+C*lado[...,None];P['corpo']=objeto('corpo',V,grade(nu,nv,True,True),C,M['corpo'])
    # ---- cabeça: esfera com o polo na frente do rosto
    nu,nv=300,360;th=np.linspace(0,1,nu)**1.15*pi;TT,Ph=np.meshgrid(th,np.linspace(0,tau,nv,endpoint=False),indexing='ij');D=np.stack([-np.cos(TT),np.sin(TT)*np.sin(Ph),np.sin(TT)*np.cos(Ph)],-1);y,z=D[...,1],D[...,2];fr=suave(.05,-.25,D[...,0])
    if cor:
        Rb=np.array([.41,.485,.455]);V=D*Rb;hu,hv=y/.83,(z-.115)/.668;f=np.sqrt(hu**2+(hv-.62*np.sqrt(hu**2+.004)**.95+.30)**2);dentro=suave(1.0,.90,f)*fr;aro=np.exp(-((f-1.0)/.055)**2)*fr
        ey=np.abs(y)-.38;ez=z-.06;ol=np.exp(-((ey/.25)**2+(ez/.28)**2));cr=np.exp(-(y/.085)**2)*suave(-.65,.1,z)*suave(1.0,.7,z)
        V[...,0]+=dentro*.085+aro*-.030+ol*fr*.055-cr*dentro*.115;n=ruido3(V,5.,4);bo,om,_,_=escamas(TT/pi,Ph,V,E,2,(16,34));C=degr(np.clip(.30-.25*z+.4*(n-.5),0,1),*E['dorso']);C=mist(C,E['cinza'],suave(.50,.64,ruido3(V,6.,9))*suave(-.2,.5,z)*.8);C=mist(C,'#fff0cf',bo*.30);C=mist(C,'#5a3a20',om*.30);C=mist(C,'#fff3dc',suave(-.35,-.6,z)*.9)
        F=degr(np.clip(.15+.35*(f)+.15*(n-.5),0,1),'#fffdf8','#fff6ea','#f3dcc4');raio=np.abs(np.sin(np.arctan2(ez,ey)*13))**8*suave(.25,.5,np.hypot(ey,ez));F=mist(F,'#e2c3a8',raio*.35*suave(1.,.5,f));F=mist(F,'#c9764a',np.exp(-(((np.abs(y)-.17)/.085)**2+((z+.02)/.15)**2)));F=mist(F,'#ead2c0',cr*.25);C=C*(1-dentro[...,None])+F*dentro[...,None]
        ang=np.arctan2(y,z);C=mist(C,'#b8763a',aro*.95);C=mist(C,'#4a2f22',aro*(np.sin(ang*46)>.25)*.75*suave(.4,-.3,z));olhos=(.375,.035,.128);bic=(-.383,0,-.135)
    else:
        # falcoa: capuz escuro, faixa descendo do olho, bochecha e garganta claras, anel amarelo no olho
        Rb=np.array([.37,.345,.325]);V=D*Rb;V[...,0]-=fr*.035*np.exp(-((y/.45)**2+((z+.12)/.45)**2));V[...,2]-=.03*suave(.2,-.5,z)*fr;n=ruido3(V,7.,4);bo,om,_,_=escamas(TT/pi,Ph,V,E,2,(18,36));az=np.arctan2(np.abs(y),-D[...,0]);el=np.arcsin(np.clip(z,-1,1));AZO,ELO,RO=.70,.10,.30
        C=degr(np.clip(.55-.35*z+.4*(n-.5),0,1),*E['dorso']);C=mist(C,'#aebbd0',bo*.22);C=mist(C,'#1c2438',om*.22);C=mist(C,'#303b57',suave(.15,.75,z)*.45)
        w=np.interp(az,[0,.25,.48,.92,1.06,1.55,1.80,pi],[-.12,-.14,-.22,-.26,.0,-.02,-.75,-.95])+.05*(n-.5)+.018*np.sin(az*55);cla=suave(w+.02,w-.02,el);B_=degr(np.clip(.2-.6*z+.3*(n-.5),0,1),'#fffdf6','#fff4e2','#f1dcc0');C=C*(1-cla[...,None])+B_*cla[...,None]
        lm=.17*np.clip((el+.80)/.35,0,1)**.7+.010*np.sin(el*60);C=mist(C,'#29324c',suave(lm+.02,lm-.02,np.abs(az-.76+.10*(el+.3)))*suave(-.80,-.76,el)*suave(-.05,-.12,el))
        dO=np.arccos(np.clip(np.cos(el)*np.cos(ELO)*np.cos(az-AZO)+np.sin(el)*np.sin(ELO),-1,1));C=mist(C,'#1f273c',suave(RO+.16,RO+.12,dO)*.85);C=mist(C,'#f7c93c',suave(RO+.085,RO+.065,dO));C=mist(C,'#f7c93c',suave(.25,.22,np.hypot(az*1.0,(el+.12)*1.15)));olhos=(.62,.16,.108);bic=(-.395,0,-.045)
    P['cabeca']=objeto('cabeca',V,grade(nu,nv,True,True),C,M['corpo']);P['olhos_pos']={}
    om_=olho_mat('olho','#f6dcc2' if cor else '#5b6884',('#7a4a2a','#3a2330','#17121f') if cor else ('#7a4a24','#4a2a1c','#20141a'),'#120e18')
    for l,sg in(('e',1),('d',-1)):
        d=norm([-1 if cor else -.72,olhos[0]*sg*(.35 if cor else 1.25),olhos[1]]);no_=norm([-1,.30*sg if cor else 1.05*sg,.05]);ty=np.array([0,sg*olhos[0]*(.485 if cor else .36),olhos[1]*.9])
        i=np.argmin(np.linalg.norm(V[...,1:]-ty[1:],axis=-1)+(V[...,0]>0)*9)
        if not cor:dd=np.array([-math.cos(ELO)*math.cos(AZO),sg*math.cos(ELO)*math.sin(AZO),math.sin(ELO)]);i=np.argmax((D*dd).sum(-1));no_=norm(dd+[-.25,0,0])
        p=V.reshape(-1,3)[i];nu2,nv2=40,64;T2,H2=np.meshgrid(np.linspace(0,pi,nu2),np.linspace(0,tau,nv2,endpoint=False),indexing='ij');O=np.stack([-np.cos(T2)*.42,np.sin(T2)*np.sin(H2),np.sin(T2)*np.cos(H2)],-1);o=objeto('olho'+l,O,grade(nu2,nv2),None,om_);o['palp']=0.;o['bravo']=0.;o['ox']=0.;o['oy']=0.;P['olho'+l]=o;x_=-no_;P['olhos_pos'][l]=(np.stack([x_,norm(np.cross([0,0,1],x_)),norm(np.cross(x_,np.cross([0,0,1],x_)))],1),p-no_*.012,olhos[2])
    # bico: parte de cima em gancho, mandíbula e boca
    t=np.linspace(0,1,26);bc=(lambda q:np.stack([-.062*np.sin(q*2.2)-.008*q,0*q,.085-.205*q+.02*q*q],-1)) if cor else (lambda q:np.stack([-.135*np.sin(q*1.9),0*q,.045-.165*q**1.9],-1));rs=(.040 if cor else .062)*(1-t**2.4)**.6*(.55+.45*suave(0,.25,t))+.002;V=tubo_malha(bc(t),rs,18,ref=(-1,0,.3),achata=.80);C=degr(np.repeat(t[:,None],18,1),E['bico'],E['bico'],'#a8786a') if cor else mist(degr(np.repeat(t[:,None],18,1),'#a9b6cc','#6d7c9a','#252b42'),'#f7c93c',np.repeat(suave(.30,.26,t)[:,None],18,1));P['bico']=objeto('bico',V,grade(26,18,True,True),C,M['liso']);kb=.62 if cor else .78;bm=lambda q:kb*np.stack([-.085*q-.01,0*q,-.02*q],-1);V=tubo_malha(bm(t),(.046*kb)*(1-t**2)**.6+.002,16,ref=(0,0,1),achata=1.);P['mand']=objeto('mand',V,grade(26,16,True,True),cheio(E['bico'],V)*.93,M['liso']);T2,H2=np.meshgrid(np.linspace(0,pi,20),np.linspace(0,tau,28,endpoint=False),indexing='ij');O=np.stack([np.sin(T2)*np.cos(H2)*.05*kb,np.sin(T2)*np.sin(H2)*.066*kb,np.cos(T2)*.10],-1);P['boca']=objeto('boca',O,grade(20,28),np.where((O[...,2]<-.045)[...,None],hexa('#e8737c'),hexa('#6d1f2c')),M['liso']);P['bic']=np.array(bic)
    # ---- penas
    G={}
    G['prim']=[pena(f'mp{i}',E,M['pena'],5,E['larg'],E['ponta'],i) for i in range(3)];G['sec']=[pena(f'ms{i}',E,M['pena'],4,.205,.42,10+i) for i in range(3)];G['cob']=[pena(f'mc{i}',E,M['pena'],1,.30,.42,20+i,.8,True,40,13) for i in range(4)];G['mini']=[pena(f'mm{i}',E,M['pena'],0,.38,.42,30+i,.9,True,34,13) for i in range(4)];G['cau']=[pena(f'mr{i}',E,M['pena'],5,.150,.40,40+i) for i in range(2)]
    M['tinta_p']=tinta('tinta_p','#4a2c1c' if cor else '#1b2236');M['tinta']=tinta('tinta','#3a2430' if cor else '#1b2236')
    for g in G.values():
        for o in g:contorno(o,M['tinta_p'],.0065);o.hide_render=True
    P['asa']={}
    for l in'ed':
        W={};W['prim']=[copia(G['prim'][i%3],f'p{l}{i}') for i in range(10)];W['sec']=[copia(G['sec'][i%3],f's{l}{i}') for i in range(11)];W['cob']=[copia(G['cob'][i%4],f'c{l}{i}') for i in range(17)];W['cob2']=[copia(G['mini'][i%4],f'd{l}{i}') for i in range(19)];W['cob3']=[copia(G['mini'][(i+2)%4],f'f{l}{i}') for i in range(18)]
        for g in W.values():
            for o in g:o.hide_render=False
        nu,nv=54,28;U,A=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,tau,nv,endpoint=False),indexing='ij');q=np.stack([U*2,np.sin(A)*.2,np.cos(A)*.2],-1);n=ruido3(q,4.,60);bo,om,_,_=escamas(U,A,q,E,3,(26,16));C=degr(np.clip(.4+.5*(n-.5),0,1),*E['dorso']);C=mist(C,E['cinza'],suave(.5,.62,ruido3(q,5.,61))*.75);C=mist(C,'#fff0cf',bo*.35);C=mist(C,'#5a3a20' if cor else '#1c2438',om*.3);C=mist(C,E['sob'][0],suave(.1,-.25,np.cos(A)));W['braco']=objeto('braco'+l,q,grade(nu,nv,True,True),C,M['corpo']);contorno(W['braco'],M['tinta'],.011);P['asa'][l]=W
    P['cauda']=[copia(G['cau'][i%2],f'r{i}') for i in range(10)]
    for o in P['cauda']:o.hide_render=False
    # ---- pernas
    P['perna']={}
    for l in'ed':
        L={};z0=np.zeros((22,20,3));z0[...,0]=np.linspace(0,1,22)[:,None];U=np.linspace(0,1,22)[:,None]*np.ones((1,20));L['coxa']=mole('coxa'+l,z0,degr(U,E['perna'],E['perna'],'#f3dcbc'),M['corpo']);L['tarso']=mole('tarso'+l,z0[:,:14],np.concatenate([degr(U[:14,:14],E['perna'],E['pe'] if not cor else '#f8e6d0'),degr(U[14:,:14],'#eebfa8' if cor else E['pe'],E['pe'])]),M['corpo'])
        for i in range(4):L[f'dedo{i}']=mole(f'dedo{l}{i}',z0[:16,:12],cheio(E['pe'],z0[:16,:12]),M['liso']);L[f'garra{i}']=mole(f'garra{l}{i}',z0[:12,:10],cheio(E['garra'],z0[:12,:10]),M['liso'])
        for o in L.values():contorno(o,M['tinta'],.009)
        P['perna'][l]=L
    for k in('corpo','cabeca'):contorno(P[k],M['tinta'],.012)
    for k in('bico','mand','olhoe','olhod'):contorno(P[k],M['tinta'],.008 if 'olho' not in k else .09)
    P['mat']=M;return P
def pecas(P):
    o=[P[k] for k in('corpo','cabeca','bico','mand','boca','olhoe','olhod')]+P['cauda']
    for l in'ed':o+=[x for k,g in P['asa'][l].items() for x in(g if isinstance(g,list) else [g])]+list(P['perna'][l].values())
    return o
g2=math.radians
ABERTA=dict(a1=-22,a2=24,a3=-8,leque=1.,vira=0.);FECHADA=dict(a1=-66,a2=62,a3=-84,leque=0.,vira=0.)
def asa(P,l,R,o,w,flap,cot,pun,torc=0.,atraso=0.,junto=0.):
    """R,o: referencial do corpo. w: ângulos no plano da asa. flap/cot/pun: quanto sobe no ombro, cotovelo e punho (rad)."""
    E=P['esp'];W=P['asa'][l];sg=1 if l=='e' else -1;ok=w['leque'];lt=lambda a,b:b+(a-b)*ok
    # referencial do plano da asa: x_=para trás, y_=para fora, z_=cima
    def quadro(f):c,s=math.cos(f),math.sin(f);return np.stack([[1,0,0],[0,sg*c,s],[0,-sg*s,c]],1)
    F1=quadro(flap)@R3('Y',torc);F2=quadro(flap+cot)@R3('Y',torc*1.0);F3=quadro(flap+cot+pun)@R3('Y',torc*.8);dirr=lambda F,a:F@np.array([-math.sin(a),math.cos(a),0.]);a1,a2,a3=g2(w['a1']),g2(w['a2']),g2(w['a3']);C=np.array([-.30,sg*(.24+(.02 if P['nome']=='suindara' else .055)*(1-ok)),.20])
    J=[C];
    for F,a,c in((F1,a1,lt(.34,.30)),(F2,a2,lt(.50,.40)),(F3,a3,lt(.27,.22))):J.append(J[-1]+dirr(F,a)*c)
    J=np.array(J);S=spline(J,54);t=np.linspace(0,1,54);rs=.088*(1-.62*t**1.4)*np.sqrt(np.clip(1-np.clip((t-.90)/.10,0,1)**2,0,1))*np.sqrt(np.clip(1-np.clip(1-t/.05,0,1)**2,.02,1));ax=F2[:,2];V=tubo_malha(S,rs*1.0,28,ref=ax,achata=1.25);refaz(W['braco'],(V@R.T)+o);W['braco'].matrix_world=Matrix.Identity(4)
    def poe(ob,F,p,ang,comp,larg,cima,rola,desce=0.):
        d=dirr(F,ang);n=F[:,2];B=base(d,n);B=B@R3('X',rola*sg)@R3('Y',desce);por(ob,R@B,o+R@(p+n*cima),np.array([comp,comp*larg,comp]))
    em=lambda k:S[int(np.clip(k,0,1)*53)];pr=E['prim'];aa=lambda f:g2(-90)+0*f
    for i,ob in enumerate(W['prim']): # 0 = mais externa
        f=i/9;p=em(lt(.985-.10*f,.98-.10*f));an=lt(g2(w['a3']-6-66*f**.92),g2(-90+2.*f));c=pr*(.93+.10*math.sin(f*2.6))*(1-.16*f)*lt(.80,1);poe(ob,F3,p,an,c,1.,-.012-.0065*i*lt(1,1),g2(lt(4,7)),.05*atraso*(1-f)+(.10*atraso))
    for i,ob in enumerate(W['sec']):
        f=i/10;p=em(lt(.80-.62*f,.80-.62*f));an=lt(g2(-76-20*f),g2(-91-2*f));poe(ob,F2 if f<.75 else F1,p,an,lt(.70-.05*f,.80-.22*f),1.,lt(-.075-.004*i,.012+.004*i),g2(6),.05*atraso)
    for i,ob in enumerate(W['cob']):
        f=i/16;p=em(.95-.80*f);an=lt(g2(w['a3']*.3-42-44*f**.7),g2(-91-2*f));poe(ob,F3 if f<.25 else F2 if f<.8 else F1,p,an,lt(.44,.44),1.,lt(.022+.0016*i,.058+.0022*i),g2(5))
    for k,(nm,c,z,av) in enumerate((('cob2',.29,.046,0),('cob3',.21,.066,.035))):
        n=len(W[nm])
        for i,ob in enumerate(W[nm]):
            f=i/(n-1);p=em(.93-.86*f);F=F3 if f<.22 else F2 if f<.75 else F1;an=lt(g2(w['a3']*.3-48-40*f**.7),g2(-91));poe(ob,F,p-dirr(F,g2(-90))*av,an,c,1.,z+lt(0,.034),g2(4))
    return S
def pousar_dedos(pe,F,abre,curva,E):
    """pe: ponto do pé; F: colunas (frente, lado, cima). Três dedos na frente e um atrás."""
    r=[]
    for a,c,sent in((-.55*abre,.19,1),(0,.215,1),(.55*abre,.19,1),(pi,.15,1)):
        d=F[:,0]*math.cos(a)+F[:,1]*math.sin(a);u=F[:,2];p=[pe+u*.02];g=.55-.55*curva
        for q in(.40,.35,.25):p.append(p[-1]+(d*math.cos(g)+u*math.sin(g))*c*q);g-=.25+.95*curva
        t=spline(p,16);x=np.linspace(0,1,16);r.append((t,.030*(1-.30*x)*np.sqrt(np.clip(1-np.clip((x-.9)/.1,0,1)**2,.05,1))*(1+.22*np.exp(-((x-.42)/.08)**2)+.18*np.exp(-((x-.75)/.07)**2))));q=[p[-1]]
        for h in(.05,.045,.04):q.append(q[-1]+(d*math.cos(g)+u*math.sin(g))*h);g-=.55
        x=np.linspace(0,1,12);r.append((spline(q,12),.022*(1-x**1.3)+.0015))
    return r
def posar(P,p):
    """pose: pos, corpo=(yaw,pitch,roll), cab=(yaw,pitch,roll) no mundo, asas=(flap,cot,pun) ou por lado, w=ângulos, leque_cauda, pes={l:(ponto, F, abre, curva)}, bico, palp, bravo, olhar"""
    R=rot(*p['corpo']);o=np.asarray(p['pos'],float);por(P['corpo'],R,o,p.get('incha',1.));w=p.get('w',ABERTA)
    pescoco=o+R@np.array([-.60,0,.05])+np.asarray(p.get('cab_d',(0,0,0)));H=rot(*p['cab']);cp=pescoco+H@np.array([-.10,0,.06]);por(P['cabeca'],H,cp)
    ab=p.get('bico',0.);B=P['bic'];por(P['bico'],H@R3('Y',.12*ab),cp+H@B);por(P['mand'],H@R3('Y',-.15-.95*ab),cp+H@(B+[.012,0,-.050-.02*ab]));por(P['boca'],H,cp+H@(B+[.020,0,-.058-.045*ab]),np.array([1,1.0,.12+1.05*ab]))
    for l in'ed':
        Ro,c,r=P['olhos_pos'][l];por(P['olho'+l],H@Ro,cp+H@c,r);q=P['olho'+l];q['palp']=float(p.get('palp',0.) if not isinstance(p.get('palp'),dict) else p['palp'][l]);q['bravo']=float(p.get('bravo',0.))*(1 if l=='e' else -1);q['ox'],q['oy']=[float(v) for v in p.get('olhar',(0,0))];q.update_tag()
        a=p['asas'][l] if isinstance(p['asas'],dict) else p['asas'];asa(P,l,R,o,w[l] if 'e' in w else w,*a[:3],torc=a[3] if len(a)>3 else 0.,atraso=a[4] if len(a)>4 else 0.)
        L=P['perna'][l];sg=1 if l=='e' else -1;pe,F,abre,curva=p['pes'][l];quadril=o+R@np.array([.16,sg*.15,-.20]);torn=pe+F[:,2]*.0;meio=quadril*.42+pe*.58+np.asarray(p.get('joelho',(.05,0,0)));x=np.linspace(0,1,22);cx=spline([quadril,quadril*.5+meio*.5+np.asarray(p.get('joelho',(.05,0,0)))*.4,meio],22);refaz(L['coxa'],tubo_malha(cx,.150*(1-.66*x**1.2)*np.sqrt(np.clip(1-np.clip((x-.85)/.15,0,1)**2,.03,1)),20,ref=R[:,1]));refaz(L['tarso'],tubo_malha(spline([quadril*.25+meio*.75,meio,pe+F[:,2]*.03],22),.050-.012*x,14,ref=R[:,1]))
        for i,(c_,r_) in enumerate(pousar_dedos(pe,F,abre,curva,P['esp'])):n='garra' if i%2 else 'dedo';refaz(L[f'{n}{i//2}'],tubo_malha(c_,r_,10 if i%2 else 12,ref=F[:,1]))
        for q in L.values():q.matrix_world=Matrix.Identity(4)
    lq=p.get('cauda',.35);ci=p.get('cauda_inc',0.);Tb=o+R@np.array([.50,0,.05])
    for i,ob in enumerate(P['cauda']):
        f=(i-4.5)/4.5;B=R@R3('Y',ci+.05*abs(f))@R3('Z',f*(.10+.60*lq))@R3('X',-.10*f);por(ob,B,Tb+R@np.array([0,f*.055,-.004*abs(i-4.5)]),P['esp']['cauda'])
