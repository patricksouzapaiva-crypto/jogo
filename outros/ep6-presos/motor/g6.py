"""Gancho do episódio 6 (0 -> 35.70 s). t = tempo dentro da cena; g = tempo global da narração."""
from pec6 import *
def _zoom(T,z,cx,cy):T.a[...,:3]=cv2.warpAffine(np.ascontiguousarray(T.a[...,:3]),np.float32([[z,0,cx-z*cx],[0,z,cy-z*cy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def g_foto(T,t,g):# 0 -> 2.95 : esse gato foi preso. (a foto real, limpa)
    fot(T,'gato',t,.50,.30,1.0,1.14,3.0,.48,.30,vin=.35,corta=False)
def g_carimbo(T,t,g):# 2.95 -> 5.42 : e eu não estou brincando : o delegado bate o carimbo na mesa
    palco(T,g,'roxo');c=T.c;tq=.98;b=max(0,t-tq)
    K=[(0,dict(NEUTRO,te='punho',td='segura',mex=-120,mey=40,mer=200,mdx=150,mdy=-40,mdr=30,abe=.8,abd=.8,se=4,sd=4,sae=-15,sad=-15,ox=.2)),(.42,dict(NEUTRO,te='punho',td='segura',mex=-130,mey=30,mer=200,mdx=176,mdy=-196,mdr=20,crot=-5,tomba=-4,abe=.85,abd=.85,se=5,sd=5,sae=-18,sad=-18,ox=.3)),(.90,dict(NEUTRO,te='punho',td='segura',mex=-130,mey=40,mer=200,mdx=196,mdy=128,mdr=60,crot=6,tomba=5,abe=.75,abd=.75,se=8,sd=8,sae=-20,sad=-20,ox=.3,oy=.5)),(1.5,dict(NEUTRO,te='punho',td='segura',mex=-130,mey=40,mer=200,mdx=196,mdy=126,mdr=60,crot=2,tomba=2,abe=.72,abd=.72,se=8,sd=8,sae=-20,sad=-20,ox=0,oy=0))]
    P=ator('g_carimbo',2.6,K,[(.92,'mdy',1500),(.98,'cy',240)],semente=61,pisca=False);p=P(t);o=delegado(c,p,W/2-120,1000,.93)
    y=850+10*math.exp(-b*8)*math.sin(b*50)*(b>0)
    q=skia.Path();q.addPoly([P2(-40,y),P2(W+40,y),P2(W+40,H+60),P2(-40,H+60)],True);c.drawPath(q,tin(ESC,1,20));c.drawPath(q,skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,y),P2(0,H)],[skia.Color(170,108,64),skia.Color(84,46,40)])));c.drawLine(-20,y+14,W+20,y+14,tin((236,176,116),.7,8))
    pp=skia.Path();pp.addPoly([P2(860,y+34),P2(1560,y+34),P2(1660,y+190),P2(820,y+190)],True);c.drawPath(pp,tin(ESC,1,14));c.drawPath(pp,tin((250,243,222)))
    if b>0:
        c.save();c.translate(1236,y+116);c.scale(1,.44);k=1;carimbao(c,'PRESO',0,20,9,cor=VERM,rot=-6,tam=230);c.restore()
    mx,my=o['mao1'];up=0 if t<tq else -10*0
    c.save();c.translate(mx+6,my+6);c.rotate(4)# carimbo de madeira na mão
    for w_,l_,co in((ESC,54,None),((176,96,54),34,1)):c.drawLine(0,-40,0,64,tin(w_,1,l_))
    c.drawCircle(0,-52,36,tin(ESC));c.drawCircle(0,-52,26,tin((206,120,70)));c.drawCircle(-8,-60,8,tin((250,200,150),.8));c.drawRoundRect(skia.Rect.MakeLTRB(-78,52,78,108),10,10,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-68,61,68,99),6,6,tin((150,84,50)));c.drawRect(skia.Rect.MakeLTRB(-68,90,68,99),tin(VERM));c.restore()
    if 0<b<.7:poeira(c,mx,y+20,b,14,360,BRA,sem=4)
    t>tq+.12 and letreiro(c,'É SÉRIO',420,300,190,t=t-tq-.12,rot=-5);s=max(0,1-b/.3) if b>0 else 0;treme5(T,int(20*s*math.sin(t*85)),int(9*s*math.cos(t*70)));vinheta(T.a,.4);corte(T,t,0,60,.1)
def g_presidio(T,t,g):# 5.42 -> 8.02 : ele foi pego entrando num presídio, no Brasil
    m=fot(T,'gato',t,.52,.18,1.62,1.45,2.6,.47,.66,vin=.45);placa(T.c,'ALAGOAS, BRASIL',1300,930,130,t-1.52,rot=-2,sem=6)
