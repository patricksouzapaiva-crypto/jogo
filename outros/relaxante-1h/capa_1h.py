#!/usr/bin/env python3
"""Capa do YouTube (1280x720) do vídeo relaxante de 1 hora.
Uso: python3 capa_1h.py IMAGEM SAIDA.jpg "TÍTULO" "SUBTÍTULO" "KANJI" """
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = Path("/home/user/jogo/video/painel/fontes")
F_T, F_S, F_K = R / "IMFellEnglishSC-400.ttf", R / "Montserrat-900-latin.ttf", R / "YujiSyuku-400.ttf"
ENT, SAI, TIT, SUB, KAN = sys.argv[1:6]
W, H = 1280, 720
im = Image.open(ENT).convert("RGB").resize((W, H), Image.LANCZOS)
# véu escuro suave embaixo para o texto
veu = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(veu)
for y in range(H):
    t = max(0, (y - 430) / (H - 430))
    d.line([(0, y), (W, y)], fill=int(190 * t ** 1.3))
im = Image.composite(Image.new("RGB", (W, H), (8, 14, 30)), im, veu)


def texto(xy, s, f, cor, sombra=6):
    cam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(cam).text(xy, s, font=f, fill=(0, 0, 0, 200), anchor="mm")
    cam = cam.filter(ImageFilter.GaussianBlur(sombra))
    im.paste(cam, (0, 0), cam)
    ImageDraw.Draw(im).text(xy, s, font=f, fill=cor, anchor="mm")


texto((W // 2, 560), TIT, ImageFont.truetype(str(F_T), 104), (246, 238, 220))
texto((W // 2, 640), SUB, ImageFont.truetype(str(F_S), 34), (255, 214, 150), sombra=4)
# selo vermelho com kanji (canto superior esquerdo do céu, longe da lua)
sw, sh = 92, 40 + 62 * len(KAN) - 10
selo = Image.new("RGBA", (sw, sh), (178, 34, 34, 235))
ds = ImageDraw.Draw(selo)
fk = ImageFont.truetype(str(F_K), 60)
for i, ch in enumerate(KAN):
    ds.text((sw // 2, 40 + i * 62), ch, font=fk, fill=(250, 240, 225), anchor="mm")
im.paste(selo, (1150, 30), selo)
texto((W // 2, 692), "雨の台所", ImageFont.truetype(str(F_K), 22), (230, 225, 215), sombra=3)
im.save(SAI, quality=93)
print("ok", SAI)
