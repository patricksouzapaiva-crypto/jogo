#!/usr/bin/env python3
"""Busca imagens LIVRES (domínio público / CC0 / CC BY / CC BY-SA) para um roteiro.

Fontes sem chave: Met Museum (Open Access), Openverse (agrega Wikimedia, Flickr CC, museus)
e Library of Congress. Cada imagem baixada vai com o registro de licença e autor em
<pasta>/<slug>/creditos.json — esses créditos vão na descrição do vídeo.

Uso: buscar_imagens.py lista.json pasta_saida [max_por_fonte]
lista.json = {"slug": ["termo 1", "termo 2"], ...}
"""
import json, os, re, sys, time, urllib.parse, urllib.request

UA = "curiosidades-pilot/0.1 (educational video research)"
LIC_OK = {"cc0", "pdm", "by", "by-sa", "public domain"}


def get(url, binary=False, tries=3):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=40) as r:
                data = r.read()
            return data if binary else json.loads(data)
        except Exception as e:  # noqa
            if k == tries - 1:
                print("  falhou", url[:90], e)
                return None
            time.sleep(2 * (k + 1))


def met(q, n):
    s = get("https://collectionapi.metmuseum.org/public/collection/v1.1/search?hasImages=true&q="
            + urllib.parse.quote(q))
    out = []
    for oid in (s or {}).get("objectIDs") or []:
        if len(out) >= n:
            break
        o = get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{oid}")
        if o and o.get("isPublicDomain") and o.get("primaryImage"):
            out.append({"url": o["primaryImage"], "titulo": o.get("title"), "autor": o.get("artistDisplayName") or "",
                        "licenca": "CC0 (Met Open Access)", "pagina": o.get("objectURL")})
    return out


def openverse(q, n):
    s = get("https://api.openverse.org/v1/images/?license=cc0,pdm,by,by-sa&page_size=%d&q=%s"
            % (min(20, n * 2), urllib.parse.quote(q)))
    out = []
    for r in (s or {}).get("results", []):
        if len(out) >= n:
            break
        if (r.get("width") or 0) < 500:
            continue
        out.append({"url": r["url"], "titulo": r.get("title"), "autor": r.get("creator") or "",
                    "licenca": f"CC {r['license'].upper()} {r.get('license_version') or ''}".strip(),
                    "pagina": r.get("foreign_landing_url"), "fonte": r.get("source")})
    return out


def commons(q, n):
    """Wikimedia Commons: só arquivos com licença livre declarada nos metadados."""
    s = get("https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search"
            "&gsrnamespace=6&gsrlimit=%d&gsrsearch=%s&prop=imageinfo&iiprop=url|extmetadata|size"
            "&iiurlwidth=2000" % (n * 3, urllib.parse.quote(q)))
    time.sleep(1)
    out = []
    pags = sorted(((s or {}).get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    for p in pags:
        if len(out) >= n:
            break
        ii = (p.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata") or {}
        lic = (meta.get("LicenseShortName") or {}).get("value", "")
        lic_l = lic.lower()
        livre = ("public domain" in lic_l or lic_l.startswith("pd") or "cc0" in lic_l
                 or lic_l.startswith("cc by"))
        if not livre or "nc" in lic_l.split("-") or ii.get("width", 0) < 500:
            continue
        if not p["title"].lower().endswith((".jpg", ".jpeg", ".png", ".tif", ".tiff")):
            continue
        autor = re.sub("<[^>]+>", "", (meta.get("Artist") or {}).get("value", ""))[:120]
        out.append({"url": ii.get("thumburl") or ii["url"], "titulo": p["title"], "autor": autor,
                    "licenca": lic, "pagina": ii.get("descriptionurl")})
    return out


def loc(q, n):
    s = get("https://www.loc.gov/photos/?fo=json&c=%d&q=%s" % (n * 3, urllib.parse.quote(q)))
    out = []
    for r in (s or {}).get("results", []):
        if len(out) >= n:
            break
        imgs = r.get("image_url") or []
        rights = " ".join(r.get("rights") or []) if isinstance(r.get("rights"), list) else str(r.get("rights") or "")
        if not imgs or "no known restrictions" not in (rights + str(r.get("rights_advisory", ""))).lower():
            continue
        out.append({"url": imgs[-1].split("#")[0], "titulo": r.get("title"), "autor": "",
                    "licenca": "Sem restrições conhecidas (Library of Congress)", "pagina": r.get("url")})
    return out


FONTES = [commons, met, openverse, loc]


def main():
    global FONTES
    if len(sys.argv) > 4:
        FONTES = [globals()[f] for f in sys.argv[4].split(",")]
    lista = json.load(open(sys.argv[1]))
    raiz = sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    for slug, termos in lista.items():
        pasta = os.path.join(raiz, slug)
        os.makedirs(pasta, exist_ok=True)
        cred_f = os.path.join(pasta, "creditos.json")
        creditos = json.load(open(cred_f)) if os.path.exists(cred_f) else {}
        vistos = {c["url"] for c in creditos.values()}
        print(slug)
        for termo in termos:
            for fonte in FONTES:
                for c in fonte(termo, n):
                    if c["url"] in vistos:
                        continue
                    ext = os.path.splitext(urllib.parse.urlparse(c["url"]).path)[1].lower()
                    ext = ext if ext in (".jpg", ".jpeg", ".png", ".tif", ".gif") else ".jpg"
                    nome = f"{fonte.__name__}_{len(creditos):02d}{ext}"
                    dados = get(c["url"], binary=True)
                    if not dados or len(dados) < 20000:
                        continue
                    open(os.path.join(pasta, nome), "wb").write(dados)
                    c["termo"] = termo
                    creditos[nome] = c
                    vistos.add(c["url"])
                    print("  +", nome, (c["titulo"] or "")[:50], "|", c["licenca"])
        json.dump(creditos, open(cred_f, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
