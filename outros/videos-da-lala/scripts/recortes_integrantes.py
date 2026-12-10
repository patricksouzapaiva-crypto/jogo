"""Recortes animados das integrantes para os cartões da abertura do grupo.

1) recortar:  python3 recortes_integrantes.py recortar ep@t[@x] [...]   (x 0..1 escolhe a pessoa pela posição)
   Tira 0,66 s do episódio a partir de t, a 12 quadros/s (cara de stop-motion, como
   adesivo animado), recorta a pessoa principal de cada quadro (segue a mesma pessoa
   pela caixa) e salva em grupo/candidatos/<ep>@<t>/NN.png. Gera grupo/candidatos.jpg numerado.

2) nomear:    python3 recortes_integrantes.py nomear 3=MOKA 5=IROHA ...
   Copia o candidato número N (da folha) para grupo/<NOME>/ (usado por abertura_grupo.py).
   Para a foto do grupo: G=ep@t (recorta todas as pessoas juntas).
"""
import sys, os, glob, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import recortar_pessoas as R

BASE = "/tmp/claude-0/outros/videos-da-lala"
GRUPO = f"{BASE}/grupo"
CAND = f"{GRUPO}/candidatos"
FPS_REC, DUR = 12, 0.66
CORTE_LEGENDA = 0.79   # abaixo disso ficam as legendas do programa: o recorte para ali


def quadros(ep, t, n, fps):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", f"{BASE}/originais/{ep}.mp4",
                          "-vf", f"fps={fps}", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    return [Image.fromarray(q) for q in np.frombuffer(raw, np.uint8).reshape(-1, 1080, 1920, 3)]


def sobrepoe(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x1 - x0) * max(0, y1 - y0)
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter + 1e-9)


def recortar(ep, t, todos=False, x=None):
    """x (0..1): no 1º quadro, pega a pessoa cujo centro está mais perto dessa posição."""
    pasta = f"{CAND}/{ep}@{t}"
    os.makedirs(pasta, exist_ok=True)
    caixa = None
    for i, im in enumerate(quadros(ep, t, int(DUR * FPS_REC) + 1, FPS_REC)):
        ps = R.pessoas(im, min_area=0.02, limiar=0.6)
        if not ps:
            continue
        if todos:   # foto do grupo: junta todas as pessoas
            m = np.clip(sum(p[0] for p in ps), 0, 1)
        else:
            if caixa is not None:
                ps.sort(key=lambda p: -sobrepoe(p[1], caixa))
            elif x is not None:
                ps = [p for p in ps if p[0].mean() > 0.03] or ps
                ps.sort(key=lambda p: abs((p[1][0] + p[1][2]) / 2 / im.width - x))
            m, caixa = ps[0][0], ps[0][1]
        m = m.copy(); m[int(im.height * CORTE_LEGENDA):] = 0   # some com a legenda queimada
        if m.sum() < 500:
            continue
        R.recorte(im, m).save(f"{pasta}/{i:02d}.png")
    print("ok", pasta, len(glob.glob(f"{pasta}/*.png")), flush=True)


def folha():
    ps = sorted(glob.glob(f"{CAND}/*@*"))
    f = ImageFont.truetype(f"{BASE}/abertura/fontes/Fredoka-700.ttf", 46)
    cel = 360
    g = Image.new("RGB", (cel * min(6, len(ps)), cel * ((len(ps) + 5) // 6)), (60, 50, 70))
    for k, p in enumerate(ps):
        arqs = sorted(glob.glob(f"{p}/*.png"))
        if not arqs:
            continue
        im = Image.open(arqs[len(arqs) // 2])
        im.thumbnail((cel - 20, cel - 20))
        c = Image.new("RGBA", (cel, cel), (255, 240, 248, 255))
        c.alpha_composite(im, ((cel - im.width) // 2, cel - im.height))
        d = ImageDraw.Draw(c)
        d.rounded_rectangle((8, 8, 90, 66), 14, fill=(40, 20, 40))
        d.text((49, 37), str(k + 1), font=f, fill=(255, 230, 90), anchor="mm")
        g.paste(c.convert("RGB"), ((k % 6) * cel, (k // 6) * cel))
    g.save(f"{GRUPO}/candidatos.jpg", quality=88)
    for k, p in enumerate(ps):
        print(k + 1, os.path.basename(p))


if __name__ == "__main__":
    modo = sys.argv[1]
    if modo == "recortar":
        for a in sys.argv[2:]:
            partes = a.split("@")   # ep@t  ou  ep@t@x
            recortar(partes[0], float(partes[1]), x=float(partes[2]) if len(partes) > 2 else None)
        folha()
    elif modo == "folha":
        folha()
    elif modo == "nomear":
        ps = sorted(glob.glob(f"{CAND}/*@*"))
        for a in sys.argv[2:]:
            num, nome = a.split("=")
            if num == "G":
                ep, t = nome.split("@")
                recortar(ep, float(t), todos=True)
                origem, nome = f"{CAND}/{ep}@{float(t)}", "GRUPO"
            else:
                origem = ps[int(num) - 1]
            destino = f"{GRUPO}/{nome.upper()}"
            shutil.rmtree(destino, ignore_errors=True)
            shutil.copytree(origem, destino)
            print(nome.upper(), "<-", os.path.basename(origem))
