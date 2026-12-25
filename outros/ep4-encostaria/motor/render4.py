"""render4.py folha SAIDA t... | video SAIDA a b | sons ARQ | lista | tudo PASTA [cenas] : igual ao motor do episódio 3, com as cenas do episódio 4"""
import sys,os
_A=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,_A)
import cenas4
C6=[]
for _n in('caso6','q5','q4','q3','q2','q1','qf'):
    if os.path.exists(f'{_A}/{_n}.py'):C6+=getattr(__import__(_n),'CENAS')
from pec4 import *
import importlib.util as IU
CENAS=[(a,f) for a,b,f in cenas4.CENAS_H+C6];FIM=(cenas4.CENAS_H+C6)[-1][1]
def quadro(T,g):
    i=max(k for k,(a,f) in enumerate(CENAS) if round(a*FPS)/FPS<=g+1e-6);a=round(CENAS[i][0]*FPS)/FPS;T.c.resetMatrix();T.c.restoreToCount(1);CENAS[i][1](T,g-a,g);return T.a[...,:3].copy()
s=IU.spec_from_file_location('render3',_A+'/../../ep3-sobreviveria/motor/render.py');os.environ['AMOSTRA']='1';R=IU.module_from_spec(s);s.loader.exec_module(R);R.quadro=quadro;R.CENAS=CENAS;R.FIM=FIM;R.__file__=os.path.abspath(__file__);R.SONS=SONS
if __name__=='__main__':
    m=sys.argv[1]
    if m=='folha':R.folha(sys.argv[2],[float(x) for x in sys.argv[3:]])
    elif m=='video':R.video(sys.argv[2],float(sys.argv[3]),float(sys.argv[4]))
    elif m=='lista':print('\n'.join(f'{i:03d} {a:.2f} {b:.2f} {f.__name__}' for i,a,b,f in R.cortes()))
    elif m=='tudo':
        src=open(_A+'/../../ep3-sobreviveria/motor/render.py').read();src=src[src.index("    elif m=='tudo'"):].split('\n',1)[1];import textwrap;exec(textwrap.dedent(src),{**vars(R),'__file__':os.path.abspath(__file__)})
