"""Mesa do episódio 7 : duração, ambientes e sons novos."""
SR=48000;FIM=172.42
from mesa6 import M6
def M7(C,corta,som,tons):
    M=dict(M6(C,corta,som,tons));M.update({
    'trem_':(-33,[('trem',0,0,1.9,None,2400,0.)]),'alavanca':(-24,[('trinco',0,0,.5,None,4200,None),('grade',-4,.03,.9,None,2200,None),('impacto',-6,.03,.8,None,1200,None)]),
    'moedas':(-29,[('moeda',0,0,.8,None,5200,None)]),'garrafa_':(-26,[('vidro',-2,0,.5,None,4200,None),('soco',-1,0,.35,None,1200,None)]),
    'patinhas_':(-28,[('patinhas',0,0,1.6,None,3800,0.)]),'cano_bate':(-23,[('metal',0,0,1.4,None,2600,0.),('soco',-3,0,.35,None,900,None)]),'cano_longe':(-30,[('metal',0,0,1.6,None,1200,0.)]),
    'arrasta':(-31,[('pano',0,0,1.4,None,3000,None)]),'crepita':(-30,[('timpano',0,0,1.2,None,420,None)]),'batidao':(-19,[('boom1',0,0,2.4,None,500,None),('impacto',-3,0,1.4,None,2000,None)]),
    'gira_':(-32,[('catraca',0,0,.7,None,3200,None)]),'rolar':(-27,[('carta',0,0,.3,None,3000,None),('soco',-4,.12,.25,None,900,None),('soco',-6,.32,.25,None,900,None)]),
    'etiqueta':(-28,[('corda',0,0,.4,None,4000,None),('pop2',-5,.05,.4,None,None,None)]),'zumbe_':(-34,[('trafo',0,0,2.6,60,900,1.)])});return M
AGUA=()
AMB7=[('vento1',40,900,8.,[(129.9,140.4,-39,.8,.4),(26.7,29.4,-40,.3,.2)]),('grilos',300,4200,1.,[(137.9,140.35,-37,.4,.15),(0.,.01,-90,.001,.001)]),('mata',150,3200,1.,[(74.7,82.6,-37,.3,.2),(147.1,149.2,-37,.2,.2)]),('riach',100,3000,1.,[(169.9,172.3,-34,.6,.8)]),('barcoagua',80,2600,1.,[(35.25,36.4,-33,.08,.1)])]
