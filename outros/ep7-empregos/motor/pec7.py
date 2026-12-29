"""Peças do episódio 7: usa os motores dos episódios 2 a 6 (só leitura) e acrescenta gravata, sala do RH, crachá, cano em corte com a furão correndo, folha de jornal, revista e televisão."""
import sys,os
_A=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[_A,_A+'/../../ep6-presos/motor']
from pec6 import *
import pec6 as _P,base,mais
base.C='/dev/shm/ep7/c/';mais.VV='/dev/shm/ep7/v/';V.clear();_P._SL.clear()
CR.update(rato1='Radio Free Asia',furaoreal='Pixabay',laguna='The Travel Show, BBC, 2026')
for _n in 'dwplano dwbar dwaer dwcastor dwcome dwbarr dwbarr2 dwriacho dwnada dwdique dwtronco dwcaido dwvale dwprojeto dwbrejo dwagua dwroi dwroi2 dwcorte'.split():CR[_n]='Focus on Europe, DW, 2025'
for _n in 'larporta larpasso larsenta larfoto larpreta lartapete larcara'.split():CR[_n]='LRT, 2026'
for _n in 'larmuro lardez larsono larpol larfach larnoite laranda'.split():CR[_n]='TVP Info, 2026'
for _n in 'rfabraco rfadet rfaplaca rfalinha rfaarr rfabota rfarato'.split():CR[_n]='Radio Free Asia'
for _n in 'bsobe baerea bpulo baves bave baer1 baer2 bfin bhom bhom2 bprep bbot blinha bperto blin2 brosto bbelo bsalto bfin3 bsplash baer3 bpuxa banda baer4 baer5 babre bdin baer6 banel bjoga brede bfin5 baer7 bsonar'.split():CR[_n]='The Travel Show, BBC, 2026'
for _n in 'mexmar varsovia vistula castorag castorneve tremalto tremverde babreal'.split():CR[_n]='Pixabay'
FC.update(jack='domínio público, c. 1885',felicia='Tim Fielding, Fermilab')
_LS='Luciano Silveira (litoral do RS), CC BY-SA 4.0';_JE='Jonathan L. Ehlert, CC BY-SA 4.0';_FO='Fábio Olmos, CC BY 4.0'
FC.update(p_revela=_LS,p_corre=_FO,p_cabeca=_LS,p_come=_JE,p_mae=_FO,p_turista='Vinicius S. Domingues, CC BY 4.0',p_caroba='Alessandher Piva, CC BY 4.0 (outro boto da região)',p_rio='William G. Borges, CC BY 4.0 (ilustrativa)',p_novo=_LS,p_vazio=_JE,p_feliz=_LS,p_volta=_LS,p_laguna=_JE,p_turva=_LS)
import functools
import json as _js
_CURTO={'U.S. Department of Energy':'Dep. de Energia dos EUA','SV1XV':'SV1XV'}
for _n,_v in _js.load(open(__file__.rsplit('/',1)[0]+'/real7.json')).items():FC['q_'+_n]=_CURTO.get(_v['autor'],_v['autor'])+', '+_v['lic']+(' (ilustrativa)' if _v['il'] else '')
MAD=(196,122,66)
# ---------------------------------------------------------------- gravata: desenhada depois do corpo e antes da cabeça
def gravata(c,P,cor=(214,34,60),lado=0.):
    t=math.radians(P.tomba);comp=196-P.agacha*18;qy=-20 if P.senta>.5 else -165+P.agacha*95;nx,ny=math.sin(t)*comp,qy-math.cos(t)*comp
    c.save();c.translate(nx,ny+34);c.rotate(P.tomba*.6+lado);col=skia.Path()
    for s in(-1,1):q=skia.Path();q.moveTo(0,8);q.lineTo(s*50,-22);q.lineTo(s*66,14);q.lineTo(s*24,40);q.close();c.drawPath(q,tin(ESC,1,12));c.drawPath(q,tin((248,248,255)))
    p=skia.Path();p.moveTo(-13,34);p.lineTo(13,34);p.lineTo(32,126);p.lineTo(0,160);p.lineTo(-32,126);p.close();no=skia.Path();no.moveTo(-22,2);no.lineTo(22,2);no.lineTo(14,38);no.lineTo(-14,38);no.close();c.drawPath(une(p,no),tin(ESC,1,15));c.drawPath(p,tin(cor));c.save();c.clipPath(p,True)
    for i in range(6):c.drawLine(-60,60+i*30,60,16+i*30,tin((255,206,60),1,8))
    c.restore();c.drawPath(p,tin(ESC,1,5));c.drawPath(no,tin(tuple(int(v*.82) for v in cor)));c.drawPath(no,tin(ESC,1,5));c.restore()
