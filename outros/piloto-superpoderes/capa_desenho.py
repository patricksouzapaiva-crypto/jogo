"""Capas em desenho de contorno grosso, dois painéis (antes | depois). capa_desenho.py A|B saida.png
A: tamarutaca fofinha | furiosa quebrando o vidro.  B: soco do mascote | soco dela, com faixa de texto."""
import sys,math,random,subprocess,base64,os
TI='#17121c';_n=[0]
VD=('#4fb52f','#93e04a','#2c7d2a');LA=('#ff8a1f','#ffc24d','#d9530f');VM=('#f2341f','#ff8060','#a81220');AZ=('#1f7fe0','#63c3ff','#1450a0');CR=('#ffe2ad','#fff5da','#eeb878');RX=('#c65fd0','#f0a0ee','#8a3aa0');LG=('#f4431f','#ff8a55','#b3161c');VC=('#19b38f','#7be8c4','#0c7563');BR=('#ffffff','#ffffff','#c9cfe6')
def cat(P,n=14,f=False):
    m=len(P);o=[]
    for i in range(m if f else m-1):
        a,b,c,d=[P[(i+k)%m] if f else P[min(max(i+k,0),m-1)] for k in(-1,0,1,2)]
        for j in range(n):
            t=j/n;o.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in range(len(a))))
    return o if f else o+[tuple(P[-1])]
def pl(Q):return 'M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b,*_ in Q)+'Z'
def sua(P):return pl(cat(P,f=True))
def poli(g):
    from shapely.geometry import MultiPolygon
    if isinstance(g,MultiPolygon):g=max(g.geoms,key=lambda q:q.area)
    return pl(list(g.exterior.coords)[:-1])
def tubo(P):
    """P: (x,y,largura). Tubo afinado com pontas redondas (união, sem dobra nos cotovelos)."""
    from shapely.geometry import Point,MultiPoint
    from shapely.ops import unary_union
    Q=[Point(a,b).buffer(w/2,24) for a,b,w in cat(P)];return poli(unary_union([unary_union([a,b]).convex_hull for a,b in zip(Q,Q[1:])]))
def _tubo0(P):
    Q=cat(P);L=[];R=[]
    for i,(a,b,w) in enumerate(Q):
        u,v=Q[max(i-1,0)],Q[min(i+1,len(Q)-1)];g=math.atan2(v[1]-u[1],v[0]-u[0]);s,c=math.sin(g),math.cos(g);L.append((a+s*w/2,b-c*w/2));R.append((a-s*w/2,b+c*w/2))
        if i==0:g0=g
    cap=lambda q,g:[(q[0]+q[2]/2*math.cos(g+k*math.pi/8),q[1]+q[2]/2*math.sin(g+k*math.pi/8)) for k in range(-3,4)]
    return pl(L+cap(Q[-1],g)+R[::-1]+cap(Q[0],g0+math.pi))
def ell(x,y,a,b=None,r=0):
    b=b or a;c,s=math.cos(math.radians(r)),math.sin(math.radians(r));return pl([(x+a*math.cos(t)*c-b*math.sin(t)*s,y+a*math.cos(t)*s+b*math.sin(t)*c) for t in[k*math.pi/36 for k in range(72)]])
def pt(d,c,k=1.,lw=11,extra='',luz=True):
    """Uma peça: cor, faixa de luz em cima à esquerda, sombra embaixo à direita, contorno."""
    _n[0]+=1;i=f'c{_n[0]}';s=f'<clipPath id="{i}"><path d="{d}"/></clipPath><path d="{d}" fill="{c[1] if luz else c[0]}"/><g clip-path="url(#{i})">'
    if luz:s+=f'<path d="{d}" transform="translate({15*k} {17*k})" fill="{c[0]}"/>'
    s+=f'<path d="M-3000 -3000H5000V5000H-3000Z{d}" transform="translate({-24*k} {-28*k})" fill-rule="evenodd" fill="{c[2]}"/>{extra}</g><path d="{d}" fill="none" stroke="{TI}" stroke-width="{lw}" stroke-linejoin="round"/>'
    return d,s
