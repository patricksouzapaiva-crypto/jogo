"""legenda.py VOZ-EP.json SAIDA.srt — legenda oculta: texto do roteiro com o tempo de cada palavra dita."""
import json,sys,re,difflib,unicodedata;from pathlib import Path
R=Path(__file__).resolve().parents[1]/'ROTEIRO.md';V=json.load(open(sys.argv[1]))
nor=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
S=R.read_text();cab=[(m.start(),m[1]) for m in re.finditer(r'^## (.+)$',S,re.M)];sec={}
for (i,t),(j,_) in zip(cab,cab[1:]+[(len(S),'')]):sec[t]=' '.join(l[1:].strip()+(' ¶' if l.strip()=='>' else '') for l in S[i:j].splitlines() if l.startswith('>'))
ordem=[t for t in sec if sec[t]];P=[w for t in ordem for w in (sec[t]+' ¶').split()]
V0=V;V=[v for v in V if v[1]<767];W=[];fim=set()
for w in P:
    if w=='¶':fim.add(len(W)-1)
    elif nor(w):W.append(w.replace('*',''))
a=[nor(w) for w in W];b=[nor(w[0]) for w in V];T=[None]*len(W)
for op,i0,i1,j0,j1 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
    if op=='equal':
        for k in range(i1-i0):T[i0+k]=(V[j0+k][1],V[j0+k][2])
    elif op=='replace' or op=='delete':
        s=V[j0][1] if j1>j0 else (V[j0-1][2] if j0 else 0);e=V[j1-1][2] if j1>j0 else (V[j0][1] if j0<len(V) else s)
        for k in range(i1-i0):T[i0+k]=(s+(e-s)*k/(i1-i0),s+(e-s)*(k+1)/(i1-i0))
        if '-v' in sys.argv:print(op,f'{s:.1f}',' '.join(W[i0:i1]),'|',' '.join(v[0] for v in V[j0:j1]))
B=[];cur=[]
for i,w in enumerate(W):
    cur.append(i);n=len(' '.join(W[k] for k in cur));folga=T[i+1][0]-T[i][1] if i+1<len(W) else 9;prox=len(W[i+1]) if i+1<len(W) else 0
    if folga>.7 or i in fim or (w[-1] in '.?!…:' and n>26) or (w[-1]==',' and n>52) or n+prox+1>78:B.append(cur);cur=[]
if cur:B.append(cur)
# o grito repetido do fim não está no roteiro como fala
G=[v for v in V0 if v[1]>767];i=len(W);W+=['"Mamãe,','polícia!"'];T+=[(G[-2][1],G[-2][2]),(G[-1][1],G[-1][2])];B.append([i,i+1])
f=lambda t:f'{int(t//3600):02d}:{int(t//60%60):02d}:{int(t%60):02d},{int(t*1000%1000):03d}';o=[]
for n,c in enumerate(B):
    s=T[c[0]][0];e=max(T[c[-1]][1]+.25,s+.9);e=min(e,T[B[n+1][0]][0]-.02) if n+1<len(B) else e;x=' '.join(W[k] for k in c)
    if len(x)>40:
        m=min((q.start() for q in re.finditer(' ',x)),key=lambda q:abs(q-len(x)/2)-(6 if x[q-1] in ',.?!' else 0));x=x[:m]+'\n'+x[m+1:]
    o.append(f'{n+1}\n{f(s)} --> {f(max(e,s+.3))}\n{x}\n')
Path(sys.argv[2]).write_text('\n'.join(o));print(len(o),'legendas; seções:',[(t,f(T[sum(len([w for w in sec[u].split() if w!="¶" and nor(w)]) for u in ordem[:k])][0])[3:8]) for k,t in enumerate(ordem)])
