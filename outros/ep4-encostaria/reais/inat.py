"""Fotos reais do iNaturalist com licença que permite uso comercial (CC0, CC BY, CC BY-SA). inat.py APELIDO "Nome científico" [quantas] [lugar_id]"""
import sys,json,os,time,urllib.request as U,urllib.parse as P
B='/tmp/claude-0/outros/ep4-encostaria/fotos/'
def j(u):
    for k in range(4):
        try:return json.load(U.urlopen(U.Request(u,headers={'User-Agent':'media-research/1.0'}),timeout=40))
        except Exception as e:time.sleep(3+3*k)
    return {}
ap,nome=sys.argv[1:3];n=int(sys.argv[3]) if len(sys.argv)>3 else 24;D=B+ap+'/';os.makedirs(D,exist_ok=True)
q=dict(taxon_name=nome,photo_license='cc0,cc-by,cc-by-sa',quality_grade='research',order_by='votes',per_page=60)
if len(sys.argv)>4:q['place_id']=sys.argv[4]
R=j('https://api.inaturalist.org/v1/observations?'+P.urlencode(q));print(ap,'total',R.get('total_results'));i=0;L=[]
for o in R.get('results',[]):
    for f in o['photos'][:3]:
        if i>=n or f.get('license_code') not in('cc0','cc-by','cc-by-sa'):continue
        d=f.get('original_dimensions') or {}
        if d.get('width',0)<1200:continue
        u=f['url'].replace('square','large');a=f'{ap}{i:02d}'
        try:open(D+a+'.jpg','wb').write(U.urlopen(U.Request(u,headers={'User-Agent':'media-research/1.0'}),timeout=40).read())
        except Exception:continue
        L.append(dict(nome=a,taxon=o['taxon']['name'],lic=f['license_code'],atrib=f['attribution'],obs=o['uri'],orig=f['url'].replace('square','original'),w=d.get('width'),h=d.get('height'),lugar=o.get('place_guess')));i+=1
json.dump(L,open(D+'lista.json','w'),ensure_ascii=False,indent=0);print(ap,i,'fotos')
