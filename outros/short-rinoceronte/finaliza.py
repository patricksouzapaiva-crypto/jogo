"""Monta o short: tomadas 3D + cenas técnicas + rótulos + legendas + som.
uso: python3 -I finaliza.py PASTA_3D PASTA_TEC SAIDA.mp4 largura [so_som | foto t1,t2,... | parte i n]"""
import cv2,json,sys,os,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter,sosfiltfilt
P3,PT_,SAI=sys.argv[1:4];W=int(sys.argv[4]);H=W*16//9;MODO=sys.argv[5:];E=W/1080;FPS=30;SR=48000
PRO='/tmp/claude-0/outros/short-rinoceronte/';S='/tmp/claude-0/outros/short-rinoceronte/som/';MUS='/tmp/claude-0/ep2-cache/mus/Half Mystery.mp3'
TOM=[('1',20,100),('2',0,123),('N',0,95),('B',0,88),('R',0,110),('H',0,93),('M',0,99),('L',0,261),('3',0,117),('V',0,273),('4',0,225)]
INI={};a=0
for t,f0,n in TOM:INI[t]=a;a+=n
TOTAL=a;PAL=[(w[0],w[1],w[2]) if isinstance(w,list) else (w.get('w',w.get('word',w.get('p'))),w.get('i',w.get('start',w.get('ini'))),w.get('f',w.get('end',w.get('fim')))) for w in (lambda d:d if isinstance(d,list) else d.get('palavras',d.get('words')))(json.load(open(PRO+'voz.json')))]
AMB=(255,190,60);suave=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
def mola(x):   # entra passando um tiquinho do ponto e assenta
    x=min(1,max(0,x));return 1-(1-x)**3*(1-2.2*x) if x<1 else 1
F_A='/home/user/jogo/video/painel/fontes/Anton-400-latin.ttf';F_I='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf';_f={}
def fonte(p,t):
    k=(p,int(t*E));_f.setdefault(k,ImageFont.truetype(p,k[1]));return _f[k]
# ------------------------------------------------------------ legenda: blocos curtos, palavra da vez em destaque
LEG="""Esse chifre não|tem nenhum osso|por dentro.|Um rinoceronte branco|passa fácil de|duas toneladas.|E a arma dele|é feita do|mesmo material|da sua unha,|queratina.|Olha a diferença.|O chifre do boi|tem o osso|por dentro.|O do rinoceronte não.|Ele só fica|apoiado em cima|do nariz.|E também não é|cabelo grudado|como muita|gente fala.|São milhares|de tubinhos|de queratina|colados uns|nos outros.|No meio tem|um reforço|de cálcio e|melanina.|Funciona igual|a um lápis.|O miolo é duro|e a parte de fora|gasta primeiro.|É assim que|ele fica pontudo.|E ele cresce|a vida toda.|Uns cinco|centímetros|por ano.|Por isso,|na África do Sul,|veterinários|sedam o bicho|e cortam|o chifre,|como quem|corta a unha.|Nas reservas|que fizeram isso,|a matança caiu|78%.|Ou seja,|matam um animal|de duas toneladas|por uma coisa|que você corta|e joga no lixo."""
def blocos():
    B=[];k=0
    for l in LEG.split('|'):
        b=[]
        for w in l.split():b.append((w,PAL[k][1],PAL[k][2]));k+=1
        B.append(b)
    assert k==len(PAL),(k,len(PAL));return B
BL=blocos()
def txt(d,xy,t,f,cor,tr=0,anc='mm',al=255):d.text(xy,t,font=f,fill=(*cor,al),anchor=anc,stroke_width=max(0,int(tr*E)),stroke_fill=(8,10,14,al))
def legenda(im,t):
    k=max((i for i,b in enumerate(BL) if b[0][1]-.06<=t),default=None)
    if k is None:return
    b=BL[k];fim=min(b[-1][2]+.45,BL[k+1][0][1]-.06 if k+1<len(BL) else 1e9)
    if t>fim:return
    d=ImageDraw.Draw(im);f=fonte(F_A,92);ws=[x[0].rstrip('.,').upper() for x in b];sp=24*E;L=[d.textlength(w,font=f) for w in ws];tot=sum(L)+sp*(len(L)-1);linhas=[list(range(len(ws)))]
    if tot>900*E:
        c=min(range(1,len(ws)),key=lambda c:abs(sum(L[:c])-sum(L[c:])));linhas=[list(range(c)),list(range(c,len(ws)))]
    y=(1450-(55 if len(linhas)>1 else 0)+14*(1-mola((t-b[0][1]+.06)/.16)))*E
    for li in linhas:
        x=W/2-(sum(L[i] for i in li)+sp*(len(li)-1))/2
        for i in li:
            on=b[i][1]-.04<=t and (i+1>=len(b) or t<b[i+1][1]-.04);txt(d,(x,y),ws[i],f,AMB if on else (255,255,255),9,'lm');x+=L[i]+sp
        y+=112*E
