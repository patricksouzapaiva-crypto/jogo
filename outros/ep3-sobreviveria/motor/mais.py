"""Peças do episódio 3 inteiro: vídeos reais com crédito, clima de cada lugar, relógio, termômetro, dias, linha do coração, pergunta A/B e lâmpada que apaga."""
from cenas import *
from cenas import _varal,_VX,_masc,_pl
import cenas
class _V(dict):
    def __missing__(s,n):s[n]=Video(VV+n+'.mp4');return s[n]
V=_V(V)
PX=lambda a:a+', Pixabay'
CR={'tromso':PX('minehart'),'lofoten':PX('Simplyart4794'),'esqui':PX('JD_Studio'),'riachogelo':PX('adege'),'heliamarelo':PX('BuonoDelTesoro'),'cirurgia':PX('SkinClinicISB'),'amazonia':PX('Drone_Aventura'),'riachomata':PX('Joe_hackney'),'tartaruga':PX('lainguyen1986'),'navioreal':PX('Engin_Akyurt'),'marescuro':PX('RostislavUzunov'),'temporal':PX('JoshuaWoroniecki'),'coqueiros':PX('Relaxing_Guru'),'cobrareal':PX('FestiMania'),'rebocador':PX('Nica_sjs'),'mergulhoreal':PX('Vimeo-Free-Videos'),'neve':PX('invisiblepower')}
for n in('acel1','acel2','acel3','acel4'):CR[n]='Tevatron Tour, Fermilab'
for n in('lab1','anelanim','tracos','medidor','sala','pacientelab','exame'):CR[n]='Brookhaven Spectrum, 1967'
for n in('voo','copareal','mata1','mata2','painel','poltrona','familia','rio1','copa3','anda1','anda2','riacho','fuselagem','barcoreal','volta2r','homemreal'):CR[n]='Wings of Hope, Werner Herzog, 1998'
for n in('chegada','jose','joseconves','barcosmex','lancha','fotojovem','maepraia'):CR[n]='BBC News, 2014'
for n in('reboc3d','casco3d','harrisonagua','arnes'):CR[n]='Disrupt / DCN Diving'
def real(T,n,t,ss=0.,vel=1.,z0=1.03,z1=1.09,d=2.5,cx=.5,cy=.5,nit=.3,cor=.12,brilho=1.,vin=.45,corta=True,cred=True):
    """trecho real curto, sem som, com aproximação lenta e a fonte escrita na tela"""
    k=lim(t/d);V[n](T,ss/ vel+t,vel,brilho,mix(z0,z1,k),cx,cy,nit=nit,cor=cor);vinheta(T.a,vin)
    if corta:corte(T,t,0,60,.09)
    if cred:credito(T.c,CR[n],t+.05)
# ---------------------------------------------------------------- clima
def neveca(c,t,n=90,vel=150,vento=70,sem=7,a=.85,rmax=9):
    rg=np.random.default_rng(sem)
    for i in range(n):
        p=rg.uniform(.25,1);x0,y0=rg.uniform(0,W+300),rg.uniform(0,H+80);y=(y0+t*vel*p*(1+p))%(H+80)-40;x=(x0-t*vento*p+26*p*math.sin(t*1.3+i))%(W+300)-150;R=rmax*p
        q=tin(BRA,a*(.35+.65*p));p>.8 and q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,R*.45));c.drawCircle(float(x),float(y),float(R),q)
def motas(c,t,n=40,cor=(255,240,190),sem=9,a=.6,rmax=5,sobe=16):
    """poeira que flutua na luz"""
    rg=np.random.default_rng(sem)
    for i in range(n):
        x,y=rg.uniform(0,W),rg.uniform(0,H);R=rg.uniform(1.4,rmax);X=(x+40*math.sin(t*.35+i)+t*9)%W;Y=(y-t*sobe*R/3)%H;q=tin(cor,a*(.5+.5*math.sin(t*1.7+i*2.1))**1.5);q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,R*.6));c.drawCircle(float(X),float(Y),float(R),q)
