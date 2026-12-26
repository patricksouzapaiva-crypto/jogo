"""Caso 1: Terra Indígena Tanaru (t = tempo dentro da cena; g = tempo da narração). Tom sério: sem piada, sem o personagem, nunca o rosto dele."""
from pec5 import *
from s2 import copa,casa_cima
FO='/tmp/claude-0/outros/ep5-proibidos/fotos/'
LIM=np.load(FO+'lim.npy');CASAS=np.load(FO+'casas53.npy');VER=(140,240,130)
CASAS=CASAS[np.argsort(-CASAS[:,1])]
def T_(c,txt,y,t,tam=130,cor=BRA,x=W/2,a=1.):
    """texto sóbrio deste caso: entra apagado e assenta, sem pulo"""
    k=suave(r(t,0,.45))*a
    if k<=0:return
    f=skia.Font(face('Bangers'),tam);w=f.measureText(txt);b=skia.TextBlob(txt,f);yy=y+14*(1-suave(r(t,0,.45)))
    for wd,co,al in((tam*.20,ESC,.92),(0,cor,1)):
        p=tin(co,al*k,wd) if wd else tin(co,k)
        if wd:p.setStrokeJoin(skia.Paint.kRound_Join)
        c.drawTextBlob(b,x-w/2,yy,p)
def limite(c,m,k,a=1.,larg=8,cor=VER):
    p=[m(*sat_px('tans2',lo,la)) for lo,la in LIM];q=skia.Path();q.addPoly([P2(*u) for u in p],True)
    if k<1:
        L=skia.PathMeasure(q,True);z=skia.Path();L.getSegment(0,L.getLength()*k,z,True);d=z
    else:d=q
    c.drawPath(d,tin(ESC,a,larg+8));c.drawPath(d,tin(cor,a,larg));return q
def u_intro(T,t,g):# 491.72: número um, a porta do gancho
    c=T.c;k=suave(r(t,0,2.2));c.save();c.translate(W/2,600);z=mix(1.7,2.15,k);c.scale(z,z);c.translate(-W/2,-600);corredor(c,g);porta(c,W/2,838,212,500,5,0,.45+.12*math.sin(g*2),None,g);c.restore();vinheta(T.a,.7);abre_preto(T,t,.5)
def u_homem(T,t,g):# lembra do homem que eu pedi pra guardar?
    m=img4(T,'maloca',t,.5,.52,1.1,1.28,2.4,cx1=.5,cy1=.54,corta=False);motas(T.c,g,20,(255,226,150),a=.4);abre_preto(T,t,.35)
RON=(-61.4,-12.5)
def u_mapa(T,t,g):
    on=mapa(T,t,(-50,-14),RON,560,2500,{'Brazil':1},ini=.0,dur=1.1);c=T.c;x,y,z=on(*RON);p=.5+.5*math.sin(g*5)
    if t>.5:c.drawCircle(x,y,30+30*p,tin(BRA,.6*(1-p),7));c.drawCircle(x,y,20,tin(ESC));c.drawCircle(x,y,13,tin(VER))
    T_(c,'RONDÔNIA',250,t-.55,170);T_(c,'1996',1000,t-1.5,220,AMAR)
def u_gado(T,t,g):filme(T,'pasto',t,.5,1.8,1.,1.05,1.14,.5,.5);T_(T.c,'FAZENDAS DE GADO',985,t-.5,130)
def u_mata(T,t,g):# um pedaço de mata cercado de pasto (satélite de verdade)
    m=fot(T,'tan1994',t,.5,.5,1.05,1.35,1.8);T_(T.c,'1994, VISTO DO ESPAÇO',985,t-.3,105)