def chefe(c,p,x,y,s,**k):return desenha(c,p,x,y,s,entre=lambda k_:gravata(k_,p),**k)
# ---------------------------------------------------------------- sala de espera do RH (pintada uma vez)
PISO=842
_SALA={}
def _pinta_sala():
    s=skia.Surface(W+400,H+200);c=s.getCanvas();c.translate(200,100);g=skia.GradientShader.MakeLinear
    c.drawRect(skia.Rect.MakeLTRB(-200,-100,W+200,PISO),skia.Paint(Shader=g([P2(0,0),P2(0,PISO)],[skia.Color(255,222,150),skia.Color(240,178,96)])))
    for i in range(-2,26):c.drawRect(skia.Rect.MakeXYWH(i*96,-100,48,PISO),tin((255,236,186),.32))
    c.drawRect(skia.Rect.MakeLTRB(-200,560,W+200,PISO),skia.Paint(Shader=g([P2(0,560),P2(0,PISO)],[skia.Color(118,72,176),skia.Color(84,48,138)])))
    for i in range(-2,15):q=skia.Rect.MakeXYWH(i*170+18,598,134,200);c.drawRoundRect(q,8,8,tin((70,38,120)));c.drawRoundRect(q.makeOffset(5,6).makeInset(8,8),6,6,tin((104,62,162)))
    c.drawRect(skia.Rect.MakeLTRB(-200,548,W+200,572),tin((255,206,20)));c.drawLine(-200,548,W+200,548,tin(ESC,1,6));c.drawLine(-200,572,W+200,572,tin(ESC,1,6))
    c.drawRect(skia.Rect.MakeLTRB(-200,PISO,W+200,H+100),skia.Paint(Shader=g([P2(0,PISO),P2(0,H)],[skia.Color(152,112,196),skia.Color(70,42,116)])))
    c.save();c.clipRect(skia.Rect.MakeLTRB(-200,PISO,W+200,H+100))
    for i in range(-16,17):c.drawLine(W/2+i*150,PISO,W/2+i*330,H+100,tin((54,30,96),.5,4))
    for y in(PISO+30,PISO+82,PISO+170):c.drawLine(-200,y,W+200,y,tin((54,30,96),.5,4))
    c.restore();c.drawRect(skia.Rect.MakeLTRB(-200,PISO-26,W+200,PISO),tin((52,28,92)));c.drawLine(-200,PISO-26,W+200,PISO-26,tin(ESC,1,5));c.drawLine(-200,PISO,W+200,PISO,tin(ESC,1,7))
    # janela com persiana
    q=skia.Rect.MakeXYWH(90,96,430,330);c.drawRoundRect(q.makeOutset(26,26).makeOffset(8,12),10,10,macio(ESC,.35,10));c.drawRoundRect(q.makeOutset(26,26),10,10,tin(ESC));c.drawRoundRect(q.makeOutset(18,18),7,7,tin((250,246,236)));c.drawRect(q,skia.Paint(Shader=g([P2(0,96),P2(0,426)],[skia.Color(110,206,240),skia.Color(214,244,250)])))
    rg=np.random.default_rng(4);x=90
    while x<520:w_=int(rg.integers(40,78));h_=int(rg.integers(70,210));c.save();c.clipRect(q);c.drawRect(skia.Rect.MakeXYWH(x,426-h_,w_,h_),tin((92,140,190)));[c.drawRect(skia.Rect.MakeXYWH(x+8+a*18,426-h_+12+b*26,9,13),tin((236,246,214),.8)) for a in range((w_-12)//18) for b in range((h_-16)//26)];c.restore();x+=w_+6
    c.save();c.clipRect(q)
    for i in range(8):c.drawRect(skia.Rect.MakeXYWH(90,96+i*20,430,13),tin((255,250,236),.94));c.drawLine(90,109+i*20,520,109+i*20,tin((120,100,150),.6,2))
    c.restore();c.drawRect(q,tin(ESC,1,6))
    # porta do RH
    q=skia.Rect.MakeXYWH(1450,130,330,PISO-130);c.drawRect(skia.Rect.MakeLTRB(1416,96,1814,PISO),tin(ESC));c.drawRect(skia.Rect.MakeLTRB(1424,104,1806,PISO),tin((176,104,56)));c.drawRect(q,skia.Paint(Shader=g([P2(1450,0),P2(1780,0)],[skia.Color(214,136,76),skia.Color(170,98,52)])));c.drawRect(q,tin(ESC,1,7));v=skia.Rect.MakeXYWH(1500,190,230,270);c.drawRect(v.makeOutset(10,10),tin(ESC));c.drawRect(v,skia.Paint(Shader=g([P2(1500,190),P2(1730,460)],[skia.Color(226,246,246),skia.Color(166,206,214)])));texto(c,'RH',1615,372,150,(40,22,78),'Bangers');c.drawRoundRect(skia.Rect.MakeXYWH(1500,520,230,250),8,8,tin((148,82,42),1,8));c.drawCircle(1748,560,19,tin(ESC));c.drawCircle(1746,558,13,tin((255,214,80)))
    return s.makeImageSnapshot()
def sala(c,senha=None,g=0.,esc_=0.,relogio=True):
    if 'a' not in _SALA:_SALA['a']=_pinta_sala()
    c.drawImage(_SALA['a'],-200,-100)
    # relógio de parede
    c.save();c.translate(1240 if relogio else 9000,230);c.drawCircle(5,9,86,macio(ESC,.4,8));c.drawCircle(0,0,84,tin(ESC));c.drawCircle(0,0,74,tin((255,252,242)))
    for i in range(12):a=math.radians(i*30);c.drawLine(math.sin(a)*56,-math.cos(a)*56,math.sin(a)*67,-math.cos(a)*67,tin(ESC,1,6))
    for a,l,w_ in((math.radians(300+g*2),34,10),(math.radians(20+g*14),52,7)):c.drawLine(0,0,math.sin(a)*l,-math.cos(a)*l,tin(ESC,1,w_))
    c.drawCircle(0,0,8,tin(VERM));c.restore()
    # painel de senha
    q=skia.Rect.MakeXYWH(660,96,420,240);c.drawLine(760,-100,760,100,tin(ESC,1,16));c.drawLine(980,-100,980,100,tin(ESC,1,16));c.drawRoundRect(q.makeOutset(10,10).makeOffset(6,12),22,22,macio(ESC,.45,10));c.drawRoundRect(q.makeOutset(9,9),24,24,tin(ESC));c.drawRoundRect(q,18,18,tin((44,30,76)));c.drawRoundRect(skia.Rect.MakeXYWH(684,168,372,146),10,10,tin((22,8,16)));texto(c,'SENHA',870,150,60,BRA,'Bangers')
    if senha is not None:
        for a_,s_ in((.55,14),(1,0)):p=tin((255,70,50),a_);s_ and p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,s_));f=fonte(150,'Bangers');b=str(senha);c.drawString(b,870-f.measureText(b)/2,296,f,p)
    if esc_:c.drawRect(skia.Rect.MakeLTRB(-300,-200,W+300,H+300),tin((14,6,40),esc_))
