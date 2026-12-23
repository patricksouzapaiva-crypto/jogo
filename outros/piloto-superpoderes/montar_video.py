"""montar_video.py palavras.json saida.mp4 [--rasc]  — recorta os clipes, desenha os gráficos e junta tudo a 24 quadros."""
import sys,os,json,subprocess as sp,hashlib,glob,math,time,numpy as np;from PIL import Image;from multiprocessing import Pool;import cv2
AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQ);import importlib;RC=importlib.import_module(os.environ.get('CORTE','roteiro_corte')) # CORTE=corte_coruja para o caso 5
D='/dev/shm/pil/';FPS=24;W,H=1920,1080;pal=json.load(open(sys.argv[1]));OFF=pal[0][1] if '--guia' not in sys.argv else 50.8;pal=[(w,a-OFF,b-OFF) for w,a,b in pal if a>=OFF-.02]
P,G,S,FIM=RC.planos(pal);P.sort(key=lambda p:p['t']);P[0]['t']=0.
for i,p in enumerate(P):p['fim']=P[i+1]['t'] if i+1<len(P) else FIM
for i,p in enumerate(P):
    if p['fim']-p['t']<.2:print('plano curto',i,p['t'],p['fim'],[c[:2] for c in p['cam']])
json.dump(dict(eventos=S,fim=FIM,off=OFF),open(D+f"eventos{os.environ.get('CORTE','')}.json",'w'));NQ=int(FIM*FPS);cv2.setNumThreads(1)
FILME={'champion':'eq=contrast=1.12:gamma=1.05','nosferatu':'crop=iw*.94:ih*.96,eq=contrast=1.1:gamma=1.15','steamboat':'crop=iw*.97:ih*.97,eq=saturation=.75:gamma=1.1','safety':'crop=ih*1.32:ih,eq=contrast=1.08','eel':'crop=iw*.96:ih*.96,eq=gamma=1.15:contrast=1.12:saturation=1.1','lua':'crop=iw*.95:ih*.95,eq=contrast=1.05','6681':'eq=gamma=1.9:saturation=1.25:contrast=1.08','165947':'null','93235':'eq=gamma=1.25','3127':'eq=gamma=1.2:contrast=1.2','30968':'eq=gamma=1.1'}
FILME.update({'exc':'yadif=deint=all,crop=iw*.95:ih*.80:iw*.025:ih*.08,eq=contrast=1.12:gamma=1.22:saturation=1.15','gen':'crop=iw*.985:ih*.70:iw*.01:ih*.14,eq=contrast=1.06','7018':'eq=gamma=1.2:contrast=1.1:saturation=1.15','39988':'eq=saturation=1.1','146879':'eq=saturation=1.05','134791':'eq=contrast=1.05'})
FILME.update({'adv':'crop=iw*.97:ih*.80:iw*.015:ih*.12,eq=contrast=1.08','8662':'eq=gamma=1.15:contrast=1.08','152482':'crop=iw*.552:ih*.552:iw*.224:ih*.19','142888':'crop=iw:ih*.94','283395':'eq=contrast=1.1:saturation=1.1'})
FILME.update({'hh':'crop=iw*.96:ih*.94,eq=contrast=1.12:gamma=1.35','134476':'eq=gamma=1.7:contrast=1.08:saturation=1.1','66410':'eq=contrast=1.08:saturation=1.15','4431':'eq=contrast=1.06:saturation=1.15','144680':'eq=saturation=1.1','65809':'eq=gamma=1.1','223666':'crop=iw*.86:ih*.86,eq=contrast=1.06:saturation=1.12','223667':'eq=contrast=1.05:saturation=1.1','83830':'crop=iw*.8:ih*.8:iw*.1:ih*.16,eq=contrast=1.08:saturation=1.15','28067':'eq=contrast=1.1:brightness=.02','215919':'eq=saturation=.72:contrast=.92:gamma=1.04','386858':'eq=contrast=1.05:saturation=1.1'})
for _n,_s,_f in[('jatoA','900','crop=iw*.80:ih*.80:iw*.12:ih*.14,eq=gamma=1.35:contrast=1.08:saturation=1.2'),('jatoB','900','crop=iw*.52:ih*.52:iw*.32:ih*.22,eq=gamma=1.4:contrast=1.08:saturation=1.2'),('jatoC','900','crop=iw*.66:ih*.66:iw*.30:ih*.24,eq=gamma=1.4:contrast=1.08:saturation=1.2'),('sapoA','915','eq=contrast=1.08:saturation=1.2'),('sapoB','915','crop=iw*.60:ih*.60:iw*.40:ih*.22,eq=contrast=1.1:saturation=1.2'),('vomA','915','crop=iw*.80:ih*.80:iw*.12:ih*.20,eq=contrast=1.15:saturation=1.3:gamma=.92'),('vomB','915','crop=iw*.42:ih*.42:iw*.48:ih*.575,eq=contrast=1.15:saturation=1.3:gamma=.92')]: # vídeo real de Sugiura e Sato, 2018 (CC BY 4.0)
    FILME[_n]='scale=873:486:flags=lanczos,'+_f+',unsharp=5:5:.7'
