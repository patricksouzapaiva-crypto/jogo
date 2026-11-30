"""Ep. 14 Krampus — capas 1280×720 (30/11). Imagens do usuário (drive/) + gancho em Anton (branco + vermelho).
A: o postal real "Gruss vom Krampus" com o menino no cesto, na mesa sob o abajur — "ELE VEM NO NATAL."
B: a figura parada no portão, vista pela janela — "NÃO ABRA A PORTA."
C: a sombra dos chifres por baixo da porta — "BATERAM 3 VEZES."
Uso: python3 gerar_capas.py → /tmp/claude-0/kr/capas/"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
AQUI = Path(__file__).parent; DRV = AQUI.parent / "drive"; SAI = Path("/tmp/claude-0/kr/capas"); SAI.mkdir(parents=True, exist_ok=True)
ANTON = str(AQUI.parents[2] / "painel" / "fontes" / "Anton-400-latin.ttf")
W, H = 1280, 720; VERM, BR = (225, 20, 24), (250, 246, 238)


def base(arq, cx=0.5, cy=0.5, zoom=1.0, lado="esq", contraste=1.2, brilho=1.0):
    im = Image.open(DRV / arq).convert("RGB"); e = max(W / im.width, H / im.height) * zoom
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


for nome, arq, kw, linhas, lado in (("A_vem_no_natal", "d45.png", dict(cx=0.36, zoom=1.6, cy=0.5, brilho=1.15), ["ELE VEM", "NO NATAL."], "esq"),
                                     ("B_nao_abra", "d08.png", dict(cx=0.62, zoom=1.25, cy=0.45), ["NÃO ABRA", "A PORTA."], "esq"),
                                     ("C_tres_vezes", "d03.png", dict(cx=0.5, zoom=1.15, cy=0.6, brilho=1.25), ["BATERAM", "3 VEZES."], "dir")):
    im = texto(base(arq, lado=lado, **kw), linhas, 60, 170, 190, lado)
    im.convert("RGB").save(SAI / f"capa_{nome}.jpg", quality=93); print("ok", nome)
