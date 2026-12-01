"""O QUE É A CRIATURA? #3 — Sorria: capas 1280×720 (01/12). Regra do usuário (29/11): em vídeo de filme, a capa é um
QUADRO DO PRÓPRIO FILME, com gancho (não resumo). Anton, branco + vermelho. Os filmes estão fora do git.
A: o sorriso da Laura (sem o caco) — "NÃO SORRIA / DE VOLTA."
B: a Skye sorrindo na arena — "ELA PEGA / PELO OLHAR."
C: o Carl sorrindo no quarto — "ELE ESTAVA / DORMINDO."
Uso: python3 gerar_capas.py → /tmp/claude-0/sorria/capas/"""
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
AQUI = Path(__file__).parent; SAI = Path("/tmp/claude-0/sorria/capas"); SAI.mkdir(parents=True, exist_ok=True)
ANTON = str(AQUI.parents[2] / "painel" / "fontes" / "Anton-400-latin.ttf")
F = {1: "/tmp/claude-0/sorria/filme/sorria1.mkv", 2: "/tmp/claude-0/sorria/filme/sorria2.mkv"}
W, H = 1280, 720; VERM, BR = (225, 20, 24), (250, 246, 238)


def quadro(fl, t, rec=None):
    arq = SAI / f"_q_{fl}_{t}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", F[fl], "-frames:v", "1", str(arq)], check=True)
    im = Image.open(arq).convert("RGB")
    return im.crop(rec) if rec else im


def base(im, cx=0.5, cy=0.5, zoom=1.0, lado="esq", contraste=1.15, brilho=1.1):
    e = max(W / im.width, H / im.height) * zoom
    im = im.resize((int(im.width * e), int(im.height * e)), Image.LANCZOS)
    x0 = int(min(max(0, cx * im.width - W / 2), im.width - W)); y0 = int(min(max(0, cy * im.height - H / 2), im.height - H))
    im = ImageEnhance.Brightness(ImageEnhance.Contrast(im.crop((x0, y0, x0 + W, y0 + H))).enhance(contraste)).enhance(brilho)
    a = np.asarray(im).astype(np.float32); x = np.linspace(0, 1, W)[None, :, None]
    g = np.clip((0.55 - x) / 0.35, 0, 1) if lado == "esq" else np.clip((x - 0.45) / 0.35, 0, 1)
    a *= 1 - 0.85 * g ** 1.2
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.4 * np.clip(((xx - W / 2) / W) ** 2 * 2 + ((yy - H / 2) / H) ** 2 * 2 - 0.2, 0, 1)
    return Image.fromarray(np.clip(a * v[..., None], 0, 255).astype(np.uint8)).convert("RGBA")


def texto(im, linhas, x, y, tam, lado="esq"):
    cam = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(cam)
    for l, c in zip(linhas, [BR, VERM]):
        t = tam
        while d.textlength(l, font=ImageFont.truetype(ANTON, t)) > W * 0.5: t -= 4
        f = ImageFont.truetype(ANTON, t); xx = x if lado == "esq" else W - x - d.textlength(l, font=f)
        d.text((xx, y), l, font=f, fill=c + (255,), stroke_width=7, stroke_fill=(5, 2, 2, 255)); y += int(t * 1.05)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 220), mask=cam.split()[3])
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); im.alpha_composite(cam); return im


CAPAS = [("A_nao_sorria", quadro(1, 724.0, (0, 0, 1230, 960)), dict(cx=0.66, cy=0.55, zoom=1.3), ["NÃO SORRIA", "DE VOLTA."], "dir"),
         ("B_pelo_olhar", quadro(2, 7093.6), dict(cx=0.40, cy=0.40, zoom=1.7), ["ELA PEGA", "PELO OLHAR."], "esq"),
         ("C_dormindo", quadro(1, 1570.0), dict(cx=0.64, cy=0.42, zoom=1.6), ["ELE ESTAVA", "DORMINDO."], "dir")]
for nome, im, kw, linhas, lado in CAPAS:
    lado_img = "dir" if lado == "dir" else "esq"
    c = texto(base(im, lado=lado_img, **kw), linhas, 50, 200, 160, lado)
    c.convert("RGB").save(SAI / f"capa_{nome}.jpg", quality=93); print("ok", nome)