# ------------------------------------------------------------ rótulos presos nas peças
#  cena, ponto, texto, começo, fim, deslocamento do texto (x,y em 1080)
ROT=[('N','unha','UNHA',8.45,10.6,(-60,-190)),('N','chifre','CHIFRE',7.75,10.6,(250,-150)),('B','osso','OSSO POR DENTRO',12.55,13.54,(250,-200)),
('R','chifre','SEM OSSO',14.25,17.2,(330,-170)),('R','nariz','OSSO DO NARIZ',15.98,17.2,(420,-290)),('L','miolo','MIOLO REFORÇADO',24.75,27.0,(330,-250)),('L','miolo','MIOLO DURO',28.0,31.0,(430,-700)),('L','fora','GASTA PRIMEIRO',29.1,31.0,(80,-780)),('L','lapis','LÁPIS',27.2,27.98,(0,-700)),
('V','corte','CORTA AQUI',38.75,40.55,(80,-420)),('V','raiz','RAIZ FICA INTEIRA',41.0,41.95,(230,430))]
def rotulos(im,cena,fq,t):
    d=ImageDraw.Draw(im)
    for c,p,tx,i,f,(dx,dy) in ROT:
        if c!=cena or not i<=t<f:continue
        k=mola((t-i)/.28);al=int(255*min(1,(t-i)/.10,(f-t)/.12 if f<fimcena(c)-.02 else 1));x,y=PTS[c][fq][p];X,Y=x+dx,y+dy;x,y=(x+15,y+30) if p=='unha' else (x,y);fo=fonte(F_I,46);l=d.textlength(tx,font=fo)/E/2+30;X=min(1050-l,max(30+l,X));Y=min(1330,max(150,Y));xe,ye=x+(X-x)*k,y+(Y-y)*k;ye_=ye+(40 if Y<y else -40)
        d.line((x*E,y*E,xe*E,ye_*E),fill=(*AMB,al),width=max(2,int(5*E)));r=11*E;d.ellipse((x*E-r,y*E-r,x*E+r,y*E+r),fill=(*AMB,al),outline=(10,12,16,al),width=max(1,int(3*E)))
        if k>.35:
            q=l*min(1,k);d.rounded_rectangle(((xe-q)*E,(ye-40)*E,(xe+q)*E,(ye+40)*E),14*E,fill=(12,16,23,int(al*.94)),outline=(*AMB,al),width=max(1,int(4*E)))
            if k>.8:txt(d,(xe*E,(ye+1)*E),tx,fo,(255,255,255),0,al=al)
def fimcena(c):n=next(x[2] for x in TOM if x[0]==c);return (INI[c]+n)/FPS
def chip(im,t,i,f,g,peq,y=250):   # número grande no alto
    if not i<=t<f:return
    d=ImageDraw.Draw(im);k=mola((t-i)/.25);al=int(255*min(1,(t-i)/.08));fo=fonte(F_A,150*(.8+.2*k)*min(1,900*E/ImageDraw.Draw(im).textlength(g,font=fonte(F_A,150))));txt(d,(W/2,y*E),g,fo,AMB,10,al=al)
    if peq:txt(d,(W/2,(y+118)*E),peq,fonte(F_I,50),(255,255,255),6,al=al)
