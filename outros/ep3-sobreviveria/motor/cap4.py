"""Caso 4 — O gelo (Anna Bågenholm, 1999). 228,90 a 340,64. Relógio correndo o caso inteiro; sem piada."""
from mais import *
AZG=(120,200,255)
_RM=((240.1,0),(249.3,5),(256.2,10),(257.35,14),(257.6,20),(258.5,28),(258.8,40),(261.5,44),(266.5,72),(267.2,80),(900,80))
def minutos(g):return float(np.interp(g,[a for a,_ in _RM],[b for _,b in _RM]))
def rel(T,g,t0=-9,**k):crono(T.c,minutos(g),9 if t0<-5 else t0,g,**k)
def c4_titulo(T,t,g):# o ponto de luz é um floco; a neve toma a tela
    k=sai(r(t,.0,.35));V['neve'](T,1+t,1,.72,1.10-.04*t,nit=.3);tinge(T,(150,200,255),.55);c=T.c;neveca(c,g,int(130*k)+4,260,120)
    if t<.35:iris(c,W/2,H/2,mix(9,1300,suave(t/.35)),(8,20,40))
    if t<.4:
        R=mix(16,420,sai(t/.4));q=tin(BRA,1-r(t,.2,.4),max(3,R*.09));
        for i in range(6):
            a=i*math.pi/3+t*2;c.drawLine(W/2,H/2,W/2+math.cos(a)*R,H/2+math.sin(a)*R,q)
            for s in(-1,1):b=a+s*.75;x,y=W/2+math.cos(a)*R*.62,H/2+math.sin(a)*R*.62;c.drawLine(x,y,x+math.cos(b)*R*.3,y+math.sin(b)*R*.3,q)
    titulo(T,t-.16,4,'O GELO',cor=BRA,cn=(40,150,240),cn2=(20,70,170),tam=290);vinheta(T.a,.5);abala(T.a,soco(t,.2,.08),*treme(t,.2,16))
som(229.1,'impacto',0)
def c4_noruega(T,t,g):
    real(T,'tromso',t,.5,1,1.04,1.10,2.2);c=T.c;neveca(c,g,50,120,60,a=.6);t>.10 and placa(c,'NORUEGA',470,880,190,t-.12,cor=BRA,rot=-4,sem=5);t>.85 and letreiro(c,'1999',1560,960,230,CIANO,t=t-.88,rot=4)
som(230.0,'placa',0);som(230.75,'estampa',-3)
def c4_esqui(T,t,g):
    m=camera(T,'esqui4',.5,.52,1.04+.10*suave(t/1.6),dx=26-26*t,dz=.10*t);c=T.c;neveca(c,g,40,150,90,a=.7);t>.35 and placa(c,'TRÊS COLEGAS DE HOSPITAL',W/2,960,106,t-.38,cor=CIANO,rot=-2,sem=7);vinheta(T.a,.4);corte(T,t,0,60,.1)
som(232.1,'esqui_',0);som(232.45,'placa',-3)
def c4_esquireal(T,t,g):real(T,'esqui',t,1.2,1,1.05,1.12,1.);neveca(T.c,g,24,150,90,a=.6)
som(233.5,'esqui_',-2)
def c4_tomba(T,t,g):
    k=suave(t/2.5);m=camera(T,'tomba4',mix(.42,.56,k),mix(.42,.56,k),1.10+.10*k,dx=-30+60*k,dy=6*math.sin(t*26)*(1-.4*k),dz=.12*k,rot=-3*k);c=T.c;neveca(c,g,90,420,420,a=.85,rmax=13)
    if t<1.7:placa(c,'ANNA BÅGENHOLM',520,240,120,t-.22,cor=BRA,rot=-3,sem=5)
    vinheta(T.a,.5);corte(T,t,30,90,.12);abala(T.a,1,*treme(t,.9,14,.4))
