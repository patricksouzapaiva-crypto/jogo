"""Dos quadros com etiqueta de nome (achar_nomes.py), fica só com os que têm
UMA pessoa em destaque: aí a etiqueta diz quem está na tela.

uso: python3 filtrar_nomes.py
saída: nomes/solos.json  e  nomes/solos.jpg (folha numerada por integrante)
"""
import sys, os, glob, json
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
import recortar_pessoas as R

BASE = "/tmp/claude-0/outros/videos-da-lala/nomes"

if __name__ == "__main__":
    feitos = {}
    if os.path.exists(f"{BASE}/solos_cache.json"):
        feitos = json.load(open(f"{BASE}/solos_cache.json"))
    for arq in sorted(glob.glob(f"{BASE}/*/*.jpg")):
        if arq in feitos:
            continue
        im = Image.open(arq).convert("RGB")
        ps = R.pessoas(im, min_area=0.02, limiar=0.6)
        areas = [float(p[0].mean()) for p in ps]
        feitos[arq] = areas
        json.dump(feitos, open(f"{BASE}/solos_cache.json", "w"))
        print(os.path.basename(arq), [round(a, 3) for a in areas], flush=True)
    solos = []
    for arq, areas in feitos.items():
        if areas and areas[0] >= 0.08 and (len(areas) == 1 or areas[1] < 0.35 * areas[0]):
            ep = os.path.basename(os.path.dirname(arq))
            t, nome = os.path.basename(arq)[:-4].split("_")
            solos.append({"arq": arq, "ep": ep, "t": float(t), "nome": nome, "area": areas[0]})
    solos.sort(key=lambda s: (s["nome"], -s["area"]))
    json.dump(solos, open(f"{BASE}/solos.json", "w"), indent=1)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
    g = Image.new("RGB", (480 * 5, 270 * ((len(solos) + 4) // 5)))
    for i, s in enumerate(solos):
        im = Image.open(s["arq"]).resize((480, 270)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 479, 32), fill="black")
        d.text((5, 3), f'{i} {s["nome"]} {s["ep"][:10]} {s["t"]:.0f}', font=f, fill="yellow")
        g.paste(im, ((i % 5) * 480, (i // 5) * 270))
    g.save(f"{BASE}/solos.jpg", quality=85)
    for i, s in enumerate(solos):
        print(i, s["nome"], s["ep"], s["t"], round(s["area"], 3))
