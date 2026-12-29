"""Vigia 22 A Confissão (Freddy) — capas (29/12). Três para o "Testar e comparar" do YouTube.
Uso: python3 gerar_capas.py → /home/user/jogo/previas/vigia21/capas/ (fora do git)"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AQUI = Path(__file__).parent; V = Path("/tmp/claude-0/vigia22"); IMG = V / "drive"
OUT = AQUI.parents[3] / "previas" / "vigia22" / "capas"; OUT.mkdir(parents=True, exist_ok=True)
ANTON = str(AQUI.parents[2] / "painel" / "fontes" / "Anton-400-latin.ttf")
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
W, H = 1280, 720; VERM, BR, OURO = (215, 14, 18), (246, 238, 222), (238, 196, 120)
rng = np.random.default_rng(22)


def recorte(arq, cx=0.5, cy=0.5, zoom=1.0, w=W, h=H):
    img = Image.open(arq).convert("RGB"); iw, ih = img.size
    cw = min(iw, ih * w / h) / zoom; ch = cw * h / w
    x0 = min(max(0, cx * iw - cw / 2), iw - cw); y0 = min(max(0, cy * ih - ch / 2), ih - ch)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.LANCZOS)


def tratar(img, sat=0.8, preto=0.06, gama=1.1, ruido=7, vinheta=0.7, quente=True):
    img = ImageEnhance.Color(img.filter(ImageFilter.UnsharpMask(2, 120, 2))).enhance(sat)
    a = np.asarray(img).astype(np.float32) / 255
    a = np.clip((a - preto) / (1 - preto), 0, 1) ** gama
    if quente: a = a * np.array([1.06, 0.99, 0.90])
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    v = 1 - vinheta * np.clip(((xx - w / 2) / (w * 0.55)) ** 2 + ((yy - h / 2) / (h * 0.55)) ** 2 - 0.3, 0, 1)
    a = a * v[..., None] * 255 + rng.normal(0, ruido, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def titulo(img, linhas, x, y, cores, tam, fonte=ANTON, centro=False, brilho=True, passo=1.0):
    base = img.convert("RGBA"); cam = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(cam); yy = y
    for l, c, t in zip(linhas, cores, tam):
        f = ImageFont.truetype(fonte, t); xx = (W - d.textlength(l, font=f)) / 2 if centro else x
        d.text((xx, yy), l, font=f, fill=c + (255,), stroke_width=6, stroke_fill=(8, 2, 2, 255)); yy += int(t * passo)
    if brilho:
        a = np.asarray(cam).astype(np.float32); vm = (a[..., 0] > 150) & (a[..., 1] < 90)
        gl = np.zeros_like(a); gl[vm] = [255, 0, 0, 170]
        base.alpha_composite(Image.fromarray(gl.astype(np.uint8)).filter(ImageFilter.GaussianBlur(20)))
    s = Image.new("RGBA", base.size, (0, 0, 0, 0)); s.paste((0, 0, 0, 235), mask=cam.split()[3])
    base.alpha_composite(ImageChops.offset(s.filter(ImageFilter.GaussianBlur(9)), 7, 9)); base.alpha_composite(cam)
    return base.convert("RGB")


def anel(img, x, y, rx, ry):
    d = ImageDraw.Draw(img)
    for k in range(2): d.ellipse((x - rx - k * 3, y - ry + k * 3, x + rx + k * 2, y + ry - k), outline=VERM, width=8)
    return img


def salvar(img, nome):
    p = OUT / nome; img.save(p, quality=92); print("ok", p.name, round(p.stat().st_size / 1e6, 2), "MB")


def grade(img, vermelho=1.0, sat=0.25):
    """quase preto e branco, só os vermelhos ficam vivos"""
    a = np.asarray(img).astype(np.float32); cinza = a.mean(axis=2, keepdims=True)
    rs = np.clip((a[..., 0] - a[..., 1:].max(axis=2)) / 60, 0, 1)[..., None] * vermelho
    m = sat + (1 - sat) * rs
    return Image.fromarray(np.clip(cinza + (a - cinza) * m, 0, 255).astype(np.uint8))


def tarja(img, texto, x, y, tam=44, fundo=VERM, cor=BR):
    d = ImageDraw.Draw(img); f = ImageFont.truetype(ANTON, tam); w = d.textlength(texto, font=f)
    d.rectangle((x, y, x + w + 28, y + tam * 1.32), fill=fundo); d.text((x + 14, y + tam * 0.08), texto, font=f, fill=cor)
    return img


def noite(img, k=0.55):
    """escurece e esfria um pouco uma imagem de dia, sem perder o rosto"""
    a = np.asarray(img).astype(np.float32) / 255
    a = a ** 1.2 * np.array([1.0, 0.95, 1.02]) * (1 - k * 0.3)
    return Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))


ROXO = (150, 70, 200)
# A — o coelho apodrecido inteiro, de frente: "ELE AINDA ESTÁ LÁ DENTRO"
im = tratar(recorte(IMG / "F29.png", 0.52, 0.36, 1.3), sat=0.85, preto=0.06, vinheta=0.6, ruido=8)
im = titulo(im, ["ELE AINDA ESTÁ", "LÁ DENTRO"], 0, 430, [BR, VERM], [104, 140], centro=True, passo=1.0)
im = tarja(im, "A CONFISSÃO DO WILLIAM AFTON", 40, 30, tam=38)
salvar(im, "Vigia22_capa_A_coelho.jpg")

# B — o urso com manchas nos olhos e na boca: "OLHA DENTRO DA FANTASIA"
im = tratar(recorte(IMG / "F26.png", 0.5, 0.45, 1.3), sat=0.9, preto=0.05, vinheta=0.6, ruido=8)
im = grade(im, vermelho=1.0, sat=0.45)
im = titulo(im, ["NÃO OLHE DENTRO", "DA FANTASIA"], 0, 14, [BR, VERM], [100, 130], centro=True, passo=1.0)
im = tarja(im, "FIVE NIGHTS AT FREDDY'S", 40, 640, tam=38, fundo=(20, 16, 14))
salvar(im, "Vigia22_capa_B_urso.jpg")

# C — o gravador (a fita achada) + o coelho na fresta: "A FITA QUE ELE GRAVOU"
esq = tratar(recorte(IMG / "F36.png", 0.55, 0.6, 1.4, w=640), sat=0.8, vinheta=0.4, ruido=6)
dir_ = tratar(recorte(IMG / "F29.png", 0.52, 0.32, 2.4, w=640), sat=0.8, preto=0.08, vinheta=0.4)
im = Image.new("RGB", (W, H)); im.paste(esq, (0, 0)); im.paste(dir_, (640, 0))
d = ImageDraw.Draw(im); d.rectangle((632, 0, 648, H), fill=VERM)
im = titulo(im, ["A FITA QUE", "ELE GRAVOU"], 0, 14, [BR, VERM], [110, 130], centro=True, passo=1.0)
im = tarja(im, "FITA 7 · DATA: HOJE", 40, 640, tam=38, fundo=(20, 16, 14))
salvar(im, "Vigia22_capa_C_fita.jpg")
fs = sorted(OUT.glob("Vigia22_capa_*.jpg")); fol = Image.new("RGB", (1280, 360 * ((len(fs) + 1) // 2)))
for i, f in enumerate(fs): fol.paste(Image.open(f).resize((640, 360)), ((i % 2) * 640, (i // 2) * 360))
fol.save(OUT.parent / "capas_contato.jpg", quality=85)