som(234.55,'esqui_',1);som(234.7,'placa',-3);som(236.2,'baque',-1)
def c4_riacho(T,t,g):real(T,'riachogelo',t,1.,1,1.06,1.16,1.2,cx=.4);tinge(T,(150,200,255),.4)
som(237.0,'gota',-2)
def c4_abre(T,t,g):# o gelo racha em volta dela e ela some
    if t<.86:
        m=camera(T,'esquis4',.52,.62,1.75-.2*t,dx=8*math.sin(t*30),brilho=.9) if False else camera(T,'tomba4',.60,.80,1.7+.12*t,dx=0,brilho=.95);c=T.c;x,y=W/2,H*.66;rachaduras(c,x,y,1300,r(t,.04,.34),sem=5,n=15,achata=.40,cor=(20,50,90),larg_=17);k=sai(r(t,.36,.80));p=oval(x,y,560*k,230*k);c.drawPath(p,tin(ESC,1,22));c.drawPath(p,tin((8,26,54)))
        if t>.36:pedras(c,x,y,t-.36,3,16,430,(214,236,250))
        vinheta(T.a,.5);corte(T,t,90,60,.08);abala(T.a,1,*treme(t,.05,26,.5));return
    u=t-.86;camera(T,'gelo',.5,mix(.40,.55,suave(u/1.2)),1.22-.10*u,dy=-60+70*u,dz=.08*u,brilho=1-.25*u);c=T.c;bolhas(c,g*1.6,34,6,420,a=.8,rmax=22);vinheta(T.a,.8);corte(T,u,90,130,.16)
som(238.0,'gelo_racha',2);som(238.35,'mergulhograve',1);som(238.95,'submerso',0)
def c4_esquis(T,t,g):
    if t<1.68:m=camera(T,'esquis4',.52,.5,1.05+.08*t,dx=10-10*t,dz=.08*t)
    else:u=t-1.68;m=camera(T,'esquis4',.36,.5,1.42+.05*u,dx=-14+10*u,dz=.07*u,dy=3*math.sin(u*9))
    c=T.c;neveca(c,g,60,170,110,a=.75);rel(T,g,t-.2)
    if 0.35<t<1.68:placa(c,'SÓ OS ESQUIS',560,930,130,t-.4,cor=BRA,rot=-3,sem=5)
    if t>3.35:letreiro(c,'SOCORRO!',1480,300,190,AMAR,t=t-3.38,rot=6,treme=3)
    vinheta(T.a,.5);corte(T,t if t<1.68 else t-1.68,0,60,.1)
som(240.2,'splash_',-2);som(240.55,'placa',-3);som(243.5,'estampa',-2);som(241.8,'passos_',-3)
def c4_bolsao(T,t,g):
    b=2.55;m=camera(T,'bolsao4',.5,.5,1.05+.10*suave(t/2.5),dx=14*math.sin(t*.8),dy=6*math.sin(t*1.1),dz=.07*t/2) if t<b else camera(T,'bolsao4',B4[0],B4[1],1.75+.10*(t-b),dx=10*math.sin(t*.8),dy=6*math.sin(t*1.1),dz=.05)
    c=T.c;bolhas(c,g,14,6,120,a=.55,rmax=12);X,Y=m(*B4);s=.5+.5*math.sin(g*2.6);halo(c,X,Y-40,360*(1+.1*s),(190,235,255),.22+.18*s);rel(T,g)
    if 1.05<t<b:placa(c,'UM BOLSÃO DE AR',1340,250,126,t-1.1,cor=CIANO,rot=4,sem=8,alvo=(X+30,Y-20))
    if t>b:letreiro(c,'VIVA.',420,860,220,BRA,t=t-b-.10,rot=-4);t>b+1.05 and letreiro(c,'ACORDADA.',1430,900,200,CIANO,t=t-b-1.1,rot=3)
    vinheta(T.a,.8);corte(T,t if t<b else t-b,90,60,.1)
B4=(.45,.33)
som(244.7,'submerso',-3);som(245.75,'respira_gelo',0);som(247.3,'respira_gelo',-1);som(247.2,'coracao',-2);som(248.3,'coracao',-1);som(245.7,'placa',-5)
def c4_heli(T,t,g):real(T,'heliamarelo',t,1.,1,1.04,1.10,2.6,cy=.35);c=T.c;t>1.0 and placa(c,'BUSCAR UMA CRIANÇA',620,950,106,t-1.05,cor=BRA,rot=-3,sem=5);rel(T,g)
som(249.4,'helice',0);som(250.4,'placa',-3)
def c4_policial(T,t,g):
    m=camera(T,'policial4',.5,.48,1.05+.14*suave(t/2),dx=16-14*t,dz=.08*t);c=T.c;t>.75 and letreiro(c,'DÁ MEIA-VOLTA!',1400,930,160,AMAR,t=t-.78,rot=-4,passo=.016);vinheta(T.a,.55);corte(T,t,0,60,.1);t>1.2 and abala(T.a,1,*treme(t,1.22,14,.3));rel(T,g)
