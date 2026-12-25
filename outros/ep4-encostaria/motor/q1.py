"""Caso 1: a árvore (520,20 a 636,10)."""
from pecas5 import *
from cenas4 import musgo
from q4 import _corpo_so
import q4
def titulo1(T,t,g):palco(T,g,'verde' if 0 else 'verm');titulo(T,t,1,'A ÁRVORE')
def lembra(T,t,g):# a mesma foto, no mesmo quadro do começo
    k=suave(r(t,.5,2.7));musgo(T,t,g,.10+.3*k,.62,1.0+.5*k,1.10+.5*k,7.0,ar=.8*r(t,1.0,1.8),brilho=1-.22*r(t,1.2,2.6))
def passofundo(T,t,g):mapa(T,t,(-40,0),(-52.4,-28.3),430,1150,{'Brazil'},'NORTE DO RS',sub='fim dos anos 80',ini=.0,dur=1.1,tl=.85,lx=1370,ly=320,tam=120)
_man=[(-14,-120,8),(12,-112,6),(-24,-104,5),(8,-92,7),(-10,-56,7),(12,-40,6),(-9,-26,5),(24,-108,5),(3,-134,5)]
def ninguem(T,t,g):# ninguém tinha caído, ninguém tinha batido em nada
    fundorx(T,g,(40,24,96));c=T.c;x,y,al=560,1022,900;ficha(c,skia.Rect.MakeLTRB(x-270,84,x+270,1052),cor=(16,20,60),bor=CIANO,rr=40);pessoa(c,x,y,al,cor=(70,96,170),borda=(14,20,50));e=al/180
    for i,(a,b,R_) in enumerate(_man):# manchas roxas que aparecem sozinhas
        k=sai(r(t,-.2+i*.1,.3+i*.1));p=tin((150,40,190),.9);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,9));c.drawPath(M.oval(x+a*e,y+b*e,R_*e*k,R_*e*k*.8),p);c.drawPath(M.oval(x+a*e,y+b*e,R_*e*k*.6,R_*e*k*.45),tin((90,16,130)))
    for j,(s,t0) in enumerate((('QUEDA',.35),('BATIDA',1.55))):
        u=t-t0;yy=380+j*300
        if u>0:
            letreiro(c,s,1340,yy,220,BRA,t=u,rot=-3);k=sai(r(u,.28,.5));k>0 and (c.drawLine(1010,yy+10,1010+660*k,yy-90*k,tin(ESC,1,46)),c.drawLine(1016,yy+9,1016+648*k,yy+9-88*k,tin((255,60,64),1,26)))
    fim_(T,t,.5)
def trezentas(T,t,g):# umas trezentas pessoas na região de Passo Fundo
    palco(T,g,'roxo');c=T.c;n=round(300*suave(r(t,.15,2.1)))
    for i in range(n):x=70+(i%30)*62;y=250+(i//30)*78;pessoa(c,x,y,66,cor=(255,196,60) if i%7 else (255,120,110),borda=None)
    q=skia.Rect.MakeLTRB(W/2-430,430,W/2+430,790);p=tin((40,14,84),.88);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,40));c.drawRoundRect(q,60,60,p);letreiro(c,f'~{n}',W/2,640,300,t=9,rot=-3);placa(c,'REGIÃO DE PASSO FUNDO',W/2,800,100,t-.5,rot=-2,sem=4);fim_(T,t)
def _esp_(q,x,y,L,a,n,prof=0):
    """um espinho ramificado, como um pinheirinho"""
    ux,uy=math.sin(a),-math.cos(a);q.moveTo(x,y);q.lineTo(x+ux*L,y+uy*L)
    if prof<1:
        for i in range(n):
            u=.22+.68*i/(n-1)
            for s in(-1,1):_esp_(q,x+ux*L*u,y+uy*L*u,L*(.46-.32*u),a+s*.95,0,prof+1)