CAND=['r_furao','r_castor','mexilhao','r_rato','r_babuino']
ALTC=dict(r_furao=440,r_castor=470,mexilhao=330,r_rato=350,r_babuino=600);XC=[215,545,850,1130,1475]
def luzteto(c,x,k,R=180):
    if k<=0:return
    q=skia.Path();q.addPoly([P2(x-50,-120),P2(x+50,-120),P2(x+R,PISO+40),P2(x-R,PISO+40)],True);c.drawPath(q,macio((255,240,170),.36*k,24));c.drawOval(skia.Rect.MakeLTRB(x-R,PISO+4,x+R,PISO+84),macio((255,240,170),.55*k,16))
def _cand(c,n,x,y,alt,esc_,rot,g):
    if n!='mexilhao':return bicho(c,n,x,y,alt,esc_,rot=rot)
    p=skia.Paint(ColorFilter=skia.ColorFilters.Blend(skia.Color(18,10,40),skia.BlendMode.kSrcIn)) if esc_>.5 else None
    c.saveLayer(paint=p) if p else c.save();c.drawRoundRect(skia.Rect.MakeLTRB(x-120,y-150,x+120,y),10,10,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(x-111,y-141,x+111,y),6,6,tin((196,122,66)));[c.drawLine(x-111,y-i*47,x+111,y-i*47,tin(ESC,.6,5)) for i in(1,2)];mexilhao(c,x,y-146,.92,.55+.35*math.sin(g*3),g);c.restore()
def candidatos(c,ent=lambda i:9.,luz=lambda i:1.,vis=range(5),num=True,g=0.):
    for i in vis:luzteto(c,XC[i],luz(i),150)
    for i in sorted(vis,key=lambda i:i==3):# o rato por último: o focinho não some atrás do babuíno
        u=ent(i)
        if u<=0:continue
        k=lim(u/.42);n=CAND[i];x=mix(-300,XC[i],suave(k)) if k<1 else XC[i];pul=abs(math.sin(k*math.pi*3))*36*(1-k*.3) if k<1 else 0;b=1+(.05*math.exp(-(u-.42)*9)*math.sin((u-.42)*30) if u>.42 else 0)+.010*math.sin(g*3+i*1.7);l=luz(i)
        c.drawOval(skia.Rect.MakeLTRB(x-125,PISO+34,x+125,PISO+70),macio((8,2,20),.62,10));_cand(c,n,x,PISO+54-pul,ALTC[n]*b,1-l,6*math.sin(k*math.pi*3)*(k<1),g)
        if num and u>.42:c.save();c.translate(x,PISO+124);c.drawRoundRect(skia.Rect.MakeLTRB(-69,-44,69,44),14,14,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(-61,-36,61,36),9,9,tin(AMAR if l>.5 else (44,30,76)));texto(c,str(6-i),0,27,76,ESC if l>.5 else BRA,'Bangers');c.restore()
