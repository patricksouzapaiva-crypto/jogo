"""Decupagem do piloto: cada plano começa numa palavra da narração. planos(pal) -> (planos, graficos, eventos, fim)."""
import hashlib
import difflib,unicodedata,re
def nrm(s):s=unicodedata.normalize('NFD',s.lower());return re.sub(r'[^a-z0-9]','',s)
class Ancora:
    def __init__(o,pal):o.p=[(nrm(w),a,b) for w,a,b in pal];o.i=0
    def __call__(o,frase,fim=False,olha=40):
        """Próxima ocorrência da frase (uma ou mais palavras), na ordem do texto."""
        ws=[nrm(w) for w in frase.split()];m=(0,None)
        for i in range(o.i,min(len(o.p)-len(ws)+1,o.i+olha)):
            r=sum(difflib.SequenceMatcher(None,a,o.p[i+j][0]).ratio() for j,a in enumerate(ws))/len(ws)
            if r>m[0]+.02:m=(r,i)
            if r>=.86:break
        if m[0]<.72:raise SystemExit(f'âncora não achada: {frase} ({m}) perto de {[q[0] for q in o.p[o.i:o.i+12]]}')
        o.i=m[1];q=o.p[m[1]+(len(ws)-1 if fim else 0)];return q[2] if fim else q[1]