def _quebra(c,x,y):
    q=skia.Path();[(q.lineTo if i else q.moveTo)(x-96+i*24,y+(-14 if i%2 else 12)) for i in range(9)];c.drawPath(q,tin(ESC,1,20));c.drawPath(q,tin(AMAR,1,8))
def pinheirinho(T,t,g):# 546.75 -> 551.6 : oco, cheio de veneno; um esbarrão, a ponta quebra
    fundorx(T,g);c=T.c;x,y,L=900,1010,860;q=skia.Path();_esp_(q,x,y,L,0,7);u=t-2.55;p=tin(BRA,1,64);p.setStrokeCap(skia.Paint.kRound_Cap)
    c.save();u>0 and c.clipRect(skia.Rect.MakeLTRB(0,y-L*.80,W,H))
    for w,co in((66,AMAR),(50,ESC),(38,(60,104,180))):p=tin(co,1,w);p.setStrokeCap(skia.Paint.kRound_Cap);c.drawPath(q,p)
    k=suave(r(t,.35,1.7));c.save();c.clipRect(skia.Rect.MakeLTRB(0,y-L*k*1.04-20,W,H));p=tin((70,225,110),1,17);p.setStrokeCap(skia.Paint.kRound_Cap);z=tin((90,255,120),.5,34);z.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,16));c.drawPath(q,z);c.drawPath(q,p);c.drawPath(q,tin(BRA,.55,5));c.restore();c.restore();u>0 and _quebra(c,x,y-L*.80);sb=skia.Rect.MakeLTRB(x-420,1000,x+420,H+20);c.drawRect(sb,tin(ESC));c.drawRect(sb.makeInset(12,12),tin((66,90,52)))
    # a mão chega de leve
    d=suave(r(t,1.75,2.5));hx=mix(2250,1240,d)-46*suave(r(u,.0,.2));bracom(c,hx+130,300,-84,'aponta' if 'aponta' in M.MAOS else 'aberta',e=2.5,ombro=(2300,520))
    if u>0:
        tx,ty=x,y-L
        for i,(dx,dy,ro) in enumerate(((-150,-30,-200),(-60,-160,120),(-190,150,260),(-20,60,-90))):
            v=min(u,1.2);X=tx+dx*v*2.0;Y=ty+90+dy*v*1.3+520*v*v;c.save();c.translate(X,Y);c.rotate(ro*v);w=skia.Path();_esp_(w,0,40,90-i*12,0,3);p=tin(ESC,1,24);p.setStrokeCap(skia.Paint.kRound_Cap);c.drawPath(w,p);p=tin((90,140,210),1,12);p.setStrokeCap(skia.Paint.kRound_Cap);c.drawPath(w,p);c.restore()
        for i in range(12):a=-1.1+i*.19;v=(u*1.4+i*.13)%1;X=tx+34+math.cos(a)*(40+190*v);Y=ty+60+math.sin(a)*(30+120*v)+160*v*v;c.drawPath(M.oval(X,Y,15*(1-v*.5),18*(1-v*.5)),tin(ESC,1-v));c.drawPath(M.oval(X,Y,10*(1-v*.5),13*(1-v*.5)),tin((90,255,120),1-v))
    if t<1.7:placa(c,'OCO, CHEIO DE VENENO',1430,900,96,t-.35,cor=VERDE,rot=-2,sem=5)
    elif t>2.6:letreiro(c,'CREC!',420,420,230,(255,90,90),t=u-.05,rot=-10)
    treme_(T,t,2.55,14,.3);fim_(T,t,.55)
