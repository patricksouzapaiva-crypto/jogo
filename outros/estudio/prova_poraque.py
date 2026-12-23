"""Prova do poraquê: prova_poraque.py saida.png [largura] [vista]"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from nucleo import *;import nucleo,ave as V,poraque as O
L=int(sys.argv[2]) if len(sys.argv)>2 else 960;v=sys.argv[3] if len(sys.argv)>3 else 'lado';s=limpar();preparar(larg=L,amostras=5,borrao=False,plano=True);s.render.resolution_y=L*9//16;s.cycles.max_bounces=0;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.62,.70,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=1.
nucleo.SOL=V.SOL;P=O.criar();x=np.linspace(0,1,9);O.posar(P,dict(eixo=np.stack([-2.3+4.9*x,.42*np.sin(x*6.2+.4)*x,.10*np.sin(x*5)],1),t=.6,bravo=.25,palp=.12,boca=-.6,olhar=(0,0)))
c=camera(94,8);c.data.dof.use_dof=False;mirar(c,*{'lado':((-3.6,-9.5,2.0),(.05,0,-.05)),'cara':((-6.6,-2.6,.9),(-1.95,0,.02)),'frente':((-8.2,-.4,.7),(-2.,0,0))}[v]);foto(sys.argv[1])
