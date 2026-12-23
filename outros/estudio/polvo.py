"""Polvo em 3D com traço de desenho: manto, cabeça e olhos numa peça só que se estica e se espreme; oito braços com ventosas. Frente em -x, alto z.
criar(cor) -> peças; posar(P, pose) refaz as malhas moles a cada quadro. Os braços são curvas livres; braco() ajuda a desenhá-las."""
from ave import *
CORES=dict(inky=dict(pele=('#f7a878','#e2703f','#b2452f'),mancha='#8f3328',claro='#ffdcc0',vent='#ffeeda',borda='#e09a7c',palp='#cf5f3a',iris=('#8a4a12','#eda52e','#ffe08a'),anel='#5a2a14',tinta='#3a1626'),
 blotchy=dict(pele=('#b9a6d8','#8a72b4','#5f4c8c'),mancha='#46346e',claro='#ece0f6',vent='#f6eefc',borda='#a48cc4',palp='#7a63a6',iris=('#1f5a52','#4fb89a','#b4f0cf'),anel='#1c3a3a',tinta='#241a3e'))
NU,NV=84,120;AU,AV=72,26;NVE=17
# perfil da peça central: 0 = coroa dos braços, .30 = cabeça (olhos), 1 = ponta do manto
_u=np.array([0,.03,.08,.16,.26,.36,.44,.56,.70,.82,.91,.97,1.]);_r=np.array([.10,.27,.300,.300,.305,.275,.300,.400,.440,.375,.250,.12,.012])
U=np.concatenate([np.linspace(0,.08,14,endpoint=False),np.linspace(.08,.9,52,endpoint=False),1-.1*np.cos(np.linspace(0,pi/2,18))]);PERFIL=np.interp(U,_u,_r);PERFIL=np.convolve(np.pad(PERFIL,3,'edge'),np.ones(7)/7,'valid');PERFIL[-6:]=PERFIL[-7]*np.sqrt(np.clip(1-np.linspace(0,1,7)[1:]**2,.0004,1));PERFIL[0]=.08
UE=.285 # altura dos olhos
def quadros(P,ref):
    """Eixos ao longo da curva: tangente, lado e 'costas' (o contrário de ref, que aponta para a frente)."""
    T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;S=np.cross(T,ref);S/=np.linalg.norm(S,axis=1,keepdims=True)+1e-9;return T,S,-np.cross(S,T)