def u_equipe(T,t,g):img4(T,'t_equipe',t,.5,.5,1.04,1.22,1.6)
def u_casinha(T,t,g):fot(T,'isa67_0',t,.5,.5,1.04,1.16,1.5);T_(T.c,'UMA DAS CASAS DELE',985,t-.2,115)
def u_buraco(T,t,g):# dentro dela, um buraco fundo
    img4(T,'t_buraco',t,.5,.45,1.04,1.34,3.4,cx1=.5,cy1=.6)
def u_fresta(T,t,g):# na fresta da palha, dois olhos: só dois pontos de luz
    m=img4(T,'t_fresta',t,.5,.5,1.1,1.5,4.2,corta=True);c=T.c;x,y=m(*FRESTA);a=r(t,1.72,2.2)*(0. if 2.9<t<3.04 else 1.)
    for s in(-1,1):
        q=tin((255,240,200),.55*a);q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,16));c.drawCircle(x+s*26,y,15,q);c.drawCircle(x+s*26,y,5.5,tin((255,250,232),a))
    escuro(T,.18);t>3.5 and fecha_preto(T,t,3.55,3.98)
FRESTA=(.511,.47)
def u_povo(T,t,g):# as luzes de uma aldeia se apagam uma a uma
    c=T.c;c.save();z=1.0+.17*suave(r(t,0,4.4));c.translate(960,980);c.scale(z,z);c.translate(-960,-980);c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(8,10,24),skia.Color(20,26,34)])));rg=np.random.default_rng(3)
    for _ in range(90):c.drawCircle(float(rg.uniform(0,W)),float(rg.uniform(0,560)),float(rg.uniform(1,2.8)),tin(BRA,.25+.3*rg.random()))
    q=skia.Path();q.moveTo(-10,H);q.lineTo(-10,640)
    for x in range(-10,W+60,50):q.quadTo(x+25,560+60*math.sin(x*.013)+rg.uniform(-50,20),x+50,640+30*math.sin(x*.01))
    q.lineTo(W+10,H);q.close();c.drawPath(q,tin((6,12,14)));c.drawRect(skia.Rect.MakeLTRB(0,850,W,H),tin((16,14,14)))
    P=[(300,820),(560,850),(820,815),(1100,850),(1380,820),(1640,855),(960,940)];ap=(.25,.55,.85,1.1,1.35,1.6,99)
    for (x,y),q0 in zip(P,ap):
        k=1-suave(r(t,q0,q0+.35));e=1.0 if y<900 else 1.35;c.save();c.translate(x,y);c.scale(e,e);h=skia.Path();h.moveTo(-120,20);h.quadTo(-60,-110,0,-130);h.quadTo(60,-110,120,20);h.close();c.drawPath(h,tin((30,24,18)));c.drawPath(h,tin((70,54,34),1,5));d=skia.Path();d.addPoly([P2(-26,20),P2(-20,-44),P2(20,-44),P2(26,20)],True)
        if k>0:halo(c,0,0,170,(255,170,70),.6*k*(.9+.1*math.sin(g*9+x)));c.drawPath(d,tin((255,190,90),k))
        c.restore()
    c.restore();T_(c,'O ÚLTIMO',290,t-1.95,200);vinheta(T.a,.5);corte(T,t,0,60,.1)
def u_tenta(T,t,g):img4(T,'t_vizinhos',t,.5,.5,1.04,1.24,5.)
def u_nada(T,t,g):# ele não disse uma palavra: mata quieta
    filme(T,'riachomata',t,1.,1.8,1.,1.05,1.12,.5,.5,brilho=.8);T_(T.c,'NEM UMA PALAVRA',985,t-.35,130)
def u_flecha(T,t,g):img4(T,'t_flecha',t,.4,.5,1.3,1.1,2.2,cx1=.52,cy1=.5)
def u_razao(T,t,g):# ele tinha razão de ter medo: a mata sumindo em volta (1986 -> 2011)
    N=('tan1986','tan1994','tan2004','tan2011');i=min(3,int(t/.92));m=fot(T,N[i],t,.5,.5,1.06,1.22,4.2,corta=False);T_(T.c,N[i][3:],985,9,200,AMAR);u=t-i*.92;u<.10 and T.a[...,:3].__setitem__(slice(None),cv2.addWeighted(T.a[...,:3],1,np.full_like(T.a[...,:3],255),.12*(1-u/.10),0))
