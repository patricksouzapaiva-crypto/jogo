"""Peças de tela: palco do personagem, relógio, placar, globo, sinais, gaveta, DNA."""
from base import *
from mascote import desenha,Pose,Ator,APONTA,PENSA,NEUTRO,volume,une,oval,seg,capsula,grosso
def P2(*p):return skia.Point(*p)
# ------------------------------------------------------------------ palco
@functools.lru_cache(6)
def _palco(esquema):
    a={'roxo':((92,34,176),(20,9,44),AMAR,(150,70,240)),'azul':((20,96,170),(8,14,48),AMAR,(60,190,240)),'verm':((190,40,60),(36,8,30),AMAR,(250,110,60))}[esquema]
    s=skia.Surface(W,H);c=s.getCanvas();c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H*.46),1180,[skia.Color(*a[0]),skia.Color(*a[1])])))
    reticula(c,-20,-10,620,420,a[3],.32,26);c.save();c.translate(W,H);c.rotate(180);reticula(c,-20,-10,620,420,a[3],.32,26);c.restore()
    for x,y,w,h,k,sem,rot in((250,70,900,46,a[3],3,-16),(60,150,700,26,a[2],5,-16),(1700,120,820,40,a[2],8,-16),(1820,210,700,60,a[3],4,-16),(160,980,800,34,a[2],6,-14),(1760,900,700,30,a[3],7,-14)):pincel(c,x,y,w,h,k,sem,rot,1,.8)
    # chão pincelado, como na arte do canal
    for dx,dy,w,h,k,sem in((0,0,1240,120,a[3],11),(60,18,1010,72,a[2],12),(-40,14,760,44,(58,16,120) if esquema!='azul' else (10,50,110),13)):
        c.save();c.translate(W/2+dx,H-118+dy);c.drawPath(_pinc_el(w,h,sem),tin(k));c.restore()
    return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3].copy()
def _pinc_el(w,h,sem):
    rg=np.random.default_rng(sem);n=70;p=skia.Path();p.addPoly([P2(math.cos(2*math.pi*i/n)*w/2*(1+rg.uniform(-.05,.06)*abs(math.cos(2*math.pi*i/n))**3),math.sin(2*math.pi*i/n)*h/2*(1+rg.uniform(-.06,.06))) for i in range(n)],True);return p
def palco(T,g,esq='roxo',giro=.05):
    T.a[...,:3]=_palco(esq);raios(T.c,W/2,H*.5,14,BRA,.05,g*giro)
# ------------------------------------------------------------------ relógio do fôlego
def relogio(c,seg_,x,y,R,t=9,parado=False,puls=0):
    k=elast(t,2.4,7) if t<2 else 1;k*=1+puls*.05;c.save();c.translate(x,y);c.scale(k,k);c.translate(-x,-y)
    p=tin(ESC,.55);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,R*.09));c.drawCircle(x+R*.06,y+R*.1,R*1.1,p)
    # botão e alças
    for a,l,w in((-90,1.33,.24),(-52,1.22,.15)):
        q=math.radians(a);c.drawLine(x+math.cos(q)*R,y+math.sin(q)*R,x+math.cos(q)*R*l,y+math.sin(q)*R*l,tin(ESC,1,R*(w+.09)));c.drawLine(x+math.cos(q)*R,y+math.sin(q)*R,x+math.cos(q)*R*l,y+math.sin(q)*R*l,tin(AMAR,1,R*w))
    c.drawCircle(x,y,R*1.12,tin(ESC));c.drawCircle(x,y,R*1.05,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(x,y-R),P2(x,y+R)],[skia.Color(255,226,70),skia.Color(240,150,0)])));c.drawCircle(x,y,R*.86,tin(ESC));c.drawCircle(x,y,R*.82,tin((40,20,72)))
    for i in range(60):
        a=math.radians(i*6-90);on=seg_%60>=i or seg_>=60;l=.13 if i%5==0 else .07;c.drawLine(x+math.cos(a)*R*.78,y+math.sin(a)*R*.78,x+math.cos(a)*R*(.78-l),y+math.sin(a)*R*(.78-l),tin(AMAR if on else BRA,1 if on else .22,R*(.045 if i%5==0 else .028)))
    a=math.radians((seg_%60)*6-90);c.drawLine(x-math.cos(a)*R*.1,y-math.sin(a)*R*.1,x+math.cos(a)*R*.66,y+math.sin(a)*R*.66,tin(VERM,.9,R*.05));c.drawCircle(x,y,R*.07,tin(VERM))
    s=f"{int(seg_)//60}:{int(seg_)%60:02d}";f=fonte(R*.62,'Bangers');w=f.measureText(s);b=f.getPath
    for q in(tin(ESC,1,R*.16),tin(BRA)):c.drawString(s,x-w/2,y+R*.5,f,q)
    c.restore()
