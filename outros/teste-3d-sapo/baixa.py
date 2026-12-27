"""Baixa os materiais livres do teste do sapo (tudo CC0) para /dev/shm/sapo: sapo (ffish.asia, pelo Sketchfab, com a conta do ambiente) e floresta (Poly Haven)."""
import json,subprocess,os
from concurrent.futures import ThreadPoolExecutor as T
D='/dev/shm/sapo/ph/';F=[]
def js(u):return json.loads(subprocess.check_output(['curl','-sSf','-m','30',u]))
def api(a):return js('https://api.polyhaven.com/files/'+a)
F.append((api('mossy_forest')['hdri']['4k']['hdr']['url'],D+'floresta.hdr'))
for a,r in(('moss_01','2k'),('shrub_sorrel_01','2k'),('fern_02','2k'),('bark_debris_01','1k')):
    j=api(a);g=j['gltf'][r]['gltf'];b=D+a+'/';F.append((g['url'],b+a+'.gltf'));F+=[(v['url'],b+k) for k,v in g['include'].items()]
    k=next((k for k in j if 'alpha' in k.lower()),None)   # o recorte das folhas vem à parte
    if k:x=j[k]['2k'];F.append(((x.get('png') or x['jpg'])['url'],b+'alpha.png'))
for a in('mossy_rock','forrest_ground_01'):
    d=api(a)
    for k in('Diffuse','nor_gl','Rough','Displacement'):
        if k in d:F.append((d[k]['4k']['jpg']['url'],D+a+'/'+k+'.jpg'))
j=js('https://api.sketchfab.com/v3/models/eaab4311b5ee4d16b5235ff30c8ba1a1/download');F+=[(j['glb']['url'],'/dev/shm/sapo/orig/glb.glb'),(j['gltf']['url'],'/dev/shm/sapo/orig/gltf.zip')]
def g(x):
    os.makedirs(os.path.dirname(x[1]),exist_ok=True)
    return x[1],subprocess.run(['curl','-sSLf','-m','100','-o',x[1],x[0]]).returncode
with T(6) as t:
    for p,r in t.map(g,F):
        if r:print('FALHOU',p)
print(len(F),'arquivos')
import zipfile
z=zipfile.ZipFile('/dev/shm/sapo/orig/gltf.zip');os.makedirs('/dev/shm/sapo/z',exist_ok=True)
for n in z.namelist():
    if n.endswith('.jpeg'):open('/dev/shm/sapo/z/'+os.path.basename(n),'wb').write(z.read(n))
