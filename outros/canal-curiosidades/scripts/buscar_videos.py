#!/usr/bin/env python3
"""Busca VÍDEOS livres (domínio público / CC0 / CC BY) para o canal.

Fontes sem chave:
  - Internet Archive, só coleções de domínio público: Prelinger (filmes antigos), FedFlix (governo EUA), ephemera
  - NASA Image and Video Library (domínio público)
Só baixa itens cuja licença está declarada como livre e sem NC/ND. Guarda os créditos em
<pasta>/<slug>/creditos.json.

Uso: buscar_videos.py lista.json pasta_saida [max_por_termo] [max_mb]
lista.json = {"slug": ["termo 1", ...], ...}
"""
import json, os, sys, time, urllib.parse, urllib.request

UA = "curiosidades-pilot/0.1 (educational video research)"


def get(url, tries=3):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read())
        except Exception as e:  # noqa
            if k == tries - 1:
                print("  falhou", url[:90], e)
                return None
            time.sleep(3 * (k + 1))


def baixar(url, destino):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as r, open(destino, "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)


def licenca_livre(url):
    u = (url or "").lower()
    if "publicdomain" in u:
        return "Domínio público / CC0"
    if "creativecommons.org/licenses/by/" in u or "creativecommons.org/licenses/by-sa/" in u:
        return "CC " + u.split("/licenses/")[1].strip("/").upper()
    return None


def archive(q, n, max_mb):
    busca = ("(title:(%s) OR subject:(%s) OR description:(%s)) AND mediatype:movies AND collection:(prelinger OR fedflix OR ephemera)" % (q, q, q))
    s = get("https://archive.org/advancedsearch.php?rows=40&output=json&fl[]=identifier&fl[]=title"
            "&fl[]=licenseurl&fl[]=collection&sort[]=downloads+desc&q=" + urllib.parse.quote(busca))
    out = []
    for d in ((s or {}).get("response") or {}).get("docs", []):
        if len(out) >= n:
            break
        lic = licenca_livre(d.get("licenseurl"))
        if not lic and "prelinger" in (d.get("collection") or []):
            lic = "Domínio público (Prelinger Archives)"
        if not lic and "fedflix" in (d.get("collection") or []):
            lic = "Domínio público (governo dos EUA, FedFlix)"
        if not lic:
            continue
        m = get("https://archive.org/metadata/" + d["identifier"])
        if not m:
            continue
        mp4s = [f for f in m.get("files", []) if f["name"].lower().endswith(".mp4")
                and int(f.get("size") or 0) < max_mb * 1e6]
        if not mp4s:
            continue
        f = max(mp4s, key=lambda f: int(f.get("size") or 0))  # melhor qualidade dentro do limite
        out.append({"url": "https://archive.org/download/%s/%s" % (d["identifier"], urllib.parse.quote(f["name"])),
                    "titulo": d.get("title"), "licenca": lic, "autor": (m.get("metadata") or {}).get("creator", ""),
                    "pagina": "https://archive.org/details/" + d["identifier"],
                    "mb": round(int(f.get("size") or 0) / 1e6, 1)})
    return out


def nasa(q, n, max_mb):
    s = get("https://images-api.nasa.gov/search?media_type=video&q=" + urllib.parse.quote(q))
    out = []
    for it in ((s or {}).get("collection") or {}).get("items", [])[: n * 2]:
        if len(out) >= n:
            break
        dados = it["data"][0]
        arqs = get(it["href"]) or []
        mp4 = [u for u in arqs if u.endswith("~orig.mp4")] or [u for u in arqs if u.endswith(".mp4")]
        if not mp4:
            continue
        out.append({"url": mp4[0].replace("http://", "https://"), "titulo": dados.get("title"),
                    "licenca": "Domínio público (NASA)", "autor": "NASA",
                    "pagina": "https://images.nasa.gov/details/" + dados["nasa_id"]})
    return out


FONTES = {"archive": archive, "nasa": nasa}


def main():
    lista = json.load(open(sys.argv[1]))
    raiz = sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    max_mb = float(sys.argv[4]) if len(sys.argv) > 4 else 300
    for slug, cfg in lista.items():
        termos, fontes = (cfg["termos"], cfg.get("fontes", ["archive"])) if isinstance(cfg, dict) else (cfg, ["archive"])
        pasta = os.path.join(raiz, slug)
        os.makedirs(pasta, exist_ok=True)
        cred_f = os.path.join(pasta, "creditos.json")
        creditos = json.load(open(cred_f)) if os.path.exists(cred_f) else {}
        vistos = {c["url"] for c in creditos.values()}
        print(slug, flush=True)
        for termo in termos:
            for fn in fontes:
                for c in FONTES[fn](termo, n, max_mb):
                    if c["url"] in vistos:
                        continue
                    nome = "%s_%02d.mp4" % (fn, len(creditos))
                    try:
                        baixar(c["url"], os.path.join(pasta, nome))
                    except Exception as e:  # noqa
                        print("  falhou download", e)
                        continue
                    c["termo"] = termo
                    creditos[nome] = c
                    vistos.add(c["url"])
                    json.dump(creditos, open(cred_f, "w"), ensure_ascii=False, indent=1)
                    print("  +", nome, (c["titulo"] or "")[:60], "|", c["licenca"], flush=True)


if __name__ == "__main__":
    main()