# ------------------------------------------------------------------ placar das três casinhas
def icone(c,qual,x,y,e,cor=ESC,larg_=9):
    c.save();c.translate(x,y);c.scale(e,e);L=lambda k=1:tin(cor,1,larg_*k)
    if qual=='folego':
        c.drawPath(seg((0,-62),(0,-20)),L(1.2))
        for l in(-1,1):
            p=skia.Path();p.moveTo(0,-22);p.quadTo(l*8,-18,l*13,-8);p.cubicTo(l*14,-46,l*32,-52,l*46,-22);p.cubicTo(l*60,8,l*62,44,l*52,54);p.cubicTo(l*36,56,l*14,46,l*13,26);p.lineTo(l*13,-8);c.drawPath(p,L());c.drawPath(seg((l*22,0),(l*34,8),(l*42,28)),L(.7))
    elif qual=='ouvido':
        p=skia.Path();p.moveTo(-30,-10);p.cubicTo(-36,-64,40,-66,36,-12);p.cubicTo(34,14,10,16,8,38);p.cubicTo(4,62,-22,60,-24,42);c.drawPath(p,L());p=skia.Path();p.moveTo(-12,-8);p.cubicTo(-14,-38,18,-38,16,-10);p.cubicTo(14,4,0,2,0,16);c.drawPath(p,L(.85))
        for i in(1,2):c.drawArc(skia.Rect.MakeLTRB(20+14*i-30,-46-8*i+30,56+14*i,20+8*i+0),-38,76,False,L(.7)) if False else None
    elif qual=='rosto':
        c.drawOval(skia.Rect.MakeLTRB(-42,-56,42,56),L());
        for l in(-1,1):c.drawCircle(l*17,-10,6,tin(cor))
        c.drawPath(seg((0,-6),(6,12),(-3,14)),L(.7));c.drawPath(seg((-16,30),(0,40),(16,30)),L(.8))
    c.restore()
def casinha(c,x,y,e,qual,nome,marcado=0.,giro=0.,corda=0):
    """plaquinha pendurada. y = centro; corda = altura até o prego"""
    c.save();c.translate(x,y-corda);c.rotate(giro);c.translate(0,corda);
    if corda:
        for l in(-1,1):c.drawLine(l*60*e,-92*e,l*20*e,-corda,tin(ESC,1,9));c.drawLine(l*60*e,-92*e,l*20*e,-corda,tin((222,200,150),1,4))
    c.scale(e,e);q=skia.Rect.MakeLTRB(-98,-98,98,112);c.drawRoundRect(skia.Rect.MakeLTRB(-92,-88,112,126),22,22,tin(ESC,.8));c.drawRoundRect(q,22,22,tin(ESC));cor=AMAR if marcado>.5 else (250,246,255);c.drawRoundRect(skia.Rect.MakeLTRB(-90,-90,90,104),16,16,tin(cor));reticula(c,-88,-86,120,70,(120,70,220),.16,16)
    icone(c,qual,0,-14,1.02);f=fonte(36,'Bangers');c.drawString(nome,-larg(nome,36,esp=0)/2,90,f,tin(ESC))
    if marcado>0:
        k=elast(marcado,3,8);c.save();c.translate(58,-62);c.scale(k,k);estouro(c,0,0,62,(40,190,80),12,3,8,lb=8,dent=.8);p=skia.Path();p.moveTo(-24,2);p.lineTo(-6,22);p.lineTo(28,-20);c.drawPath(p,tin(ESC,1,22));c.drawPath(p,tin(BRA,1,12));c.restore()
    c.restore()