def obj(ps,w=34):return f'<g fill="{TI}" stroke="{TI}" stroke-width="{w}" stroke-linejoin="round">'+''.join(f'<path d="{d}"/>' for d,_ in ps if d)+'</g>'+''.join(s for _,s in ps)
def ln(P,w=9,cor=TI):return f'<path d="M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b in cat(P))+f'" fill="none" stroke="{cor}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def bri(x,y,a,b,r):return f'<path d="{ell(x,y,a,b,r)}" fill="#fff" opacity=".92"/>'
def clava(x,y,r,rot=0):
    """A clava (o "punho") da tamarutaca: bulbo liso, com sela clara e pintas."""
    c,s=math.cos(math.radians(rot)),math.sin(math.radians(rot));g=lambda a,b:(x+r*(a*c-b*s),y+r*(a*s+b*c));d=sua([g(*p) for p in[(-1,.05),(-.78,-.72),(-.05,-1.02),(.72,-.78),(1.03,-.02),(.75,.72),(0,1),(-.75,.74)]]);k=r/130
    e=''.join(f'<path d="{ell(*g(a,b),q*r)}" fill="#ffd9a8" opacity=".95"/>' for a,b,q in[(.42,.38,.13),(.10,.62,.09),(.62,.02,.08),(-.32,.52,.07),(.30,.02,.06)])
    return pt(d,VM,k*1.15,max(11,9*k),e+bri(*g(-.46,-.52),r*.25,r*.13,rot-42)+bri(*g(-.72,-.16),r*.07,r*.05,0))
def corpo(s,cx=600):
    """Abdome em anéis enrolando para o lado s, leque da cauda, perninhas."""
    X=lambda x:cx+s*(x-600);o=[];S=cat([(600,850,350),(590,990,325),(618,1110,285),(700,1205,245),(830,1235,215),(945,1180,190)],20);m=len(S)-1;N=7
    a,b,_=S[-1];an=-48
    for q,l,w,c in[(-82,205,105,AZ),(82,205,105,AZ),(-41,240,116,AZ),(41,240,116,AZ),(0,250,128,LG)]:
        g=math.radians(an+q*.92);u,v=math.cos(g),math.sin(g);p=lambda t,h:(X(a+u*l*t-v*w*h),b+v*l*t+u*w*h);o.append(pt(sua([p(-.05,.18),p(.45,.50),p(.88,.42),p(1.03,0),p(.88,-.42),p(.45,-.50),p(-.05,-.18)]),c,.8,10,ln([p(.15,0),p(.85,0)],7)))
    for i in range(N-1,-1,-1):
        t0,t1=i/N,(i+1.28)/N;A=[S[min(m,int(round(m*(t0+(t1-t0)*k/6))))] for k in range(7)];L=[];R=[]
        for k,(a,b,w) in enumerate(A):
            j=min(m,int(round(m*(t0+(t1-t0)*k/6))));u,v=S[max(j-2,0)],S[min(j+2,m)];g=math.atan2(v[1]-u[1],v[0]-u[0]);h=w/2*(.93+.11*math.sin(math.pi*k/6));L.append((X(a+math.sin(g)*h),b-math.cos(g)*h));R.append((X(a-math.sin(g)*h),b+math.cos(g)*h))
        a,b,_=A[-1];u=(X(a+math.cos(g)*30),b+math.sin(g)*30);d=pl(cat([L[0],L[2],L[4],L[6]])+cat([L[6],u,R[6]])[1:]+cat([R[6],R[4],R[2],R[0]])[1:])
        e=ln([L[6],u,R[6]],36,CR[0])+ln([L[6],u,R[6]],9,CR[2]);o.append(pt(d,LG,.8,11,e))
    return o
def pernas(cx=600):
    o=[]
    for s in(-1,1):
        for k,(a,b,c,d) in enumerate([(150,845,285,1010),(125,885,225,1065),(95,915,160,1100)]):o.append(pt(tubo([(cx+s*a,b,44),(cx+s*(c+25),b+42,36),(cx+s*c,d,16)]),LG,.45,9))
    return o
