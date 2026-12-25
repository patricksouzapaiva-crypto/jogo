"""Mesa do episódio 4: duração, água, ambiente de cada lugar e sons novos."""
import numpy as np
SR=48000;FIM=118.27
def M4(C,corta,som,tons):
    return {'tesoura_':(-27,[('trinco',0,0,.3,300,6000,None),('trinco',-3,.16,.3,300,6000,None),('clique',-5,.30,.3,None,5000,None)]),'gota_':(-31,[('gotas',0,0,.5,150,3600,7.8)]),'linha_':(-29,[('rasgo',0,0,.7,None,3000,2.1),('pano',-3,.1,.5,None,2800,None)]),
    'cerdas_':(-30,[('folha',0,0,.5,None,3600,None),('folha',-4,.22,.5,None,3000,None)]),'pegada_':(-22,[('baque',0,0,2.,None,900,None),('soco',-3,0,.5,None,1600,None)])}
AGUA=((56.0,57.67,-34),(62.0,66.35,-33))
AMB4=[('mata',150,3200,1.,[(0,10.9,-35,.8,.5),(24.0,26.9,-38,.2,.2)]),('mar3',60,1200,0.,[(45.95,48.0,-36,.2,.4)]),('riach',90,2200,8.,[(74.13,81.9,-38,.4,.5)]),('grilos',300,3000,2.,[(66.4,70.1,-42,.3,.4)])]
