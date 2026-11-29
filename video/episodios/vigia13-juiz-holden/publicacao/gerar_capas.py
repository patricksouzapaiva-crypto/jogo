"""Juiz Holden — capas (29/11). Modelo do usuário: painel preto à esquerda com texto Anton gigante (branco + amarelo),
seta vermelha apontando o rosto, o Juiz à direita sobre céu vermelho de fogo. Imagens (IA, do usuário) fora do git:
lê de /tmp/claude-0/jh e grava em /tmp/claude-0/jh/capas. Uso: python3 gerar_capas.py [imagem_extra.png]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

JH = Path("/tmp/claude-0/jh"); OUT = JH / "capas"; OUT.mkdir(exist_ok=True)
F = Path(__file__).resolve().parents[3] / "painel" / "fontes"; ANTON = str(F / "Anton-400-latin.ttf")
W, H = 1280, 720; AMAR = (255, 205, 40); BRANCO = (255, 255, 255); VERM = (235, 30, 30)
rng = np.random.default_rng(3)


def recorte(arq, cx, cy, zoom, w, h):
    img = Image.open(arq).convert("RGB"); iw, ih = img.size
    cw = min(iw, ih * w / h) / zoom; ch = cw * h / w
    x0 = min(max(0, cx * iw - cw / 2), iw - cw); y0 = min(max(0, cy * ih - ch / 2), ih - ch)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.LANCZOS)


def ceu_vermelho(img, forca=0.55):
    """realça o fogo: vermelho saturado nos tons quentes, preto esmagado, contraste alto"""
    a = np.asarray(img).astype(np.float32) / 255
    lum = a.mean(2, keepdims=True); quente = np.clip((a[..., :1] - a[..., 2:3]) * 3, 0, 1)
    a = a * (1 - quente * forca) + quente * forca * np.concatenate([np.clip(lum * 2.2, 0, 1), lum * 0.35, lum * 0.15], 2)
    a = np.clip((a - 0.04) / 0.9, 0, 1) ** 1.1
    return Image.fromarray((a * 255).astype(np.uint8))


def texto(base, linhas, x, y, cores, tam, gap=0.98):
    d = ImageDraw.Draw(base); yy = y
    for l, c, t in zip(linhas, cores, tam):
        f = ImageFont.truetype(ANTON, t)
        d.text((x + 6, yy + 8), l, font=f, fill=(0, 0, 0))
        d.text((x, yy), l, font=f, fill=c, stroke_width=4, stroke_fill=(0, 0, 0)); yy += int(t * gap)


def seta(base, p0, p1, larg=34):
    cam = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(cam)
    v = np.array(p1, float) - np.array(p0, float); L = np.linalg.norm(v); u = v / L; n = np.array([-u[1], u[0]])
    ponta = 95; base_p = np.array(p1) - u * ponta
    corpo = [tuple(np.array(p0) + n * larg / 2), tuple(base_p + n * larg / 2), tuple(base_p + n * larg * 1.6),
             tuple(np.array(p1, float)), tuple(base_p - n * larg * 1.6), tuple(base_p - n * larg / 2), tuple(np.array(p0) - n * larg / 2)]
    d.polygon(corpo, fill=VERM + (255,), outline=(0, 0, 0, 255), width=7)
    sombra = Image.new("RGBA", base.size, (0, 0, 0, 0)); sombra.paste((0, 0, 0, 200), mask=cam.split()[3])
    base.alpha_composite(ImageChops.offset(sombra.filter(ImageFilter.GaussianBlur(6)), 6, 8)); base.alpha_composite(cam)


def capa(arq, cx, cy, zoom, linhas, cores, tam, txy, seta_de, seta_ate, nome, painel=0.46):
    im = Image.new("RGBA", (W, H), (8, 8, 10, 255))
    pw = int(W * painel); foto = ceu_vermelho(recorte(arq, cx, cy, zoom, W - pw + 60, H))
    foto = ImageEnhance.Sharpness(foto).enhance(1.6)
    m = Image.new("L", foto.size, 255); md = np.asarray(m).astype(np.float32); md[:, :60] *= np.linspace(0, 1, 60)[None, :]
    im.paste(foto, (pw - 60, 0), Image.fromarray(md.astype(np.uint8)))
    texto(im, linhas, txy[0], txy[1], cores, tam)
    if seta_de: seta(im, seta_de, seta_ate)
    p = OUT / nome; im.convert("RGB").save(p, quality=93); print("ok", p)


N = JH / "novas"
capa(N / "23_sorriso_do_juiz.png", 0.5, 0.45, 1.25, ["O VILÃO", "MAIS", "CRUEL"], [BRANCO, AMAR, AMAR], [190, 190, 190],
     (44, 40), (430, 420), (700, 330), "capa_A_cruel.jpg")
capa(N / "25_retrato_final.png", 0.55, 0.45, 1.2, ["ELE", "NUNCA", "DORME"], [BRANCO, AMAR, AMAR], [190, 190, 190],
     (44, 40), (420, 430), (740, 320), "capa_B_dorme.jpg")
capa(N / "14_retrato_sem_chapeu.png", 0.5, 0.42, 1.15, ["ELE", "EXISTIU"], [BRANCO, AMAR], [230, 230],
     (44, 120), (450, 560), (760, 380), "capa_C_existiu.jpg")
if len(sys.argv) > 1:   # a imagem famosa enviada pelo usuário
    capa(Path(sys.argv[1]), 0.6, 0.4, 1.0, ["O VILÃO", "MAIS", "CRUEL"], [BRANCO, AMAR, AMAR], [190, 190, 190],
         (44, 40), (430, 420), (720, 300), "capa_D_famosa.jpg")
