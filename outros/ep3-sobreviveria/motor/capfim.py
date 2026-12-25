"""Final. 745,70 a 785,08."""
from mais import *
from mais import _varal,_VX
_LIN=((745.72,'6','VEM COMIGO NA VIAGEM',(60,190,110)),(750.45,'3 a 5','VOLTA MANCANDO',(250,176,30)),(753.0,'1 ou 2','SÓ COM UM ADULTO',(250,120,40)),(755.2,'0','FICA EM CASA',(230,50,60)))
def f_placar(T,t,g):# a tabela das lâmpadas
    c=T.c;palco(T,g,'roxo')
    for i,(q,n,tx,co) in enumerate(_LIN):
        u=g-747.05-i*.12
        if u<=0:continue
        k=sai(u/.28);y=250+i*200;x=mix(-1700,0,k);at=(i==max(j for j,a in enumerate(_LIN) if g>a[0]));c.save();c.translate(W/2+x,y);e=1.04 if at else .97;c.scale(e,e);R=skia.Rect.MakeLTRB(-860,-84,860,84);c.drawRoundRect(R.makeOffset(10,14),36,36,tin(ESC,.6));c.drawRoundRect(R.makeOutset(10,10),44,44,tin(ESC));c.drawRoundRect(R,34,34,tin(co if at else tuple(int(v*.6) for v in co)));ac=(6,4,2,0)[i]
        for j in range(6):lampada(c,-770+j*92,-14,.33,1 if j<ac else 0,rot=4*math.sin(g*2+j),t=g,raio=False)
        letreiro(c,n,-120,40,120,BRA,t=9,rot=0,fundo=None);letreiro(c,tx,410,34,92 if len(tx)<17 else 80,AMAR if at else BRA,t=9,rot=0,fundo=None);c.restore()
    t<1.4 and letreiro(c,'QUANTAS SOBRARAM?',W/2,560,200,t=t-.1,rot=-3,some=r(t,1.2,1.4));vinheta(T.a,.45);corte(T,t,0,60,.1)
som(745.85,'pop',0)
som(747.1,'placa',0)
for q in(750.5,753.05,755.25):som(q,'baquinho',0)
def f_janela(T,t,g):# em casa, e a janela bate: lembra do primeiro caso
    c=T.c;grad(c,(40,60,120),(20,24,60));tf_=.62
    for i in range(40):rg=np.random.default_rng(i);x=rg.uniform(0,W);y=((rg.uniform(0,H)+g*1500)%(H+80))-40;t<tf_+.3 and c.drawLine(x,y,x-14,y+60,tin((190,214,255),.5,4))
    raio_t(c,t-.1,1200,-40,1050,560,21,24,.6);clarao(T,t-.1,.5,.4);k=entra(r(t,tf_-.25,tf_));L,Rr,Tt,Bt=420,1500,90,800
    wall=skia.Path();wall.addRect(skia.Rect.MakeLTRB(-20,-20,W+20,H+20));wall.addRect(skia.Rect.MakeLTRB(L,Tt,Rr,Bt));wall.setFillType(skia.PathFillType.kEvenOdd);c.drawPath(wall,tin((196,120,90)));c.drawRect(skia.Rect.MakeLTRB(L-20,Tt-20,Rr+20,Bt+20),tin(ESC,1,60));c.drawRect(skia.Rect.MakeLTRB(L-20,Tt-20,Rr+20,Bt+20),tin((250,240,220),1,36))
    pw=(Rr-L)/2*k;[ (c.drawRect(q,tin((120,190,230),.55)),c.drawRect(q,tin(ESC,1,34)),c.drawRect(q,tin((250,240,220),1,18))) for q in(skia.Rect.MakeLTRB(L,Tt,L+pw,Bt),skia.Rect.MakeLTRB(Rr-pw,Tt,Rr,Bt)) if pw>20];c.drawRect(skia.Rect.MakeLTRB(L-80,Bt+20,Rr+80,Bt+76),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(L-70,Bt+28,Rr+70,Bt+66),tin((250,240,220)))
    P=ator('jan',3,[(0,dict(NEUTRO,te='aberta',td='aberta',mex=-190,mey=-60,mer=-50,cote=.4,mdx=190,mdy=-60,mdr=50,cotd=-.4,abe=1.4,abd=1.4,luz=.3)),(tf_,dict(mex=-70,mey=-60,mer=10,mdx=70,mdy=-60,mdr=-10,abe=.12,abd=.12,cy=18)),(tf_+.55,dict(abe=1,abd=1,vira=.4,ox=.7,crot=8))],[(tf_,'cy',150)],semente=70,pisca=False);desenha(c,P(t),960,1090,.86);vinheta(T.a,.45);corte(T,t,0,60,.1);abala(T.a,1,*treme(t,tf_,20,.4))
