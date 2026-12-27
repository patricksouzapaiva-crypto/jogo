"""Pinta a mão (pele, juntas, dobras, unhas com meia-lua e ponta clara) e dá volume às unhas. Roda depois do prepara_mao.py -> tec/mao3.blend + tec/mao_cor.png + tec/mao_uni.png"""
import bpy,numpy as np,cv2,bmesh
from scipy.interpolate import griddata,splprep,splev
D='/dev/shm/ob/tec/';X0,Z0,T,S=-.24,.54,.48,4096
UN={'ind':([(-.053,.9255),(-.061,.928),(-.067,.934),(-.0705,.942),(-.0700,.951),(-.0650,.9585),(-.056,.9635),(-.047,.9640),(-.0415,.960),(-.0395,.951),(-.0390,.941),(-.0415,.932),(-.046,.927)],(0,1)),
'med':([(.039,.9580),(.032,.9600),(.0265,.9660),(.0225,.974),(.0225,.982),(.028,.9885),(.037,.9935),(.047,.9935),(.054,.9895),(.0565,.982),(.0570,.973),(.0540,.9645),(.047,.9590)],(0,1)),
'ane':([(.1175,.9295),(.1105,.9320),(.1055,.9380),(.1030,.9460),(.1040,.9540),(.1090,.9610),(.1170,.9650),(.1255,.9645),(.1315,.9600),(.1340,.9520),(.1340,.9430),(.1310,.9350),(.1255,.9305)],(.05,1)),
'min':([(.2020,.8580),(.1950,.8610),(.1912,.8670),(.1900,.8745),(.1915,.8820),(.1960,.8880),(.2020,.8905),(.2080,.8890),(.2125,.8835),(.2140,.8760),(.2135,.8675),(.2090,.8605)],(.12,1)),
'pol':([(-.1885,.7585),(-.1835,.7530),(-.1800,.7450),(-.1815,.7375),(-.1875,.7305),(-.1930,.7290),(-.2020,.7390),(-.2110,.7490),(-.2100,.7550),(-.1990,.7580)],(-.25,1))}
with bpy.data.libraries.load(D+'mao2.blend') as (a,b):b.meshes=['mao2']
me=b.meshes[0]
def co(me):P=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',P);return P.reshape(-1,3)
def dentro(P,q,f=0):return np.array([0])
suave=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
px=lambda x,z:((x-X0)/T*S,(Z0+T-z)/T*S)
xx,yy=np.meshgrid((np.arange(S)+.5)/S*T+X0,Z0+T-(np.arange(S)+.5)/S*T);xx=xx.astype('f4');yy=yy.astype('f4')
G={}
for n,(pt,ax) in UN.items():
    q=np.array(pt);q=np.vstack([q,q[:1]]);tk,_=splprep(q.T,s=0,per=True);c=np.array(splev(np.linspace(0,1,300),tk)).T;u,v=px(c[:,0],c[:,1]);M=np.zeros((S,S),'u1');cv2.fillPoly(M,[np.stack([u,v],1).round().astype('i4')],255)
    di=(cv2.distanceTransform(M,cv2.DIST_L2,5)-cv2.distanceTransform(255-M,cv2.DIST_L2,5))*T/S;ax=np.array(ax)/np.hypot(*ax);t=c@ax;G[n]=(di.astype('f4'),ax,t.min(),t.max(),c.mean(0),c)
# ---- mais malha nas unhas
bm=bmesh.new();bm.from_mesh(me)
for r in range(2):
    ed=set()
    for v in bm.verts:
        if v.normal.y<-.0:
            for n in('ind','med','ane','min'):
                d,_,_,_,m,_=G[n]
                if abs(v.co.x-m[0])<.024 and abs(v.co.z-m[1])<.024:
                    u,w=px(v.co.x,v.co.z)
                    if d[int(w),int(u)]>-.002:ed.update(v.link_edges)
    bmesh.ops.subdivide_edges(bm,edges=list(ed),cuts=1,use_grid_fill=False);print('malha',r,len(bm.verts))
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.to_mesh(me);bm.free()
P=co(me);N=np.empty(len(P)*3,'f');me.vertices.foreach_get('normal',N);N=N.reshape(-1,3)
def am(I,P):u,v=px(P[:,0],P[:,2]);return cv2.remap(I,u.astype('f4').reshape(-1,1),v.astype('f4').reshape(-1,1),cv2.INTER_LINEAR,borderMode=1).ravel()
for n in('ind','med','ane','min'):
    d,ax,t0,t1,m,_=G[n];k=np.where((abs(P[:,0]-m[0])<.03)&(abs(P[:,2]-m[1])<.03)&(P[:,1]<np.quantile(P[(abs(P[:,0]-m[0])<.006)&(abs(P[:,2]-m[1])<.006)][:,1],.35)+.022))[0]
    e=am(d,P[k]);Q=P[k]-[m[0],0,m[1]];x,z=Q[:,0]/.02,Q[:,2]/.02;t=(Q[:,0]*ax[0]+Q[:,2]*ax[1]+m@ax-t0)/(t1-t0);A=lambda i:np.stack([np.ones(len(i)),x[i],z[i],x[i]**2,x[i]*z[i],z[i]**2,x[i]**4],1);b_=np.where((e>.0015)&(t<.82)&(N[k,1]<-.35))[0]
    c,*_=np.linalg.lstsq(A(b_),Q[b_,1],rcond=None);i=np.where((e>0)&(N[k,1]<.1))[0];f=A(i)@c;print(n,'ajuste',len(b_),float(np.abs(A(b_)@c-Q[b_,1]).mean()));h=.0013*suave(e[i]/.0014);w=suave(e[i]/.0009);P[k[i],1]=Q[i,1]*(1-w)+(f-h)*w
    j=np.where((e<=0)&(e>-.0016)&(t<.75)&(N[k,1]<.1))[0];P[k[j],1]+=.0005*np.sin((-e[j]/.0016)*np.pi)   # sulco em volta
