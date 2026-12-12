"""Capa do short da Rokurokubi no estilo de gravura antiga (ukiyo-e): papel envelhecido, moldura de nanquim,
título num cartucho de papel, ろくろ首 a pincel numa tira vertical e carimbo vermelho (hanko).

Uso: python3 capa.py IMAGEM_01.png SAIDA.png
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parents[2]
F = RAIZ / "video" / "painel" / "fontes"
MINCHO = str(F / "ShipporiMincho-800.ttf")
PINCEL = str(F / "YujiSyuku-400.ttf")

W, H = 1080, 1920
PAPEL = (233, 220, 192)
NANQUIM = (28, 26, 30)
VERMELHO = (178, 38, 30)
rng = np.random.default_rng(56)
CABECA = (0.465, 0.415)   # centro da cabeça na imagem 01 (fração da largura/altura)
ZOOM, FOCO = 1.10, (0.50, 0.33)   # cabeça e pescoço grandes
# textos e posições (outros shorts mudam só isto; ver outros/hasshaku-narracao/capa.py)
FRASE = "SE A LAMPARINA AMANHECER SEM ÓLEO…"
GRANDE = ("NÃO DURMA", "AQUI")
KANJI = "ろくろ首"
TIRA = (70, 90, 196, 634)


def textura_papel(w, h):
    """Fibras e manchas de papel washi envelhecido (valores ~0.85..1.05 para multiplicar)."""
    base = rng.normal(0, 1, (h // 4, w // 4))
    manchas = np.array(Image.fromarray(((base - base.min()) / np.ptp(base) * 255).astype(np.uint8))
                       .resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(40))) / 255.0
    fibras = rng.normal(0, 1, (h, w))
    fibras = np.array(Image.fromarray(np.clip(fibras * 40 + 128, 0, 255).astype(np.uint8))
                      .filter(ImageFilter.BoxBlur(1))) / 255.0
    t = 0.93 + (manchas - 0.5) * 0.10 + (fibras - 0.5) * 0.06
    yy, xx = np.mgrid[0:h, 0:w]
    borda = np.minimum.reduce([xx, yy, w - xx, h - yy]) / 120.0
    t *= 0.90 + 0.10 * np.clip(borda, 0, 1)          # bordas mais escuras (papel manuseado)
    return t[..., None]


def gravura(im):
    """Leva a ilustração para cara de impressão antiga: cores um pouco lavadas e puxadas para o papel."""
    a = np.asarray(im, np.float32) / 255
    cinza = a.mean(2, keepdims=True)
    a = a * 0.82 + cinza * 0.18                       # menos saturado
    a = a * np.array([1.0, 0.97, 0.88])               # amarelado
    a = 0.06 + a * 0.92                               # pretos de tinta, não pretos de tela
    return a


def caixa(d, xy, larg=4, cor=NANQUIM):
    x0, y0, x1, y1 = xy
    d.rectangle(xy, outline=cor, width=larg)
    d.rectangle((x0 + larg + 6, y0 + larg + 6, x1 - larg - 6, y1 - larg - 6), outline=cor, width=2)


def centrado(d, cx, y, txt, fonte, cor):
    w = d.textlength(txt, font=fonte)
    d.text((cx - w / 2, y), txt, font=fonte, fill=cor)


def main(img, saida):
    tela = np.ones((H, W, 3), np.float32) * np.array(PAPEL) / 255

    # ilustração dentro da moldura
    M = 34
    iw, ih = W - 2 * M, H - 2 * M
    ilu = Image.open(img).convert("RGB")
    s = max(iw / ilu.width, ih / ilu.height) * ZOOM
    ilu = ilu.resize((round(ilu.width * s), round(ilu.height * s)), Image.LANCZOS)
    ox = int(np.clip(ilu.width * FOCO[0] - iw / 2, 0, ilu.width - iw))
    oy = int(np.clip(ilu.height * FOCO[1] - ih / 2, 0, ilu.height - ih))
    CAB = (M + CABECA[0] * ilu.width - ox, M + CABECA[1] * ilu.height - oy)
    ilu = ilu.crop((ox, oy, ox + iw, oy + ih))
    tela[M:M + ih, M:M + iw] = gravura(ilu)

    base = Image.fromarray((np.clip(tela, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(base)
    caixa(d, (M - 10, M - 10, W - M + 10, H - M + 10), larg=6)


    # cartucho do título (papel colado sobre a gravura), na parte de baixo
    cx0, cy0, cx1, cy1 = 64, 1290, W - 64, 1720
    sombra = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sombra).rectangle((cx0 + 10, cy0 + 14, cx1 + 10, cy1 + 14), fill=120)
    sombra = sombra.filter(ImageFilter.GaussianBlur(14))
    base = Image.composite(Image.new("RGB", (W, H), (20, 16, 14)), base, sombra)
    d = ImageDraw.Draw(base)
    d.rectangle((cx0, cy0, cx1, cy1), fill=PAPEL)
    caixa(d, (cx0, cy0, cx1, cy1), larg=6)
    meio = (cx0 + cx1) / 2
    tf = 37
    while d.textlength(FRASE, font=ImageFont.truetype(MINCHO, tf)) > (cx1 - cx0) - 40:   # cabe dentro da moldura
        tf -= 1
    centrado(d, meio, cy0 + 40 + (37 - tf) * 0.6, FRASE, ImageFont.truetype(MINCHO, tf), NANQUIM)
    d.line((meio - 300, cy0 + 106, meio + 300, cy0 + 106), fill=NANQUIM, width=3)
    fg = ImageFont.truetype(MINCHO, 128)
    for (txt, y) in ((GRANDE[0], cy0 + 128), (GRANDE[1], cy0 + 262)):
        w = d.textlength(txt, font=fg)
        d.text((meio - w / 2, y), txt, font=fg, fill=VERMELHO, stroke_width=3, stroke_fill=(110, 18, 14))

    # tira vertical com ろくろ首 a pincel (como o nome da peça numa gravura)
    tx0, ty0, tx1, ty1 = TIRA
    d.rectangle((tx0, ty0, tx1, ty1), fill=(244, 234, 210))
    caixa(d, (tx0, ty0, tx1, ty1), larg=4)
    fp = ImageFont.truetype(PINCEL, 104)
    for i, ch in enumerate(KANJI):
        w = d.textlength(ch, font=fp)
        d.text(((tx0 + tx1) / 2 - w / 2, ty0 + 36 + i * 122), ch, font=fp, fill=NANQUIM)

    # carimbo vermelho (hanko) com o nome do canal, letras em papel, meio gasto
    hs = 184
    hx, hy = W - 64 - hs - 10, cy0 - hs - 26
    selo = Image.new("RGB", (hs, hs), VERMELHO)
    sd = ImageDraw.Draw(selo)
    sd.rectangle((8, 8, hs - 9, hs - 9), outline=PAPEL, width=4)
    # letras centradas pela tinta real (acento incluído), com folga dentro da borda interna
    util = hs - 2 * 30
    tam = 40
    while True:
        fs = ImageFont.truetype(MINCHO, tam)
        caixas = [sd.textbbox((0, 0), p, font=fs) for p in ("ÚLTIMO", "ABRIGO")]
        larg = max(b[2] - b[0] for b in caixas)
        esp = 14
        alt = sum(b[3] - b[1] for b in caixas) + esp
        if larg <= util and alt <= util:
            break
        tam -= 1
    y = (hs - alt) / 2
    for p, b in zip(("ÚLTIMO", "ABRIGO"), caixas):
        x = (hs - (b[2] - b[0])) / 2 - b[0]
        if "LT" in p:   # a fonte não aproxima o par L-T sozinha: desenha em duas partes
            a, c = p.split("LT")
            aperto = fs.size * 0.16
            x += aperto / 2
            sd.text((x, y - b[1]), a + "L", font=fs, fill=PAPEL)
            sd.text((x + sd.textlength(a + "L", font=fs) - aperto, y - b[1]), "T" + c, font=fs, fill=PAPEL)
        else:
            sd.text((x, y - b[1]), p, font=fs, fill=PAPEL)
        y += (b[3] - b[1]) + esp
    ruido = Image.fromarray((rng.random((hs, hs)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))
    r = np.asarray(ruido, np.float32)
    gasto = Image.fromarray(np.where(r > np.percentile(r, 7), 240, 0).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    selo = selo.rotate(-5, resample=Image.BICUBIC, fillcolor=VERMELHO)
    m = Image.new("L", (hs, hs), 0)
    ImageDraw.Draw(m).rectangle((3, 3, hs - 3, hs - 3), fill=255)
    m = Image.fromarray(np.minimum(np.asarray(m.rotate(-5, resample=Image.BICUBIC)), np.asarray(gasto)))
    base.paste(selo, (hx, hy), m)

    # papel por cima de tudo (a tinta "entra" no papel) + leve desalinhamento de impressão
    a = np.asarray(base, np.float32) / 255 * textura_papel(W, H)
    r = np.roll(a[..., 0], 1, axis=1)
    a[..., 0] = a[..., 0] * 0.7 + r * 0.3
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(saida, optimize=True)
    print("ok", saida)


if __name__ == "__main__":
    main(*sys.argv[1:3])
