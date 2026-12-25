"""Peças do episódio 4: usa o motor dos episódios 2 e 3 (só leitura) e acrescenta foto real com vida, contorno amarelo, raio-X e medidores."""
import sys,os
_A=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[_A,_A+'/../../ep3-sobreviveria/motor']
import mais,cenas,comum,base
from mais import *
from cenas import seis,_cort,alfinete
base.C='/dev/shm/ep4/c/';mais.VV='/dev/shm/ep4/v/';comum.SONS.clear();SONS=comum.SONS;V=mais.V;V.clear();CR=mais.CR
TEMP={};_oi,_op=base.img,base.prof;base.img=lambda n:TEMP[n][0] if n in TEMP else _oi(n);base.prof=lambda n:TEMP[n][1] if n in TEMP else _op(n);img,prof=base.img,base.prof
import fotos
VERDE=(120,255,170);BIO=(70,255,210)
for n in 'cima chao tronco pedras antigo_bebe antigo_colo antigo_mao bico bico2 bico3 poros bebe nada nada2 nada3 nada4 toca senta cauda pega frente filhote filhote2 filhote3 entra noite solta fundo fundo2'.split():CR['or_'+n]='Platypus: World\'s Strangest Animal, ABC, 2003'
CR['or_colo']=CR['or_colo2']='Reuters, 2021';CR['pescador']=CR['rio_au']='Nature\'s Deadliest, Discovery, 2008'
for n in('luva','bambu','luva2','rosto','rosto2','rosto3','bambu2','bambu3','maos','olha','galho','galho2','caixa','solto','perfil','exame','exame2'):CR['lo_'+n]='The Zoo, Animal Planet'
def fcred(c,n,t):credito(c,fotos.credito(n)+', iNaturalist' if 'iNaturalist' not in fotos.credito(n) else fotos.credito(n),t)
def foto(T,n,t,cx=.5,cy=.5,z0=1.03,z1=1.12,d=2.5,cx1=None,cy1=None,dx=0,dy=0,dz=.06,vin=.5,cred=True,corta=True,brilho=1.,ext=None,rot=0,nit=.25,arq=None):
    """foto real com câmera em profundidade; devolve ponto da foto (0..1) -> tela"""
    k=suave(r(t,-.35*d,d*1.05));m=camera(T,arq or n,mix(cx,cx1 if cx1 is not None else cx,k),mix(cy,cy1 if cy1 is not None else cy,k),mix(z0,z1,k),dx=dx,dy=dy,dz=dz*t/d,brilho=brilho,ext=ext,rot=rot)
    if nit:q=T.a[...,:3];q[:]=cv2.addWeighted(q,1+nit,cv2.GaussianBlur(q,(0,0),2.4),-nit,0)
    vinheta(T.a,vin)
    if corta:corte(T,t,0,60,.09)
    if cred:fcred(T.c,n,t+.05)
    return m