def proibido(c,x,y,R,t,qual,rot=0):
    if t<=0:return
    k=elast(t,2.8,7);c.save();c.translate(x,y);c.scale(k,k);c.rotate(rot+math.sin(t*9)*6*math.exp(-t*3));c.drawCircle(6,10,R*1.12,tin(ESC,.6));c.drawCircle(0,0,R*1.1,tin(ESC));c.drawCircle(0,0,R*1.03,tin(BRA));c.scale(R/100,R/100)
    if qual=='agua':
        for j in range(3):
            p=skia.Path();p.moveTo(-74,26+j*20)
            for i in range(4):p.rQuadTo(9.5,-15,18.5,0);p.rQuadTo(9.5,15,18.5,0)
            c.save();q=skia.Path();q.addCircle(0,0,84);c.clipPath(q,True);c.drawPath(p,tin((30,130,220),1,10));c.restore()
        c.drawCircle(30,-34,15,tin(ESC));c.drawPath(seg((14,-14),(-18,2)),tin(ESC,1,20));c.drawPath(seg((14,-14),(-6,-40),(-26,-32)),tin(ESC,1,13))
    else:
        c.drawCircle(0,0,56,tin(ESC,1,16));c.drawCircle(0,2,15,tin(ESC))
        for a in(90,205,335):q=math.radians(a);c.drawLine(math.cos(q)*12,math.sin(q)*12,math.cos(q)*54,math.sin(q)*54,tin(ESC,1,17))
    c.drawCircle(0,0,90,tin(VERM,1,18));u=sai(r(t,.12,.3));c.drawLine(-62,-62,-62+124*u,-62+124*u,tin(VERM,1,18));c.restore()
def banco(c,x,y,e):
    c.save();c.translate(x,y);c.scale(e,e)
    for a,b in((-66,-92),(66,92),(-24,-34),(24,34)):
        c.drawLine(a,-86,b,0,tin(ESC,1,30));c.drawLine(a,-86,b,0,tin((150,86,40),1,15))
    c.drawLine(-80,-40,80,-40,tin(ESC,1,24));c.drawLine(-80,-40,80,-40,tin((176,104,50),1,10))
    c.drawRoundRect(skia.Rect.MakeLTRB(-116,-116,116,-72),22,22,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-107,-107,107,-81),14,14,tin(AMAR));c.drawRoundRect(skia.Rect.MakeLTRB(-96,-104,60,-98),3,3,tin(BRA,.6));c.restore()
def faixa(c,txt,y,t,tam=34,cor=AMAR,letra=ESC):
    if t<=0:return
    k=sai(r(t,0,.35));w=fonte(tam,'Outfit').measureText(txt)+70;c.save();c.translate(W/2,y+(1-k)*120);c.drawRoundRect(skia.Rect.MakeLTRB(-w/2+5,-tam*.9+7,w/2+5,tam*.75+7),12,12,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-w/2,-tam*.9,w/2,tam*.75),12,12,tin(cor));texto(c,txt,0,tam*.32,tam,letra);c.restore()
# ------------------------------------------------------------------ globo
@functools.lru_cache(1)
def paises():
    d=json.load(open('/dev/shm/ep2/geo/package/countries-50m.json'));k,o=d['transform']['scale'],d['transform']['translate'];A=[]
    for a in d['arcs']:
        q=np.cumsum(np.array(a,float),0);A.append(q*k+o)
    def anel(ix):return np.concatenate([(A[i] if i>=0 else A[~i][::-1])[(1 if j else 0):] for j,i in enumerate(ix)])
    L=[]
    for g in d['objects']['countries']['geometries']:
        t=g.get('type');pol=g['arcs'] if t=='MultiPolygon' else [g['arcs']] if t=='Polygon' else []
        L.append((g['properties']['name'],[[anel(x) for x in p] for p in pol]))
    return L
def proj(lon,lat,lo0,la0):
    a,b=np.radians(lon)-math.radians(lo0),np.radians(lat);f=math.radians(la0);cb=np.cos(b);x=cb*np.sin(a);y=math.cos(f)*np.sin(b)-math.sin(f)*cb*np.cos(a);z=math.sin(f)*np.sin(b)+math.cos(f)*cb*np.cos(a);return x,-y,z