def criar(cor='inky',noite=False):
    c=CORES[cor];K=dict(sombra='#39459a' if noite else '#6a4a9a',forca=.68 if noite else .52,rim=.55 if noite else .45,quente=.12,pincel=.08);M=dict(pele=anime('pele_p',brilho_=.42,duro=34,**K),braco=anime('braco_p',brilho_=.22,duro=70,**K),vent=anime('vent_p',brilho_=.25,duro=40,**K));TI=tinta('tinta_p',c['tinta']);P=dict(cor=c)
    a=np.linspace(0,tau,NV,endpoint=False);X=np.stack([np.cos(a)[None]*PERFIL[:,None],np.sin(a)[None]*PERFIL[:,None],np.repeat((U*1.35)[:,None],NV,1)],-1)
    n=ruido3(X*[1,1,1],2.6,3);k=np.clip(.62-.55*U[:,None]+.55*(n-.5)-.12*np.cos(a)[None],0,1);C=degr(k,*c['pele'][::-1]);r=np.random.default_rng(5)
    for _ in range(46): # sardas arredondadas, menores perto dos olhos
        u0,a0=.18+.80*r.random(),tau*r.random();q=X[min(NU-1,np.searchsorted(U,u0)),int(a0/tau*NV)%NV];s=.018+.040*r.random()*(.4+u0);C=mist(C,c['mancha'],.55*suave(1.15,.85,np.linalg.norm(X-q,axis=-1)/s))
    C=mist(C,c['claro'],.75*np.exp(-((U[:,None]-.10)/.10)**2)*suave(.2,1,-np.cos(a+pi)[None])) # queixo claro
    for sg in(1,-1):C=mist(C,c['pele'][0],.55*np.exp(-(((U[:,None]-UE)/.085)**2+((np.mod(a-sg*.62+pi,tau)-pi)[None]/.42)**2)))
    P['corpo']=mole('p_corpo',X,C,M['pele']);contorno(P['corpo'],TI,.014)
    om=olho_mat('olho_p',c['palp'],c['iris'],c['anel']);T2,H2=np.meshgrid(np.linspace(0,pi,30),np.linspace(0,tau,48,endpoint=False),indexing='ij');O=np.stack([-np.cos(T2)*.72,np.sin(T2)*np.sin(H2),np.sin(T2)*np.cos(H2)],-1)
    for l in'ed':P['olho'+l]=objeto('p_olho'+l,O,grade(30,48),None,om);contorno(P['olho'+l],TI,.05);[P['olho'+l].__setitem__(k,0.) for k in('palp','bravo','ox','oy')]
    P['sifao']=mole('p_sifao',tubo_malha([(0,0,0),(.05,0,0),(.1,0,0),(.15,0,0),(.2,0,0),(.21,0,0)],np.full(6,.05),18),np.broadcast_to(degr(np.array([0,.2,.4,.6,.9,1.]),c['pele'][1],c['pele'][0],c['claro'])[:,None],(6,18,3)).copy(),M['pele']);contorno(P['sifao'],TI,.010)
    v=np.linspace(0,1,AU);b=np.linspace(0,tau,AV,endpoint=False)
    for i in range(8):
        X=np.stack([np.outer(v*2,np.ones(AV)),.1*np.outer(1-v,np.sin(b)),.1*np.outer(1-v,np.cos(b))],-1);n=ruido3(X+[0,i*3.,0],3.2,7);k=np.clip(.22+.40*v[:,None]+.6*(n-.5),0,1);C=degr(k,*c['pele']);C=mist(C,c['mancha'],.40*suave(.62,.74,ruido3(X+[0,i*5.,1.],7.,9)));C=mist(C,c['claro'],suave(.55,.95,-np.cos(b))[None]*np.ones((AU,1)))
        P[f'b{i}']=mole(f'p_b{i}',X,C,M['braco']);contorno(P[f'b{i}'],TI,.013)
        q=np.zeros((NVE*2,5,12,3));V_=q.reshape(-1,3);g=grade(5,12,True,True);F=[tuple(z+60*j for z in f) for j in range(NVE*2) for f in g];cv=np.stack([hexa(c['borda']),hexa(c['vent']),hexa(c['vent']),hexa(c['borda']),hexa(c['mancha'])])[None,:,None]*np.ones((NVE*2,5,12,1));P[f'v{i}']=objeto(f'p_v{i}',V_+np.random.default_rng(1).normal(size=V_.shape)*1e-4,F,cv.reshape(-1,3),M['vent'])
    # pontos de luz (neurônios) que correm pelos braços; ficam guardados sem uso até a cena pedir
    E=anime('luz_p',cor='#ffe27a',sombra='#ffd040',forca=.1,rim=0,pincel=0,emis=1.);T3,H3=np.meshgrid(np.linspace(0,pi,8),np.linspace(0,tau,12,endpoint=False),indexing='ij');BO=np.stack([np.cos(T3),np.sin(T3)*np.cos(H3),np.sin(T3)*np.sin(H3)],-1);P['_bola']=BO;g=grade(8,12,True,True)
    P['luz']=objeto('p_luz',np.zeros((8*14*96,3))+np.tile(BO.reshape(-1,3)*1e-3,(112,1)),[tuple(z+96*j for z in f) for j in range(112) for f in g],np.tile(hexa('#ffe27a'),(8*14*96,1)),E);P['luz'].hide_render=True
    return P
