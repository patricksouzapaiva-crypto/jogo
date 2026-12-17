"""Capa da história "A Bicicleta do Vovô" (Ame no Daidokoro): os dois descendo a ladeira + título no alto.

Uso: python3 capa.py QUADRO.png SAIDA.png [instagram|feed34|feed45]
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
ESCURO = (70, 34, 18)
VERMELHO = (190, 46, 36)


def texto(base, xy, s, fonte, cor, contorno=0, cor_contorno=ESCURO, sombra=18):
    camada = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    d.text((xy[0] + 5, xy[1] + 10), s, font=fonte, fill=(8, 10, 24, 190), anchor="mm",
           stroke_width=contorno, stroke_fill=(8, 10, 24, 190))
    base.alpha_composite(camada.filter(ImageFilter.GaussianBlur(sombra)))
    ImageDraw.Draw(base).text(xy, s, font=fonte, fill=cor, anchor="mm", stroke_width=contorno, stroke_fill=cor_contorno)


FORMATOS = {  # nome: (altura, recorte y0 no quadro 9:16, escala do título, y do título)
    "instagram": (1920, 0, 1.0, 335),     # capa do Reel 9:16 (título dentro do corte 3:4 do perfil)
    "feed34": (1440, 200, 0.86, 120),     # 1080x1440, grade do perfil / post 3:4
    "feed45": (1350, 270, 0.80, 105),     # 1080x1350, post do feed 4:5
}


def main(img, saida, modo="instagram"):
    alt, y0, k, ty = FORMATOS.get(modo, FORMATOS["instagram"])
    im = Image.open(img).convert("RGBA").resize((W, H), Image.LANCZOS).crop((0, y0, W, y0 + alt))
    lim = int(820 * k) if y0 else 820
    grad = Image.new("L", (1, alt))
    for y in range(alt):
        grad.putpixel((0, y), int(150 * (1 - y / lim) ** 1.1) if y < lim else 0)
    veu = Image.new("RGBA", (W, alt), (40, 20, 10, 255)); veu.putalpha(grad.resize((W, alt)))
    im.alpha_composite(veu)
    texto(im, (W // 2, ty), "A BICICLETA", ImageFont.truetype(str(F_TITULO), int(128 * k)), CREME, contorno=int(13 * k))
    texto(im, (W // 2, ty + int(133 * k)), "DO VOVÔ", ImageFont.truetype(str(F_TITULO), int(120 * k)), CREME,
          contorno=int(12 * k))
    sw, sh = int(560 * k), int(140 * k)
    selo = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    ds = ImageDraw.Draw(selo)
    ds.rounded_rectangle((6, 6, sw - 6, sh - 6), int(24 * k), fill=VERMELHO + (235,), outline=CREME, width=6)
    ds.text((sw // 2, sh // 2 + 2), "おじいちゃんの自転車", font=ImageFont.truetype(str(F_PINCEL), int(52 * k)), fill=CREME, anchor="mm")
    selo = selo.rotate(-4, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(selo, (W // 2 - selo.width // 2, ty + int(200 * k)))
    my = 1630 if alt == 1920 else alt - 60
    texto(im, (W // 2, my), "雨の台所", ImageFont.truetype(str(F_PINCEL), int(54 * k)), CREME, contorno=5, sombra=8)
    im.convert("RGB").save(saida)
    im.convert("RGB").save(Path(saida).with_suffix(".jpg"), quality=92)
    print("ok", saida, im.size)


if __name__ == "__main__":
    main(*sys.argv[1:4])
