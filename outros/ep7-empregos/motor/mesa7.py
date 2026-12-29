"""Mesa do episódio 7 : duração, ambientes e sons novos."""
import numpy as np
SR=48000;FIM=875.87+__import__('estica').TOTAL
from mesa6 import M6
def M7(C,corta,som,tons):
    def piui(d):# apito a vapor : acorde de flautas graves que abre e fecha macio, com um tiquinho de sopro
        t=np.arange(int(d*SR))/SR;v=1+.004*np.sin(6.2832*5.5*t)-.03*np.exp(-t/.05);f=np.cumsum(v)/SR;x=sum(a*np.sin(6.2832*q*f+i) for i,(q,a) in enumerate(((370,1),(440,.8),(554,.7),(740,.28),(880,.2),(1108,.12))));n=corta(np.random.default_rng(3).normal(size=(len(t),1)).astype(np.float32),300,1500)[:,0];x+=.35*n/np.abs(n).max()*2;x*=np.clip(t/.045,0,1)*np.clip((d-t)/.09,0,1);return np.stack([x,x],1)/np.abs(x).max()
    C['piui_c',None]=piui(.21);C['piui_l',None]=piui(1.25)
    M=dict(M6(C,corta,som,tons));M.update({
    'trem_':(-33,[('trem',0,0,1.9,None,2400,0.)]),'alavanca':(-24,[('trinco',0,0,.5,None,4200,None),('grade',-4,.03,.9,None,2200,None),('impacto',-6,.03,.8,None,1200,None)]),
    'moedas':(-29,[('moeda',0,0,.8,None,5200,None)]),'garrafa_':(-26,[('vidro',-2,0,.5,None,4200,None),('soco',-1,0,.35,None,1200,None)]),
    'patinhas_':(-28,[('patinhas',0,0,1.6,None,3800,0.)]),'cano_bate':(-23,[('metal',0,0,1.4,None,2600,0.),('soco',-3,0,.35,None,900,None)]),'cano_longe':(-30,[('metal',0,0,1.6,None,1200,0.)]),
    'arrasta':(-31,[('pano',0,0,1.4,None,3000,None)]),'crepita':(-30,[('timpano',0,0,1.2,None,420,None)]),'batidao':(-19,[('boom1',0,0,2.4,None,500,None),('impacto',-3,0,1.4,None,2000,None)]),
    'gira_':(-32,[('catraca',0,0,.7,None,3200,None)]),'rolar':(-27,[('carta',0,0,.3,None,3000,None),('soco',-4,.12,.25,None,900,None),('soco',-6,.32,.25,None,900,None)]),
    'etiqueta':(-28,[('corda',0,0,.4,None,4000,None),('pop2',-5,.05,.4,None,None,None)]),'zumbe_':(-34,[('trafo',0,0,2.6,60,900,1.)])});M.update({'piui':(-26,[('piui_c',0,0,.21,None,2600,None)]),'piui_longe':(-33,[('piui_l',0,0,1.25,None,1100,None)]),'galho_cai':(-25,[('soco',0,0,.4,None,2400,None),('galho',-7,0,.6,None,2600,None)]),'roer':(-29,[('racha',0,0,.35,None,3000,None),('racha',-4,.22,.3,None,2800,None),('racha',-2,.43,.3,None,2900,None)]),
    'pilha_papel':(-29,[('carta',0,0,.4,None,3800,None),('papel',-3,.16,.6,None,3600,None),('soco',-6,.10,.25,None,1000,None)]),'agua_sobe':(-27,[('bolhas1',0,0,1.6,90,1700,1.75),('splash',-6,.2,1.8,40,1400,.55)]),'concha_fecha':(-22,[('trinco',0,0,.35,None,2600,None),('soco',0,0,.35,None,1400,None),('carta',-6,0,.3,None,2600,None)]),
    'sirene_alarme':(-29,[('sirene',0,0,1.0,200,2200,0.)]),'porta_cadeira':(-28,[('couro',0,0,.6,None,2600,None),('porta',-4,.1,.8,None,1500,None)]),'jato':(-28,[('splash',0,0,.8,120,2600,.55)]),'rede_cai':(-26,[('pano',-3,0,.45,None,3000,None),('splash',0,.28,1.5,70,3000,.55),('gotas',-8,.5,1.2,None,3000,None)]),
    'bip_det':(-33,[('bip',0,0,.14,None,1500,None)]),'chamas_nao':(-30,[('soco',0,0,.3,None,900,None)]),'respiro_boto':(-27,[('splash',-3,0,.9,90,2200,.55),('vapor',-6,.03,.5,None,2200,None)])});return M
AGUA=()
AMB7=[('vento1',40,900,8.,[(129.9,140.4,-39,.8,.4),(26.7,29.4,-40,.3,.2),(410.1,412.4,-38,.3,.2),(456.5,459.9,-39,.3,.3),(636.7,649.4,-37,.8,.8),(781.6,801.4,-39,.8,.6),(818.6,822.4,-41,.4,.3)]),
('grilos',300,4200,1.,[(137.9,140.35,-37,.4,.15),(0.,.01,-90,.001,.001),(227.0,228.4,-35,.15,.1),(244.9,246.5,-36,.15,.1),(341.7,344.6,-36,.3,.2),(423.5,426.1,-39,.3,.2)]),
('mata',150,3200,1.,[(74.7,82.6,-37,.3,.2),(147.1,149.2,-37,.2,.2),(204.5,206.9,-37,.3,.2),(210.2,214.9,-37,.2,.2),(250.2,253.6,-37,.3,.2),(255.5,258.0,-37,.2,.2),(412.4,414.5,-38,.2,.2),(428.1,433.8,-38,.3,.2),(500.0,510.7,-39,.4,.3),(548.3,552.0,-38,.3,.2)]),
('riach',100,3000,1.,[(169.9,172.3,-34,.6,.8),(175.9,185.3,-35,.3,.3),(206.9,210.0,-35,.2,.2),(216.1,222.9,-35,.3,.3),(236.2,237.4,-35,.1,.1),(353.1,355.0,-35,.2,.2)]),
('barcoagua',80,2600,1.,[(35.25,36.4,-33,.08,.1),(652.9,661.5,-35,.4,.3),(664.6,674.9,-35,.3,.3),(684.0,691.5,-36,.3,.2),(701.2,706.1,-36,.3,.2),(733.5,743.3,-37,.4,.3),(759.6,781.4,-36,.5,.5),(801.6,811.0,-36,.4,.3),(814.5,818.5,-36,.3,.2),(822.5,832.0,-35,.4,.5)]),
('onda',50,1600,1.,[(846.5,852.3,-37,.4,.3)]),('passos',100,2200,1.,[(554.7,558.7,-38,.4,.2)]),('plateia',100,1100,1.,[(554.7,562.6,-39,.5,.3),(384.3,385.8,-38,.2,.2)]),('trem',30,800,1.,[(526.4,528.2,-37,.3,.2),(530.9,533.0,-35,.2,.1),(552.1,554.5,-37,.3,.2),(578.7,580.0,-35,.2,.1)])]

from estica import f as _f;AMB7=[(n,lo,hi,ss,[(_f(a),_f(b),g,e,s) for a,b,g,e,s in L]) for n,lo,hi,ss,L in AMB7]
