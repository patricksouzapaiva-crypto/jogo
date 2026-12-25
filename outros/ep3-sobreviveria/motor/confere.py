"""confere.py VIDEO [de ate] — acha defeitos no tempo: pisca de um quadro só (algo aparece e some), congelado e preto.
Compara cada quadro com o vizinho de antes e o de depois; se os vizinhos concordam entre si e ele não, é pisca."""
import sys,subprocess as sp,numpy as np
v=sys.argv[1];a,b=(float(x) for x in sys.argv[2:4]) if len(sys.argv)>3 else (0,1e9);w,h=240,135
p=sp.Popen(['ffmpeg','-v','error','-ss',str(a)]+(['-t',str(b-a)] if b<1e8 else [])+['-i',v,'-vf',f'scale={w}:{h}:flags=area','-pix_fmt','gray','-f','rawvideo','-'],stdout=sp.PIPE)
F=[];n=0;par=0;cong=[];P=[]
while True:
    q=p.stdout.read(w*h)
    if len(q)<w*h:break
    F.append(np.frombuffer(q,np.uint8).reshape(h,w).astype(np.float32));t=a+n/24
    if F[-1].mean()<3:P.append(t)
    if len(F)>1:
        par=par+1 if np.abs(F[-1]-F[-2]).mean()<.02 else 0
        if par==12:cong.append(t-.5)
    if len(F)==3:
        x,y,z=F;d=(np.minimum(np.abs(y-x),np.abs(y-z))>34)&(np.abs(x-z)<8);k=d.reshape(h//15,15,w//15,15).mean((1,3))
        if (k>.6).any() and d.mean()<.6:j=np.unravel_index(k.argmax(),k.shape);print(f'pisca {t-1/24:7.2f}s área {100*d.mean():4.1f}% em x={j[1]*15*8} y={j[0]*15*8}')
        F.pop(0)
    n+=1
print('quadros',n,'| congelado em',[f'{c:.1f}' for c in cong],'| preto em',[f'{c:.2f}' for c in P[:1]+[q for o,q in zip(P,P[1:]) if q-o>.1]])
