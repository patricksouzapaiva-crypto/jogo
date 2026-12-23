"""Poraquê em 3D com traço de desenho: corpo comprido que segue uma curva livre, cabeça achatada, boca, olhos, nadadeira de baixo que ondula e peitorais.
criar(noite) -> peças; posar(P, pose) refaz tudo a cada quadro. Eixo: do focinho (u=0) à ponta do rabo (u=1)."""
from ave import *
C_=dict(dorso=('#8c8a58','#5f6043','#3f4335'),mancha='#2c3029',barriga=('#ffb36a','#f28440','#cf5b34'),poro='#f4e2a4',nad=('#d9905a','#a35f42','#6d4336'),raio='#5a3830',palp='#6b6a48',iris=('#a8481c','#ffb02e','#fff0a0'),anel='#3a1c14',tinta='#231c22')
NU,NV=190,64;U=np.concatenate([np.linspace(0,1,60,endpoint=False)**1.5*.16,np.linspace(.16,1,130)])
# meia-altura e meia-largura ao longo do corpo (comprimento total = 1 na escala do perfil; multiplicado por 'gros')
_h=[(0,.012),(.006,.040),(.02,.064),(.05,.088),(.09,.108),(.13,.116),(.20,.118),(.35,.112),(.55,.096),(.75,.070),(.90,.042),(1,.010)];_w=[(0,.030),(.006,.072),(.02,.098),(.05,.114),(.09,.118),(.13,.112),(.20,.098),(.35,.088),(.55,.072),(.75,.050),(.90,.026),(1,.006)]
def _pf(L):p=np.interp(U,*zip(*L));q=np.convolve(np.pad(p,3,'edge'),np.ones(7)/7,'valid');q[:4]=p[:4];return q
PH,PW=_pf(_h),_pf(_w);UE,AE=.052,.62 # olhos: posição no comprimento e ângulo a partir do topo
def criar(noite=False):
    c=C_;K=dict(sombra='#2f3f8a' if noite else '#5a4a8a',forca=.66 if noite else .50,rim=.60 if noite else .45,quente=.12,pincel=.08);M=dict(pele=anime('pele_e',brilho_=.55,duro=40,**K),nad=anime('nad_e',brilho_=.12,duro=60,**{**K,'forca':.40}));TI=tinta('tinta_e',c['tinta']);P={}
    a=np.linspace(0,tau,NV,endpoint=False);X=np.stack([np.repeat(U[:,None]*5,NV,1),np.sin(a)[None]*.5*np.ones((NU,1)),np.cos(a)[None]*.5*np.ones((NU,1))],-1);n=ruido3(X,1.8,3);n2=ruido3(X,5.5,8)
    al=-np.cos(a)[None]*np.ones((NU,1)) # -1 dorso, +1 barriga
    D=degr(np.clip(.60-.45*al+.7*(n-.5),0,1),*c['dorso']);D=mist(D,c['mancha'],.55*suave(.56,.70,n2)*suave(.5,-.2,al));B=degr(np.clip(.30+.55*U[:,None]+.5*(n-.5),0,1),*c['barriga']);li_=.12+.16*(n-.5)+.45*suave(.12,.60,U)[:,None];C=B*suave(li_-.05,li_+.05,al)[...,None]+D*(1-suave(li_-.05,li_+.05,al))[...,None]
    C=mist(C,c['dorso'][2],.35*np.exp(-((al-li_)/.10)**2))
    for k in range(34): # linha de poros claros do lado do corpo
        u0=.10+.80*k/33
        for sg in(1,-1):C=mist(C,c['poro'],.85*np.exp(-(((U[:,None]-u0)/.0045)**2+((np.mod(a-sg*1.42+pi,tau)-pi)[None]/.075)**2)**2)*(1-.7*u0))
    for sg in(1,-1): # poros da cabeça
        for u0,a0 in((.018,.55),(.03,1.0),(.075,.9),(.085,1.35),(.02,1.25),(.10,.6)):C=mist(C,c['poro'],.7*np.exp(-(((U[:,None]-u0)/.0035)**2+((np.mod(a-sg*a0+pi,tau)-pi)[None]/.06)**2)**2))
    P['corpo']=mole('e_corpo',X,C,M['pele']);contorno(P['corpo'],TI,.016)
    om=olho_mat('olho_e',c['palp'],c['iris'],c['anel']);T2,H2=np.meshgrid(np.linspace(0,pi,30),np.linspace(0,tau,48,endpoint=False),indexing='ij');O=np.stack([-np.cos(T2)*.72,np.sin(T2)*np.sin(H2),np.sin(T2)*np.cos(H2)],-1)
    for l in'ed':P['olho'+l]=objeto('e_olho'+l,O,grade(30,48),None,om);contorno(P['olho'+l],TI,.06);[P['olho'+l].__setitem__(k,0.) for k in('palp','bravo','ox','oy')]
    P['boca']=mole('e_boca',np.random.default_rng(1).normal(size=(40,8,3))*1e-3+np.arange(40)[:,None,None]*.01,np.zeros((40,8,3))+hexa('#3a1a20'),anime('boca_e',rim=0,pincel=0,quente=0,forca=0.))
    # nadadeira de baixo: fita dupla com raios pintados
    nu,nv=170,9;v=np.linspace(0,1,nv);R=.5+.5*np.sin(np.arange(nu)*2.1)[:,None]*np.ones((1,nv));N=degr(np.clip(.15+.75*v[None]+.25*(R-.5),0,1),*c['nad']);N=mist(N,c['raio'],.45*suave(.55,.95,R)*suave(0,.4,v)[None]);Z=np.random.default_rng(2).normal(size=(nu,nv,3))*1e-3+np.stack([np.arange(nu)[:,None]*.01*np.ones((1,nv)),np.arange(nv)[None]*.01*np.ones((nu,1)),np.zeros((nu,nv))],-1)
    P['nad']=objeto('e_nad',np.concatenate([Z.reshape(-1,3),Z.reshape(-1,3)+[0,0,.004]]),grade(nu,nv,False)+[tuple(i+nu*nv for i in f[::-1]) for f in grade(nu,nv,False)]+[(i*nv+nv-1,(i+1)*nv+nv-1,(i+1)*nv+nv-1+nu*nv,i*nv+nv-1+nu*nv) for i in range(nu-1)],np.concatenate([N.reshape(-1,3)]*2),M['nad']);contorno(P['nad'],TI,.009)
    for l in'ed': # peitorais: folhinhas redondas
        g,h=np.meshgrid(np.linspace(0,1,18),np.linspace(-1,1,11),indexing='ij');w=.52*np.sqrt(np.clip(1-(2*(g*.94+.03)-1)**2,0,1))*(.55+.6*g);V_=np.stack([g,w*h,.05*(1-h**2)*(1-g)],-1);Q=degr(np.clip(.1+.8*g+.25*np.cos(h*16),0,1),*c['nad']);P['peit'+l]=objeto('e_peit'+l,np.concatenate([V_.reshape(-1,3)+[0,0,.012],V_.reshape(-1,3)-[0,0,.012]]),grade(18,11,False)+[tuple(i+198 for i in f[::-1]) for f in grade(18,11,False)]+[(b0,b1,b1+198,b0+198) for b0,b1 in zip(*(lambda bo:(bo,bo[1:]+bo[:1]))([i*11 for i in range(18)]+[17*11+j for j in range(1,11)]+[i*11+10 for i in range(16,-1,-1)]+[j for j in range(9,0,-1)]))],np.concatenate([Q.reshape(-1,3)]*2),M['nad']);contorno(P['peit'+l],TI,.045)
    return P