def globo(c,cx,cy,R,lo0,la0,destaque={},arco=None,t=0,limite=None):
    c.save();q=skia.Path();q.addCircle(cx,cy,R)
    hal=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(cx,cy),R*1.25,[skia.Color(90,190,255,190),skia.Color(90,120,255,0)],[.8,1]));c.drawCircle(cx,cy,R*1.25,hal)
    c.save();c.clipPath(q,True);c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(cx-R*.35,cy-R*.4),R*1.7,[skia.Color(40,170,226),skia.Color(12,70,160),skia.Color(8,20,80)],[0,.55,1])))
    for la in range(-60,61,20):
        x,y,z=proj(np.linspace(-180,180,181),np.full(181,la),lo0,la0);_lin(c,x,y,z,cx,cy,R,tin(BRA,.13,2))
    for lo in range(-180,180,20):
        x,y,z=proj(np.full(91,lo),np.linspace(-90,90,91),lo0,la0);_lin(c,x,y,z,cx,cy,R,tin(BRA,.13,2))
    som=skia.Path();T=skia.Path();D={}
    for nome,pol in paises():
        pp=skia.Path()
        for p in pol:
            for an in p:
                x,y,z=proj(an[:,0],an[:,1],lo0,la0)
                if z.max()<0:continue
                m=z<0;n=np.hypot(x,y)+1e-9;x=np.where(m,x/n,x);y=np.where(m,y/n,y);X=cx+x*R;Y=cy+y*R
                if limite and (X.max()<-50 or X.min()>W+50 or Y.max()<-50 or Y.min()>H+50):continue
                st=max(1,int(len(X)/ (4000 if R>900 else 500)));pp.addPoly([P2(float(a),float(b)) for a,b in zip(X[::st],Y[::st])],True)
        pp.setFillType(skia.PathFillType.kEvenOdd)
        if nome in destaque:D[nome]=pp
        else:T.addPath(pp)
    e=max(1.5,R/260);T.setFillType(skia.PathFillType.kWinding);s2=skia.Path(T);s2.offset(R*.008,R*.012);c.drawPath(s2,tin(ESC,.5));c.drawPath(T,tin((126,196,96)));c.drawPath(T,tin(ESC,.9,e))
    for n,pp in D.items():
        a=destaque[n];
        if a>0:
            s2=skia.Path(pp);s2.offset(R*.008,R*.012);c.drawPath(s2,tin(ESC,.6));c.drawPath(pp,tin(tuple(int(mix(u,v,a)) for u,v in zip((126,196,96),AMAR))))
        else:c.drawPath(pp,tin((126,196,96)))
        c.drawPath(pp,tin(ESC,1,e))
    # luz e sombra de esfera
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(cx-R*.3,cy-R*.35),R*1.5,[skia.Color(255,255,255,60),skia.Color(0,0,0,0),skia.Color(6,2,40,190)],[0,.45,1])));c.restore()
    if arco:
        (lo1,la1),(lo2,la2),u=arco;a=np.array([_v3(lo1,la1)]);b=np.array([_v3(lo2,la2)]);om=math.acos(float((a*b).sum()));s=np.linspace(0,u,80)[:,None];v=(np.sin((1-s)*om)*a+np.sin(s*om)*b)/math.sin(om);alt=1+.16*np.sin(np.pi*s[:,0]);lon,lat=np.degrees(np.arctan2(v[:,1],v[:,0])),np.degrees(np.arcsin(v[:,2]));x,y,z=proj(lon,lat,lo0,la0);vis=(z>0)|(np.hypot(x,y)*alt>1);p=skia.Path();on=False
        for i in range(80):
            if vis[i]:(p.lineTo if on else p.moveTo)(float(cx+x[i]*R*alt[i]),float(cy+y[i]*R*alt[i]));on=True
            else:on=False
        k=min(15,max(6,R*.014));pa=tin(ESC,1,k*2.1);c.drawPath(p,pa);pb=tin(AMAR,1,k);pb.setPathEffect(skia.DashPathEffect.Make([k*3.2,k*2.4],-t*140));c.drawPath(p,pb)
    c.drawPath(q,tin(ESC,1,max(6,R*.016)));c.restore()
    def onde(lon,lat):x,y,z=proj(np.array([lon]),np.array([lat]),lo0,la0);return float(cx+x[0]*R),float(cy+y[0]*R),float(z[0])
    return onde
