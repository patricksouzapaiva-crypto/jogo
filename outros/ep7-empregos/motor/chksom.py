"""chksom.py : confere se todo som pedido existe na mesa e se o arquivo dele existe"""
import json,os
L=open('mixa7.py').read().split('\n');k=next(i for i,l in enumerate(L) if l.startswith('fx=np.zeros'));h={'__file__':os.path.abspath('mixa7.py')};exec('\n'.join(L[:k]),h);M=h['M'];U={e[1] for e in json.load(open('/dev/shm/ep7/sons.json'))}
print('sem mesa:',sorted(U-set(M)));f=set()
for n in U&set(M):
    for a in M[n][1]:
        try:h['som'](a[0],a[6])
        except Exception as e:f.add((n,a[0],type(e).__name__))
for a in h['AMB']:
    try:h['som'](a[0],a[3])
    except Exception as e:f.add(('amb',a[0],type(e).__name__))
print('sem arquivo:',f)