som(252.15,'telefone',-4);som(253.2,'tabua',-1)
def c4_volta(T,t,g):
    k=suave(t/2);m=camera(T,'heli4',.5,.5,1.06+.12*k,dx=-60+110*k,dy=18-30*k,dz=.12*k,rot=-6+8*k);c=T.c;neveca(c,g,90,240,520,a=.8,rmax=11);rel(T,g);x,y=m(*H4);a=min(1,t*3)
    q=skia.Path();R=330;q.addArc(skia.Rect.MakeLTRB(1450-R*.55,250-R*.45,1450+R*.55,250+R*.45),200,-250*sai(r(t,.35,1.0)));t>.35 and (c.drawPath(q,tin(ESC,1,34)),c.drawPath(q,tin(AMAR,1,18)))
    vinheta(T.a,.5);corte(T,t,0,120,.14)
H4=(.56,.2)
som(254.05,'helice',1)
def c4_tempo(T,t,g):# dez, vinte, quarenta: cada vez mais escuro
    J=(.10,1.33,2.55);tp=3.95;j=max([i for i,a in enumerate(J) if t>=a] or [-1]);z=(1.10,1.10,1.28,1.5)[j+1]+.04*t;esc=(1,.95,.72,.50)[j+1]*(1-.35*r(t,tp,tp+1.4));m=camera(T,'gelo' if j<1 else 'bolsao4',.5 if j<1 else B4[0],.5 if j<1 else B4[1],z,dx=10*math.sin(t*.8),dy=5*math.sin(t),brilho=esc);c=T.c
    if t<tp+.3:bolhas(c,g,max(2,16-6*max(0,j)),6,120,a=.5*(1-r(t,tp-.2,tp+.3)),rmax=11)
    if j>=0:
        s=soco(t,J[j],.16,.3);c.save();c.translate(W/2,600);c.scale(s,s);letreiro(c,('10','20','40')[j],0,40,480,(BRA,AMAR,VERM)[j],cor2=((200,240,255),(255,150,0),(170,10,40))[j],t=9,rot=0,fundo=None);c.restore();letreiro(c,'MINUTOS',W/2,820,150,BRA,t=9,rot=0,fundo=None)
    if t>tp:q=lim((t-tp)*1.4);tinge(T,(110,130,190),.5*q)
    vinheta(T.a,.95);j>=0 and abala(T.a,1,*treme(t,J[j],14,.3));corte(T,t,0,60,.1)
    if t>tp+.2:letreiro(T.c,'E ELA PAROU.',W/2,1010,120,CIANO,t=t-tp-.25,rot=0,fundo=None)
for i,a in enumerate((.10,1.33,2.55)):som(256.1+a,'susto_grave' if i==2 else 'impacto',-4+i);som(256.1+a+.45,'coracao',-1-3*i)
def c4_plastico(T,t,g):
    J=(.35,1.0,1.62);j=max([a for a in J if t>=a] or [-9]);m=camera(T,'relogio4',.5,.5,1.06+.05*t,dx=8*math.sin(t),dz=.05*t,brilho=.95);c=T.c;x,y=m(*P4)
    if j>0:u=t-j;rachaduras(c,x,y,190,r(u,0,.1),sem=int(j*9),n=8,achata=1,cor=(230,246,255),larg_=9);flash(T.a,.22*math.exp(-u*14))
    neveca(c,g,50,170,80,a=.6);t>.5 and placa(c,'NÃO QUEBRA',1400,930,140,t-.95,cor=VERM,letra=BRA,rot=-4,sem=6);rel(T,g);vinheta(T.a,.8);abala(T.a,1,*treme(t,j,14,.25));corte(T,t,0,60,.1)
