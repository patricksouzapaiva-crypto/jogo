"""Ep. 19 Brasil Colônia: O Paraíso dos Cruéis — capas (11/12). Três para o "Testar e comparar" do YouTube.
Documentário: tom de vela e gravura, sem flash nem criatura. Nenhum rosto de vítima é inventado.
A  CAIXÃO COM CADEADO (o caixão acorrentado, "1876")
B  O QUE TINHA DENTRO? (os quatro homens carregando o caixão na rua escura, anel vermelho)
C  O PARAÍSO DOS CRUÉIS (gravura real de Debret emoldurada sobre a rua escura, "BRASIL 1591–1878")
Uso: python3 gerar_capas.py → /home/user/jogo/previas/vigia19/capas/ (fora do git)"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AQUI = Path(__file__).parent; V = Path("/tmp/claude-0/v19"); IMG, REAIS = V / "imgs", V / "reais"
OUT = AQUI.parents[3] / "previas" / "vigia19" / "capas"; OUT.mkdir(parents=True, exist_ok=True)
ANTON = str(AQUI.parents[2] / "painel" / "fontes" / "Anton-400-latin.ttf")
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
W, H = 1280, 720; VERM, BR, OURO = (215, 14, 18), (246, 238, 222), (238, 196, 120)
rng = np.random.default_rng(19)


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


# A — o caixão acorrentado, grande, e a pergunta na cara
im = tratar(recorte(IMG / "E03.png", 0.36, 0.56, 1.3), sat=0.85, vinheta=0.75)
im = titulo(im, ["CAIXÃO", "COM CADEADO."], 40, 26, [BR, VERM], [112, 112], passo=1.02)
im = titulo(im, ["SÃO LUÍS, 1876"], 44, 628, [OURO], [58], brilho=False)
salvar(im, "Vigia19_capa_A_cadeado.jpg")

# B — os quatro homens e o caixão; anel no caixão
im = tratar(recorte(IMG / "E02.png", 0.47, 0.5, 1.15), sat=0.75, vinheta=0.7)
im = anel(im, 690, 258, 175, 88)
im = titulo(im, ["O QUE TINHA", "DENTRO?"], 40, 410, [BR, VERM], [122, 140], passo=1.0)
salvar(im, "Vigia19_capa_B_dentro.jpg")

# C — documento real (Debret, castigo no tronco) emoldurado sobre a rua de São Luís
fundo = tratar(recorte(IMG / "E01.png", 0.5, 0.5, 1.0), sat=0.5, preto=0.1, gama=1.25, vinheta=0.9)
fundo = ImageEnhance.Brightness(fundo.filter(ImageFilter.GaussianBlur(3))).enhance(0.55)
gr = Image.open(REAIS / "debret_tronco.jpg").convert("L"); gw, gh = gr.size
gr = gr.crop((0, 0, gw, int(gh * 0.52)))                       # só a cena de cima da prancha
gr = ImageEnhance.Contrast(gr).enhance(1.35); gr.thumbnail((620, 520))
gr = Image.merge("RGB", [p.point(lambda v, m=m: int(v * m)) for p, m in zip(gr.split() * 3, (1.0, 0.92, 0.78))])
mold = Image.new("RGB", (gr.width + 24, gr.height + 24), (24, 16, 10)); mold.paste(gr, (12, 12))
mold = mold.rotate(-2.5, expand=True, fillcolor=(0, 0, 0), resample=Image.BICUBIC)
sh = Image.new("L", mold.size, 0); sh.paste(200, (0, 0, *mold.size)); sh = sh.filter(ImageFilter.GaussianBlur(14))
px, py = W - mold.width - 50, (H - mold.height) // 2 + 10
fundo.paste((0, 0, 0), (px + 14, py + 18), sh); fundo.paste(mold, (px, py))
im = titulo(fundo, ["O PARAÍSO", "DOS", "CRUÉIS"], 44, 70, [BR, BR, VERM], [118, 96, 150], passo=0.98)
im = titulo(im, ["BRASIL 1591–1878"], 48, 566, [OURO], [56], brilho=False)
ImageDraw.Draw(im).text((px + 8, py + mold.height + 4), "J.-B. Debret, gravura real (1834–39)", font=ImageFont.truetype(MONO, 16), fill=(200, 190, 170))
salvar(im, "Vigia19_capa_C_paraiso.jpg")

fs = sorted(OUT.glob("Vigia19_capa_*.jpg")); fol = Image.new("RGB", (1280, 360 * ((len(fs) + 1) // 2)))
for i, f in enumerate(fs): fol.paste(Image.open(f).resize((640, 360)), ((i % 2) * 640, (i // 2) * 360))
fol.save(OUT.parent / "capas_contato.jpg", quality=85)
