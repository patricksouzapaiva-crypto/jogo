"""Capa do Registros do Abrigo 02 (1280x720): a moça de branco de Icoaraci (quadro de 7,0 s do vídeo de O Liberal),
tratada e ampliada à direita, com círculo vermelho e texto à esquerda. Uso: python3 capa.py QUADRO.png SAIDA.jpg"""
import sys, math, random
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

FONTES = Path(__file__).resolve().parents[3] / "video" / "painel" / "fontes"
ANTON = str(FONTES / "Anton-400-latin.ttf")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
W, H = 1280, 720
VERM = (225, 20, 20)

fr = cv2.imread(sys.argv[1])                                   # 320x564
fr = cv2.fastNlMeansDenoisingColored(fr, None, 5, 5, 5, 15)
lab = cv2.cvtColor(fr, cv2.COLOR_BGR2LAB)
lab[..., 0] = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(6, 6)).apply(lab[..., 0])
fr = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
src = Image.fromarray(fr[..., ::-1])
fw, fh = src.size
# fundo: o próprio quadro, borrado e escuro
bg = src.resize((W, int(W * fh / fw))).crop((0, 330, W, 330 + H)).filter(ImageFilter.GaussianBlur(28))
bg = ImageEnhance.Brightness(bg).enhance(0.35)
# recorte da moça: y 30–96 % do quadro, largura inteira
y0, y1 = int(0.30 * fh), int(0.96 * fh)
crop = src.crop((0, y0, fw, y1))
ch = H; cw = int(fw * ch / (y1 - y0))
crop = crop.resize((cw, ch), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 110, 2))
crop = ImageEnhance.Contrast(crop).enhance(1.15)
X0 = W - cw - 40
m = Image.new("L", (cw, ch), 0); md = ImageDraw.Draw(m)
for i in range(40): md.rectangle((i * 2, i * 2, cw - i * 2, ch - i * 2), fill=min(255, int(255 * i / 25)))
bg.paste(crop, (X0, 0), m.filter(ImageFilter.GaussianBlur(10)))
im = bg
# ruído e varredura
random.seed(7)
im = Image.blend(im, Image.effect_noise((W, H), 28).convert("RGB"), 0.07)
d = ImageDraw.Draw(im, "RGBA")
for y in range(0, H, 3): d.line((0, y, W, y), fill=(0, 0, 0, 34))
# círculo na moça: caixa (17,45,31,39) % do quadro
bx, by, bw, bh = 17, 45, 31, 39
px = X0 + (bx + bw / 2) / 100 * fw * cw / fw
py = ((by + bh / 2) / 100 * fh - y0) * ch / (y1 - y0)
rx = bw / 100 * fw * cw / fw * 0.72; ry = bh / 100 * fh * ch / (y1 - y0) * 0.62
circ = Image.new("RGBA", (W, H)); cd = ImageDraw.Draw(circ); pts = []
for i in range(0, 380, 4):
    a = math.radians(i - 60); k = 1 + 0.05 * math.sin(i / 23)
    pts.append((px + rx * k * math.cos(a), py + ry * k * math.sin(a)))
cd.line(pts, fill=VERM + (255,), width=11, joint="curve")
circ = Image.alpha_composite(circ.filter(ImageFilter.GaussianBlur(6)), circ)
im = Image.alpha_composite(im.convert("RGBA"), circ)
d = ImageDraw.Draw(im)


def txt(xy, s, f, cor, sw=6):
    d.text(xy, s, font=f, fill=cor, stroke_width=sw, stroke_fill=(0, 0, 0))


f1 = ImageFont.truetype(ANTON, 140)
txt((48, 40), "NINGUÉM", f1, (245, 245, 240))
txt((48, 200), "VIU NA HORA", f1, VERM)
f2 = ImageFont.truetype(ANTON, 50)
lbl = "7 GRAVAÇÕES REAIS"; tw = d.textlength(lbl, font=f2)
d.rectangle((48, 420, 48 + tw + 36, 498), fill=VERM); d.text((66, 424), lbl, font=f2, fill=(255, 255, 255))
f3 = ImageFont.truetype(MONO, 30)
d.ellipse((52, 640, 74, 662), fill=VERM)
txt((86, 632), "REC  ICOARACI 2022", f3, (235, 235, 230), 3)
im.convert("RGB").save(sys.argv[2], quality=93)
print("ok", sys.argv[2], (round(px), round(py)), cw)
