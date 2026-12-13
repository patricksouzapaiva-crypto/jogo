"""Identidade do canal "Ame no Daidokoro" (雨の台所, "a cozinha da chuva").

Gera, no estilo de desenho clássico chapado dos vídeos:
  perfil_tigela.png: foto de perfil com tigela fumegante e chuva (lê bem mesmo pequena);
  perfil_kanji.png: foto de perfil com 雨の台所 a pincel;
  marca_dagua.png: marca d'água transparente para o canto dos vídeos (1080 de largura).

Uso: python3 marca.py PASTA_SAIDA
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parents[2]
PINCEL = RAIZ / "video/painel/fontes/YujiSyuku-400.ttf"
LATINA = RAIZ / "fontes/Montserrat-Bold.ttf"

CREME = (243, 233, 214)
CEU = (122, 146, 158)
CEU_ESC = (88, 110, 124)
MARROM = (74, 46, 30)
AZUL = (70, 112, 160)
BRANCO = (252, 249, 242)
S = 1080


def chuva(d, caixa, n, cor, larg, comp, semente):
    import random
    r = random.Random(semente)
    x0, y0, x1, y1 = caixa
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        d.line((x, y, x - comp * 0.18, y + comp), fill=cor, width=larg)


def tigela(im, cx, cy, w):
    """Tigela branca de borda azul, com caldo e macarrão, cor chapada e contorno fino marrom."""
    d = ImageDraw.Draw(im)
    h = w * 0.55
    lw = max(4, int(w / 90))
    # corpo
    d.chord((cx - w / 2, cy - h, cx + w / 2, cy + h), 0, 180, fill=BRANCO, outline=MARROM, width=lw)
    d.chord((cx - w / 2 + w * 0.04, cy - h + h * 0.08, cx + w / 2 - w * 0.04, cy + h - h * 0.08), 0, 180,
            fill=None, outline=(220, 214, 204), width=lw)
    # faixa azul e pezinho
    d.arc((cx - w / 2 + w * 0.05, cy - h * 0.70, cx + w / 2 - w * 0.05, cy + h * 0.70), 8, 172, fill=AZUL, width=lw * 2)
    d.rounded_rectangle((cx - w * 0.17, cy + h * 0.92, cx + w * 0.17, cy + h * 1.06), lw * 2,
                        fill=BRANCO, outline=MARROM, width=lw)
    # boca com caldo
    d.ellipse((cx - w / 2, cy - h * 0.20, cx + w / 2, cy + h * 0.20), fill=(196, 128, 62), outline=MARROM, width=lw)
    d.ellipse((cx - w / 2 + w * 0.05, cy - h * 0.13, cx + w / 2 - w * 0.05, cy + h * 0.15), fill=(214, 150, 78))
    # macarrão
    for k in range(5):
        y = cy - h * 0.05 + k * h * 0.035
        pts = [(cx - w * 0.30 + i * w * 0.03, y + math.sin(i * 1.3 + k) * h * 0.018) for i in range(21)]
        d.line(pts, fill=(246, 214, 130), width=lw + 2, joint="curve")
    # ovo
    d.ellipse((cx + w * 0.08, cy - h * 0.16, cx + w * 0.30, cy + h * 0.04), fill=BRANCO, outline=MARROM, width=lw)
    d.ellipse((cx + w * 0.14, cy - h * 0.12, cx + w * 0.24, cy - h * 0.01), fill=(242, 160, 40))
    # cebolinha
    for (dx, dy) in [(-0.2, -0.08), (-0.12, -0.02), (-0.05, -0.1), (0.02, 0.0), (-0.25, 0.0)]:
        x, y = cx + dx * w, cy + dy * h
        d.ellipse((x - w * 0.018, y - w * 0.012, x + w * 0.018, y + w * 0.012), fill=(110, 170, 70), outline=(60, 110, 40))
    # vapor
    for k, dx in enumerate((-0.15, 0.0, 0.15)):
        x = cx + dx * w
        pts = [(x + math.sin(t / 9 + k) * w * 0.035, cy - h * 0.25 - t * h * 0.012) for t in range(0, 48)]
        d.line(pts, fill=(255, 255, 255, 220), width=lw * 2, joint="curve")


def perfil_tigela(saida):
    im = Image.new("RGBA", (S, S), CEU + (255,))
    d = ImageDraw.Draw(im)
    # janela: céu de chuva em cima, bancada de madeira embaixo
    d.rectangle((0, 0, S, S * 0.62), fill=CEU)
    for i in range(12):
        y = S * 0.62 * i / 12
        d.rectangle((0, y, S, y + S * 0.62 / 12), fill=tuple(int(a + (b - a) * i / 12) for a, b in zip(CEU_ESC, CEU)))
    chuva(d, (0, -60, S, S * 0.6), 110, (210, 224, 232), 5, 70, 3)
    d.rectangle((0, S * 0.62, S, S), fill=(176, 122, 76))
    d.rectangle((0, S * 0.62, S, S * 0.65), fill=(140, 92, 56))
    for k in range(5):
        y = S * (0.70 + k * 0.065)
        d.line((0, y, S, y + 6), fill=(158, 106, 64), width=4)
    tigela(im, S / 2, S * 0.60, S * 0.62)
    # máscara redonda de prévia (o Instagram corta em círculo; o arquivo fica quadrado)
    im.convert("RGB").save(saida)


def perfil_kanji(saida):
    im = Image.new("RGBA", (S, S), CREME + (255,))
    d = ImageDraw.Draw(im)
    chuva(d, (60, 40, S - 60, S * 0.36), 34, (150, 178, 196), 6, 60, 9)
    f = ImageFont.truetype(str(PINCEL), 300)
    d.text((S / 2, S * 0.50), "雨の", font=f, fill=MARROM, anchor="mm")
    d.text((S / 2, S * 0.78), "台所", font=f, fill=MARROM, anchor="mm")
    im.convert("RGB").save(saida)


def marca_dagua(saida):
    im = Image.new("RGBA", (1080, 140), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fk = ImageFont.truetype(str(PINCEL), 64)
    fl = ImageFont.truetype(str(LATINA), 34)
    sombra = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sombra)
    ds.text((42, 72), "雨の台所", font=fk, fill=(0, 0, 0, 120), anchor="lm")
    ds.text((330, 76), "@amenodaidokoro", font=fl, fill=(0, 0, 0, 120), anchor="lm")
    sombra = sombra.filter(ImageFilter.GaussianBlur(5))
    im.alpha_composite(sombra)
    d.text((40, 70), "雨の台所", font=fk, fill=(255, 250, 240, 200), anchor="lm")
    d.text((328, 74), "@amenodaidokoro", font=fl, fill=(255, 250, 240, 190), anchor="lm")
    im.save(saida)


def main(pasta):
    p = Path(pasta)
    p.mkdir(parents=True, exist_ok=True)
    perfil_tigela(p / "perfil_tigela.png")
    perfil_kanji(p / "perfil_kanji.png")
    marca_dagua(p / "marca_dagua.png")
    print("ok", p)


if __name__ == "__main__":
    main(sys.argv[1])