P4=(.47,.72)
for a in(.35,1.0,1.62):som(261.55+a,'pa_plastico',0)
def c4_pa(T,t,g):
    ti=1.28
    m=camera(T,'pa4',.5,mix(.40,.55,entra(r(t,ti-.25,ti))),1.35-.0*t if t<ti else 1.06+.10*suave((t-ti)/1.6),dx=10*math.sin(t),dy=-90*(1-entra(r(t,ti-.3,ti))) if t<ti else 0,dz=.10*max(0,t-ti),brilho=.85 if t<ti else 1.);c=T.c;neveca(c,g,50,170,80,a=.6)
    if t<ti:placa(c,'PÁ DE JARDIM',620,900,140,t-.12,rot=-3,sem=5)
    else:
        x,y=m(.5,.66);pedras(c,x,y,t-ti,4,20,560,(224,242,252));t>2.35 and letreiro(c,'ABRIU!',1480,960,230,t=t-2.38,rot=-5)
    if ti<=t<ti+.12:flash(T.a,.8*(1-(t-ti)/.12))
    rel(T,g);vinheta(T.a,.5);abala(T.a,1,*treme(t,ti,30,.5));corte(T,t,0,60,.1)
som(263.95,'placa',-2);som(265.05,'gelo_racha',3);som(265.05,'metalzinho',2);som(266.15,'splash_',0)
def c4_resgate(T,t,g):
    k=suave(t/3.4);m=camera(T,'resgate4',mix(.40,.58,k),.5,1.12+.06*k,dx=-30+56*k,dy=5*math.sin(t*10),dz=.08*k);c=T.c;neveca(c,g,120,240,420,a=.85,rmax=12);t1=267.15-266.85
    s=soco(t,t1+1.55,.18,.4);c.save();c.translate(330,190);c.scale(s*1.35,s*1.35);crono(c,minutos(g),9,g,0,0,1.,cor=VERM if t>t1+1.5 else CIANO);c.restore()
    vinheta(T.a,.5);corte(T,t,0,60,.1)
som(268.95,'impacto',0);som(266.95,'helice',-2);som(267.1,'passos_',-1)
def c4_sem(T,t,g):# quase preto; um bipe só
    c=T.c;T.fundo((4,10,20));grade_mon(c,(40,90,150),.14);coracao_linha(c,-40,W+40,560,300,t+.0,1500,(),AZG,9)
    if t>.12:letreiro(c,'SEM PULSO.',W/2,420,250,BRA,t=t-.14,rot=0,fundo=None)
    if t>1.35:letreiro(c,'SEM RESPIRAR.',W/2,820,220,AZG,t=t-1.4,rot=0,fundo=None)
    vinheta(T.a,.9)
som(270.45,'baquinho',1);som(271.7,'baquinho',1)
def c4_hospital(T,t,g):real(T,'cirurgia',t,1.2,1,1.05,1.12,2.2,cx=.4)
def c4_termo(T,t,g):
    c=T.c;td=277.55-274.95;tv=278.05-274.95;k=suave(r(t,td-.3,tv+.75));v=mix(36.5,13.7,k);f=k;grad(c,tuple(int(mix(a,b,f)) for a,b in zip((150,40,40),(20,70,140))),tuple(int(mix(a,b,f)) for a,b in zip((50,10,30),(4,14,44))));f>.2 and neveca(c,g,int(110*f),130,50,a=.6*f);o=termo(c,v if t>.2 else mix(12,36.5,sai(t/.2)),560,560,1.12,t+.05)
    s=soco(t,tv+.75,.12,.4);c.save();c.translate(1240,560);c.scale(s,s);letreiro(c,f'{v:.1f}'.replace('.',',')+'°',0,90,400,BRA,cor2=o[2],t=9 if t>.5 else t+.02,rot=-2);c.restore();t>.25 and placa(c,'O NORMAL' if t<td else 'A DELA',1240,250,130,(t-.28) if t<td else t-td,cor=AMAR if t<td else CIANO,rot=-3,sem=6)
    if k>.95:# gelo nas bordas
        for i in range(26):
            a=i/26*6.283;x,y=W/2+math.cos(a)*W*.62,H/2+math.sin(a)*H*.66;L=260*sai(r(t,tv+.6,tv+1.3))*(1+.4*math.sin(i*2.4));c.drawLine(x,y,W/2+math.cos(a)*(W*.62-L),H/2+math.sin(a)*(H*.66-L*.8),tin((200,232,255),.55,16));c.drawLine(x,y,W/2+math.cos(a)*(W*.62-L*.8),H/2+math.sin(a)*(H*.66-L*.62),tin(BRA,.7,6))
    vinheta(T.a,.5);corte(T,t,0,60,.1)