def _rem(c,x,y,e,g,i=0,rolo=1.,medo=0.,anda=0.,fala=False):
    """plaqueta: a turma do remendo, de capacete e rolo de fita"""
    c.save();c.translate(x,y+(-10*abs(math.sin(g*9+i))*anda));c.scale(e,e);c.rotate(6*math.sin(g*9+i)*anda);ps=math.sin(g*18+i*2)*anda
    for s in(-1,1):c.drawLine(s*20,40,s*24+16*ps*s,76,tin(ESC,1,18));c.drawLine(s*20,40,s*24+16*ps*s,74,tin((255,226,150),1,8))
    c.drawLine(-46,6,-78,-14 if medo<.5 else -70,tin(ESC,1,18));c.drawLine(-46,6,-78,-14 if medo<.5 else -70,tin((255,226,150),1,8));bx,by=(80,-8) if medo<.5 else(78,-70);c.drawLine(46,6,bx,by,tin(ESC,1,18));c.drawLine(46,6,bx,by,tin((255,226,150),1,8))
    b=M.oval(0,0,56,52);c.drawPath(b,tin(BRA,1,20));c.drawPath(b,tin(ESC,1,12));c.drawPath(b,tin((255,226,150)));h=skia.Path();h.addArc(skia.Rect.MakeLTRB(-60,-74,60,34),180,180);h.close();c.drawPath(h,tin(ESC,1,12));c.drawPath(h,tin(AMAR if i%2 else (255,140,50)));c.drawLine(-70,-20,70,-20,tin(ESC,1,16));c.drawLine(-66,-20,66,-20,tin(AMAR if i%2 else (255,140,50),1,7))
    for s in(-1,1):c.drawCircle(s*20,2,13,tin(BRA));c.drawCircle(s*20+4,2+(3 if medo<.5 else -3),6.5,tin(ESC))
    m=M.oval(0,28,9+4*medo,5+9*medo+(4*abs(math.sin(g*11)) if fala else 0));c.drawPath(m,tin(ESC))
    if rolo>.03:R=30*rolo+12;c.drawCircle(bx+10,by,R+5,tin(ESC));c.drawCircle(bx+10,by,R,tin((240,244,255)));c.drawCircle(bx+10,by,11,tin(ESC));c.drawCircle(bx+10,by,6,tin((160,120,80)))
    c.restore()
def _fita(c,x,y,e,rot,k=1.):
    if k<=0:return
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e*k,e)
    for a in(38,-38):q=skia.Rect.MakeLTRB(-70,-17,70,17);c.save();c.rotate(a);c.drawRoundRect(q.makeOutset(5,5),6,6,tin(ESC));c.drawRoundRect(q,4,4,tin((240,244,255)));c.drawLine(-60,0,60,0,tin((180,190,220),1,3));c.restore()
    c.restore()
