"""Decupagem do bônus, o besouro-bombardeiro. planos(pal) -> (planos, graficos, eventos, fim)."""
import hashlib
from roteiro_corte import Ancora,nrm,OURO,VER,AZ,LAR,CR,TINTA
def planos(pal):
    a=Ancora(pal);P=[];G=[];S=[]
    def pl(t,*cam,z=(1.,1.05),f=(.5,.5),treme=(),soco=True):P.append(dict(t=t,cam=list(cam),z=z,f=f,treme=list(treme),soco=soco));return P[-1]
    def g(cena,t0,dur,alfa=1,**m):i=cena+'_'+hashlib.md5(repr((round(dur,2),sorted(m.items()),alfa)).encode()).hexdigest()[:8];G.append(dict(id=i,cena=cena,dur=dur,m=m,alfa=alfa));return ('g',i,t0)
    def ev(n,t,db=0,**k):S.append(dict(n=n,t=round(t,3),db=db,**k))
    cr=lambda t,s,d=3.2:g('credito',t,d,s=s)
    cl=lambda n,t0,v=1.:('clip',n,t0,v)
    at=lambda n,*k,**o:('ator',n,list(k),o)
    pop=lambda t,s,dur=2.,**m:g('pop',t,dur,s=s,**m)
    foto=lambda n,**o:at(n,(0,1),(9,1),**o)
    SS='Filmagem: Sugiura e Sato, Biology Letters, 2018 (CC BY 4.0)';HH='A Casa dos Maus Espíritos, 1959 (domínio público)';NO='Nosferatu, 1922 (domínio público)'
    # ---- calma ----
    um=a('antes')-.12;tm=a('tem um')-.10;bn=a('bonus')-.12;bi=a('um bicho')-.12
    pl(0,g('fundo_sol',0,tm+.1,0,cor='#8e1f35',cor2='rgba(255,150,130,.16)'),g('pano',0,tm+.1,puxa=99),g('susto',0,tm+.1,x=420,y=1030,s=.74),pop(.06,'CALMA!',1.5,tam=210,x=1390,y=880,cor=OURO),z=(1.,1.07),f=(.45,.5));ev('susto',.05,-3);ev('pop',.10,-3)
    pl(tm,g('fundo_sol',tm,bi-tm+.1,0,cor='#2f8a86',cor2='rgba(255,240,170,.26)'),g('ideia',tm,bi-tm+.1,x=560,y=1030,s=.86,acende=.12),g('confete',tm,bi-tm+.1),pop(bn,'CASO BÔNUS',1.5,placa=VER,tam=150,x=1330,y=480),z=(1.,1.06),f=(.5,.5));ev('gongo',tm+.12,-9);ev('plateia',tm+.05,-3,dur=1.2);ev('pop',bn+.02,-2)
    en=a('engolido vivo')-.10;sa=a('e saiu')-.12;pe=a('por onde')-.10
    pl(bi,cl('397',.4),pop(en,'ENGOLIDO VIVO',1.5,tam=150,y=920,cor=CR),z=(1.05,1.32),f=(.5,.62));ev('fundo',bi,-1,dur=1.8);ev('grave',en,-2)
    pl(sa,cl('hh',43.6),cr(sa,HH,1.9),z=(1.02,1.16),f=(.5,.42),soco=False);ev('timpano',sa+.02,-6)
    es=a('este e')-.10
    pl(pe,g('fundo_sol',pe,es-pe+.1,0,cor='#e2613f'),g('susto',pe,es-pe+.1,x=960,y=1030,s=.84),pop(pe+.12,'POR ONDE ENTROU?!',1.4,tam=140,y=190,cor=OURO),z=(1.,1.07));ev('susto',pe+.04,-1);ev('boing',pe+.12,-6)
    # ---- apresentação ----
    be=a('besouro')-.12;do=a('dois centimetros')-.10;pt=a('um pessimo')-.12
    pl(es,('placa','fb4'),pop(be,'BESOURO-BOMBARDEIRO',1.7,placa=AZ,tam=100,y=945),z=(1.02,1.20),f=(.55,.38));ev('grave',es+.02,-4);ev('patinhas',es+.2,-3,dur=.9);ev('pop',be+.02,-3)
    pl(do,g('reguab',do,pt-do+.1,0),foto('fb5',e=1.28,x=89,y=-40),g('reguaf',do,pt-do+.1,q=.42),z=(1.,1.04),f=(.5,.5));ev('trinco',do+.05,-5);ev('contagem',do+.1,-4,dur=.4);ev('pop',do+.44,-4)
    qd=a('quando')-.10
    pl(pt,('placa','fb3'),pop(pt+.42,'PÉSSIMO TEMPERAMENTO',1.4,tam=112,y=930,cor=CR),z=(1.05,1.36),f=(.58,.50),treme=[pt+.45]);ev('tambor',pt+.42,-4);ev('pop',pt+.44,-5)
    # ---- dispara ----
    ap=a('aponta')-.12;tr=a('traseiro')-.10;di=a('dispara')-.12;ja=a('um jato')-.10
    pl(qd,cl('jatoA',4.55),cr(qd,SS),z=(1.02,1.14),f=(.42,.55));ev('fundo',qd,1,dur=ap-qd);ev('passos',qd+.1,-8,dur=.8)
    pl(ap,cl('jatoB',19.95),pop(tr,'MIRA...',.9,tam=130,x=430,y=200,cor=OURO),z=(1.05,1.22),f=(.60,.45),soco=False);ev('contagem',ap+.1,-2,dur=.8);ev('trinco',tr,-3)
    pl(di,cl('jatoC',21.72,.80),cr(di,SS,1.6),z=(1.02,1.18),f=(.50,.45),treme=[di+.12]);ev('impacto',di+.08,-4);ev('sopro',di+.1,3,dur=1.2)
    cg=a('100 graus')-.12;ag=a('quente como')-.12;sb=a('saindo de')-.12;bz=a('besouro')-.10
    pl(ja,g('besjato',ja,ag-ja+.1,0,termo=1,d=.10,sobe=cg-ja+.1),z=(1.,1.07),f=(.42,.5),treme=[ja+.12,cg+.22]);ev('sopro',ja+.1,2,dur=1.6);ev('contagem',ja+.12,-3,dur=1.2);ev('gongo',cg+.2,-8)
    pl(ag,cl('105688',39.5),pop(ag+.5,'100 °C',1.6,tam=190,x=1480,y=330,cor=VER),z=(1.05,1.22),f=(.36,.46));ev('bolhas',ag,3,dur=2.);ev('pop',ag+.52,-3)
    como=a('e como')-.12
    pl(sb,g('fundo_sol',sb,como-sb+.1,0,cor='#1d6f7d',cor2='rgba(255,240,190,.20)'),foto('fb42',mov=[(0,-1500,-160,1.25),(.24,60,0,1.32),(9,75,0,1.36)]),pop(bz,'DE UM BESOURO!',1.4,tam=150,y=930,cor=OURO),z=(1.,1.06));ev('boing',sb+.10,-3);ev('pop',bz+.02,-4)
    # ---- como não se cozinha ----
    la=a('la dentro')-.12;bo=a('em bolsas')-.12;na=a('na hora')-.12
    pl(como,cl('nosferatu',2228.6),cr(como,NO),z=(1.04,1.20),f=(.5,.34));ev('grilos',como+.3,1,dur=1.8);ev('susto',como+.05,-5)
    ETA=[1000-230,470,560,130,'BOLSA A','#3f9ad8'];ETB=[770,700,560,980,'BOLSA B','#d8487c'];ETC=[1318,470,1420,130,'CÂMARA REFORÇADA','#5d6470']
    pl(la,g('besraio',la,na-la+.1,0,r=.12,et=[ETA+[bo-la],ETB+[bo-la+.28]]),z=(1.,1.09),f=(.42,.5));ev('vidrinho',la+.15,-2);ev('fundo',la,0,dur=2.4);ev('pop',bo+.02,-3);ev('pop',bo+.30,-3);ev('bolhas',la+.4,-6,dur=2.)
    mi=a('se misturam')-.12;ca=a('camara')-.12;ex=a('explodem')-.14;em=a('em alguns')-.12
    pl(na,g('besraio',na,ex-na+.1,0,r=-1,ap=.25,mist=mi-na,et=[ETA+[-1],ETB+[-1],ETC+[ca-na]]),z=(1.12,1.30),f=(.62,.52));ev('espreme',na+.3,-1);ev('gosma',mi,-2);ev('bolhas',mi+.1,1,dur=1.6);ev('pop',ca+.02,-3);ev('trinco',ca+.1,-3)
    pl(ex,g('besraio',ex,em-ex+.1,0,r=-1,ap=0,mist=0,boom=.10,et=[]),z=(1.02,1.16),f=(.62,.52),treme=[ex+.12,ex+.65]);ev('impacto',ex+.09,-2);ev('trem',ex+.1,-2,dur=1.2);ev('sopro',ex+.12,2,dur=1.2)
    # ---- 500 por segundo ----
    q5=a('500')-.12;ps=a('por segundo')-.10;nn=a('isso nao')-.12;me=a('metralhadora')-.14;jo=a('o jovem')-.12
    pl(em,cl('jatoB',22.0,.55),cr(em,SS,1.9),z=(1.05,1.25),f=(.62,.45),soco=False);ev('sopro',em+.1,0,dur=1.4)
    pl(q5,g('pulsos',q5,nn-q5+.1,0,a=.05,b=1.05),z=(1.,1.08),f=(.5,.45),treme=[q5+1.06]);ev('contagem',q5+.05,1,dur=1.0);ev('trem',q5+.1,-5,dur=1.6);ev('tambor',q5+1.05,-3)
    pl(nn,('placa','fb42'),pop(nn+.35,'NÃO É UM INSETO',1.,tam=130,y=930,cor=CR),z=(1.04,1.18),f=(.55,.42));ev('grave',nn+.02,-2);ev('pop',nn+.37,-5)
    pl(me-.15,g('besjato',me-.15,jo-me+.25,0,d=.05),pop(me+.05,'METRALHADORA COM PATAS',1.6,placa=VER,tam=104,y=160),z=(1.02,1.14),f=(.62,.6),treme=[me+.02,me+.35,me+.68,me+1.0]);[ev('baque',me+.02+.16*i,-1-.5*(i%2)) for i in range(7)];ev('sopro',me,1,dur=1.4)
    # ---- Darwin ----
    dw=a('charles')-.10;el_=a('ele achou')-.12;pg=a('e pegou')-.12;cm=a('cada mao')-.12;ai=a('ai apareceu')-.12;se=a('sem mao')-.12
    pl(jo,g('darwin',jo,el_-jo+.1,0,a=99,b=99,fala=0,s=2.25,y=600),pop(dw,'CHARLES DARWIN, JOVEM',1.7,placa=AZ,tam=100,y=950),z=(1.,1.10),f=(.47,.45));ev('grilos',jo,0,dur=2.);ev('pop',dw+.02,-3)
    pl(el_,('placa','fb4'),foto('fb42',mov=[(0,1500,120,1.0),(.9,1500,120,1.0),(1.12,470,120,1.02),(9,460,120,1.04)]),pop(el_+.6,'2 BESOUROS RAROS',1.5,tam=120,y=930,cor=OURO),z=(1.02,1.10),f=(.4,.45));ev('passos',el_+.1,-3,dur=.8);ev('boing',el_+1.0,-6);ev('pop',el_+.62,-4)
    pl(pg,g('darwin',pg,ai-pg+.1,0,a=.06,b=cm-pg),z=(1.02,1.12),f=(.47,.42));ev('pop2',pg+.08,0);ev('pop2',cm+.02,0);ev('patinhas',pg+.2,-3,dur=1.)
    pl(ai,g('darwin',ai,se-ai+.1,0,c=.20),z=(1.0,1.12),f=(.62,.62));ev('patinhas',ai+.2,2,dur=.6);ev('boing',ai+.70,-1)
    fp=a('futuro pai')-.12;co=a('colocou')-.12;um_=a('um besouro')-.10;bc=a('na boca')-.12;lv=a('levou')-.12
    pl(se,g('darwin',se,fp-se+.1,0,c=-9,s=2.6,x=800,y=640,cx=1720),z=(1.0,1.10),f=(.42,.42));ev('grilos',se,1,dur=1.2);ev('contagem',se+.1,-2,dur=1.)
    pl(fp,g('diario2',fp,co-fp+.1,0),z=(1.,1.12),f=(.5,.46));ev('folha',fp,-1);ev('carimbo',fp+.75,-3)
    pl(co,g('darwin',co,lv-co+.1,0,boca=um_-co,oy=.3),z=(1.05,1.24),f=(.48,.44));ev('boing',um_+.12,-3);ev('gosma',bc+.12,0);ev('plateia',bc+.25,-1,dur=1.2)
    cs=a('cuspiu')-.12;ep=a('a especie')-.12;ns=a('ninguem sabe')-.12;li_=a('a licao')-.12;mn=a('menos')-.12
    pl(lv,g('darwin',lv,ep-lv+.1,0,boca=-9,arde=.18,cospe=cs-lv+.02),z=(1.12,1.0),f=(.47,.42),treme=[lv+.2,lv+.9,cs+.04]);ev('impacto',lv+.18,-5);ev('sopro',lv+.2,3,dur=1.7);ev('agua',cs+.05,-1,dur=.7);ev('boing',cs+.25,-4)
    pl(ep,g('especie',ep,li_-ep+.1,0),z=(1.,1.06));ev('papel',ep,-3);ev('carimbo',ep+.66,-1)
    pl(li_,g('fundo_sol',li_,mn-li_+.1,0,cor='#2f8a6a',cor2='rgba(255,230,140,.30)'),g('feliz',li_,mn-li_+.1,x=960,y=1000,s=.86),pop(li_+.5,'LIÇÃO APRENDIDA',1.7,tam=128,y=150,cor=OURO),g('confete',li_,mn-li_+.1),z=(1.,1.06));ev('plateia',li_+.1,0,dur=1.6);ev('pop',li_+.52,-3)
    # ---- os sapos ----
    ja_=a('no japao')-.12;ds=a('dois cientistas')-.12;ob=a('kobe')-.12;of=a('ofereceram')-.12;ft=a('esta filmagem')-.12
    pl(mn,cl('46680',2.0),pop(mn+.45,'MENOS OS SAPOS',1.4,tam=140,y=930,cor=CR),z=(1.35,1.75),f=(.13,.38));ev('grilos',mn,3,dur=1.8);ev('timpano',mn+.42,-3)
    pl(ja_,g('mapa2',ja_,of-ja_+.1,0,de=[60,20],para=[137.2,36.2],va=.0,vb=.95,e0=500,e1=2350,dx=-160,paises=[['jp','rgba(223,63,48,.85)',.35]],pinos=[dict(em=[135.2,34.7],t=max(1.0,ob-ja_),pino=1,s='KOBE, JAPÃO',dx=-420,dy=170,tam=76,cor=AZ)]),z=(1.,1.05),soco=False);ev('papel',ja_,-3);ev('pop',max(ja_+1.02,ob+.02),-2)
    pl(of,g('kobe',of,ft-of+.1,0),z=(1.,1.10),f=(.5,.62));ev('talher',of+.32,-2);ev('patinhas',of+.5,-3,dur=.8)
    os_=a('o sapo olha')-.12;eg=a('engole')-.12;fi=a('fim da')-.12;lg=a('logo depois')-.12
    pl(ft,cl('sapoA',2.95,.75),g('selo',ft+.5,3.,s='FILMAGEM REAL',x=1450,y=130,tam=78),cr(ft,SS),z=(1.02,1.10),f=(.6,.5));ev('camera',ft+.5,-2);ev('fundo',ft,-2,dur=1.6)
    # a língua sai em 4,95 s do vídeo original
    pl(os_,cl('sapoA',4.95-(eg-os_)*.62,.62),cr(os_,SS,1.2),z=(1.06,1.20),f=(.62,.62),soco=False);ev('fundo',os_,1,dur=eg-os_);ev('grave',os_+.02,-4)
    pl(eg,cl('sapoA',4.90,.45),z=(1.15,1.36),f=(.80,.50),treme=[eg+.08]);ev('gosma',eg+.05,2);ev('boing',eg+.12,-4)
    pl(fi,cl('sapoB',7.0,.8),pop(fi+.35,'FIM?',1.2,tam=230,x=430,y=300,cor=CR),z=(1.05,1.30),f=(.55,.35));ev('grilos',fi,3,dur=1.8);ev('pop',fi+.37,-4)
    exp=a('explosao')-.14;dn=a('dentro do')-.12;eu=a('e ele la')-.12
    pl(lg,cl('120232',2.),g('medidor',lg,exp-lg+.1,n=.10,s='SILÊNCIO...',tam=54),z=(1.05,1.16),f=(.42,.5));ev('fundo',lg,0,dur=exp-lg)
    pl(exp,g('sapobum',exp,eu-exp+.1,0,b=.10,bd=dn-exp+1.1,barr=1),z=(1.02,1.22),f=(.5,.66),treme=[exp+.12,exp+.6,dn+.05]);ev('impacto',exp+.09,0);ev('baque',exp+.12,2);ev('trem',exp+.2,-1,dur=1.6);ev('baque',dn+.05,0)
    # ---- 88 minutos ----
    cq=a('de quem')-.12;at_=a('ate que')-.12;oi=a('88')-.12;dp=a('depois')+.55;ol=a('olha quem')-.12
    pl(eu,cl('397',2.6,.8),pop(cq,'NÃO FUI EU.',1.5,tam=140,y=920,cor=OURO),z=(1.02,1.12),f=(.5,.55),soco=False);ev('grilos',eu,5,dur=2.3);ev('pop',cq+.02,-7)
    pl(at_,g('relo88',at_,dp-at_+.1,0,d=max(1.2,oi-at_+.75)),z=(1.,1.08));ev('contagem',at_+.1,2,dur=max(1.2,oi-at_+.75));ev('trinco',at_+.05,-3);ev('gongo',oi+.72,-7)
    pl(dp,cl('vomA',17.9,.95),cr(dp,SS,1.4),z=(1.10,1.35),f=(.56,.62),soco=False);ev('fundo',dp,3,dur=ol-dp);ev('gosma',dp+.6,-3)
    vv=a('vivo')-.12;it=a('inteiro')-.12;ea=a('e andando')-.12;de=a('de cada')-.12
    pl(ol,cl('vomA',18.95,.80),g('selo',ol+.45,3.,s='FILMAGEM REAL',x=1450,y=130,tam=78),z=(1.12,1.30),f=(.66,.70),treme=[ol+.55]);ev('gosma',ol+.10,4);ev('mergulho',ol+.35,-3);ev('plateia',ol+.6,0,dur=1.1)
    pl(vv,cl('vomB',21.6,.8),pop(vv+.02,'VIVO',1.0,tam=190,x=420,y=220,cor='#7be08a'),z=(1.02,1.10),f=(.5,.6));ev('tambor',vv+.02,-3)
    pl(it,cl('vomB',23.3,.8),pop(it+.02,'INTEIRO',1.2,tam=190,x=520,y=220,cor='#7be08a'),z=(1.10,1.20),f=(.5,.6));ev('tambor',it+.02,-3)
    pl(ea,cl('vomB',25.2,1.4),cr(ea,SS,1.),z=(1.02,1.10),f=(.5,.6));ev('patinhas',ea,4,dur=.9);ev('plateia',ea+.1,0,dur=.9)
    qt=a('quatro')-.12;td=a('e todos')-.12;vi=a('vivos')-.12;ud=a('um deles')-.12
    pl(de,g('dezsapos',de,td-de+.1,0,q=qt-de-.1),z=(1.,1.05));[ev('pop2',de+.08+.05*i,-7) for i in range(10)];[ev('gosma',qt-.05+.22*i,-3) for i in range(4)];ev('pop',qt,-4)
    pl(td,g('desfile',td,ud-td+.1,0,s=vi-td),z=(1.,1.07),f=(.5,.6));ev('patinhas',td+.2,3,dur=1.9);ev('plateia',td+.1,-1,dur=1.8);ev('carimbo',vi+.05,0)
    an=a('um ano')-.12;ag2=a('agora sim')-.05
    pl(ud,g('bolo',ud,ag2-ud+.1,0),pop(an-.4,'MAIS DE UM ANO!',1.6,placa=VER,tam=104,x=640,y=330),z=(1.,1.07),f=(.5,.6));ev('plateia',ud+.3,1,dur=1.7);ev('pop',an-.38,-3)
    ee=a('ele')-.12;n1=a('numero um')-.12;FIM=round(pal[-1][2]+1.2,2)
    pl(ag2,g('fundo_sol',ag2,ee-ag2+.1,0,cor='#2f8a86',cor2='rgba(255,240,170,.26)'),g('ideia',ag2,ee-ag2+.1,x=960,y=1030,s=.90,acende=.10),z=(1.,1.06));ev('gongo',ag2+.10,-8);ev('pop2',ag2+.1,-2)
    pl(ee,g('fundo_sol',ee,FIM-ee+.1,0,cor='#5a1226',cor2='rgba(255,150,130,.14)'),g('pano',ee,FIM-ee+.1,puxa=99),z=(1.02,1.30),f=(.5,.46),soco=False);ev('fundo',ee,3,dur=2.2);ev('tambor',n1+.02,0);ev('grave',n1+.05,-2)
    return P,G,S,FIM
