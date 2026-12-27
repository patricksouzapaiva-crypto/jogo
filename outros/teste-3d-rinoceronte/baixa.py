"""Baixa os materiais livres do teste: rinoceronte (CC BY, LasquetiSpice) e savana (Poly Haven, CC0) para /dev/shm/ob/ph."""
import json,subprocess,os
from concurrent.futures import ThreadPoolExecutor as T
D='/dev/shm/ob/ph/';F=[]
def api(a):return json.loads(subprocess.check_output(['curl','-sSf','-m','30','https://api.polyhaven.com/files/'+a]))
F.append((api('plains_sunset')['hdri']['8k']['hdr']['url'],D+'plains.hdr'))
for a,r in (('grass_medium_01','1k'),('grass_medium_02','1k'),('grass_bermuda_01','1k'),('wild_rooibos_bush','1k'),('searsia_lucida','1k'),('namaqualand_stones_01','1k'),('namaqualand_boulder_04','2k'),('dry_branches_medium_01','1k'),('tree_small_02','2k')):
    g=api(a)['gltf'];g=g[r if r in g else sorted(g)[0]]['gltf'];b=D+a+'/';F.append((g['url'],b+a+'.gltf'));F+=[(v['url'],b+k) for k,v in g['include'].items()]
for a in('dry_ground_rocks','gravelly_sand'):
    d=api(a)
    for k in('Diffuse','nor_gl','Rough','Displacement'):
        if k in d:F.append((d[k]['4k']['jpg']['url'],D+a+'/'+k+'.jpg'))
# rinoceronte: cópia pública no conjunto Objaverse
import gzip
I='https://huggingface.co/datasets/allenai/objaverse/resolve/main/';C=json.loads(gzip.decompress(subprocess.check_output(['curl','-sSLf','-m','60',I+'object-paths.json.gz'])))
F.append((I+next(v for k,v in C.items() if k.startswith('32abc12d4fe44bd0')),'/dev/shm/ob/glb/32abc12d.glb'))
def g(x):
    os.makedirs(os.path.dirname(x[1]),exist_ok=True)
    return x[1],subprocess.run(['curl','-sSLf','-m','100','-o',x[1],x[0]]).returncode
with T(6) as t:
    for p,r in t.map(g,F):
        if r:print('FALHOU',p)
print(len(F),'arquivos')
