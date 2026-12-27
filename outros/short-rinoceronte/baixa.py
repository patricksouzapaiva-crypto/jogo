"""Baixa os modelos das cenas técnicas (Sketchfab, CC BY; a chave fica no cofre do ambiente) para /dev/shm/ob/tec."""
import json,subprocess,os
D='/dev/shm/ob/tec/';os.makedirs(D,exist_ok=True)
for n,u in(('cranio-rino','64cd5070083349e18a92cefc42dc1306'),('cranio-boi','83f4ee24948a4d338aad0afe1a3f41ed'),('mao','bd76658e1afc4802bd84169bf27e9144'),('mao2','145bf7391dab43f28914215f8adf6e32')):
    if os.path.exists(D+n+'.glb'):continue
    d=json.loads(subprocess.check_output(['curl','-sSf','-m','40','https://api.sketchfab.com/v3/models/'+u+'/download']))
    subprocess.run(['curl','-sSLf','-m','100','-o',D+n+'.glb',d['glb']['url']],check=True);print(n,os.path.getsize(D+n+'.glb'),d['glb'].get('size'),flush=True)
