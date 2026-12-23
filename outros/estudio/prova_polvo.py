"""Prova do polvo: prova_polvo.py saida.png [largura] [cor] [pose]"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from nucleo import *;import nucleo,ave as V,polvo as O
L=int(sys.argv[2]) if len(sys.argv)>2 else 960;s=limpar();preparar(larg=L,amostras=5,borrao=False,plano=True);s.render.resolution_y=L*9//16;s.cycles.max_bounces=0;s.render.film_transparent=False;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.62,.70,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=1.
nucleo.SOL=V.SOL;P=O.criar(sys.argv[3] if len(sys.argv)>3 else 'inky');o=np.array([0,0,.42]);t=1.
B=[O.braco(i,o,1.75,0.,t,onda=.13) for i in range(8)];O.posar(P,dict(eixo=[o,(.0,0,.62),(.02,0,.95),(.16,0,1.35),(.42,0,1.66)],bracos=B,t=t,olhar=(0,0),palp=.08))
c=camera(94,8);c.data.dof.use_dof=False;mirar(c,(-6.2,-3.0,1.9),(0,0,.86));foto(sys.argv[1])
