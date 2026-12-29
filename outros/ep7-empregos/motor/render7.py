"""render5.py folha SAIDA t... | video SAIDA a b | lista | tudo PASTA [cenas] : motor do episódio 7"""
import sys,os
_A=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,_A)
import g7,estica
from pec7 import *
C5=[]
for _n in('e6','e5','e4','ei','e3','e2','e1','ef'):
    if os.path.exists(f'{_A}/{_n}.py'):
        _L=getattr(__import__(_n),'CENAS')
        def _nome(f,n):h=lambda T,t,g:f(T,t,g);h.__name__=n;return h
        C5+=[(*estica.cena(a,b),_nome(f,f'{_n}_{i:02d}_{f.__name__}')) for i,(a,b,f) in enumerate(_L)]
import importlib.util as IU,atexit,json,inspect
CENAS=[(a,f) for a,b,f in g7.CENAS_H+C5];FIM=(g7.CENAS_H+C5)[-1][1]
_AG=[0.];EV={}
def _anota(nome,f):
    sg=inspect.signature(f)
    def h(*a,**k):
        try:
            v=sg.bind(*a,**k).arguments;t=v.get('t',9)
            if 0<t<2.5:EV.setdefault((nome,str(v.get('s',v.get('txt',v.get('rx','')))),round(_AG[0]-t,1)),round(_AG[0]-t,3))
        except TypeError:pass
        return f(*a,**k)
    return h
for _m in('mais','aux7','g7','e6','e5','e4','ei','e3','e2','e1','ef'):
    _M=sys.modules.get(_m)
    for _n in('letreiro','placa','selo_','folhinha','laco'):
        if _M and hasattr(_M,_n):setattr(_M,_n,_anota(_n,getattr(_M,_n)))
def _grava():
    if EV and sys.argv[1]=='video':os.makedirs('/dev/shm/ep7/ev',exist_ok=True);json.dump([[v,k[0],k[1]] for k,v in EV.items()],open(f'/dev/shm/ep7/ev/{float(sys.argv[3]):.2f}.json','w'))
atexit.register(_grava)
def quadro(T,g):
    _AG[0]=g
    i=max(k for k,(a,f) in enumerate(CENAS) if round(a*FPS)/FPS<=g+1e-6);a=round(CENAS[i][0]*FPS)/FPS;T.c.resetMatrix();T.c.restoreToCount(1);CENAS[i][1](T,g-a,g);return T.a[...,:3].copy()
s=IU.spec_from_file_location('render3',_A+'/../../ep3-sobreviveria/motor/render.py');os.environ['AMOSTRA']='1';R=IU.module_from_spec(s);s.loader.exec_module(R);R.quadro=quadro;R.CENAS=CENAS;R.FIM=FIM;R.__file__=os.path.abspath(__file__);R.SONS=SONS
if __name__=='__main__':
    m=sys.argv[1]
    if m=='folha':R.folha(sys.argv[2],[float(x) for x in sys.argv[3:]])
    elif m=='video':R.video(sys.argv[2],float(sys.argv[3]),float(sys.argv[4]))
    elif m=='lista':print('\n'.join(f'{i:03d} {a:.2f} {b:.2f} {f.__name__}' for i,a,b,f in R.cortes()))
    elif m=='tudo':
        src=open(_A+'/../../ep3-sobreviveria/motor/render.py').read();src=src[src.index("    elif m=='tudo'"):].split('\n',1)[1];import textwrap;exec(textwrap.dedent(src),{**vars(R),'__file__':os.path.abspath(__file__)})