som(757.0,'trovao_longe',-3);som(757.45,'tabua',4)
def f_repara(T,t,g):fala(T,t,g,'azul','repara',[(0,dict(NEUTRO,te='punho',mex=-100,mey=60,mer=60,cote=.6,td='aponta',mdx=120,mdy=-150,mdr=0,cotd=-.4,crot=6,luz=.9,lampy=-20))],[(0,'y',-200)],e=1.0,linhas=(('REPARA',420,430,210,t_a,.1,-5),),sem=71,dur=3)
t_a=AMAR
som(759.3,'pop',-1);som(759.5,'lampada',-2)
def _gente(T,t,img,cx,cy,z,tx,cor,q0=.35):
    m=camera(T,img,cx,cy,z+.10*suave(t/1.6),dx=14-12*t,dz=.09*t);c=T.c;motas(c,t,24,(255,236,190),a=.6);placa(c,tx,W/2,950,140,t-q0,cor=cor,rot=-2,sem=6);vinheta(T.a,.45);corte(T,t,0,60,.1)
def f_amigos(T,t,g):_gente(T,t,'esquis4',.42,.5,1.12,'DOIS AMIGOS',CIANO)
def f_casal(T,t,g):_gente(T,t,'praia3',.72,.5,1.35,'UM CASAL',AMAR)
def f_homens(T,t,g):_gente(T,t,'homens2',.62,.45,1.15,'UNS HOMENS',(110,220,120))
def f_mao(T,t,g):_gente(T,t,'aperto',.5,.5,1.08,'UMA MÃO',(90,220,200),.55)
for a in(761.95,764.05,766.45,768.45):som(a,'placa',-1)
def f_maos(T,t,g):# quatro mãos vêm de fora e se encontram no centro
    c=T.c;ta=771.15-769.4;q=773.55-769.4;grad(c,(40,24,90),(12,8,34),True);k=suave(r(t,.1,ta+.35));raios(c,W/2,H/2,22,AMAR,.10+.18*r(t,ta,ta+1),g*.08,1900,200);halo(c,W/2,H/2,300+520*k,(255,226,150),.30+.35*k)
    for i,(cor,man) in enumerate((((236,190,156),(40,120,190)),((150,98,66),(230,130,50)),((244,206,172),(60,160,80)),((112,74,52),(40,170,160)))):
        an=math.radians((215,325,35,145)[i]);R=mix(mix(1300,640,sai(r(t,.05,.55))),150,suave(r(t,ta-.35,ta+.3)))+6*math.sin(g*2+i);c.save();c.translate(W/2+math.cos(an)*R*1.25,H/2+math.sin(an)*R*.92);c.rotate(math.degrees(an)-90);_mao(c,cor,man);c.restore()
    if t<ta:letreiro(c,'ELES RESISTIRAM.',W/2,1000,150,BRA,t=t-.2,rot=0,some=r(t,ta-.25,ta))
    else:letreiro(c,'SEMPRE TEVE ALGUÉM',W/2,180,150,AMAR,t=t-ta-.05,rot=-2);t>772.6-769.4 and letreiro(c,'QUE NÃO DESISTIU',W/2,985,170,BRA,t=t-(772.6-769.4),rot=-2)
    vinheta(T.a,.5);corte(T,t,0,60,.1)
def _mao(c,cor,manga):
    """mão aberta vista de cima, dedos para cima (-y), punho em baixo; manga colorida"""
    d=[grosso(seg((-62,-30),(-78,-150)),44),grosso(seg((-22,-40),(-28,-190)),46),grosso(seg((22,-40),(24,-184)),46),grosso(seg((62,-26),(74,-140)),42),grosso(seg((76,60),(140,-20)),46)];pa=skia.Path();pa.addRoundRect(skia.Rect.MakeLTRB(-88,-70,88,110),54,54);br=skia.Path();br.addRect(skia.Rect.MakeLTRB(-58,60,58,1100));u=une(pa,br,*d);c.drawPath(u,tin(ESC,1,24));c.drawPath(u,tin(cor));s=skia.Path();s.addRoundRect(skia.Rect.MakeLTRB(-84,190,84,1100),20,20);c.drawPath(s,tin(ESC,1,24));c.drawPath(s,tin(manga));c.drawRect(skia.Rect.MakeLTRB(-84,190,84,226),tin(BRA,.35));c.drawLine(-40,30,40,14,tin(ESC,.35,7));c.drawLine(-34,62,30,54,tin(ESC,.3,6))
