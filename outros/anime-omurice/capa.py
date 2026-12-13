"""Capa do short do omurice: o prato pronto (quadro do plano 12) com título aconchegante.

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
MARROM = (92, 46, 22)
VERMELHO = (196, 52, 38)


def texto(base, xy, s, fonte, cor, contorno=0, cor_contorno=MARROM, sombra=18, ancora="mm"):
    """Texto com sombra macia e contorno grosso (estilo título de anime)."""
    camada = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    d.text((xy[0] + 6, xy[1] + 12), s, font=fonte, fill=(40, 18, 6, 170), anchor=ancora,
           stroke_width=contorno, stroke_fill=(40, 18, 6, 170))
    camada = camada.filter(ImageFilter.GaussianBlur(sombra))
    base.alpha_composite(camada)
    d = ImageDraw.Draw(base)
    d.text(xy, s, font=fonte, fill=cor, anchor=ancora, stroke_width=contorno, stroke_fill=cor_contorno)


def main(img, saida, modo="youtube"):
    ig = modo == "instagram"   # o feed do Instagram corta a capa em 3:4 (some ~240 px em cima e embaixo)
    dy = 250 if ig else 0
    im = Image.open(img).convert("RGB").resize((W, H), Image.LANCZOS)
    # leve zoom na tigela e luz quente
    z = 1.06
    im = im.resize((int(W * z), int(H * z)), Image.LANCZOS).crop(
        (int(W * (z - 1) / 2), int(H * (z - 1) * 0.62), int(W * (z - 1) / 2) + W, int(H * (z - 1) * 0.62) + H))
    im = im.convert("RGBA")
    # escurece de leve o topo (janela clara) para o título ler bem, e a base para o rodapé
    grad = Image.new("L", (1, H))
    for y in range(H):
        a = 0
        if y < 620:
            a = int(120 * (1 - y / 620) ** 1.4)
        elif y > 1560:
            a = int(110 * ((y - 1560) / 360) ** 1.4)
        grad.putpixel((0, y), a)
    sombra = Image.new("RGBA", (W, H), (60, 28, 10, 255))
    sombra.putalpha(grad.resize((W, H)))
    im.alpha_composite(sombra)

    f_peq = ImageFont.truetype(str(F_TITULO), 64)
    f_grande = ImageFont.truetype(str(F_TITULO), 200)
    f_pincel = ImageFont.truetype(str(F_PINCEL), 96)
    f_rodape = ImageFont.truetype(str(F_TITULO), 84)

    texto(im, (W // 2, 150 + dy), "DO ZERO AO PRATO", f_peq, CREME, contorno=8, sombra=10)
    texto(im, (W // 2, 330 + dy), "OMURICE", f_grande, CREME, contorno=18)
    # carimbo vermelho com ラーメン, como o selo de uma lojinha de Tóquio
    selo = Image.new("RGBA", (520, 150), (0, 0, 0, 0))
    ds = ImageDraw.Draw(selo)
    ds.rounded_rectangle((6, 6, 514, 144), 26, fill=VERMELHO + (235,), outline=CREME, width=6)
    ds.text((260, 78), "オムライス", font=f_pincel, fill=CREME, anchor="mm")
    selo = selo.rotate(-4, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(selo, (W // 2 - selo.width // 2, 470 + dy))

    if ig:
        texto(im, (W // 2, 1480), "em anime", f_rodape, CREME, contorno=8, sombra=10)
        f_marca = ImageFont.truetype(str(F_PINCEL), 54)
        texto(im, (W // 2, 1572), "雨の台所", f_marca, CREME, contorno=5, sombra=8)
    else:
        texto(im, (W // 2, 1785), "em anime", f_rodape, CREME, contorno=8, sombra=10)
    im.convert("RGB").save(saida)
    im.convert("RGB").save(Path(saida).with_suffix(".jpg"), quality=92)
    print("ok", saida)


if __name__ == "__main__":
    main(*sys.argv[1:4])
