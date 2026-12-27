"""Caso 2: a vaca Penka (trechos reais da reportagem da CNN, curtos e sem som)."""
from aux6 import *
def x_penka(T,t,g,m,d):letreiro(T.c,'PENKA',W/2,960,240,t=t-.35,rot=-2)
def x_vaca(T,t,g,m,d):t<1.25 and letreiro(T.c,'UMA VACA',W/2,975,190,BRA,t=t-.05,rot=-2);t>1.2 and letreiro(T.c,'E ESTÁ GRÁVIDA',W/2,975,190,t=t-1.25,rot=-2)
def x_reb(T,t,g,m,d):motas(T.c,g,20,(255,246,190),a=.4)
def c_mapa2(T,t,g,d):
    """464.75 -> 469.20 : ir para a Sérvia. do lado de lá, não é mais União Europeia"""
    k=suave(r(t,.1,1.3));on=mapa(T,t,(24.5,42.7),(22.3,43.0),2300,3300,{'Bulgaria':1,'Republic of Serbia':1,'Serbia':1},ini=.0,dur=1.3);c=T.c;x0,y0,_=on(22.75,42.55);x1,y1,_=on(21.7,42.95);q=skia.Path();q.moveTo(x0,y0);q.quadTo((x0+x1)/2,(y0+y1)/2-90,mix(x0,x1,suave(r(t,.6,1.7))),mix(y0,y1,suave(r(t,.6,1.7))));t>.6 and (c.drawPath(q,tin(ESC,1,20)),c.drawPath(q,tin(AMAR,1,10)))
    bx,by=mix(x0,x1,suave(r(t,.6,1.7))),mix(y0,y1,suave(r(t,.6,1.7)));bicho(c,'r_vaca',bx,by+40-8*abs(math.sin(t*9))*(.6<t<1.7),230*volta(r(t,.1,.4),1.3),0,flip=True)
    x,y,_=on(25.4,42.75);placa(c,'BULGÁRIA',1480,860,130,t-.25,rot=2,sem=4,sub='União Europeia',alvo=(x,y));x,y,_=on(20.9,43.9);t>1.35 and placa(c,'SÉRVIA',420,250,130,t-1.45,rot=-2,sem=5,sub='fora da União Europeia',alvo=(x,y))
def c_mato(T,t,g,d):
    """471.40 -> 474.55 : bicho costuma atravessar pelo mato, escondido"""
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(18,26,70),skia.Color(20,70,66)])));c.drawCircle(1560,220,90,tin((250,244,200)));c.drawCircle(1560,220,170,macio((250,244,200),.25,60))
    rg=np.random.default_rng(6)
    for i in range(26):x=i*82-40;h=rg.uniform(260,520);p=skia.Path();p.moveTo(x-90,780);p.lineTo(x,780-h);p.lineTo(x+90,780);p.close();c.drawPath(p,tin((14,46,56)))
    x=mix(560,1360,r(t,0,d));up=26*max(0,math.sin(t*3.1));bicho(c,'r_vaca',x,1010-up,560,0)
    for j,(co,n,b) in enumerate((((16,74,52),17,300),((24,104,60),15,220))):
        for i in range(n+1):
            xx=i*W/n+(40 if j else 0);h=b+40*math.sin(i*2.3+j);p=skia.Path();p.moveTo(xx-110,H+20)
            for k in range(7):a=math.pi*(1-k/6);p.lineTo(xx+130*math.cos(a)+6*math.sin(g*1.6+i),H-h*.55-h*.45*math.sin(a)*(1.1 if k%2 else .86))
            p.lineTo(xx+110,H+20);p.close();c.drawPath(p,tin(ESC,1,10));c.drawPath(p,tin(co))
    letreiro(c,'ESCONDIDO...',W/2,190,170,BRA,t=t-1.95,rot=-2)
def x_nao(T,t,g,m,d):letreiro(T.c,'A PENKA, NÃO.',W/2,975,210,t=t-.05,rot=-2)
def x_estr(T,t,g,m,d):
    t>2.25 and letreiro(T.c,'PELO POSTO OFICIAL',W/2,985,170,t=t-2.30,rot=-2)