def pecas(P):return list(P.values())
def posar(P,p):
    """eixo: pontos do focinho ao rabo; dorso: vetor para cima; gros: grossura; t: tempo; onda: amplitude da nadadeira; boca: 0 reta, + sorriso, - emburrado; abre: abre a boca; olho, olhar, palp, bravo como no polvo."""
    E=spline(np.asarray(p['eixo'],float),400);cs=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))];LT=cs[-1];cs/=LT;Q=np.stack([np.interp(U,cs,E[:,k]) for k in range(3)],1);sm=lambda T,k=9:np.stack([np.convolve(np.pad(T[:,j],k//2,'edge'),np.ones(k)/k,'valid') for j in range(3)],1)
    gu=lambda F:np.stack([np.gradient(F[:,j],U) for j in range(3)],1);T=sm(gu(Q));T/=np.linalg.norm(T,axis=1,keepdims=True);up=np.asarray(p.get('dorso',(0,0,1)),float);S=np.cross(up,T);S=sm(S);S/=np.linalg.norm(S,axis=1,keepdims=True)+1e-9;B=np.cross(T,S) # S: lado; B: dorso
    B=B*np.sign((B@up).mean()) if abs((B@up).mean())>.05 else B;S=np.cross(B,T)
    G=p.get('gros',1.)*4.;tm=p.get('t',0.);h,w=PH*G,PW*G;res=1+.02*math.sin(tm*2.4)*np.exp(-((U-.13)/.06)**2);a=np.linspace(0,tau,NV,endpoint=False);ca,sa=np.cos(a),np.sin(a)
    sup=lambda i,an:Q[i]+B[i]*math.cos(an)*h[i]+S[i]*math.sin(an)*w[i]
    bo=np.zeros((NU,NV))
    for sg in(1,-1):bo+=np.exp(-(((U[:,None]-UE)/.020)**2+((np.mod(a-sg*AE+pi,tau)-pi)[None]/.42)**2))
    q4=(np.abs(ca)**2.4+np.abs(sa)**2.4)**(-1/2.4);X=Q[:,None]+(B[:,None]*(ca*q4)[None,:,None]*h[:,None,None]+S[:,None]*(sa*q4)[None,:,None]*w[:,None,None])*(res[:,None]*(1+.16*bo))[...,None];refaz(P['corpo'],X);P['corpo'].matrix_world=Matrix.Identity(4)
    j=int(np.searchsorted(U,UE));re=p.get('olho',1.)*.034*G
    for l,sg in(('e',1),('d',-1)):
        dr=norm(B[j]*math.cos(AE)*.8+S[j]*math.sin(AE)*sg);c=sup(j,sg*AE)+dr*re*.12;m=norm(dr*.8-T[j]*p.get('mira',.50));z=norm(B[j]-m*np.dot(B[j],m));Re=np.stack([-m,np.cross(z,-m),z],1);por(P['olho'+l],Re,c,re);q=P['olho'+l];pv=p.get('palp',0.);q['palp']=float(pv[l] if isinstance(pv,dict) else pv);ox,oy=p.get('olhar',(0,0));q['ox'],q['oy']=float(ox),float(oy);q['bravo']=float(p.get('bravo',0.))*sg;q.update_tag()
    # boca: traço grosso que contorna o focinho e curva no canto
    L=[];bc=p.get('boca',0.)
    for k in np.linspace(-1,1,40):
        uu=.0035+.040*abs(k)**2.2;i=np.interp(uu,U,np.arange(NU));i0=int(i);f=i-i0;an=(1.90-.0*abs(k)-bc*.55*abs(k)**4)*np.sign(k) if abs(k)>.02 else pi*.62*np.sign(k+1e-6)
        an=np.sign(k+1e-6)*(pi*.5+(1-min(1,abs(k)*3))*.0+.36*(1-abs(k)**3*.6)-bc*.6*abs(k)**4);q_=(abs(math.cos(an))**2.4+abs(math.sin(an))**2.4)**(-1/2.4)
        if abs(k)<.36:kk=k/.36;s0=lambda sg:sup2(i0,f,sg*(pi*.5+.36),Q,B,S,h,w)
        L.append(sup2(i0,f,an,Q,B,S,h,w,q_*1.01))
    L=np.array(L);me=np.abs(np.linspace(-1,1,40))<.30;ce=Q[0]-T[0]*.004*G-B[0]*h[2]*.35;A0,A1=L[~me][:14][-1],L[~me][14:][0]
    for n,i in enumerate(np.where(me)[0]):s=(n+1)/(me.sum()+1);L[i]=A0*(1-s)+A1*s-T[0]*.016*G*math.sin(pi*s)
    L=np.stack([np.convolve(np.pad(L[:,k],2,'edge'),np.ones(5)/5,'valid') for k in range(3)],1);refaz(P['boca'],tubo_malha(L,np.concatenate([np.linspace(.25,1,8),np.ones(24),np.linspace(1,.25,8)])*.0042*G*(1+p.get('abre',0.)*3),8,ref=B[0]));P['boca'].matrix_world=Matrix.Identity(4)
    # nadadeira
    nu,nv=170,9;un=np.linspace(.135,.995,nu);I=lambda Z:np.stack([np.interp(un,U,Z[:,k]) for k in range(3)],1);q,b,s,tt=I(Q),I(B),I(S),I(T);hh=np.interp(un,U,h);v=np.linspace(0,1,nv);al=.050*G*suave(.0,.10,(un-.135)/.86)*(1-.35*un)*np.sqrt(np.clip(1-((un-.135)/.86)**14,0,1));on=p.get('onda',1.);f=np.sin(un*46-tm*p.get('vel',9.));Y=q[:,None]-b[:,None]*(hh[:,None]*.90+al[:,None]*v[None])[...,None]+s[:,None]*(.026*G*on*f[:,None]*v[None]**1.2*suave(0,.08,(un-.135))[:,None])[...,None]+tt[:,None]*(al[:,None]*.45*v[None]**1.5)[...,None]
    refaz(P['nad'],np.concatenate([(Y+s[:,None]*.0025*G).reshape(-1,3),(Y-s[:,None]*.0025*G).reshape(-1,3)]));P['nad'].matrix_world=Matrix.Identity(4)
    k=int(np.searchsorted(U,.118));bt=p.get('peito',0.)
    for l,sg in(('e',1),('d',-1)):
        r0=sup(k,sg*1.75);d=norm(T[k]*.9+S[k]*sg*(.62+.25*math.sin(tm*6+sg)+bt)-B[k]*(.22+.18*math.sin(tm*6+.8)));nz=norm(B[k]*.6+S[k]*sg*.8);yy=norm(np.cross(nz,d));por(P['peit'+l],np.stack([d,yy,np.cross(d,yy)],1),r0-d*.008*G,.082*G)
    return Q,T,S,B
def sup2(i,f,an,Q,B,S,h,w,q=1.):
    g=lambda Z:Z[i]*(1-f)+Z[min(i+1,len(Z)-1)]*f;return g(Q)+(g(B)*math.cos(an)*g(h)+g(S)*math.sin(an)*g(w))*q