def folhas(c,t,n=12,sem=4,cor=((70,150,60),(120,180,60),(40,110,60)),vel=130):
    rg=np.random.default_rng(sem)
    for i in range(n):
        x,y,s=rg.uniform(-100,W),rg.uniform(0,H+200),rg.uniform(10,24);Y=(y+t*vel*rg.uniform(.6,1.2))%(H+160)-80;X=x+60*math.sin(t*1.1+i);c.save();c.translate(X,Y);c.rotate(t*90*rg.uniform(-1,1)+i*40);c.scale(1,.55+.3*math.sin(t*2+i));p=skia.Path();p.moveTo(-s*1.6,0);p.quadTo(0,-s,s*1.6,0);p.quadTo(0,s,-s*1.6,0);c.drawPath(p,tin(ESC,1,6));c.drawPath(p,tin(cor[i%3]));c.restore()
def tinge(T,cor,k):
    if k>0:q=T.a[...,:3];q[:]=cv2.addWeighted(q,1-k,(q*(np.array(cor,np.float32)/255)).astype(np.uint8),k,0)
def cinza(T,k,e=1.):
    if k>0:q=T.a[...,:3];m=q.mean(2,keepdims=True);q[:]=((q*(1-k)+m*k)*e).clip(0,255).astype(np.uint8)
def halo(c,x,y,R,cor,a=1.):c.drawCircle(x,y,R,skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kScreen,Shader=skia.GradientShader.MakeRadial(P2(x,y),max(1,R),[skia.Color(*cor,int(255*lim(a))),skia.Color(*cor,0)])))
def palpebras(c,k):
    """k 1 = fechado, 0 = aberto"""
    if k<=0:return
    h=H*.56*k
    for s in(0,1):p=skia.Path();y0=-20 if s==0 else H+20;y1=h if s==0 else H-h;p.moveTo(-50,y0);p.lineTo(-50,y1);p.quadTo(W/2,y1+(170 if s==0 else -170)*(1-k*.6),W+50,y1);p.lineTo(W+50,y0);p.close();c.drawPath(p,tin((0,0,0)))
def iris(c,x,y,R,cor=ESC):
    """tudo preto menos um círculo"""
    p=skia.Path();p.addRect(skia.Rect.MakeLTRB(-50,-50,W+50,H+50));p.addCircle(x,y,max(0,R));p.setFillType(skia.PathFillType.kEvenOdd);c.drawPath(p,tin(cor))
# ---------------------------------------------------------------- medidores
def ficha(c,q,cor=(30,16,58),bor=AMAR,rr=30):
    c.drawRoundRect(q.makeOffset(9,13),rr,rr,tin(ESC,.55));c.drawRoundRect(q.makeOutset(8,8),rr+6,rr+6,tin(ESC));c.drawRoundRect(q,rr,rr,tin(cor));c.drawRoundRect(q.makeInset(10,10),rr-8,rr-8,tin(bor,1,5))
def crono(c,mi,t,g,x=250,y=150,e=1.,parado=False,uni='MIN',cor=CIANO):
    """relógio do caso: ponteiro que corre e o número de minutos"""
    if t<=0:return
    k=elast(t,2.6,7)*e;c.save();c.translate(x,y);c.scale(k,k);c.rotate(-2);ficha(c,skia.Rect.MakeLTRB(-200,-84,200,84),bor=cor);c.save();c.translate(-118,0);c.drawCircle(0,0,58,tin(ESC));c.drawCircle(0,0,50,tin(BRA))
    for i in range(12):a=i*math.pi/6;c.drawLine(math.cos(a)*38,math.sin(a)*38,math.cos(a)*46,math.sin(a)*46,tin(ESC,1,5))
    a=math.radians(mi*6-90);c.drawLine(0,0,math.cos(a)*36,math.sin(a)*36,tin(VERM,1,8));c.drawCircle(0,0,7,tin(ESC));c.restore()
    letreiro(c,f'{int(mi)}',22 if mi<100 else 30,44,124,BRA,cor2=(200,240,255),rot=0,t=9,fundo=None);letreiro(c,uni,134,36,58,cor,rot=0,t=9,fundo=None);c.restore()