def x_frente(T,t,g,m,d):pass
def x_ning(T,t,g,m,d):letreiro(T.c,'NINGUÉM PAROU A VACA',W/2,985,160,t=t-.25,rot=-2)
def x_sem(T,t,g,m,d):folhinha(T.c,('1','2'),330,360,.95,t-.05,sub='SEMANAS',vira=entra(r(t,.35,.75)),rot=5)
def x_final(T,t,g,m,d):
    c=T.c;letreiro(c,'FINAL FELIZ',W/2,960,220,t=t-.15,rot=-2)
def x_doc(T,t,g,m,d):
    c=T.c;t>2.5 and placa(c,'CADÊ O DOCUMENTO?',W/2,960,140,t-2.6,rot=-2,sem=5)
def x_semdoc(T,t,g,m,d):selo_(T.c,'SEM DOCUMENTO',W/2,900,t-.75,rot=-4,tam=170);bate(T,t,.85,14)
def c_punicao(T,t,g,d):
    """498.50 -> 502.80 : a punição? ... morte. (silêncio)"""
    c=T.c;k=r(t,0,d);m=img4(T,'v_susto',t,.5,.45,1.05,1.32,d,cx1=.5,cy1=.42);escuro(T,.0+.45*r(t,1.2,1.7));letreiro(c,'A PUNIÇÃO?',W/2,975,170,BRA,t=t-.05,rot=-2) if t<1.55 else letreiro(c,'MORTE',W/2,930,320,VERM,(150,10,30),t=t-1.78,rot=0);bate(T,t,1.80,26)
def x_dono(T,t,g,m,d):pass
def x_papel(T,t,g,m,d):placa(T.c,'“ELA ESTÁ SAUDÁVEL”',1330,960,110,t-2.45,rot=-2,sem=5)
def x_regra(T,t,g,m,d):selo_(T.c,'REGRA É REGRA',W/2,900,t-1.2,cor=(214,40,60),rot=-4,tam=180);bate(T,t,1.3,14)
def x_recusa(T,t,g,m,d):placa(T.c,'O DONO: NÃO ENTREGO',640,960,110,t-.45,rot=-2,sem=5)
def x_alg(T,t,g,m,d):placa(T.c,'SEGUNDO O DONO',430,170,95,t-.10,rot=-2,sem=5)
def x_quar(T,t,g,m,d):
    neveca(T.c,t,14,20,.1) if 0 else None;letreiro(T.c,'QUARENTENA',W/2,975,190,(150,206,255),(60,110,220),t=t-.75,rot=-2) if t<1.85 else letreiro(T.c,'SEM VISITA',W/2,975,190,(150,206,255),(60,110,220),t=t-1.88,rot=-2)
def x_choro(T,t,g,m,d):
    pass
def c_net(T,t,g,d):
    """524.55 -> 528.95 : a internet descobre a Penka; abaixo-assinado"""
    m=img4(T,'v_povo',t,.5,.5,1.25,1.05,d,brilho=.95);c=T.c;rg=np.random.default_rng(5)
    for i in range(22):
        t0=.2+rg.uniform(0,2.6);u=t-t0
        if u<=0:continue
        x=rg.uniform(120,W-120);y=1000-380*u;a=min(1,u*6)*(1-r(u,1.6,2.2));e=.7+.5*rg.random()
        if a<=0:continue
        c.save();c.translate(x+16*math.sin(u*4+i),y);c.scale(e,e);p=skia.Path();p.moveTo(0,44);p.cubicTo(-90,-14,-44,-74,0,-30);p.cubicTo(44,-74,90,-14,0,44);c.drawPath(p,tin(ESC,a,18));c.drawPath(p,tin((255,70,96),a));c.restore()
    t>2.3 and letreiro(c,'#SALVEPENKA' if 0 else 'SALVEM A PENKA!',W/2,975,190,t=t-2.40,rot=-2)