def g_serras(T,t,g):# 8.02 -> 9.25 : com quatro serras
    m=fot(T,'serras',t,.60,.52,1.22,1.55,1.3,.69,.60,vin=.4);c=T.c
    for i,x in enumerate((.605,.672,.718,.764)):
        a,b=m(x,.60);u=t-.10-i*.15
        if u>0:k=elast(u,3,8);c.save();c.translate(a,b);c.scale(k,k);c.drawCircle(5,8,52,tin(ESC,.6));c.drawCircle(0,0,50,tin(ESC));c.drawCircle(0,0,41,tin(AMAR));texto(c,str(i+1),0,27,76,ESC,'Bangers');c.restore()
def g_corpo(T,t,g):# 9.25 -> 10.60 : coladas no corpo
    m=fot(T,'gato',t,.46,.70,1.75,2.05,1.4,.46,.74,vin=.5);x,y=m(.455,.76);laco(T.c,x,y,330,300,t-.16);letreiro(T.c,'COLADAS NO CORPO',W/2,985,150,BRA,t=t-.22,rot=-2)
def g_fila(T,t,g):# 10.60 -> 15.50 : e ele não é o único com passagem pela polícia. hoje eu trouxe seis
    c=T.c;z=1+.05*r(t,0,4.9);c.save();c.translate(W/2,560);c.scale(z,z);c.translate(-W/2,-560);TL=3.12
    fila(c,g,lambda i:t-.12-i*.34,lambda i:0 if i==5 else lim((t-TL-i*.17)/.05)*(1-.35*math.exp(-max(0,t-TL-i*.17)*14)*(math.sin(t*90)>0)));c.restore()
    if t>1.95 and t<3.0:letreiro(c,'COM PASSAGEM PELA POLÍCIA',W/2,190,140,BRA,t=t-1.70,rot=-2)
    if t>3.55:letreiro(c,'6 BICHOS PRESOS',W/2,190,190,t=t-3.62,rot=-2)
    vinheta(T.a,.55);corte(T,t,0,60,.1)
def g_solto(T,t,g):# 15.50 -> 17.22 : tem um que ficou oito meses detido
    filme(T,'pombosolto',t,2.95,1.8,1.,1.02,1.12,.45,.6);folhinha(T.c,'8',400,520,1.35,t-.72,sub='MESES',rot=5)
def g_espiao(T,t,g):# 17.22 -> 18.85 : por espionagem
    img4(T,'h_pombo',t,.5,.52,1.04,1.24,1.7,cx1=.5,cy1=.46);selo_(T.c,'ESPIONAGEM',1290,900,t-.38,rot=-4,tam=180)
def g_vaca(T,t,g):# 18.85 -> 20.42 : tem uma condenada à morte
    filme(T,'penka1',t,.1,1.7,1.,1.04,1.34,.72,.5);selo_(T.c,'CONDENADA À MORTE',680,190,t-.86,rot=-3,tam=140)
def g_doc(T,t,g):# 20.42 -> 22.28 : porque esqueceu o documento
    filme(T,'penka2',t,.0,1.9,1.,1.04,1.36,.80,.62);c=T.c;letreiro(c,'CADÊ O DOCUMENTO?',720,170,140,t=t-.34,rot=-2)
def g_ursa(T,t,g):# 22.28 -> 24.38 : e tem uma que passou quinze anos
    img4(T,'h_ursa',t,.5,.5,1.02,1.7,3.0,cx1=.52,cy1=.68);neveca(T.c,t+3,70,130,40,sem=5);k=suave(r(t,.55,1.45));n=int(round(15*k));letreiro(T.c,f'{n} ANO'+('S' if n!=1 else ''),W/2,250,260,t=9 if t>.5 else -1,rot=-3) if t>.5 else None
def g_maxima(T,t,g):# 24.38 -> 26.30 : num presídio de segurança máxima
    img4(T,'h_ursa',t,.51,.66,1.45,1.25,2.0,cx1=.51,cy1=.62,brilho=.85);neveca(T.c,t+6,70,130,40,sem=5);c=T.c;k=entra(r(t,.10,.30));grades(c,k);s=max(0,1-(t-.30)/.35) if t>.30 else 0;letreiro(c,'SEGURANÇA MÁXIMA',W/2,330,200,t=t-.78,rot=-2);treme5(T,int(22*s*math.sin(t*80)),0)
def g_homens(T,t,g):# 26.30 -> 28.86 : no meio de setecentos homens : 700 silhuetas e uma ursa
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,560),1200,[skia.Color(150,120,226),skia.Color(66,44,128)])));NX,NY=35,20;rg=np.random.default_rng(2);dx,dy=54,50;z=1.0+.06*r(t,0,2.6);c.save();c.translate(W/2,590);c.scale(z,z);c.translate(-W/2,-590);n=0;vis=int(700*suave(r(t,.02,.75)))
    for j in range(NY):
        for i in range(NX):
            n+=1
            if n>vis:continue
            x=W/2+(i-(NX-1)/2)*dx;y=118+j*dy
            if abs(x-W/2)<215 and abs(y-600)<240:continue
            c.drawCircle(x,y-13,9.5,tin((12,6,32)));p=skia.Path();p.moveTo(x-16,y+20);p.cubicTo(x-17,y-3,x-8,y-4,x,y-4);p.cubicTo(x+8,y-4,x+17,y-3,x+16,y+20);p.close();c.drawPath(p,tin((12,6,32)))
    u=t-.62
    if u>0:holo=min(1,u*4);c.drawOval(skia.Rect.MakeLTRB(W/2-330,300,W/2+330,900),macio((255,220,110),.85*holo,60));k=elast(u,2.4,6);bicho(c,'r_ursa',W/2,850,500*k)
    c.restore();letreiro(c,'700 HOMENS',W/2,1010,190,t=t-.50,rot=-2);vinheta(T.a,.5);corte(T,t,0,60,.1)
