"""Ep. 18 Skinwalker — capas v2 (04/12): mais pesadas. Usuário reprovou a v1 ("quero mais sinistras e pesadas").
Pesquisa (vidIQ, outliers 'skinwalker' PT): o que mais estourou em canal pequeno é
 - 143x: fundo preto, criatura magra de flash, título serifado vermelho "SKINWALKER" no alto, quase sem texto;
 - 35x: mosaico de 3 fotos de câmera de caça (cão deformado / humanoide magro / bicho branco) — "provas";
 - CCTV com círculo + seta vermelha (antes → depois).
Tratamento pesado: dessatura, pretos esmagados, flash estourado, ruído forte, tom câmera de caça (verde/sépia), nitidez.
G GRAVADO 1996 (mosaico de 3 provas)  H SKINWALKER (serifado, criatura enorme no preto)
I O CACHORRO VIU PRIMEIRO (seta)       J NÃO OLHE (rosto no vidro, quase só olhos)
K NÃO É UM CACHORRO (lobo de rosto humano)  L 2 METROS (coiote em pé, régua)
Uso: python3 gerar_capas_v2.py → /tmp/claude-0/sk/capas/v2/"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

AQUI = Path(__file__).parent; IMG = Path("/tmp/claude-0/sk/imgs"); OUT = Path("/tmp/claude-0/sk/capas/v2"); OUT.mkdir(parents=True, exist_ok=True)
ANTON = str(AQUI.parents[2] / "painel" / "fontes" / "Anton-400-latin.ttf")
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"; MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
W, H = 1280, 720; VERM, BR = (215, 10, 16), (245, 240, 230)
rng = np.random.default_rng(66)


def recorte(arq, cx=0.5, cy=0.5, zoom=1.0, w=W, h=H):
    img = Image.open(IMG / arq).convert("RGB"); iw, ih = img.size
    cw = min(iw, ih * w / h) / zoom; ch = cw * h / w
    x0 = min(max(0, cx * iw - cw / 2), iw - cw); y0 = min(max(0, cy * ih - ch / 2), ih - ch)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.LANCZOS)


def pesado(img, tom="sepia", sat=0.25, preto=0.12, gama=1.25, ruido=14, nitidez=True, vinheta=0.75):
    if nitidez: img = img.filter(ImageFilter.UnsharpMask(3, 160, 2))
    img = ImageEnhance.Color(img).enhance(sat)
    a = np.asarray(img).astype(np.float32) / 255
    a = np.clip((a - preto) / (1 - preto), 0, 1) ** gama
    if tom == "sepia": a = a * np.array([1.08, 0.98, 0.80])
    elif tom == "verde": a = a * np.array([0.80, 1.08, 0.78])
    elif tom == "frio": a = a * np.array([0.85, 0.95, 1.08])
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    v = 1 - vinheta * np.clip(((xx - w / 2) / (w * 0.55)) ** 2 + ((yy - h / 2) / (h * 0.55)) ** 2 - 0.3, 0, 1)
    a = a * v[..., None] * 255 + rng.normal(0, ruido, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def olhos(img, pts, r=6, forca=1.0, cor=(255, 250, 225)):
    a = np.asarray(img).astype(np.float32); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    for x, y in pts:
        g = np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r)))[..., None]; a = a + g * forca * np.array(cor)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def carimbo(img, txt, y=None):
    d = ImageDraw.Draw(img); f = ImageFont.truetype(MONO, 22); h = img.size[1]; y = h - 34 if y is None else y
    d.text((14, y), txt, font=f, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0)); return img


def titulo(img, linhas, x, y, cores, tam, fonte=ANTON, brilho=True, centro=False):
    base = img.convert("RGBA"); cam = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(cam); yy = y
    for l, c, t in zip(linhas, cores, tam):
        f = ImageFont.truetype(fonte, t); xx = (W - d.textlength(l, font=f)) / 2 if centro else x
        d.text((xx, yy), l, font=f, fill=c + (255,), stroke_width=6, stroke_fill=(5, 0, 0, 255)); yy += int(t * 1.0)
    if brilho:
        a = np.asarray(cam).astype(np.float32); vm = (a[..., 0] > 150) & (a[..., 1] < 90)
        gl = np.zeros_like(a); gl[vm] = [255, 0, 0, 200]; gl = Image.fromarray(gl.astype(np.uint8)).filter(ImageFilter.GaussianBlur(22))
        base.alpha_composite(gl); base.alpha_composite(gl)
    s = Image.new("RGBA", base.size, (0, 0, 0, 0)); s.paste((0, 0, 0, 240), mask=cam.split()[3])
    base.alpha_composite(ImageChops.offset(s.filter(ImageFilter.GaussianBlur(9)), 7, 9)); base.alpha_composite(cam)
    return base.convert("RGB")


def seta(img, p0, p1, larg=16):
    d = ImageDraw.Draw(img); d.line([p0, p1], fill=VERM, width=larg)
    v = np.array(p1) - np.array(p0); v = v / np.linalg.norm(v); n = np.array([-v[1], v[0]])
    pa = np.array(p1) + v * 34; d.polygon([tuple(pa), tuple(np.array(p1) + n * 32), tuple(np.array(p1) - n * 32)], fill=VERM); return img


def anel(img, x, y, rx, ry):
    d = ImageDraw.Draw(img)
    for k in range(2): d.ellipse((x - rx - k * 3, y - ry + k * 3, x + rx + k * 2, y + ry - k), outline=VERM, width=7)
    return img


def final(img):  # leve linha de scan + aberração
    a = np.asarray(img).astype(np.float32); a[::2] *= 0.93; out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    r, g, b = out.split(); return Image.merge("RGB", (ImageChops.offset(r, 2, 0), g, ImageChops.offset(b, -2, 0)))


def salvar(img, nome):
    p = OUT / nome; final(img).save(p, quality=92); print("ok", p.name, round(p.stat().st_size / 1e6, 2), "MB")


# G — mosaico de 3 provas (formato do 35x): lobo deformado | criatura no quintal | coiote em pé
pw = W // 3; tela = Image.new("RGB", (W, H), (0, 0, 0))
for i, (arq, cx, cy, z, tom, txt) in enumerate([
        ("X_lobo_junto_cerca.png", 0.57, 0.45, 1.6, "verde", "CAM 01  10/12/96"),
        ("X_criatura_cerca.png", 0.55, 0.5, 1.5, "sepia", "CAM 02  10/13/96"),
        ("X_criatura_recua.png", 0.55, 0.5, 1.0, "sepia", "CAM 03  10/14/96")]):
    p = pesado(recorte(arq, cx, cy, z, pw - 6, H), tom, sat=0.3, ruido=16, vinheta=0.5); carimbo(p, txt); tela.paste(p, (i * pw + 3, 0))
tela = titulo(tela, ["GRAVADO EM 1996."], 0, 22, [BR], [96], centro=True)
salvar(tela, "G_gravado_1996.jpg")

# H — formato do 143x: preto, criatura enorme, SKINWALKER serifado vermelho
im = pesado(recorte("X_criatura_telhado.png", 0.47, 0.56, 1.7), "sepia", sat=0.2, preto=0.1, gama=1.2, vinheta=0.7)
im = titulo(im, ["SKINWALKER"], 0, 8, [VERM], [150], fonte=SERIF, centro=True)
salvar(im, "H_skinwalker.jpg")

# I — o cachorro viu primeiro (2 painéis + seta)
esq = pesado(recorte("X_cao_sob_mesa.png", 0.3, 0.62, 1.55, 560, H), "sepia", sat=0.35, vinheta=0.6)
dir_ = pesado(recorte("X_rosto_criatura_janela.png", 0.72, 0.45, 1.45, 720, H), "sepia", sat=0.3, preto=0.14, vinheta=0.6)
tela = Image.new("RGB", (W, H)); tela.paste(esq, (0, 0)); tela.paste(dir_, (560, 0))
ImageDraw.Draw(tela).line([(560, 0), (560, H)], fill=(0, 0, 0), width=8)
tela = seta(tela, (330, 300), (700, 250)); tela = anel(tela, 960, 330, 190, 230)
tela = titulo(tela, ["O CACHORRO", "VIU PRIMEIRO."], 24, 440, [BR, VERM], [100, 112])
salvar(tela, "I_cachorro_viu_primeiro.jpg")

# J — NÃO OLHE: o rosto no vidro, cortado nos olhos, preto total em volta
im = pesado(recorte("X_criatura_palida_janela.png", 0.68, 0.42, 1.55), "frio", sat=0.2, preto=0.04, gama=1.0, vinheta=0.6, ruido=16)
im = titulo(im, ["NÃO", "OLHE."], 40, 230, [BR, VERM], [170, 190])
salvar(im, "J_nao_olhe.jpg")

# K — lobo com rosto humano, flash estourado: NÃO É UM CACHORRO
im = pesado(recorte("X_criatura_cerca.png", 0.52, 0.42, 1.25), "verde", sat=0.25, preto=0.14, gama=1.3, vinheta=0.85, ruido=16)
im = titulo(im, ["NÃO É UM", "CACHORRO."], 30, 20, [BR, VERM], [118, 132])
im = carimbo(im, "TRAIL CAM 03   38°F   10/14/1996 03:12:09")
salvar(im, "K_nao_e_um_cachorro.jpg")

# L — coiote em pé com marcação de altura: 2 METROS
im = pesado(recorte("X_coiote_ereto.png", 0.62, 0.4, 1.2), "verde", sat=0.25, preto=0.12, gama=1.25, vinheta=0.8, ruido=16)
d = ImageDraw.Draw(im); x = 960
d.line([(x, 20), (x, 690)], fill=VERM, width=6); d.line([(x - 22, 20), (x + 22, 20)], fill=VERM, width=6); d.line([(x - 22, 690), (x + 22, 690)], fill=VERM, width=6)
im = titulo(im, ["EM PÉ.", "2 METROS."], 40, 200, [BR, VERM], [140, 160])
im = titulo(im, ["2,1 m"], x + 20, 320, [VERM], [70], brilho=False)
im = carimbo(im, "TRAIL CAM 03   38°F   10/14/1996 03:12:09")
salvar(im, "L_dois_metros.jpg")

fs = sorted(OUT.glob("[G-L]_*.jpg")); fol = Image.new("RGB", (1280, 1080))
for i, f in enumerate(fs): fol.paste(Image.open(f).resize((640, 360)), ((i % 2) * 640, (i // 2) * 360))
fol.save(OUT / "contato.jpg", quality=88)
