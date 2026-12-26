"""Mesa do episódio 6 : duração, ambientes e sons novos."""
import numpy as np,os
SR=48000;FIM=110.54
def M6(C,corta,som,tons):
    return {'sirene_':(-31,[('sirene',0,0,2.4,200,2600,0.)]),'grade_':(-20,[('grade',0,0,1.4,None,4200,None),('impacto',-2,.02,1.4,None,1500,None),('metal',-7,0,1.3,None,2600,0.)]),
    'carimbo_mesa':(-20,[('carimbo',0,0,.7,None,4200,None),('soco',-2,0,.4,None,1500,None),('impacto',-5,0,.9,None,1200,None)]),'ficha_cai':(-23,[('papel',-2,0,.6,None,4200,None),('soco',0,.18,.5,None,1600,None),('carta',-4,.18,.4,None,3800,None)]),
    'passos_c':(-29,[('soco',0,.10,.25,None,1100,None),('soco',-3,.26,.25,None,1000,None),('soco',-1,.40,.25,None,1100,None)]),'asas_':(-28,[('asas',0,0,.9,None,3600,None)]),'mugido':(-31,[('vaca',0,0,1.5,None,2600,0.)]),
    'enche_povo':(-34,[('plateia',0,0,1.6,None,1500,None)]),'pena_':(-35,[('folha',0,0,.7,None,2600,None)]),'riscadia':(-32,[('caneta',0,0,.4,200,4500,0.)]),'risca_giz':(-30,[('caneta',0,0,.45,300,4200,.3)]),'corta_quadro':(-26,[('carta',0,.05,.5,None,3600,None),('soco',-3,.20,.4,None,1500,None)]),
    'maquina':(-33,[('tique',0,0,.1,None,3800,None),('tique',-1,.07,.1,None,3400,None),('tique',0,.14,.1,None,3800,None),('tique',-2,.21,.1,None,3300,None),('tique',0,.29,.1,None,3800,None),('tique',-1,.36,.1,None,3500,None)]),
    'bico_fecha':(-22,[('estalo',0,0,.3,None,4000,None),('trinco',-2,.02,.4,None,3600,None),('soco',-3,0,.3,None,900,None)]),'grito_':(-21,[('timpano',0,0,1.,None,500,None),('impacto',-3,0,.9,None,1500,None)]),
    'loro_a':(-26,[('loro1',0,0,.9,250,5200,0.)]),'loro_b':(-28,[('loro2',0,0,.7,250,5200,0.)])}
AGUA=()
AMB6=[('grilos',300,4200,1.,[(39.0,48.0,-37,.4,.15),(65.0,66.75,-38,.2,.1),(80.1,82.95,-40,.5,.2)]),('mata',150,3200,1.,[(68.35,70.6,-35,.2,.2),(92.0,99.0,-35,.3,.3)]),('neve_vento',60,1100,2.,[(22.28,26.25,-34,.3,.2),(28.86,30.85,-34,.2,.2)]),('vento1',40,900,8.,[(17.25,18.8,-37,.2,.1),(104.6,110.5,-38,1.,.4)])]