def cabeca(ex,cx=600,ol=(0,0)):
    """Carapaça, "orelhas" (escamas das antenas), antenas, olhos em hastes e a cara. ex: fofa | furia"""
    o=[]
    for s in(-1,1):
        X=lambda x:cx+s*x;fu=ex=='furia'
        o.append(pt(tubo([(X(150),470,34),(X(275),300,32),(X(330 if fu else 315),130,28),(X(440 if fu else 400),48 if fu else 60,24),(X(560 if fu else 505),80 if fu else 150,18)]),LA,.4,9))
        P=[(225,560),(300,440),(385,365),(448,382),(440,470),(370,570),(270,630)] if fu else [(225,560),(320,500),(420,500),(470,560),(430,625),(340,645),(255,635)]
        o.append(pt(sua([(X(a),b) for a,b in P]),AZ,.9,11,ln([(X(285),565),(X(400),425) if fu else (X(425),562)],8)))
    man=''.join(f'<path d="{sua([(cx+s*x+a,y+b) for a,b in[(-w,0),(-w*.3,-h),(w*.8,-h*.6),(w,h*.3),(w*.1,h),(-w*.8,h*.6)]])}" fill="{CR[0]}"/>' for s in(-1,1) for x,y,w,h in[(238,650,30,36),(222,765,26,30),(175,868,24,22),(195,545,22,24)])
    o.append(pt(sua([(cx+a,b) for a,b in[(0,395),(190,440),(285,620),(262,800),(150,925),(0,960),(-150,925),(-262,800),(-285,620),(-190,440)]]),LG,1.3,12,man))
    o.append(pt(sua([(cx+a,b) for a,b in[(0,480),(150,540),(192,690),(130,835),(0,880),(-130,835),(-192,690),(-150,540)]]),CR,.9,10,''.join(ln([(cx-95,y),(cx,y+16),(cx+95,y)],7,CR[2]) for y in(822,))))
    for s in(-1,1):
        X=lambda x:cx+s*x;o.append(pt(tubo([(X(75),520,120),(X(112),420,130)]),AZ,.7,11))
        x,y=X(133),318;R=150;d=ell(x,y,R,R*1.04);px,py=(x-s*30+ol[0],y+48+ol[1]) if ex=='furia' else(x-s*12+ol[0],y+28+ol[1])
        if ex=='furia':
            p=f'<path d="{ell(px,py,50,56)}" fill="{TI}"/>'+bri(px-17,py-20,17,17,0)+bri(px+16,py+20,8,8,0)
            L=[(x+s*210,y-250),(x+s*210,y-95),(x-s*210,y+52),(x-s*210,y-250)]
        else:
            p=f'<path d="{ell(px,py,92,100)}" fill="{TI}"/><path d="{ell(px,py+46,62,42)}" fill="#7a3fb0"/>'+bri(px-32,py-36,36,38,0)+bri(px+34,py+28,18,18,0)+bri(px-22,py+56,10,10,0)
            L=[(x+s*210,y-250),(x+s*210,y-40),(x-s*210,y-190),(x-s*210,y-250)]
        n=((L[1][0]-L[2][0]),(L[1][1]-L[2][1]));fa=''.join(f'<path d="M{L[1][0]} {L[1][1]-q}L{L[2][0]} {L[2][1]-q}" stroke="{RX[2]}" stroke-width="7"/>' for q in(38,62,86))
        o.append(pt(d,BR,1,13,p+f'<path d="{pl(L)}" fill="{RX[0]}"/>'+fa+f'<path d="M{L[1][0]} {L[1][1]}L{L[2][0]} {L[2][1]}" stroke="{TI}" stroke-width="17"/>'+(f'<path d="{ell(x-55,y-108,30,13,-35)}" fill="#fff" opacity=".75"/>' if ex=='furia' else '')))
    if ex=='furia':
        d=sua([(cx-135,640),(cx-60,662),(cx,654),(cx+60,662),(cx+135,640),(cx+150,712),(cx+100,785),(cx,800),(cx-100,785),(cx-150,712)]);o.append((None,pt(d,BR,.7,13,ln([(cx-170,718),(cx,734),(cx+170,718)],10)+''.join(ln([(cx+q,620),(cx+q*1.02,830)],9) for q in(-100,-50,0,50,100)))[1]))
        o.append((None,ln([(cx-172,618),(cx-150,632),(cx-140,655)],11)+ln([(cx+172,618),(cx+150,632),(cx+140,655)],11)))
    else:
        d=pl(cat([(cx-78,690),(cx,712),(cx+78,690)])+cat([(cx+78,690),(cx+52,765),(cx,788),(cx-52,765),(cx-78,690)])[1:]);o.append((None,pt(d,('#8a1230','#8a1230','#5c0a22'),.5,12,f'<path d="{ell(cx,790,48,34)}" fill="#ff7d92"/>',False)[1]))
        o.append((None,''.join(f'<path d="{ell(cx+s*132,668,36,22)}" fill="#ff8f8f" opacity=".85"/>' for s in(-1,1))))
    return o