EXT={**{n:'bes/s2.mov' for n in('jatoA','jatoB','jatoC')},**{n:'bes/s3.mov' for n in('sapoA','sapoB','vomA','vomB')},'safety':'cin/safety.mp4','hh':'cin/hh/hh.mp4'} # os outros filmes ficam em trechos t_NOME_SEGUNDO.mp4 (cin/corta.sh)
def clipe(a):
    n,t0,v,dur=a;i=hashlib.md5(f'{n}{t0:.3f}{v}{dur:.2f}{FILME.get(n)}'.encode()).hexdigest()[:10];d=f'{D}c/{n}_{i}/'
    if not os.path.exists(d+'ok'):
        os.makedirs(d,exist_ok=True);src='/dev/shm/'+EXT.get(n,f'real/{n}.mp4');T=sorted((int(f.rsplit('_',1)[1][:-4]),f) for f in glob.glob(f'/dev/shm/cin/t_{n}_*.mp4') if int(f.rsplit('_',1)[1][:-4])<=t0)
        if T:t0-=T[-1][0];src=T[-1][1]
        vf=f"setpts=PTS/{v},fps=24,{FILME.get(n,'null')},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
        r=sp.run(['ffmpeg','-v','error','-y','-ss',f'{max(0,t0):.3f}','-i',src,'-t',f'{dur+.2:.2f}','-an','-vf',vf,'-q:v','2',d+'%04d.jpg'],capture_output=True,text=True);assert glob.glob(d+'*.jpg'),(a,r.stderr[-300:]);open(d+'ok','w')
    return d
def prep():
    f=[]
    for p in P:
        for c in p['cam']:
            if c[0]=='clip' and c[1]!='soco':f.append((c[1],c[2],c[3],p['fim']-p['t']+.1))
    with Pool(4) as pool:r=pool.map(clipe,f,1)
    return dict(zip([(a[0],a[1]) for a in f],r))
def graf():
    import re;src='\n'.join(open(f).read() for f in sorted(glob.glob(AQ+'/graficos/cenas*.js'),key=len));ped=[]
    FALC=open(AQ+'/graficos/cenas_falcao.js').read()
    def cod(n):i=src.index('CENAS.'+n+'=');j=src.find('\nCENAS.',i);c=src[i:j if j>0 else None];return c+(src[src.index('// ---------- mascote'):src.index('CENAS.ideia=')] if 'boneco(' in c else '')
    FE=re.split(r'\n(?=\S)',open(AQ+'/graficos/cenas_falcao.js').read());nb=lambda T:{(re.match(r'(?:const|let|function)\s+(\w+)',b) or [0,''])[1]:b for b in T if not b.startswith('CENAS.')};FE=nb(FE);POL=open(AQ+'/graficos/cenas_polvo.js').read();FP={**FE,**nb(re.split(r'\n(?=\S)',POL))};POR=open(AQ+'/graficos/cenas_poraque.js').read();FR={**FP,**nb(re.split(r'\n(?=\S)',POR))};ENC=open(AQ+'/graficos/cenas_encerramento.js').read();FN={**FR,**nb(re.split(r'\n(?=\S)',ENC))};BES=open(AQ+'/graficos/cenas_besouro.js').read();FB={**FN,**nb(re.split(r'\n(?=\S)',BES))}
    def dep(c,v,FE=FE): # blocos de ferramentas citados, um puxa o outro
        for n,b in FE.items():
            if n and n not in v and re.search(r'\b'+re.escape(n)+r'\(',c):v.add(n);c+=dep(b,v,FE)
        return c
    for g in {q['id']:q for q in G}.values():
        h=hashlib.md5((json.dumps(g,sort_keys=True)+(dep(cod(g['cena']),set()) if 'CENAS.'+g['cena']+'=' in FALC else dep(cod(g['cena']),set(),FP) if 'CENAS.'+g['cena']+'=' in POL else dep(cod(g['cena']),set(),FR) if 'CENAS.'+g['cena']+'=' in POR else dep(cod(g['cena']),set(),FN) if 'CENAS.'+g['cena']+'=' in ENC else dep(cod(g['cena']),set(),FB) if 'CENAS.'+g['cena']+'=' in BES else cod(g['cena']))).encode()).hexdigest();a=f"{D}g/{g['id']}/{h}"
        if not os.path.exists(a):sp.run(['rm','-rf',f"{D}g/{g['id']}"]);ped.append((g,a))
    if ped:
        json.dump([q for q,_ in ped],open(D+f"ped{os.environ.get('CORTE','')}.json",'w'));ps=[sp.Popen(['node',AQ+'/graficos/render.cjs',D+f"ped{os.environ.get('CORTE','')}.json",D+'g',str(k),'4'],stdout=sp.PIPE,text=True) for k in range(4)]
        for q in ps:
            o,_=q.communicate();assert q.returncode==0 and 'ERRO' not in o,o[:400]
        for _,a in ped:open(a,'w')
