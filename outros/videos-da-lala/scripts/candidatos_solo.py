"""Procura close-ups de UMA pessoa nos episódios (para os cartões de integrante).

Amostra um quadro a cada PASSO segundos, roda o recorte de pessoas em resolução
baixa e guarda os quadros em que há exatamente uma pessoa grande (>= AREA da tela).
Saída: <pasta>/solo/<ep>_<t>.jpg  e  <pasta>/solo.json

uso: python3 candidatos_solo.py [passo=12] [ep1 ep2 ...]
"""
import sys, os, json, subprocess
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import recortar_pessoas as R

BASE = "/tmp/claude-0/outros/videos-da-lala"
PASSO = float(sys.argv[1]) if len(sys.argv) > 1 else 12.0
EPS = sys.argv[2:] or sorted(f[:-4] for f in os.listdir(f"{BASE}/originais") if f.endswith(".mp4"))
AREA = 0.12
SAIDA = f"{BASE}/solo"
os.makedirs(SAIDA, exist_ok=True)

proc, _ = R.carregar()
proc.size = {"shortest_edge": 384, "longest_edge": 683}

arq_json = f"{BASE}/solo.json"
res = json.load(open(arq_json)) if os.path.exists(arq_json) else {}

for ep in EPS:
    if ep in res:
        continue
    src = f"{BASE}/originais/{ep}.mp4"
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
    # todos os quadros amostrados de uma vez, em 640x360
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-vf",
                          f"fps=1/{PASSO},scale=640:360", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    quadros = np.frombuffer(raw, np.uint8).reshape(-1, 360, 640, 3)
    achados = []
    for i, q in enumerate(quadros):
        t = round(i * PASSO + PASSO / 2, 1)
        im = Image.fromarray(q)
        ps = R.pessoas(im, min_area=0.02, limiar=0.7)
        if len(ps) == 1 and ps[0][0].mean() >= AREA:
            x0, y0, x1, y1 = ps[0][1]
            achados.append({"t": t, "area": round(float(ps[0][0].mean()), 3),
                            "caixa": [int(x0), int(y0), int(x1), int(y1)]})
            im.save(f"{SAIDA}/{ep}_{t:07.1f}.jpg", quality=85)
        if i % 20 == 0:
            print(f"{ep} {i}/{len(quadros)} achados={len(achados)}", flush=True)
    res[ep] = achados
    json.dump(res, open(arq_json, "w"), indent=1)
    print(f"{ep} pronto: {len(achados)}", flush=True)
