"""Decupagem do caso nº 3, o Inky, polvo que fugiu do aquário. planos(pal) -> (planos, graficos, eventos, fim)."""
import hashlib
from roteiro_corte import Ancora,nrm,OURO,VER,AZ,LAR,CR,TINTA
def planos(pal):
    a=Ancora(pal);P=[];G=[];S=[]
    def pl(t,*cam,z=(1.,1.05),f=(.5,.5),treme=(),soco=True):P.append(dict(t=t,cam=list(cam),z=z,f=f,treme=list(treme),soco=soco));return P[-1]
    def g(cena,t0,dur,alfa=1,**m):i=cena+'_'+hashlib.md5(repr((round(dur,2),sorted(m.items()),alfa)).encode()).hexdigest()[:8];G.append(dict(id=i,cena=cena,dur=dur,m=m,alfa=alfa));return ('g',i,t0)
    def ev(n,t,db=0,**k):S.append(dict(n=n,t=round(t,3),db=db,**k))
    cr=lambda t,s:g('credito',t,3.2,s=s)
    cl=lambda n,t0,v=1.:('clip',n,t0,v)
    at=lambda n,*k,**o:('ator',n,list(k),o)
    pop=lambda t,s,dur=2.,**m:g('pop',t,dur,s=s,**m)
    CH='O Aventureiro, com Charlie Chaplin, 1917 (domínio público)'
    # ---- não tem nem osso, e fugiu da cadeia ----
    te=a('tem asas')-.10;op=a('o proximo')-.10;os_=a('osso')-.12;em=a('e mesmo')-.10;fu=a('fugiu')-.08
    pl(0,g('campo',0,op+.1,0,tarde=1,v=260,sx=960,sy=560),at('voo',(0,1),(1.6,39),mov=[(0,-560,-60,.62),(op,-300,-130,.70)]),at('fvoa',(0,1),(9,217),ciclo=12,mov=[(0,820,-110,.62),(op,330,-50,.72)]),pop(te+.1,'TÊM ASAS',1.2,tam=140,y=930,cor=OURO),z=(1.,1.06));ev('asas',.05,2,dur=1.5);ev('pop',te+.12,-4)
    pl(op,cl('283395',1.2),pop(os_,'ZERO OSSOS',2.,tam=190,y=900,cor=OURO),z=(1.12,1.34),f=(.42,.36));ev('gosma',op+.2,-2);ev('pop',os_,-2)
    pl(em,g('tq',em,fu-em+.1,0),at('pvidro',(0,2),(1.4,34)),z=(1.0,1.25),f=(.5,.52),treme=[em+.20]);ev('espreme',em+.16,0);ev('bolhas',em,-9,dur=.8)
    na=a('napier')-.12;pl(fu,cl('adv',243.6),cr(fu,CH),z=(1.02,1.30),f=(.45,.62));ev('grade',fu+.45,-3)
    # ---- Napier ----
    aq=a('no aquario')-.10;wi=a('wink')-.10;pl(na,g('mapa2',na,aq-na+.1,0,de=[-47,-15],para=[176.4,-39.6],va=.02,vb=.95,e0=430,e1=3300,dx=-120,rota=[[-46.6,-23.5],[176.9,-39.5]],pinos=[dict(em=[176.9,-39.5],t=.95,pino=1,s='NAPIER, NOVA ZELÂNDIA',dx=-120,dy=-250,tam=72,cor=AZ)]),z=(1.,1.03),soco=False);ev('papel',na,-3);ev('pop',na+1.0,-3)
    pl(aq,g('predio',aq,wi-aq+.1,0),z=(1.0,1.16),f=(.5,.50));ev('agua',aq,-14,dur=1.2)
    um=a('um povo');re_=a('resgatado')-.10
    pl(wi,g('tq',wi,re_-wi+.1,0),at('ptanque',(0,30),(re_-wi,30+24*(re_-wi))),pop(wi+.05,'INKY',1.4,tam=250,y=920,cor=OURO),z=(1.10,1.22),f=(.48,.45));ev('pop',wi+.07,-1);ev('bolhas',wi,-8,dur=1.)
    el=a('ele chegou')-.10;D=el-re_;K=[(i/20*D,20,lambda u:0) for i in range(21)]
    sub=lambda t:640*(1-(1-(1-min(1,t/1.5))**3))+10*__import__('math').sin(t*2.4)
    pl(re_,g('resgate',re_,D+.1,0,d=1.5),at('ptanque',(0,1),(D,1+24*D),mov=[(i*D/30,14,54+sub(i*D/30),.60) for i in range(31)]),g('resgatef',re_,D+.1,d=1.5),z=(1.,1.10),f=(.5,.55),soco=False);ev('corrente',re_,-6,dur=D);ev('bolhas',re_,-4,dur=D)
    cu=a('cuidado')-.10;ed=a('e em dois')-.10
    pl(el,g('enferm',el,ed-el+.1,0),at('pmach',(0,1),(ed-el,1+24*(ed-el)),e=.70,x=20,y=152),g('enfermf',el,ed-el+.1,c=cu-el),z=(1.0,1.10),f=(.5,.5));ev('bolhas',el,-10,dur=1.6);ev('pop',cu+.03,-3)
    si=a('simpatico')-.10;pl(ed,g('palco',ed,si-ed+.1,0),at('ptanque',(0,40),(si-ed,40+24*(si-ed)),e=.72,x=30,y=6),g('palcof',ed,si-ed+.1),z=(1.,1.10),f=(.5,.55));ev('plateia',ed+.15,1,dur=si-ed);ev('camera',ed+.7,-6);ev('camera',ed+1.35,-7)
    # ---- simpático, curioso, adorado ----
    cs=a('curioso')-.10;ad=a('adorado')-.10;vi=a('visitantes')-.05;di=a('dividia')-.10
    pl(si,g('tq',si,cs-si+.1,0),at('ptanque',(0,46),(cs-si,46+24*(cs-si))),z=(1.18,1.26),f=(.46,.42));ev('bolhas',si,-8,dur=.7)
    pl(cs,g('tq',cs,ad-cs+.1,0),at('pvidro',(0,1),(ad-cs,1+24*(ad-cs))),z=(1.05,1.30),f=(.5,.50));ev('espreme',cs+.30,1);ev('espreme',cs+.42,-3)
    pl(ad,g('visit',ad,di-ad+.1,0),z=(1.,1.10),f=(.5,.55));ev('plateia',ad,-4,dur=1.5);[ev('pop2',ad+.12*i+.05,-8) for i in range(5)]
    bl=a('blotty')-.10;at_=a('ate que')-.12
    pl(di,g('tq',di,bl-di+.1,0),at('ptanque',(0,1),(bl-di,1+24*(bl-di)),e=.72,x=-430,y=120),at('blota',(0,1),(bl-di,1+24*(bl-di)),e=.72,x=430,y=120),z=(1.,1.06),f=(.5,.6));ev('bolhas',di,-7,dur=1.6)
    pl(bl,g('tq',bl,at_-bl+.1,0),at('blota',(0,8),(at_-bl,8+24*(at_-bl))),pop(bl+.05,'BLOTCHY',1.6,tam=210,y=930,cor='#c9b1ff'),z=(1.12,1.24),f=(.46,.40));ev('pop',bl+.07,-2)
    # ---- a noite da fuga ----
    d6=a('2016')-.05;ta=a('a tampa')-.10;so=a('so uma')-.12;fr=a('frescinha')-.05;dm=a('de manha')-.10
    pl(at_,g('predio',at_,ta-at_+.1,0,noite=1),pop(d6,'2016',1.6,placa=VER,tam=190,y=930),z=(1.,1.14),f=(.5,.55),soco=False);ev('grilos',at_,1,dur=ta-at_);ev('carimbo',d6+.06,-1)
    e0=ta+.2;F=lambda t:1+24*max(0,min(3.4,t-ta-.35))
    pl(ta,g('tampa',ta,so-ta+.1,0),at('pespia',(0,1),(so-ta,F(so))),g('tampaf',ta,so-ta+.1,a=.12),z=(1.,1.08),f=(.5,.52));ev('trinco',ta+.10,0);ev('geladeira',ta+.2,-7);ev('bolhas',ta+.4,-8,dur=1.1)
    pl(so,g('tampa',so,dm-so+.1,0),at('pespia',(0,F(so)),(dm-so,F(dm)+6)),g('tampaf',so,dm-so+.1,a=-9),pop(fr,'FRESTINHA',1.3,tam=120,y=950,cor=OURO),z=(1.55,1.85),f=(.5,.48));ev('espreme',so+.2,-4);ev('pop',fr,-6)
    # ---- a contagem ----
    ct=a('contaram')-.08;u1=a('um')-.10;nv=a('ninguem')-.10
    pl(dm,g('predio',dm,ct-dm+.1,0,manha=1),z=(1.04,1.12),f=(.5,.5));ev('passos',dm+.2,-2,dur=1.1)
    pl(ct,g('conta',ct,nv-ct+.1,0),at('blota',(0,8),(nv-ct,8+24*(nv-ct)),e=.56,x=430,y=130),g('contaf',ct,nv-ct+.1,um=u1-ct),pop(u1+.05,'UM.',1.2,tam=260,x=300,y=190,cor=VER),z=(1.,1.07),f=(.5,.5));[ev('pop2',ct+.25+.36*i,-7) for i in range(3)];ev('timpano',u1+.02,-1)
    ma=a('mas o')-.10;pl(nv,cl('adv',64.7),cr(nv,CH),z=(1.05,1.22),f=(.42,.62));ev('patinhas',nv+.2,-3,dur=1.2)
    # ---- a pista ----
    pi=a('pista');el=a('ele saia')-.10;cz=a('cruzava')-.10;te=a('e terminava')-.12;oc=a('o cano')-.10
    pl(ma,g('rastro',ma,el-ma+.1,0,d=el-ma),z=(1.,1.12),f=(.5,.5),soco=False);ev('grave',ma,-6);ev('passos',ma+.4,-9,dur=2.2)
    pl(el,g('borda',el,cz-el+.1,0),at('pescala',(0,12),(cz-el,66)),g('bordaf',el,cz-el+.1),z=(1.,1.06),f=(.5,.45));ev('gosma',el+.1,2);ev('espreme',el+.7,0);ev('agua',el+.5,-12,dur=.8)
    pl(cz,g('piso',cz,te-cz+.1,0),at('panda',(0,1),(6,145),ciclo=29),z=(1.02,1.12),f=(.5,.55),soco=False);ev('gosma',cz,1);ev('espreme',cz+.45,-3)
    pl(te,g('ralo',te,oc-te+.1,0),at('pralo',(0,14),(oc-te,14+24*(oc-te)*1.35)),z=(1.05,1.22),f=(.5,.56));ev('gosma',te+.25,2);ev('espreme',te+.85,2);ev('esgoto',te+.5,-6,dur=1.3)
    # ---- o cano ----
    q15=a('15')-.12;ci=a('e 50')-.12;dv=a('e dava')-.08;cc=a('como ele')-.10
    pl(oc,g('corte',oc,ci-oc+.1,0),at('pcorte',(0,8),(ci-oc,112)),g('cortef',oc,ci-oc+.1,r=q15-oc),z=(1.42,1.55),f=(.50,.60),soco=False);ev('esgoto',oc,-5,dur=ci-oc);ev('gosma',oc+.5,0);ev('pop',q15+.03,-3)
    pl(ci,g('longo',ci,dv-ci+.1,0),at('pcano',(0,1),(6,145),ciclo=36,mov=[(0,470,260,.115),(dv-ci,-330,260,.115)]),g('longof',ci,dv-ci+.1,r=.15),z=(1.,1.05),f=(.5,.8));ev('esgoto',ci,-7,dur=dv-ci);ev('pop',ci+.32,-3)
    pl(dv,g('marf',dv,cc-dv+.1,0),at('pnada',(0,1),(6,145),ciclo=36,mov=[(0,640,10,.62),(.35,470,0,.80),(cc-dv,-560,-60,1.05)]),z=(1.,1.05),soco=False);ev('mergulho',dv+.12,-3);ev('bolhas',dv+.3,-3,dur=1.6)
    # ---- como coube ----
    co=a('o corpo')-.10;mu=a('musculo')-.14;ap=a('a unica')-.10;bi=a('bico')-.12;en=a('e ele tem')-.10
    pl(cc,g('tubo',cc,co-cc+.1,0),at('pcano',(0,1),(6,145),ciclo=36,e=1.12),g('tubof',cc,co-cc+.1),pop(cc+.25,'COMO?!',1.5,tam=190,y=170,cor=OURO),z=(1.,1.10),f=(.5,.5));ev('gosma',cc+.1,2);ev('boing',cc+.27,-9)
    pl(co,cl('152482',9.8),pop(mu,'SÓ MÚSCULO',1.6,tam=190,y=910,cor=OURO),z=(1.0,1.08),f=(.5,.5));ev('pop',mu,-2)
    pl(ap,g('bico',ap,en-ap+.1,0,r=bi-ap),z=(1.0,1.08),f=(.48,.50));ev('casca',ap+.35,-7);ev('pop',bi+.12,-2)
    # ---- neurônios ----
    n5=a('500')-.14;ms=a('mais ou')-.10;cl_=a('coelho')-.10;sq=a('so que')-.10;ab=a('braços')-.10;cb=a('cada')-.10
    pl(en,g('escuro',en,ms-en+.1,0),at('pluz',(0,4),(ms-en,4+24*(ms-en)),e=.92,x=-260,y=20),g('neuro',n5,2.6,x=1500,y=360,n=.8),z=(1.,1.06),f=(.35,.5));ev('contagem',n5,-3,dur=.9);ev('pop',n5+.02,-4)
    pl(ms,cl('142888',11.2),pop(cl_,'≈ COELHO',1.6,placa=AZ,tam=120,x=560,y=900),z=(1.02,1.14),f=(.6,.35));ev('pop',cl_,-3)
    pl(sq,g('escuro',sq,cb-sq+.1,0),at('pluz',(0,40),(cb-sq,40+24*(cb-sq)),e=1.0,x=0,y=20),pop(ab,'NOS BRAÇOS!',1.4,tam=170,y=950,cor=OURO),z=(1.15,1.0),f=(.5,.45));ev('timpano',ab,-5);ev('pop',ab,-4)
    xp=a('explora')-.08;st=a('sente')-.08;dc=a('decide')-.08;pr=a('propria')-.08;ec=a('e como')-.12
    pl(cb,g('tq',cb,ec-cb+.1,0),at('pbraco',(0,1),(ec-cb,1+24*(ec-cb))),pop(xp,'EXPLORA',max(.3,st-xp),placa=AZ,tam=120,x=1470,y=220),pop(st,'SENTE',max(.3,dc-st),placa=VER,tam=120,x=1470,y=220),pop(dc,'DECIDE!',ec-dc,placa=LAR,tam=120,x=1470,y=220),z=(1.04,1.16),f=(.55,.55));[ev('pop',q,-4) for q in(xp,st,dc)];ev('gosma',cb+.2,-2);ev('gosma',dc,-4)
    # ---- oito cúmplices ----
    cp=a('com oito')-.10;of=a('os funcionarios')-.10
    pl(ec,cl('adv',276.7),cr(ec,CH),z=(1.03,1.18),f=(.6,.55));ev('mergulho',ec+.3,-10)
    pl(cp,g('policia',cp,of-cp+.1,0),at('pespia',(0,48),(of-cp,48+24*min(1.4,of-cp)),e=.96,x=0,y=110),g('policiaf',cp,of-cp+.1,f=.12,c=.55),pop(cp+.35,'8 CÚMPLICES',1.6,tam=130,y=100,cor=VER),z=(1.,1.04));ev('camera',cp+.12,0);[ev('pop2',cp+.57+.055*i,-9) for i in range(8)]
    nd=a('nada')-.10;og=a('o gerente')-.10
    pl(of,cl('adv',234.2),cr(of,CH),z=(1.05,1.25),f=(.45,.6));ev('patinhas',of+.3,-4,dur=1.2)
    pl(nd,g('vazio',nd,og-nd+.1,0,n=.6),pop(nd+.08,'NADA.',.9,tam=230,y=880,cor=CR),z=(1.,1.15));ev('esgoto',nd,-8,dur=.9);ev('timpano',nd+.05,-4)
    dx=a('deixou')-.05;eb=a('e o')-.10
    pl(og,g('gerente',og,eb-og+.1,0,v=dx-og),z=(1.,1.10),f=(.55,.5));ev('folha',dx+.1,0);ev('buzina',dx+.40,-7)
    # ---- o Blotchy viu tudo ----
    fi=a('ficou')-.10;vt=a('viu tudo')-.10;nc=a('nao contou')-.05;al=a('alias')-.10
    pl(eb,g('tq',eb,fi-eb+.1,0,noite=1),at('blota',(0,1),(fi-eb,1),e=.42,x=60,y=210),z=(1.25,1.0),f=(.5,.7));ev('grave',eb,-8)
    pl(fi,g('tq',fi,vt-fi+.1,0,noite=1),at('blota',(0,1),(vt-fi,8)),z=(1.05,1.12),f=(.47,.45));ev('bolhas',fi,-9,dur=.8)
    z0=nc+.02-2.75;pl(vt,g('tq',vt,al-vt+.1,0,noite=1),at('blota',(0,8),(nc-vt,67),(al-vt,67+24*(al-nc))),z=(1.25,1.55),f=(.46,.44));ev('ziper',nc+.05,-2,dur=.85);ev('bolhas',vt,-10,dur=1.6)
    # ---- foragido ----
    np_=a('nao pode')-.05;fg=a('foragido')-.08;vc=a('voce')-.10
    pl(al,g('cartaz',al,vc-al+.1,0,x=np_-al+.35),at('ptanque',(0,90),(9,90),mov=[(0,262,-800,.40),(.05,262,-640,.40),(.22,262,-64,.40),(9,262,-64,.40)]),g('cola',al,vc-al+.1,x=np_-al+.35),pop(fg,'FORAGIDO',1.6,placa=VER,tam=120,x=1230,y=690,r=-.14),z=(1.,1.08),f=(.55,.5));ev('papel',al,0);ev('carimbo',al+.22,-2);ev('rasgo',np_+.35,-6);ev('carimbo',fg+.04,1)
    ap=a('aproveita')-.10;pl(vc,g('fundo_sol',vc,ap-vc+.1,0,cor='#d9483a',cor2='rgba(255,220,180,.22)',cx=620,cy=560),g('voce',vc,ap-vc+.1,b=.18),z=(1.,1.06));ev('boing',vc+.20,-9);ev('clique',vc+.70,2);ev('pop',vc+.75,-3)
    pe=a('perigoso')-.12;FIM=round(pal[-1][2]+1.7,2)
    pl(ap,cl('eel',58.6),z=(1.15,1.02),f=(.5,.5));ev('grave',ap,-2);ev('fundo',ap,-4,dur=pe-ap)
    pl(pe,cl('eel',32.7),pop(pe,'PERIGOSO',1.9,tam=230,y=880,cor=VER),z=(1.05,1.30),f=(.5,.45),treme=[pe+.05]);ev('trovao',pe,-3);ev('timpano',pe+.03,0)
    return P,G,S,FIM