def estrela(x,y,r1,r2,n,cor,se,lw=14):
    R=random.Random(se);P=[]
    for i in range(2*n):g=math.pi*i/n+R.uniform(-.06,.06);r=(r1*R.uniform(.82,1.15) if i%2 else r2*R.uniform(.9,1.08));P.append((x+r*math.cos(g),y+r*math.sin(g)))
    return f'<path d="{pl(P)}" fill="{cor}" stroke="{TI}" stroke-width="{lw}" stroke-linejoin="round"/>'
def cacos(x,y,se,n,r0,r1,ab=(0,360),t=(34,92)):
    """Lascas de vidro: triângulos e quadriláteros tortos, com um brilho."""
    R=random.Random(se);s=''
    for i in range(n):
        g=math.radians(ab[0]+(ab[1]-ab[0])*(i+R.uniform(.25,.75))/n);r=R.uniform(r0,r1);q=R.uniform(*t);a,b=x+r*math.cos(g),y+r*math.sin(g);h=g+R.uniform(-.6,.6);P=[(a+q*k*math.cos(h+o),b+q*k*math.sin(h+o)) for k,o in[(1.35,0),(R.uniform(.6,.95),2.1+R.uniform(-.3,.3)),(R.uniform(.7,1.),-2.2+R.uniform(-.4,.2))]]
        w=((P[1][0]+P[0][0])/2,(P[1][1]+P[0][1])/2);s+=f'<path d="{pl(P)}" fill="#a6ebff"/><path d="{pl([P[0],w,P[2]])}" fill="#e9fbff"/><path d="{pl(P)}" fill="none" stroke="{TI}" stroke-width="11" stroke-linejoin="round"/>'
    return s
def gotas(x,y,se,n,r0,r1,cor=('#29b6ff','#a9e8ff')):
    R=random.Random(se);s=''
    for i in range(n):
        g=R.uniform(0,2*math.pi);r=R.uniform(r0,r1);q=R.uniform(10,26);a,b=x+r*math.cos(g),y+r*math.sin(g);s+=f'<path d="{ell(a,b,q*1.3,q,math.degrees(g))}" fill="{cor[0]}" stroke="{TI}" stroke-width="8"/><path d="{ell(a-q*.35,b-q*.3,q*.35,q*.25)}" fill="{cor[1]}"/>'
    return s
