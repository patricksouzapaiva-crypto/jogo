"""Ep. 20 Hinterkaifeck: Alguém Morava no Sótão — capas (12/12). Três para o "Testar e comparar" do YouTube.
Documentário de inverno: neve, lampião, sem criatura nem sangue. Nenhum rosto de vítima é inventado.
A  PEGADAS NA NEVE (H02A: as pegadas vindo da mata até a casa, "NENHUMA VOLTAVA.")
B  ALGUÉM MORAVA NO SÓTÃO (H07A: o sótão com a luz do alçapão, anel vermelho no alçapão)
C  6 MORTOS. NINGUÉM PRESO. (cartaz real de recompensa de 1922 emoldurado sobre a fazenda H01)
Uso: python3 gerar_capas.py → /home/user/jogo/previas/vigia20/capas/ (fora do git)"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AQUI = Path(__file__).parent; V = Path("/tmp/claude-0/v20"); IMG, REAIS = V / "imgs", V / "reais"
OUT = AQUI.parents[3] / "previas" / "vigia20" / "capas"; OUT.mkdir(parents=True, exist_ok=True)
ANTON = str(AQUI.parents[2] / "painel" / "fontes" / "Anton-400-latin.ttf")
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
W, H = 1280, 720; VERM, BR, OURO = (215, 14, 18), (246, 238, 222), (238, 196, 120)
rng = np.random.default_rng(20)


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


# A — as pegadas da mata até a casa
im = tratar(recorte(IMG / "H02A.png", 0.5, 0.6, 1.1), sat=0.7, vinheta=0.7, quente=False)
im = titulo(im, ["PEGADAS NA NEVE."], 40, 26, [BR], [104])
im = titulo(im, ["NENHUMA", "VOLTAVA."], 40, 430, [BR, VERM], [110, 130], passo=1.0)
im = titulo(im, ["BAVIERA, 1922"], 860, 640, [OURO], [52], brilho=False)
salvar(im, "Vigia20_capa_A_pegadas.jpg")

# B — o sótão, a luz subindo pelo alçapão
im = tratar(recorte(IMG / "H07A.png", 0.55, 0.55, 1.1), sat=0.8, vinheta=0.65)
im = anel(im, 905, 555, 120, 60)
im = titulo(im, ["ALGUÉM", "MORAVA NO", "SÓTÃO."], 40, 30, [BR, BR, VERM], [118, 100, 150], passo=1.0)
salvar(im, "Vigia20_capa_B_sotao.jpg")

# C — cartaz real de 1922 (recompensa de 100.000 marcos) sobre a fazenda
fundo = tratar(recorte(IMG / "H01.png", 0.4, 0.5, 1.0), sat=0.5, preto=0.1, gama=1.25, vinheta=0.9, quente=False)
fundo = ImageEnhance.Brightness(fundo.filter(ImageFilter.GaussianBlur(3))).enhance(0.6)
gr = Image.open(REAIS / "Plakat_mit_Belohnung_von_100_000_Mark.jpg").convert("RGB")
gr = ImageEnhance.Contrast(gr).enhance(1.2); gr.thumbnail((420, 610))
mold = Image.new("RGB", (gr.width + 20, gr.height + 20), (24, 16, 10)); mold.paste(gr, (10, 10))
mold = mold.rotate(2.5, expand=True, fillcolor=(0, 0, 0), resample=Image.BICUBIC)
sh = Image.new("L", mold.size, 0); sh.paste(200, (0, 0, *mold.size)); sh = sh.filter(ImageFilter.GaussianBlur(14))
px, py = W - mold.width - 50, (H - mold.height) // 2 - 6
fundo.paste((0, 0, 0), (px + 14, py + 18), sh); fundo.paste(mold, (px, py))
im = titulo(fundo, ["6 MORTOS.", "NINGUÉM", "PRESO."], 44, 60, [BR, BR, VERM], [130, 112, 150], passo=0.98)
im = titulo(im, ["BAVIERA, 1922"], 48, 566, [OURO], [56], brilho=False)
ImageDraw.Draw(im).text((px - 10, py + mold.height - 2), "cartaz real, 1922 · foto B. Mücke, CC BY-SA 4.0", font=ImageFont.truetype(MONO, 14), fill=(200, 190, 170))
salvar(im, "Vigia20_capa_C_cartaz.jpg")
fs = sorted(OUT.glob("Vigia20_capa_*.jpg")); fol = Image.new("RGB", (1280, 360 * ((len(fs) + 1) // 2)))
for i, f in enumerate(fs): fol.paste(Image.open(f).resize((640, 360)), ((i % 2) * 640, (i // 2) * 360))
fol.save(OUT.parent / "capas_contato.jpg", quality=85)