def _v3(lo,la):a,b=math.radians(lo),math.radians(la);return(math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b))
def _lin(c,x,y,z,cx,cy,R,p):
    q=skia.Path();on=False
    for i in range(len(x)):
        if z[i]>0:(q.lineTo if on else q.moveTo)(float(cx+x[i]*R),float(cy+y[i]*R));on=True
        else:on=False
    c.drawPath(q,p)
# ------------------------------------------------------------------ polaroid e gaveta
def polaroid(c,n,x,y,e,rot,corte=(.27,0,.73,.82),legenda=None):
    g=img(n);h,w=g.shape[:2];r_=np.ascontiguousarray(np.dstack([g[int(corte[1]*h):int(corte[3]*h),int(corte[0]*w):int(corte[2]*w)],np.full((int(corte[3]*h)-int(corte[1]*h),int(corte[2]*w)-int(corte[0]*w)),255,np.uint8)]))
    im=skia.Image.fromarray(r_);c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);p=tin(ESC,.55);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,14));c.drawRect(skia.Rect.MakeLTRB(-262,-292,290,360),p);c.drawRect(skia.Rect.MakeLTRB(-270,-300,270,345),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-262,-292,262,337),tin((250,247,238)));q=skia.Rect.MakeLTRB(-236,-266,236,226)
    c.save();c.clipRect(q);k=max(472/im.width(),492/im.height());c.translate(0,-20);c.scale(k,k);c.drawImage(im,-im.width()/2,-im.height()/2,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear));c.restore();c.drawRect(q,tin(ESC,1,6))
    if legenda:texto(c,legenda,0,298,52,ESC,'Bangers')
    c.restore()
def metal(c,q,a,b,rr=14):c.drawRoundRect(q,rr,rr,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,q.top()),P2(0,q.bottom())],[skia.Color(*a),skia.Color(*b)])));c.drawRoundRect(q,rr,rr,tin(ESC,1,9))
def puxador(c,x,y,e,txt):
    c.save();c.translate(x,y);c.scale(e,e);c.drawRoundRect(skia.Rect.MakeLTRB(-190,-120,190,-30),8,8,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-181,-111,181,-39),5,5,tin((250,244,224)));texto(c,txt,0,-56,54,ESC,'Bangers')
    p=skia.Path();p.moveTo(-90,30);p.cubicTo(-90,96,90,96,90,30);c.drawPath(p,tin(ESC,1,40));c.drawPath(p,tin((226,220,236),1,22));c.drawPath(seg((-60,64),(0,82),(50,68)),tin(BRA,.9,6));c.restore()
def dna(c,x,y,alt,larg_,t,cor1=AMAR,cor2=CIANO,k=1.):
    n=26
    for pas in(0,1):
        for i in range(n+1):
            u=i/n;a=u*math.pi*4.4+t*2.2;yy=y-alt/2+alt*u*k;x1,x2=x+math.sin(a)*larg_,x-math.sin(a)*larg_;z=math.cos(a)
            if u>k:continue
            if pas==0 and i%2==0:c.drawLine(x1,yy,x2,yy,tin(ESC,1,22));c.drawLine(x1,yy,x,yy,tin((255,120,90),1,11));c.drawLine(x,yy,x2,yy,tin((130,230,120),1,11))
    for w,cs in((40,(ESC,ESC)),(24,(cor1,cor2))):
        for l,cc in((1,cs[0]),(-1,cs[1])):
            p=skia.Path()
            for i in range(81):
                u=i/80
                if u>k:break
                a=u*math.pi*4.4+t*2.2;(p.moveTo if i==0 else p.lineTo)(x+l*math.sin(a)*larg_,y-alt/2+alt*u)
            c.drawPath(p,tin(cc,1,w))