def u_desiste(T,t,g):# desistiu de falar com ele: as pegadas dão meia-volta
    c=T.c;c.save();z=1.03+.13*t/5.33;c.translate(W/2,H/2);c.scale(z,z);c.translate(-W/2+22*t/5.33,-H/2+30*t/5.33);c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H/2),1200,[skia.Color(120,86,56),skia.Color(52,34,26)])));rg=np.random.default_rng(5)
    for _ in range(260):c.drawCircle(float(rg.uniform(0,W)),float(rg.uniform(0,H)),float(rg.uniform(2,9)),tin(ESC if rg.random()<.6 else (190,150,100),.16))
    for _ in range(26):
        x,y,a=float(rg.uniform(0,W)),float(rg.uniform(0,H)),float(rg.uniform(0,360));c.save();c.translate(x,y);c.rotate(a);f=skia.Path();f.moveTo(-34,0);f.quadTo(0,-20,34,0);f.quadTo(0,20,-34,0);c.drawPath(f,tin((70,96,48),.8));c.drawLine(-34,0,34,0,tin((34,50,28),.8,3));c.restore()
    def pe(x,y,a,k):
        c.save();c.translate(x,y);c.rotate(a);u=une(oval(0,-22,20,28),oval(0,30,15,17));c.drawPath(u,tin((34,22,18),.85*k));[c.drawLine(-14,-36+j*13,14,-36+j*13,tin((92,64,44),.7*k,4)) for j in range(3)];c.restore()
    for i in range(6):k=r(t,.10+i*.16,.24+i*.16);k>0 and pe(300+i*150,620+(34 if i%2 else -34),90,k)
    for i,(x,y,a) in enumerate(((1190,560,40),(1200,470,-30),(1110,400,-90),(960,330,-90),(810,390,-90),(660,330,-90),(510,390,-90),(360,330,-90))):k=r(t,1.35+i*.17,1.5+i*.17);k>0 and pe(x,y,a,k)
    # luz da copa das árvores passeando pelo chão
    for i in range(9):
        x,y=(170+i*233)%1900+38*math.sin(g*.55+i*1.3),(230+i*397)%1000+24*math.cos(g*.45+i);q=tin((255,214,140),.11);q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,34));c.drawOval(skia.Rect.MakeXYWH(x-120,y-60,240,120),q)
    c.restore();T_(c,'DEIXAR EM PAZ',985,t-1.5,170);vinheta(T.a,.55);corte(T,t,0,60,.1)
def u_guardou(T,t,g):# 8 mil hectares: a linha se fecha em volta, como um abraço
    m=fot(T,'tans2',t,.5,.5,1.0,1.14,4.8);c=T.c;k=suave(r(t,.15,1.75));q=limite(c,m,k)
    f=r(t,1.6,2.2)
    if f>0:z=skia.Path();z.addRect(skia.Rect.MakeLTRB(-10,-10,W+10,H+10));z=skia.Op(z,q,skia.PathOp.kDifference_PathOp);c.drawPath(z,tin((4,10,14),.50*f));limite(c,m,1)
    v=t-2.2;T_(c,'8 MIL HECTARES',420,t-.30,150,x=520,a=1-r(v,0,.25));T_(c,'10 MIL CAMPOS',370,v,150,AMAR,x=520);T_(c,'DE FUTEBOL',530,v-.25,150,AMAR,x=520)