def _hem(c,x,y,e,rot):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e*.72);c.drawCircle(0,0,60,tin((120,10,26)));c.drawCircle(0,0,52,tin((232,54,64)));c.drawCircle(0,0,28,tin((186,24,40)));c.restore()
_ALA=[(250,300),(470,770),(700,250),(860,800),(1080,280),(1290,760),(1500,300),(1700,770),(980,520),(380,540),(1560,540)]
def vaso_time(T,t,g):# 560.05 -> 573.1 : o time de remendo
    t1,t2,t3=3.85,6.3,9.35;c=T.c;c.drawPaint(tin((96,8,24)));R=skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,120),P2(0,960)],[skia.Color(196,34,46),skia.Color(120,12,30),skia.Color(196,34,46)],[0,.5,1]));c.drawRect(skia.Rect.MakeLTRB(-10,150,W+10,930),R);x0=-g*230;pf=t>=t3
    for i in range(16):x=(i*173+(g*(260 if not pf else 200)))%(W+260)-130;y=250+((i*211)%580);_hem(c,x,y+16*math.sin(g*2+i),.62+.2*(i%3),g*50+i*40)
    for s,y0 in((-1,150),(1,930)):# parede do vaso
        q=skia.Path();q.moveTo(-20,y0+s*300)
        for j in range(31):q.lineTo(-20+j*66,y0+9*math.sin(j*.9+g*1.4))
        q.lineTo(W+40,y0+s*300);q.close();c.drawPath(q,tin(ESC,1,20));c.drawPath(q,tin((244,120,130)))
        for j in range(16):c.drawPath(M.oval(70+j*124,y0+s*70,46,20),tin((214,84,102)))
    def furo(x,y,e,k=1.):
        q=skia.Path();rg=np.random.default_rng(int(x))
        for j in range(12):a=j*math.pi/6;d=e*k*(66 if j%2 else 100)*float(rg.uniform(.85,1.1));q.lineTo(x+d*math.cos(a),y+d*.8*math.sin(a)) if j else q.moveTo(x+d*math.cos(a),y+d*.8*math.sin(a))
        q.close();c.drawPath(q,tin(ESC,1,16));c.drawPath(q,tin((22,4,18)))
    if t<t1:# um furinho: o time chega e fecha
        k=r(t,1.7,2.0);furo(1180,900,.95)
        for j in range(3):_fita(c,1180+(j-1)*34,890+(j%2)*12,1.05,(j-1)*26,sai(r(t,2.0+j*.2,2.15+j*.2)))
        for i in range(4):x=mix(-300-i*170,[940,1080,1300,1430][i],suave(r(t,.1+i*.05,1.9+i*.05)));_rem(c,x,[800,770,775,810][i],1.35,g,i,1.-.12*r(t,2,2.6),anda=1-r(t,1.7,2.0))
        placa(c,'TIME DO REMENDO',560,330,130,t-.35,rot=-2,sem=3);t>2.5 and letreiro(c,'FECHOU!',1400,430,200,(120,255,170),t=t-2.6,rot=4)
    elif t<t2:# o veneno grita
        u=t-t1;vx,vy=W/2,520;pul=1+.05*math.sin(g*16);c.save();c.translate(vx,vy);c.scale(pul*elast(u+.05,2.6,7),pul);halo(c,0,0,420,(90,255,120),.7);q=skia.Path()
        for j in range(18):a=j*math.pi/9;d=190 if j%2 else 235;q.lineTo(d*math.cos(a),d*math.sin(a)) if j else q.moveTo(d*math.cos(a),d*math.sin(a))
        q.close();c.drawPath(q,tin(BRA,1,34));c.drawPath(q,tin(ESC,1,20));c.drawPath(q,tin((70,214,100)))
        for s in(-1,1):c.drawPath(M.oval(s*66,-50,38,44),tin(BRA));c.drawPath(M.oval(s*66,-50,38,44),tin(ESC,1,7));c.drawCircle(s*66-s*8,-44,16,tin(ESC));c.drawLine(s*112,-122,s*30,-92,tin(ESC,1,16))
        c.drawPath(M.oval(0,72,76,44+18*abs(math.sin(g*14))),tin(ESC));c.drawPath(M.oval(0,96,44,18),tin((255,90,110)));c.restore()
        for i,(x,y) in enumerate(((330,330),(1560,310),(1580,780),(350,790))):letreiro(c,'FURO!',x,y,150+20*(i%2),(255,240,120),t=u-.55-i*.16,rot=-12+i*8)
        treme_(T,t,t1+.55,9,1.5)
    elif t<t3:# corre e gasta tudo à toa
        u=t-t2;rolo=1-suave(r(u,.2,2.5))
        for i,(x,y) in enumerate(_ALA*2):
            k=sai(r(u,.1+i*.10,.2+i*.10));xx=x+(80 if i>10 else 0);yy=y+(60 if i>10 else 0);_fita(c,xx,yy,1.0,i*47,k)
        for i in range(6):x=(i*340+u*900*(1 if i%2 else -1))%(W+300)-150;_rem(c,x,[330,520,700,420,800,610][i],1.1,g*1.4,i,rolo,medo=0,anda=1)
        q=skia.Rect.MakeLTRB(W/2-400,960,W/2+400,1040);ficha(c,q,bor=BRA,rr=26);c.drawRoundRect(skia.Rect.MakeLTRB(W/2-380,980,W/2-380+760*max(.0,rolo),1020),14,14,tin((255,int(60+150*rolo),70)));placa(c,'REMENDO',W/2-540,1000,76,t=9,rot=-2,sem=6)
    else:# um furo de verdade, e não sobrou nada
        u=t-t3;k=suave(r(u,.15,.6));furo(1180,880,1.7*k+.01)
        for i in range(12):
            v=(u*.75+i/12)%1
            if u>.5:_hem(c,1180+(i%5-2)*46*(1+v),mix(560,1130,v),.62,v*260+i*30)
        for i in range(4):_rem(c,[560,760,1560,1730][i],[800,770,770,810][i],1.35,g,i,0,medo=1,anda=.25)
        for i,(x,y) in enumerate(_ALA):y<700 and _fita(c,x,y,.9,i*47)
        letreiro(c,'NÃO SOBROU NADA',W/2,360,190,(255,120,110),t=u-1.95,rot=-2);treme_(T,t,t3+.2,16,.35)
    for a in(t1,t2,t3):corte(T,t-a,0,60,.08) if 0<=t-a<.2 else 0
    fim_(T,t,.45)
