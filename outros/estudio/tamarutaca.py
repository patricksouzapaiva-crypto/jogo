"""Tamarutaca em 3D: placas rígidas articuladas (como no animal), olhos em hastes, braços-martelo, patas, nadadeiras e leque da cauda.
Eixo do corpo: cabeça em -x, rabo em +x, lateral y, alto z. Cada peça nasce no próprio ponto de articulação (origem)."""
from nucleo import *
def placa(nome,comp,w0,w1,h0,h1,mat,cor,nu=40,nv=72,aba=.10,labio=.035):
    u=np.linspace(0,1,nu);a=np.linspace(0,tau,nv,endpoint=False);U,A=np.meshgrid(u,a,indexing='ij');w=w0+(w1-w0)*U;h=h0+(h1-h0)*U;s,k=np.sin(A),np.cos(A);pot=lambda x,n:np.sign(x)*np.abs(x)**n
    inf=k<0;Y=w*pot(s,.86);Z=np.where(inf,h*.62*pot(k,.8),h*pot(k,.92));lado=np.exp(-((np.abs(A-pi)-1.15)/.30)**2);Z=Z-lado*aba*1.5;Y=Y+np.sign(s)*lado*aba*.35
    ar=1+labio*np.exp(-((U-.90)/.045)**2)/h0-.05*np.exp(-((U-.79)/.03)**2)-.16*suave(.12,0,U)-.10*suave(.965,1,U);Y*=ar;Z*=ar;X=comp*(U*1.16-.10)+lado*comp*.16*U
    V=np.stack([X,Y,Z],-1);return objeto(nome,V,grade(nu,nv,True,True),cor(U,k,V),mat)
def corpo_cor(seed,comp):
    def f(U,k,V):
        n=ruido3(V+seed,2.2,seed);C=degr(np.clip(.52-.5*k+.30*(n-.5),0,1),'#3f9a62','#5fb158','#98c85a','#d6d574','#f6b865');C=mist(C,'#2a7a5e',suave(.56,.72,ruido3(V+seed,5.,seed+1))*np.clip(k+.3,0,1)*.65);C=mist(C,'#2a7a66',np.exp(-((U-.79)/.03)**2)*.8);C=mist(C,'#37d6c4',np.exp(-((U-.91)/.035)**2)*np.clip(k+.75,0,1));return mist(C,'#f28a3a',np.exp(-((k+.42)/.16)**2)*suave(.2,.6,U)*.9)
    return f