# ---------------------------------------------------------------- cadeira de patrão, de costas
def poltrona(c,x,y,e,gira=0.,barb=0.):
    """(x,y) = chão embaixo do pé; vista de costas. gira = balanço lateral; barb = barbatana aparecendo atrás do encosto"""
    c.save();c.translate(x,y);c.scale(e,e);c.drawOval(skia.Rect.MakeLTRB(-260,-26,260,36),macio((8,2,20),.7,18))
    for a in(-190,-100,0,100,190):c.drawLine(0,-70,a,-14+abs(a)*-.05,tin(ESC,1,40));c.drawLine(0,-70,a,-14+abs(a)*-.05,tin((120,122,150),1,22));c.drawCircle(a,0,22,tin(ESC));c.drawCircle(a-3,-3,11,tin((90,90,120)))
    c.drawLine(0,-60,0,-190,tin(ESC,1,56));c.drawLine(0,-60,0,-190,tin((170,174,200),1,34));c.translate(gira*16,0);c.scale(1-.10*abs(gira),1)
    if barb>0:
        f=skia.Path();f.moveTo(-120,-690);f.cubicTo(-84,-790,-20,-862,62,-868);f.cubicTo(92,-868,92,-846,74,-820);f.cubicTo(46,-778,60,-734,104,-690);f.close();c.save();c.translate(0,230*(1-barb));c.drawPath(f,tin(ESC,1,26));c.drawPath(f,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(-60,-890),P2(90,-690)],[skia.Color(150,176,206),skia.Color(74,96,134)])));c.restore()
    for s in(-1,1):b=skia.Rect.MakeLTRB(s*250-44,-430,s*250+44,-350);c.drawLine(s*200,-230,s*250,-370,tin(ESC,1,40));c.drawRoundRect(b.makeOutset(9,9),44,44,tin(ESC));c.drawRoundRect(b,38,38,tin((66,34,40)))
    a=skia.Rect.MakeLTRB(-226,-300,226,-180);c.drawRoundRect(a.makeOutset(10,10),50,50,tin(ESC));c.drawRoundRect(a,44,44,tin((86,34,44)))
    p=skia.Path();p.moveTo(-196,-226);p.cubicTo(-250,-420,-236,-640,-176,-704);p.cubicTo(-120,-760,120,-760,176,-704);p.cubicTo(236,-640,250,-420,196,-226);p.cubicTo(120,-190,-120,-190,-196,-226);p.close();c.drawPath(p,tin(ESC,1,26));c.drawPath(p,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(-220,-740),P2(220,-220)],[skia.Color(178,66,72),skia.Color(122,38,54),skia.Color(70,20,38)],[0,.5,1])));c.save();c.clipPath(p,True)
    for i in range(-2,3):q=skia.Path();q.moveTo(i*88,-760);q.cubicTo(i*112,-560,i*112,-400,i*92,-200);c.drawPath(q,tin((58,14,30),.8,7));q.offset(6,0);c.drawPath(q,tin((226,120,116),.35,4))
    for y_ in(-620,-480,-340):
        for i in range(-2,3):c.drawCircle(i*104,y_,11,tin((52,12,28)));c.drawCircle(i*104-3,y_-3,5,tin((236,150,140),.8))
    c.restore();c.restore()
# ---------------------------------------------------------------- crachá
def _codigo(c,x,y,w,h,sem=3):
    rg=np.random.default_rng(sem);u=x
    while u<x+w-6:a=float(rg.choice([3,5,8,12]));c.drawRect(skia.Rect.MakeXYWH(u,y,a,h),tin(ESC));u+=a+float(rg.choice([4,6,9]))