som(275.2,'placa',-3);som(277.6,'desce_frio',0);som(278.8,'gelo_racha',-3)
def _med(T,t,z0,z1,d,bri=1.,dx=12):return camera(T,'medico4',mix(.5,.40,suave(t/d)),.46,mix(z0,z1,suave(t/d)),dx=dx-dx*t/d*1.6,dz=.07*t/d,brilho=bri)
def c4_medico(T,t,g):
    _med(T,t,1.06,1.14,1.2);c=T.c;letreiro(c,'VOCÊ É',1400,420,170,BRA,t=t-.08,rot=-4);letreiro(c,'O MÉDICO',1430,610,210,t=t-.42,rot=-4);vinheta(T.a,.6);corte(T,t,0,60,.1)
som(279.95,'pop',-1);som(280.3,'baquinho',0)
def c4_equipe(T,t,g):
    m=camera(T,'equipe4',.5,.5,1.05+.10*suave(t/2.5),dx=16-12*t,dz=.08*t,brilho=.85);c=T.c;t>.9 and placa(c,'PARADO HÁ 1h30 OU MAIS',W/2,955,120,t-.95,cor=VERM,letra=BRA,rot=-2,sem=8);vinheta(T.a,.6);corte(T,t,0,60,.1)
som(282.0,'placa',-1)
def c4_reta(T,t,g):
    c=T.c;T.fundo((3,14,12));grade_mon(c,(40,140,100),.20);coracao_linha(c,-40,W+40,H/2+20,300,t,900,());t>1.0 and letreiro(c,'LINHA RETA',W/2,900,170,BRA,t=t-1.05,rot=0,fundo=None);vinheta(T.a,.8);corte(T,t,0,60,.1)
som(283.62,'bip',2);som(284.6,'baquinho',-1)
def _fA4(T,m):cinza(T,.75,.62)
def _fB4(T,m):
    c=T.c;u=_fB4.g;halo(c,*m(.5,.6),700,(255,150,60),.22+.08*math.sin(u*4))
_fB4.g=0
A4=dict(n='equipe4',cx=.5,fx=_fA4,rot='ACABOU',tl=.85,x=960,tam=170,t2=130);B4_=dict(n='maquina4',cx=.5,fx=_fB4,rot='CONTINUA',tl=3.35,t2=130)
def _pul4(T,n,g):
    c=T.c;y=700;coracao_linha(c,-40,W+40,y,200,9,2000,(),(150,235,190),6)
def c4_opcoes(T,t,g):_fB4.g=g;opcoes(T,t,g,A4,B4_,288.42-285.95,290.18-285.95)
som(286.0,'selo',0);som(286.85,'placa',-2);som(288.45,'selo',1);som(289.35,'placa',-2);som(289.8,'estampa',-3)
for i in range(5):som(290.18+i,'tique',2)
def c4_certa(T,t,g):_fB4.g=g;certa(T,t,g,A4,B4_,-1,tv=.10,txt='CONTINUA!')
som(295.12,'impacto',-3);som(295.5,'certo',0)
def c4_regra(T,t,g):
    b=298.62-296.3;m=_med(T,t,1.04,1.10,b,.9) if t<b else camera(T,'medico4',.36,.36,1.65+.10*(t-b),dx=8*math.sin(t),dz=.05);c=T.c
    if t<b:t>.75 and placa(c,'PARECIA MORTA',1370,560,130,t-.8,cor=(190,200,220),rot=-4,sem=6)
    else:t>b+1.05 and placa(c,'REGRA DE LUGAR FRIO',1300,900,120,t-b-1.1,cor=CIANO,rot=-3,sem=7)
    vinheta(T.a,.6);corte(T,t if t<b else t-b,0,60,.1)
som(297.15,'placa',-3);som(299.75,'placa',-2)
def c4_aquece(T,t,g):# a regra em duas batidas
    c=T.c;b=1.15;quente=t<b;grad(c,(236,120,30) if quente else (30,90,170),(120,30,20) if quente else (6,18,50),True);raios(c,W/2,H/2,18,BRA,.07,g*.06)
    if quente:
        k=elast(t-.05,2.4,7);letreiro(c,'PRIMEIRO',W/2,330,170,BRA,t=t,rot=-3);letreiro(c,'AQUECE.',W/2,760,400,AMAR,cor2=(255,120,0),t=t-.42,rot=-3)
    else:letreiro(c,'DEPOIS',W/2,330,170,BRA,t=t-b,rot=3);letreiro(c,'DECIDE.',W/2,760,400,CIANO,cor2=(40,150,240),t=t-b-.5,rot=3)
    vinheta(T.a,.5);corte(T,t if quente else t-b,0,70,.1);abala(T.a,1,*(treme(t,.45,14,.3) if quente else treme(t,b+.52,14,.3)))