def u_proibiu(T,t,g):fot(T,'isa119_0',t,.4,.5,1.04,1.18,2.2,cx1=.55);T_(T.c,'PROIBIDO PRA TODO MUNDO',985,t-.25,130,(255,190,170))
def u_uma(T,t,g):# uma pessoa só, em paz: uma luz na floresta inteira
    c=T.c;cx,cy=W/2,H/2;copa(c,cx,cy,mix(210,250,r(t,0,3)));casa_cima(c,cx,cy,.8);escuro(T,.55);halo(c,cx,cy,mix(300,380,r(t,0,2.5)),(255,206,120),.62+.05*math.sin(g*5));T_(c,'UMA PESSOA SÓ',985,t-.25,150);vinheta(T.a,.55);corte(T,t,0,60,.12)
def u_ferr(T,t,g):img4(T,'t_ferramentas',t,.5,.5,1.05,1.24,3.4,cy1=.58)
def u_longe(T,t,g):# olhavam de longe, só pra saber se ele continuava vivo
    img4(T,'t_vizinhos',t,.7,.4,1.5,1.7,3.6,brilho=.8) if False else fot(T,'isa26_1',t,.5,.5,1.05,1.5,3.7,brilho=.92);c=T.c;k=r(t,.2,.7);o=une(oval(W/2-240,H/2-10,400,390),oval(W/2+240,H/2-10,400,390));z=skia.Path();z.addRect(skia.Rect.MakeLTRB(-10,-10,W+10,H+10));z=skia.Op(z,o,skia.PathOp.kDifference_PathOp);c.drawPath(z,tin((5,5,8),.93*k));T_(c,'DE LONGE',1030,t-.4,120)
def u_mamao(T,t,g):filme(T,'mamoeiro',t,.6,1.7,1.,1.04,1.14,.5,.5);T_(T.c,'MAMÃO E MANDIOCA',985,t-.15,130)
def u_roca(T,t,g):img4(T,'t_roca',t,.45,.5,1.04,1.26,3.9,cx1=.55);T_(T.c,'“LINDAMENTE CUIDADAS”',985,t-1.55,130)
def u_53(T,t,g):# 26 anos: as 53 casas aparecem uma a uma no lugar exato
    m=fot(T,'tans2',t,.5,.5,1.0,1.08,4.6,brilho=.7);c=T.c;limite(c,m,1,.7,5);k=suave(r(t,.05,3.3));n=int(round(53*k))
    for i in range(n):
        x,y=m(*sat_px('tans2',*CASAS[i]));a=r(k*53-i,0,2.5);casa_cima(c,x,y,.20*(1+.9*(1-a)))
    a=int(round(26*suave(r(t,.05,1.4))));T_(c,f'{a} ANOS',380,t-.05,170,AMAR,x=470);T_(c,f'{n} CASAS',570,t-1.35,190,x=470)
def _casa(c,x,y,e,k=1.,g=0.,ab=0.):
    """casa de palha de frente, uma porta só; ab = corte que mostra o buraco lá dentro"""
    c.save();c.translate(x,y);c.scale(e,e);h=skia.Path();h.moveTo(-200,0);h.quadTo(-150,-210,0,-300);h.quadTo(150,-210,200,0);h.close();c.drawPath(h,tin(ESC,1,16));c.drawPath(h,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(-150,-250),P2(170,0)],[skia.Color(214,176,108),skia.Color(142,104,58)])));c.save();c.clipPath(h,True);rg=np.random.default_rng(8)
    for i in range(-11,12):c.drawLine(i*7,-300,i*21,10,tin((104,74,40),.55,4))
    for yy in(-210,-130,-56):c.drawLine(-220,yy,220,yy,tin((92,64,36),.7,7))
    c.restore();d=skia.Path();d.moveTo(-42,0);d.lineTo(-36,-104);d.quadTo(0,-128,36,-104);d.lineTo(42,0);d.close();c.drawPath(d,tin(ESC));c.drawPath(d,tin((92,64,36),1,6))
    if ab>0:p=tin((14,8,12),ab);c.drawRect(skia.Rect.MakeLTRB(-54,6,54,6+250*ab),p);c.drawRect(skia.Rect.MakeLTRB(-54,6,54,6+250*ab),tin((255,206,120),ab,6))
    c.restore()