def termo(c,v,x,y,e,t,lo=10.,hi=40.):
    """termômetro grande; v em graus"""
    if t<=0:return
    k=elast(t,2.4,7)*e;f=lim((v-lo)/(hi-lo));q=lambda a,b:tuple(int(mix(i,j,lim((v-13)/20))) for i,j in zip(a,b));co=q((40,140,255),(255,60,60));c.save();c.translate(x,y);c.scale(k,k)
    tubo=skia.Path();tubo.addRoundRect(skia.Rect.MakeLTRB(-46,-400,46,250),46,46);bul=oval(0,300,92,92);u=une(tubo,bul);s=skia.Path(u);s.offset(12,16);c.drawPath(s,tin(ESC,.5));c.drawPath(u,tin(ESC,1,30));c.drawPath(u,tin((226,240,255)))
    top=mix(200,-360,f);c.drawPath(oval(0,300,72,72),tin(co));c.drawRoundRect(skia.Rect.MakeLTRB(-24,top,24,300),24,24,tin(co));c.drawPath(oval(-26,270,18,26,28),tin(BRA,.65));c.drawLine(-32,-350,-32,190,tin(BRA,.8,7))
    for i in range(7):yy=mix(200,-360,i/6);c.drawLine(52,yy,86 if i%2==0 else 72,yy,tin(ESC,1,16));c.drawLine(52,yy,84 if i%2==0 else 70,yy,tin(BRA,1,6))
    c.restore();return x,y+k*top,co
def folhinha(c,txt,x,y,e,t,sub='DIA',vira=0.,rot=-3,cor=VERM):
    """folha de calendário; vira 0..1 arranca a folha de cima"""
    if t<=0:return
    k=elast(t,2.6,7)*e;c.save();c.translate(x,y);c.scale(k,k);c.rotate(rot);q=skia.Rect.MakeLTRB(-170,-190,170,190);c.drawRoundRect(q.makeOffset(12,16),22,22,tin(ESC,.55));c.drawRoundRect(q.makeOutset(9,9),28,28,tin(ESC));c.drawRoundRect(q,20,20,tin((250,246,234)))
    def folha(tx,a=1.):
        c.drawRoundRect(q,20,20,tin((250,246,234),a));c.save();c.clipRect(skia.Rect.MakeLTRB(-170,-190,170,-106));c.drawRoundRect(q,20,20,tin(cor,a));c.restore();letreiro(c,sub,0,-122,66,BRA,rot=0,t=9,fundo=None,borda=tuple(int(v*.5) for v in cor));letreiro(c,tx,-4,112,200 if len(tx)<3 else 150,ESC,cor2=ESC,borda=(250,246,234),rot=0,t=9,fundo=None)
    a,b=txt if isinstance(txt,tuple) else (txt,txt);folha(b)
    if vira<1 and a!=b:c.save();c.translate(260*vira,-420*vira*vira+60*vira);c.rotate(50*vira);c.drawRoundRect(q.makeOutset(5,5),24,24,tin(ESC,1-vira**3));folha(a,1-vira**3);c.restore()
    for l in(-90,90):c.drawCircle(l,-190,17,tin(ESC));c.drawRoundRect(skia.Rect.MakeLTRB(l-7,-222,l+7,-180),7,7,tin((200,204,220)))
    c.restore()