def grafico(im,t):
    i=42.2
    if t<i:return
    d=ImageDraw.Draw(im);k=suave((t-i)/.35);al=int(255*k);x0,x1=90,990;y=1085;txt(d,(x0*E,(y-52)*E),'RINOCERONTES MORTOS POR CAÇADORES',fonte(F_I,42),(255,255,255),0,'lm',al)
    q=suave((t-43.75)/.75);v=1-.78*q;lar=(x1-x0-190)
    for j,(n,va,co) in enumerate((('ANTES',suave((t-i-.1)/.5),(200,205,212)),('DEPOIS',suave((t-i-.35)/.5)*v,AMB))):
        yy=y+j*96;txt(d,(x0*E,(yy+36)*E),n,fonte(F_I,44),(225,228,232),0,'lm',al);d.rounded_rectangle(((x0+190)*E,yy*E,(x0+190+lar)*E,(yy+72)*E),10*E,fill=(255,255,255,int(al*.09)));d.rounded_rectangle(((x0+190)*E,yy*E,(x0+190+max(14,lar*va))*E,(yy+72)*E),10*E,fill=(*co,al))
    if q>.5:txt(d,((x0+190+lar*.62)*E,(y+96+35)*E),f'−{round(78*q)}%',fonte(F_A,82),(255,255,255),6,al=int(255*min(1,(q-.5)*5)))
    txt(d,(x0*E,(y+204)*E),'11 reservas, região do Kruger, África do Sul, 2017 a 2023',fonte(F_I,30),(185,192,202),0,'lm',al)
# ------------------------------------------------------------ imagem
_c={}
def le(p,al):
    if p not in _c:
        if len(_c)>6:_c.pop(next(iter(_c)))
        i=cv2.imread(p,-1 if al else 1).astype('f4')/255
        if al:i[...,:3]*=i[...,3:]
        _c[p]=i
    return _c[p]
def tec(c,f):
    p=lambda q:f'{PT_}/{c}{q:04d}.png'
    if os.path.exists(p(f)):return le(p(f),True)
    a,b=le(p(f-1),True),le(p(f+1),True);g=lambda i:(np.clip(i[...,:3].mean(2)*.7+i[...,3]*.3,0,1)*255).astype('u1');fl=cv2.DISOpticalFlow_create(1).calc(g(a),g(b),None);h,w=fl.shape[:2];yy,xx=np.mgrid[0:h,0:w].astype('f4');A=cv2.remap(a,xx-.5*fl[...,0],yy-.5*fl[...,1],1);B=cv2.remap(b,xx+.5*fl[...,0],yy+.5*fl[...,1],1);return (A+B)/2