CA={}
def ler(a,alfa=False,cache=6):
    if a in CA:return CA[a]
    im=cv2.imread(a,cv2.IMREAD_UNCHANGED if alfa else cv2.IMREAD_COLOR);assert im is not None,a
    if len(CA)>cache:CA.pop(next(iter(CA)))
    if alfa and im.shape[2]==3:im=np.dstack([im,np.full(im.shape[:2],255,np.uint8)]) # webp todo opaco vem sem alfa
    CA[a]=im;return im
def sobre(b,im,x=0,y=0):
    h,w=im.shape[:2];x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0:return
    q=im[y0-y:y1-y,x0-x:x1-x];al=q[...,3];l=np.where(al.any(1))[0]
    if not len(l):return
    a,c=l[0],l[-1]+1;q=q[a:c];r=b[y0+a:y0+c,x0:x1];k=q[...,3:4].astype(np.float32)/255;r[:]=(r*(1-k)+q[...,:3]*k+.5).astype(np.uint8)
def perto(d,q,passo=1):
    while q>0 and not os.path.exists(f'{d}{q:05d}.png'):q-=1
    if q<1:q=1
    return f'{d}{q:05d}.png'
def passo1(n,M={}): # ator_falcao.py anota se a cena foi desenhada quadro a quadro
    if n not in M:a=f'{D}a/{n}.json';M[n]=(json.load(open(a))['passo']==1) if os.path.exists(a) else n in('vidro','grito','chega','bote')
    return M[n]
def poe(im,o,u): # ator em outro lugar/tamanho: e=escala, x/y=deslocamento, esp=espelhado, r=giro, mov=[(t,x,y,e)...]
    e,x,y=o.get('e',1.),o.get('x',0),o.get('y',0)
    if 'mov' in o:M=o['mov'];x,y,e=[float(np.interp(u,[m[0] for m in M],[m[k] for m in M])) for k in(1,2,3)]
    if o.get('esp'):im=im[:,::-1]
    pm=im.astype(np.float32);pm[...,:3]*=pm[...,3:]/255;c,z=math.cos(math.radians(o.get('r',0)))*e,math.sin(math.radians(o.get('r',0)))*e;A=np.array([[c,z,960+x-c*960-z*540],[-z,c,540+y+z*960-c*540]],np.float32)
    if e<.7:k=.7/e;pm=cv2.GaussianBlur(pm,(0,0),.45*k)
    q=cv2.warpAffine(pm,A,(W,H),flags=cv2.INTER_LINEAR);al=np.maximum(q[...,3:],1e-3);q[...,:3]*=255/al;return np.clip(q,0,255).astype(np.uint8)