def lua(c,x,y,R,cresc=1.,a=1.):
    """lua cheia de desenho com crateras; cresc 0..1 fina a cheia"""
    halo(c,x,y,R*2.1,(190,210,255),.42*a);c.drawCircle(x,y,R*1.05,tin(ESC,a));c.drawCircle(x,y,R,tin((246,244,226),a))
    for u,v,s in((-.35,-.30,.20),(.28,-.10,.26),(-.12,.40,.17),(.42,.45,.12),(-.58,.18,.10),(.12,-.60,.11)):c.drawCircle(x+u*R,y+v*R,s*R,tin((214,212,200),a));c.drawCircle(x+u*R-s*R*.18,y+v*R-s*R*.18,s*R*.78,tin((230,228,214),a))
    if cresc<1:p=skia.Path();p.addCircle(x-R*2.1*cresc,y,R*1.02);q=skia.Path();q.addCircle(x,y,R*1.02);p=skia.Op(q,p,skia.PathOp.kIntersect_PathOp);c.drawPath(p,tin((24,22,60),.92*a))
def _qrs(u):
    """uma batida, u em 0..1"""
    g=lambda m,s,h:h*math.exp(-((u-m)/s)**2);return g(.22,.035,.12)-g(.36,.012,.18)+g(.40,.014,1.)-g(.445,.014,.32)+g(.66,.05,.22)
def coracao_linha(c,x0,x1,y,amp,t,vel=620.,batidas=(),cor=(90,255,140),larg_=11):
    """linha de monitor desenhada da esquerda para a direita; batidas: segundos em que o coração bate (t relativo)"""
    p=skia.Path();xe=min(x1,x0+t*vel);n=max(2,int((xe-x0)/4))
    for i in range(n+1):
        x=x0+(xe-x0)*i/n;s=(x-x0)/vel;v=0
        for b in batidas:
            u=(s-b)/.62+.0
            if 0<=u<=1:v+=_qrs(u)
        (p.moveTo if i==0 else p.lineTo)(x,y-v*amp)
    g_=tin(cor,.6,larg_*3.2);g_.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,larg_*1.6));c.drawPath(p,g_);c.drawPath(p,tin(cor,1,larg_));c.drawPath(p,tin(BRA,.85,larg_*.36))
    if xe<x1:halo(c,xe,y,60,cor,.9);c.drawCircle(xe,y,larg_*.9,tin(BRA))
def grade_mon(c,cor=(40,120,90),a=.22,g=0.):
    for i in range(0,W+1,80):c.drawLine(i,0,i,H,tin(cor,a if i%400 else a*2.2,2))
    for i in range(0,H+1,80):c.drawLine(0,i,W,i,tin(cor,a if i%400 else a*2.2,2))
def perfil(c,x,y,e,cor=(120,190,255),a=1.,cheio=.16):
    """cabeça de perfil, olhando para a direita, só contorno de raio X (ninguém em particular)"""
    p=skia.Path();p.moveTo(-150,330);p.cubicTo(-150,250,-160,200,-200,140);p.cubicTo(-290,20,-270,-190,-110,-270);p.cubicTo(40,-340,210,-280,236,-130);p.cubicTo(242,-90,232,-70,240,-44);p.lineTo(292,44);p.cubicTo(300,62,276,70,254,74);p.lineTo(262,112);p.lineTo(244,126);p.lineTo(256,150);p.cubicTo(262,214,220,232,150,220);p.cubicTo(110,214,96,240,100,330)
    c.save();c.translate(x,y);c.scale(e,e);c.drawPath(p,tin(cor,cheio*a));g_=tin(cor,.7*a,26);g_.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,14));c.drawPath(p,g_);c.drawPath(p,tin(BRA,a,8));b=skia.Path();b.addOval(skia.Rect.MakeLTRB(-190,-232,176,40));c.drawPath(b,tin(cor,.7*a,5));c.drawPath(oval(168,-46,17,11),tin(cor,.8*a,5));c.drawPath(oval(-30,40,24,38),tin(cor,.8*a,5));c.restore()
# ---------------------------------------------------------------- pergunta, resposta e lâmpada
def _met(T,n,lado,t,cx,z,cin=0.,brilho=1.,fx=None):
    B=Tela();m=camera(B,n,cx,.5,z,dx=10*math.sin(t*.7+lado),dz=.05*math.sin(t*.4),brilho=brilho);fx and fx(B,m);cin and cinza(B,.8*cin,1-.45*cin);return B.a[...,:3]