def membro(P):return P
def chicote(nome,n,comp,r,mat,c1,c2):
    """Antena: n elos rígidos; a física move cada elo."""
    L=comp/n;o=[]
    for i in range(n):
        a,b=r*(1-.8*i/n),r*(1-.8*(i+1)/n);cor=lambda t,k,V,i=i:np.broadcast_to(hexa(c1 if (i//2)%2 else c2),t.shape+(3,));o.append(torno(f'{nome}{i}',[0,L*.5,L*1.12],[a*1.05,a,b],cor,mat,nv=9,seg=2))
    return o,L
def criar():
    global MAT;M=MAT={'casca':anime('casca',agua=.30,brilho_=.75,duro=70),'braco':anime('braco',sombra='#8a4f8a',forca=.62,brilho_=.9,duro=90),'olho':anime('olho',palpebra=True,sombra='#6a6ac0',forca=.55,rim=0,pincel=.03,corte=-.15,quente=0),'fino':anime('fino',sombra='#8a4f8a',forca=.6,brilho_=.0),'pa':anime('pa',sombra='#6a5aa8',forca=.5)}
    P={}
    # ---- carapaça ----
    nu,nv=220,240;u=np.linspace(0,1,nu);a=np.linspace(0,tau,nv,endpoint=False);U,A=np.meshgrid(u,a,indexing='ij');s,k=np.sin(A),np.cos(A);W=np.interp(U,[0,.05,.15,.35,.6,.85,1],[.07,.17,.27,.42,.54,.58,.55]);H=np.interp(U,[0,.05,.15,.35,.6,.85,1],[.05,.11,.19,.36,.48,.50,.46]);zc=np.interp(U,[0,.2,.5,1],[-.05,-.02,.0,.0])
    for q in(W,H,zc):
        for _ in range(60):q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
    pot=lambda x,n:np.sign(x)*np.abs(x)**n;lado=np.exp(-((np.abs(A-pi)-1.0)/.34)**2);Y=W*pot(s,.84);Z=zc+np.where(k<0,H*.58*pot(k,.8),H*pot(k,.9))-lado*.20*suave(.25,.7,U);X=-1.85+1.98*U+lado*.10*U;sulco=np.exp(-((U-.30-.10*(1-k)*.5)/.016)**2);r_=1-.055*sulco*suave(-.7,-.1,k)+.03*np.exp(-((U-.955)/.02)**2);Y*=r_;Z=zc+(Z-zc)*r_
    V=np.stack([X,Y,Z],-1);n=ruido3(V,2.,3);C=degr(np.clip(.50-.5*k+.28*(n-.5),0,1),'#3f9a62','#62b45a','#9ccb5c','#dcd878','#f6b865');C=mist(C,'#2a7a5e',suave(.58,.74,ruido3(V,4.4,5))*np.clip(k+.2,0,1)*.6)
    rosto=suave(.31,.285,U-.05*(1-k)+.012*np.sin(A*9));C=mist(C,'#ffb04a',rosto*.95);C=mist(C,'#fff0c4',np.exp(-((U-.31-.05*(1-k)-.004)/.007)**2)*.8)
    rg=np.random.default_rng(11);pts=[]
    for _ in range(6000): # pintas de leopardo nos flancos
        i,j=rg.integers(int(nu*.42),int(nu*.90)),rg.integers(nv);
        if -.55<k[i,j]<.55 and all(np.linalg.norm(V[i,j]-V[p])>.27 for p in pts):pts.append((i,j))
    for z,(i,j) in enumerate(pts):
        d=np.linalg.norm(V-V[i,j],axis=-1)*(1+.35*(ruido3(V,5.,20+z,1)-.5));R=.046+.030*rg.random();C=mist(C,'#fff2cf',suave(R*1.72,R*1.64,d));C=mist(C,'#5a2314',suave(R*1.06,R*.98,d))
    C=mist(C,'#37d6c4',np.exp(-((U-.965)/.014)**2)*np.clip(k+.8,0,1));P['carapaca']=objeto('carapaca',V,grade(nu,nv,True,True),C,M['casca'])
    for l,sg in(('e',1),('d',-1)): # boca: um traço de cada lado do focinho
        t_=np.linspace(0,1,30);q=[]
        for x_ in t_:
            uu=.012+.17*x_;aa=(1.98-.30*x_**1.5)*sg;f_=uu*(nu-1);ii=int(f_);jj=int(round((aa%tau)/tau*nv))%nv;q.append(V[ii,jj]*(1-f_+ii)+V[ii+1,jj]*(f_-ii))
        q=np.array(q)
        for _ in range(12):q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
        r_=.013*np.sin(np.linspace(.25,pi-.05,30))**.7;an=np.linspace(0,tau,8,endpoint=False);VV=np.stack([q[:,None,0]+0*an[None],q[:,None,1]+r_[:,None]*np.sin(an),q[:,None,2]+r_[:,None]*np.cos(an)],-1);P['boca'+l]=objeto('boca'+l,VV,grade(30,8,True,True),None,tinta('t_boca'+l,'#5a2016'))
    # ---- tórax e abdome ----
    for i in range(4):P[f't{i}']=placa(f't{i}',.235,.50,.51,.42+.01*i,.43+.01*i,M['casca'],corpo_cor(i+1,.235),nu=26,aba=.07,labio=.030)
    for i in range(5):w=.555-.022*i;P[f'a{i}']=placa(f'a{i}',.47-.012*i,w-.02,w,.44-.018*i,.445-.018*i,M['casca'],corpo_cor(i+9,.47),nu=40,aba=.12)
    # ---- cauda ----
    nu,nv=70,80;u=np.linspace(0,1,nu);v=np.linspace(-1,1,nv);U,Vv=np.meshgrid(u,v,indexing='ij');comp=.78;w=np.interp(U,[0,.15,.5,.8,1],[.36,.45,.46,.38,.30]);X=comp*U*(1-.10*np.abs(Vv)**2)+.07*suave(.85,1,U)*np.cos(Vv*3*pi)**2;Y=w*Vv;top=.20*(1-Vv**2)**.6*(1-.72*U)+.03;cr=sum(np.exp(-((Vv-c)/.05)**2) for c in(-.62,-.32,0,.32,.62));Zt=top+.035*cr*suave(.05,.25,U)*(1-.5*U)
    n=ruido3(np.stack([X,Y,Zt],-1),3.,31);C=degr(np.clip(U*1.1+.3*(n-.5),0,1),'#2f9a5a','#1fa8a8','#2487dc','#3b56d6','#d8456a');C=mist(C,'#ffd27a',cr*.35*suave(.1,.4,U))
    VV=np.concatenate([np.stack([X,Y,Zt],-1).reshape(-1,3),np.stack([X,Y,-.10*(1-Vv**2)**.5*(1-.6*U)-.01],-1).reshape(-1,3)]);F=grade(nu,nv,False);F=[f[::-1] for f in F]+[tuple(i+nu*nv for i in f) for f in F]
    N=nu*nv;borda=[i*nv for i in range(nu)]+[(nu-1)*nv+j for j in range(1,nv)]+[i*nv+nv-1 for i in range(nu-2,-1,-1)]+[j for j in range(nv-2,0,-1)];F+=[(borda[i],borda[(i+1)%len(borda)],borda[(i+1)%len(borda)]+N,borda[i]+N) for i in range(len(borda))];P['telson']=objeto('telson',VV,F,np.concatenate([C.reshape(-1,3)]*2),M['casca'])
    def pa(nome,comp,larg,cs,franja,esp=.022,fcor='#ff7a3c'):
        nu,nv=40,26;u=np.linspace(0,1,nu);v=np.linspace(-1,1,nv);U,Q=np.meshgrid(u,v,indexing='ij');w=larg*np.sin(np.clip(U*.93+.05,0,1)**.8*pi)**.62;X=comp*U;Y=w*Q;Z=esp*(1-Q**2)**.5+.03*(1-Q**2)-.05*U**2;C=degr(U,*cs);C=mist(C,'#fff0c0',np.exp(-(Q/.05)**2)*.5);A_=np.stack([X,Y,Z],-1).reshape(-1,3);B=np.stack([X,Y,Z-2*esp*(1-Q**2)**.5-.004],-1).reshape(-1,3);F=grade(nu,nv,False);FF=[f[::-1] for f in F]+[tuple(i+nu*nv for i in f) for f in F];cc=[C.reshape(-1,3)]*2;VV=[A_,B];base=2*nu*nv;r=np.random.default_rng(4)
        for sgn in(-1,1): # cerdas da borda
            for t in np.linspace(.16,.995,franja):
                wx=larg*np.sin(min(1,t*.93+.05)**.8*pi)**.62;p=np.array([comp*t,sgn*wx*.98,-.05*t*t]);d=np.array([.35+1.1*t**6*2,sgn*(1-.75*t**5),r.normal(0,.05)]);d/=np.linalg.norm(d);c=larg*.42*(.8+.4*r.random());l=np.array([.006,.0,.0]);VV.append(np.array([p-l,p+l,p+d*c]));FF.append((base,base+1,base+2));base+=3;cc.append(np.tile(hexa(fcor),(3,1)))
        return objeto(nome,np.concatenate(VV),FF,np.concatenate(cc),M['pa'])
    for l in'ed':
        P['uro1'+l]=pa('uro1'+l,.62,.17,('#1fa8a8','#2487dc','#3b56d6'),46);P['uro2'+l]=pa('uro2'+l,.50,.13,('#2fbf9a','#25a8d8','#2f6fe0'),38);pass
        for i in range(5):P[f'pleo{i}{l}']=pa(f'pleo{i}{l}',.40-.02*i,.12,('#ffb45a','#f27a3c','#e0503a'),26)
        # ---- olhos ----
        P['haste'+l]=torno('haste'+l,[0,.1,.2,.27],[.095,.085,.10,.135],lambda t,k,V:degr(t,'#ffa24a','#f58a7a','#e9a0d0'),M['fino'])
        nu,nv=64,90;th=np.linspace(0,pi,nu);ph=np.linspace(0,tau,nv,endpoint=False);TT,Ph=np.meshgrid(th,ph,indexing='ij');D=np.stack([np.sin(TT)*np.cos(Ph),np.sin(TT)*np.sin(Ph),np.cos(TT)],-1);R=np.array([.235,.225,.285]);VV=D*R+np.array([0,0,.23]);C=degr((1-D[...,2])/2,'#e6fff4','#b4f0e6','#7fd0e2','#6a9ee0');z=D[...,2]
        C=mist(C,'#8f78d8',suave(.17,.155,np.abs(z))*.75);C=mist(C,'#f0dcff',suave(.036,.026,np.abs(z))*.8);fr=D[...,0]<0;Y,Zz=D[...,1],D[...,2];ov=lambda y,z,a,b:np.sqrt(((Y-y)/a)**2+((Zz-z)/b)**2);q=lambda y,z,a,b:np.where(fr,suave(1.03,.97,ov(y,z,a,b)),0)
        C=mist(C,'#2c2f6e',q(0,0,.46,.60));C=mist(C,'#10122e',q(0,.05,.40,.52));C=mist(C,'#4f7fd0',q(0,-.30,.27,.20)*.75);C=mist(C,'#ffffff',q(.15,.25,.145,.19));C=mist(C,'#ffffff',q(-.17,-.20,.065,.08));P['olho'+l]=objeto('olho'+l,VV,grade(nu,nv),C,M['olho']);P['olho'+l]['palp']=0.;P['olho'+l]['bravo']=0.
        # ---- braço-martelo ----
        q=lambda *cs:(lambda t,k,V:mist(degr(np.clip(t+.12*(ruido3(V,4.,9)-.5),0,1),*cs),'#fff0cc',suave(-.1,-.9,k)*.6))
        P['mero'+l]=torno('mero'+l,[0,.12,.35,.65,.92,1.05],[.075,.15,.205,.20,.15,.09],q('#e8862e','#f5a53a','#ffc458'),M['braco'],achata=.80,redondo=6);P['carpo'+l]=torno('carpo'+l,[-.15,-.02,.08,.20],[.15,.15,.15,.14],q('#ffb64c','#f59438'),M['braco'],redondo=2.2);P['propodo'+l]=torno('propodo'+l,[0,.12,.4,.7,.90,.98],[.08,.125,.13,.115,.10,.06],q('#ffc458','#ffa63c','#f37a30','#e4552c'),M['braco'],achata=.85,redondo=7)
        P['martelo'+l]=torno('martelo'+l,[-.25,-.18,-.05,.08,.19,.31,.43,.54],[.05,.20,.255,.24,.16,.085,.05,.008],lambda t,k,V:mist(degr(t,'#fff0dc','#ff5a40','#e8242c','#c0142a','#8a1030'),'#ff9a70',suave(.5,1,k)*.35),M['braco'],curva=lambda t:-.10*np.clip(t-.5,0,1)**2*2)
        # ---- patas e maxilípedes ----
        for i in range(3):
            P[f'coxa{i}{l}']=torno(f'coxa{i}{l}',[0,.08,.36,.5],[.035,.052,.044,.036],lambda t,k,V:degr(t,'#d8482e','#f0683a'),M['fino'],nv=24);P[f'tibia{i}{l}']=torno(f'tibia{i}{l}',[0,.08,.3,.44,.55],[.034,.042,.030,.040,.008],lambda t,k,V:degr(t,'#f0683a','#ff9a4c','#ffd08a'),M['fino'],nv=24)
        for j in range(2):P[f'ant{j}{l}'],P.setdefault('antL',{})[j]=chicote(f'ant{j}{l}',18,1.45-.45*j,.023,M['fino'],'#ff8a34','#ffe0a0')
    cores={'casca':'#123a34','braco':'#5a2016','olho':'#1c2350','fino':'#5a2016','pa':'#4a1f30'};tin={k:tinta('t_'+k,v) for k,v in cores.items()}
    for n,o in P.items():
        if n=='antL' or n.startswith('boca'):continue
        for q in (o if isinstance(o,list) else [o]):k=q.data.materials[0].name.split('.')[0];contorno(q,tin[k],.006 if n.startswith('ant') else .009 if n[:4] in('maxi','coxa','tibi','pleo','esca','uro1','uro2') else .018)
    for n,o in P.items():
        if n!='antL' and n.endswith('e') and n[:4] in('mero','carp','prop','mart','coxa','tibi'):o.color=(.62,.68,.86,1)
    return P