def quadro(i):
    t=i/FPS;p=next(p for p in reversed(P) if p['t']<=t+1e-6);u=t-p['t'];dur=p['fim']-p['t'];b=None
    for c in p['cam']:
        if c[0]=='clip' and c[1]=='soco':b=ler(perto(D+'r/soco/',int(min(231,c[2]+u*24*c[3])))).copy()
        elif c[0]=='clip':
            d=CLI[(c[1],c[2])];k=int(u*FPS)+1
            while k>1 and not os.path.exists(f'{d}{k:04d}.jpg'):k-=1
            b=ler(f'{d}{k:04d}.jpg').copy()
        elif c[0]=='placa':b=ler(f'{D}r/placa_{c[1]}.png').copy()
        elif c[0] in('ator','mini'):
            q=int(round(np.interp(u,[a for a,_ in c[2]],[z for _,z in c[2]])));o=c[3] if c[0]=='ator' and len(c)>3 else {};q=(q-1)%o['ciclo']+1 if 'ciclo' in o else q;q=q if passo1(c[1]) else (q-1)//2*2+1;im=ler(perto(f'{D}a/{c[1]}/',q),1);im=poe(im,o,u) if set(o)-{'ciclo'} else im
            if c[0]=='mini':
                e=c[5];y=c[4]+700*(1-min(1,u/.35))**3+8*math.sin(u*2.6);dt=t-c[6]
                if dt>0:y+=-60*math.sin(min(1,dt/.22)*math.pi)+2600*max(0,dt-.2)**2 # fica no ar um instante e cai
                im=cv2.resize(im,None,fx=e,fy=e,interpolation=cv2.INTER_AREA);sobre(b,im,int(c[3]-im.shape[1]*.5),int(y-im.shape[0]*.93));continue
            sobre(b,im)
        elif c[0]=='g':
            k=int((t-c[2])*FPS+1e-4);g=GG[c[1]]
            if k<0:continue
            k=min(k,math.ceil(g['dur']*24)-1);im=ler(f"{D}g/{c[1]}/{k:04d}.{'webp' if g['alfa'] else 'jpg'}",g['alfa'])
            if not g['alfa']:b=im.copy()
            else:FRENTE.append(im) if g['cena'] in('pop','credito','km','km2','proibido','shh','medidor','binoculo','balao','km4','altura','anos','neuro','volts','raiof','selo') else sobre(b,im)
    # câmera: aproximação lenta, empurrãozinho no corte e tremor no impacto
    v=min(1,u/max(dur,.01));z=p['z'][0]+(p['z'][1]-p['z'][0])*v;z*=1+(.045*math.exp(-u*14) if p['soco'] else 0);sx=sy=0.
    for h in p['treme']:
        d=t-h
        if 0<=d<.6:k=math.exp(-d*8)*26;sx+=k*math.sin(d*92+1);sy+=k*math.cos(d*77);z*=1+.05*math.exp(-d*7)
    mx=30/W if sx or sy else 0;z=max(z,1+2*mx*abs(1 if mx else 0)*.6);fx,fy=p['f'];w,h_=W/z,H/z;x0=min(max(fx*W-w*fx+sx,0),W-w);y0=min(max(fy*H-h_*fy+sy,0),H-h_)
    if abs(z-1)>1e-3 or sx or sy:b=cv2.warpAffine(b,np.array([[z,0,-x0*z],[0,z,-y0*z]],np.float32),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    for im in FRENTE:sobre(b,im)
    FRENTE.clear();return b
FRENTE=[];GG={g['id']:g for g in G}
def um(i):
    b=quadro(i)
    if RASC:b=cv2.resize(b,(960,540),interpolation=cv2.INTER_AREA)
    return b.tobytes()
if __name__=='__main__':
    RASC='--rasc' in sys.argv;t=time.time();CLI=prep();print('clipes',round(time.time()-t),flush=True);graf();print('gráficos',round(time.time()-t),flush=True)
    if '--so' in sys.argv:
        os.makedirs(D+'qs',exist_ok=True)
        for s in sys.argv[sys.argv.index('--so')+1].split(','):cv2.imwrite(f'{D}qs/{float(s):07.2f}.jpg',cv2.resize(quadro(int(float(s)*24)),(960,540),interpolation=cv2.INTER_AREA))
        sys.exit()
    if '--planos' in sys.argv: # uma folha com dois instantes de cada plano
        Q=[(p['t']+(p['fim']-p['t'])*k) for p in P for k in(.3,.85)]
        def mini(t):return cv2.resize(quadro(int(t*24)),(384,216),interpolation=cv2.INTER_AREA)
        with Pool(4) as pool:F=pool.map(mini,Q,4)
        for k in range(0,len(F),50):
            o=np.zeros((216*10,384*5,3),np.uint8)
            for j,f in enumerate(F[k:k+50]):y,x=j//5*216,j%5*384;o[y:y+216,x:x+384]=f;cv2.putText(o,f'{Q[k+j]:.1f}',(x+6,y+22),0,.6,(0,255,255),2)
            cv2.imwrite(f'{D}folha{k//50}.jpg',o)
        print(len(P),'planos, fim',round(FIM,1),round(time.time()-t));sys.exit()
    DE=int(sys.argv[sys.argv.index('--de')+1]) if '--de' in sys.argv else 0;L=(960,540) if RASC else (W,H);e=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{L[0]}x{L[1]}','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','23' if RASC else '17','-preset','veryfast' if RASC else 'medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',sys.argv[2]],stdin=sp.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(um,range(DE,int(sys.argv[sys.argv.index('--ate')+1]) if '--ate' in sys.argv else NQ),12):e.stdin.write(b)
    e.stdin.close();print(NQ,'quadros',e.wait(),round(time.time()-t))