def uma(T,t,g):# UMA. 7 dias depois
    c=T.c;c.drawPaint(tin((12,8,22)))
    if t<1.0:letreiro(c,'UMA.',W/2,650,420,BRA,t=t-.05,rot=0)
    else:
        u=t-1.0
        for i in range(7):
            k=u-.02-i*.16;x=250+i*237;y=540
            if k>0:folhinha(c,str(i+1),x,y,.78,k,sub='DIA',cor=(120,60,160) if i<6 else (60,60,76),rot=(-3,2)[i%2])
        escurece_(T,.75*suave(r(u,1.7,2.7)))
    vinheta(T.a,.7);corte(T,t,0,60,.09)
def _mundo(T,t,g,ponto=0.,txt=None):
    c=T.c;ceu_(T,(10,12,32),(4,4,14));motas(c,g,40,(160,170,230));on=globo(c,W/2,560,430,-46+(-70+22*t)*(1-ponto),mix(5,-14,ponto),{},t=t)
    a=T.a[...,:3].astype(np.float32);y=a.mean(2,keepdims=True);T.a[...,:3]=(y*.42*np.float32([.8,.85,1.2])+a*.05).clip(0,255).astype(np.uint8);return on(-46.7,-23.6)
def semremedio(T,t,g):_mundo(T,t,g);selo_(T.c,'NENHUM REMÉDIO',W/2,560,t-.5,(255,60,64),-6,190);vinheta(T.a,.6);corte(T,t,0,60,.09)
def unico(T,t,g):# feito num único lugar do planeta. Aqui.
    k=suave(r(t,.0,2.4));x,y,_=_mundo(T,3.2+0*t,g,ponto=k);c=T.c;u=t-2.85
    if u>0:
        e=elast(u,2.6,7);halo(c,x,y,430*e*(1+.05*math.sin(g*5)),(255,214,70),1.);c.drawCircle(x,y,30*e,tin(ESC));c.drawCircle(x,y,21*e,tin(AMAR));z=(t*.9)%1;c.drawCircle(x,y,30+170*z,tin(AMAR,(1-z)*.8,8));letreiro(c,'AQUI',x+400,y+40,280,t=u-.03,rot=-4)
    vinheta(T.a,.55);corte(T,t,0,60,.09)
def butanta(T,t,g):mapa(T,t,(-40,-5),(-46.72,-23.57),430,1050,{'Brazil'},'INSTITUTO BUTANTAN',sub='São Paulo',ini=.0,dur=1.0,tl=.95,lx=1360,ly=300,tam=104)
def _caixa(c,x,y,e,i,g):
    c.save();c.translate(x,y);c.scale(e,e);q=skia.Rect.MakeLTRB(-95,-140,95,0);c.drawRoundRect(q.makeOutset(9,9),14,14,tin(ESC));c.drawRect(q,tin((212,160,96)));c.drawRect(skia.Rect.MakeLTRB(-95,-140,95,-104),tin((232,186,122)));c.drawRect(skia.Rect.MakeLTRB(-17,-140,17,-70),tin((245,232,200)))
    for k in range(3):c.drawCircle(-50+k*50,-40,9,tin(ESC))# furos para o bicho respirar
    c.restore()
