"""Decupagem do encerramento. planos(pal) -> (planos, graficos, eventos, fim)."""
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
    # ator dentro da carta: centro (cx,cy) na tela, ator com centro (ax,ay) no quadro dele
    def na(n,q,cx,cy,ax,ay,e,t0=0.):
        m=lambda t,k,y=0:(t,cx-960-k*(ax-960),cy-540-k*(ay-540)+y,k)
        return at(n,*q,mov=[m(0,e,2000),m(t0,e,2000),m(t0+.01,e*.3),m(t0+.15,e*1.12),m(t0+.24,e)])
    um=a('um desses')-.10;qu=a('qual')-.12;si=a('o silencio')-.08;ve=a('velocidade')-.16;fu=a('fuga')-.14;ch=a('choque')-.12;so=a('o soco')-.12
    pl(0,g('escolhe',0,um+.1,0,pensa=1.3),z=(1.,1.07),f=(.5,.55),soco=False);[ev('pop2',.92+.16*i,-4) for i in range(5)]
    X=[208,584,960,1336,1712];d=si-um
    pl(um,g('cartas',um,d+.1,0),na('pousada',[(0,20),(d,40)],X[0],445,915,480,.40,.30),na('fpousa',[(0,20),(d,60)],X[1],440,940,575,.50,.37),na('pespia',[(0,40),(d,72)],X[2],445,945,565,.36,.44),na('ecara',[(0,10),(d,60)],X[3],445,1140,485,.34,.51),na('campeao',[(0,1),(d,1+24*d)],X[4]+6,450,1015,500,.29,.58),pop(qu,'QUAL SERIA?',1.6,tam=125,x=960,y=975,cor=OURO),z=(1.,1.005),f=(.5,.5));[ev('carta',um+.06+.07*i,-2) for i in range(5)];ev('pop',qu,-3)
    def pd(t,t1,i,s,*cam,y=930,**k):pl(t,g('poder',t,t1-t+.1,0,i=i),*cam,pop(t+.04,s,t1-t,tam=190,y=y,cor=CR),z=(1.0,1.10),**k)
    pd(si,ve,0,'SILÊNCIO',at('voo',(0,1),(ve-si,1+24*(ve-si)),mov=[(0,190,-20,.95),(1,-60,-70,1.12)]));ev('grilos',si,2,dur=.9);ev('pano',si,-12)
    pd(ve,fu,1,'VELOCIDADE',at('fvoa',(0,1),(8,193),ciclo=12,mov=[(0,700,-120,1.1),(.18,40,-60,1.25),(1,-60,-40,1.3)]));ev('jato',ve,-3,dur=.7)
    pd(fu,ch,2,'FUGA',at('pnada',(0,1),(8,193),ciclo=36,mov=[(0,420,60,1.0),(1.,-330,-60,1.3)]));ev('bolhas',fu,1,dur=.7);ev('agua',fu,-4,dur=.7)
    pd(ch,so,3,'CHOQUE',at('ecara',(0,62),(so-ch,80),x=-190,y=-30,e=1.12),g('faiscas',ch,so-ch+.1,a=.10,P=[[560,380,240,190],[600,680,300,860],[1230,260,1420,60],[1190,640,1440,860],[860,270,900,20]],c=[840,470,520]),treme=[ch+.10]);ev('choque',ch+.08,2,dur=.75)
    co=a('conta aqui')-.10;pd(so,co,4,'SOCO',at('guarda',(0,60),(co-so,84),x=0,y=-40,e=1.05),treme=[so+.10]);ev('soco',so+.08,1)
    es=a('e se voce')-.10;mn=a('manda')-.10;ag=a('a gente')-.10;tt=a('ate a')-.12
    pl(co,g('coment',co,es-co+.1,0),z=(1.,1.06),f=(.45,.5));[ev('pop',co+.12+.16*i,-6) for i in range(4)];ev('trinco',co+.22,-9)
    pl(es,g('falta',es,mn-es+.1,0,v=1.75),z=(1.,1.12),f=(.5,.48));ev('carta',es+.05,-1);ev('grave',es+.35,-6);ev('pop2',es+1.75,-3)
    pl(mn,g('nome',mn,ag-mn+.1,0,c=.80),z=(1.,1.05),f=(.5,.46));[ev('clique',mn+.06+.075*i,-5) for i in range(9)];ev('pop',mn+.80,-3)
    pl(ag,g('atras',ag,tt-ag+.1,0,d=tt-ag),z=(1.,1.05),f=(.5,.6));ev('passos',ag,1,dur=1.4)
    FIM=round(pal[-1][2]+3.0,2);S0=.78
    pl(tt,g('treino',tt,FIM-tt+.1,0,soco=S0),pop(tt+.04,'ATÉ A PRÓXIMA!',FIM-tt,tam=100,x=590,y=130,cor=CR),z=(1.,1.04),f=(.5,.6),treme=[tt+S0+.02],soco=False);ev('soco',tt+S0,-6);ev('baque',tt+S0+.52,-10)
    return P,G,S,FIM