def lento(T,n,t,ss,vel=.5,z0=1.03,z1=1.09,d=2.5,cx=.5,cy=.5,brilho=1.,vin=.45,cor=.12,corta=True,cred=True,fim=99.,wb=None):
    """vídeo real em câmera lenta: mistura os quadros vizinhos"""
    f=min(ss+t*vel,fim)*24;i=int(f);u=f-i;a=V[n].quadro((i+.4)/24).astype(np.float32);b=V[n].quadro((i+1.4)/24) if u>.04 else a;o=cv2.addWeighted(a,1-u,b.astype(np.float32),u,0) if u>.04 else a
    z=mix(z0,z1,lim(t/d));h,w=o.shape[:2];hh,ww=h/z,w/z;x0,y0=(w-ww)*cx,(h-hh)*cy;o=cv2.warpAffine(o,np.float32([[W/ww,0,-x0*W/ww],[0,H/hh,-y0*H/hh]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    o=cv2.addWeighted(o,1.3,cv2.GaussianBlur(o,(0,0),2.4),-.3,0);o=o*np.float32(wb) if wb else o;g=o.mean(2,keepdims=True);o=(g+(o-g)*(1+cor))*brilho;T.a[...,:3]=o.clip(0,255).astype(np.uint8);vinheta(T.a,vin)
    if corta:corte(T,t,0,60,.09)
    if cred:credito(T.c,CR[n],t+.05)
    return lambda x,y:((x*w-x0)*W/ww,(y*h-y0)*H/hh)
def laco(c,x,y,rx,ry,t,rot=0,cor=AMAR,larg_=13,fim=None):
    """círculo de caneta que se desenha em volta do detalhe"""
    k=sai(r(t,0,.38))
    if k<=0:return
    a=1-r(t,fim-.2,fim) if fim else 1;c.save();c.translate(x,y);c.rotate(rot)
    for w,co in((larg_*2,ESC),(larg_,cor)):
        p=skia.Path();p.addArc(skia.Rect.MakeLTRB(-rx,-ry,rx,ry),-70,359.8*k);c.drawPath(p,tin(co,a,w))
    c.restore()
def brilhante(c,p,cor,w,a=1.,nuc=BRA):
    q=tin(cor,.55*a,w*2.6);q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,w*.9));c.drawPath(p,q);c.drawPath(p,tin(cor,a,w));nuc and c.drawPath(p,tin(nuc,.75*a,max(1.5,w*.32)))
def parcial(p,k,k0=0.):
    m=skia.PathMeasure(p,False);o=skia.Path();L=m.getLength();m.getSegment(L*k0,L*lim(k),o,True);return o
def noponto(p,k):
    m=skia.PathMeasure(p,False);a=m.getPosTan(m.getLength()*lim(k));return a[0] if isinstance(a,tuple) else a
def fundorx(T,g,cor=(16,40,92)):
    """fundo de radiografia: azul-noite com luz de mesa e grade fina"""
    c=T.c;c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(P2(W/2,H*.5),1250,[skia.Color(*cor),skia.Color(4,8,24)])))
    for x in range(0,W+1,96):c.drawLine(x,0,x,H,tin(CIANO,.055,2))
    for y in range(0,H+1,96):c.drawLine(0,y,W,y,tin(CIANO,.055,2))
    y=(g*210)%(H+300)-150;p=skia.Paint(Shader=skia.GradientShader.MakeLinear([P2(0,y-130),P2(0,y+130)],[skia.Color(60,220,255,0),skia.Color(60,220,255,26),skia.Color(60,220,255,0)],[0,.5,1]));c.drawRect(skia.Rect.MakeLTRB(0,y-130,W,y+130),p)
def ovo(c,x,y,e,rot=0):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(e,e);p=skia.Path();p.moveTo(0,-78);p.cubicTo(38,-78,62,-20,62,18);p.cubicTo(62,56,34,76,0,76);p.cubicTo(-34,76,-62,56,-62,18);p.cubicTo(-62,-20,-38,-78,0,-78);p.close()
    s=tin(ESC,.45);s.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,10));c.drawOval(skia.Rect.MakeLTRB(-70,58,80,92),s);c.drawPath(p,tin(ESC,1,16));c.drawPath(p,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(P2(-20,-26),120,[skia.Color(255,252,240),skia.Color(226,208,176)])));c.drawOval(skia.Rect.MakeLTRB(-34,-52,-10,-14),tin(BRA,.8));c.restore()
def barra(c,x,y0,alt,w,k,cor,nome,t,estoura=0.,g=0.):
    """termômetro de dor: k 0..1 (passa de 1 quando estoura o topo)"""
    if t<=0:return
    e=elast(t,2.6,7);c.save();c.translate(x,y0);c.scale(e,e);q=skia.Rect.MakeLTRB(-w/2,-alt,w/2,0);c.drawRoundRect(q.makeOutset(16,16).makeOffset(8,12),34,34,tin(ESC,.5));c.drawRoundRect(q.makeOutset(14,14),32,32,tin(ESC));c.drawRoundRect(q,22,22,tin((44,30,74)))
    c.save();c.clipRRect(skia.RRect.MakeRectXY(q,22,22),True);h=alt*min(k,1);yy=-h;p=skia.Path();p.moveTo(-w/2,0);p.lineTo(-w/2,yy)
    for i in range(13):p.lineTo(-w/2+w*i/12,yy+7*math.sin(i*1.1+g*7)*(k<1))
    p.lineTo(w/2,0);p.close();c.drawPath(p,tin(cor));c.drawRect(skia.Rect.MakeLTRB(-w/2+16,-alt+18,-w/2+34,-18),tin(BRA,.25));c.restore()
    for i in range(1,5):c.drawLine(w/2-34,-alt*i/5,w/2-4,-alt*i/5,tin(ESC,.8,6))
    c.restore();letreiro(c,nome,x,y0+104,78,BRA,t=t-.1,rot=-1)
def vaso_(pts):
    p=skia.Path();p.moveTo(*pts[0])
    for i in range(1,len(pts)-1):mx,my=(pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2;p.quadTo(*pts[i],mx,my)
    p.lineTo(*pts[-1]);return p