def pecas(P):return [o for k,o in P.items() if k not in('cor','_bola')]
CRAVA=np.array([(-1,.30),(-1,-.30),(-.62,.86),(-.62,-.86),(.10,1.0),(.10,-1.0),(.85,.62),(.85,-.62)]) # direção de saída de cada braço (frente, lado); pares: esquerda (+y)
def braco(i,o,alcance=1.5,chao=0.,t=0.,onda=.10,vel=2.2,abre=1.,enrola=.35,sobe=0.,R=None):
    """Braço pousado no chão: sai da coroa, encosta e serpenteia até a ponta, que se enrola."""
    d=CRAVA[i]*[1,abre];d=d/np.linalg.norm(d);d3=np.array([d[0],d[1],0]);R=np.eye(3) if R is None else R;d3=R@d3;s3=np.array([-d3[1],d3[0],0]);f=i*1.9;L=[]
    for k,(u,z) in enumerate(((.0,.0),(.16,-.10),(.34,-1),(.56,-1),(.76,-1),(.92,-1),(1.0,-1))):
        w=onda*math.sin(t*vel+f-k*1.15)*min(1,k/2.);p=np.asarray(o,float)+d3*alcance*u*(1-.0*k)+s3*w*alcance*(1.6 if k>3 else 1.);p[2]=o[2]+z*.6 if z>-1 else chao+.055*(1-u)+.03+sobe*max(0,math.sin(t*vel*.7+f-k*.8))*u
        if k==6:p=p-d3*enrola*.45+s3*enrola*.5*(1 if i%2 else -1)*(1 if i<4 else -1)+[0,0,enrola*.18]
        L.append(p)
    return np.array(L)