def u_iguais(T,t,g):# todas iguais, uma porta só, e em todas ele cavou um buraco. Ninguém sabe por quê
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,640)],[skia.Color(16,40,34),skia.Color(44,84,58)])));rg=np.random.default_rng(12)
    for i in range(16):x=i*130+rg.uniform(-30,30);w=rg.uniform(26,56);c.drawRect(skia.Rect.MakeLTRB(x,-10,x+w,640),tin((14,34,28) if i%2 else (22,50,38)))
    c.drawRect(skia.Rect.MakeLTRB(0,630,W,H),tin((104,72,48)));c.drawRect(skia.Rect.MakeLTRB(0,630,W,654),tin((60,92,44)));c.drawLine(0,630,W,630,tin(ESC,1,9));[c.drawCircle(float(rg.uniform(0,W)),float(rg.uniform(680,H)),float(rg.uniform(3,12)),tin((70,46,32),.7)) for _ in range(90)]
    s=t*34
    for i in range(6):_casa(c,250+i*400-s,632,.86,ab=suave(r(t,2.62+i*.13,3.1+i*.13)))
    t<2.4 and T_(c,'UMA PORTA SÓ',985,t-.95,140,a=1-r(t,2.15,2.35));T_(c,'E NINGUÉM SABE POR QUÊ',1010,t-5.2,120,AMAR);vinheta(T.a,.5);corte(T,t,0,60,.1);t>7.9 and fecha_preto(T,t,7.9,8.3)
def u_2022(T,t,g):# agosto de 2022
    filme(T,'mata',t,2.,2.6,.8,1.05,1.14,.5,.5,brilho=.75);T_(T.c,'AGOSTO DE 2022',985,t-.3,160);abre_preto(T,t,.3)
def u_encontrou(T,t,g):# a equipe o encontrou deitado na rede: só a rede vazia de cima, sem corpo
    fot(T,'isa26_0',t,.5,.5,1.05,1.22,4.2,brilho=.72);T_(T.c,'SEM SINAL DE VIOLÊNCIA',985,t-2.2,120)
def _pena(c,x,y,a,e,cor):
    c.save();c.translate(x,y);c.rotate(a);c.scale(e,e);q=skia.Path();q.moveTo(0,-120);q.cubicTo(34,-80,36,30,6,100);q.lineTo(-6,100);q.cubicTo(-36,30,-34,-80,0,-120);q.close();es=tuple(int(v*.5) for v in cor[0]);c.drawPath(q,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,-120),P2(0,100)],[skia.Color(*cor[0]),skia.Color(*cor[1])])));c.save();c.clipPath(q,True)
    for i in range(-10,12):c.drawLine(0,i*11+14,40,i*11-12,tin(es,.35,2.2));c.drawLine(0,i*11+14,-40,i*11-12,tin(es,.35,2.2))
    c.restore();c.drawLine(0,-112,0,146,tin((250,240,214),.9,4));c.restore()
def u_penas(T,t,g):# coberto de penas de arara: só penas, caindo devagar, no silêncio
    img4(T,'t_penas',t,.5,.40,1.30,1.05,4.2,cx1=.5,cy1=.5);c=T.c;motas(c,g,46,(255,226,170),a=.6)
    vinheta(T.a,.6);a=suave(r(t,0,.5));T.a[...,:3]=(T.a[...,:3]*a).astype(np.uint8);fecha_preto(T,t,3.2,3.75)