def raios(x,y,cor,n=18):return ''.join(f'<path d="M{x} {y}L{x+2600*math.cos(2*math.pi*(i-.25)/n):.0f} {y+2600*math.sin(2*math.pi*(i-.25)/n):.0f}L{x+2600*math.cos(2*math.pi*(i+.25)/n):.0f} {y+2600*math.sin(2*math.pi*(i+.25)/n):.0f}Z" fill="{cor}"/>' for i in range(n))
def sombra(x,y,a,b,cor):return f'<path d="{ell(x,y,a,b)}" fill="{cor}"/>'
def vidro(cx,cy,rx,ry,se=5,n=17):
    """Vidro do aquário com um rombo de pontas no meio."""
    R=random.Random(se);A=[];B=[]
    for k in range(n):
        g=2*math.pi*(k+R.uniform(-.2,.2))/n;f=R.uniform(.98,1.1);A.append((cx+rx*f*math.cos(g),cy+ry*f*math.sin(g)));g2=2*math.pi*(k+.5)/n;f=R.uniform(.70,.84);B.append((cx+rx*f*math.cos(g2),cy+ry*f*math.sin(g2)))
    J=[q for a,b in zip(A,B) for q in(a,b)];d=f'M-600 -600H1900V2000H-600Z{pl(J)}';_n[0]+=1;c=f'c{_n[0]}';t=''
    for k,(a,b) in enumerate(zip(A,B)):
        v=A[(k+1)%n];f=lambda q,e:(cx+(q[0]-cx)*e,cy+(q[1]-cy)*e);t+=f'<path d="{pl([a,b,v,f(v,6),f(a,6)])}" fill="{["#8fe3fb","#b9f0ff","#6fd4f4"][k%3]}"/><path d="{pl([b,((a[0]+b[0])/2,(a[1]+b[1])/2),f(b,3)])}" fill="#fff" opacity=".55"/>'
    for k,a in enumerate(A):q=R.uniform(-.08,.08);m=(cx+(a[0]-cx)*1.35+q*300,cy+(a[1]-cy)*1.35-q*300);t+=f'<path d="M{a[0]} {a[1]}L{m[0]} {m[1]}L{cx+(a[0]-cx)*5} {cy+(a[1]-cy)*5}" fill="none" stroke="{TI}" stroke-width="8"/>'
    return f'<clipPath id="{c}"><path d="{d}" clip-rule="evenodd"/></clipPath><g clip-path="url(#{c})">{t}</g><path d="{d}" fill-rule="evenodd" fill="none" stroke="{TI}" stroke-width="15" stroke-linejoin="round"/>'
def furiosa():
    X,Y,R=1000,905,225;c=555
    s=raios(600,700,'#ffee5c')+vidro(610,690,735,800)
    s+=obj(corpo(-1,c)+pernas(c)+[pt(tubo([(c-215,790,96),(c-385,870,112),(c-425,740,92),(c-405,640,74)]),LG,.9,11),clava(c-395,560,132,-20)]+cabeca('furia',c,(10,14)))
    s+=cacos(X,Y,7,6,300,400,(-80,60))
    s+=obj([pt(tubo([(c+190,790,104),(c+300,850,150),(X-40,890,215)]),LG,1.1,12),clava(X,Y,R,8)])
    s+=''.join(ln([(X+a*math.cos(math.radians(g)),Y+a*math.sin(math.radians(g))),(X+b*math.cos(math.radians(g)),Y+b*math.sin(math.radians(g)))],w,k) for g,a,b in[(-62,262,350),(-38,262,380),(-88,262,335),(62,262,350),(88,262,340),(112,265,335)] for w,k in[(34,TI),(16,'#fff')])
    s+=cacos(X,Y,22,3,400,470,(80,140),(70,105))+cacos(610,700,33,5,600,690,(285,340),(48,80))+cacos(610,700,8,2,600,680,(196,214),(60,85));return s
def fofa():
    s=''.join(f'<path d="{ell(a,b,r)}" fill="#7fe6ff" stroke="{TI}" stroke-width="9"/><path d="{ell(a-r*.35,b-r*.35,r*.28,r*.18,-40)}" fill="#fff"/>' for a,b,r in[(130,250,38),(205,150,22),(1090,330,46),(1165,215,26),(1120,130,16),(110,960,26)])+sombra(640,1345,470,46,'#0a8fc4')
    b=[pt(tubo([(600-s_*215,800,78),(600-s_*225,915,80),(600-s_*120,905,64)]),LG,.8,11) for s_ in(1,-1)]
    s+=''.join(f'<path d="{pl(P)}" fill="#fff" opacity=".22"/>' for P in[[(-20,700),(-20,480),(480,-20),(700,-20)],[(-20,790),(-20,750),(750,-20),(790,-20)]])
    return s+obj(corpo(1)+pernas()+cabeca('fofa')+b+[clava(520,890,82,-20),clava(682,890,82,20)])