def dilema(T,t,g,A,B,div=960.,certo=0,k=0.):
    """A, B: dict(n=imagem, cx, z, brilho, fx). certo 1 = A ganha (B fica cinza), -1 = B ganha"""
    sh=(div-960)/2;a=_met(T,A['n'],0,t,A.get('cx',.5),A.get('z',1.),k if certo<0 else 0,A.get('brilho',1.05),A.get('fx'));b=_met(T,B['n'],1,t,B.get('cx',.5),B.get('z',1.),k if certo>0 else 0,B.get('brilho',1.),B.get('fx'));R=lambda o,d:cv2.warpAffine(o.astype(np.float32),np.float32([[1,0,d],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    m=_masc(int(div));T.a[...,:3]=(R(a,min(-0,int(-470+sh)))*(1-m)+R(b,max(0,int(480+sh)))*m).clip(0,255).astype(np.uint8);c=T.c
    if -60<div<W+60 or True:
        for w,co in((34,ESC),(16,BRA)):c.drawLine(div+100,-60,div-100,H+60,tin(co,1,w))
def opcoes(T,t,g,A,B,tb,tc,clima=None,ta=.0,pulso=None,sons=True):
    """tela da pergunta: A inteira, B entra (tb), contagem de 5 s (tc). A['rot'], B['rot']: rótulos; A['tl'], B['tl']: quando o rótulo entra"""
    c=T.c
    if t<tb:
        m=camera(T,A['n'],A.get('cx',.5),.5,A.get('z',1.)+.05+.05*t/3.5,dx=12*math.sin(t*.7),dz=.05*t/3,brilho=A.get('brilho',1.05));A.get('fx') and A['fx'](T,m);clima and clima(T,t);selo(c,'A',230,360,t-ta-.02,CA)
        if t>A['tl']:placa(c,A['rot'],A.get('x',960),930,A.get('tam',130),t-A['tl'],cor=CA,letra=BRA,rot=-3,sem=5)
        vinheta(T.a,.5);corte(T,t,0,70,.1);vidas(c,t,g,entra_=t+.3);return
    u=t-tb;div=mix(W+200,960,suave(r(u,0,.32)));dilema(T,t,g,A,B,div);clima and clima(T,t);n=t-tc
    pulso and pulso(T,n,g);selo(c,'A',230,mix(360,330,r(u,0,.3)),9,CA);selo(c,'B',1700,330,u-.12,CB)
    placa(c,A['rot'],480,950,A.get('t2',112),9 if u>.4 else u+.2,cor=CA,letra=BRA,rot=-3,sem=5)
    if u>B['tl']-tb:placa(c,B['rot'],1400,850,B.get('t2',112),t-B['tl'],cor=CB,letra=BRA,rot=3,sem=9)
    if n>-.35:pauseai(c,n+.35,960,118)
    if n>=0:contagem(c,960,560,205,max(0,5-n),5,n+.05,baixo=2)
    vinheta(T.a,.5);vidas(c,t,g,entra_=9);abala(T.a,1+.02*lim(n/5),*(treme(n%1,0,4+3*int(max(0,n)),.3) if 0<=n<5 else (0,0)))
def certa(T,t,g,A,B,lado,clima=None,txt='CERTA!',tv=.30):
    """a divisória corre e a letra certa toma a tela. lado 1 = A, -1 = B"""
    div=mix(960,W+260 if lado>0 else -260,suave(r(t,tv,tv+.45)));dilema(T,t,g,A,B,div,lado,lim(t*5));c=T.c;clima and clima(T,t);x0=230 if lado>0 else 1700;u=suave(r(t,tv,tv+.4));selo(c,'A' if lado>0 else 'B',mix(x0,960,u),mix(330,480,u),9,CA if lado>0 else CB,mix(1,2.1,volta(r(t,tv,tv+.55))))
    if t>tv+.32:raios(c,960,480,18,AMAR,.42*(1-r(t,tv+.32,tv+.8)),t,1700,320);letreiro(c,txt,960,950,240,t=t-tv-.32,rot=-3)
    vinheta(T.a,.5)
def apaga(T,t,g,L,tq,esq='roxo',nome='apagaX',pose=None,reage=None,txt='-1',sem=15):
    """a lâmpada de quem errou queima"""
    palco(T,g,esq);c=T.c;a=r(t,tq,tq+.05);pi=(0 if int((t-tq+.62)*14)%3==0 else 1) if tq-.62<t<tq else 1-a;_varal(c,t,g,[1]*5+[pi],trinca=a)
    P=ator(nome,4.4,[(0,dict(NEUTRO,te='punho',td='punho',vira=.2,ox=.7,oy=-.8,luz=.6,**(pose or {}))),(tq,dict(cy=12,abe=.6,abd=.6,se=4,sd=4,luz=.2,**(reage or {}))),(tq+.5,dict(vira=0,ox=0,oy=0,crot=7))],[(tq,'cy',120)],semente=sem,pisca=False);desenha(c,P(t),950,1040,.82);L and selo(c,L,330,720,t-.45,CA if L=='A' else CB,1.25)
    if t>tq:
        if t<tq+.5:faiscas(c,_VX[5],330,t-tq,3,16,AMAR,300,0,math.pi)
        fumaca(c,_VX[5],330,_VX[5]+50,40,t-tq,.8);letreiro(c,txt,1620,800,260,AMAR,t=t-tq-.05,rot=6);escurece(T,.36*math.exp(-(t-tq)*3)+.10)
    vinheta(T.a,.5);corte(T,t,0,60,.1);abala(T.a,1,*treme(t,tq,10,.3))
def fala(T,t,g,esq,nome,keys,emp=(),x=960,y=1030,e=1.,linhas=(),sem=30,dur=5,pisca=False,atras=None,frente=None,vin=.4):
    """personagem falando com quem assiste. linhas: (texto,x,y,tam,cor,quando,rot)"""
    palco(T,g,esq);c=T.c;atras and atras(c);P=ator(nome,dur,keys,emp,semente=sem,pisca=pisca);o=desenha(c,P(t),x,y,e);frente and frente(c,o)
    for tx,lx,ly,tam,co,q,ro in linhas:
        if t>q:letreiro(c,tx,lx,ly,tam,co,t=t-q,rot=ro)
    vinheta(T.a,vin);corte(T,t,0,60,.1);return o
def mapa(T,t,p0,p1,R0,R1,dest,rotulo=None,sub=None,arco=None,ini=.0,dur=1.0,tl=.7,lx=1290,ly=330,tam=120,cor=(52,24,110)):
    """globo que gira de p0 para p1 (lon,lat) e aproxima; rótulo com seta no ponto"""
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H/2),1200,[skia.Color(*cor),skia.Color(10,5,30)])));rg=np.random.default_rng(1)
    for x,y,s in zip(rg.uniform(0,W,120),rg.uniform(0,H,120),rg.uniform(1,3.4,120)):c.drawCircle(float(x),float(y),float(s),tin(BRA,.35+.35*math.sin(t*2+x)))
    e=suave(r(t,ini,ini+dur*.75));zz=suave(r(t,ini+dur*.35,ini+dur*1.15));on=globo(c,960,560,mix(R0,R1,zz),mix(p0[0],p1[0],e),mix(p0[1],p1[1],e),{k:r(t,ini+dur*.5,ini+dur*.8) for k in dest},arco=arco,t=t,limite=True)
    if rotulo and t>tl:x,y,z=on(*(p1 if len(p1)==2 else p1[2:]));placa(c,rotulo,lx,ly,tam,t-tl,rot=3,sem=5,alvo=(x,y),sub=sub)
    vinheta(T.a,.5);corte(T,t,0,60,.09);return on
