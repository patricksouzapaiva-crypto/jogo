"""render4.py folha SAIDA t... | video SAIDA a b | sons ARQ | lista | tudo PASTA [cenas] : igual ao motor do episódio 3, com as cenas do episódio 4"""
import sys,os
_A=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,_A)
import cenas4
C6=[]
for _n in('caso6','q5','q4','q3','q2','q1','qf'):
    if os.path.exists(f'{_A}/{_n}.py'):
        _L=getattr(__import__(_n),'CENAS')
        if _n[0]=='q':# nome único por cena: vira o nome do arquivo de cada uma
            def _nome(f,n):h=lambda T,t,g:f(T,t,g);h.__name__=n;return h
            _L=[(a,b,_nome(f,f'{_n}_{i:02d}')) for i,(a,b,f) in enumerate(_L)]
        C6+=_L
from pec4 import *
import importlib.util as IU
CENAS=[(a,f) for a,b,f in cenas4.CENAS_H+C6];FIM=(cenas4.CENAS_H+C6)[-1][1]
# cada letreiro, placa, carimbo, folhinha e laço anota a hora em que nasceu: os sons saem daí (som_auto.py)
import atexit,json,inspect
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
for _m in('mais','pecas5','q5','q4','q3','q2','q1','qf'):
    _M=sys.modules.get(_m)
    for _n in('letreiro','placa','selo_','folhinha','laco'):
        if _M and hasattr(_M,_n):setattr(_M,_n,_anota(_n,getattr(_M,_n)))
def _grava():
    if EV and sys.argv[1]=='video':os.makedirs('/dev/shm/ep4/ev',exist_ok=True);json.dump([[v,k[0],k[1]] for k,v in EV.items()],open(f'/dev/shm/ep4/ev/{float(sys.argv[3]):.2f}.json','w'))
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