def boneco_soco():
    """O boneco do canal esmurra o vidro, o vidro nem sente e a mão incha."""
    from shapely.geometry import Point,Polygon
    from shapely import affinity
    from shapely.ops import unary_union
    s='';hx,hy,R=430,610,262;TB=('#2a3142','#4a5570','#1b2030')
    # vidro inteiro, em pé
    s+=f'<path d="M985 -30L1110 -30L1110 1500L985 1500Z" fill="#c9f4ff" opacity=".85"/><path d="M1005 -30L1040 -30L1040 1500L1005 1500Z" fill="#fff"/><path d="M985 -30V1500M1110 -30V1500" stroke="{TI}" stroke-width="15"/><rect x="1110" y="-30" width="300" height="1540" fill="#0aa3d6"/>'
    s+=sombra(420,1365,330,36,'#0a8fc4')
    lamp=unary_union([Point(0,-20).buffer(92,32),Polygon([(-62,20),(62,20),(46,190),(-46,190)])]);cav=affinity.translate(affinity.rotate(lamp,42,origin=(0,0)),hx+192,hy-198)
    ab=affinity.translate(affinity.rotate(Polygon([(-70,-300),(70,-300),(70,0),(-70,0)]),42,origin=(0,0)),hx+192,hy-198)
    cab=poli(Point(hx,hy).buffer(R,48).difference(unary_union([cav,ab])))
    T=lambda P:(tubo(P),pt(tubo(P),TB,.4,8)[1])
    corpo_=[T([(400,840,46),(392,1000,46),(400,1130,46)]),T([(400,1120,46),(330,1240,42),(300,1345,42),(235,1352,40)]),T([(400,1120,46),(480,1235,42),(500,1345,42),(570,1352,40)]),T([(398,935,46),(270,1010,42),(210,1120,40)])]
    corpo_+=[pt(ell(205,1140,50),CR,.6,11),T([(398,930,46),(560,985,44),(720,905,44),(840,880,44)])]
    s+=obj(corpo_,30)
    s+=obj([pt(cab,('#fff3d6','#fffaf0','#efd6a4'),1.1,14)],36)
    # lâmpada solta na cavidade
    g=f'<g transform="translate({hx+222} {hy-230}) rotate(42)">';b=[pt(ell(0,-20,62),('#dfe8ee','#ffffff','#b9c7d2'),.6,10,ln([(-20,30),(-24,-14),(0,6),(24,-14),(20,30)],8,'#f2a01f')),pt(pl([(-32,38),(32,38),(27,98),(-27,98)]),('#8b97a8','#c3ccd8','#5e6a7c'),.4,9,ln([(-34,58),(34,58)],7)+ln([(-34,78),(34,78)],7))];s+=g+''.join(q for _,q in b)+'</g>'
    # cara de dor
    s+=ln([(hx-184,hy-84),(hx-104,hy-40),(hx-184,hy+2)],22)+ln([(hx+42,hy-72),(hx-28,hy-34),(hx+52,hy+2)],22)
    bo=sua([(hx-95,hy+118),(hx-20,hy+104),(hx+62,hy+118),(hx+72,hy+168),(hx+35,hy+214),(hx-18,hy+222),(hx-75,hy+212),(hx-108,hy+166)]);s+=pt(bo,BR,.5,12,ln([(hx-120,hy+165),(hx+90,hy+165)],9)+''.join(ln([(hx+q,hy+90),(hx+q,hy+230)],8) for q in(-60,-18,24)))[1]
    m=[(hx-18,hy+58),(hx+60,hy+34),(hx+140,hy+70),(hx+215,hy+30),(hx+196,hy+112),(hx+110,hy+142),(hx+20,hy+112),(hx-18,hy+98),(hx-56,hy+112),(hx-146,hy+142),(hx-232,hy+112),(hx-251,hy+30),(hx-176,hy+70),(hx-96,hy+34)]
    s+=pt(sua(m),('#7a3a1c','#a9592f','#52230f'),.6,12)[1]
    for a,b in[(hx-215,hy-150),(hx-262,hy-40)]:s+=f'<path d="M{a} {b-34}C{a+26} {b+6} {a+22} {b+34} {a} {b+34}C{a-22} {b+34} {a-26} {b+6} {a} {b-34}Z" fill="#8fe6ff" stroke="{TI}" stroke-width="9"/>'
    # mão inchada e estrelinhas
    s+=obj([pt(sua([(805,880),(838,792),(915,768),(975,800),(986,880),(972,965),(905,992),(832,962)]),('#ff4d4d','#ff9a8f','#c01f2e'),1,12,ln([(905,842),(968,846)],8)+ln([(900,885),(975,888)],8)+ln([(905,928),(968,928)],8)+bri(862,832,22,13,-40))],32)
    for a,b,q,g in[(780,690,60,10),(900,640,74,-8),(760,1070,50,20),(905,1090,60,0)]:s+=f'<path d="{pl([(a+(q if i%2==0 else q*.45)*math.cos(math.radians(g-90+36*i)),b+(q if i%2==0 else q*.45)*math.sin(math.radians(g-90+36*i))) for i in range(10)])}" fill="#ffd400" stroke="{TI}" stroke-width="12" stroke-linejoin="round"/>'
    return s