def u_nome(T,t,g):# ninguém nunca soube o nome dele, nem a língua: a fogueira apaga
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,0),P2(0,H)],[skia.Color(8,10,22),skia.Color(24,20,28)])));rg=np.random.default_rng(3);[c.drawCircle(float(rg.uniform(0,W)),float(rg.uniform(0,600)),float(rg.uniform(1,3)),tin(BRA,.3+.3*rg.random())) for _ in range(110)]
    k=1-suave(r(t,4.2,6.0));X,Y=W/2,830;c.drawRect(skia.Rect.MakeLTRB(0,840,W,H),tin((20,16,20)));halo(c,X,Y-60,620,(255,150,60),.42*k)
    for i,(dx,a) in enumerate(((-60,24),(60,-24),(0,2))):c.save();c.translate(X+dx*.4,Y+14);c.rotate(a);c.drawRoundRect(skia.Rect.MakeLTRB(-150,-17,150,17),14,14,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-142,-10,142,10),9,9,tin(tuple(int(mix(a_,b_,k)) for a_,b_ in zip((84,56,44),(176,104,58)))));c.restore()
    for s,co in((1.,(255,120,40)),(.68,(255,190,70)),(.36,(255,244,200))):
        h=300*s*k*(1+.08*math.sin(g*11));w=96*s*(.4+.6*k)
        if k>.03:q=skia.Path();q.moveTo(X-w,Y);q.cubicTo(X-w*1.2,Y-h*.4,X-w*.3+14*math.sin(g*7),Y-h*.6,X+10*math.sin(g*8),Y-h);q.cubicTo(X+w*.4+14*math.sin(g*6),Y-h*.6,X+w*1.2,Y-h*.4,X+w,Y);q.close();c.drawPath(q,tin(co,.95))
    k<.7 and fumo(c,X,Y-20,t-4.4,8,3,30,(200,200,214),.35*(1-k),420,40,20);T_(c,'NINGUÉM SOUBE O NOME',300,t-.35,130,a=1-r(t,2.2,2.45));T_(c,'NEM A LÍNGUA',300,t-2.6,150,a=1-r(t,4.5,4.9));vinheta(T.a,.55);abre_preto(T,t,.4);fecha_preto(T,t,6.35,6.85)
def u_amanhece(T,t,g):# mas a floresta não
    filme(T,'amanhece',t,.6,2.0,1.,1.03,1.12,.5,.5,corta=False);abre_preto(T,t,.6)
def u_parque(T,t,g):# junho de 2026: virou parque nacional
    m=fot(T,'tans2',t,.5,.5,1.12,1.02,3.6);c=T.c;limite(c,m,1);t<1.55 and T_(c,'JUNHO DE 2026',440,t-.1,150,x=510,a=1-r(t,1.4,1.55));T_(c,'PARQUE',400,t-1.6,190,VER,x=500);T_(c,'NACIONAL',590,t-1.8,190,VER,x=500)
def u_fechada(T,t,g):# ela continua fechada, por causa dele
    fot(T,'isa67_0',t,.5,.5,1.02,1.16,3.2);fecha_preto(T,t,2.75,3.35)
_T=[(491.72,u_intro),(493.45,u_homem),(495.75,u_mapa),(498.95,u_gado),(500.72,u_mata),(501.60,u_equipe),(502.88,u_casinha),(504.35,u_buraco),(507.85,u_fresta),(511.80,u_povo),(515.55,u_tenta),(520.60,u_nada),(522.42,u_flecha),(524.50,u_razao),(528.40,u_desiste),(533.75,u_guardou),(538.22,u_proibiu),(540.40,u_uma),(543.50,u_ferr),(546.86,u_longe),(550.60,u_mamao),(552.42,u_roca),(556.60,u_53),(560.92,u_iguais),(569.25,u_2022),(571.24,u_encontrou),(575.35,u_penas),(579.15,u_nome),(586.05,u_amanhece),(588.05,u_parque),(591.55,u_fechada),(595.0,None)]
CENAS=[(a,_T[i+1][0],f) for i,(a,f) in enumerate(_T[:-1])]