def caixas(T,t,g):# três mil taturanas por ano
    palco(T,g,'azul');c=T.c;c.drawRect(skia.Rect.MakeLTRB(-10,850,W+10,905),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-10,862,W+10,893),tin((90,96,120)))
    for i in range(26):x=(i*84+g*300)%(W+84)-42;c.drawCircle(x,877,20,tin(ESC));c.drawCircle(x,877,11,tin((190,196,214)))
    for i in range(9):x=(i*250+g*300)%(9*250)-150;_caixa(c,x,850,1.05,i,g)
    n=int(3000*suave(r(t,1.25,2.6)));t>1.2 and letreiro(c,f'~{n:,}'.replace(',','.'),W/2,430,320,t=9,rot=-3);t>1.6 and letreiro(c,'POR ANO',W/2,590,130,BRA,t=t-1.9,rot=-3);t<1.2 and letreiro(c,'E MANDARAM',W/2,430,210,BRA,t=t-.15,rot=-3);fim_(T,t)
def numeros(T,t,g):# 4.323 acidentes, 3 mortes
    palco(T,g,'verm' if t>4.75 else 'azul');c=T.c
    if t<4.75:n=int(4323*suave(r(t,2.1,3.7)));letreiro(c,f'{n:,}'.replace(',','.'),W/2,610,360,t=9 if t>2.0 else -1,rot=-3);placa(c,'2019 A 2023',W/2,190,130,t-.2,rot=-2,sem=3);letreiro(c,'ACIDENTES NO BRASIL',W/2,850,140,BRA,t=t-2.5,rot=-2)
    else:u=t-4.75;letreiro(c,'3 MORTES',W/2,640,380,BRA,t=u,rot=-3);corte(T,u,0,60,.08)
    fim_(T,t)
def corre(T,t,g):# corre para o hospital e leva uma foto do bicho
    ceu_(T,(120,206,244),(214,240,250));c=T.c;v=g*640
    for i in range(7):x=(i*330-v*.35)%(7*330)-200;h=230+(i*97)%190;c.drawRect(skia.Rect.MakeLTRB(x,800-h,x+240,810),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(x+9,809-h,x+231,810),tin(((250,196,120),(240,150,140),(170,200,230))[i%3]));[c.drawRect(skia.Rect.MakeLTRB(x+36+a*62,840-h+b*70,x+74+a*62,878-h+b*70),tin((90,120,160))) for a in range(3) for b in range(int((h-90)/70))]
    c.drawRect(skia.Rect.MakeLTRB(-10,800,W+10,H+10),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-10,810,W+10,H+10),tin((120,124,144)))
    for i in range(9):x=(i*280-v)%(9*280)-200;c.drawRect(skia.Rect.MakeLTRB(x,940,x+150,960),tin(BRA,.9))
    hx=mix(2600,1520,suave(r(t,2.2,3.6)));q=skia.Rect.MakeLTRB(hx-270,330,hx+330,812);c.drawRect(q.makeOutset(12,12),tin(ESC));c.drawRect(q,tin(BRA));c.drawRect(skia.Rect.MakeLTRB(hx-60,600,hx+110,812),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(hx-48,612,hx+98,812),tin((150,210,240)))
    for a,b in((60,190),(190,60)):c.drawRect(skia.Rect.MakeLTRB(hx+25-a/2,460-b/2,hx+25+a/2,460+b/2),tin((230,40,54)))
    P=ator('corre1',5.6,[(0,dict(NEUTRO,vira=.9,ox=1,te='punho',td='punho',mex=-70,mey=70,mer=-120,mdx=170,mdy=-10,mdr=60,tomba=9,boca=.35,se=-12,sd=-12,abe=1.2,abd=1.2))],[],semente=61,pisca=False);p=P(t);s=math.sin(t*17);p.pey=-46*max(0,s);p.pdy=-46*max(0,-s);p.pex=getattr(p,'pex',0);p.y=getattr(p,'y',0)-22*abs(s);X,Y,E=560,1010,.95;desenha(c,p,X,Y,E)
    c.save();c.translate(X+(p.mdx+88)*E,Y+(p.mdy-360+p.y)*E);c.rotate(8);z=skia.Rect.MakeLTRB(-66,-128,66,96);c.drawRoundRect(z.makeOutset(8,8),24,24,tin(BRA));c.drawRoundRect(z,20,20,tin(ESC));w=z.makeInset(10,14);im=_mini('lonomia16');c.save();c.clipRect(w);k_=w.height()/im.height();c.translate(w.left()-im.width()*k_*.36,w.top());c.scale(k_,k_);c.drawImage(im,0,0,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear));c.restore();c.restore()
    t<2.35 and placa(c,'NÃO ESPERE PASSAR',1330,230,120,t-.3,rot=-2,sem=3,cor=BRA);placa(c,'HOSPITAL NA HORA',1330,200,120,t-2.4,cor=(255,120,110),rot=2,sem=4);placa(c,'LEVE UMA FOTO',1360,960,120,t-3.6,rot=-2,sem=5);fim_(T,t,.25)
