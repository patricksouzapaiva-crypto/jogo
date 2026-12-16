"""Ep. 21 A Praga da Dança — capas (16/12). Três para o "Testar e comparar" do YouTube.
A  ELA NÃO CONSEGUIA PARAR (D06: a mulher dançando sozinha na rua escura)
B  400 PESSOAS. NINGUÉM PARAVA. (D12: a multidão em transe)
C  NÃO ERA UMA DANÇA. (D30: o ritual à noite, anel vermelho nela)
Uso: python3 gerar_capas.py → /home/user/jogo/previas/vigia21/capas/ (fora do git)"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AQUI = Path(__file__).parent; V = Path("/tmp/claude-0/v21"); IMG = V / "geradas"
OUT = AQUI.parents[3] / "previas" / "vigia21" / "capas"; OUT.mkdir(parents=True, exist_ok=True)
ANTON = str(AQUI.parents[2] / "painel" / "fontes" / "Anton-400-latin.ttf")
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
W, H = 1280, 720; VERM, BR, OURO = (215, 14, 18), (246, 238, 222), (238, 196, 120)
rng = np.random.default_rng(21)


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


# A — sozinha na rua escura
im = tratar(recorte(IMG / "14_D06_ate_escurecer.png", 0.5, 0.55, 1.05), sat=0.75, vinheta=0.6)
im = titulo(im, ["ELA NÃO", "CONSEGUIA", "PARAR."], 40, 40, [BR, BR, VERM], [118, 118, 150], passo=1.0)
im = titulo(im, ["ESTRASBURGO, 1518"], 800, 640, [OURO], [52], brilho=False)
salvar(im, "Vigia21_capa_A_sozinha.jpg")

# B — a multidão em transe
im = tratar(recorte(IMG / "21_D12_olhar_vidrado.png", 0.5, 0.45, 1.1), sat=0.8, vinheta=0.6)
im = titulo(im, ["400 PESSOAS."], 40, 26, [BR], [120])
im = titulo(im, ["NINGUÉM", "PARAVA."], 40, 440, [BR, VERM], [110, 140], passo=1.0)
salvar(im, "Vigia21_capa_B_multidao.jpg")

# C — o ritual
im = tratar(recorte(IMG / "41_D30_o_ritual.png", 0.5, 0.55, 1.1), sat=0.75, vinheta=0.65)
im = anel(im, 600, 470, 110, 210)
im = titulo(im, ["NÃO ERA", "UMA DANÇA."], 640, 40, [BR, VERM], [112, 112], passo=1.0)
im = titulo(im, ["1518"], 1060, 620, [OURO], [70], brilho=False)
salvar(im, "Vigia21_capa_C_ritual.jpg")
fs = sorted(OUT.glob("Vigia21_capa_*.jpg")); fol = Image.new("RGB", (1280, 360 * ((len(fs) + 1) // 2)))
for i, f in enumerate(fs): fol.paste(Image.open(f).resize((640, 360)), ((i % 2) * 640, (i // 2) * 360))
fol.save(OUT.parent / "capas_contato.jpg", quality=85)
