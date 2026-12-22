"""Baixa modelos/texturas CC0 da Poly Haven para /dev/shm/bl/ph. Uso: baixar.py"""
import json,os,urllib.request as u,concurrent.futures as cf
D='/dev/shm/bl/ph';MOD={'lambis_shell':'2k','coast_rocks_01':'1k','coast_rocks_05':'1k','rock_moss_set_01':'1k','boulder_01':'1k','rock_07':'1k','rock_09':'1k'};TEX={'coast_sand_01':'2k','coral_ground_02':'1k','coral_mud_01':'1k'}
def g(url,arq=None):
    d=u.urlopen(u.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read()
    if arq:os.makedirs(os.path.dirname(arq),exist_ok=True);open(arq,'wb').write(d)
    return d
fila=[]
for n,r in MOD.items():
    f=json.loads(g(f'https://api.polyhaven.com/files/{n}'))['gltf'][r]['gltf'];fila.append((f['url'],f'{D}/{n}/m.gltf'));fila+=[(v['url'],f'{D}/{n}/{k}') for k,v in f['include'].items()]
for n,r in TEX.items():
    f=json.loads(g(f'https://api.polyhaven.com/files/{n}'))
    for k,c in(('Diffuse','cor'),('nor_gl','normal'),('Rough','rug'),('Displacement','alt')):
        if k in f:fila.append((f[k][r]['jpg']['url'],f'{D}/{n}/{c}.jpg'))
with cf.ThreadPoolExecutor(12) as e:list(e.map(lambda q:g(*q),fila))
print(len(fila),'arquivos')
