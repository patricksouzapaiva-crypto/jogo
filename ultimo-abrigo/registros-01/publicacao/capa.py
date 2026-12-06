"""Capa do Registros do Abrigo 01 (1280x720).
Quadro do vídeo de Morehead, Kentucky (2022), sem a marca d'água, com círculo vermelho e texto.
Uso: python3 capa.py QUADRO.png SAIDA.jpg"""
import sys, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

FONTES = Path(__file__).resolve().parents[3] / "video" / "painel" / "fontes"
ANTON = str(FONTES / "Anton-400-latin.ttf")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
W, H = 1280, 720
VERM = (225, 20, 20)

src = Image.open(sys.argv[1]).convert("RGB")
# recorte 16:9 que deixa a marca d'água (canto inferior esquerdo) de fora
cx0, cy0, cw = 90, 40, 320
ch = int(cw * 9 / 16)
im = src.crop((cx0, cy0, cx0 + cw, cy0 + ch)).resize((W, H), Image.LANCZOS)
im = im.filter(ImageFilter.UnsharpMask(3, 120, 2))
im = ImageEnhance.Contrast(im).enhance(1.25)
im = ImageEnhance.Color(im).enhance(0.55)
# tom frio de câmera noturna
r, g, b = im.split()
im = Image.merge("RGB", (r.point(lambda v: v * 0.9), g.point(lambda v: min(255, v * 1.04)), b))
# realça a criatura (brilho local suave)
_px = (243 - cx0) * W / cw; _py = (175 - cy0) * H / ch
luz = Image.new("L", (W, H), 0); ImageDraw.Draw(luz).ellipse((_px-170, _py-200, _px+170, _py+200), fill=255)
luz = luz.filter(ImageFilter.GaussianBlur(70))
im = Image.composite(ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.18)).enhance(1.35), im, luz)
# vinheta + escurece a esquerda para o texto
mask = Image.new("L", (W, H), 0); md = ImageDraw.Draw(mask)
for i in range(60):
    md.rectangle((i * 6, i * 4, W - i * 6, H - i * 4), fill=min(255, int(255 * i / 30)))
mask = mask.filter(ImageFilter.GaussianBlur(40))
im = Image.composite(im, Image.new("RGB", (W, H), (8, 8, 7)), mask)
grad = Image.new("L", (W, H)); gd = ImageDraw.Draw(grad)
for x in range(W):
    gd.line((x, 0, x, H), fill=int(200 * max(0, 1 - x / 620) ** 1.4))
im = Image.composite(Image.new("RGB", (W, H), (6, 6, 5)), im, grad)
# ruído e linhas de varredura
random.seed(7)
nz = Image.effect_noise((W, H), 28).convert("RGB")
im = Image.blend(im, nz, 0.08)
d = ImageDraw.Draw(im, "RGBA")
for y in range(0, H, 3):
    d.line((0, y, W, y), fill=(0, 0, 0, 38))

# criatura: (240,170) no quadro original
px = (243 - cx0) * W / cw; py = (175 - cy0) * H / ch
circ = Image.new("RGBA", (W, H)); cd = ImageDraw.Draw(circ)
rx, ry = 150, 175
pts = []
for i in range(0, 380, 4):
    a = math.radians(i - 60); k = 1 + 0.06 * math.sin(i / 23)
    pts.append((px + rx * k * math.cos(a), py + ry * k * math.sin(a)))
cd.line(pts, fill=VERM + (255,), width=11, joint="curve")
circ = Image.alpha_composite(circ.filter(ImageFilter.GaussianBlur(6)), circ)
im = Image.alpha_composite(im.convert("RGBA"), circ)
d = ImageDraw.Draw(im)

def txt(xy, s, f, cor, sw=6):
    d.text(xy, s, font=f, fill=cor, stroke_width=sw, stroke_fill=(0, 0, 0))

f1 = ImageFont.truetype(ANTON, 150)
txt((48, 40), "O QUE", f1, (245, 245, 240))
txt((48, 205), "É ISSO?", f1, VERM)
# selo
f2 = ImageFont.truetype(ANTON, 52)
lbl = "6 GRAVAÇÕES REAIS"
tw = d.textlength(lbl, font=f2)
d.rectangle((48, 420, 48 + tw + 36, 500), fill=VERM)
d.text((66, 425), lbl, font=f2, fill=(255, 255, 255))
# carimbo de câmera
f3 = ImageFont.truetype(MONO, 30)
d.ellipse((52, 640, 74, 662), fill=VERM)
txt((86, 632), "REC  KENTUCKY 2022", f3, (235, 235, 230), 3)
im.convert("RGB").save(sys.argv[2], quality=93)
print("ok", sys.argv[2], (round(px), round(py)))