me.vertices.foreach_set('co',P.astype('f').ravel());me.update();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
# ---- pintura
k=N[:,1]<.15;k&=P[:,2]>Z0-.02;R=1024;gx,gz=np.meshgrid(np.linspace(X0,X0+T,R),np.linspace(Z0+T,Z0,R));y=griddata(P[k][:,[0,2]],P[k][:,1],(gx,gz),method='linear');o=np.isfinite(y);y=np.where(o,y,.05).astype('f4');B=lambda q,s:cv2.GaussianBlur(q.astype('f4'),(0,0),s)
cav=(B(y,.8)-B(y*o,7)/np.maximum(B(o,7),1e-3))/.0016;oc=np.zeros((R,R),'u1');u=((P[k][:,0]-X0)/T*R).astype(int).clip(0,R-1);v=((Z0+T-P[k][:,2])/T*R).astype(int).clip(0,R-1);oc[v,u]=1;oc=cv2.morphologyEx(oc,cv2.MORPH_CLOSE,np.ones((7,7),'u1'));gr=np.hypot(cv2.Sobel(y,5,1,0,scale=1/8),cv2.Sobel(y,5,0,1,scale=1/8))/(T/R);sg=np.clip(cv2.distanceTransform(oc,cv2.DIST_L2,5)/9-.35,0,1)*(1-suave((B(gr,2)-.9)/.8));cav*=B(sg,2)   # só no miolo dos dedos, nunca na borda
cav[~o]=0;cav=cv2.resize(cav.astype('f4'),(S,S),interpolation=cv2.INTER_CUBIC);cv_=np.clip(cav,0,1.4);al=np.clip(-cav,0,1)
g=np.random.default_rng(3);ru=lambda s,z=S:cv2.resize(B(g.normal(size=(z//s,z//s)),1.2),(S,S),interpolation=cv2.INTER_CUBIC);nm=lambda q:(q-q.mean())/q.std()
base=np.array([203,152,122],'f4');C=np.repeat(base[None,None],S,0).repeat(S,1);man=nm(ru(90))*.55+nm(ru(28))*.35;C*=(1+.022*man+.018*nm(ru(6)))[...,None]
ver=np.zeros((S,S),'f4')
for n,(d,ax,t0,t1,m,_) in G.items():   # ponta e juntas mais rosadas
    ver+=.75*np.exp(-(((xx-m[0])/.022)**2+((yy-m[1])/.030)**2))
for x,z,r in((-.055,.825,.026),(.036,.842,.026),(.113,.812,.024),(.172,.785,.022),(-.053,.892,.017),(.035,.915,.018),(.117,.888,.017),(.19,.825,.015),(-.165,.70,.022),(-.045,.63,.03),(.03,.64,.03),(.09,.62,.03)):ver+=.55*np.exp(-(((xx-x)/r)**2+((yy-z)/(r*.8))**2))
ver=np.clip(ver*(1+.18*man),0,1)[...,None];C=C*(1-ver)+C*np.array([1.035,.86,.83],'f4')*ver;C*=1-cv_[...,None]*np.array([.17,.27,.30],'f4');C*=1+al[...,None]*.035
RU=np.full((S,S),.52,'f4')+.05*cv_
for n,(d,ax,t0,t1,m,c) in G.items():
    t=(xx*ax[0]+yy*ax[1]-t0)/(t1-t0);lat=((xx-m[0])*ax[1]-(yy-m[1])*ax[0])/.0165;w=suave(d/.00035)
    U=np.repeat(np.array([222,164,146],'f4')[None,None],S,0).repeat(S,1);U*=(1+.018*nm(ru(16))+.012*np.sin(lat*46+1.5*np.sin(lat*9)))[...,None]
    U+=(np.array([-10,-20,-20],'f4'))*suave((t-.45)/.38)[...,None]
    lu=suave((.27-t-.20*lat**2)/.07)[...,None]*(.75 if n!='min' else .3);U=U*(1-lu)+np.array([236,204,190],'f4')*lu
    pt=suave((t-.865-.10*lat**2*-1)/.022)[...,None];U=U*(1-pt)+np.array([240,227,208],'f4')*pt
    li=np.exp(-((t-.855+.10*lat**2)/.014)**2)[...,None]*.25;U*=1-li*np.array([.12,.25,.28],'f4')
    U*=1-(np.exp(-(np.clip(d,0,1)/.0010)**2)*.16)[...,None]
    fo=np.exp(-((d+.0011)/.0011)**2)*(d<=0)*suave((.80-t)/.12);C*=1-fo[...,None]*np.array([.10,.24,.26],'f4')
    C=C*(1-w[...,None])+U*w[...,None];RU=RU*(1-w)+.20*w
cv2.imwrite(D+'mao_cor.png',C[...,::-1].clip(0,255).astype('u1'));cv2.imwrite(D+'mao_uni.png',(RU*255).clip(0,255).astype('u1'))
me.name='mao3';bpy.data.libraries.write(D+'mao3.blend',{me});print('pronto',len(me.vertices))