def parafuso(c,x,y,comp,giro,dobra=0.,larg_=104):
    """parafuso com a ponta em x,y, vindo de cima; dobra: quanto entorta (px)"""
    def pt(u):return x+dobra*math.sin(u*2.4)*(u*.9+.1)*1.0,y-comp*u*(1-.10*abs(dobra)/260)
    p=skia.Path();p.moveTo(*pt(0));[p.lineTo(*pt(i/30)) for i in range(1,31)]
    corpo=skia.Path();E,D=[],[]
    for i in range(41):
        u=i/40;a,b=pt(u),pt(min(1.02,u+.02));an=math.atan2(b[1]-a[1],b[0]-a[0]);n=(-math.sin(an),math.cos(an));w=larg_/2*min(1,.06+u*5.5);E.append(P2(a[0]+n[0]*w,a[1]+n[1]*w));D.append(P2(a[0]-n[0]*w,a[1]-n[1]*w))
    corpo.addPoly(E+D[::-1],True);c.drawPath(corpo,tin(ESC,1,16));c.drawPath(corpo,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(x-larg_/2,0),P2(x+larg_/2,0)],[skia.Color(110,112,140),skia.Color(244,246,255),skia.Color(150,152,184),skia.Color(76,76,108)],[0,.35,.65,1])))
    k=8
    for i in range(k+1):
        u=((i+giro)%(k+1))/(k+1)*.86+.03;a,b=pt(u),pt(u+.02);an=math.atan2(b[1]-a[1],b[0]-a[0]);n=(-math.sin(an),math.cos(an));w=larg_*.60*min(1,.10+u*5.5);d=(math.cos(an)*13,math.sin(an)*13);q=(a[0]+n[0]*w+d[0],a[1]+n[1]*w+d[1]),(a[0]-n[0]*w-d[0],a[1]-n[1]*w-d[1]);c.drawLine(*q[0],*q[1],tin(ESC,1,24));c.drawLine(*q[0],*q[1],tin((226,228,246),1,13))
    a,b=pt(.99),pt(1.);an=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))+90;c.save();c.translate(*b);c.rotate(an);metal(c,skia.Rect.MakeLTRB(-82,-62,82,8),(236,238,252),(120,122,156),16)
    f=(giro*3.0)%1;c.drawLine(-60+120*f,-62,-60+120*f,-28,tin(ESC,1,11));metal(c,skia.Rect.MakeLTRB(-26,-420,26,-60),(92,92,120),(60,58,84),8);c.restore()
def faiscas(c,x,y,t,sem=1,n=22,cor=AMAR,R=420,ang0=-math.pi,ang1=0.):
    rg=np.random.default_rng(sem)
    for i in range(n):
        a=rg.uniform(ang0,ang1);v=rg.uniform(.35,1)*R;f=sai(min(1,t*2.2));d=v*f;l=v*.32*(1-r(t,.12,.5))
        if l<4:continue
        yy=y+math.sin(a)*d+260*t*t;c.drawLine(x+math.cos(a)*d,yy,x+math.cos(a)*(d+l),yy+math.sin(a)*l,tin(ESC,.8,13));c.drawLine(x+math.cos(a)*d,yy,x+math.cos(a)*(d+l),yy+math.sin(a)*l,tin(cor if i%3 else BRA,1,7))

def fumaca(c,x0,y0,x1,y1,t,a=1.,larg=1.,cor3=((236,232,244),(214,208,230),(200,194,220))):
    """fumaça desenhada: três fitas onduladas que sobem de (x0,y0) até (x1,y1), abrem e somem no alto"""
    N=26;L=math.hypot(x1-x0,y1-y0)
    for i,(fa,am,wd,op) in enumerate(((0,.10,30,.62),(2.1,.14,20,.5),(4.0,.07,14,.7))):
        P,Q=[],[]
        for j in range(N+1):
            f=j/N;s=min(1,t/.9*1.15);f*=s;w=wd*larg*(.18+1.2*f)*(1+.35*math.sin(f*9-t*2.6+fa))*(1-.75*f**4);o=math.sin(f*7.2-t*3.1+fa)*am*L*f**.8;x,y=mix(x0,x1,f**1.25)+o,mix(y0,y1,f);P.append((x-w/2,y+w*.12));Q.append((x+w/2,y-w*.12))
        p=skia.Path();p.moveTo(*P[0])
        for q in P[1:]+Q[::-1]:p.lineTo(*q)
        p.close();g=lambda al:skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(x0,y0),P2(x1,y1)],[skia.Color(*cor3[0],int(255*al)),skia.Color(*cor3[1],int(230*al)),skia.Color(*cor3[2],0)],[0,.6,1]))
        c.drawPath(p,g(op*a));b=g(.9*a);b.setStyle(skia.Paint.kStroke_Style);b.setStrokeWidth(3.2);b.setStrokeJoin(skia.Paint.kRound_Join);c.drawPath(p,b)