yy,xx=np.mgrid[0:H,0:W].astype('f4');rr=np.sqrt(((xx/W-.5)/.75)**2+((yy/H-.42)/.55)**2);FUN=np.clip(1-rr,0,1)[...,None]**1.4*np.array([58,44,32],'f4')/255+np.array([26,17,11],'f4')/255*(1-.35*(yy/H))[...,None]
VIN=(1-.30*np.clip(((xx/W-.5)**2*1.2+(yy/H-.5)**2)*2.1,0,1)**1.2)[...,None];G=[np.random.default_rng(i).normal(0,1,(H//2,W//2)).astype('f4') for i in range(6)];PTS={}
for c in 'NBRHMLV':PTS[c]=json.load(open(f'{PT_}/{c}.json')) if os.path.exists(f'{PT_}/{c}.json') else {}
def laranja(a):  # segura a saturação dos amarelos-alaranjados (a faixa do campo ao fundo ficava chapada)
    h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);s=h[...,1];k=np.clip((h[...,0]-24)/6,0,1);n=np.minimum(s,.56)+.16*(1-np.exp(-np.maximum(s-.56,0)/.16));h[...,1]=s+(n-s)*k;return cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
def base(c,f):
    if c in '1234':
        a=le(f'{P3}/{c}{f:04d}.png',False);a=np.clip(cv2.resize(laranja(a),(W,H),interpolation=cv2.INTER_CUBIC),0,1);br=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA);br=np.clip(br-.62,0,1)*1.4;br=cv2.resize(cv2.GaussianBlur(br,(0,0),W/140),(W,H))*np.array([.55,.8,1],'f4');a=1-(1-a)*(1-br*.55)
    else:
        i=cv2.resize(tec(c,f),(W,H),interpolation=cv2.INTER_CUBIC);i=np.clip(i,0,1)
        if c=='V':z=np.clip((1640-440*suave((f-125)/60)-yy/E)/240,0,1)[...,None];i=i*(z*z*(3-2*z))
        halo=cv2.resize(cv2.GaussianBlur(cv2.resize(i[...,3],(W//8,H//8)),(0,0),W/50),(W,H))[...,None];a=FUN+halo*np.array([.075,.05,.035],'f4');a=a*(1-i[...,3:])+i[...,:3]
    a=np.clip(a+.30*(a-cv2.GaussianBlur(a,(0,0),max(.6,1.3*E))),0,1)*VIN;return a+(a-.5)*.08*(1-np.abs(2*a-1))
def quadro(k):
    t=k/FPS;c,f0,n=next(x for x in TOM if INI[x[0]]<=k<INI[x[0]]+x[2]);j=k-INI[c];a=base(c,f0+j)
    if c=='M' and j<6:a=a*suave((j+1)/7)+base('H',92)*(1-suave((j+1)/7))
    a=a+cv2.resize(G[k%6],(W,H))[...,None]*.006;im=Image.fromarray((np.clip(a,0,1)[...,::-1]*255+.5).astype('u1')).convert('RGBA');o=Image.new('RGBA',(W,H),(0,0,0,0))
    if c in PTS:rotulos(o,c,f0+j,t)
    if c=='V':grafico(o,t)
    chip(o,t,5.28,7.43,'2 TONELADAS','');chip(o,t,7.7,10.6,'MESMO MATERIAL','')
    chip(o,t,20.45,23.6,'MILHARES','de tubinhos colados');chip(o,t,34.3,36.2,'+5 CM','por ano')
    legenda(o,t)
    im.alpha_composite(o);return np.asarray(im.convert('RGB'))
# ------------------------------------------------------------ som
def ff(f,mono=True):
    a=np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',f,'-ac','1' if mono else '2','-ar',str(SR),'-f','f32le','-']),'f4').astype('f8');return a if mono else a.reshape(-1,2)
def corta(x,lo,hi):
    if lo:x=sosfiltfilt(butter(2,lo,'high',fs=SR,output='sos'),x,axis=0)
    if hi:x=sosfiltfilt(butter(2,hi,'low',fs=SR,output='sos'),x,axis=0)
    return x
def som(w):
    N=int(TOTAL/FPS*SR);m=np.zeros((N,2));rms=lambda x:np.sqrt((x**2).mean());db=lambda g:10**(g/20)
    def env(tr,fade=.35):
        e=np.zeros(N)
        for i,f in tr:
            x=np.arange(N)/SR;e=np.maximum(e,np.clip((x-i+fade/2)/fade,0,1)*np.clip((f+fade/2-x)/fade,0,1))
        return np.sin(e*np.pi/2)
    AO=[(-1,INI['N']/FPS),(INI['3']/FPS,INI['V']/FPS),(INI['4']/FPS,99)]
    def amb(f,g,lo,hi,tr):
        a=corta(ff(S+f,False),lo,hi);a=a/rms(a)*db(g);fa=int(1.2*SR);o=np.zeros((N+len(a),2));p=0;r=np.sin(np.linspace(0,np.pi/2,fa))[:,None];a=a.copy();a[:fa]*=r;a[-fa:]*=r[::-1]
        while p<N:o[p:p+len(a)]+=a;p+=len(a)-fa
        m[:]+=o[:N]*env(tr)[:,None]
    amb('aves.wav',-36,300,9000,AO);amb('grilos.wav',-49,300,6500,AO[1:]);amb('vento.wav',-38,90,2400,AO)
    def poe(x,t,g,pan=0):
        i=max(0,int(t*SR));y=x[:N-i]*db(g);m[i:i+len(y)]+=np.stack([y*(1-pan*.4),y*(1+pan*.4)],1)
    pa=corta(ff(S+'passos.wav'),40,2600);e=np.abs(pa);bl=int(.01*SR);en=e[:len(e)//bl*bl].reshape(-1,bl).max(1);ini=[];k=0
    while k<len(en):
        if en[k]>.25*en.max():ini.append(max(0,k*bl-int(.012*SR)));k+=40
        else:k+=1
    fi=lambda x,s=.08:x/np.abs(x).max()*np.minimum(1,np.arange(len(x))[::-1]/(s*SR));PAS=[fi(pa[i:i+int(.42*SR)]) for i in ini];bq=fi(corta(ff(S+'baque2.wav')[:int(.40*SR)],30,150));rng=np.random.default_rng(3);n=0;K=24/30;marc=[]
    for c,fase,g in(('1',6,0),('2',20,2),('4',0,1)):
        f0,nq=next((x[1],x[2]) for x in TOM if x[0]==c)
        for q0 in(28,4,18,43):
            for v in range(-2,8):
                f=(q0+47.2*v-fase)/K
                if f0<=f<f0+nq-3:
                    t=(INI[c]+f-f0)/FPS;h=rng.uniform(-1.5,1.5)+g-(0 if q0 in(28,4) else 2)-(max(0,(f-f0)/nq*5) if c=='4' else 0);poe(PAS[n%len(PAS)],t,-22+h);poe(bq,t,-19+h);marc.append(round(t,2));n+=1
    toc=fi(ff(S+'toc.wav'),.02);toc2=fi(ff(S+'toc2.wav'),.04);gr=fi(corta(ff(S+'grave.wav'),35,1800)[int(1.55*SR):],.3)
    for c,p,tx,i,f,_ in ROT:poe(toc,i,-25)
    for t in(5.28,7.7,20.45,34.3):poe(toc2,t,-23)
    b=INI['R']/FPS;poe(bq,b+66/FPS,-11);poe(toc2,b+66/FPS,-22);poe(bq,44.36,-12);poe(toc2,44.36,-20)
    se=corta(ff(S+'serra.wav'),120,3200);se=se/np.abs(se).max();j=se[int(.45*SR):int(2.2*SR)].copy();r=int(.12*SR);j[:r]*=np.linspace(0,1,r);j[-r:]*=np.linspace(1,0,r);poe(j,38.75,-25)
    j=corta(se,120,2000)[int(.45*SR):int(3.0*SR)].copy();j/=np.abs(j).max();j[:r]*=np.linspace(0,1,r);j[-r:]*=np.linspace(1,0,r);poe(j,28.95,-31)
    vz=ff(PRO+'voz.wav');vz=corta(vz,70,None);at=np.abs(vz)>.02;vz=vz/rms(vz[at])*db(-17);v=np.zeros(N);v[:min(N,len(vz))]=vz[:N]
    mu=ff(MUS,False)[int(24*SR):][:N].copy();mu/=rms(mu);j=int(.05*SR);ev=uniform_filter1d(np.abs(v),j)>.012;ev=uniform_filter1d(ev.astype('f8'),int(.5*SR));mu*=(db(-34)+(db(-31)-db(-34))*(1-np.clip(ev*1.5,0,1)))[:,None];f=int(.6*SR);mu[:f]*=np.linspace(0,1,f)[:,None];m[:]+=mu;m+=v[:,None]
    f=int(.7*SR);m[-f:]*=(np.cos(np.linspace(0,np.pi/2,f))**1.2)[:,None];wavfile.write(w,SR,(np.clip(m,-1,1)*32767).astype('i2'));print('passos',sorted(marc),'pico',np.abs(m).max())
WAV=S+'mix_short.wav'
if MODO[:1]==['foto']:
    for t in MODO[1].split(','):Image.fromarray(quadro(int(float(t)*FPS))).save(f'{SAI}_{float(t):05.2f}.png')
elif MODO[:1]==['so_som']:som(WAV)
else:
    i,n=(int(MODO[1]),int(MODO[2])) if MODO[:1]==['parte'] else (0,1);a,b=TOTAL*i//n,TOTAL*(i+1)//n
    if MODO[:1]==['faixa']:i,a,b=(int(x) for x in MODO[1:4])
    o=f'{SAI}.p{i}.mp4'
    p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','2','-crf',os.environ.get('CRF','18'),'-preset','medium','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=subprocess.PIPE)
    for k in range(a,b):p.stdin.write(quadro(k).tobytes())
    p.stdin.close();assert p.wait()==0;print(o,b-a,'quadros de',TOTAL)