som(301.5,'impacto',-2);som(302.7,'impacto',-1)
def c4_maquina(T,t,g):
    k=suave(t/4);m=camera(T,'maquina4',mix(.40,.60,k),.5,1.14+.06*k,dx=-24+48*k,dz=.07*k);c=T.c;v=mix(13.7,36,suave(r(t,1.6,3.9)));halo(c,W/2,H*.6,1000,(255,130,40),.10+.16*r(t,1.5,3.8))
    for i,(x,y) in enumerate(R4):# as bombas giram
        X,Y=m(x,y);a=g*150;R=150
        for q in(0,180):c.drawArc(skia.Rect.MakeLTRB(X-R,Y-R,X+R,Y+R),a+q+i*40,64,False,tin(ESC,.8,20));c.drawArc(skia.Rect.MakeLTRB(X-R,Y-R,X+R,Y+R),a+q+i*40,64,False,tin((255,190,90),1,9))
    termo(c,v,250,560,.86,t+.2);letreiro(c,f'{v:.0f}°',520,420,190,BRA,cor2=(255,200,120),t=9,rot=-3) if t>1.4 else None
    vinheta(T.a,.55);corte(T,t,0,60,.1)
R4=((.265,.475),(.735,.475))
som(303.9,'bomba',0);som(305.6,'aquece_',0)
def c4_cem(T,t,g):# mais de cem pessoas se revezando
    c=T.c;palco(T,g,'azul');n=int(104*suave(r(t,.05,1.35)));i=0
    for l in range(8):
        for q in range(13):
            if i<n:x=130+q*138+(69 if l%2 else 0);bonequinho(c,x,300+l*112,.86,cor=(80,210,170) if (i*7)%3 else (120,230,250),t=t-.05-i/104*1.25);i+=1
    s=soco(t,1.4,.14,.35);c.save();c.translate(W/2,620);c.scale(s,s);letreiro(c,f'+{min(100,n)}' if n>=100 else str(n),0,60,420,AMAR,t=9 if t>.1 else t,rot=-4);c.restore();letreiro(c,'PESSOAS',W/2,900,190,BRA,t=t-.5,rot=-3);vinheta(T.a,.4);corte(T,t,0,60,.1)
for i in range(8):som(307.95+i*.15,'pop',-7+i*.4)
som(309.2,'impacto',-3)
def c4_hora(T,t,g):
    m=camera(T,'equipe4',mix(.5,.84,suave(r(t,.9,3.2))),mix(.5,.40,suave(r(t,.9,3.2))),mix(1.05,1.75,suave(r(t,.9,3.2))),dx=10*math.sin(t*.6),dz=.05*t/3,brilho=.9);c=T.c;t>.55 and placa(c,'22h15',500,300,210,t-.6,cor=BRA,rot=-4,sem=5);vinheta(T.a,.6);corte(T,t,0,60,.1)
som(310.6,'placa',0);som(310.9,'tique',2);som(311.4,'tique',1);som(311.9,'tique',0)
TB4=315.92-313.35
def c4_bate(T,t,g):# espera... e bate
    c=T.c;u=t-TB4
    if u<0:T.fundo((3,12,12));grade_mon(c,(40,140,100),.18);coracao_linha(c,-40,W+40,H/2+20,300,9,900,());hx=((t*620)%(W+200))-100;halo(c,hx,H/2+20,90,(90,255,140),.8);vinheta(T.a,.9);abala(T.a,1+.05*t/TB4);return
    if u<.62:
        T.fundo((3,20,14));grade_mon(c,(60,190,130),.28);xb=W/2;p=skia.Path();n=240;k=sai(r(u,0,.10));[(p.moveTo if i==0 else p.lineTo)(i*W/n,H/2+20-_qrs_((i/n-.5)*2.2+.40)*430*k) for i in range(n+1)];q=tin((90,255,140),.7,40);q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,18));c.drawPath(p,q);c.drawPath(p,tin((90,255,140),1,18));c.drawPath(p,tin(BRA,1,7));u<.12 and flash(T.a,.8*(1-u/.12));abala(T.a,soco(u,0,.10,.4),*treme(u,0,20,.4));vinheta(T.a,.6);return
    m=camera(T,'equipe4',.5,.45,1.16-.06*(u-.62),dz=.08,brilho=1.08);c=T.c;halo(c,W/2,H*.4,1400,(255,220,140),.28);raios(c,W/2,H*.42,20,(255,240,190),.16,g*.1);letreiro(c,'BATEU!',W/2,900,300,AMAR,t=u-.60,rot=-4);vinheta(T.a,.35);pisca_(T,u-.62,.7,.12)
