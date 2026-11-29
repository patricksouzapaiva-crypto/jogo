"""Ep. 14 (Krampus): lista os arquivos do Wikimedia Commons nas categorias do Krampus (cartões antigos, máscaras,
corridas) com licença e autor, e baixa miniaturas (800 px) pra escolher. Saída: reais/cand/ (fora do git) + cand.json.
Uso: python3 buscar_reais.py"""
import json, time, urllib.parse, urllib.request
from pathlib import Path
UA = {"User-Agent": "VideoResearchTool/1.0 (image search for a video project) python-urllib"}
AQUI = Path(__file__).parent; SAI = AQUI / "reais" / "cand"; SAI.mkdir(parents=True, exist_ok=True)
CATS = ["Krampuskarten", "Krampus masks of Austria", "Krampus", "Krampuslauf", "Krampuslauf Salzburg - 2008 12 05",
        "Krampus in Salzburg (state)", "Krampus in Styria", "Krampus in Carinthia", "Krampus in Trentino-South Tyrol",
        "Krampus in Toblach", "Krampuslauf Pörtschach - 2012 11 30", "Krampuslauf Pörtschach - 2013 11 29"]
API = "https://commons.wikimedia.org/w/api.php?"


def get(params):
    for k in range(5):
        try:
            r = urllib.request.urlopen(urllib.request.Request(API + urllib.parse.urlencode(params), headers=UA), timeout=40)
            return json.load(r)
        except Exception as e:
            time.sleep(3 * (k + 1))
    return {}


def subcats(cat):
    d = get({"action": "query", "list": "categorymembers", "cmtitle": "Category:" + cat, "cmtype": "subcat",
             "cmlimit": 100, "format": "json"})
    return [m["title"][9:] for m in d.get("query", {}).get("categorymembers", [])]


def main():
    cats = list(CATS)
    for c in ["Krampuskarten", "Krampus masks of Austria"]:
        time.sleep(1); cats += [s for s in subcats(c) if s not in cats]
    res = {}
    for c in cats:
        cont = {}
        while True:
            time.sleep(1)
            d = get({"action": "query", "generator": "categorymembers", "gcmtitle": "Category:" + c, "gcmtype": "file",
                     "gcmlimit": 50, "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 800,
                     "format": "json", **cont})
            for p in d.get("query", {}).get("pages", {}).values():
                ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {})
                res[p["title"]] = {"cat": c, "thumb": ii.get("thumburl"), "url": ii.get("url"), "w": ii.get("width"),
                                   "h": ii.get("height"), "licenca": md.get("LicenseShortName", {}).get("value"),
                                   "autor": md.get("Artist", {}).get("value", "")[:200],
                                   "data": md.get("DateTimeOriginal", {}).get("value", "")[:60],
                                   "pagina": "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(p["title"].replace(" ", "_"))}
            if "continue" not in d: break
            cont = d["continue"]
        print(c, len(res))
    (AQUI / "reais" / "cand.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    for i, (t, r) in enumerate(sorted(res.items())):
        arq = SAI / f"{i:03d}.jpg"
        if arq.exists() or not r["thumb"] or r["thumb"].lower().endswith((".svg", ".pdf", ".tif", ".webm", ".ogv")): continue
        try:
            arq.write_bytes(urllib.request.urlopen(urllib.request.Request(r["thumb"], headers=UA), timeout=60).read())
        except Exception as e:
            print("falhou", t, e)
        time.sleep(0.4)
    (AQUI / "reais" / "indice.json").write_text(json.dumps({f"{i:03d}": t for i, t in enumerate(sorted(res))}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
