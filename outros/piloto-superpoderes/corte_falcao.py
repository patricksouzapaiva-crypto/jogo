"""Decupagem do caso nº 4, a falcoa Frightful. planos(pal) -> (planos, graficos, eventos, fim)."""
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
    EX='Projeto Excelsior, Força Aérea dos EUA, 1960 (domínio público)';GE='A General, com Buster Keaton, 1926 (domínio público)'
    # ---- o trem perdeu ----
    po=a('pois e')-.06;ul=a('ultrapassaria')-.10;se=a('sem')-.06;mo=a('motor')
    pl(0,cl('4431',5.4),g('km4',0,2.8,v=300,n=.75,y=600),z=(1.05,1.14),f=(.4,.5));ev('trem',0,0,dur=2.4);ev('pop',.03,-4)
    pl(po,cl('165947',12.2),g('pop',po+.28,2.,s='4',placa=VER,tam=170,x=1560,y=250),z=(1.05,1.14),f=(.45,.4));ev('pop',po+.30,-2)
    pl(ul,g('corrida',ul,se-ul+.15,0,x0=-420,x1=520,d=se-ul),at('fvoa',(0,1),(9,217),ciclo=12,mov=[(0,1150,-270,.86),(.55,420,-285,.90),(se-ul,-640,-265,.95)]),z=(1.,1.04),soco=False);ev('trem',ul,0,dur=se-ul+.2);ev('asas',ul+.1,2,dur=1.3);ev('falcao',ul+.55,-3)
    nm=a('o nome')-.10;gx=mo+.72
    pl(se,g('campo',se,1.6,0,alto=1,v=1500),at('fvoa',(0,1),(9,217),ciclo=12,e=1.35,x=150,y=90),g('motor',mo-.14,1.4,x=1490,y=330,s=1.25),g('proibido',mo+.14,1.2,x=1490,y=330,R=225),z=(1.02,1.10),f=(.4,.5));ev('pop',mo-.12,-3);ev('buzina',mo+.18,-6);ev('asas',se,2,dur=1.2)
    pl(gx,cl('gen',3156.3),cr(gx,GE),z=(1.25,1.32),f=(.55,.6));ev('apito',gx+.08,-4,dur=.7)
    # ---- quem é ela ----
    fr=a('frightful')-.06;um=a('uma falcua')-.08;pg=a('peregrina');kg=a('de 1')-.06;ov=a('criada')-.10;ke=a('por ken')-.10
    pl(nm,g('campo',nm,um-nm+.1,0,tarde=1),at('fluva',(0,1),(3,72)),pop(fr,'FRIGHTFUL',2.,tam=200,y=930,cor=OURO),z=(1.12,1.24),f=(.52,.32));ev('pop',fr,-2)
    pl(um,cl('146879',3.2),pop(pg,'FALCÃO-PEREGRINO',2.,placa=AZ,tam=92,y=930),z=(1.45,1.62),f=(.42,.16));ev('pop',pg,-4);ev('falcao',um+.1,-5)
    pl(kg,g('regua',kg,ov-kg+.15,0),at('fmede',(0,1),(2,48)),g('medidas',kg,ov-kg+.15,k=.05,r=.34),z=(1.,1.03),soco=False);ev('pop',kg+.06,-2);ev('carta',kg+.34,-4)
    pl(ov,cl('113228',6.),pop(ov+.45,'(IMAGEM ILUSTRATIVA)',2.4,placa=TINTA,tam=58,y=960),z=(1.02,1.10));ev('pop',ov+.47,-6)
    pi=a('um piloto')-.08;el=a('ela podia')-.08;pl(ke,g('kenaviao',ke,pi-ke+.1,0),pop(ke+.18,'KEN FRANKLIN',2.,placa=VER,tam=96,x=1200,y=250),z=(1.02,1.08),f=(.4,.5));ev('pop',ke+.2,-3)
    pl(pi,cl('39988',2.5),z=(1.55,1.75),f=(.62,.32));ev('aviao',pi,0,dur=el-pi)
    ms=a('mas sempre')-.08;pa=a('para ela')-.08
    pl(el,g('campo',el,ms-el+.1,0,tarde=1,v=60,sx=620,sy=600),at('fplana',(0,1),(3,72),mov=[(0,640,-20,.95),(1.75,-1300,-240,.60)]),z=(1.,1.05),f=(.4,.55),soco=False);ev('falcao',el+.35,-6)
    pl(ms,g('campo',ms,pa-ms+.1,0,tarde=1),at('fchega',(0,6),(.98,32),(pa-ms,46)),z=(1.,1.10),f=(.50,.55));ev('asas',ms+.1,3,dur=1.0);ev('pano',ms+.98,-4)
    # ---- a família ----
    qm=a('da familia')-.10;ks=a('quem sabia')-.10;rf=ks-.05
    pl(pa,g('fotofundo',pa,ks-pa+.15,0),at('fpousa',(0,1),(1.2,30),(2.4,58),e=.62,x=40,y=128),g('moldura',pa,ks-pa+.15,c=qm-pa+.12,fl=1),z=(1.,1.06),soco=False);ev('camera',pa,-1);ev('pop',qm+.1,-4)
    sn=a('so nao')-.10;L=sn-ks;K=[[.05,1],[.55,-1],[.68,-1],[1.15,1],[1.28,1],[L,-1]]
    pl(ks,g('olhando',ks,L+.1,0,k=K),at('fmerg',(0,1),(3,73),ciclo=24,r=-62,mov=[(.05,1700,-310,.85),(.55,-1700,-330,.85)]),at('fmerg',(0,1),(3,73),ciclo=24,r=62,esp=1,mov=[(.68,-1700,-300,.85),(1.15,1700,-320,.85)]),at('fmerg',(0,1),(3,73),ciclo=24,r=-62,mov=[(1.28,1700,-320,.85),(L,-1700,-330,.85)]),z=(1.,1.05));[ev('asas',ks+q,5,dur=.5) for q in(.10,.72,1.3)];ev('boing',ks+.62,-10)
    en=a('entao em')-.10;pl(sn,cl('7018',3.),g('km4',sn+.1,2.,duvida=1,x=1420,y=520,s=1.15),z=(1.15,1.3),f=(.42,.4));ev('pop',sn+.12,-3)
    n9=a('1999')-.05;f_=a('ele fez')-.08;lv=a('levou')-.08
    pl(en,cl('142647',3.),pop(n9,'1999',2.,placa=VER,tam=230,y=540),z=(1.02,1.10));ev('carimbo',n9+.06,0)
    pl(f_,cl('134791',1.),z=(1.05,1.18),f=(.5,.55))
    av=a('num aviao')-.12;pj=a('e pulou')-.05;pr=a('primeiro ele')-.10
    pl(lv,g('cabine',lv,av-lv+.1,0,f=.6),at('fpousa',(0,8),(.55,24),(1.4,40),e=.66,x=95,y=-46),z=(1.02,1.10),f=(.52,.5));ev('aviao',lv,-2,dur=av-lv+.3)
    pl(av,g('cabine',lv,av-lv+.9,0,f=.6),at('fpousa',(0,40),(.9,56),e=.66,x=95,y=-46),z=(1.55,1.70),f=(.62,.42)) if pj-av>.75 else None
    pl(pj,cl('exc',646.2),cr(pj,EX),z=(1.08,1.45),f=(.56,.45));ev('sopro',pj,2,dur=pr-pj);ev('grave',pj+.45,-5)
    # ---- a isca ----
    so=a('soltava');ps=a('pesada')-.05;ca=a('ela caia')-.10;pl(pr,g('solta',pr,ca-pr+.1,0,h=ps-pr+.52,p=ps-pr),z=(1.,1.06),f=(.5,.45));ev('aviao',pr,-7,dur=1.6);ev('pop',ps,-3);ev('trinco',ps+.52,-4)
    v2=a('240')-.10;ef=a('e frightful')-.06;pg=a('pegava');sm=a('sem esforco')-.08
    pl(ca,g('iscacai',ca,ef-ca+.1,0,x=640),g('km4',v2-.25,2.4,v=240,n=.7),z=(1.,1.05),treme=[v2+.45]);ev('sopro',ca,3,dur=ef-ca);ev('pop',v2-.22,-4)
    h0=1.05;t0=pg+.12-h0;pl(ef,g('cai',ef,sm-ef+.1,0,v=900),at('fpega',(0,1+24*max(0,ef-t0)),(sm-ef,1+24*(sm-t0))),z=(1.05,1.22),f=(.42,.60),soco=False,treme=[pg+.12]);ev('impacto',pg+.12,-9);ev('pano',pg+.12,-2);ev('falcao',pg+.45,-3)
    e2=a('ele fez')-.08;pl(sm,cl('gen',1732.7),cr(sm,GE),z=(1.25,1.38),f=(.68,.30));ev('trem',sm,-8,dur=e2-sm)
    rp=a('mais rapida');ep=a('ela pegou')-.06;mp=a('mas pesada')-.10;pl(e2,g('projeto',e2,ep-e2+.1,0,r=rp-e2-.1),z=(1.,1.08));ev('papel',e2,-3);ev('pop',rp-.05,-4)
    t0=ep+.36-h0;pl(ep,g('cai',ep,mp-ep+.1,0,v=2600,c0='#123f86'),at('fpega',(0,1+24*(ep-t0)),(mp-ep,1+24*(mp-t0))),z=(1.25,1.5),f=(.42,.60),soco=False,treme=[ep+.36]);ev('impacto',ep+.36,-7);ev('pano',ep+.36,0);ev('falcao',ep+.75,-3)
    pd=a('podia')-.10;av=a('a ave')-.05;sb=a('so sobrou')-.08
    pl(mp,g('fundo_sol',mp,pd-mp+.1,0,cor='#5cc3c6',cor2='rgba(255,255,255,.28)',cy=540),g('balanca',mp,pd-mp+.1,p=.35),z=(1.,1.06));ev('carimbo',mp+.38,-1)
    pl(pd,cl('champion',1480.),z=(1.1,1.2));ev('soco',pd+.42,-2)
    pl(av,g('campo',av,sb-av+.1,0,tarde=1),at('fluva',(0,1),(.12,16),(1.2,34)),z=(1.5,1.62),f=(.52,.24))
    ai=a('a isca')-.10;pl(sb,g('fundo_sol',sb,2.4,0,cy=760),g('ideia',sb,2.4,acende=.62),z=(1.,1.08));ev('boing',sb+.62,-6);ev('pop',sb+.62,-3)
    er=a('seria ele')-.10;elt=a('ele')-.04;im=a('imagina')-.10
    pl(ai,g('cabine',ai,er-ai+.1,0,f=0),z=(1.75,1.95),f=(.88,.42))
    pl(er,g('cai',er,im-er+.1,0,v=1900,tilt=.35),g('kenq',er,im-er+.1,x=880,y=640,s=1.35,r=-1.0,tag=round(elt-er,3)),z=(1.,1.06),treme=[er+.3]);ev('sopro',er,3,dur=im-er);ev('carimbo',elt+.05,0);ev('grave',er+.2,-3)
    # ---- a queda ----
    uh=a('um homem')-.08;dc=a('de cabeca')-.12;cm=a('mais de')-.10;ep=a('e um passarinho')-.06
    pl(im,g('recusa',im,uh-im+.1,0,p=.42),z=(1.,1.06));ev('buzina',im+.42,-5);ev('pop',im+.42,-3)
    pl(uh,cl('exc',1805.75),cr(uh,EX),z=(1.02,1.12),f=(.55,.45));ev('sopro',uh,3,dur=dc-uh)
    pl(dc,g('cai',dc,ep-dc+.1,0,v=2300,tilt=.12),g('kenq',dc,ep-dc+.1,x=760,y=600,s=1.25,r=-1.45,grito=1,medo=1),g('altura',cm,3.,x=1490,y=330),z=(1.,1.08),soco=False);ev('sopro',dc,3,dur=ep-dc);ev('pop',cm+.05,-3)
    kv=a('vindo atras')-.12;ch=a('com um chip')-.10
    pl(ep,g('cai',ep,kv-ep+.1,0,v=2000,tilt=.35),at('fatras',(0,1),(4,97),ciclo=24,e=1.55,x=60,y=20),z=(1.,1.08),f=(.4,.5));ev('sopro',ep,3,dur=kv-ep)
    pl(kv,g('cai',kv,ch-kv+.1,0,v=2300,tilt=.45),g('kenq',kv,ch-kv+.1,x=560,y=790,s=.95,r=-.95,grito=1,medo=1),at('fmerg',(0,1),(4,97),ciclo=24,mov=[(0,860,-560,.72),(ch-kv,330,-170,.86)]),z=(1.02,1.10),f=(.45,.55),soco=False);ev('sopro',kv,3,dur=ch-kv);ev('falcao',kv+.25,-3)
    mi=a('chip');fc=a('primeiro ela')-.10;pl(ch,g('cai',ch,fc-ch+.1,0,v=1300,tilt=.25),at('frabo',(0,1),(1.9,46),(3.4,12)),g('chip',mi,3.4,x=690,y=320),z=(1.,1.10),f=(.38,.34));ev('pop',mi+.05,-1);ev('contagem',mi+.3,-6,dur=1.2);ev('sopro',ch,0,dur=fc-ch)
    fe=a('fechou');lo=a('losango')-.08;dp=a('depois foi')-.10
    pl(fc,g('chao',fc,dp-fc+.1,0),at('fmuda',(0,4),(fe-fc,24),(fe-fc+.55,36),(dp-fc,70)),g('forma',lo,2.,n='losango'),g('pop',lo,2.,s='LOSANGO',tam=170,y=940,cor=OURO),z=(1.,1.12),f=(.5,.5),soco=False,treme=[fe+.15]);ev('sopro',fc,3,dur=dp-fc);ev('pano',fe,0);ev('pop',lo,-2)
    co=a('comprida' if any(nrm(p[0]).startswith('comprid') for p in pal) else 'cumprida')-.12;fl=a('flecha')-.08;cp=a('o chip marcou')-.08
    pl(dp,g('cai',dp,co-dp+.1,0,v=2600,tilt=.35),at('fmerg',(0,1),(4,97),ciclo=24,e=1.45,x=90,y=60),z=(1.,1.12),f=(.45,.5));ev('sopro',dp,4,dur=co-dp)
    pl(co,g('chao',co,cp-co+.1,0),at('fmuda',(0,71),(.55,92),(cp-co,118),e=1.18,x=-20),g('forma',fl,2.,n='flecha'),g('pop',fl,2.,s='FLECHA',tam=190,y=940,cor=OURO),z=(1.02,1.16),f=(.5,.5),soco=False);ev('sopro',co,4,dur=cp-co);ev('pano',co+.3,-3);ev('pop',fl,-2)
    n3=a('389')-.12;eu=a('e uma medicao')-.08
    pl(cp,g('cai',cp,n3-cp+.1,0,v=3000,tilt=.35,c0='#0d2f6e'),at('fmerg',(0,1),(4,97),ciclo=24,mov=[(0,420,-330,.8),(n3-cp,60,30,1.1)]),z=(1.,1.05));ev('sopro',cp,4,dur=n3-cp)
    pl(n3,g('cai',n3,eu-n3+.1,0,v=3400,tilt=.35,c0='#0d2f6e'),at('fmerg',(0,13),(5,133),ciclo=24,e=1.35,x=-190,y=60),g('km4',n3,4.,v=389,n=1.25,q=.02,x=1440,y=530,s=1.32),z=(1.,1.10),f=(.4,.5),treme=[n3+1.27,n3+1.7]);ev('sopro',n3,5,dur=eu-n3);ev('pop',n3,-2);ev('timpano',n3+1.27,1)
    ex=a('experimento')-.05;nl=a('nao de lab')-.05;ma=a('mas e')-.08;pl(eu,g('ficha',eu,ma-eu+.1,0,a=ex-eu,b=nl-eu+.25),z=(1.,1.10),f=(.5,.6));ev('papel',eu,-3);ev('carimbo',ex,-2);ev('carimbo',nl+.25,-2)
    jr=a('ja registrada')-.10;ec=a('em casa')-.12
    pl(ma,g('fundo_sol',ma,jr-ma+.1,0,cor='#3f8fc4',cor2='rgba(255,255,255,.22)',cx=960,cy=540),at('fmerg',(0,1),(4,97),ciclo=24,mov=[(0,300,-200,.9),(jr-ma,-20,40,1.5)]),z=(1.,1.08));ev('timpano',ma,-5)
    pl(jr,g('podio',jr,ec-jr+.1,0),at('fpousa',(0,1),(.5,12),(1.6,34),e=.66,x=43,y=-64),g('medalha',jr,3.,x=985,y=505,s=.72,p=.25),g('confete',jr,3.),z=(1.02,1.12),f=(.5,.55));ev('plateia',jr,0,dur=ec-jr);ev('pop',jr+.28,-3)
    # ---- em casa ----
    rc=a('a recordista')-.10;et=a('entrava')-.10
    pl(ec,g('casa_',ec,et-ec+.1,0),z=(1.,1.10),f=(.62,.62),soco=False);ev('grilos',ec,1,dur=et-ec)
    su=a('subia')-.10;vi=a('e via')-.10;pt=.05
    pl(et,g('sala',et,su-et+.1,0,porta=1),at('fanda',(0,1),(3,73),ciclo=12,mov=[(0,520,218,.50),(su-et,60,238,.54)]),g('salaluz',et,su-et+.1,tv=.5),z=(1.05,1.14),f=(.62,.75),soco=False);ev('porta',et,-2);ev('patinhas',et+.25,0,dur=.95)
    ju=dict(e=.42,x=30,y=112);pl(su,g('sala',su,vi-su+.1,0,tv=.8),at('fsobe',(0,3),(1.0,27),(2.,36),e=.80,x=57,y=52),g('salaluz',su,vi-su+.1,tv=.8),z=(1.40,1.5),f=(.5,.66));ev('asas',su+.22,2,dur=.5);ev('pano',su+.80,-4)
    fa=a('do lado')-.08;f4=a('foram')-.10
    pl(vi,g('tv',vi,fa-vi+.1,0,pula=1),z=(1.,1.08),f=(.5,.45));ev('plateia',vi+.05,-3,dur=fa-vi);ev('apito',vi+.12,-6,dur=.5)
    S3=lambda t,d,**m:(g('sala',t,d,0,ken=1,esp=1,**m));sen=dict(e=.40,x=20,y=14)
    pl(fa,S3(fa,f4-fa+.1,tv=.9,oy=.35),at('fpousa',(0,1),(.3,1),(.7,26),(1.3,44),**sen),g('salaluz',fa,f4-fa+.1,tv=.9),z=(1.08,1.18),f=(.5,.62),soco=False)
    qd=a('quando')-.12;n4=f4+.38
    pl(f4,S3(f4,qd-f4+.1,tv=.9,oy=.35),at('fpousa',(0,44),(.5,58),(1.2,82),(2.2,112),**sen),g('salaluz',f4,qd-f4+.1,tv=.9),g('anos',f4+.05,3.,d=1.05,x=1715,y=250,s=.82),z=(1.0,1.05),f=(.5,.6),soco=False);[ev('folha',f4+.12+.12*i,-6) for i in range(8)]
    ep=a('a esposa')-.10
    pl(qd,S3(qd,ep-qd+.1,tv=0,vazio=1,olho=1,oy=.7),g('salaluz',qd,ep-qd+.1,escuro=.42),z=(1.02,1.10),f=(.5,.64),soco=False)
    e2=a('em 2012')-.10
    pl(ep,g('janela',ep,e2-ep+.2,0,d=e2-ep),z=(1.,1.10),f=(.55,.5),soco=False);ev('sopro',ep,-7,dur=3.)
    n12=a('2012')-.04;kn=a('ken abriu')-.10
    pl(e2,g('casa_',e2,kn-e2+.1,0,dia=1,d=kn-e2-.3),g('pop',n12,2.,s='2012',placa=VER,tam=150,x=1580,y=210),z=(1.,1.08),f=(.42,.6),soco=False);ev('pop',n12,-4);ev('passos',e2+.3,0,dur=2.6)
    ab=a('freezer')-.35;dl=a('e do lado')-.08;es=a('estava ela')-.08;cd=a('cada')-.12
    pl(kn,g('freezer',kn,dl-kn+.1,0,a=ab-kn),z=(1.,1.10),f=(.6,.5),soco=False);ev('geladeira',ab,2)
    pl(dl,cl('148288',4.),z=(1.1,1.2),soco=False)
    pl(es,g('freezer',es,cd-es+.1,0,perto=1,fx=.515),z=(1.,1.10),f=(.62,.5),soco=False)
    FIM=round(pal[-1][2]+1.9,2)
    pl(cd,g('campo',cd,FIM-cd+.2,0,tarde=1,v=40,sx=700,sy=560),at('fplana',(0,1),(4,95),mov=[(0,640,-40,.50),(FIM-cd,-380,-190,.32)]),z=(1.,1.10),f=(.38,.52),soco=False)
    return P,G,S,FIM