def cracha(c,x,y,num,nome,linhas,retrato=None,rot=0.,e=1.,g=0.,cordao=True,cor=AMAR,patrao=None):
    """crachá deitado, pendurado pelo cordão. (x,y) = centro; gira em volta do clipe. linhas: [(rótulo,texto,tempo desde que entrou)]"""
    c.save();c.translate(x,y);c.scale(e,e);c.translate(0,-470);c.rotate(rot);c.translate(0,470)
    if cordao:
        for s in(-1,1):
            for co,w_ in((ESC,58),((112,58,190),42)):c.drawLine(s*250,-1500,s*12,-520,tin(co,1,w_))
            for i in range(9):v=i/9;c.drawCircle(mix(s*250,s*12,v),mix(-1500,-520,v),9,tin(AMAR))
        q=skia.Rect.MakeLTRB(-46,-548,46,-440);c.drawRoundRect(q.makeOutset(9,9),20,20,tin(ESC));c.drawRoundRect(q,14,14,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(-46,0),P2(46,0)],[skia.Color(240,244,252),skia.Color(130,136,164)])));c.drawCircle(0,-512,13,tin(ESC))
    q=skia.Rect.MakeLTRB(-690,-420,690,420);c.drawRoundRect(q.makeOffset(16,32),52,52,macio(ESC,.6,26));c.drawRoundRect(q.makeOutset(12,12),58,58,tin(ESC));c.drawRoundRect(q,48,48,tin((250,248,255)));c.save();rr=skia.Path();rr.addRoundRect(q,48,48);c.clipPath(rr,True);c.drawRect(skia.Rect.MakeLTRB(-690,-420,690,-262),tin(cor));reticula(c,150,-420,540,158,tuple(int(v*.82) for v in cor[:3]),.55,20);c.drawRect(skia.Rect.MakeLTRB(-690,352,690,420),tin((74,38,140)));c.restore();c.drawLine(-690,-262,690,-262,tin(ESC,1,7));c.drawLine(-690,352,690,352,tin(ESC,1,6))
    c.drawRoundRect(skia.Rect.MakeLTRB(-74,-446,74,-412),17,17,tin(ESC))
    texto(c,'CRACHÁ',-640,-300,112,ESC,'Bangers','e');texto(c,f'VAGA {num}',640,-300,112,ESC,'Bangers','d')
    r_=skia.Rect.MakeLTRB(-640,-214,-250,238);c.drawRoundRect(r_.makeOutset(10,10),16,16,tin(ESC));c.save();c.clipRect(r_,True)
    if retrato:retrato(c,r_)
    c.restore();_codigo(c,-640,266,390,62)
    if nome:tm=128;
    while nome and base.larg(nome,tm,'Bangers',0)>860:tm-=4
    if nome:texto(c,nome,-196,-140,tm,(74,38,140),'Bangers','e')
    for i,(a,b,u) in enumerate(linhas):
        yy=-76+i*146
        if u<=0:continue
        texto(c,a,-196,yy,46,(136,86,196),'Bangers','e',a=min(1,u*9));tm=88
        while base.larg(b,tm,'Bangers',0)>850:tm-=4
        n=max(1,int(len(b)*min(1,u/.34)+.5));texto(c,b[:n],-196,yy+90,tm,ESC,'Bangers','e')
    if patrao is not None and patrao>0:
        yy=-76+len(linhas)*146;texto(c,'PATRÃO',-196,yy,46,(210,30,60),'Bangers','e',a=min(1,patrao*9));c.drawLine(-196,yy+76,mix(-196,640,sai(r(patrao,.05,.5))),yy+76,tin(ESC,1,8))
    c.restore()
def fotinha(n,alt=430,dy=8.,cor=((150,214,226),(86,150,190))):
    def f(c,q):c.drawRect(q,skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,q.top()),P2(0,q.bottom())],[skia.Color(*cor[0]),skia.Color(*cor[1])])));bicho(c,n,q.centerX(),q.bottom()+dy,alt,0)
    return f
def retrato(n,z=1.,cx=.5,cy=.5):
    """foto real enchendo o quadrinho (crachá, moldura)"""
    def f(c,q):
        if ('ret',n) not in _P._SL:_P._SL['ret',n]=skia.Image.fromarray(np.ascontiguousarray(np.dstack([img(n),np.full(img(n).shape[:2],255,np.uint8)])),skia.ColorType.kRGBA_8888_ColorType)
        s=_P._SL['ret',n];e=max(q.width()/s.width(),q.height()/s.height())*z;w,h=q.width()/e,q.height()/e;x=min(max(cx*s.width()-w/2,0),s.width()-w);y=min(max(cy*s.height()-h/2,0),s.height()-h);c.drawImageRect(s,skia.Rect.MakeXYWH(x,y,w,h),q,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear))
    return f
# ---------------------------------------------------------------- bicho que ondula ao correr (malha)
_RX=skia.ColorFilters.Matrix([-.10,-.18,-.04,0,.42, -.22,-.42,-.08,0,.92, -.24,-.46,-.09,0,1.10, 0,0,0,1,0])
def corre(c,n,x,y,alt,g,amp=.10,rx=0.,flip=False,freq=2.6,vira=0.,op=1.):
    """(x,y) = meio do corpo no chão. a onda anda do focinho para o rabo; o corpo encolhe e estica junto"""
    if n not in _P._SL:_P._SL[n]=skia.Image.fromarray(np.ascontiguousarray(rec(n)),skia.ColorType.kRGBA_8888_ColorType,skia.AlphaType.kPremul_AlphaType)
    s=_P._SL[n];w,h=s.width(),s.height();N=28;f=2*math.pi*freq*g;k=1+.05*math.sin(f+.6);pos=[];tex=[];idx=[]
    for i in range(N+1):
        u=i/N;d=amp*h*math.sin(f+(u-1)*4.2)*(.55+.45*u)*-1-amp*h*.55*max(0,math.sin(f))
        for v in(0,1):pos.append(skia.Point((u-.5)*w*k,(v-1)*h+d));tex.append(skia.Point(u*w,v*h))
        if i<N:a=i*2;idx+=[a,a+1,a+2,a+1,a+3,a+2]
    e=alt/h;c.save();c.translate(x,y);c.rotate(vira);c.scale(-e if flip else e,e);sh=s.makeShader(skia.TileMode.kDecal,skia.TileMode.kDecal,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear));vt=skia.Vertices(skia.Vertices.kTriangles_VertexMode,pos,tex,[skia.ColorWHITE]*len(pos),idx)
    if rx<1:c.drawVertices(vt,skia.Paint(AntiAlias=True,Shader=sh,Alphaf=op*(1-rx)))
    if rx>0:
        c.saveLayer(paint=skia.Paint(ImageFilter=skia.ImageFilters.Blur(18,18),BlendMode=skia.BlendMode.kScreen,Alphaf=.6*rx*op));c.drawVertices(vt,skia.Paint(Shader=sh,ColorFilter=_RX));c.restore();c.drawVertices(vt,skia.Paint(AntiAlias=True,Shader=sh,ColorFilter=_RX,Alphaf=rx*op))
    c.restore();b=f+(-.0)*4.2;return y+e*(-amp*h*math.sin(f+(.80-1)*4.2)*.91-amp*h*.55*max(0,math.sin(f)))   # chão deslocado perto do pescoço