_MN={}
def _mini(n):
    if n not in _MN:a=np.asarray(img(n)[::3,::3]);_MN[n]=skia.Image.fromarray(np.ascontiguousarray(np.dstack([a,np.full(a.shape[:2],255,np.uint8)])))
    return _MN[n]
def mata(T,t,g):# a mata diminui e viram casas
    ceu_(T,(150,220,240),(214,240,214));c=T.c;c.drawRect(skia.Rect.MakeLTRB(-10,520,W+10,H+10),tin((120,176,84)));rg=np.random.default_rng(8);L=sorted([(float(rg.uniform(560,1060)),float(rg.uniform(0,W)),i) for i in range(46)])
    for y,x,i in L:
        e=mix(.55,1.35,(y-560)/500);q0=.25+((i*17)%46)/46*1.05;k=r(t,q0,q0+.18);cai=i%5!=0
        if cai and k>=1:
            if i%3==0:# casa no lugar
                h=elast(t-q0-.18,3,8);c.save();c.translate(x,y);c.scale(e*h,e*h);b=skia.Rect.MakeLTRB(-62,-84,62,0);c.drawRect(b.makeOutset(7,7),tin(ESC));c.drawRect(b,tin((250,226,180)));f=skia.Path();f.addPoly([P2(-84,-82),P2(0,-150),P2(84,-82)],True);c.drawPath(f,tin(ESC,1,14));c.drawPath(f,tin((214,90,70)));c.drawRect(skia.Rect.MakeLTRB(-16,-50,16,0),tin((110,70,50)));c.restore()
            else:c.save();c.translate(x,y);c.scale(e,e);c.drawRect(skia.Rect.MakeLTRB(-22,-34,22,4),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-15,-27,15,0),tin((130,86,54)));c.drawPath(M.oval(0,-28,19,8),tin((214,170,116)));c.restore()
        else:
            c.save();c.translate(x,y);c.rotate(80*entra(k)*(1 if i%2 else -1) if cai else 0);c.scale(e,e);c.drawRect(skia.Rect.MakeLTRB(-20,-120,20,4),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(-13,-120,13,-2),tin((120,78,48)));o=skia.Op(skia.Op(M.oval(-48,-150,64,56),M.oval(50,-156,62,54),skia.PathOp.kUnion_PathOp),M.oval(0,-214,72,66),skia.PathOp.kUnion_PathOp);c.drawPath(o,tin(ESC,1,16));c.drawPath(o,tin(((44,122,62),(58,142,70),(36,104,58))[i%3]));c.restore()
    fim_(T,t,.3)
