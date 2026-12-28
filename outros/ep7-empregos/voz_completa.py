"""Voz do episódio 7 inteiro: prévia aprovada (0 a 172,4167 s) + b (5 e 4) + c (intervalo e 3) + d (2) + e (1 e final).
Alinha a gravação com o ROTEIRO.md, corta a direção lida em voz alta e abre as pausas escritas no roteiro.
voz_completa.py PASTA_VOZ [conf]  -> voz-ep.wav, voz-ep.json, marcas-ep.json"""
import sys,json,wave,re,unicodedata,difflib,numpy as np
from scipy.signal import resample_poly
D=sys.argv[1]+'/';CONF=len(sys.argv)>2;FIMA=172.4166667
def le(p):w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768,w.getframerate()
nz=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
# roteiro -> frases com pausa depois
R=open('ROTEIRO.md').read();SEC={}
for t in re.split(r'\n## ',R):
    k=t.split('\n')[0];F=[];sec=t.split('**Tela:**')[0]
    for b in re.split(r'\n\s*\n',sec):
        b=b.strip()
        for l in b.split('\n'):
            l=l.strip()
            if l.startswith('*(') and F:
                m=re.search(r'([\d,]+) segundo',l);F[-1][1]=float(m.group(1).replace(',','.')) if m else 1.
            elif l.startswith('>'):
                l=l[1:].strip()
                if not l:
                    if F:F[-1][1]=max(F[-1][1],.5)
                    continue
                for f in re.split(r'(?<=[.?!])\s+(?=[A-ZÉÁÓÍ"])',l):F.append([f,.17])
                F[-1][1]=.5
    SEC[k]=F
g=lambda p:[f for k,v in SEC.items() if k.startswith(p) for f in v]
J={'b':[('5',g('5.')),('4',g('4.'))],'c':[('i',g('Intervalo')),('3',g('3.'))],'d':[('2',g('2.'))],'e':[('1',g('1.')),('f',g('Final'))]}
ENTRA={'5':2.6,'4':2.6,'i':2.4,'3':2.8,'2':3.2,'1':3.4,'f':12.}   # respiro no fim de cada parte (passagem)
EXTRA=eval(open('voz_ajustes.txt').read()) if __import__('os').path.exists('voz_ajustes.txt') else {}
A,_=le(D+'voz.wav');VA=json.load(open(D+'voz.json'));n0=int(FIMA*48000);A=A[:n0];A=np.concatenate([A,np.zeros(n0-len(A),np.float32)])
rms=lambda v:np.sqrt(np.mean(v[abs(v)>.02]**2));RA=rms(A);Y=[A];V=[list(w) for w in VA if w[1]<FIMA];M={};T=FIMA;FR=[]
for b,parts in J.items():
    x,r=le(D+f'bruto-{b}.wav');W=json.load(open(D+f'bruto-{b}.json'));F=[];
    for nome,fs in parts:
        for i,(f,p) in enumerate(fs):F.append([nome,i,f,ENTRA[nome] if i==len(fs)-1 else p])
    alvo=[(nz(w),i) for i,f in enumerate(F) for w in f[2].split() if nz(w)];tem=[nz(w[0]) for w in W]
    # começa depois da direção: melhor deslocamento
    sm=lambda s:difflib.SequenceMatcher(None,[a for a,_ in alvo[:40]],tem[s:s+44],autojunk=False).ratio()
    s0=max(range(0,max(1,len(tem)-len(alvo)+40)),key=sm);o=difflib.SequenceMatcher(None,[a for a,_ in alvo],tem[s0:],autojunk=False)
    par={};S=s0
    for i,j,n in o.get_matching_blocks():
        for k in range(n):par[i+k]=s0+j+k
    for tag,i1,i2,j1,j2 in o.get_opcodes():   # números escritos em algarismo etc.: casa as pontas do trecho
        if tag=='replace':par[i1]=s0+j1;par[i2-1]=s0+j2-1 if j2>j1 else s0+j1
    s0=par[min(par)]
    if CONF:
        print(f'## {b} começa na palavra {s0} ({W[s0][1]} s) casadas {len(par)}/{len(alvo)}')
        for tag,i1,i2,j1,j2 in o.get_opcodes():
            if tag!='equal':print('  ',tag,' '.join(a for a,_ in alvo[i1:i2]),'=>',' '.join(w[0] for w in W[S+j1:S+j2]),'@',W[min(S+j1,len(W)-1)][1])
    def quieto(a,c):k=int(.04*r);t=np.arange(int(a*r),max(int(a*r)+1,min(int(c*r),len(x))-k),k//4);return (t[int(np.argmin([np.sum(x[i:i+k]**2) for i in t]))]+k//2)/r
    ini={};fim={}
    for a,(w,i) in enumerate(alvo):
        if a in par:ini.setdefault(i,W[par[a]][1]);fim[i]=W[par[a]][2]
    cur=quieto(max(0,W[s0-1][2]-.02) if s0 else 0,W[s0][1]+.02);seg=[];t=0.
    for i,(nome,k,f,p) in enumerate(F):
        if k==0:M[nome]=round(T+t,2)
        prox=next((ini[j] for j in range(i+1,len(F)) if j in ini),len(x)/r-.02);e=fim.get(i,prox);fn=next((w[2] for w in W if w[1]>=prox-.001),prox);q=quieto(max(e-.05,cur+.1),max(prox+.03,e+.1) if prox-e>.15 else fn-.05) if i+1<len(F) else min(len(x)/r-.02,e+.45)
        lv=20*np.log10(np.sqrt((x[int((q-.015)*r):int((q+.015)*r)]**2).mean())+1e-9)
        if lv>-42:print('CORTE BARULHENTO',nome,k,f[:50],round(q,2),round(lv,1))
        p=EXTRA.get((nome,k),p);buraco=max(0,prox-e) if i+1<len(F) else 0
        # a pausa do roteiro conta com o respiro natural
        d=max(.0,p-max(0,buraco-.25)) if p>=.5 else p
        z=x[int(cur*r):int(q*r)].copy();h=int(.008*r);z[:h]*=np.linspace(0,1,h);z[-h:]*=np.linspace(1,0,h)
        for w,s,e2 in W:
            if cur-.05<=s<q-.02:V.append([w,round(T+t+max(0,s-cur),2),round(T+t+min(e2,q)-cur,2)])
        FR.append([nome,k,round(T+t+max(0,ini.get(i,cur)-cur),2),round(T+t+min(e,q)-cur,2),f])
        seg+=[z,np.zeros(int(d*r),np.float32)];t+=(len(z)+int(d*r))/r;cur=q
    y=np.concatenate(seg);y=resample_poly(y,2,1);y=y*(RA/rms(y));Y.append(y);T+=len(y)/48000
y=np.concatenate(Y);y=np.tanh(y*.98)/.98;y*=min(1,.95/abs(y).max());M['fim']=round(T,2);print(M,'dur',len(y)/48000)
o=wave.open(D+'voz-ep.wav','wb');o.setparams((1,2,48000,0,'NONE',''));o.writeframes((y*32767).astype(np.int16).tobytes())
json.dump(V,open(D+'voz-ep.json','w'),ensure_ascii=False);json.dump(M,open(D+'marcas-ep.json','w'));json.dump(FR,open(D+'frases-ep.json','w'),ensure_ascii=False)
for f in FR:print(f[0],f[1],f[2],f[3],f[4][:70]) if '-l' in sys.argv else 0
