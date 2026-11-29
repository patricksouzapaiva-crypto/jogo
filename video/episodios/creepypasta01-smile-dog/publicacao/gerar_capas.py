"""Smile Dog — opções de capa (29/11, episódio aprovado). 1280×720, JPG < 2 MB, canto inferior direito livre (duração).
As imagens (IA, do usuário) ficam fora do repositório: lê de ../imagens e grava em /tmp/claude-0/sd/capas.
Estilo do canal (Ep. 10): texto Anton grande, 2 linhas, branco + vermelho com brilho; pretos esmagados; falhas de VHS.
A–F: cada uma vende um gancho diferente do episódio (o arquivo, a corrente, a foto que muda, o escuro)."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AQUI = Path(__file__).parent; IMG = AQUI.parent / "imagens"; OUT = Path("/tmp/claude-0/sd/capas"); OUT.mkdir(parents=True, exist_ok=True)
F = Path(__file__).resolve().parents[3] / "painel" / "fontes"
ANTON = str(F / "Anton-400-latin.ttf"); MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
W, H = 1280, 720; VERM = (230, 20, 28); BRANCO = (255, 248, 236)
rng = np.random.default_rng(5)


def abrir(rel, cx=0.5, cy=0.5, zoom=1.0, luz=1.0):
    img = Image.open(IMG / rel).convert("RGB"); iw, ih = img.size
    cw = min(iw, ih * W / H) / zoom; ch = cw * H / W
    x0 = min(max(0, cx * iw - cw / 2), iw - cw); y0 = min(max(0, cy * ih - ch / 2), ih - ch)
    img = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
    return ImageEnhance.Brightness(img).enhance(luz)


def grade(img, preto=0.04, gama=1.05, vinheta=0.5, cx=0.6):
    a = np.asarray(img).astype(np.float32) / 255
    a = np.clip((a - preto) / (1 - preto), 0, 1) ** gama * 255
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - vinheta * np.clip((((xx - W * cx) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2) - 0.25, 0, 1)
    return Image.fromarray(np.clip(a * v[..., None], 0, 255).astype(np.uint8))


def escuro_lado(img, lado="esq", forca=0.85, ate=0.5):
    a = np.asarray(img).astype(np.float32); x = np.linspace(0, 1, W)[None, :, None]
    g = np.clip(1 - x / ate, 0, 1) if lado == "esq" else np.clip((x - (1 - ate)) / ate, 0, 1)
    return Image.fromarray(np.clip(a * (1 - forca * g ** 1.4), 0, 255).astype(np.uint8))


def vhs(img, faixa_y=0.78):
    a = np.asarray(img).astype(np.float32); a[::3] *= 0.86; a += rng.normal(0, 7, (H, W, 1))
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); r, g, b = out.split()
    out = Image.merge("RGB", (ImageChops.offset(r, 4, 0), g, ImageChops.offset(b, -4, 0)))
    y = int(H * faixa_y); f = out.crop((0, y, W, y + 12)); out.paste(ImageChops.offset(f, 26, 0), (0, y))
    return out


def olhos(img, pts, r=10, forca=0.8, cor=(255, 240, 220)):
    a = np.asarray(img).astype(np.float32); yy, xx = np.mgrid[0:H, 0:W]
    for x, y in pts:
        g = np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r)))[..., None]; a = a + g * forca * np.array(cor)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def texto(base, linhas, x, y, cores, tam, ang=0.0):
    cam = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(cam); yy = y
    for l, c, t in zip(linhas, cores, tam):
        f = ImageFont.truetype(ANTON, t); d.text((x, yy), l, font=f, fill=c + (255,), stroke_width=7, stroke_fill=(8, 4, 4, 255)); yy += int(t * 1.02)
    if ang: cam = cam.rotate(ang, resample=Image.BICUBIC, center=(x, y))
    a = np.asarray(cam).astype(np.float32); verm = (a[..., 0] > 150) & (a[..., 1] < 90)
    gl = np.zeros_like(a); gl[verm] = [255, 30, 30, 255]; gl = Image.fromarray(gl.astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))
    sombra = Image.new("RGBA", base.size, (0, 0, 0, 0)); sombra.paste((0, 0, 0, 230), mask=cam.split()[3])
    base.alpha_composite(ImageChops.offset(sombra.filter(ImageFilter.GaussianBlur(10)), 8, 10))
    base.alpha_composite(gl); base.alpha_composite(gl); base.alpha_composite(cam)


def janela95(base, x, y, w, h, titulo, conteudo):
    """janela do Windows 95 com a foto dentro (o episódio é todo dentro de um computador velho)"""
    d = ImageDraw.Draw(base); cinza = (192, 192, 192)
    d.rectangle((x, y, x + w, y + h), fill=cinza); d.line((x, y, x + w, y), fill=(255, 255, 255), width=3); d.line((x, y, x, y + h), fill=(255, 255, 255), width=3)
    d.line((x, y + h, x + w, y + h), fill=(40, 40, 40), width=3); d.line((x + w, y, x + w, y + h), fill=(40, 40, 40), width=3)
    d.rectangle((x + 6, y + 6, x + w - 6, y + 44), fill=(0, 0, 128))
    d.text((x + 16, y + 10), titulo, font=ImageFont.truetype(MONO, 26), fill=(255, 255, 255))
    for k, s in enumerate("X"):
        bx = x + w - 44; d.rectangle((bx, y + 11, bx + 30, y + 39), fill=cinza); d.text((bx + 8, y + 10), s, font=ImageFont.truetype(MONO, 24), fill=(0, 0, 0))
    c = conteudo.resize((w - 16, h - 58), Image.LANCZOS); base.paste(c, (x + 8, y + 50))


def salvar(img, nome):
    p = OUT / nome; img.convert("RGB").save(p, quality=92); print("ok", p, round(p.stat().st_size / 1e6, 2), "MB")


# A — o sorriso de perto, a mão chamando. "ESPALHE / A PALAVRA"
im = vhs(grade(escuro_lado(abrir("variacoes/02_close.png", 0.55, 0.45, 1.15, 1.1), "esq", 0.55, 0.35), cx=0.62))
im = im.convert("RGBA")
texto(im, ["ESPALHE", "A PALAVRA"], 40, 330, [BRANCO, VERM], [130, 140], ang=2)
salvar(im, "capa_A_espalhe.jpg")

# B — a foto final (vermelha, a mão saindo da tela). "NÃO ABRA / ESSE ARQUIVO"
im = vhs(grade(escuro_lado(abrir("sequencia/parte_04.png", 0.62, 0.45, 1.0), "dir", 0.0, 0.3), cx=0.55)).convert("RGBA")
texto(im, ["NÃO ABRA", "ESSE ARQUIVO"], 560, 40, [BRANCO, VERM], [118, 118], ang=-2)
salvar(im, "capa_B_arquivo.jpg")

# C — janela do Windows 95 "SMILE.JPG" com a parte_03 + "ELE ESTÁ / OLHANDO"
fundo = Image.new("RGB", (W, H), (0, 0, 0)); a = np.zeros((H, W, 3), np.float32); a[..., 1] = 40; a[..., 2] = 50
fundo = Image.fromarray(a.astype(np.uint8)); fundo = ImageEnhance.Brightness(fundo).enhance(0.6)
foto = vhs(grade(abrir("sequencia/parte_03.webp", 0.6, 0.45, 1.05), vinheta=0.3))
janela95(fundo, 470, 40, 780, 600, "SMILE.JPG", foto); im = vhs(fundo).convert("RGBA")
texto(im, ["ELE ESTÁ", "OLHANDO", "VOCÊ"], 36, 120, [BRANCO, BRANCO, VERM], [118, 118, 150], ang=3)
salvar(im, "capa_C_janela.jpg")

# D — só o rosto no escuro (quase invisível), olhos acesos. "ELE ESTÁ / NO ESCURO"
im = abrir("elementos/01_rosto_fundo_preto.png", 0.5, 0.52, 1.35, 3.2)
im = grade(im, preto=0.02, vinheta=0.3, cx=0.66); im = Image.fromarray(np.roll(np.asarray(im), 220, 1))
im = vhs(im).convert("RGBA")
texto(im, ["ELE ESTÁ", "NO ESCURO"], 40, 170, [BRANCO, VERM], [130, 150], ang=2)
salvar(im, "capa_D_escuro.jpg")

# E — a foto que muda: as 4 noites lado a lado (parte_01 → 04). "A FOTO / MUDA SOZINHA"
im = Image.new("RGB", (W, H), (6, 4, 4)); d = ImageDraw.Draw(im)
for k, f in enumerate(["sequencia/parte_01.png", "sequencia/parte_02.png", "sequencia/parte_03.webp", "sequencia/parte_04.png"]):
    p = Image.open(IMG / f).convert("RGB"); p = p.crop((p.width * 0.3, 0, p.width * 0.95, p.height)).resize((300, 400), Image.LANCZOS)
    x = 22 + k * 312; im.paste(p, (x, 300)); d.text((x + 8, 306), f"NOITE {k + 1}", font=ImageFont.truetype(MONO, 26), fill=(255, 240, 230))
im = vhs(grade(im, vinheta=0.2, cx=0.5)).convert("RGBA")
texto(im, ["A FOTO MUDA", "SOZINHA"], 40, 10, [BRANCO, VERM], [130, 140], ang=0)
salvar(im, "capa_E_noites.jpg")

# F — o husky sentado no fundo do corredor, a mão chamando na frente. "15 ANOS / SEM DORMIR"
im = vhs(grade(abrir("variacoes/03_plano_aberto.png", 0.62, 0.5, 1.15, 1.25), cx=0.6)).convert("RGBA")
texto(im, ["15 ANOS", "SEM DORMIR"], 36, 40, [BRANCO, VERM], [120, 130], ang=2)
salvar(im, "capa_F_dormir.jpg")