def g_estatua(T,t,g):# 28.86 -> 30.90 : ela ganhou até estátua
    m=img4(T,'h_estatua',t,.52,.56,1.16,1.04,2.1,cx1=.5,cy1=.47);neveca(T.c,t+1,60,120,30,sem=8);c=T.c;x,y=m(.5,.38);a=.5*math.exp(-((t-.75)/.3)**2);halo(c,x-200+900*(t-.4),y,420,(255,236,150),a)
def g_guarda(T,t,g):# 30.90 -> 33.20 : guarda essa, ela é a número um
    c=T.c;k=suave(r(t,.55,1.35));z=mix(1.0,1.45,k);c.save();c.translate(W/2,H/2);c.scale(z,z);c.translate(-mix(W/2,1255,k),-mix(H/2,560,k));lu=lambda i:(1-k) if i<5 else .0;fila(c,g,luz=lu,num=True);
    if k>.3:q=skia.Path();q.addPoly([P2(1664,-20),P2(1756,-20),P2(1930,CHAO+30),P2(1490,CHAO+30)],True);a=r(k,.3,1);c.drawPath(q,macio((255,236,150),.26*a,22));bicho(c,'r_ursa',1710,CHAO+52,ALT['r_ursa'],1);p=.5+.5*math.sin(g*6);texto(c,'?',1710,700,260,AMAR,'Bangers',a=a*(.75+.25*p))
    P=ator('g_guarda6',2.4,[(0,dict(NEUTRO,te='punho',td='aponta',mdx=150,mdy=-70,mdr=6,mex=-90,mey=70,ox=0,se=-6,sd=-6,abe=1.1,abd=1.1)),(.62,dict(APONTA,te='punho',td='aponta',mdx=170,mdy=-60,mdr=62,mex=-96,mey=80,vira=.55,ox=.8,luz=1,lampy=-10,abe=1.2,abd=1.2,se=-12,sd=-12))],[(.80,'y',-240)],semente=62,pisca=False);c.restore()
    delegado(c,P(t),mix(520,430,k),1090,1.02);letreiro(c,'GUARDA ESSA',1290,200,190,t=t-.08,rot=-3) if t<.95 else letreiro(c,'A NÚMERO 1',1110,985,200,t=t-1.02,rot=-3)
    vinheta(T.a,.55);corte(T,t,0,60,.1)
def g_ficha(T,t,g):# 33.20 -> 35.70 : a primeira ficha cai na mesa e uma pena verde pousa em cima
    c=T.c;z=1+.05*r(t,0,2.5)+1.6*entra(r(t,2.18,2.50));c.save();c.translate(W/2-150*r(t,2.1,2.5),540);c.scale(z,z);c.translate(-W/2,-540);mesa(c);k=entra(r(t,.06,.26));e=mix(2.2,1.08,k);b=t-.26
    if t>.06:ficha6(c,W/2,mix(-300,540,k),'6',[],retrato=retrato_de('r_papagaio',430,14) ,rot=mix(-16,-2.5,k)+1.2*math.exp(-max(0,b)*9)*math.sin(b*40)*(b>0),e=e)
    if 0<b<.7:poeira(c,W/2,900,b,20,820,(210,170,130),sem=6)
    if t>.55:
        u=lim((t-.55)/1.35);x=1320+210*math.sin(u*2.6*math.pi)*(1-u);y=mix(-160,640,1-(1-u)**1.3);c.save();c.translate(16*(1-u)+8,30*(1-u)*3+12);pena(c,x,y,1.15,50+46*math.sin(u*2.6*math.pi+.8)*(1-u)+20,(18,10,24)) if 0 else None;c.restore();pena(c,x,y,1.15,70+46*math.sin(u*2.6*math.pi+.8)*(1-u))
    c.restore();s=max(0,1-b/.3) if b>0 else 0;treme5(T,int(18*s*math.sin(t*80)),0);vinheta(T.a,.5);corte(T,t,0,60,.1)
_G=[(0,g_foto),(2.95,g_carimbo),(5.42,g_presidio),(8.02,g_serras),(9.25,g_corpo),(10.60,g_fila),(15.50,g_solto),(17.22,g_espiao),(18.85,g_vaca),(20.42,g_doc),(22.28,g_ursa),(24.38,g_maxima),(26.30,g_homens),(28.86,g_estatua),(30.90,g_guarda),(33.20,g_ficha),(35.70,None)]
CENAS_H=[(a,_G[i+1][0],f) for i,(a,f) in enumerate(_G[:-1])]