OURO,VER,AZ,LAR,CR,TINTA='#f6b93b','#df3f30','#1d6f7d','#f0792b','#fff8e6','#22303f'
def planos(pal):
    a=Ancora(pal);P=[];G=[];S=[];ng=[0]
    def pl(t,*cam,z=(1.,1.05),f=(.5,.5),treme=(),soco=True):P.append(dict(t=t,cam=list(cam),z=z,f=f,treme=list(treme),soco=soco));return P[-1]
    def g(cena,t0,dur,alfa=1,**m):ng[0]+=1;i=cena+'_'+hashlib.md5(repr((round(dur,2),sorted(m.items()),alfa)).encode()).hexdigest()[:8];G.append(dict(id=i,cena=cena,dur=dur,m=m,alfa=alfa));return ('g',i,t0)
    def ev(n,t,db=0,**k):S.append(dict(n=n,t=round(t,3),db=db,**k))
    def cr(t,s):return g('credito',t,3.2,s=s)
    cl=lambda n,t0,v=1.:('clip',n,t0,v)
    # ---- ABERTURA ----
    t0=0.;bi=a('bicho')-.12;pl(t0,cl('216290',1.0),g('pop',.35,3.5,s='ABRIL DE 1998',placa=VER,tam=96,y=880),z=(1.25,1.42),f=(.72,.35))
    dez=a('centimetros',olha=6)-.55;ab=a('abriu')-.10;pl(bi,('placa','tres'),('ator','guarda',[(0,38),(3.5,108)]),g('regua',dez,3.,x=330,y=940),z=(1.0,1.04));ev('pop',dez,-4)
    bu=a('buraco');pl(ab,('placa','lado'),('ator','vidro',[(0,30),(bu-ab-.02,41),(bu-ab+.10,45),(bu-ab+2.6,90)]),g('tanque',ab,4.5,bate=bu-ab),z=(1.10,1.02),f=(.35,.6),treme=[bu]);ev('impacto',bu);ev('vidro',bu,-1);ev('jato',bu+.1,-3,dur=1.5)
    aq=a('aquario',True);so=a('soco');pl(max(aq+.12,so-.75),cl('champion',464.95-(so+.12-max(aq+.12,so-.75))),g('pop',so+.12,2.,s='NO SOCO.',tam=230,y=860,cor=OURO),cr(so-.6,'The Champion, 1915 (domínio público)'),z=(1.12,1.2),f=(.55,.35),treme=[so+.14]);ev('soco',so+.12)
    el=a('ele')-.10;pl(el,g('painel',el,4.,0));ev('carta',el,-6);
    an=a('antes')-.05;co=a('coruja')-.25;pl(min(an,co),cl('93235',4.),g('pop',co+.05,1.6,s='5',placa=VER,tam=120,x=190,y=170),z=(1.5,1.72),f=(.5,.25))
    tr=a('trem')-.15;si=a('silencio')-.15;pl(tr,cl('205346',6.2,1.2),g('shh',si,2.,x=1380,y=330),z=(1.75,1.95),f=(.12,.42));ev('trem',tr,-3,dur=2.);ev('pop',si,-4)
    fa=a('falcoa')-.28;pl(fa,cl('146879',5.2),g('pop',fa+.08,1.6,s='4',placa=VER,tam=120,x=190,y=170),z=(1.55,1.75),f=(.52,.12));ev('falcao',fa+.1,-4)
    pa=a('paraquedista')-.20;pl(pa,cl('safety',64.2),cr(pa,'Safety Last!, 1923 (domínio público)'),z=(1.0,1.10),f=(.4,.4))
    po=a('polvo')-.28;pl(po,cl('1198',31.),g('pop',po+.05,1.6,s='3',placa=VER,tam=120,x=190,y=170),z=(1.75,1.55),f=(.46,.5));ev('bolhas',po,-6,dur=1.2)
    pe=a('peixe')-.20;ca=a('cavalos')-.35;pl(pe,cl('eel',58.7),g('pop',pe+.05,1.6,s='2',placa=VER,tam=120,x=190,y=170),z=(1.05,1.15));pl(ca-.24,cl('3127',4.35),z=(1.4,1.5),f=(.8,.4));ev('trovao',ca-.26,-2);pl(ca,cl('386858',3.2),z=(1.05,1.15));ev('cavalos',ca,-6,dur=1.4)
    pm=a('parece')-.12;pl(pm,cl('safety',186.6),z=(1.12,1.25),f=(.45,.3))
    ma=a('mas aconteceu')-.12;pl(ma,g('fundo_sol',ma,2.,0,cy=760),g('ideia',ma,2.6,acende=.36),z=(1.0,1.05),treme=[ma+.5]);ev('boing',ma+.36,-5)
    # ---- O CASO ----
    ch=a('chegou')-.12;ti=a('tirar')+.05;pl(ch,('placa','tres'),('ator','guarda',[(0,46),(ti-ch,50),(ti-ch+3,108)]),g('aquario',ch,4.),g('pano',ch,4.,puxa=ti-ch),z=(1.0,1.03));ev('tambor',ch,-5,dur=ti-ch);ev('pano',ti,-2)
    gy=a('great')-.10;ing=a('inglaterra');ano=a('de 1998',olha=8)-.45 if any(q[0]=='1998' for q in a.p[a.i:a.i+8]) else a('abril',olha=6);nt=a('num tanque')-.10
    pl(gy,g('mapa',gy,nt-gy+.3,0,cidade=.45,pais=ing-gy,data=ano-gy+.1,fim=max(1.7,ing-gy+.9)),soco=False,z=(1,1.02));ev('papel',gy,-5);ev('alfinete',gy+.66,-2);ev('carimbo',ano+.12,-1)
    pl(nt,cl('30968',1.),z=(1.05,1.14),f=(.6,.6));ev('bolhas',nt+.2,-9,dur=2)
    vi=a('bichinho')-.35;pl(vi,cl('334008',2.),g('pop',a('centimetros')-.45,2.6,s='10 cm',tam=190,y=890),z=(1.30,1.45),f=(.40,.35))
    cm=a('camarao')-.42;pl(cm,cl('216290',5.),z=(1.02,1.12),f=(.6,.4));cv=a('carnaval')-.30;pl(cv,cl('151031',5.2),z=(1.05,1.2),f=(.6,.3));ev('samba',cv,-3,dur=1.6)
    nb=a('no brasil')-.10;ta=a('tamarutaca')-.05;pl(nb,cl('334008',5.6),g('pop',ta,2.6,s='TAMARUTACA',tam=210,y=880,cor=OURO),z=(1.15,1.25),f=(.45,.4));ev('pop',ta,-2)
    ot=a('o tanque dele')-.08;vd=a('vidro');n6=a('milimetros')-.42;ud=a('um dia')-.10
    pl(ot,('placa','tres'),('ator','guarda',[(0,2),(3,40)]),g('aquario',ot,3.),z=(1.02,1.08));pl(vd-.10,g('vidro6',vd-.1,5.,0,n=n6-vd+.1),z=(1.0,1.03));ev('vidrinho',vd+.12,-5);ev('pop',n6,-4)
    en=a('encara')-.15;le=a('levanta')-.10;pl(ud,cl('216290',8.4),z=(2.0,2.15),f=(.80,.18));pl(en,('placa','close'),('ator','encara',[(0,24),(le-en,24+24*(le-en))]),z=(1.02,1.14),f=(.42,.35))
    br=a('bracos',True);bu=a('um buraco',olha=6)-.10;hit=bu-.06;pl(le,('placa','lado'),('ator','vidro',[(0,8),(br-le,30),(hit-le-.10,38),(hit-le,42),(hit-le+.16,45),(hit-le+2.3,92)]),g('tanque',le,7.,bate=hit-le),z=(1.0,1.07),f=(.38,.55),treme=[hit]);ev('couro',le+.2,-3,dur=max(.6,hit-le-.4));ev('impacto',hit,1);ev('vidro',hit,0);ev('jato',hit+.1,-3,dur=3.)
    nv=a('no vidro')-.10;fu=a('os funcionarios')-.10;pl(nv,g('fundo_sol',nv,3.,0,cor='#5cc3c6',cor2='rgba(255,255,255,.28)',cy=640),g('susto',nv,3.),z=(1.0,1.08));
    pl(fu,cl('eel',316.1),cr(fu,'The Electric Eel, anos 1950 (domínio público)'),z=(1.05,1.12),f=(.6,.4));
    sg=a('segundo')-.10;pl(sg,cl('eel',650.3),z=(1.08,1.15),f=(.5,.35));ng_=a('ninguem')-.10;pl(ng_,cl('nosferatu',2226.),cr(ng_,'Nosferatu, 1922 (domínio público)'),z=(1.1,1.25),f=(.62,.3))
    ob=a('o bicho')-.10;re=a('reforcado')-.15;pl(ob,('placa','tres'),('ator','guarda',[(0,46),(1.2,70),(4,108)]),g('aquario',ob,4.5),g('grade',re,3.5),z=(1.0,1.05),treme=[re+.2]);ev('grade',re+.16,0)
    ty=a('tyson')-.08;pl(ty,g('fundo_sol',ty,3.,0,cor='#d8434a',cor2='rgba(255,220,120,.35)',cx=880,cy=600),('ator','campeao',[(0,8),(3,80)]),g('pop',ty+.05,3.,s='TYSON',tam=330,y=880,cor=OURO),z=(1.0,1.07),treme=[ty+.1]);ev('gongo',ty+.05,0)
    og=a('o gerente')-.05;pl(og,cl('eel',498.),z=(1.1,1.2),f=(.5,.35));mo=a('morriam')-.15;pl(mo,cl('nosferatu',2012.5),z=(1.1,1.3),f=(.5,.35))
    tu=a('tubaroes')-.20;pl(tu,cl('6681',4.2),z=(1.05,1.2),f=(.3,.4));ev('grave',tu,-3)
    pt=a('perto')-.10;pl(pt,('placa','close'),('ator','encara',[(0,40),(2,72)]),z=(1.05,1.12),f=(.42,.35));tb=a('tubaroes')-.12;ga=a('gatinhos')-.15;pl(tb,cl('6681',6.0),g('gatop',tb+.12,2.),z=(1.0,1.04),f=(.3,.4));ev('boing',tb+.14,-7);pl(ga,cl('278893',.8),z=(1.1,1.25),f=(.45,.35));ev('miau',ga+.05,-2)
    cq=a('como e que')-.10;pl(cq,('placa','frente'),('ator','inocente',[(0,14),(3,86)]),z=(1.0,1.10),f=(.42,.35))
    em=a('ele nao empurra')-.08;xx=a('empurra')+.10;di=a('dispara')+.10;pl(em,cl('soco',107,.35),g('pop',em+.05,2.,s='EMPURRA',tam=190,y=230,x=960),g('proibido',xx,2.,y=230,R=190),z=(1.0,1.04));ev('buzina',xx,-6)
    # 'Ele dispara': canhão de 1902 e, na palavra, o nosso golpe
    dd=a.p[a.i-1][1]-.08;pl(min(dd,di-.55),cl('soco',138.5-(di-min(dd,di-.55)-.02)*24+7.5,1.),z=(1.15,1.25),f=(.45,.62),treme=[di]);ev('impacto',di,1)
    de=a('dentro do')-.10;se=a('sela')-.25;mu=a('musculo')-.05;tv=a('trava')-.10;sv=a('solta')+.12;oi=a('80') if any(q[0]=='80' for q in a.p[a.i:a.i+14]) else a('oitenta')
    pl(de,g('braco',de,oi-de+1.,0,sela=max(.6,a_mola(pal,de)-de),musculo=mu-de,trava=tv-de,solta=sv-de),z=(1.10,1.0),f=(.38,.45),treme=[sv+.02],soco=False);ev('pop',de+max(.6,a_mola(pal,de)-de),-5);ev('pop',mu,-5);ev('couro',mu+.3,-3,dur=max(.8,tv-mu));ev('trinco',tv+.1,-2);ev('impacto',sv,0)
    gt=a('o golpe')-.10;pl(oi-.12,cl('soco',148,.45),g('km',oi-.05,4.,n=.6),z=(1.12,1.18),f=(.35,.6));ev('pop',oi,-3)
    tm=a('milesimos')-.40;gt=max(gt,tm-.55);qv=a('quando voce')-.08;pl(gt,g('ms',gt,qv-gt+.2,0,n=max(.4,tm-gt),pisca=max(1.,tm-gt+.55)),g('feliz',gt+max(1.,tm-gt+.55)+.55,2.5,x=1490,y=690,s=.5),z=(1.0,1.04));ev('pop',tm,-4);fz=gt+max(1.,tm-gt+.55)+.80;ev('boing',fz,-6);ev('pop',fz+.03,0)
    pi_=a('pisca')-.25;pl(qv,cl('91698',7.1-(pi_-qv)),z=(1.0,1.08));jb=a('ja bateu')-.15;pl(jb,cl('soco',160,.9),z=(1.1,1.0),f=(.35,.6));ol=a('olhando')-.10;pl(ol,('placa','frente'),('ator','inocente',[(0,40),(3.,98)]),z=(1.0,1.45),f=(.42,.22));ev('boing',ol+.3,-9)
    ne=a('numa especie')-.10;fo=a('2',olha=14) if any(q[0].startswith('2') for q in a.p[a.i:a.i+12]) else a('duas mil');sb=a('se voce batesse')-.10
    pl(ne,g('forca',ne,sb-ne+.2,0,n=fo-ne+.5),z=(1.0,1.03));ev('contagem',ne+.1,-6,dur=fo-ne+.35);ev('pop',fo+.5,0)
    mp=a('melhor nem')-.15;pl(sb,cl('steamboat',3494.55-(mp-sb)),cr(sb,'Steamboat Bill, Jr., 1928 (domínio público)'),z=(1.0,1.05),f=(.5,.6),treme=[mp+.1]);ev('desaba',mp-.35,0)
    et=a('e tem mais')-.10;om=a('o martelo')-.10;pl(et,g('fundo_sol',et,3.,0,cor='#f0a24a',cy=640),g('ideia',et,3.,acende=.12),z=(1.0,1.06));ev('boing',et+.13,-6);ev('pop',et+.12,0);pl(om,cl('soco',128,.75),z=(1.12,1.2),f=(.42,.62));
    ae=a('abrem')-.05;qe=a('quando essas')-.05;es=a('estouram')-.05;os_=a('ou seja')-.10
    pl(ae,g('bolhas',ae,os_-ae+.3,0,bate=.32,fecha=es-ae+.12),z=(1.0,1.05),treme=[ae+.34,es+.14],soco=False);ev('soco',ae+.32,-2);ev('bolhas',ae+.45,0,dur=max(.8,es-ae-.4));ev('impacto',es+.12,0)
    sx=a('um soco')-.12;ag=a('a agua da')-.18;pl(os_,cl('soco',139,.8),z=(1.2,1.25),f=(.40,.62));pl(sx-.25,cl('champion',1483.75),z=(1.15,1.25),f=(.45,.4),treme=[sx+.25]);ev('soco',sx+.22);ou=a('outro');pl(ag,cl('lua',447.78-(ou-ag)),cr(ag,'Viagem à Lua, 1902 (domínio público)'),z=(1.25,1.4),f=(.5,.45),treme=[ou+.02]);ev('soco',ou+.02,-1)
    pq=a('e por que')-.05;fe=a('o martelo e feito')-.10;pl(pq,('placa','tres'),('ator','campeao',[(0,56),(3,92)]) if False else ('ator','guarda',[(0,60),(3,108)]),z=(1.25,1.5),f=(.28,.55))
    to=a('camadas')-.05;ra=a('pancada')-.05;ut=a('trem silencioso')-.10;pl(fe,g('camadas',fe,ut-fe+.2,0,abre=max(.3,to-fe),racha=ra-fe),z=(1.0,1.04),treme=[ra]);ev('soco',ra,-3);ev('racha',ra+.15,-4)
    # ---- RESUMO E CINTURÃO ----
    pl(ut,cl('205346',7.6,1.2),g('pop',ut+.05,2.,s='TREM SILENCIOSO',placa=AZ,tam=84,y=900),z=(1.75,1.9),f=(.12,.42));ev('trem',ut,-6,dur=1.2)
    uq=a('queda')-.25;pl(uq,cl('146879',1.6),g('pop',uq+.05,2.,s='QUEDA RECORDE',placa=AZ,tam=84,y=900),z=(1.6,1.8),f=(.42,.12));ev('falcao',uq,-6)
    uf=a('fuga')-.25;pl(uf,cl('1198',41.),g('pop',uf+.05,2.,s='FUGA PERFEITA',placa=AZ,tam=84,y=900),z=(1.7,1.5),f=(.46,.5));ev('bolhas',uf,-8,dur=1.)
    ov=a('860') if any(q[0]=='860' for q in a.p[a.i:a.i+8]) else a('oitocentos');ov-=.10;pl(ov,cl('eel',60.2),g('pop',ov+.05,2.4,s='860 VOLTS',placa=VER,tam=110,y=880),z=(1.05,1.2));ev('trovao',ov,-3)
    eq=a('e quem fica')-.05;pl(eq,cl('champion',1825.6),z=(1.1,1.2),f=(.5,.4));ev('plateia',eq,-6,dur=2.2)
    ct=a('cinturao')-.10;cb=a('cabe na sua')-.60;pl(ct,g('fundo_sol',ct,3.,0,cor='#1d6f7d',cor2='rgba(255,220,120,.30)',cx=880,cy=560),('ator','campeao',[(0,6),(3,78)]),g('cinturao',ct,3.),z=(1.0,1.06));ev('gongo',ct+.1,-3)
    sn=a('so nao coloca')-.10;fm=a('mao',True);fg=max(sn+.9,fm-.10);pl(cb,g('fundo_sol',cb,8.,0,cor='#f7b84b',cx=700,cy=560),g('mao',cb,8.,fuga=fg-cb),('mini','campeao',[(0,8),(2.,56),(2.1,30),(9.,96)],620,770,.42,fg),g('pop',fg,1.5,s='AI!',tam=330,x=1290,y=430,cor=VER,cor2=CR,r=.12),z=(1.0,1.06),treme=[fg]);ev('soco',fg-.03,2)
    ff=fg+.85;pl(ff,g('fundo_sol',ff,3.,0,cor='#5cc3c6',cor2='rgba(255,255,255,.28)',cy=640),g('corre',ff,2.),z=(1.,1.04));[ev('pop',ff+.42+.13*k,-3) for k in range(5)]
    return P,G,S,ff+1.45
def a_mola(pal,de):
    for w,x,y in pal:
        if x>de and nrm(w) in('curva','peca'):return x
    return de+2
