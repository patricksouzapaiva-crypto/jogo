"""aparar.py bruto.wav bruto.json "primeiras palavras" "últimas palavras" saida.wav saida.json — tira a instrução lida antes do texto e o que sobra depois (corte no silêncio)."""
import sys,json,wave,numpy as np,difflib,unicodedata,re
n=lambda s:re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',s.lower()))
B,J,A,Z,S,K=sys.argv[1:7];p=json.load(open(J));q=[n(w) for w,_,_ in p]
def acha(f,ini=0):
    f=[n(w) for w in f.split()];r=[(sum(difflib.SequenceMatcher(None,a,q[i+j]).ratio() for j,a in enumerate(f))/len(f),-i) for i in range(ini,len(q)-len(f)+1)];v,i=max(r);assert v>.7,(f,v);return -i,-i+len(f)-1
i0,_=acha(A);_,i1=acha(Z,i0);w=wave.open(B);R=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)
e=np.convolve(np.abs(x),np.ones(R//50)/(R//50),'same')
def calmo(a,b):a,b=int(max(0,a)*R),int(min(len(x)/R,b)*R);return a+int(np.argmin(np.convolve(e[a:b],np.ones(R//12)/(R//12),'same')))
a=calmo(p[i0][1]-.55,p[i0][1]+.05);b=calmo(p[i1][2]+.05,p[i1][2]+.9) if i1+1<len(p) else min(len(x),int((p[i1][2]+1.)*R))
y=x[a:b].copy();f=R//60;y[:f]*=np.linspace(0,1,f);y[-3*f:]*=np.linspace(1,0,3*f);o=wave.open(S,'wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(R);o.writeframes(y.astype(np.int16).tobytes());o.close()
json.dump([(w_,round(s-a/R,2),round(t-a/R,2)) for w_,s,t in p[i0:i1+1]],open(K,'w'),ensure_ascii=False);print(S,round(len(y)/R,1),'s | nível no corte',int(e[a]),int(e[min(b,len(e)-1)]),'|',p[i0][0],'...',p[i1][0])
