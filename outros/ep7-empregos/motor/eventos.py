"""eventos.py : anota quando cada letreiro/placa aparece (para sons7.py) sem gravar vídeo : amostra cada cena de 0,2 em 0,2 s
(eventos.py NOME [cenas]) -> /dev/shm/ep7/ev/NOME.json"""
import sys,json,os
from multiprocessing import Pool
SO=sys.argv[2:] if len(sys.argv)>2 else []
def um(k):
    import render7 as r,numpy as np
    T=r.R.Tela();r.EV.clear();er=[]
    for i,a,b,f in [x for x in r.R.cortes() if not SO or x[3].__name__ in SO][k::16]:
        n0,n1=round(a*24),round(b*24)
        for n in range(n0,n1,4):
            try:r.quadro(T,n/24)
            except Exception as e:er.append((f.__name__,repr(e)[:90]));break
    return [[v,k[0],k[1]] for k,v in r.EV.items()],er
if __name__=='__main__':
    os.makedirs('/dev/shm/ep7/ev',exist_ok=True);P=Pool(4)
    R=P.map(um,range(16),1);json.dump(sum((x for x,_ in R),[]),open(f'/dev/shm/ep7/ev/{sys.argv[1]}.json','w'));print(sum(len(x) for x,_ in R),'eventos');[print(e) for _,E in R for e in E]