def c_30(T,t,g,d):
    """528.95 -> 531.60 : mais de 30 mil pessoas assinam (assinaturas nascem no papel, o número sobe)"""
    c=T.c;z=1+.06*r(t,0,d);c.save();c.translate(W/2,540);c.scale(z,z);c.rotate(-2);q=skia.Rect.MakeLTRB(-1160,-700,1160,700);c.drawRect(q,tin((250,246,232)))
    for i in range(11):c.drawLine(-1160,-440+i*96,1160,-440+i*96,tin((130,160,220),.6,4))
    rg=np.random.default_rng(9);n=int(66*r(t,0,1.7))
    for i in range(66):
        x=-780+(i%6)*270+rg.uniform(-20,20);y=-452+(i//6)*96;pts=[(x+j*13,y+rg.uniform(-30,14)*(1-.03*j)) for j in range(15)];co=[(30,40,120),(20,20,40),(120,30,60)][i%3]
        if i>=n:continue
        p=skia.Path();p.moveTo(*pts[0])
        for j in range(1,14):p.quadTo(*pts[j],(pts[j][0]+pts[j+1][0])/2,(pts[j][1]+pts[j+1][1])/2)
        c.drawPath(p,tin(co,.9,6))
    c.restore();k=sai(r(t,.05,1.6));v=int(30000*k);letreiro(c,('+ DE ' if k>=1 else '')+f'{v:,}'.replace(',','.'),W/2,520,330,t=9,rot=-3);letreiro(c,'ASSINATURAS',W/2,760,150,BRA,t=t-.75,rot=-3)
def x_beatle(T,t,g,m,d):
    citacao(T.c,['ELA NÃO FEZ','NADA DE ERRADO.'],W/2,800,140,t-2.35,'Paul McCartney, numa rede social',.035) if t>2.3 else None
def c_beatle(T,t,g,d):
    """531.60 -> 534.10 : e uma delas é um beatle"""
    c=T.c;letreiro(c,'UM',W/2,330,170,BRA,t=t-1.0,rot=-2)
    letreiro(c,'BEATLE?!',W/2,640,360,t=t-1.12,rot=-3);bate(T,t,1.2,14)
    if t<1.0:letreiro(c,'E UMA DELAS...',W/2,560,190,BRA,t=t-.05,rot=-2)
    if t>1.1:confete(c,t-1.1,50,9)
def x_europa(T,t,g,m,d):
    for q in(.4,.8,1.3,1.8):pisca_(T,t-q,.35,.10)
def x_exames(T,t,g,m,d):selo_(T.c,'TUDO LIMPO',1330,890,t-1.50,cor=(30,150,84),rot=-6,tam=170)
def x_atras(T,t,g,m,d):selo_(T.c,'SOLTA',W/2,890,t-.75,cor=(30,150,84),rot=-5,tam=230);bate(T,t,.85,12)
def x_porta(T,t,g,m,d):t>3.0 and placa(T.c,'DE TERNO E GRAVATA',1380,960,105,t-3.05,rot=-2,sem=5)
def x_porta2(T,t,g,m,d):pass
def x_vida(T,t,g,m,d):citacao(T.c,['VIDA LONGA','À VACA PENKA!'],W/2,820,150,t-.03,'porta-voz da Comissão Europeia',.035)
def x_nunca(T,t,g,m,d):pass
def x_pasto(T,t,g,m,d):
    motas(T.c,g,30,(255,236,170),a=.5)
    if t>.3:
        # a linha do mapa aparece no pasto e some: para ela não existia
        a=r(t,.35,.7)*(1-r(t,1.7,2.3));p=skia.Path();x0,y0=m(.04,.90);x1,y1=m(.96,.87);xx,yy=m(.5,.96);p.moveTo(x0,y0);p.quadTo(xx,yy,x1,y1);q=tin(BRA,.9*a,12);q.setPathEffect(skia.DashPathEffect.Make([46,34],0));c=T.c;e=tin(ESC,.7*a,24);e.setPathEffect(skia.DashPathEffect.Make([46,34],0));c.drawPath(p,e);c.drawPath(p,q)
def _risca(c,t,g):
    pass
def c_ficha2(T,t,g,d):
    """566.60 -> 570.95 : a ficha; a pena de morte é riscada e vira SOLTA"""
    c=T.c;z=1.0+.06*r(t,0,d);c.save();c.translate(W/2,540);c.scale(z,z);c.translate(-W/2,-540);mesa(c);k=entra(r(t,0,.20));e=mix(1.9,1.10,k);rot=mix(12,-2,k);ficha6(c,W/2,520,'2',[('CRIME','PASSEAR SEM DOCUMENTO',t-.35),('PENA','MORTE',t-1.15)],retrato=retrato_de('r_vaca',330,6),rot=rot,e=e,culpado=t-2.5,g=g)
    c.save();c.translate(W/2,520);c.rotate(rot);c.scale(e,e);w=base.larg('MORTE',92,'Bangers',0);u=sai(r(t,1.75,1.95))
    if t>1.75:c.drawLine(-200,0,mix(-200,-176+w,u),-14,tin((214,30,50),1,16))
    if t>2.05:texto(c,'SOLTA',-188+w+50,22,int(110*soco(t,2.05,.4)),(30,150,84),'Bangers','e')
    c.restore();carimbao(c,'INOCENTE',1330,838,t-3.05,rot=-7,tam=170);c.restore();bate(T,t,3.15);vinheta(T.a,.45);corte(T,t,0,60,.1)
_L=[(451.95,titulo_(2,'A SEM DOCUMENTO',210,'roxo')),(453.75,mapa_('mapa2',(5,35),(24,42.5),620,1700,{'Bulgaria':1},(25.2,42.7),'BULGÁRIA',sub='maio de 2018',lx=480,ly=850,tam=170)),(457.05,vid('penka_','penkapasto',.2,(1.05,1.18,.5,.5),x_penka)),(458.65,vid('vaca_','penka1',.2,(1.04,1.16,.5,.5),x_vaca)),(461.30,des('rebanho','v_rebanho',(.5,.5,1.02,1.12,.55,.48),x_reb)),(464.75,_f('mapasr',com_lento(c_mapa2))),(469.20,des('sabe','v_rebanho',(.68,.41,1.38,1.52,.72,.37),x_reb)),(471.40,pal('mato',c_mato,None)),(474.55,vid('anao','penka2',.0,(1.10,1.24,.5,.45),x_nao)),(476.35,des('estr','v_posto',(.5,.5,1.35,1.04,.5,.5),x_estr)),(480.80,des('frente','v_posto',(.25,.42,1.55,1.62,.36,.44),x_frente)),(483.80,des('ning','v_posto',(.5,.5,1.05,1.14),x_ning)),(486.75,des('semanas','v_servia',(.5,.5,1.05,1.2,.45,.5),x_sem)),(490.20,vid('feliz','penkapasto',3.2,(1.05,1.2,.5,.5),x_final)),(491.95,des('doc','v_volta',(.5,.5,1.0,1.08,.5,.47),x_doc)),(496.35,vid('semdoc','penkabrinco',.0,(1.05,1.2,.5,.45),x_semdoc)),(498.50,_f('punicao',c_punicao)),
(502.80,vid('papel2','penkapapel',.0,(1.03,1.20,.5,.48),x_papel)),(506.90,des('regra','v_dono',(.5,.5,1.05,1.22,.55,.48),x_regra)),(510.20,des('recusa','v_dono',(.42,.5,1.35,1.5,.40,.48),x_recusa)),(512.30,des('algema','v_algema',(.5,.5,1.05,1.25,.5,.55),x_alg)),(515.90,des('quar','v_quarentena',(.5,.5,1.05,1.18,.55,.5),x_quar)),(520.80,des('choro','v_quarentena',(.62,.42,1.5,1.85,.66,.38),x_choro)),(524.55,_f('net',c_net)),(528.95,pal('trinta',c_30,None)),(531.60,pal('beatle',c_beatle,'azul')),(534.10,vid('mcc','penkatuite',.0,(1.02,1.14,.5,.40),x_beatle,vel=.62)),(538.55,des('europa','v_show',(.5,.5,1.05,1.2,.5,.45),x_europa)),(541.15,des('exames','v_exames',(.5,.5,1.05,1.18),x_exames)),(543.90,vid('atras','penka1',2.4,(1.05,1.2,.5,.5),x_atras,vel=.75)),(546.60,vid('porta','penkafala',.0,(1.03,1.16,.5,.42),x_porta,vel=.65)),(551.10,vid('portab','penkaue',.2,(1.03,1.14,.5,.45),x_porta2)),(553.70,vid('riso','penkariso',.0,(1.05,1.2,.5,.40),x_vida,vel=.46)),(558.60,vid('nunca','penkapasto',5.0,(1.04,1.25,.5,.5),x_nunca,vel=.5)),(563.80,des('pasto','v_pasto',(.5,.5,1.12,1.04),x_pasto)),(566.60,_f('ficha2',c_ficha2)),(570.95,None)]
CENAS=fecha(_L)