def posar(P,p):
    """eixo: pontos da coroa até a ponta do manto; frente: direção do rosto; larg: multiplica o raio ao longo do eixo (número ou função de u);
    bracos: 8 listas de pontos (a partir da coroa); fino: multiplica a grossura dos braços; olho, palp, bravo, olhar, olhe (giro dos olhos); luz: função(i,u)->tamanho."""
    E=spline(np.asarray(p['eixo'],float),200);cs=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))];cs/=cs[-1];Q=np.stack([np.interp(U,cs,E[:,k]) for k in range(3)],1);fr=norm(p.get('frente',(-1,0,0)));T,S,B=quadros(Q,fr);T=np.stack([np.convolve(np.pad(T[:,k],4,'edge'),np.ones(9)/9,'valid') for k in range(3)],1);T/=np.linalg.norm(T,axis=1,keepdims=True);S=np.cross(T,fr);S/=np.linalg.norm(S,axis=1,keepdims=True);B=-np.cross(S,T)
    lg=p.get('larg',1.);k=np.array([lg(u) for u in U]) if callable(lg) else np.full(NU,lg);tm=p.get('t',0.);res=1+p.get('respira',.035)*math.sin(tm*2.6)*suave(.4,.7,U);r=PERFIL*k*res;a=np.linspace(0,tau,NV,endpoint=False);ca,sa=np.cos(a),np.sin(a);ch=p.get('chato',1.)
    # frente = -B; saliência dos olhos
    bo=np.zeros((NU,NV))
    for sg in(1,-1):bo+=np.exp(-(((U[:,None]-UE)/.075)**2+((np.mod(a-sg*.66+pi,tau)-pi)[None]/.40)**2))
    rr=r[:,None]*(1+.20*bo);X=Q[:,None]+rr[...,None]*(-B[:,None]*ca[None,:,None]*ch+S[:,None]*sa[None,:,None]);refaz(P['corpo'],X[:, ::p.get('_s',1)]);P['corpo'].matrix_world=Matrix.Identity(4)
    j=int(np.searchsorted(U,UE));Rf=np.stack([B[j],norm(np.cross(T[j],B[j])),T[j]],1);re=p.get('olho',1.)*.172*min(1.15,k[j]**.8)
    for l,sg in(('e',1),('d',-1)):
        g=sg*p.get('abre_olho',.60);dr=-B[j]*math.cos(g)*ch+Rf[:,1]*math.sin(g)*(1 if np.dot(np.cross(S[j],Rf[:,1]),T[j])>=-9 else 1);c=Q[j]+dr*(r[j]*1.03)+T[j]*.02;w=norm(dr*.75-B[j]*.55*0+np.asarray(p.get('mira',(0,0,0)),float)*.4);ZZ=norm(T[j]-w*np.dot(T[j],w));Re=np.stack([-w,np.cross(ZZ,-w),ZZ],1);por(P['olho'+l],Re,c,re);q=P['olho'+l];pv=p.get('palp',0.);q['palp']=float(pv[l] if isinstance(pv,dict) else pv);ox,oy=p.get('olhar',(0,0));q['ox'],q['oy']=float(ox),float(oy);q['bravo']=float(p.get('bravo',0.))*sg;q.update_tag()
    # sifão: tubinho do lado, embaixo do olho
    j2=int(np.searchsorted(U,.13));d=norm(B[j2]*.05+Rf[:,1]*p.get('lado_sifao',-1)+T[j2]*p.get('sifao',-.45));b0=Q[j2]+d*r[j2]*.80;sf=k[j2]*(1+.12*math.sin(tm*2.6+1));refaz(P['sifao'],tubo_malha([b0,b0+d*.06,b0+d*.11,b0+d*.155,b0+d*.165,b0+d*.12],np.array([.10,.080,.064,.066,.052,.030])*sf,18,ref=T[j2]));P['sifao'].matrix_world=Matrix.Identity(4)
    LZ=[];fi=p.get('fino',1.);o=Q[0]
    for i in range(8):
        L=spline(p['bracos'][i],240);cs=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];cs/=cs[-1]+1e-9;v=np.linspace(0,1,AU);A=np.stack([np.interp(v,cs,L[:,q]) for q in range(3)],1);A=np.stack([np.convolve(np.pad(A[:,q],2,'edge'),np.ones(5)/5,'valid') for q in range(3)],1);f=fi[i] if hasattr(fi,'__len__') else fi
        ra=(.120*(1-v)**1.1+.013+.055*np.exp(-(v/.09)**2))*f*(1+.10*np.sin(v*9-tm*3+i));ra[-3:]*=[.8,.55,.12];Ta=np.gradient(A,axis=0);Ta/=np.linalg.norm(Ta,axis=1,keepdims=True)+1e-9;up=np.asarray(p.get('dorso',(0,0,1)),float);up=up[i] if up.ndim==2 else up;Sa=np.cross(Ta,up);Sa+=1e-3*np.array([.3,.5,.2]);Sa=np.stack([np.convolve(np.pad(Sa[:,q],4,'edge'),np.ones(9)/9,'valid') for q in range(3)],1);Sa/=np.linalg.norm(Sa,axis=1,keepdims=True)+1e-9;Ua=np.cross(Sa,Ta);b=np.linspace(0,tau,AV,endpoint=False)
        refaz(P[f'b{i}'],A[:,None]+ra[:,None,None]*(-Sa[:,None]*np.sin(b)[None,:,None]+Ua[:,None]*np.cos(b)[None,:,None]*.92));P[f'b{i}'].matrix_world=Matrix.Identity(4)
        # ventosas: duas fileiras por baixo, cada uma um pratinho com furo
        pv=.10+.84*(np.arange(NVE)/(NVE-1))**.86;W=np.zeros((NVE*2,5,12,3));h=np.linspace(0,tau,12,endpoint=False)
        for m,vv in enumerate(pv):
            ii=vv*(AU-1);i0=int(ii);w=ii-i0;i1=min(AU-1,i0+1);g=lambda Z:Z[i0]*(1-w)+Z[i1]*w;c_,s_,u_,t_,r_=g(A),g(Sa),g(Ua),g(Ta),g(ra)
            for e in(0,1):
                an=(.52 if e else -.52);n_=-u_*math.cos(an)+s_*math.sin(an);l_=s_*math.cos(an)+u_*math.sin(an);sz=r_*.52;c0=c_+n_*r_*.90
                for q,(rad,al) in enumerate(((.75,-.25),(1.0,.18),(.80,.42),(.45,.30),(.05,.16))):W[m*2+e,q]=c0+n_*sz*al+sz*rad*(np.cos(h)[:,None]*l_+np.sin(h)[:,None]*t_)
        P[f'v{i}'].data.vertices.foreach_set('co',W.reshape(-1).astype(np.float32));P[f'v{i}'].data.update();P[f'v{i}'].matrix_world=Matrix.Identity(4)
        if 'luz' in p:
            for m in range(14):vv=.03+.93*m/13;ii=int(vv*(AU-1));LZ.append(A[ii]+Ua[ii]*ra[ii]*1.02+P['_bola'].reshape(-1,3)*(ra[ii]*.42+.012)*p['luz'](i,vv))
    P['luz'].hide_render='luz' not in p
    if LZ:P['luz'].data.vertices.foreach_set('co',np.concatenate(LZ).ravel().astype(np.float32));P['luz'].data.update()
    return Q,T,S,B
