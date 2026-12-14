"""Capa da história "A Raposa e a Lanterna" (Ame no Daidokoro): a kitsune surgindo na neve + título.

Uso: python3 capa.py QUADRO.png SAIDA.png [instagram]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parents[2]
F_TITULO = Path("/tmp/claude-0/outros/anime-lamen/fontes/Baloo2-800.ttf")
if not F_TITULO.exists():
    F_TITULO = RAIZ / "video/painel/fontes/Montserrat-900-latin.ttf"
F_PINCEL = RAIZ / "video/painel/fontes/YujiSyuku-400.ttf"

W, H = 1080, 1920
CREME = (255, 246, 228)
ESCURO = (22, 26, 48)
VERMELHO = (190, 46, 36)


def texto(base, xy, s, fonte, cor, contorno=0, cor_contorno=ESCURO, sombra=18):
    camada = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    d.text((xy[0] + 5, xy[1] + 10), s, font=fonte, fill=(8, 10, 24, 190), anchor="mm",
           stroke_width=contorno, stroke_fill=(8, 10, 24, 190))
    base.alpha_composite(camada.filter(ImageFilter.GaussianBlur(sombra)))
    ImageDraw.Draw(base).text(xy, s, font=fonte, fill=cor, anchor="mm", stroke_width=contorno, stroke_fill=cor_contorno)


def main(img, saida, modo="youtube"):
    ig = modo == "instagram"          # o feed corta em 3:4 (~240 px somem em cima e embaixo): sobe o bloco do título
    dy = -170 if ig else 0
    im = Image.open(img).convert("RGBA").resize((W, H), Image.LANCZOS)
    grad = Image.new("L", (1, H))
    for y in range(H):
        a = int(90 * (1 - y / 400) ** 1.3) if y < 400 else (int(190 * min(1, (y - 1020) / 500) ** 1.2) if y > 1020 else 0)
        grad.putpixel((0, y), a)
    veu = Image.new("RGBA", (W, H), (14, 16, 34, 255)); veu.putalpha(grad.resize((W, H)))
    im.alpha_composite(veu)
    f_peq = ImageFont.truetype(str(F_TITULO), 60)
    f_grande = ImageFont.truetype(str(F_TITULO), 150)
    f_pincel = ImageFont.truetype(str(F_PINCEL), 92)
    texto(im, (W // 2, 1220 + dy), "UMA HISTÓRIA SEM PALAVRAS", f_peq, CREME, contorno=7, sombra=10)
    texto(im, (W // 2, 1360 + dy), "A RAPOSA", f_grande, CREME, contorno=14)
    texto(im, (W // 2, 1495 + dy), "E A LANTERNA", ImageFont.truetype(str(F_TITULO), 110), CREME, contorno=12)
    selo = Image.new("RGBA", (420, 140), (0, 0, 0, 0))
    ds = ImageDraw.Draw(selo)
    ds.rounded_rectangle((6, 6, 414, 134), 24, fill=VERMELHO + (235,), outline=CREME, width=6)
    ds.text((210, 72), "狐と灯籠", font=f_pincel, fill=CREME, anchor="mm")
    selo = selo.rotate(-4, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(selo, (W // 2 - selo.width // 2, 1575 + dy))
    f_marca = ImageFont.truetype(str(F_PINCEL), 54)
    texto(im, (W // 2, (1610 if ig else 1830)), "雨の台所", f_marca, CREME, contorno=5, sombra=8)
    im.convert("RGB").save(saida)
    im.convert("RGB").save(Path(saida).with_suffix(".jpg"), quality=92)
    print("ok", saida)


if __name__ == "__main__":
    main(*sys.argv[1:4])
