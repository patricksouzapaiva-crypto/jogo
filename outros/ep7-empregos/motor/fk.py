"""fk.py TAG "busca" [n] [paisagem] : folha de contato de fotos livres do Flickr (CC BY, BY-SA, CC0, dominio publico, governo dos EUA)"""
import sys,re,json,urllib.request,urllib.parse,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) media-research/1.0'}
def g(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25).read()
def run(tag,q,n=24,extra=''):
    h=g('https://www.flickr.com/search/?'+urllib.parse.urlencode(dict(text=q,license='4,5,7,8,9,10',sort='relevance'))+extra).decode('utf8','ignore')
    out=[];seen=set()
    for m in re.finditer(r'"_flickrModelRegistry":"photo-lite-models"',h):
        s=h[max(0,m.start()-6000):m.start()+6000]
    # cada foto: procura o objeto pelo id
    dec=json.JSONDecoder();i=h.find('modelExport:');
    j=h.find('{',i);d,_=dec.raw_decode(h[j:])
    def walk(o):
        if isinstance(o,dict):
            if 'sizes' in o and 'ownerNsid' in o or ('sizes' in o and 'license' in o):out.append(o)
            for v in o.values():walk(v)
        elif isinstance(o,list):[walk(v) for v in o]
    walk(d);R=[]
    for o in out:
        o=o.get('data',o);sz=o.get('sizes',{});sz=sz.get('data',sz);S={}
        for k,v in sz.items():
            v=v.get('data',v) if isinstance(v,dict) else {}
            if 'url' in v:S[k]=(v['url'],v.get('width',0),v.get('height',0))
        if not S or o.get('id') in seen:continue
        seen.add(o.get('id'));R.append(dict(id=o.get('id'),lic=o.get('license'),user=o.get('realname') or o.get('username') or o.get('pathAlias'),own=o.get('ownerNsid'),title=(o.get('title') or '')[:60],sizes=S))
    R=R[:n];json.dump(R,open(f'/dev/shm/ep7/fk/{tag}.json','w'))
    def th(r):
        k=min(r['sizes'].values(),key=lambda v:abs(v[1]-320));u=k[0];u='https:'+u if u.startswith('//') else u
        try:return cv2.imdecode(np.frombuffer(g(u),np.uint8),1)
        except Exception:return None
    with ThreadPoolExecutor(8) as ex:I=list(ex.map(th,R))
    W,H,C=230,172,8;L=-(-max(1,len(R))//C);F=np.zeros((L*(H+16),C*W,3),np.uint8)
    for i,(r,a) in enumerate(zip(R,I)):
        x,y=(i%C)*W,(i//C)*(H+16)
        if a is not None:
            e=min((W-4)/a.shape[1],H/a.shape[0]);a=cv2.resize(a,None,fx=e,fy=e,interpolation=3);F[y:y+a.shape[0],x:x+a.shape[1]]=a
        b=max(r['sizes'].values(),key=lambda v:v[1]);cv2.putText(F,f"{i} L{r['lic']} {b[1]}x{b[2]}",(x+2,y+H+12),0,.42,(0,255,255),1,cv2.LINE_AA)
    cv2.imwrite(f'/dev/shm/ep7/fk/{tag}.jpg',F,[1,80]);print(tag,len(R),len(h))
if __name__=='__main__':run(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 24)