som(769.7,'baquinho',-2);som(771.4,'certo',-2)
def f_quantas(T,t,g):# zero lâmpadas: a da cabeça também apaga; uma mão de fora acende
    tz=1.35;tc=2.9;palco(T,g,'azul');c=T.c;v=0 if t<tc else 1;luz=[max(0,1-r(t,.35+i*.15,.40+i*.15)) if t<tc else r(t,tc+.12+i*.08,tc+.2+i*.08) for i in range(6)];_varal(c,t,g,luz[::-1] if t<tc else luz,ys=250);L=1 if t<tz else (.0 if t<tc else 1)
    P=ator('zero',6,[(0,dict(NEUTRO,te='aberta',td='aberta',mex=-150,mey=0,mer=-40,cote=.4,mdx=150,mdy=0,mdr=40,cotd=-.4,luz=1)),(tz,dict(luz=0,cy=26,abe=.5,abd=.5,se=12,sd=12,casq=-.4,crot=-7,te='punho',td='punho',mex=-60,mey=130,mer=188,mdx=60,mdy=130,mdr=172)),(tc,dict(luz=1,lampy=-60,cy=0,abe=1.2,abd=1.2,se=-16,sd=-16,casq=.8,crot=0,te='joia',mex=-150,mey=-50,mer=-10,cote=.4,td='joia',mdx=150,mdy=-50,mdr=10,cotd=-.4))],[(tz,'cy',120),(tc,'y',-420)],semente=72,pisca=False);desenha(c,P(t),950,1040,.82)
    if tc-.85<t<tc+.7:# a mão amiga
        k=sai(r(t,tc-.85,tc-.1))*(1-entra(r(t,tc+.25,tc+.7)));x,y=mix(2300,1170,k),mix(260,490,k);c.save();c.translate(x,y);c.rotate(-72);c.scale(.62,.62);_mao(c,(236,190,156),(100,50,190));c.restore()
    if t<tz:letreiro(c,'QUANTAS VIDAS?',W/2-0,960,150,t=t-.15,rot=-2) if False else None
    t<tc and t>.2 and letreiro(c,'QUANTAS SOBRARAM?',400,780,92,AMAR,t=t-.25,rot=-6);t>776.7-773.55 and letreiro(c,'QUAL TE DERRUBOU?',1540,780,92,CIANO,t=t-(776.7-773.55),rot=5)
    vinheta(T.a,.45);corte(T,t,0,60,.1)
for i in range(6):som(773.9+i*.15,'queima',-9)
som(774.95,'baquinho',1);som(776.45,'lampada',1);som(776.5,'pop',0)
def f_tchau(T,t,g):# até a próxima; tudo assenta com o acorde
    palco(T,g,'roxo');c=T.c;_varal(c,9,g,[1]*6,ys=230);P=ator('ate',7.2,[(0,dict(NEUTRO,te='punho',mex=-88,mey=112,mer=60,cote=.7,td='tchau' if False else 'aberta',mdx=165,mdy=-120,mdr=20,cotd=-.4,luz=1,lampy=-40,crot=5)),(.45,dict(mdr=-14)),(.8,dict(mdr=22)),(1.15,dict(mdr=-14)),(1.5,dict(mdr=10)),(2.1,dict(td='aponta',mdx=135,mdy=-150,mdr=4,pisca=1,crot=8,lampy=-70))],[(0,'y',-240),(2.1,'y',-200)],semente=73,pisca=False);desenha(c,P(t),620,1040,.92)
    letreiro(c,'ATÉ A PRÓXIMA!',1360,600,160,t=t-.1,rot=-3);t>1.7 and placa(c,'PARECE MENTIRA',1360,770,116,t-1.75,cor=BRA,rot=-2,sem=6);t>2.3 and botao(c,'INSCREVER-SE',1360,935,560,140,(230,40,50),t-2.3,0,rot=-2,tam=88);vinheta(T.a,.45);corte(T,t,0,60,.1);t>6.55 and escurece(T,r(t,6.55,7.0),(0,0,0))
som(778.95,'pop',0);som(780.1,'lampada',-3)
CENAS0=[(745.70,f_placar),(756.75,f_janela),(758.95,f_repara),(761.0,f_amigos),(763.35,f_casal),(765.6,f_homens),(767.75,f_mao),(769.4,f_maos),(773.55,f_quantas),(778.05,f_tchau)]
