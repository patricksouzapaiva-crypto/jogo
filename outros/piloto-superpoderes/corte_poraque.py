"""Decupagem do caso nº 2, Humboldt e os poraquês. planos(pal) -> (planos, graficos, eventos, fim)."""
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
    lado=lambda **o:at('elado',(0,1),(8,193),ciclo=48,**o)
    CH='O Campeão, com Charlie Chaplin, 1915 (domínio público)';GR='Gravura de 1843, The Naturalist’s Library, vol. XL (domínio público)'
    # ---- 19 de março de 1800 ----
    ex=a('o explorador')-.12;al_=a('alexander')-.08;es=a('esta na')-.10;um=a('um peixe')-.12;c0=a('choque')-.10
    pl(0,g('diario',0,ex+.1,0),z=(1.0,1.14),f=(.60,.46),soco=False);ev('couro',.08,-3,dur=1.5);ev('folha',.02,-1)
    pl(ex,g('humb',ex,es-ex+.1,0,escreve=1),pop(al_,'ALEXANDER VON HUMBOLDT',2.,placa=AZ,tam=92,x=960,y=945),z=(1.,1.10),f=(.42,.48));ev('grilos',ex,-2,dur=2.);ev('pop',al_+.02,-3)
    pl(es,g('mapa2',es,um-es+.1,0,de=[2,44],para=[-67.4,8.0],va=.0,vb=.85,e0=430,e1=1500,dx=-60,rota=[[13.4,52.5],[-67.4,8.9]],pinos=[dict(em=[-67.4,8.9],t=.74,pino=1,s='CALABOZO, VENEZUELA',dx=420,dy=-150,tam=66,cor=AZ)]),z=(1.,1.03),soco=False);ev('papel',es,-3);ev('pop',es+.80,-3)
    pb=a('o problema')-.10
    pl(um,g('rio',um,pb-um+.1,0,choque=c0-um),at('ecara',(0,1),(pb-um,42),e=1.02,x=-40,y=30),g('faiscas',um,pb-um+.1,a=c0-um,P=[[780,430,430,250],[790,700,470,900],[1330,300,1560,90],[1290,690,1500,900],[960,330,1060,70]],c=[960,520,620]),z=(1.05,1.18),f=(.52,.47),treme=[c0+.02]);ev('bolhas',um,-8,dur=.9);ev('choque',c0,0,dur=.75)
    # ---- como se pega um peixe que dá choque? ----
    cm=a('como')-.10;c1=a('choque')-.06;ps=a('os pescadores')-.10
    pl(pb,g('galocha',pb,cm-pb+.1,0,vai=9),z=(1.28,1.18),f=(.26,.62));ev('boing',pb+.12,-10)
    pl(cm,g('galocha',cm,ps-cm+.1,0,vai=.25,zap=c1-cm),z=(1.0,1.10),f=(.45,.6),treme=[c1+.03]);ev('agua',cm+.9,-12,dur=.7);ev('choque',c1,3,dur=.95);ev('susto',c1+.05,-6)
    pc=a('pescar com')-.12;cv=a('cavalos')-.12;le=a('eles levaram')-.10
    pl(ps,g('pescad',ps,pc-ps+.1,0),z=(1.,1.10),f=(.5,.5));ev('pop2',ps+.1,-7);ev('grilos',ps,-3,dur=2.)
    pl(pc,cl('386858',2.6),pop(cv,'COM CAVALOS.',1.5,tam=210,y=900,cor=OURO),z=(1.04,1.24),f=(.45,.45),treme=[cv+.03]);ev('cavalos',pc,2,dur=1.75);ev('timpano',cv,-3)
    q30=a('30')-.12;dt=a('para dentro')-.12;ce=a('e cercaram')-.12
    pl(le,g('cerco',le,q30-le+.1,0,ja=1),z=(1.9,1.0),f=(.5,.52));ev('cavalos',le,-3,dur=1.5)
    pl(q30,cl('83830',5.0),pop(q30+.04,'30 CAVALOS E MULAS',1.7,placa=VER,tam=110,y=930),z=(1.05,1.22),f=(.42,.52));ev('cavalos',q30,1,dur=1.3);ev('pop',q30+.05,-3)
    pl(dt,cl('223666',21.6),z=(1.02,1.16),f=(.45,.5));ev('agua',dt,-3,dur=1.6);ev('mergulho',dt+.2,-9)
    gt=a('gritando')-.10;ne=a('para nenhum')-.12;la=a('da lama')-.10
    pl(ce,g('cerco',ce,gt-ce+.1,0),z=(1.0,1.07),f=(.5,.52));[ev('pop2',ce+.10+.11*i,-9) for i in range(7)]
    pl(gt,g('pescad',gt,ne-gt+.1,0,grita=1),z=(1.05,1.18),f=(.5,.45));ev('plateia',gt,1,dur=1.6);ev('patinhas',gt+.3,-4,dur=1.2)
    pl(ne,cl('223667',5.4),z=(1.05,1.40),f=(.52,.42));ev('grave',ne+.35,-3)
    # ---- da lama subiram os poraquês ----
    em=a('em vez')-.25;at_=a('atacaram')-.12;sg=a('segundo')-.10
    pl(la,g('lama',la,em-la+.1,0),at('esobe',(0,2),(em-la,34)),z=(1.05,1.22),f=(.5,.52),soco=False);ev('fundo',la,1,dur=em-la);ev('bolhas',la+.2,-2,dur=1.3)
    pl(em,g('rio',em,at_-em+.1,0),lado(e=.42,mov=[(0,520,-250,.40),(1.7,-60,-215,.40)]),lado(mov=[(0,760,230,.52),(1.7,40,190,.52)]),lado(mov=[(0,560,0,.86),(1.7,-240,-10,.86)]),z=(1.,1.08),f=(.5,.5));ev('bolhas',em,-3,dur=1.4);ev('fundo',em,-2,dur=1.3)
    pl(at_,g('rio',at_,sg-at_+.1,0,choque=.35),at('esobe',(0,28),(.62,60),(9,62)),g('faiscas',at_,sg-at_+.1,a=.42,P=[[330,330,90,120],[340,620,120,860],[1000,240,1300,60],[1080,620,1380,820],[700,200,800,20]],c=[620,440,620]),z=(1.05,1.30),f=(.38,.42),treme=[at_+.45]);ev('impacto',at_+.40,-7);ev('choque',at_+.42,3,dur=.7)
    # ---- contra a barriga ----
    op=a('os peixes')-.10;ds=a('descarregavam')-.14;ec=a('em cinco')-.10
    pl(sg,g('humb',sg,op-sg+.1,0,gelo=1,medo=.7,s=2.0,x=900,y=560,oy=.4),z=(1.05,1.14),f=(.47,.42));ev('susto',sg+.05,-5)
    pl(op,g('barriga',op,ds-op+.1,0),at('ebarriga',(0,3),(ds-op-.45,31),(ds-op,33)),z=(1.,1.08),f=(.5,.45));ev('bolhas',op,-5,dur=1.4);ev('mergulho',op+.1,-10);ev('gosma',ds-.5,-3)
    fs=[[760,300,560,190],[860,262,900,60],[1050,250,1180,110],[1230,300,1420,190],[720,400,480,560],[1400,520,1600,700]]
    pl(ds,g('barriga',ds,ec-ds+.1,0,z=.10),at('ebarriga',(0,33),(ec-ds,33+24*(ec-ds)*.95)),g('faiscas',ds,ec-ds+.1,a=.12,P=[p+[1.25] for p in fs],c=[960,300,700]),z=(1.32,1.50),f=(.47,.24),treme=[ds+.12,ds+.62]);ev('choque',ds+.10,4,dur=1.25);ev('trovao',ds+.12,-9)
    # ---- cinco minutos ----
    dc=a('dois cavalos')-.12;ou=a('outros')-.10
    pl(ec,g('relogio',ec,dc-ec+.1,0,d=1.0),z=(1.,1.10),f=(.5,.5));ev('contagem',ec+.2,-4,dur=.9);ev('trinco',ec+.02,-6)
    pl(dc,('placa','grav2'),cr(dc,GR),z=(1.02,1.24),f=(.52,.46),soco=False);ev('grave',dc,0);ev('cavalos',dc+.1,-9,dur=1.8)
    so=a('so acabou')-.10
    pl(ou,cl('champion',1820.1),cr(ou,CH),z=(1.08,1.22),f=(.42,.60));ev('passos',ou+.1,-4,dur=1.5);ev('baque',ou+2.05,0)
    fi=a('ficaram')-.10;ai=a('ai')-.12;mg=a('muita gente')-.10
    pl(so,g('rio',so,ai-so+.1,0),at('ecansado',(0,1),(ai-so,1+24*(ai-so)),x=0,y=150),g('energia',so,ai-so+.1,d=max(.8,fi-so+.7),x=960,y=250),z=(1.02,1.14),f=(.42,.55));ev('bolhas',so,-7,dur=1.6);[ev('pop2',so+.35+.42*i,-5) for i in range(4)];ev('sopro',fi+.35,-3,dur=.8)
    sub=lambda t:520*(1-(1-(1-min(1,t/.7))**3))
    pl(ai,g('redeb',ai,mg-ai+.1,0),at('ecansado',(0,20),(mg-ai,20+24*(mg-ai)),mov=[(i*.08,-40,60+sub(i*.08),.62) for i in range(24)]),g('redef',ai,mg-ai+.1),z=(1.,1.08),f=(.5,.5));ev('mergulho',ai+.05,-3);ev('corrente',ai,-8,dur=1.2)
    # ---- exagero? ----
    xg=a('exagerado')-.12;px=a('peixe atacando')-.10;po=a('por 200')-.10
    pl(mg,g('clube',mg,px-mg+.1,0,ri=xg-mg-.1),pop(xg,'EXAGERO!',1.4,tam=200,y=170,cor=OURO),z=(1.,1.10),f=(.5,.48));ev('plateia',xg-.15,1,dur=1.1);ev('pop',xg,-3)
    pl(px,cl('eel',323.4),pop(px+.25,'ATACANDO CAVALO?!',1.6,tam=150,y=930,cor=CR),z=(1.02,1.14),f=(.5,.38));ev('plateia',px+.1,-2,dur=1.5);ev('pop',px+.27,-5)
    nh=a('nenhum')-.10;np_=a('nada parecido')-.10;ate=a('ate que')-.12
    pl(po,g('secs',po,nh-po+.1,0,d=1.0),z=(1.,1.07),f=(.5,.5));ev('contagem',po,-2,dur=1.0);ev('carimbo',po+1.02,-4)
    pl(nh,cl('eel',645.0),pop(np_,'NADA.',1.5,tam=260,y=880,cor=VER),z=(1.02,1.28),f=(.42,.42));ev('grilos',nh+.4,1,dur=1.9);ev('timpano',np_+.02,-4)
    # ---- Kenneth Catania ----
    kc=a('kenneth')-.10;fo=a('foi trocar')-.10;cu=a('com uma')-.12;cb=a('cabo')-.10;ed=a('e um deles')-.10
    pl(ate,g('labt',ate,fo-ate+.1,0),lado(e=.44,x=370,y=20),g('labtf',ate,fo-ate+.1,fala=1),pop(kc,'KENNETH CATANIA, biólogo',1.6,placa=AZ,tam=84,x=960,y=985),z=(1.,1.10),f=(.38,.5));ev('bolhas',ate,-9,dur=1.5);ev('pop',kc+.02,-3)
    pl(fo,g('labt',fo,cu-fo+.1,0),at('elado',(0,1),(8,193),ciclo=48,mov=[(0,330,60,.44),(2.,410,30,.44)]),at('elado',(0,20),(8,212),ciclo=48,mov=[(0,440,190,.36),(2.,330,215,.36)]),g('labtf',fo,cu-fo+.1),z=(1.22,1.30),f=(.72,.55));ev('bolhas',fo,-5,dur=1.7)
    pl(cu,g('labt',cu,ed-cu+.1,0),at('elado',(0,1),(8,193),ciclo=48,mov=[(0,380,170,.44),(2.,440,190,.44)]),g('labtf',cu,ed-cu+.1,rede=1,rd=.05),pop(cb,'CABO DE METAL',1.2,placa=VER,tam=88,x=1330,y=150),z=(1.,1.12),f=(.52,.4));ev('agua',cu+.8,-3,dur=.9);ev('corrente',cu,-10,dur=1.);ev('pop',cb+.02,-3)
    # ---- parou, saltou, encostou ----
    sl=a('saltou')-.12;qx=a('encostou')-.12;dp=a('disparou')-.12;st=a('sorte')-.10
    pl(ed,g('rio',ed,sl-ed+.1,0),at('ecara',(0,38),(sl-ed,38+24*(sl-ed)*.9)),z=(1.05,1.45),f=(.50,.42),treme=[]);ev('fundo',ed,2,dur=sl-ed);ev('grave',ed+.72,0)
    v=.42;pl(sl,g('salto',sl,qx-sl+.1,0),at('esalto',(0,14),(v,25),(v+.42,33),(qx-sl,36)),g('saltof',sl,qx-sl+.1,v=v-.05),z=(1.,1.06),f=(.5,.5));ev('mergulho',sl+v-.1,2);ev('agua',sl+v,-2,dur=1.)
    pl(qx,g('salto',qx,dp-qx+.1,0),at('esalto',(0,36),(dp-qx,37)),g('saltof',qx,dp-qx+.1,v=-3),z=(1.55,1.95),f=(.38,.16),soco=False);ev('corrente',qx+.15,-6,dur=.5);ev('casca',qx+.25,-3);ev('fundo',qx+.4,2,dur=1.4)
    pl(dp,g('salto',dp,st-dp+.1,0,e=.12),at('esalto',(0,37),(st-dp,37+24*(st-dp))),g('saltof',dp,st-dp+.1,v=-3,e=.12),z=(1.10,1.22),f=(.42,.25),treme=[dp+.12,dp+.55]);ev('choque',dp+.10,5,dur=1.0);ev('impacto',dp+.11,-8)
    bo=a('borracha')-.12;em_=a('ele mediu')-.10;qm=a('quanto mais')-.12
    pl(st,g('luvab',st,em_-st+.1,0,b=bo-st),pop(bo,'BORRACHA',1.4,tam=190,y=925,cor='#ffb95a'),z=(1.,1.10),f=(.5,.42));ev('sopro',st+.1,-3,dur=.8);ev('amassa',bo-.25,-4);ev('pop',bo,-3)
    pl(em_,g('voltim',em_,qm-em_+.1,0),z=(1.,1.12),f=(.5,.5));ev('trinco',em_+.05,-3);ev('contagem',em_+.12,-4,dur=.5)
    # ---- quanto mais alto ----
    dn=a('dentro da agua')-.10;A,B=.15,2.35
    pl(qm,g('mede',qm,dn-qm+.1,0,a=A,b=B),at('esaltof',(0,1),(A,3),(B,54),(dn-qm,60)),g('medef',qm,dn-qm+.1,a=A,b=B),z=(1.,1.05),f=(.5,.5));ev('agua',qm+.3,-7,dur=1.5);[ev('pop2',qm+.35+.16*i,-9+.45*i) for i in range(12)];ev('choque',qm+1.9,-3,dur=1.)
    esp=a('espalha')-.12;ns=a('no salto')-.10;vc=a('voce')-.12;ip=a('isso nao')-.10
    pl(dn,g('espalha',dn,ns-dn+.1,0),lado(e=.44,x=-90,y=60),pop(esp,'SE ESPALHA',1.3,tam=170,y=950,cor='#fff2a0'),z=(1.08,1.0),f=(.45,.52));ev('bolhas',dn,-5,dur=1.6);ev('fundo',dn,-3,dur=1.8);ev('pop',esp,-4)
    pl(ns,g('passa',ns,ip-ns+.1,0),at('esaltof',(0,40),(.40,55),(9,58),mov=[(0,-120,760,.80),(.40,-175,392,.80),(9,-175,392,.80)]),g('passaf',ns,ip-ns+.1),pop(vc,'POR VOCÊ!',1.3,tam=140,x=1390,y=230,cor=VER),z=(1.,1.12),f=(.42,.55),treme=[ns+.42]);ev('mergulho',ns+.02,-3);ev('choque',ns+.40,1,dur=1.7);ev('susto',ns+.42,-7);ev('pop',vc,-4)
    # ---- não prova, mas... ----
    mm=a('mas mostra')-.12;pv=a('provavelmente')-.05;ed2=a('e de onde')-.10
    pl(ip,('placa','grav1'),cr(ip,GR),z=(1.05,1.42),f=(.5,.66));ev('papel',ip,-3);ev('folha',ip+.3,-6)
    pl(mm,g('humb',mm,ed2-mm+.1,0,orgulho=1,selo=pv-mm+.35,x=640),z=(1.,1.10),f=(.55,.45));ev('grilos',mm,-2,dur=2.);ev('carimbo',pv+.38,0)
    # ---- a bateria ----
    ut=a('uns 80')-.10;bt=a('bateria')-.12;sm_=a('sao milhares')-.10
    pl(ed2,cl('eel',57.5),z=(1.0,1.08),f=(.4,.6));ev('fundo',ed2,1,dur=2.1);ev('bolhas',ed2+.2,-9,dur=1.4)
    pl(ut,g('noitinha',ut,sm_-ut+.1,0),at('elado',(0,1),(sm_-ut,6)),g('corpof',ut,sm_-ut+.1,a=.12,b=1.35,c=bt-ut,o=.75),z=(1.0,1.06),f=(.5,.5));ev('contagem',ut+.12,-1,dur=1.2);ev('geladeira',ut+.1,-9);ev('pop',ut+.77,-6);ev('timpano',bt+.02,-4);ev('zumbe',ut+.3,-4,dur=2.2)
    ca=a('cada uma')-.10;ti=a('tiquinho')-.10;ep=a('empilhadas')-.12;ln=a('na')if False else None
    pl(sm_,g('cels',sm_,ca-sm_+.1,0),pop(sm_+.12,'MILHARES',1.5,tam=210,y=560,cor=CR),z=(1.25,1.0),f=(.5,.5));ev('zumbe',sm_,-3,dur=1.5);ev('pop',sm_+.14,-3)
    pl(ca,g('celu',ca,ep-ca+.1,0,z=ti-ca),z=(1.,1.10),f=(.48,.5));ev('pop2',ca+.05,-4);ev('vidrinho',ti+.02,-2)
    lt=a('malanterna')-.02;rc=a('o recorde')-.10;on=lt-ep+.30
    pl(ep,g('lanterna',ep,rc-ep+.1,0,on=on),z=(1.,1.05),f=(.55,.5));[ev('trinco',ep+.22+.26*i,-6) for i in range(4)];ev('clique',ep+on,3);ev('zumbe',ep+on,-8,dur=.8)
    # ---- o recorde é daqui ----
    aq=a('aqui')-.10;nl=a('num lago')-.10;tp=a('tapajos')-.12;v8=a('860')-.10;qt=a('quase')-.10
    pl(rc,g('fundo_sol',rc,aq-rc+.1,0,cor='#2f8a6a',cor2='rgba(255,230,140,.30)'),g('ideia',rc,aq-rc+.1,x=620,y=1020,s=.86,acende=.15),pop(rc+.15,'RECORDE',1.3,tam=190,x=1330,y=480,cor=OURO),g('confete',rc,aq-rc+.1),z=(1.,1.06));ev('plateia',rc,-3,dur=1.1);ev('gongo',rc+.12,-10);ev('pop',rc+.17,-4)
    pl(aq,cl('215919',10.5),z=(1.0,1.14),f=(.5,.55));ev('fundo',aq,-3,dur=1.3);ev('agua',aq,-9,dur=1.3)
    pl(nl,g('mapa2',nl,v8-nl+.1,0,de=[-52,-14],para=[-55.2,-5.2],va=.10,vb=1.15,e0=820,e1=2500,dx=-120,dy=60,paises=[['br','rgba(70,150,90,.9)',.0]],pinos=[dict(em=[-55.0,-2.9],t=max(.9,tp-nl-.1),pino=1,s='RIO TAPAJÓS, PARÁ',dx=430,dy=-120,tam=74,cor=AZ)]),z=(1.,1.05),soco=False);ev('papel',nl,-3);ev('pop',max(nl+.96,tp-.04),-2)
    pl(v8,g('noitinha',v8,qt-v8+.1,0),at('ecara',(0,62),(qt-v8,96),x=-330,y=10,e=1.05),g('faiscas',v8,qt-v8+.1,a=.05,P=[[480,420,200,220],[470,700,180,900],[1010,300,1180,80],[960,690,1130,900],[660,310,700,40]],c=[660,520,560]),g('volts',v8,qt-v8+.1,a=.02,d=.95,x=1400,y=430),z=(1.,1.10),f=(.5,.5),treme=[v8+.95]);ev('choque',v8+.05,2,dur=1.6);ev('contagem',v8,-3,dur=.95);ev('impacto',v8+.96,-8)
    ef=a('e o choque')-.12;q4=a('4 tomadas')if False else None
    pl(qt,g('tomadas',qt,ef-qt+.1,0,q=[.22,.44,.66,.90]),z=(1.,1.04),f=(.5,.5));[ev('trinco',qt+.24+.22*i,-3) for i in range(4)];ev('contagem',qt+1.05,-5,dur=.5)
    rg_=a('registrado')-.12;q4=a('4 tomadas')-.12
    pl(ef,cl('28067',6.9),z=(1.02,1.12),f=(.5,.5),treme=[ef+.05]);ev('trovao',ef+.02,-1)
    pl(ef+1.35,g('rio',ef+1.35,q4-ef-1.25,0),lado(e=.96,x=20,y=60),pop(rg_-.45,'O CHOQUE MAIS FORTE',2.2,tam=130,y=215,cor=OURO,s2='JÁ REGISTRADO NUM ANIMAL',cor2=CR),z=(1.,1.08),f=(.4,.5));ev('bolhas',ef+1.4,-7,dur=1.5);ev('pop',rg_-.43,-3)
    dd=a('dentro de')-.12;ee=a('e ele')-.12;D4=dd-q4
    pl(q4,g('tomadas',q4,dd-q4+.1,0,q=[-2,-2,-2,-2]),z=(1.02,1.16),f=(.5,.36));ev('carimbo',q4+.03,-4)
    pl(dd,g('noitinha',dd,ee-dd+.1,0),at('elado',(0,1),(ee-dd,5)),g('dentrof',dd,ee-dd+.1,q=[.02,.12,.22,.32],arc=.55),z=(1.02,1.16),f=(.5,.48));[ev('boing' if i==3 else 'pop',dd+.04+.10*i,-7) for i in range(4)];ev('choque',dd+.55,-4,dur=.8)
    n1=a('numero')-.10;FIM=round(pal[-1][2]+1.7,2)
    pl(ee,g('rio',ee,FIM-ee+.1,0),at('ecara',(0,50),(FIM-ee,96)),g('raiof',ee+.12,FIM-ee,s='Nº 2',x=1530,y=300),z=(1.02,1.26),f=(.52,.44),treme=[n1+.05]);ev('pop',ee+.14,-2);ev('grave',n1+.05,-3);ev('fundo',ee,-4,dur=1.3)
    return P,G,S,FIM