from mais import _qrs as _qrs_
som(315.92,'bip',5);som(315.94,'coracao',4);som(316.55,'certo',0);som(316.55,'impacto',-3)
def c4_cerebro(T,t,g):
    b=321.62-317.2;c=T.c
    if t<b:
        m=camera(T,'cerebro4',.5,.5,1.05+.12*suave(t/4.4),dx=16*math.sin(t*.6),dz=.09*t/4);c=T.c;neveca(c,g,70,90,30,a=.75);s=.5+.5*math.sin(g*2);halo(c,*m(.5,.5),620,(120,200,255),.16+.12*s);t<2.1 and t>.25 and placa(c,'PAROU O CORAÇÃO',560,230,116,t-.3,cor=VERM,letra=BRA,rot=-3,sem=5);t>2.35 and placa(c,'PROTEGEU O CÉREBRO',1290,930,126,t-2.4,cor=CIANO,rot=-3,sem=7)
        vinheta(T.a,.5);corte(T,t,0,60,.1);return
    u=t-b;m=camera(T,'cerebro4',.62,.5,1.12,dx=10*math.sin(t*.6),brilho=.72);neveca(c,g,50,90,30,a=.6);q=skia.Rect.MakeLTRB(180,330,300,900);k=suave(r(u,.9,2.5));f=mix(1.,.10,k);ficha(c,q.makeOutset(16,16),(16,30,60),BRA,36);h=570*f;c.save();rr=skia.Path();rr.addRoundRect(q,24,24);c.clipPath(rr,True);c.drawRect(skia.Rect.MakeLTRB(180,900-h,300,900),tin(tuple(int(mix(a,b_,k)) for a,b_ in zip((255,90,80),(80,190,255)))));c.drawRect(skia.Rect.MakeLTRB(194,900-h,216,900),tin(BRA,.4));c.restore();placa(c,'OXIGÊNIO QUE ELE PEDE',760,230,104,u-.12,cor=BRA,rot=-2,sem=6);letreiro(c,f'{int(round(f*100))}%' if False else ('MUITO' if k<.35 else 'POUCO' if k<.85 else 'QUASE NADA'),760,660,190,AMAR if k<.35 else CIANO,t=u-.35,rot=-3);vinheta(T.a,.5);corte(T,u,0,60,.1)
som(317.6,'placa',-3);som(319.7,'placa',-2);som(321.85,'placa',-4);som(322.6,'desce_frio',-3)
def c4_acorda(T,t,g):
    b=329.38-325.3;c=T.c
    if t<b:
        k=1-sai(r(t,.0,.55));m=camera(T,'acorda4',A4C[0],A4C[1],1.30-.10*suave(t/3),dx=12-8*t,dz=.05*t/3);c=T.c;motas(c,g,30);folhinha(c,str(max(1,min(10,1+int(t*14)))),1600,330,1.0,t+.1,sub='DIAS',rot=5);t>2.1 and placa(c,'NADA SE MEXIA',1450,930,126,t-2.15,cor=VERM,letra=BRA,rot=-3,sem=5);palpebras(c,k)
    else:u=t-b;k=suave(r(u,.7,1.5));m=camera(T,'acorda4',mix(.5,.62,k),.5,1.05+.12*k,dx=10-8*u,dz=.07*u);c=T.c;motas(c,g,30);t>b+.35 and letreiro(c,'COM RAIVA!',430,930,170,VERM,cor2=(170,10,40),t=u-.38,rot=-5);u>1.35 and placa(c,'QUEM SALVOU',1480,930,110,u-1.4,cor=CIANO,rot=3,sem=8)
    vinheta(T.a,.45);corte(T,t if t<b else t-b,0,60,.1)
