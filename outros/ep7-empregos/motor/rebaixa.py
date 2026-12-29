"""rebaixa.py : baixa de novo as fotos livres de real/fotos.json para /dev/shm/ep7/livre (Flickr e iNaturalist)"""
import json,re,os,urllib.request
from concurrent.futures import ThreadPoolExecutor
A=os.path.dirname(os.path.abspath(__file__));D='/dev/shm/ep7/livre/';os.makedirs(D,exist_ok=True)
g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) media-research/1.0'}),timeout=30).read()
def um(x):
    n,j=x
    if os.path.exists(D+n+'.jpg'):return
    try:
        if j['fonte']=='Flickr':
            h=g(j['url']).decode('utf8','ignore').replace('\\/','/');u='https:'+max(re.findall(r'(//live\.staticflickr\.com/[\w/]*?%s_[0-9a-f]+_[bhkc]\.jpg)'%j['id'],h),key=lambda z:'_b.' in z)
        else:
            u=json.loads(g('https://api.inaturalist.org/v1/observations/'+re.search(r'(\d+)/?$',j['url']).group(1)))['results'][0]['photos'];u=next((p for p in u if str(p['id'])==str(j['id'])),u[0])['url'].replace('square','original')
        open(D+n+'.jpg','wb').write(g(u))
    except Exception as e:print(n,repr(e))
if __name__=='__main__':list(ThreadPoolExecutor(8).map(um,json.load(open(A+'/../real/fotos.json')).items()))