# ---------------------------------------------------------------- cano em corte
def cano(c,x0,x1,y,R,g=0.,rx=False,dentro=None,anda=0.,limpo=1.,flange=620,boca0=False,boca1=False):
    """cano deitado cortado ao meio: vê-se por dentro. dentro(c) desenha o que corre lá. anda = deslocamento das emendas"""
    G=skia.GradientShader.MakeLinear;Q=skia.Rect.MakeLTRB(x0,y-R,x1,y+R)
    if rx:c.drawRect(Q,skia.Paint(Shader=G([P2(0,y-R),P2(0,y+R)],[skia.Color(40,110,190,150),skia.Color(8,26,66,190),skia.Color(40,110,190,150)],[0,.5,1])))
    else:
        c.drawRect(Q.makeOffset(0,26),macio(ESC,.45,20));c.drawRect(Q,skia.Paint(Shader=G([P2(0,y-R),P2(0,y+R)],[skia.Color(52,58,92),skia.Color(104,114,156),skia.Color(152,164,204),skia.Color(96,104,146)],[0,.33,.72,1])))
        c.save();c.clipRect(Q)
        for i in range(-1,int((x1-x0)/150)+3):xx=x0+((i*150-anda)%((x1-x0)+300))-150;c.drawLine(xx,y-R,xx-24,y+R,tin((40,44,78),.16,5))
        c.drawRect(skia.Rect.MakeLTRB(x0,y+R*.30,x1,y+R*.40),tin(BRA,.25));c.restore()
    if dentro:c.save();c.clipRect(Q);dentro(c);c.restore()
    es=.17*R
    for s in(-1,1):# parede do cano, em corte
        a=skia.Rect.MakeLTRB(x0,y+s*R-(es if s<0 else 0),x1,y+s*R+(0 if s<0 else es))
        if rx:c.drawRect(a,tin((26,74,136)));[c.drawLine(x0,yy,x1,yy,macio(RXC_,.7,8,12)) or c.drawLine(x0,yy,x1,yy,tin((222,248,255),1,5)) for yy in(a.top(),a.bottom())]
        else:c.drawRect(a,skia.Paint(Shader=G([P2(0,a.top()),P2(0,a.bottom())],[skia.Color(226,232,248),skia.Color(130,138,176)])));c.save();c.clipRect(a);[c.drawLine(xx,a.bottom()+4,xx+es+8,a.top()-4,tin((70,74,116),.5,4)) for xx in np.arange(x0-60-(anda%26),x1+60,26)];c.restore();c.drawLine(x0,a.top(),x1,a.top(),tin(ESC,1,8));c.drawLine(x0,a.bottom(),x1,a.bottom(),tin(ESC,1,8))
    xx=x0+(flange-anda%flange)
    while xx<x1-30:
        for s in(-1,1):
            a=skia.Rect.MakeLTRB(xx-34,y+s*R-(es*1.9 if s<0 else 0),xx+34,y+s*R+(0 if s<0 else es*1.9))
            if rx:c.drawRoundRect(a,8,8,tin((30,84,150)));c.drawRoundRect(a,8,8,tin((222,248,255),1,5))
            else:c.drawRoundRect(a,8,8,tin((176,184,214)));c.drawRoundRect(a,8,8,tin(ESC,1,7));c.drawCircle(xx,a.centerY(),10,tin(ESC));c.drawCircle(xx-2,a.centerY()-2,5,tin((236,240,250)))
        xx+=flange
RXC_=(150,232,255)
def cordao(c,x0,x1,y,g,cor=(235,60,70),larg_=9,rx=False,onda=8.):
    p=skia.Path();p.moveTo(x0,y)
    for i in range(1,41):u=i/40;p.lineTo(mix(x0,x1,u),y+onda*math.sin(u*(x1-x0)/110-g*9)*(1-u)**.3)
    if rx:c.drawPath(p,macio((255,150,120),.8,9,larg_+10));c.drawPath(p,tin((255,226,190),1,larg_*.8))
    else:c.drawPath(p,tin(ESC,1,larg_+10));c.drawPath(p,tin(cor,1,larg_))