A4C=(.40,.5)
for i in range(9):som(325.4+i*.072,'papel',-9)
som(327.5,'placa',-3);som(329.75,'estampa',-3);som(330.8,'placa',-3)
def c4_passos(T,t,g):
    m=camera(T,'passos4',.5,.5,1.04+.12*suave(t/2),dx=18-16*t,dy=4*abs(math.sin(t*5)),dz=.09*t);c=T.c;motas(c,g,44,(255,230,170),a=.8);vinheta(T.a,.35);corte(T,t,0,60,.1);t>.5 and placa(c,'PASSO A PASSO',480,940,120,t-.55,cor=(110,230,140),rot=-3,sem=6)
som(332.6,'passos_',0);som(332.95,'placa',-3)
def c4_abraco(T,t,g):
    m=camera(T,'abraco4',.5,.46,1.06+.12*suave(t/2),dx=14-13*t,dz=.08*t);c=T.c;halo(c,W*.7,H*.2,900,(255,210,120),.22);motas(c,g,40,(255,225,150),a=.8);t>.55 and letreiro(c,'DESCULPA.',W/2,985,170,BRA,t=t-.6,rot=-2);vinheta(T.a,.35);corte(T,t,0,60,.1)
def c4_onde(T,t,g):real(T,'lofoten',t,1.,1,1.05,1.12,1.4);letreiro(T.c,'SABE ONDE?',W/2,960,190,t=t-.15,rot=-3)
som(336.5,'pop',0)
def c4_volta2(T,t,g):
    m=camera(T,'volta4',.5,.45,1.04+.16*suave(t/1.9),dx=14-14*t,dy=4*abs(math.sin(t*5)),dz=.12*t);c=T.c;halo(c,*m(.5,.3),760,(255,240,200),.20);t>.25 and placa(c,'NO MESMO HOSPITAL',W/2,960,130,t-.28,cor=CIANO,rot=-2,sem=7);vinheta(T.a,.4);corte(T,t,0,60,.1)
som(337.75,'festa',-3);som(338.0,'placa',-2)
def c4_ponte(T,t,g):# a linha do coração vira o horizonte do mar
    c=T.c;k=suave(r(t,.35,1.05));grad(c,tuple(int(mix(a,b,k)) for a,b in zip((3,16,14),(40,120,190))),tuple(int(mix(a,b,k)) for a,b in zip((3,16,14),(170,220,245))));(1-k)>.02 and grade_mon(c,(40,140,100),.2*(1-k));y=H/2+20;p=skia.Path();n=240
    for i in range(n+1):
        x=i*W/n;u=(x/W-(t*1.7-.5))*2.6;v=_qrs_(u+.4)*330*(1-r(t,.5,.8));wv=(14*math.sin(x*.011+t*4)+7*math.sin(x*.023-t*3))*k;(p.moveTo if i==0 else p.lineTo)(x,y-v+wv)
    a=skia.Path(p);a.lineTo(W+20,H+20);a.lineTo(-20,H+20);a.close();c.drawPath(a,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,y),P2(0,H)],[skia.Color(20,120,170,int(255*k)),skia.Color(4,30,80,int(255*k))])));co=tuple(int(mix(i_,j,k)) for i_,j in zip((90,255,140),(255,255,255)));q=tin(co,.6,34);q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,16));c.drawPath(p,q);c.drawPath(p,tin(co,1,12));vinheta(T.a,.5)
som(339.75,'coracao',0);som(339.75,'bip',1);som(340.2,'mar_',0)
CENAS4=[(228.90,c4_titulo),(229.85,c4_noruega),(231.98,c4_esqui),(233.45,c4_esquireal),(234.38,c4_tomba),(236.93,c4_riacho),(237.95,c4_abre),(240.10,c4_esquis),(244.55,c4_bolsao),(249.3,c4_heli),(251.95,c4_policial),(254.0,c4_volta),(256.1,c4_tempo),(261.55,c4_plastico),(263.77,c4_pa),(266.85,c4_resgate),(270.32,c4_sem),(272.85,c4_hospital),(274.95,c4_termo),(279.82,c4_medico),(281.02,c4_equipe),(283.45,c4_reta),(285.95,c4_opcoes),(295.08,c4_certa),(296.3,c4_regra),(301.02,c4_aquece),(303.77,c4_maquina),(307.8,c4_cem),(309.95,c4_hora),(313.35,c4_bate),(317.2,c4_cerebro),(325.3,c4_acorda),(332.38,c4_passos),(334.45,c4_abraco),(336.32,c4_onde),(337.65,c4_volta2),(339.55,c4_ponte)]