def faixa(a,b,h=236):
    z=lambda x,t:f'<text x="{x}" y="{h*.75:.0f}" text-anchor="middle" font-family="Tx" font-size="146" font-weight="900" fill="{TI}">{t}</text>'
    return f'<style>@font-face{{font-family:Tx;src:url(file:///home/user/jogo/video/painel/fontes/Montserrat-900-latin.ttf)}}</style><rect width="2560" height="{h}" fill="#fff"/><rect y="{h}" width="2560" height="18" fill="{TI}"/>'+z(635,a)+z(1925,b)+f'<rect x="1270" width="20" height="{h}" fill="{TI}"/>'
def desce(g,e=.845):return f'<g transform="translate({1270*(1-e)/2:.0f} {1440*(1-e)+6:.0f}) scale({e})">{g}</g>'
def pagina(e,d,ce,cd,topo=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="2560" height="1440"><clipPath id="E"><rect width="1270" height="1440"/></clipPath><clipPath id="D"><rect x="0" width="1270" height="1440"/></clipPath><rect width="2560" height="1440" fill="{TI}"/><g clip-path="url(#E)"><rect width="1270" height="1440" fill="{ce}"/>{e}</g><g transform="translate(1290 0)" clip-path="url(#D)"><rect width="1270" height="1440" fill="{cd}"/>{d}</g>{topo}</svg>'
def grava(svg,sai):
    h=f'/dev/shm/q/{os.getpid()}.html';open(h,'w').write('<meta charset=utf8><style>body{margin:0}</style>'+svg);js="const{chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:2560,height:1440}});await p.goto('file://'+process.argv[1]);await p.waitForTimeout(200);await p.screenshot({path:process.argv[2]});await b.close()})()"
    subprocess.run(['node','-e',js,h,sai],check=True,env={**os.environ,'TMPDIR':'/dev/shm/q'});subprocess.run(['convert',sai,'-resize','1280x720','-quality','93',sai.replace('.png','_p.jpg')],check=True)
if __name__=='__main__':
    if sys.argv[1]=='A':g=pagina(fofa(),furiosa(),'#12c8f5','#ffd400')
    else:g=pagina(f'<g transform="translate(-70 60) scale(1.1)">{boneco_soco()}</g>',desce(furiosa()),'#12c8f5','#ffd400',faixa('SEU SOCO','O SOCO DELA'))
    grava(g,sys.argv[2])
