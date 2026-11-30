"""Sorria — imagens reais do Commons (miniaturas 960 px, tamanho padrão do Commons para não levar 429):
pranchas de Duchenne (1862), Werther (1774), Ophiocordyceps (formiga-zumbi), kuru/Fore, riso sardônico.
Saída: reais/<cat>_NN.jpg (fora do git) + reais/creditos.json. Uso: python3 buscar_reais.py"""
import json, time, urllib.parse, urllib.request
from pathlib import Path
UA = {"User-Agent": "VideoResearchTool/1.0 (image search for a video project) python-urllib"}
AQUI = Path(__file__).parent; SAI = AQUI / "reais"; SAI.mkdir(exist_ok=True)
CATS = {"duchenne": "Mécanisme de la Physionomie Humaine", "werther": "Die Leiden des jungen Werthers",
        "fungo": "Ophiocordyceps unilateralis", "tetano": "Tetanus"}
import sys
if len(sys.argv) > 1: CATS = {k: v for k, v in CATS.items() if k in sys.argv[1:]}
API = "https://commons.wikimedia.org/w/api.php?"


def get(p):
    for k in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(API + urllib.parse.urlencode(p), headers=UA), timeout=40))
        except Exception: time.sleep(5 * (k + 1))
    return {}


cred = {}
for nome, cat in CATS.items():
    time.sleep(2)
    d = get({"action": "query", "generator": "categorymembers", "gcmtitle": "Category:" + cat, "gcmtype": "file", "gcmlimit": 80,
             "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": 960, "format": "json"})
    for i, p in enumerate(sorted(d.get("query", {}).get("pages", {}).values(), key=lambda x: x["title"])):
        ii = (p.get("imageinfo") or [{}])[0]; u = ii.get("thumburl")
        if not u or p["title"].lower().endswith((".pdf", ".djvu", ".svg", ".webm", ".ogv", ".tif", ".tiff")): continue
        md = ii.get("extmetadata", {}); arq = SAI / f"{nome}_{i:02d}.jpg"
        cred[arq.name] = {"titulo": p["title"], "licenca": md.get("LicenseShortName", {}).get("value"),
                          "autor": md.get("Artist", {}).get("value", "")[:200], "pagina": "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(p["title"].replace(" ", "_"))}
        if arq.exists(): continue
        for k in range(3):
            try: arq.write_bytes(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()); break
            except Exception: time.sleep(10)
        time.sleep(1.5)
    print(nome, sum(1 for k in cred if k.startswith(nome)), flush=True)
velho = json.loads((SAI / "creditos.json").read_text()) if (SAI / "creditos.json").exists() else {}
velho.update(cred); (SAI / "creditos.json").write_text(json.dumps(velho, ensure_ascii=False, indent=1))