def pomar_(T,t,g):
    m=img4(T,'pomar',t,mix(.45,.24,suave(r(t,1.2,3.3))),.55,1.05,1.75,3.7,cy1=.60);c=T.c
    for s,t0,x in(('GOIABEIRA',.05,1400),('ABACATEIRO',.95,1400),('POMAR',1.95,1450)):
        fi={.05:.95,.95:1.95,1.95:9}[t0];t0<=t<fi and placa(c,s,x,890,150,t-t0,rot=-3,sem=3)
    laco(c,*m(.183,.61),150,180,t-2.2,rot=8)
def transforma(T,t,g):foto(T,'lonomia14',t,.5,.5,1.15,1.6,2.4,vin=.6);flash(T.a,entra(r(t,1.8,2.4))*1.0)
def nisso(T,t,g):# a mariposa abre as asas; depois a foto real
    if t<1.15:
        c=T.c;ceu_(T,(70,34,96),(20,10,40));halo(c,W/2,540,900,(255,170,60),.8);k=volta(r(t,.0,.62),1.5);k=max(.06,k)*(1-.05*math.sin(g*14)*r(t,.5,.7));ator_(c,'marrec',W/2,540,1350,luz=1.15,sombra=False,ancora=.45,ex=k);flash(T.a,(1-r(t,0,.3)));motas(c,g,30,(255,220,150));vinheta(T.a,.4)
    else:foto(T,'lonomia05',t-1.15,.51,.47,1.18,1.02,3.0,vin=.45)
CENAS=cenas_([(520.2,titulo1),(521.8,lembra),(524.6,passofundo),(527.05,IL('espera',.42,.55,1.08,1.35,cx1=.36,cy1=.58,d=4)),(531.0,ninguem),(533.9,trezentas),(537.2,IL('espera',.70,.42,1.7,1.5,cx1=.45,cy1=.5,d=2.6)),(539.75,IL('fazenda',.55,.52,1.05,1.75,O_(.845,.45,190,190,1.6),cx1=.80,cy1=.45,d=3.2)),(543.2,FT('lonomia16',.5,.5,1.08,1.25,P_('TATURANA LONOMIA',W/2,930,150,.25),d=1.8)),(545.0,FT('lonomia14',.62,.42,1.5,2.1,O_(.72,.45,190,190,.3),cx1=.66,cy1=.55,d=1.8)),(546.75,pinheirinho),(551.6,FT('lonomia09',.5,.50,1.0,1.12,d=1.8)),(553.35,FT('lonomia08',.5,.45,1.0,1.18,L_('DEZENAS',W/2,900,230,.1,ate=1.9),L_('DA COR DA CASCA',W/2,900,190,2.0),cy1=.6,d=3.5)),(557.3,IL('vaso',.45,.5,1.05,1.35,d=2.6)),(560.05,vaso_time),(573.15,IL('chinelo',.55,.62,1.05,1.18,d=3.2)),(576.95,IL('chinelo',.38,.66,1.6,2.1,O_(.365,.605,300,170,.35),cx1=.38,d=2)),(578.95,uma),(583.3,semremedio),(587.5,butanta),(590.2,IL('correio',.5,.5,1.05,1.32,P_('MANDA TATURANA!',1330,170,120,2.3,rot=2),cx1=.52,cy1=.62,d=5)),(595.8,caixas),(599.4,IL('soro',.5,.55,1.05,1.3,P_('SORO',1450,300,170,.75,rot=3),d=2.6)),(601.9,FT('lonomia16',.42,.5,1.25,1.42,S_('VIROU A CURA',1330,860,.75,(20,150,80),-5,150),d=2.8)),(605.05,unico),(609.5,numeros),(615.6,mata),(617.7,pomar_),(621.4,FT('lonomia02',.5,.40,1.0,1.5,L_('OLHA',1480,560,260,1.6),cx1=.42,cy1=.52,d=2.8)),(624.35,corre),(629.7,transforma),(632.1,nisso),(636.1,None)])