def sujeira(c,x0,x1,y,n,k,sem=5,anda=0.):
    """aparas e pó no fundo do cano; k(xx) 0..1 = ainda está lá"""
    rg=np.random.default_rng(sem);L=x1-x0
    for i in range(n):
        xx=x0+(rg.uniform(0,L)-anda)%L;t_=rg.integers(0,3);a=k(xx);rr=rg.uniform(7,17);yy=y-rr*.5-rg.uniform(0,10);an=rg.uniform(0,360)
        if a<=0:continue
        c.save();c.translate(xx,yy);c.rotate(an);c.scale(a,a)
        if t_==0:q=skia.Path();q.addArc(skia.Rect.MakeLTRB(-rr,-rr*.7,rr,rr*.7),0,265);c.drawPath(q,tin(ESC,1,12));c.drawPath(q,tin((236,196,110),1,6))
        else:q=skia.Path();q.addPoly([P2(-rr*.8,-rr*.3),P2(rr*.1,-rr*.7),P2(rr*.8,0),P2(rr*.2,rr*.6),P2(-rr*.6,rr*.4)],True);c.drawPath(q,tin(ESC,1,7));c.drawPath(q,tin((138,92,60) if t_==1 else (96,90,110)))
        c.restore()
# ---------------------------------------------------------------- jornal, revista, televisão (foto real dentro)
def _linhas(c,x,y,w,n,passo=24,sem=1,cor=(60,50,80)):
    rg=np.random.default_rng(sem)
    for i in range(n):c.drawRect(skia.Rect.MakeXYWH(x,y+i*passo,w*(rg.uniform(.45,.8) if i%6==5 else 1),7),tin(cor,.55))
def jornal(c,x,y,e,rot,n):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);q=skia.Rect.MakeLTRB(-430,-520,430,520);c.drawRect(q.makeOffset(14,26),macio(ESC,.55,20));c.drawRect(q.makeOutset(8,8),tin(ESC));c.drawRect(q,tin((240,232,212)));texto(c,'JORNAL',0,-396,150,ESC,'Bangers');c.drawLine(-400,-370,400,-370,tin(ESC,1,7));c.drawLine(-400,-356,400,-356,tin(ESC,1,3));texto(c,'A RAINHA DO CANO',0,-262,112,ESC,'Bangers');f=skia.Rect.MakeLTRB(-400,-226,60,374);c.save();c.clipRect(f);foto_em(n,.47,.42,1.2)(c,f);c.restore();c.drawRect(f,tin(ESC,1,6));_linhas(c,92,-220,308,25);_linhas(c,-400,404,800,4,26,2);c.restore()
def revista(c,x,y,e,rot,n):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);q=skia.Rect.MakeLTRB(-380,-500,380,500);c.drawRoundRect(q.makeOffset(14,26),10,10,macio(ESC,.55,20));c.drawRoundRect(q.makeOutset(9,9),12,12,tin(ESC));c.save();c.clipRect(q);foto_em(n,.46,.44,1.28)(c,q);c.drawRect(skia.Rect.MakeLTRB(-380,-500,380,-318),tin((206,30,54)));c.drawRect(skia.Rect.MakeLTRB(-380,372,380,500),tin(AMAR));c.restore();c.drawRect(q,tin(ESC,1,6));texto(c,'REVISTA',0,-352,170,BRA,'Bangers');texto(c,'ELA CABE NO CANO!',0,466,92,ESC,'Bangers');c.restore()
def televisor(c,x,y,e,n,g,z=1.):
    c.save();c.translate(x,y);c.scale(e,e)
    for s in(-1,1):c.drawLine(0,-360,s*210,-620,tin(ESC,1,20));c.drawLine(0,-360,s*210,-620,tin((200,204,224),1,9));c.drawCircle(s*210,-620,18,tin(ESC));c.drawLine(s*300,320,s*350,470,tin(ESC,1,44));c.drawLine(s*300,320,s*350,470,tin((140,84,48),1,26))
    q=skia.Rect.MakeLTRB(-560,-380,560,360);c.drawRoundRect(q.makeOffset(14,28),60,60,macio(ESC,.55,22));c.drawRoundRect(q.makeOutset(11,11),64,64,tin(ESC));c.drawRoundRect(q,54,54,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([P2(0,-380),P2(0,360)],[skia.Color(222,142,78),skia.Color(142,80,44)])));t_=skia.Rect.MakeLTRB(-500,-320,300,300);p=skia.Path();p.addRoundRect(t_,86,86);c.drawPath(p,tin(ESC,1,26));c.save();c.clipPath(p,True);foto_em(n,.45,.36,z)(c,t_);c.drawRect(t_,tin((90,140,200),.12))
    for yy in range(-320,300,10):c.drawLine(-500,yy,300,yy,tin((10,10,40),.13,3))
    b=skia.Path();b.moveTo(-440,-300);b.quadTo(-140,-330,40,-300);b.lineTo(-120,-60);b.quadTo(-330,-90,-460,-40);b.close();c.drawPath(b,tin(BRA,.10));c.restore();c.drawPath(p,tin(ESC,1,9))
    for i,yy in enumerate((-220,-60)):c.drawCircle(430,yy,56,tin(ESC));c.drawCircle(430,yy,46,tin((250,236,206)));a=math.radians(40+i*70+(math.sin(g*2)*10 if i else 0));c.drawLine(430,yy,430+math.cos(a)*34,yy+math.sin(a)*34,tin(ESC,1,11))
    for i in range(6):c.drawLine(370,70+i*34,490,70+i*34,tin(ESC,.9,12))
    c.restore()

