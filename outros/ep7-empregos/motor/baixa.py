"""baixa.py < lista : nome fonte ref ; fonte = tag do fk (ref=indice) ou inat (ref=id). grava livre/NOME.jpg e soma em livre/lista.json"""
import sys,json,re,urllib.request,os,glob,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
D='/dev/shm/ep7/livre/';UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) media-research/1.0'}
g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read()
IN={str(p['id']):p for f in glob.glob('/dev/shm/ep7/inat/*.json') for p in json.load(open(f))}
def um(l):
    n,f,r=l.split()[:3]
    try:
        if f=='inat':
            p=IN[r];b=None
            for s in('original','large'):
                try:
                    b=g(p['url'].replace('medium',s));break
                except Exception:pass
            open(D+n+'.jpg','wb').write(b);i=dict(fonte='iNaturalist',autor=p['user'],lic=p['lic'],url=p['obs'],id=r)
        else:
            p=json.load(open(f'/dev/shm/ep7/fk/{f}.json'))[int(r)];pag=f"https://www.flickr.com/photos/{p['own']}/{p['id']}/";best=max(p['sizes'].values(),key=lambda v:v[1]*v[2]);u=best[0]
            for s in('k','h'):
                try:
                    h=g(pag+f'sizes/{s}/').decode('utf8','ignore');m=re.search(r'https://live\.staticflickr\.com/\d+/%s_[0-9a-f]+_%s\.jpg'%(p['id'],s),h)
                    if m:u=m.group(0);break
                except Exception:pass
            u='https:'+u if u.startswith('//') else u;open(D+n+'.jpg','wb').write(g(u));i=dict(fonte='Flickr',autor=p['user'],lic=p['lic'],url=pag,titulo=p['title'],id=p['id'])
        a=cv2.imread(D+n+'.jpg');i['dim']=[a.shape[1],a.shape[0]];return n,i
    except Exception as e:return n,dict(erro=repr(e))
if __name__=='__main__':
    L=[l for l in sys.stdin.read().split('\n') if l.strip()]
    J=json.load(open(D+'lista.json')) if os.path.exists(D+'lista.json') else {}
    for n,i in ThreadPoolExecutor(8).map(um,L):J[n]=i;print(n,i.get('dim'),i.get('lic'),i.get('autor'),i.get('erro',''))
    json.dump(J,open(D+'lista.json','w'),ensure_ascii=False,indent=0)
