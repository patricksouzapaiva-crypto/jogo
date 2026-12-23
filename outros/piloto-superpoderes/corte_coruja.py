"""Decupagem do caso nº 5, a coruja. Mesmo formato de roteiro_corte.py: planos(pal) -> (planos, graficos, eventos, fim)."""
import hashlib
from roteiro_corte import Ancora,nrm,OURO,VER,AZ,LAR,CR,TINTA
CORUJAS=[(-60,-3),(-52,-4),(-42,-6),(-66,-9),(-55,-12),(-46,-12),(-38,-9),(-56,-20),(-47,-20),(-53,-29)]
def planos(pal):
    a=Ancora(pal);P=[];G=[];S=[]
    def pl(t,*cam,z=(1.,1.05),f=(.5,.5),treme=(),soco=True):P.append(dict(t=t,cam=list(cam),z=z,f=f,treme=list(treme),soco=soco));return P[-1]
    def g(cena,t0,dur,alfa=1,**m):i=cena+'_'+hashlib.md5(repr((round(dur,2),sorted(m.items()),alfa)).encode()).hexdigest()[:8];G.append(dict(id=i,cena=cena,dur=dur,m=m,alfa=alfa));return ('g',i,t0)
    def ev(n,t,db=0,**k):S.append(dict(n=n,t=round(t,3),db=db,**k))
    def cr(t,s):return g('credito',t,3.2,s=s)
    cl=lambda n,t0,v=1.:('clip',n,t0,v)
    at=lambda n,*k:('ator',n,list(k))
    HH='A Casa dos Maus Espíritos, 1959 (domínio público)';EE='The Electric Eel, anos 1950 (domínio público)'
    # ---- a lenda ----
    pl(0,g('noite',0,3.,0,lx=560,ly=420,le=1.35,copa=1),at('pousada',(0,8),(2.,56)),g('pop',.0,2.4,s='5',placa=VER,tam=150,x=210,y=190),z=(1.10,1.24),f=(.52,.30));ev('grilos',0,dur=2.4);ev('pop',.05,-2)
    no=a('no norte',olha=12)-.35;nw=a('norte',olha=3);ne=a('nordeste');tv=a('talvez')-.10
    pl(no,g('mapa2',no,tv-no+.3,0,de=(-48,-12),para=(-50,-8),e0=520,e1=1000,va=0.,vb=.9,paises=[('br','#46965a',.1)],manchas=[(-62,-4,150,nw-no+.1,AZ),(-40,-8,120,ne-no+.1,LAR)],pinos=[dict(em=(-62,-4),s='NORTE',t=nw-no+.1),dict(em=(-40,-8),s='NORDESTE',t=ne-no+.1,dx=60)]),z=(1.,1.03),soco=False);ev('papel',no,-5);ev('alfinete',nw+.1,-4);ev('alfinete',ne+.1,-3)
    pl(tv,cl('93235',6.),z=(1.7,2.0),f=(.5,.22))
    de=a('de noite')-.32;pa=a('passa')-.15;so=a('solta')-.15;gr=a('grito')
    pl(de,g('sitio',de,so-de+.3,0,cruza=pa-de),z=(1.0,1.10),f=(.55,.35),soco=False);ev('grilos',de,1,dur=so-de+.3);ev('grave',pa+.2,-8)
    pan=a('pano')-.12;ra=a('rasgando');to=a('todo')-.10
    pl(so,g('noite',so,3.,0,lx=1330,ly=360,le=1.25,copa=1),g('ondas',gr-.02,1.4,x=800,y=430,r0=170,r1=900,n=4,v=1.5,q=.5),at('grito',(0,1),(gr-so-.24,1),(gr-so+1.1,33)),z=(1.0,1.16),f=(.44,.36),treme=[gr+.08]);ev('coruja',gr+.02,0)
    pl(pan,g('rasga',pan,to-pan+.3,0,r=max(.12,ra-pan-.02)),z=(1.0,1.08),treme=[ra+.15]);ev('rasgo',ra-.02,0)
    pr=a('para');al=a('alguem')-.30;pl(to,g('jantar',to,9.,0,gelo=pr-to,fala=99),z=(1.0,1.10),f=(.45,.45),treme=[pr]);ev('talher',to,-3);ev('talher',to+.45,-5);ev('susto',pr+.02,0);ev('timpano',pr,-2)
    et=a('a rasga')-.42;rm=a.p[a.i+1][1]-.05;mo=a('mortalia');vm=a('vai morrer')-.08;pl(al,cl('hh',44.2),cr(al,HH),z=(1.1,1.2),f=(.5,.4))
    jt=g('jantar',et,3.,0,gelo=-5,fala=0.,cala=mo+.6-et);pl(et,jt,g('pop',rm,2.6,s='RASGA-MORTALHA',tam=150,y=930,cor=OURO),z=(1.75,1.9),f=(.92,.30));ev('pop',rm,-4)
    pl(vm,cl('hh',2003.1),z=(1.1,1.2),f=(.5,.45),treme=[vm+.05]);ev('grave',vm,0);ge=vm+.72;a('gente');pl(ge,cl('hh',2005.1),z=(1.05,1.25),f=(.55,.4));do=a('a dona')-.10
    # ---- quem é ela ----
    su=a('suindara')-.05;um=a('uma')-.08;vi=a('vive')-.25;pl(do,g('noite',do,3.,0,lx=560,ly=420,le=1.35,copa=1),at('pousada',(0,30),(1.0,54),(1.6,70),(2.4,72)),g('pop',su,2.6,s='SUINDARA',tam=220,y=910,cor=OURO),z=(1.12,1.22),f=(.52,.32));ev('pop',su,-2)
    pl(um,cl('134476',6.),z=(1.6,1.8),f=(.70,.06));br=a('inteiro')-.35;an=a('ela nao')-.08
    pl(vi,g('mapa2',vi,an-vi+.2,0,de=(-52,-14),para=(-52,-14),e0=900,e1=1060,va=0.,vb=1.8,paises=[('br','#46965a',-1.)],corujas=CORUJAS,tc=.15,pinos=[dict(em=(-52,-14),s='BRASIL INTEIRO',t=br-vi,dx=520,dy=-330,tam=80)]),z=(1.,1.04),soco=False);[ev('pop',vi+.15+i*.14,-9) for i in range(5)];ev('carimbo',br+.05,-5)
    mt=a('morte')-.10;ns=a('a nao ser')-.08;pl(an,cl('134476',10.),g('pop',mt,2.,s='MORTE',tam=210,y=760,x=520,cor=CR),g('proibido',mt+.30,2.,x=520,y=760,R=215),z=(1.4,1.5),f=(.9,.04));ev('pop',mt,-3);ev('buzina',mt+.35,-7)
    rt=a('seja')-.15;rat=a('rato');pq=a('porque')-.08;pl(ns,g('noite',ns,2.5,0,lx=1500,ly=300,le=1.2),at('pousada',(0,44),(1.4,60)),z=(1.55,1.95),f=(.50,.27),soco=False)
    pl(rt,cl('65809',2.2),z=(1.15,1.3),f=(.5,.5));ev('patinhas',rt+.2,-2,dur=.9);ev('boing',rat+.15,-8)
    gg=a('grito')-.05;si=a('silencio')-.42;bb=a('a bbc')-.08
    pl(pq,g('noite',pq,3.,0,lx=1330,ly=360,le=1.25,copa=1),at('grito',(0,1),(gg-pq-.2,3),(gg-pq+1.,30)),g('proibido',gg+.12,2.,y=420,R=260),z=(1.02,1.10),f=(.44,.36));ev('coruja',gg,-7);ev('buzina',gg+.14,-8)
    pl(si,g('noite',si,3.,0,lx=960,ly=470,le=1.9,alto=1,v=60),at('passa',(0,1),(bb-si,1+24*(bb-si))),g('shh',si+.55,2.,x=1520,y=300),z=(1.0,1.06),soco=False);ev('grilos',si,-2,dur=1.6);ev('pop',si+.55,-9)
    # ---- o teste do barulho ----
    po=a('pombo')-.28;fa=a('falcao')-.28;co=a('coruja')-.30;p2=a('o pombo')-.06
    pl(bb,cl('eel',315.2),cr(bb,EE),z=(1.1,1.18),f=(.6,.4));pl(po,cl('144680',2.),z=(1.1,1.2));pl(fa,cl('165947',5.),z=(1.05,1.15),f=(.55,.4));pl(co,g('noite',co,2.5,0,lx=420,ly=330,le=1.1,v=520,dir=1),at('voo',(0,10),(1.6,48)),z=(1.0,1.08))
    fz=a('fez')-.02;f2=a('o falcao')-.06;pl(p2,cl('169027',12.42-(fz-p2)),g('medidor',p2,3.,n=1.,s='POMBO',quando=fz-p2),z=(1.15,1.25),f=(.45,.45));ev('revoada',fz,0)
    f3=a('fez')-.02;c2=a('a coruja')-.06;pl(f2,cl('146879',7.),g('medidor',f2,3.4,n=.8,s='FALCÃO',quando=f3-f2),z=(1.25,1.4),f=(.5,.25));ev('falcao',f3,-1);ev('revoada',f3+.35,-4)
    os_=a('o segredo')-.08;pl(c2,g('noite',c2,3.6,0,lx=1180,ly=380,le=1.2,v=90,dy=150),at('chega',(0,1),(os_-c2,57)),g('medidor',c2,3.6,n=.03,s='CORUJA'),z=(1.0,1.05),soco=False)
    # ---- a asa ----
    nf=a('na frente')-.08;pl(os_,cl('93235',9.),z=(1.5,1.9),f=(.62,.50))
    pe=a('pente')-.08;fr=a('franja')-.08;ve=a('veludo')-.08;ov=a('o vento')-.08
    pl(nf,g('ceuazul',nf,ov-nf+.2,0),at('asa',(0,1),(9,1)),g('lentes',nf,ov-nf+.2,pente=pe-nf,franja=fr-nf,veludo=ve-nf,p1=(1660,235),a1=(1190,205),p2=(1130,765),a2=(990,555),p3=(1655,745),a3=(890,330)),z=(1.0,1.04));[ev('pop',q,-4) for q in(pe,fr,ve)]
    ba=a('barulho')-.10;re=a('redemoinhos')-.10;ec=a('e ela')-.08;pl(ov,g('vento',ov,ec-ov+.2,0,s1=ba-ov,s2=re-ov),z=(1.0,1.04),soco=False);ev('sopro',ov,0,dur=max(1.,re-ov));ev('pop',ba,-5);ev('pop',re,-4)
    ou=a('ouvido')-.30;an=a('nos anos')-.08;pl(ec,g('noite',ec,3.,0,lx=560,ly=420,le=1.35,copa=1),g('ondas',ec+.5,2.,x=960,y=330,r0=190,r1=760,entra=1,n=3,v=1.1,q=.42,cor=CR),at('pousada',(0,44),(.5,52),(1.0,62),(2.2,68)),g('pop',ou,2.,s='DE OUVIDO',tam=170,y=910),z=(1.18,1.34),f=(.52,.30));ev('pop',ou,-3);ev('grilos',ec,-1,dur=1.8)
    # ---- o experimento ----
    ps=a('pesquisadores')-.20;sl=a('soltaram')-.10;ns=a('numa sala')-.08;px=a('puxando')-.10;ac=a('a coruja')-.08
    pl(an,cl('eel',27.2),g('pop',an+.35,2.,s='ANOS 50',placa=VER,tam=110,y=880),z=(1.1,1.2),f=(.5,.4));ev('pop',an+.35,-3)
    pl(sl,('placa','sala_puxa'),at('puxa',(0,1),(3,73)),z=(1.0,1.10),f=(.45,.55));ev('patinhas',sl+.1,0,dur=1.2);pl(ns,cl('hh',1195.5),z=(1.05,1.15),f=(.6,.5))
    pl(px,('placa','sala_puxa'),at('puxa',(0,24),(ac-px+.05,24+24*(ac-px+.05))),z=(1.25,1.5),f=(.62,.62));ev('patinhas',px,0,dur=1.6);ev('amassa',px+.5,-6);ev('amassa',px+1.2,-7)
    ag=a('agarrou')+.12;ep=a('papel');er=a('era ele')-.08;pl(ac,('placa','sala_bote'),at('bote',(0,1),(ag-ac,41),(ag-ac+.35,49),(er-ac,60+max(0,er-ag-.8)*24)),g('pop',ep-.04,1.4,s='O PAPEL!',tam=190,y=930,cor=OURO),z=(1.12,1.42),f=(.60,.62),soco=False,treme=[ag]);ev('timpano',ag,0);ev('amassa',ag,3);ev('pop',ep-.04,-2)
    oc=a('o camundongo')-.08;pl(er,('placa','sala_puxa'),g('ondas',er+.15,2.4,x=1275,y=575,r0=80,r1=430,n=3,v=1.6,q=.6),at('puxa',(0,20),(2.4,44)),z=(1.55,1.75),f=(.70,.52));ev('amassa',er+.15,0);ev('amassa',er+.85,-1)
    ct=a('contando')+.30;sq=a('so que')-.06;pl(oc,('placa','sala_sobrou'),at('sobrou',(0,1),(3,71)),z=(1.0,1.10),f=(.5,.45));hj=a('historia')-.05 if False else ct+.45
    pl(ct,cl('139660',3.),g('balao',ct+.25,2.4,x=560,y=250,px=170,py=300,s=['ELA LEVOU','O PAPEL!'],tam=78,w=640,h=270),z=(1.0,1.04));ev('pop',ct+.27,-4);ev('patinhas',ct+.2,-3,dur=1.)
    # ---- Japão ----
    ja=a('aconteceu')-.12;jp=a('japao');n9=a('nos anos')-.06;pl(sq,g('fundo_sol',sq,2.,0,cy=760),g('ideia',sq,2.,acende=.30),z=(1.0,1.06));ev('boing',sq+.30,-6);ev('pop',sq+.30,-3)
    pl(ja,g('mapa2',ja,n9-ja+.2,0,de=(-48,-12),para=(137,36.5),e0=430,e1=2300,va=.0,vb=max(.7,jp-ja),dx=-150,rota=[(-47,-15),(135.5,34.7)],paises=[('jp',LAR,jp-ja-.1)],pinos=[dict(em=(135.5,34.7),s='JAPÃO',t=jp-ja,pino=1,dx=330,dy=-150,tam=90)]),z=(1.,1.03),soco=False);ev('papel',ja,-5);ev('alfinete',jp+.16,-1)
    en=a('engenheiros')-.20;tr=a('trem')-.10;pb=a('e um problema')-.06;nq=a('naquela')-.06
    pl(n9,cl('205346',4.6),g('pop',n9+.4,2.,s='ANOS 90',placa=VER,tam=110,y=880),z=(1.3,1.45),f=(.2,.4));ev('pop',n9+.4,-3);pl(en,cl('eel',317.6),z=(1.15,1.25),f=(.6,.4));pl(tr,cl('4431',3.9),z=(1.0,1.08));ev('trem',tr,-1,dur=1.4)
    pl(pb,g('fundo_sol',pb,2.,0,cor='#5cc3c6',cor2='rgba(255,255,255,.28)',cy=640),g('susto',pb,2.),z=(1.0,1.08));ev('boing',pb+.1,-8)
    pc=a('a peca')-.06;fi=a('fio')-.12;bh=a('barulho')-.10;ud=a('um deles')-.08
    pl(nq,cl('4431',6.2),z=(1.1,1.2));ev('trem',nq,-1,dur=1.1);pt=g('pantografo',pc,ud-pc+.2,0,n=bh-pc,s='BARULHO!');pl(pc,pt,z=(1.0,1.05));pl(fi,pt,g('pop',fi+.12,1.0,s='FIO ELÉTRICO',placa=AZ,tam=70,x=330,y=350),z=(1.9,2.0),f=(.52,.36));pl(bh,pt,z=(1.0,1.06),treme=[bh+.05,bh+.5,bh+.95],f=(.5,.45));ev('trem',pc,-6,dur=bh-pc);ev('guincho',bh,0,dur=max(1.,ud-bh))
    # ---- o engenheiro observador de pássaros ----
    ob=a('observava')-.12;hv=a('nas horas')-.10;ep=a('ele pegou')-.08
    pl(ud,cl('66410',2.),g('pop',ud+.55,3.,s='EIJI NAKATSU',tam=170,y=900,cor=OURO),z=(1.1,1.2));ev('pop',ud+.55,-4)
    pl(ob,cl('138891',2.),g('binoculo',ob,3.),z=(1.0,1.06));ev('trinco',ob+.05,-6);pl(hv,cl('80290',5.),g('binoculo',ob,5.),z=(1.0,1.10),f=(.5,.45));ev('boing',hv+.15,-8)
    em=a('emprestada')-.12;cc=a('e colocou')-.10;pl(ep,g('fundo_sol',ep,5.,0,cor='#5cc3c6',cor2='rgba(255,255,255,.28)',cy=560),at('tunel',(0,1),(9,1)),z=(1.0,1.06),f=(.5,.45));pl(em,g('fundo_sol',ep,5.,0,cor='#5cc3c6',cor2='rgba(255,255,255,.28)',cy=560),at('tunel',(0,1),(9,1)),g('etiqueta',em,2.6,x=1500,y=300),z=(1.0,1.05),f=(.55,.45));ev('carimbo',em+.1,-3)
    tn=cc;ar=a('a resposta')-.08;pl(tn,g('tunelv',tn,ar-tn+.2,0),at('tunel',(0,1),(1.40,35),(1.45,1),(2.85,35)),z=(1.05,1.18),f=(.5,.45));ev('sopro',tn,3,dur=ar-tn)
    ns=a('nas serrinhas')-.10;se=a('serrinhas');ec=a('eles copiaram')-.08;pl(ar,g('fundo_sol',ar,2.,0,cy=760),g('ideia',ar,2.,acende=.18),z=(1.05,1.12));ev('boing',ar+.18,-7);ev('pop',ar+.18,-4)
    pl(ns,g('serra',ns,ec-ns+.2,0,d=se-ns),z=(1.0,1.05));ev('pop',se,-3)
    pe=a('peca')-.05;tm=a('trem')+.10;n7=a('em 97')-.06;pl(ec,g('pantografo',ec,n7-ec+.2,0,n=-9.,dente=max(.35,pe-ec-.35),calmo=tm-ec),z=(1.05,1.45),f=(.56,.52),soco=False);ev('guincho',ec,-5,dur=tm-ec+.2);[ev('trinco',pe-.30+i*.13,-8) for i in range(5)]
    tz=a('300')-.10;nb=a('no brasil')-.08;pl(n7,cl('205346',6.4),g('pop',n7+.15,1.9,s='1997',placa=VER,tam=150,y=250,x=1500),z=(1.7,1.9),f=(.15,.42));ev('carimbo',n7+.2,-2);pl(n7+1.42,cl('4431',3.6),z=(1.0,1.06))
    pl(tz,cl('4431',5.7),g('km2',tz,4.,n=.9),z=(1.05,1.12),f=(.4,.5),treme=[tz+.9]);ev('trem',tz-.6,0,dur=2.8);ev('pop',tz,-3)
    # ---- fecho ----
    mt=a('morte');nj=a('no japao')-.08;vp=a('virou')-.12;pl(nb,g('noite',nb,3.,0,lx=1330,ly=360,le=1.25,copa=1),at('grito',(0,1),(mt-nb-.25,3),(mt-nb+.9,30)),z=(1.05,1.25),f=(.44,.34),treme=[mt+.1]);ev('coruja',mt+.02,-4);ev('grave',nb,-3)
    FIM=round(pal[-1][2]+1.15,2);pl(nj,cl('205346',7.2),z=(1.2,1.3),f=(.2,.4));pl(vp,g('fundo_sol',vp,FIM-vp+.2,0,cor='#5cc3c6',cor2='rgba(255,255,255,.30)',cy=560),at('condutora',(0,1),(2.9,71)),g('feliz',pal[-1][2]-.1,2.,x=1560,y=760,s=.62),z=(1.0,1.08),f=(.5,.45));ev('apito',vp+.35,-4,dur=.9);ev('boing',pal[-1][2]-.05,-6)
    S.append(dict(n='trem',t=round(vp,3),db=-6,dur=1.8))
    return P,G,S,FIM