# ---------------------------------------------------------------- mexilhão que abre a boca (desenhado)
@functools.lru_cache(1)
def _casca_real():
    """a concha é foto de um mexilhão de água doce de verdade (c/mexn1.npy)"""
    return skia.Image.fromarray(np.ascontiguousarray(np.load('/dev/shm/ep7/c/r_concha.rgba.npy')),skia.ColorType.kRGBA_8888_ColorType)
def mexilhao(c,x,y,e,abre=.5,g=0.,ox=0.,pisca=0.):
    """(x,y) = base. concha deitada, de perfil; a metade de cima levanta e mostra o bicho com dois olhos"""
    c.save();c.translate(x,y);c.scale(e,e);G=skia.GradientShader.MakeLinear;a=-26*abre
    def casca(cima):
        p=skia.Path();s=-1 if cima else 1;p.moveTo(-165,0);p.cubicTo(-150,s*70,-70,s*112,30,s*104);p.cubicTo(118,s*96,172,s*52,176,0);p.cubicTo(110,s*14,-90,s*14,-165,0);p.close();return p
    def pinta(cima):
        p=casca(cima);s=-1 if cima else 1;c.drawPath(p,tin(ESC,1,20));c.save();c.clipPath(p,True);im=_casca_real();c.save();c.scale(1,s*(-1 if cima else 1) if 0 else (1 if cima else -1));c.drawImageRect(im,skia.Rect.MakeWH(im.width(),im.height()*.80),skia.Rect.MakeLTRB(-172,-112,184,8),skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear),skia.Paint(AntiAlias=True));c.restore();c.drawPath(p,G([P2(0,s*112),P2(0,0)],[skia.Color(10,6,20,70 if cima else 190),skia.Color(10,6,20,0 if cima else 110)]) if 0 else skia.Paint(AntiAlias=True,Shader=G([P2(0,s*112),P2(0,0)],[skia.Color(10,6,20,60 if cima else 170),skia.Color(10,6,20,0 if cima else 90)])));c.restore();c.drawPath(p,tin(ESC,1,6));return
        c.save();c.clipPath(p,True)
        for i in range(1,6):q=skia.Path();f=i/6;q.moveTo(-165,0);q.cubicTo(-150+40*(1-f),s*70*f,-70,s*112*f,30,s*104*f);q.cubicTo(118*(.6+.4*f),s*96*f,176*(.7+.3*f),s*52*f,176*(.72+.28*f),0);c.drawPath(q,tin((40,34,24),.55,5));q.offset(0,-s*5);c.drawPath(q,tin((206,200,130),.35,3))
        c.restore();c.drawPath(p,tin(ESC,1,6))
    c.translate(0,-96)
    m=skia.Path();m.moveTo(-150,2);m.cubicTo(-90,-60*abre-14,60,-120*abre-16,168,-66*abre-4);m.lineTo(172,6);m.cubicTo(90,20,-80,20,-150,2);m.close();c.drawPath(m,tin(ESC,1,16));c.drawPath(m,tin((60,24,44)));c.save();c.clipPath(m,True);l=skia.Path();l.moveTo(-140,16)
    for i in range(12):xx=-140+i*28;l.quadTo(xx+7,-20-26*abre*math.sin(math.pi*min(1,(i+1)/10))-6*math.sin(g*4+i),xx+28,-6-24*abre*math.sin(math.pi*min(1,(i+1)/10)))
    l.lineTo(200,30);l.lineTo(-140,30);l.close();c.drawPath(l,tin((250,176,150)));c.drawPath(l,tin(ESC,1,5));c.restore()
    pinta(False);c.save();c.translate(-165,0);c.rotate(a);c.translate(165,0);pinta(True);c.restore()
    for sx in(48,118):# olhos na abertura
        yy=-30-46*abre;r_=25;c.drawCircle(sx,yy,r_+7,tin(ESC));c.drawCircle(sx,yy,r_,tin(BRA))
        if pisca>.5:c.drawCircle(sx,yy,r_,tin((250,176,150)));c.drawLine(sx-r_,yy,sx+r_,yy,tin(ESC,1,6))
        else:c.drawCircle(sx+9*ox,yy+3,11,tin(ESC));c.drawCircle(sx+9*ox-4,yy-2,4,tin(BRA))
    c.restore()
